"""Einmaliger Upload des Zählerstands zu Tibber.

Exit-Codes (vom run-Skript ausgewertet):
  0 = erfolgreich
  1 = vorübergehender Fehler, später erneut versuchen
  2 = Konfigurationsfehler, erneutes Versuchen bringt nichts
"""
import logging
import os
import sys

from hass_interactions import HASSError, HASSInteractions
from tibber_api import TibberClient, TibberError, get_tibber_token
from uploader import TibberUploader

EXIT_OK = 0
EXIT_RETRY = 1
EXIT_CONFIG = 2

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)
logger = logging.getLogger("tibber_reading_uploader")


def main() -> int:
    email = os.getenv("EMAIL")
    password = os.getenv("PASSWORD")
    meter_sensor = os.getenv("METER_SENSOR")
    supervisor_token = os.getenv("SUPERVISOR_TOKEN")

    missing = [
        name
        for name, value in (("email", email), ("password", password), ("meter_sensor", meter_sensor))
        if not value
    ]
    if missing:
        logger.error("Fehlende Einstellungen in der Add-on-Konfiguration: %s", ", ".join(missing))
        return EXIT_CONFIG
    if not supervisor_token:
        logger.error("SUPERVISOR_TOKEN fehlt – läuft das Skript als Home-Assistant-Add-on?")
        return EXIT_CONFIG

    hass = HASSInteractions(supervisor_token)
    try:
        meter_reading = hass.get_meter_reading(meter_sensor)
    except HASSError as e:
        logger.error("%s", e)
        return EXIT_RETRY
    logger.info("Zählerstand aus %s: %s", meter_sensor, meter_reading)

    try:
        token = get_tibber_token(email, password)
        logger.info("Bei Tibber angemeldet.")
        TibberUploader(TibberClient(token)).upload_reading(meter_reading)
    except TibberError as e:
        logger.error("%s", e)
        return EXIT_RETRY
    except Exception:  # noqa: BLE001 – unerwartete Fehler sollen das Add-on nicht abschießen
        logger.exception("Unerwarteter Fehler beim Upload")
        return EXIT_RETRY

    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
