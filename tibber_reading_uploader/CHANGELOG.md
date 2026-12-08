<!-- https://developers.home-assistant.io/docs/add-ons/presentation#keeping-a-changelog -->

## 1.9.0

- Fix: Absturz `'NoneType' object has no attribute 'get'`, wenn Tibber einen Fehler meldet. Die Fehlermeldung von Tibber wird jetzt im Log angezeigt.
- Fix: Das Add-on startet bei Fehlern nicht mehr im Minutentakt neu, sondern versucht es bis zu 8-mal alle 15 Minuten erneut.
- Fix: Dockerfile ließ sich nicht bauen.
- Fix: Image-Pfad zeigt auf `ghcr.io/marvineis`.
- Passwort wird in der Konfiguration verdeckt angezeigt.
- Das Ablesedatum kommt nicht mehr aus `sensor.date_time`. Die Integration „Uhrzeit & Datum“ wird nicht mehr benötigt.
- Neue Option `upload_time` für die tägliche Upload-Uhrzeit.
- Timeouts für alle Anfragen, kaufmännisches Runden des Zählerstands.
- Basis-Image auf Alpine 3.22 aktualisiert, ungenutzte Dateien entfernt.

## 1.2.0

- Add an apparmor profile
- Update to 3.15 base image with s6 v3
- Add a sample script to run as service and constrain in aa profile

## 1.1.0

- Updates

## 1.0.0

- Initial release
