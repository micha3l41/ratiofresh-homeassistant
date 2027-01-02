"""Integration an einem Pseudo-Anschluss: Originalzeilen und echte PIC-Firmware.

Braucht pytest-homeassistant-custom-component, pyserial und gcc.
"""

import asyncio
import os
from pathlib import Path
import shutil
import subprocess
import threading
import time
import tty

from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ratiofresh.diagnostics import async_get_config_entry_diagnostics

ROOT = Path(__file__).parents[1]
SIM = ROOT / "regler-umbau" / "pic-firmware"
LINE = (
    "06 09:35:16 038,8 040,7 032,1 047,3 048,8 222,2 222,2 222,2 "
    "87 69 75 74 132 09 01 95 101 100 003,5 02 081 100 0 0000 013 020"
)

pytestmark = pytest.mark.skipif(not shutil.which("gcc"), reason="gcc fehlt")


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations, socket_enabled):
    """Eigene Integration zulassen."""


@pytest.fixture(scope="session")
def sim_binary(tmp_path_factory):
    target = tmp_path_factory.mktemp("sim") / "firmware_sim"
    sources = [
        str(path) for path in (SIM / "src").glob("*.c") if path.name != "hal_pic.c"
    ]
    subprocess.run(
        ["gcc", "-DSIMULATION", "-o", target, *sources, SIM / "sim" / "hal_pc.c",
         ROOT / "tests" / "firmware_sim.c", f"-I{SIM / 'src'}", f"-I{SIM / 'sim'}"],
        check=True,
    )  # fmt: skip
    return target


class Controller:
    """Regler am Pseudo-Anschluss, dessen PIC sich tauschen lässt."""

    def __init__(self, sim) -> None:
        self._sim = sim
        self.master, slave = os.openpty()
        tty.setraw(slave)
        self._slave = slave
        self.port = os.ttyname(slave)
        self.received = b""
        self._process = None
        self._stop = None

    def original(self) -> None:
        self.off()
        self._stop = stop = threading.Event()
        os.set_blocking(self.master, False)

        def run() -> None:
            while not stop.wait(0.1):
                os.write(self.master, LINE.encode() + b"\r\n")
                try:
                    self.received += os.read(self.master, 999)
                except BlockingIOError:
                    pass

        self._thread = threading.Thread(target=run)
        self._thread.start()

    def new(self) -> None:
        self.off()
        self._process = subprocess.Popen(
            [self._sim, str(self.master)], stdin=subprocess.PIPE, pass_fds=[self.master]
        )

    def control(self, text: str) -> None:
        self._process.stdin.write(text.encode() + b"\n")
        self._process.stdin.flush()

    def off(self) -> None:
        if self._process:
            self._process.stdin.close()
            self._process.wait()
            self._process = None
        if self._stop:
            self._stop.set()
            self._thread.join()
            self._stop = None

    def close(self) -> None:
        self.off()
        os.close(self._slave)
        os.close(self.master)


@pytest.fixture
def controller(sim_binary):
    item = Controller(sim_binary)
    yield item
    item.close()


async def until(hass, condition, timeout=12):
    end = time.monotonic() + timeout
    while not condition():
        assert time.monotonic() < end, "Zeit abgelaufen"
        await asyncio.sleep(0.05)
    await hass.async_block_till_done()


