# RATIOfresh 250 für Home Assistant

Liest die Datenausgabe der Frischwasserstation **Wagner & Co RATIOfresh 250** über die serielle Schnittstelle (RS232) und stellt sie in Home Assistant bereit.

- Einrichtung über die Oberfläche, kein YAML
- Neue Werte sofort nach jeder Datenzeile (ab Werk alle 3 Sekunden)
- Läuft mit dem Originalregler und mit der [neuen PIC-Firmware](regler-umbau/README.md), erkennt den Wechsel selbst
- Originalregler: liest nur mit und sendet nichts. Neue PIC-Firmware: zusätzlich bedienbar
- Verbindet sich nach einer Unterbrechung selbst wieder

> [!NOTE]
> Inoffizielles Projekt ohne Verbindung zum Hersteller. Eine offizielle Beschreibung der Datenzeile ist nicht bekannt. Die Zuordnung der Felder stammt aus dem Vergleich mit dem Regler.

## Voraussetzungen

- Home Assistant 2025.2 oder neuer (getestet mit 2026.10)
- RATIOfresh 250 mit RS232-Schnittstellenkabel
- RS232-Adapter am Home-Assistant-Gerät, zum Beispiel USB-Seriell

## Installation

### Über HACS

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=micha3l41&repository=ratiofresh-homeassistant&category=integration)

1. Öffne HACS und wähle im Menü oben rechts **Benutzerdefinierte Repositories**.
2. Trage `https://github.com/micha3l41/ratiofresh-homeassistant` ein und wähle den Typ **Integration**.
3. Suche nach **RATIOfresh 250** und lade die Integration herunter.
4. Starte Home Assistant neu.

### Von Hand

1. Kopiere `custom_components/ratiofresh` nach `/config/custom_components/ratiofresh`.
2. Starte Home Assistant neu.

## Einrichtung

1. Beende andere Programme, die denselben Anschluss lesen, zum Beispiel einen Serial-Knoten in Node-RED. Nur ein Programm kann ihn zuverlässig nutzen.
2. Öffne **Einstellungen > Geräte & Dienste > Integration hinzufügen** und suche nach **RATIOfresh**.
3. Wähle Anschluss und Baudrate.

| Einstellung | Hinweis |
|---|---|
| Anschluss | Am besten der Pfad unter `/dev/serial/by-id/`. Er bleibt nach einem Neustart gleich. |
| Baudrate | Meist 19200, bei älteren Reglern 9600 |
| Regler-Firmware | „Automatisch erkennen“ passt immer. „Original“ oder „Neue PIC-Firmware“ legt sie fest, Zeilen der anderen werden dann ignoriert. |

Die Einrichtung wartet bis zu 20 Sekunden auf eine gültige Datenzeile. Sind mehrere Adapter angeschlossen, achte darauf, den der Frischwasserstation zu wählen.

Ein serieller Server im Netzwerk geht ebenfalls, zum Beispiel mit `socket://192.168.1.50:8899`.

**Virtuelle Maschine (etwa Proxmox):** Reiche den USB-Adapter an die VM von Home Assistant durch. Danach erscheint er in der Auswahl.

## Entitäten

| Entität | Einheit | Feld |
|---|---|---|
| Warmwasser Soll | °C | 3 |
| Warmwasser T1 | °C | 4 |
| Zirkulation T2 | °C | 5 |
| Speicher T3 | °C | 6 |
| Primärvorlauf T4 | °C | 7 |
| Zapfmenge | l/min | 21 |
| Zapfung | an/aus | 21 |
| Zapffenster | 1–10 | 22 |
| Warmwasserpumpe, Leistung und Betrieb | %, an/aus | 23 |
| Zirkulationspumpe, Leistung und Betrieb | %, an/aus | 24 |
| Adaption Fenster 01–10 (Diagnose) | – | 11–20 |
| Abweichung Regleruhr (Diagnose) | min | 2 |

Ab Werk deaktiviert sind die Fühler der Felder 8–10 und die Felder 25–28, deren Bedeutung unbekannt ist.

**Warmwasser Soll** kann unter dem Wert im Reglermenü liegen. In den bisherigen Aufzeichnungen lag das Feld bei kühlem Speicher immer 10 K unter dem Primärvorlauf.

## Originalregler und neue PIC-Firmware

Tausche den PIC bei gezogenem Netzstecker. An Home Assistant ist nichts umzustellen: Die Integration erkennt an jeder Zeile, welche Firmware läuft, und zeigt sie unter **Regler-Firmware** an. Die Entitäten der Tabelle oben behalten Namen und Verlauf.

Nur mit der neuen PIC-Firmware gibt es außerdem:

| Entität | Art | Wert im Regler |
|---|---|---|
| Automatikbetrieb | Schalter | `mode` |
| Zirkulation freigegeben | Schalter | `p2m` |
| Zirkulation Modus (Dauernd, Zeitprogramm) | Auswahl | `cmode` |
| Warmwasser Sollwert | Zahl | `ww` |
| Standby Sollwert | Zahl | `sby` |
| Zirkulation Vorlauf Sollwert | Zahl | `zvl` |
| Zirkulation Rücklauf Maximum | Zahl | `rlmax` |
| Warmwasserpumpe Nachlauf (ab Firmware 0.5) | Zahl | `p1n` |
| Regleruhr stellen | Taster | `day`, `time` |
| Zustand, Störung, Störungsursache, Betriebszustand, Relais K41 | nur Anzeige | Statuszeile |
| Warmwasserpumpe Ansteuerung, Warmwasser Abschaltung | nur Anzeige | `p1m`, `lim` |

