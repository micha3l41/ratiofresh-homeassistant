"""Zerlegt die Zeilen des RATIOfresh-Reglers. Ohne Abhängigkeit zu Home Assistant.

Original: eine Datenzeile mit 28 Feldern.
Neue PIC-Firmware (regler-umbau/pic-firmware): Zeilen "$...*HH" mit XOR-Prüfsumme.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import time
import re

FIELD_COUNT = 28

FIRMWARE_ORIGINAL = "original"
FIRMWARE_NEW = "new"

# Ab diesem Wert ist ein Fühler nicht angeschlossen oder defekt (Regler meldet 222,2).
SENSOR_FAULT = 222.0

_DEC = r"[+-]?\d{1,3},\d"
_INT = r"\d{1,4}"
_LINE = re.compile(
    rf"\d{{2}} \d{{2}}:\d{{2}}:\d{{2}}(?: {_DEC}){{8}}(?: {_INT}){{10}} {_DEC}(?: {_INT}){{7}}"
)


class ParseError(ValueError):
    """Die Zeile ist keine vollständige Datenzeile."""


@dataclass(frozen=True, slots=True)
class Reading:
    """Eine dekodierte Datenzeile. Feldnummern zählen ab 1."""

    raw: str
    weekday: int  # Feld 1, Montag = 0
    clock: time | None  # Feld 2, None = Uhr nicht gestellt
    setpoint: float | None  # Feld 3
    hot_water: float | None  # Feld 4, T1
    circulation: float | None  # Feld 5, T2
    buffer: float | None  # Feld 6, T3
    primary_flow: float | None  # Feld 7, T4
    extra_temps: tuple[float | None, ...]  # Felder 8-10
    adaptation: tuple[int, ...]  # Felder 11-20
    flow: float  # Feld 21, l/min
    window: int | None  # Feld 22, None = keine Zapfung (neue Firmware)
    pump_hot_water: int  # Feld 23, %
    pump_circulation: int  # Feld 24, %
    unknown: tuple[str, ...] = ()  # Felder 25-28, Bedeutung ungeklärt
    firmware: str = FIRMWARE_ORIGINAL
    # Nur neue Firmware
    state: str | None = None
    fault: str | None = None
    operation: str | None = None
    relay: bool | None = None


@dataclass(frozen=True, slots=True)
class Param:
    """Ein Einstellwert der neuen Firmware ($V)."""

    key: str
    value: int
    minimum: int
    maximum: int


@dataclass(frozen=True, slots=True)
class Reply:
    """Antwort auf SET. error ist None bei Erfolg."""

    error: str | None


@dataclass(frozen=True, slots=True)
class Version:
    """Versionsnummer der neuen Firmware ($H)."""

    version: str


type Message = Reading | Param | Reply | Version

STATES = {
    "AUS": "off",
    "BEREIT": "ready",
    "ZAPFEN": "tapping",
    "STANDBY": "standby",
    "ZIRK": "circulation",
    "DESINF": "disinfection",
    "TEST": "test",
}
# Reihenfolge wie in der Firmware (app.h)
FAULTS = (
    "none",
    "not_calibrated",
    "sensor_t1",
    "sensor_t2",
    "too_hot",
    "buffer_cold",
    "disinfection",
)
OPERATIONS = ("normal", "test", "simulation")


def _temperature(text: str) -> float | None:
    value = float(text.replace(",", "."))
    return None if value >= SENSOR_FAULT else value


def parse_line(line: str) -> Reading:
    """Dekodiert eine Zeile oder löst ParseError aus."""
    fields = line.split()
    normalized = " ".join(fields)
    if len(fields) != FIELD_COUNT or not _LINE.fullmatch(normalized):
        raise ParseError(f"Keine gültige Datenzeile: {line!r}")

    try:
        clock = time.fromisoformat(fields[1])
    except ValueError as err:
        raise ParseError(f"Ungültige Uhrzeit: {line!r}") from err

    temps = [_temperature(field) for field in fields[2:10]]
    pumps = (int(fields[22]), int(fields[23]))
    if max(pumps) > 100:
        raise ParseError(f"Pumpenleistung über 100 %: {line!r}")

    return Reading(
        raw=normalized,
        weekday=int(fields[0]),
        clock=clock,
        setpoint=temps[0],
        hot_water=temps[1],
        circulation=temps[2],
        buffer=temps[3],
        primary_flow=temps[4],
        extra_temps=tuple(temps[5:8]),
        adaptation=tuple(int(field) for field in fields[10:20]),
        flow=float(fields[20].replace(",", ".")),
        window=int(fields[21]),
        pump_hot_water=pumps[0],
        pump_circulation=pumps[1],
        unknown=tuple(fields[24:28]),
    )


def checksum(text: str) -> str:
    """XOR aller Zeichen als zwei Hexziffern."""
    result = 0
    for byte in text.encode("ascii"):
        result ^= byte
    return f"{result:02X}"


def parse_message(line: str) -> Message:
    """Dekodiert eine Zeile beider Firmwares oder löst ParseError aus."""
    if not line.startswith("$"):
        return parse_line(line)
    body, separator, received = line.rpartition("*")
    if not separator or not body.isascii() or checksum(body) != received:
        raise ParseError(f"Prüfsumme falsch: {line!r}")
    try:
        if body == "$OK":
            return Reply(None)
        if body.startswith("$ERR,"):
            return Reply(body[5:])
        if body.startswith("$S,"):
            return _parse_status(body)
        if body.startswith("$V,"):
            assignment, minimum, maximum = body[3:].split(",")
            key, value = assignment.split("=")
            return Param(key, int(value), int(minimum), int(maximum))
        if body.startswith("$H,") and (match := re.search(r" v(\S+)$", body)):
            return Version(match[1])
    except (IndexError, KeyError, ValueError) as err:
        raise ParseError(f"Ungültige Zeile: {line!r}") from err
    raise ParseError(f"Unbekannte Zeile: {line!r}")


def _parse_status(body: str) -> Reading:
    values = dict(item.split("=", 1) for item in body[3:].split(","))

    def temperature(key: str) -> float | None:
        return None if values[key] == "err" else float(values[key])

    setpoint = temperature("set")
    return Reading(
        raw=body,
        weekday=int(values["day"]) - 1,
        clock=time.fromisoformat(values["time"]) if values["clk"] == "1" else None,
        setpoint=setpoint or None,  # 0 = Regelung aus
        hot_water=temperature("t1"),
        circulation=temperature("t2"),
        buffer=temperature("t3"),
        primary_flow=temperature("t4"),
        extra_temps=(),
        adaptation=(),
        flow=float(values["fl"]),
        window=int(values["slot"]) or None,
        pump_hot_water=int(values["p1"]),
        pump_circulation=int(values["p2"]),
        firmware=FIRMWARE_NEW,
        state=STATES.get(values["st"]),
        fault=FAULTS[int(values["err"])],
        operation=OPERATIONS[int(values["run"])],
        relay=values["k41"] == "1",
    )