async def setup(hass, controller, **data):
    await hass.config.async_set_time_zone("Europe/Berlin")
    entry = MockConfigEntry(
        domain="ratiofresh",
        title="RATIOfresh 250",
        data={"port": controller.port, "baudrate": 19200, **data},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    return entry


def value(hass, entry, platform, key):
    entity_id = er.async_get(hass).async_get_entity_id(
        platform, "ratiofresh", f"{entry.entry_id}_{key}"
    )
    state = hass.states.get(entity_id) if entity_id else None
    return state.state if state else None


def entity(hass, entry, platform, key):
    return er.async_get(hass).async_get_entity_id(
        platform, "ratiofresh", f"{entry.entry_id}_{key}"
    )


async def call(hass, entry, platform, service, key, **data):
    await hass.services.async_call(
        platform, service, {"entity_id": entity(hass, entry, platform, key), **data}, blocking=True
    )


async def test_original(hass, controller):
    """Alter Eintrag ohne Firmware-Angabe: alles wie bisher, nichts wird gesendet."""
    controller.original()
    entry = await setup(hass, controller)
    await until(hass, lambda: value(hass, entry, "sensor", "hot_water") == "40.7")
    assert value(hass, entry, "sensor", "firmware") == "original"
    assert value(hass, entry, "sensor", "adaptation_5") == "132"
    assert value(hass, entry, "sensor", "window") == "2"
    assert entity(hass, entry, "sensor", "field_25")
    assert not entity(hass, entry, "number", "hot_water_target")
    assert not entity(hass, entry, "sensor", "state")
    with pytest.raises(HomeAssistantError):
        await entry.runtime_data.async_set_param("ww", 50)
    await asyncio.sleep(1)
    assert controller.received == b""
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_new(hass, controller):
    """Lesen, Bedienen, Fehler und Uhr mit der echten Firmware."""
    controller.new()
    entry = await setup(hass, controller)
    await until(hass, lambda: value(hass, entry, "number", "hot_water_target") == "47")
    await until(hass, lambda: value(hass, entry, "sensor", "adaptation_10") == "71")
    assert value(hass, entry, "sensor", "firmware") == "new"
    assert value(hass, entry, "sensor", "state") == "off"
    assert value(hass, entry, "sensor", "setpoint") == "unknown"
    assert value(hass, entry, "sensor", "pump_hot_water_mode") == "auto"
    assert value(hass, entry, "number", "pump_overrun") == "2"
    assert value(hass, entry, "binary_sensor", "fault") == "off"
    assert value(hass, entry, "sensor", "clock_deviation") == "unknown"
    assert not entity(hass, entry, "sensor", "field_25")
    [device] = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    assert device.sw_version == "0.5"

    await call(hass, entry, "number", "set_value", "hot_water_target", value=50)
    assert value(hass, entry, "number", "hot_water_target") == "50"
    with pytest.raises(HomeAssistantError) as err:
        await call(hass, entry, "number", "set_value", "hot_water_target", value=58)
    assert err.value.translation_key == "out_of_range"
    assert value(hass, entry, "number", "hot_water_target") == "50"
    await call(hass, entry, "select", "select_option", "circulation_mode", option="schedule")
    await call(hass, entry, "switch", "turn_off", "circulation_enabled")
    await call(hass, entry, "switch", "turn_on", "automatic")
    await call(hass, entry, "button", "press", "sync_clock")
    await until(hass, lambda: value(hass, entry, "sensor", "clock_deviation") in ("-1", "0", "1"))

    controller.control("flow 6")
    await until(hass, lambda: value(hass, entry, "sensor", "state") == "tapping")
    assert value(hass, entry, "binary_sensor", "tapping") == "on"
    assert value(hass, entry, "sensor", "setpoint") == "50.0"
    controller.control("broken 1")
    await until(hass, lambda: value(hass, entry, "sensor", "fault") == "sensor_t1")
    assert value(hass, entry, "binary_sensor", "fault") == "on"
    assert value(hass, entry, "sensor", "hot_water") == "unknown"

    # Vom Regler selbst gelesen, nicht nur angenommen
    entry.runtime_data.params.clear()
    entry.runtime_data._params_requested = time.monotonic() - 9999
    await until(hass, lambda: len(entry.runtime_data.params) == 82)
    params = entry.runtime_data.params
    assert [params[key].value for key in ("ww", "cmode", "p2m", "mode")] == [50, 1, 0, 1]
    assert (await async_get_config_entry_diagnostics(hass, entry))["version"] == "0.5"
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_swap(hass, controller):
    """PIC im laufenden Betrieb tauschen, hin und zurück."""
    controller.original()
    entry = await setup(hass, controller, firmware="auto")
    await until(hass, lambda: value(hass, entry, "sensor", "hot_water") == "40.7")
    same = entity(hass, entry, "sensor", "hot_water")
    controller.new()
    await until(hass, lambda: value(hass, entry, "switch", "automatic") == "off")
    assert entity(hass, entry, "sensor", "hot_water") == same
    assert value(hass, entry, "sensor", "hot_water") != "40.7"
    controller.original()
    await until(hass, lambda: value(hass, entry, "sensor", "firmware") == "original")
    assert value(hass, entry, "sensor", "hot_water") == "40.7"
    assert value(hass, entry, "switch", "automatic") == "unavailable"
    controller.received = b""
    await asyncio.sleep(1)
    assert controller.received == b""
    controller.new()
    await until(hass, lambda: value(hass, entry, "switch", "automatic") == "off")
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_silent_controller(hass, controller, monkeypatch):
    """Keine Antwort auf Befehle: verständlicher Fehler statt Hänger."""
    controller.new()
    entry = await setup(hass, controller)
    await until(hass, lambda: value(hass, entry, "number", "hot_water_target") == "47")
    monkeypatch.setattr("custom_components.ratiofresh.coordinator.REPLY_TIMEOUT", 0.2)
    monkeypatch.setattr(entry.runtime_data._reader, "send", lambda command: None)
    with pytest.raises(HomeAssistantError) as err:
        await call(hass, entry, "number", "set_value", "hot_water_target", value=45)
    assert err.value.translation_key == "no_reply"
    assert value(hass, entry, "number", "hot_water_target") == "47"
    assert await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.parametrize(
    ("firmware", "error"), [("auto", None), ("new", None), ("original", "no_data")]
)
async def test_flow(hass, controller, monkeypatch, firmware, error):
    """Einrichtung mit der neuen Firmware und anschließendes Umstellen."""
    monkeypatch.setattr("custom_components.ratiofresh.config_flow.PROBE_TIMEOUT", 4)
    controller.new()
    result = await hass.config_entries.flow.async_init("ratiofresh", context={"source": "user"})
    data = {"port": controller.port, "baudrate": "19200", "firmware": firmware}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], data)
    if error:
        assert result["errors"] == {"base": error}
        return
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    entry = result["result"]
    controller.original()
    result = await hass.config_entries.flow.async_init(
        "ratiofresh", context={"source": "reconfigure", "entry_id": entry.entry_id}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {**data, "firmware": "original"}
    )
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.data["firmware"] == "original"
    assert entry.state is ConfigEntryState.LOADED
    await until(hass, lambda: value(hass, entry, "sensor", "hot_water") == "40.7")
    assert await hass.config_entries.async_unload(entry.entry_id)