- Nach dem Wechsel zurück auf den Originalregler sind sie „nicht verfügbar“ und kommen mit der neuen Firmware wieder.
- Pumpenansteuerung, Abschalttemperatur, Desinfektion, Kalibrierung und Testmodus sind absichtlich nur am Regler änderbar.
- Steht „Warmwasserpumpe Ansteuerung“ auf **Ein/Aus**, regelt der Regler die Temperatur nicht. Warmwasser Sollwert, Standby und Zirkulation Vorlauf haben dann keine Wirkung.
- **Automatikbetrieb** startet die Pumpe in der angezeigten Ansteuerung. Hat die Pumpe eine eigene Elektronik, muss dort **Ein/Aus** stehen, nicht „Automatik (getaktet)“.
- Zum Bedienen muss die Sendeleitung des Adapters (TX) am Regler (R) angeschlossen sein. Zum Mitlesen reicht die andere Leitung. Ein CP2102 mit 3,3 V braucht dafür einen Pegelwandler auf 5 V, siehe [PIC-Firmware](regler-umbau/pic-firmware/README.md).
- Jede Änderung wird im EEPROM des PIC gespeichert. Ändere die Werte nicht laufend per Automation.
- Am Regler geänderte Werte erscheinen nach höchstens fünf Minuten.

## Aufbau der Datenzeile (Originalregler)

8 Datenbits, keine Parität, 1 Stoppbit. Eine Zeile hat 28 Felder, getrennt durch Leerzeichen:

```text
06 09:35:16 038,8 040,7 032,1 047,3 048,8 222,2 222,2 222,2 87 69 75 74 132 09 01 95 101 100 003,5 02 081 100 0 0000 013 020
```

| Feld | Beispiel | Bedeutung |
|---|---|---|
| 1 | `06` | Wochentag, vermutlich Montag = 0 |
| 2 | `09:35:16` | Uhrzeit des Reglers |
| 3–7 | `038,8` … `048,8` | Temperaturen, siehe oben |
| 8–10 | `222,2` | Kein Fühler angeschlossen oder Fühler defekt |
| 11–20 | `87` … `100` | Adaptionswerte der zehn Zapffenster |
| 21 | `003,5` | Zapfmenge in l/min |
| 22 | `02` | Aktuelles Zapffenster |
| 23 | `081` | Leistung der Warmwasserpumpe in % |
| 24 | `100` | Leistung der Zirkulationspumpe in % |
| 25–28 | `0 0000 013 020` | Unbekannt |

Du kennst die Bedeutung der Felder 25–28? Dann eröffne gern ein [Issue](https://github.com/micha3l41/ratiofresh-homeassistant/issues).

## Fehlersuche

| Problem | Lösung |
|---|---|
| Anschluss lässt sich nicht öffnen | Prüfe, ob der Adapter vorhanden ist und kein anderes Programm ihn nutzt. |
| Keine gültige Datenzeile | Probiere die andere Baudrate. Prüfe Kabel und RS232-Intervall am Regler. |
| Entitäten „nicht verfügbar“ | Seit mindestens 30 Sekunden kam keine gültige Zeile. Prüfe Kabel und Adapter. |
| „Der Regler hat nicht geantwortet“ | Nur neue Firmware: Die Sendeleitung zum Regler fehlt oder ist vertauscht. |
| Temperatur „unbekannt“ | Der Regler meldet 222,2: Fühler fehlt oder ist defekt. |

Für die Rohdaten aktivierst du bei der Integration **Debug-Protokollierung aktivieren**. Jede Zeile erscheint dann als `Empfangen: …` im Protokoll.

## Quellen

Anleitungen zur RATIOfresh 250/400:

- [Technische Information und Montageanleitung, Wagner Solar](https://downloadcenter.wagner-solar.com/download.php?c_download=168&c_event=download&ticket=) (PDF, Deutsch): Schnittstelle mit 19200 bit/s, Anzeigemenü, Bedeutung von 222 °C, Zapffenster
- [Technische Information und Montageanleitung, ältere Ausgabe](https://www.solarplanet.de/PDFs/RATIOfreshMATI.pdf) (PDF, Deutsch): Schnittstelle mit 9600 bit/s, Fühler
- [Technische Information, Ausgabe 2012](http://www.solarcon.net/sale/ratiofresh.pdf) (PDF, Deutsch): Nennzapfleistung
- [Technical Information / Installation Instructions](https://manualmachine.com/wagnerco/ratiofresh400/22107233-technical-information-installation-instructions) (Englisch): Adaptionswerte, Pumpen, RS232-Intervall
- [Installation Instructions, weitere Fundstelle](https://manuals.online/wagner-and-co/water-heater/ratiofresh-250/manual/1k8x3) (Englisch): Standby und Zirkulation

Aufbau des Repositorys:

- [HACS: Integration veröffentlichen](https://www.hacs.xyz/docs/publish/integration/)
- [HACS: GitHub Action](https://www.hacs.xyz/docs/publish/action/)

Keine dieser Anleitungen beschreibt die Reihenfolge der Felder in der Datenzeile. Sie wurde an einem Gerät ermittelt.

## Lizenz

[MIT](LICENSE)
