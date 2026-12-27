"""Konstanten der RATIOfresh-Integration."""

DOMAIN = "ratiofresh"

CONF_BAUDRATE = "baudrate"

# 19200 laut Anleitung der RATIOfresh 250/400, 9600 bei einer älteren Ausgabe.
BAUDRATES = [19200, 9600]
DEFAULT_BAUDRATE = 19200

# So lange wartet die Einrichtung auf die erste gültige Zeile (Werkseinstellung: alle 3 s).
PROBE_TIMEOUT = 20

# Ohne gültige Zeile gelten die Werte nach dieser Zeit als veraltet. Bei längerem
# Ausgabeintervall verlängert sich die Frist auf das Vierfache des Intervalls.
MIN_STALE_SECONDS = 30
