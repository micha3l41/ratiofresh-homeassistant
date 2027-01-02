"""Konstanten der RATIOfresh-Integration."""

DOMAIN = "ratiofresh"

CONF_BAUDRATE = "baudrate"
CONF_FIRMWARE = "firmware"

# "auto" erkennt an jeder Zeile, welche Firmware im Regler steckt.
FIRMWARE_AUTO = "auto"

# 19200 laut Anleitung der RATIOfresh 250/400, 9600 bei einer älteren Ausgabe.
BAUDRATES = [19200, 9600]
DEFAULT_BAUDRATE = 19200

# So lange wartet die Einrichtung auf die erste gültige Zeile (Werkseinstellung: alle 3 s).
PROBE_TIMEOUT = 20

# Ohne gültige Zeile gelten die Werte nach dieser Zeit als veraltet. Bei längerem
# Ausgabeintervall verlängert sich die Frist auf das Vierfache des Intervalls.
MIN_STALE_SECONDS = 30

# Neue Firmware: Einstellungen regelmäßig neu lesen, weil sie auch am Regler änderbar sind.
PARAM_REFRESH_SECONDS = 300

# So lange darf die Antwort auf einen Befehl dauern (Schreiben im EEPROM eingerechnet).
REPLY_TIMEOUT = 6
