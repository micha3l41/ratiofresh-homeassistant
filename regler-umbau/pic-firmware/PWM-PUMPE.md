# Pumpe 1 mit PWM-Eingang (ab Firmware 0.3)

Für eine Hocheffizienzpumpe mit PWM-Eingang, **Profil „Solar“ (iPWM2 / PWM-C)**: ohne Signal steht die Pumpe. Pumpen mit Heizungsprofil (iPWM1 / PWM-A) sind **ungeeignet**, sie laufen ohne Signal mit voller Drehzahl.

## Signal

- PIC-Pin 17 (RC2), 2 kHz, 5 V. Passt zu Wilo Para iPWM2 (90 bis 5000 Hz, High 4 bis 24,5 V, 3,5 bis 10 mA).
- Pumpe aus = 0 %. Leistung 10 bis 100 % wird zu 16 bis 95 % Signal.
- Der 230-V-Ausgang „Pumpe 1“ bleibt in dieser Einstellung aus.

## Zusatzschaltung

Treiber TC4427 (DIP-8, **nicht** TC4426, der dreht das Signal um):

| TC4427 | Verbindung |
|---|---|
| 2 (IN A) | PIC-Pin 17, dazu 10 kΩ nach GND |
| 3 (GND) | PIC-Pin 12 oder 31 |
| 4 (IN B) | GND |
| 6 (VDD) | +5 V, PIC-Pin 11 oder 32, dazu 100 nF direkt nach Pin 3 |
| 7 (OUT A) | über 47 Ω an Pumpe **braun** (PWM-Eingang) |
| 1, 5, 8 | frei |

Pumpe **blau/grau** an GND. **Schwarz** (Rückmeldung) bleibt frei und wird isoliert. Die 10 kΩ halten die Pumpe aus, wenn der PIC fehlt oder neu startet. Signalkabel unter 3 m, getrennt von 230 V führen.

Pin 17 führt auf der Platine nach bisherigem Stand nur zum unbestückten R22. Vor dem Löten nachmessen.

## 230 V

Die Pumpe braucht **Dauerstrom** mit sauberer Netzspannung. Nicht an den getakteten Ausgang „Pumpe 1“ anschließen. Anschluss durch eine Elektrofachkraft.

## Inbetriebnahme

1. Ohne Pumpe: Warmwasser > Pumpe 1 WW = `PWM` (seriell `SET p1m 2`).
2. Test einschalten, Test Pumpe 1 = 50. An OUT A im Mittel etwa 2,5 V messen, bei 0 etwa 0 V.
3. Pumpe anschließen. Bei Test 0 muss sie stehen, auch mit abgezogenem Signalkabel. Läuft sie dann, hat sie das falsche Profil.
4. AUTO, erste Zapfungen mit Thermometer.
5. Schwankt die Temperatur: Kp Warmwasser erhöhen. Bei kleiner Zapfung zu heiß: Adaption 1 und 2 senken.

## Geprüft

PC-Simulation mit angenommener Pumpenkennlinie und gpsim (Signal an Pin 17, 230-V-Ausgang aus). **Nicht** geprüft: echte Pumpe, Treiber und Hydraulik.
