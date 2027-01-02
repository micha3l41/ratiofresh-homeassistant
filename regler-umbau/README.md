# Umbau des Reglers der RATIOfresh 250

Unterlagen zum Ersatz der Originalsoftware auf der Reglerplatine novatec MDSL0729 V2.0. Es gibt zwei Wege:

| Ordner | Inhalt | Stand |
|---|---|---|
| [pic-firmware](pic-firmware/README.md) | Neue Firmware für den vorhandenen PIC-Sockel, fertige HEX-Dateien, Quellcode, Simulation, [Brennanleitung](pic-firmware/FLASHEN.md), [PWM-Pumpe](pic-firmware/PWM-PUMPE.md) | **bevorzugt**, Entwurf 0.5, auf der echten Platine noch nicht getestet |
| [esp32-adapter](esp32-adapter/README.md) | Schaltplan und Lochrasterpläne, um den PIC durch einen ESP32-S3 zu ersetzen | Alternative, nicht aufgebaut |

> [!WARNING]
> Auf der Reglerplatine liegen 230 V. Arbeiten nur bei gezogenem Netzstecker. Eine fehlerhafte Regelung kann Verbrühungen verursachen, ein thermostatischer Verbrühschutz im Warmwasser bleibt nötig.

Die Home-Assistant-Integration in diesem Repository versteht ab Version 1.1.0 beide Firmwares und erkennt den Wechsel selbst, siehe [README](../README.md#originalregler-und-neue-pic-firmware).
