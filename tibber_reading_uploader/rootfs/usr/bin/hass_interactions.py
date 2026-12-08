"""Liest Zustände aus Home Assistant über die Supervisor-API."""
import requests

HASS_URL = "http://supervisor/core/api/states/"
TIMEOUT = 15  # Sekunden


class HASSError(Exception):
    """Fehler beim Lesen aus Home Assistant."""


class HASSInteractions:
    def __init__(self, supervisor_token: str):
        self.headers = {
            "Authorization": f"Bearer {supervisor_token}",
            "Content-Type": "application/json",
        }

    def get_state(self, entity_id: str) -> str:
        """Liefert den Zustand einer Entität."""
        try:
            response = requests.get(f"{HASS_URL}{entity_id}", headers=self.headers, timeout=TIMEOUT)
        except requests.RequestException as e:
            raise HASSError(f"Home Assistant nicht erreichbar: {e}") from e
        if response.status_code == 404:
            raise HASSError(f"Entität '{entity_id}' gibt es in Home Assistant nicht.")
        if not response.ok:
            raise HASSError(f"Home Assistant antwortet mit HTTP {response.status_code} für '{entity_id}'.")
        return str(response.json().get("state", ""))

    def get_meter_reading(self, meter_sensor: str) -> float:
        """Liefert den Zählerstand des angegebenen Sensors als Zahl."""
        state = self.get_state(meter_sensor)
        try:
            return float(state)
        except ValueError:
            raise HASSError(
                f"Sensor '{meter_sensor}' liefert keinen Zahlenwert, sondern '{state}'."
            ) from None
