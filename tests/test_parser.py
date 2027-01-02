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


STATUS = (
    "$S,run=0,mode=1,st=ZAPFEN,err=0,set=47.0,t1=41.8,t2=err,t3=-1.5,t4=41.8,fl=7.9,"
    "p1=100,p2=0,k41=1,slot=4,day=6,time=13:05,clk=1,cal=1"
)


def _sum(text: str) -> str:
    return f"{text}*{parser.checksum(text)}"


def test_new_status() -> None:
    reading = parser.parse_message(_sum(STATUS))
    assert reading.firmware == "new"
    assert (reading.weekday, reading.clock) == (5, time(13, 5))
    assert (reading.hot_water, reading.circulation, reading.buffer) == (41.8, None, -1.5)
    assert (reading.state, reading.fault, reading.relay) == ("tapping", "none", True)


def test_new_messages() -> None:
    assert parser.parse_message("$OK*20") == parser.Reply(None)
    assert parser.parse_message("$V,p1n=2,0,10*4F") == parser.Param("p1n", 2, 0, 10)
    assert parser.parse_message(_sum("$ERR,bereich")).error == "bereich"
    assert parser.parse_message(_sum("$H,GET ALL | S   v0.5")).version == "0.5"


def test_original_via_message() -> None:
    assert parser.parse_message(LINE).firmware == "original"


@pytest.mark.parametrize(
    "line",
    [
        STATUS,
        _sum(STATUS).replace("41.8", "91.8", 1),
        _sum(STATUS.replace("t1=41.8,", "")),
        _sum(STATUS.replace("err=0", "err=9")),
        _sum("$V,ww"),
        "$",
        "$Ü*00",
    ],
)
def test_invalid_new_line(line: str) -> None:
    with pytest.raises(parser.ParseError):
        parser.parse_message(line)
