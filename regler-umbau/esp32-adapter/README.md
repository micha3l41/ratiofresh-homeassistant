# ESP32-S3 statt PIC18F4520

`schaltplan.html` herunterladen und im Browser öffnen: Schaltplan, Steckplatine für den PIC-Sockel, Hauptplatine 100 × 160 mm und Verbindungsliste. Entwurf, nicht aufgebaut. Eine ESPHome-Firmware dazu gibt es noch nicht.

Nachträglich gefunden: Unter dem PIC sitzt der Uhrenbaustein PCF8583 (SCL an PIC-Pin 23, SDA an Pin 24). Der Schaltplan lässt beide Pins offen, die Uhrzeit käme beim ESP32 aus dem Netzwerk.

| Datei | Zweck |
|---|---|
| `gen.py` | erzeugt `schaltplan.html` |
| `route.py`, `sol.json` | Bauteilpositionen und berechnete Drahtwege |
| `verify.py` | prüft Kurzschlüsse, Kreuzungen und Vollständigkeit |
