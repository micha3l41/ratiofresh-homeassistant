# Firmware mit dem PICkit 4 brennen

Gebraucht werden: PICkit 4 mit USB-Kabel, ein **neuer** PIC18F4620-I/P oder PIC18F4520-I/P, Steckbrett, Steckdrähte, 1 × 10 kOhm, 2 × 100 nF.

> [!CAUTION]
> Den Original-PIC nie programmieren oder löschen. Immer auf dem Steckbrett brennen, nie in der Reglerplatine.

## 1. Software installieren

1. [MPLAB X IDE](https://www.microchip.com/en-us/tools-resources/develop/mplab-x-ide) herunterladen (kostenlos, Windows, macOS oder Linux). Das Brennprogramm **MPLAB IPE** ist darin enthalten.
2. Installieren. Bei der Auswahl genügen **MPLAB IPE** und **8-bit MCUs**. Ein Compiler (XC8) ist nicht nötig.
3. PICkit 4 per USB anschließen. Die Treiber kommen mit der Installation.

## 2. Chip auf dem Steckbrett verdrahten

USB dabei noch abziehen. PIC-Pin 1 liegt links oben, wenn die Kerbe nach oben zeigt. Pin 1 am PICkit ist mit einem Dreieck markiert.

| PICkit 4 | Signal | PIC-Pin |
|---|---|---|
| 1 | MCLR/VPP | 1 |
| 2 | VDD | 11 **und** 32 |
| 3 | GND | 12 **und** 31 |
| 4 | PGD | 40 |
| 5 | PGC | 39 |
| 6, 7, 8 | – | frei lassen |

Zusätzlich: 10 kOhm zwischen Pin 1 und VDD, je 100 nF zwischen 11 und 12 sowie 31 und 32. An PGD und PGC kommt sonst nichts. Ein Quarz ist zum Brennen nicht nötig.

## 3. Brennen

1. **MPLAB IPE** starten, nicht die IDE.
2. **Device:** `PIC18F4620` (oder `PIC18F4520`) eintragen, **Apply**.
3. **Settings > Advanced Mode**, Passwort `microchip`, **Log on**.
4. Links **Power** öffnen: VDD auf **5.0** stellen und **Power Target Circuit from Tool** einschalten.
5. Links **Operate** öffnen. **Tool:** PICkit 4 wählen, **Connect**. Beim ersten Mal kann das Programm die Firmware des PICkit aktualisieren. Dabei nicht abziehen.
6. Im Ausgabefenster muss der Chip erkannt werden. Kommt eine Meldung zu **Device ID**, nicht weitermachen, sondern die Verdrahtung prüfen.
7. **Hex File > Browse:** passende Datei aus dem Ordner `hex` wählen.
8. **Program** klicken, danach **Verify**. Beides muss ohne Fehler enden.
9. **Disconnect**, USB abziehen, erst dann den Chip herausnehmen.

Menünamen können je nach Version leicht abweichen.

## Wenn es nicht klappt

| Meldung | Ursache |
|---|---|
| Target device was not found / Device ID | Drähte vertauscht, nur ein VDD- oder GND-Pin verbunden, falscher Chip gewählt |
| Target voltage nicht erkannt | „Power Target Circuit from Tool“ ist aus |
| Verify-Fehler | Drähte kürzer machen (unter 15 cm), 100 nF prüfen |
| HEX passt nicht | HEX-Datei und gewählter Chip stimmen nicht überein |

## Optional: Original-PIC sichern

Gleiche Verdrahtung, Device `PIC18F4520`, **keine** HEX-Datei laden. Nur **Read** klicken, nie Program oder Erase. Danach den gelesenen Inhalt als HEX-Datei exportieren. Stehen überall Nullen, ist der Chip auslesegeschützt und lässt sich nicht kopieren.

## Danach

Weiter mit „Vor dem Chipwechsel vom Original notieren“ und „Inbetriebnahme“ in der [README](README.md).

## Update einer älteren Version (0.2 bis 0.4)

Vor dem Programmieren in der IPE „Preserve EEPROM“ einschalten (Advanced Mode). Dann bleiben Kalibrierung und Einstellungen erhalten. Ohne diese Option ist neu zu kalibrieren, und „Pumpe 1 WW“ steht wieder auf AUTO (getaktet). Bei einer Pumpe mit eigener Elektronik vor dem Anstecken auf EIN/AUS stellen.
