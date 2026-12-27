"""Liest die serielle Schnittstelle in einem eigenen Thread. Es wird nie gesendet."""

from __future__ import annotations

from collections.abc import Callable
import logging
import re
import threading
import time

import serial

from .parser import ParseError, Reading, parse_line

_LOGGER = logging.getLogger(__name__)

_LINE_END = re.compile(rb"[\r\n]+")
_MAX_BUFFER = 1024
_RETRY_SECONDS = 10


def open_port(port: str, baudrate: int) -> serial.SerialBase:
    """Öffnet den Anschluss mit 8N1. Auch socket:// und rfc2217:// sind möglich."""
    options = {} if "://" in port else {"exclusive": True}
    return serial.serial_for_url(port, baudrate=baudrate, timeout=0.5, **options)


class LineBuffer:
    """Setzt Bytes zu Zeilen zusammen, unabhängig von CR, LF oder CRLF."""

    def __init__(self) -> None:
        self._data = b""

    def feed(self, chunk: bytes) -> list[str]:
        """Nimmt Bytes an. Ein leerer Block bedeutet Sendepause und schließt die Zeile ab."""
        self._data += chunk
        if chunk:
            *lines, self._data = _LINE_END.split(self._data)
            self._data = self._data[-_MAX_BUFFER:]
        else:
            lines, self._data = [self._data], b""
        return [text for line in lines if (text := line.decode("ascii", "replace").strip())]


def probe(port: str, baudrate: int, timeout: float) -> Reading | None:
    """Wartet auf eine gültige Zeile. None, wenn in der Zeit keine kam."""
    buffer = LineBuffer()
    deadline = time.monotonic() + timeout
    with open_port(port, baudrate) as connection:
        while time.monotonic() < deadline:
            for line in buffer.feed(connection.read(max(1, connection.in_waiting))):
                try:
                    return parse_line(line)
                except ParseError as err:
                    _LOGGER.debug("%s", err)
    return None


class RatiofreshReader:
    """Dauerhafter Leser mit automatischer Wiederverbindung."""

    def __init__(
        self,
        port: str,
        baudrate: int,
        on_reading: Callable[[Reading], None],
        on_error: Callable[[Exception], None],
    ) -> None:
        self._port = port
        self._baudrate = baudrate
        self._on_reading = on_reading
        self._on_error = on_error
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="ratiofresh", daemon=True)

    def start(self) -> None:
        """Startet den Thread."""
        self._thread.start()

    def stop(self) -> None:
        """Beendet den Thread und gibt den Anschluss frei. Blockiert kurz."""
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=5)

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                with open_port(self._port, self._baudrate) as connection:
                    self._read(connection)
            # pyserial meldet abgezogene Adapter je nach Treiber auch als OSError/TypeError.
            except (OSError, TypeError, ValueError) as err:
                if self._stop.is_set():
                    return
                self._on_error(err)
                self._stop.wait(_RETRY_SECONDS)

    def _read(self, connection: serial.SerialBase) -> None:
        buffer = LineBuffer()
        while not self._stop.is_set():
            for line in buffer.feed(connection.read(max(1, connection.in_waiting))):
                try:
                    reading = parse_line(line)
                except ParseError as err:
                    _LOGGER.debug("%s", err)
                    continue
                _LOGGER.debug("Empfangen: %s", reading.raw)
                self._on_reading(reading)
