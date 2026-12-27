"""Zerlegt eine Datenzeile des RATIOfresh-Reglers. Ohne Abhängigkeit zu Home Assistant."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import time
import re

FIELD_COUNT = 28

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
    weekday: int  # Feld 1
    clock: time  # Feld 2
    setpoint: float | None  # Feld 3
    hot_water: float | None  # Feld 4, T1
    circulation: float | None  # Feld 5, T2
    buffer: float | None  # Feld 6, T3
    primary_flow: float | None  # Feld 7, T4
    extra_temps: tuple[float | None, ...]  # Felder 8-10
    adaptation: tuple[int, ...]  # Felder 11-20
    flow: float  # Feld 21, l/min
    window: int  # Feld 22
    pump_hot_water: int  # Feld 23, %
    pump_circulation: int  # Feld 24, %
    unknown: tuple[str, ...]  # Felder 25-28, Bedeutung ungeklärt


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
