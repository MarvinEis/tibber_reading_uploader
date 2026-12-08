# Tibber Reading Uploader

Das Add-on liest einmal täglich den Zählerstand aus einem Home-Assistant-Sensor und trägt ihn als Zählerablesung in deinem Tibber-Konto ein. Das ist für Tibber-Kunden ohne Smart Meter oder Pulse gedacht, die ihren Zählerstand sonst von Hand in der App eintragen müssten.

## Voraussetzungen

- Home Assistant OS oder Supervised (Add-ons)
- Ein Tibber-Konto mit Zähler für die Selbstablesung
- Ein Sensor in Home Assistant, der den Zählerstand in kWh liefert

## Konfiguration

| Option | Beschreibung |
| --- | --- |
| `meter_sensor` | Entitäts-ID des Zählerstand-Sensors, z. B. `sensor.stromzaehler_gesamt` |
| `email` | E-Mail-Adresse deines Tibber-Kontos |
| `password` | Passwort deines Tibber-Kontos |
| `upload_time` | Uhrzeit für den täglichen Upload (Ortszeit, `HH:MM`), Standard `01:00` |

Der Wert wird auf ganze kWh gerundet.

## Ablauf

- Beim Start wird der Zählerstand sofort übermittelt, falls heute noch nichts übermittelt wurde.
- Danach jeden Tag zur eingestellten Uhrzeit.
- Schlägt der Upload fehl, versucht es das Add-on bis zu 8-mal im Abstand von 15 Minuten erneut. Der Grund steht im Log.

## Hinweis

Das Add-on nutzt die inoffizielle API der Tibber-App. Ändert Tibber diese, kann der Upload ausfallen, bis das Add-on angepasst ist.
