# Ratiofresh 250: neue Firmware für den PIC18F4520

Version 0.5, Entwurf. Platine novatec MDSL0729 V2.0.

**Stand der Prüfung:** 155 Prüfungen der Regelung, Bedienung und Schutzfunktionen laufen in einer PC-Simulation fehlerfrei. Zusätzlich lief die fertige HEX-Datei im PIC-Simulator gpsim: Display, Tasten, serieller Empfang und Ausgabe, Analogeingang, Kalibrierung, Durchfluss, Lesen und Stellen des Uhrenbausteins (mit einem Speicherbaustein an derselben Adresse), Pumpentakt und Übertemperatur-Abschaltung arbeiten dort richtig. **Nicht** geprüft ist das Programm auf der echten Platine, ebenso der echte PCF8583. Die Pinbelegung stammt aus Fotos und Messungen.

## Sicherheit

- Nie den Original-PIC überschreiben. Immer einen neuen PIC18F4520-I/P verwenden.
- PIC nur bei gezogenem Netzstecker wechseln. Kerbe zeigt zum Flachbandstecker.
- Die Software ersetzt keinen Verbrühschutz. Ein thermostatischer Mischer im Warmwasser bleibt nötig.
- Erster Start mit **abgezogenen Pumpensteckern**.

## Brennen

Im Ordner `hex` liegen zwei fertige Dateien. Die Datei muss zum Chip passen:

| Chip | Datei | Programmspeicher |
|---|---|---|
| PIC18F4520-I/P | `ratiofresh-PIC18F4520.hex` | 32 KB, 154 Byte frei (voll) |
| PIC18F4620-I/P (gleiche Pins) | `ratiofresh-PIC18F4620.hex` | 64 KB, rund die Hälfte frei |

Schritt für Schritt mit dem PICkit 4: [FLASHEN.md](FLASHEN.md)

Die Konfigurationsbits stehen in der HEX-Datei. Selbst übersetzen: `make SDCC=/pfad/sdcc CHIP=18f4520` mit SDCC 4.5 samt PIC16-Port (so heißt dort der PIC18-Teil). Der Quellcode ist auch für XC8 vorbereitet, damit aber nicht getestet.

## Vor dem Chipwechsel vom Original notieren

- MAX. ZAPFMENGE, falls im Menü vorhanden
- Adaptionswerte nur zur Information. Die Werte des Originals (Felder 11 bis 20, im Beispiel `87 69 75 74 132 09 …`) steigen nicht an und gehen über 100. Sie haben offenbar eine andere Bedeutung und werden **nicht** übernommen.
- Alle Sollwerte und Schaltzeiten
- Direkt vor dem Wechsel: die angezeigten Temperaturen T1 bis T4

## Inbetriebnahme

1. Neuer PIC, Pumpenstecker ab, Display angeschlossen. Anzeige: `KAL!`, rote LED an, Pumpen gesperrt.
2. Menü > Test/Simulation > Betrieb/Test = Test. Rohwerte T1 bis T4, Impulse E1/E2, LEDs und Relais prüfen. Wasser zapfen: Zählt E2 statt E1, dann Service > Zaehler an E = 2.
3. **Kalibrieren** mit den notierten Werten, solange sich die Temperaturen kaum geändert haben:
   Kal. Fuehler T auf den kältesten Fühler (meist 2), Punkt 1 kalt = notierter Wert.
   Kal. Fuehler T auf den wärmsten Fühler (meist 3), Punkt 2 warm = notierter Wert.
   Die Punkte müssen mindestens 15 K auseinanderliegen. Danach T1 bis T4 mit den Notizen vergleichen, Abweichungen unter Service > Korrektur T1 bis T4 ausgleichen.
4. Max. Zapfung eintragen. Die Adaptionswerte der neuen Firmware zunächst auf Vorgabe lassen (8 bis 71 %, ansteigend). Der Regler gleicht Abweichungen aus.
5. Netz ab, nur Pumpe 2 anstecken, im Testmodus prüfen. Danach Pumpe 1 (im Test höchstens 30 s am Stück).
6. Betriebsart AUTO. Erste Zapfungen mit Thermometer und ohne Personen unter der Dusche.

## Tasten

| Taste | kurz | halten |
|---|---|---|
| links / rechts | blättern, beim Ändern minus / plus | schneller |
| Mitte | hinein, ändern, speichern | zurück, verwerfen |

Ohne Eingabe geht es nach 2 Minuten zurück zur Anzeige. Uhrzeit und Wochentag einmal stellen. Die Uhr (PCF8583 unter dem PIC) läuft bei Stromausfall nur mit gutem Pufferakku weiter. Ohne ihn zeigt die Uhrseite nach einem Stromausfall `?`, dann neu stellen.

## Pumpe 1: getaktet, PWM oder nur EIN/AUS

`Pumpe 1 WW` kennt vier Stellungen: AUS, AUTO (Pakettakt über den 230-V-Ausgang, nur für Pumpen ohne Elektronik) und PWM (Signal an Pin 17 für Pumpen mit PWM-Eingang, Solarprofil). Anschluss: [PWM-PUMPE.md](PWM-PUMPE.md)

**EIN/AUS** (`SET p1m 3`) ist für Pumpen mit eigener Elektronik ohne PWM-Eingang, zum Beispiel Wilo Yonos PICO plus. Der 230-V-Ausgang wird nie getaktet, nur ein- und ausgeschaltet:

- Pumpe ein bei Zapfung. Nach dem Zapfende läuft sie noch „P1 Nachlauf“ weiter (Warmwasser-Menü, 0 bis 10 min, Vorgabe 2, `SET p1n 2`), die Anzeige zeigt dann STANDBY. Jede neue Zapfung startet die Zeit neu. Der Nachlauf endet früher, wenn T1 bis auf 3 K an die WW Abschaltung kommt. **Die Warmwassertemperatur wird nicht geregelt**, sie folgt dem Speicher. Ein thermostatischer Mischer im Warmwasser-Ausgang ist zwingend.
- Über der WW Abschaltung geht die Pumpe aus und frühestens nach 3 Minuten wieder an. So lange wird das Wasser kühler. Abhilfe: Speicher kühler oder kleinere Stufe an der Pumpe.
- Zirkulation: beide Pumpen laufen, bis der Rücklauf-Sollwert erreicht ist. Start frühestens 30 Minuten nach dem letzten Lauf von Pumpe 1. P1 Minimum, Zirk. Vorlauf und Adaption haben keine Wirkung.
- Kein Standby-Betrieb. Desinfektion in dieser Stellung nicht verwenden.
- Wilo lässt höchstens 100 Schaltungen in 24 Stunden zu. Jede Zapfung zählt, die Firmware begrenzt die Zahl der Zapfungen nicht.

## Testmodus und Simulation

- **Test:** Pumpen 0 bis 100 %, K41 und LEDs von Hand. Automatik aus. Endet nach 10 Minuten ohne Eingabe.
- **Simulation:** Temperaturen und Zapfmenge eingeben, die Regelung rechnet, Pumpen und Relais bleiben aus. Endet nach 60 Minuten ohne Eingabe.

## Serielle Schnittstelle (19200 Baud, 8N1)

Jeder Wert aus dem Menü ist auch seriell erreichbar. Zeilenende CR oder LF.

| Befehl | Wirkung |
|---|---|
| `?` | Hilfe |
| `S` | Statuszeile sofort |
| `GET ALL` / `GET ww` | Werte mit Grenzen |
| `SET ww 47` | Wert setzen |
| `SET run 1`, `SET tp2 30`, `SET run 0` | Test ein, Pumpe 2 auf 30 %, Test aus |
| `SET csens 2`, `SET cp1 205` | Kalibrierpunkt 1: Fühler T2 hat 20,5 °C |
| `SET time 845`, `SET day 5` | 14:05 Uhr (Minuten seit Mitternacht), Freitag |

Temperaturen mit einer Nachkommastelle (`cp1`, `cp2`, `st1` bis `st4`, `of1` bis `of4`) und `sfl` werden mal 10 eingegeben.
Antwort `$OK` oder `$ERR,...`. Ausgaben enden mit `*HH` (XOR aller Zeichen davor). Bei Befehlen ist die Prüfsumme freiwillig, wird aber geprüft, wenn sie da ist. Die Datenzeile hat ein **neues Format**. Node-RED und die Home-Assistant-Integration `ratiofresh` in diesem Repository lesen nur das Originalformat und müssen angepasst werden:

`$S,run=0,mode=1,st=ZAPFEN,err=0,set=47.0,t1=46.9,t2=14.1,t3=65.0,t4=62.3,fl=8.0,p1=29,p2=0,k41=0,slot=5,day=5,time=14:05,clk=1,cal=1*HH`

Fehler `err`: 0 ok, 1 nicht kalibriert, 2 Fühler T1, 3 Fühler T2, 4 Warmwasser zu heiß, 5 Speicher kalt, 6 Desinfektion nicht erreicht.

**Anschluss CP2102:** RXD an T, GND an GND. Lesen geht direkt. Zum **Schreiben** muss TXD über einen Pegelwandler 3,3 V auf 5 V an R, denn der PIC verlangt für ein sicheres High etwa 4 V.

## Schutzfunktionen

- Ohne Kalibrierung keine Automatik. Nach Werkseinstellung ist neu zu kalibrieren.
- Fühler T1 defekt: Pumpe 1 und 2 aus. T2 defekt: keine Zirkulation.
- Warmwasser über Abschaltwert (Vorgabe 60 °C): Pumpe 1 aus, frei erst 5 K darunter. Nur in der Desinfektion liegt die Grenze höher.
- Mehr als 5 K über Sollwert: Pumpe 1 sofort aus.
- Hängt das Programm 0,5 s, schaltet der Interrupt beide Pumpen aus, nach 1 s startet der Watchdog neu.
- Einstellungen und Kalibrierung aus Version 0.2 bis 0.4 bleiben beim Update gültig, wenn das EEPROM beim Brennen erhalten wird.
- Einstellungen liegen doppelt mit Prüfsumme im internen EEPROM. Das alte EEPROM 24LC256 und der freie Speicher im Uhrenbaustein werden nicht angefasst.
- Takt ist der vorhandene 8-MHz-Resonator. Schwingt er nicht, startet das Programm nicht und die Pumpen bleiben aus.

## Unterschiede zum Original

- Die Regelung ist nach der Anleitung nachgebaut, die Formeln sind eigene. Adaptionswerte werden nicht automatisch gelernt, ein Regler gleicht Abweichungen aus.
- Während einer Zapfung pausiert die Zirkulation. In der Desinfektion gilt beim Zapfen der normale Sollwert, trotzdem können die Leitungen heiß sein.
- Drei Zeitfenster je Mo-Fr und Sa-So statt vier, keine Sprachauswahl.
- Die Umrechnung der Fühler ist linear angenommen. Weicht ein mittlerer Wert deutlich ab, muss die Kennlinie angepasst werden.

## PC-Simulation

`cd sim && make` (benötigt gcc).
