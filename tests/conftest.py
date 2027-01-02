"""Gemeinsame Vorbereitung. Ohne Home Assistant laufen nur die Parser-Tests."""

import importlib.util

collect_ignore = (
    []
    if importlib.util.find_spec("pytest_homeassistant_custom_component")
    else ["test_integration.py"]
)
