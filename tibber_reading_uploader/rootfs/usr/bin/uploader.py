"""Ermittelt Zähler/Register bei Tibber und lädt den Zählerstand hoch."""
import logging
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from tibber_api import TibberClient, TibberError

logger = logging.getLogger(__name__)

METER_QUERY = """
query MeterInfo {
  me {
    meters {
      items {
        meter {
          id
          registers {
            id
          }
        }
      }
    }
    homes {
      id
      currentMeter {
        id
        meterNo
      }
    }
  }
}
"""

ADD_READING_MUTATION = """
mutation AddMeterReadings($meterId: String!, $readingDate: String!, $registerId: String!, $value: Float!) {
  me {
    addMeterReadings(
      meterId: $meterId,
      readingDate: $readingDate,
      readings: [{ id: $registerId, value: $value }]
    ) {
      success {
        title
        descriptionHtml
      }
      error {
        statusCode
        title
        message
      }
    }
  }
}
"""


def round_reading(value: float) -> int:
    """Rundet kaufmännisch (x,5 -> aufrunden), nicht wie Pythons round()."""
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class TibberUploader:
    def __init__(self, client: TibberClient):
        self.client = client

    def find_meter(self) -> tuple[str, str]:
        """Liefert (meter_id, register_id) des aktuellen Zählers."""
        me = self.client.query(METER_QUERY).get("me") or {}
        meters = {
            item["meter"]["id"]: item["meter"]
            for item in ((me.get("meters") or {}).get("items") or [])
            if item and item.get("meter") and item["meter"].get("id")
        }

        for home in me.get("homes") or []:
            current = (home or {}).get("currentMeter") or {}
            meter = meters.get(current.get("id"))
            if not meter:
                continue
            registers = meter.get("registers") or []
            if not registers or not registers[0].get("id"):
                raise TibberError(f"Zähler {current.get('meterNo') or meter['id']} hat kein Register.")
            return meter["id"], registers[0]["id"]

        raise TibberError(
            "Kein Zähler mit Selbstablesung im Tibber-Konto gefunden. "
            "Ist im Tibber-Konto ein Zähler für die manuelle Ablesung hinterlegt?"
        )

    def upload_reading(self, meter_reading: float, reading_date: date | None = None) -> None:
        reading_date = reading_date or date.today()
        value = round_reading(meter_reading)
        meter_id, register_id = self.find_meter()

        data = self.client.query(
            ADD_READING_MUTATION,
            {
                "meterId": meter_id,
                "readingDate": reading_date.isoformat(),
                "registerId": register_id,
                "value": value,
            },
        )
        result = ((data.get("me") or {}).get("addMeterReadings")) or {}

        error = result.get("error")
        if error:
            raise TibberError(
                "Tibber hat den Zählerstand abgelehnt: "
                f"{error.get('title') or ''} {error.get('message') or ''} "
                f"(Status {error.get('statusCode')})".strip()
            )

        success = result.get("success")
        if not success:
            raise TibberError(f"Unerwartete Antwort von Tibber: {result}")

        if success.get("descriptionHtml"):
            logger.info("Tibber: %s", success["descriptionHtml"])
        logger.info("Zählerstand %s für %s an Tibber übermittelt.", value, reading_date.isoformat())
