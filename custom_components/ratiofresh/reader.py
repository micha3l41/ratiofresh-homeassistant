"""Bedient die serielle Schnittstelle in einem eigenen Thread.

Gesendet wird nur, was der Koordinator über send() übergibt. Er tut das erst, wenn sich
die neue Firmware gemeldet hat. An den Originalregler geht nie etwas.
"""

from __future__ import annotations

from collections.abc import Callable
import logging
import queue
import re
import threading
import time

import serial

from .const import FIRMWARE_AUTO
from .parser import Message, ParseError, Reading, checksum, parse_message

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


def accepted(message: Message, firmware: str) -> bool:
    """Passt die Zeile zur eingestellten Firmware?"""
    return (
        firmware == FIRMWARE_AUTO
        or not isinstance(message, Reading)
        or message.firmware == firmware
    )


def probe(port: str, baudrate: int, timeout: float, firmware: str) -> Reading | None:
    """Wartet auf eine gültige Datenzeile. None, wenn in der Zeit keine kam."""
    buffer = LineBuffer()
    deadline = time.monotonic() + timeout
    with open_port(port, baudrate) as connection:
        while time.monotonic() < deadline:
            for line in buffer.feed(connection.read(max(1, connection.in_waiting))):
                try:
                    message = parse_message(line)
                except ParseError as err:
                    _LOGGER.debug("%s", err)
                    continue
                if isinstance(message, Reading) and accepted(message, firmware):
                    return message
    return None


class RatiofreshReader:
    """Dauerhafter Leser mit automatischer Wiederverbindung."""

    def __init__(
        self,
        port: str,
        baudrate: int,
        firmware: str,
        on_message: Callable[[Message], None],
        on_error: Callable[[Exception], None],
    ) -> None:
        self._port = port
        self._baudrate = baudrate
        self._firmware = firmware
        self._on_message = on_message
        self._outbox: queue.SimpleQueue[str] = queue.SimpleQueue()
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

    def send(self, command: str) -> None:
        """Reiht einen Befehl ein. Er geht spätestens nach 0,5 s hinaus."""
        self._outbox.put(command)

    def discard(self) -> None:
        """Verwirft noch nicht gesendete Befehle."""
        try:
            while True:
                self._outbox.get_nowait()
        except queue.Empty:
            pass

    def _write(self, connection: serial.SerialBase) -> None:
        try:
            command = self._outbox.get_nowait()
        except queue.Empty:
            return
        _LOGGER.debug("Gesendet: %s", command)
        connection.write(f"{command}*{checksum(command)}\r".encode("ascii"))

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
        self.discard()
        while not self._stop.is_set():
            self._write(connection)
            for line in buffer.feed(connection.read(max(1, connection.in_waiting))):
                try:
                    message = parse_message(line)
                except ParseError as err:
                    _LOGGER.debug("%s", err)
                    continue
                _LOGGER.debug("Empfangen: %s", line)
                if accepted(message, self._firmware):
                    self._on_message(message)
