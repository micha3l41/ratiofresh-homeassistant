"""Tests des Parsers. Laufen ohne Home Assistant: pytest tests"""

from datetime import time
import importlib.util
from pathlib import Path
import sys

import pytest

_PATH = Path(__file__).parents[1] / "custom_components" / "ratiofresh" / "parser.py"
_SPEC = importlib.util.spec_from_file_location("ratiofresh_parser", _PATH)
parser = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = parser
_SPEC.loader.exec_module(parser)

LINE = (
    "06 09:35:16 038,8 040,7 032,1 047,3 048,8 222,2 222,2 222,2 "
    "87 69 75 74 132 09 01 95 101 100 003,5 02 081 100 0 0000 013 020"
)


def test_valid_line() -> None:
    reading = parser.parse_line(LINE)
    assert reading.clock == time(9, 35, 16)
    assert reading.setpoint == 38.8
    assert reading.hot_water == 40.7
    assert reading.circulation == 32.1
    assert reading.buffer == 47.3
    assert reading.primary_flow == 48.8
    assert reading.extra_temps == (None, None, None)
    assert reading.adaptation == (87, 69, 75, 74, 132, 9, 1, 95, 101, 100)
    assert (reading.flow, reading.window) == (3.5, 2)
    assert (reading.pump_hot_water, reading.pump_circulation) == (81, 100)
    assert reading.unknown == ("0", "0000", "013", "020")


def test_negative_temperature() -> None:
    assert parser.parse_line(LINE.replace("040,7", "-05,3")).hot_water == -5.3


@pytest.mark.parametrize(
    "line",
    [
        "",
        LINE[:-4],
        LINE[5:],
        LINE + " 1",
        LINE.replace("09:35", "25:35"),
        LINE.replace("081 100", "181 100"),
    ],
)
def test_invalid_line(line: str) -> None:
    with pytest.raises(parser.ParseError):
        parser.parse_line(line)
