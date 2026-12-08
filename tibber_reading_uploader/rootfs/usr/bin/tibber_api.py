"""Zugriff auf die (inoffizielle) Tibber-App-API."""
import logging

import requests

logger = logging.getLogger(__name__)

LOGIN_URL = "https://app.tibber.com/v1/login.credentials"
GQL_URL = "https://app.tibber.com/v4/gql"
TIMEOUT = 30  # Sekunden


class TibberError(Exception):
    """Fehler bei der Kommunikation mit Tibber."""


def get_tibber_token(email: str, password: str) -> str:
    """Meldet sich mit E-Mail und Passwort an und liefert das Access-Token."""
    try:
        response = requests.post(
            LOGIN_URL,
            json={"email": email, "password": password},
            timeout=TIMEOUT,
        )
    except requests.RequestException as e:
        raise TibberError(f"Login-Anfrage fehlgeschlagen: {e}") from e

    if response.status_code in (400, 401, 403):
        raise TibberError(
            f"Login abgelehnt (HTTP {response.status_code}). "
            "Bitte E-Mail und Passwort in der Add-on-Konfiguration prüfen."
        )
    if not response.ok:
        raise TibberError(f"Login fehlgeschlagen (HTTP {response.status_code}): {response.text[:300]}")

    try:
        token = response.json().get("token")
    except ValueError as e:
        raise TibberError("Login-Antwort ist kein gültiges JSON.") from e
    if not token:
        raise TibberError("Login-Antwort enthält kein Token.")
    return token


class TibberClient:
    def __init__(self, token: str):
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

    def query(self, query: str, variables: dict | None = None) -> dict:
        """Führt eine GraphQL-Anfrage aus und liefert das 'data'-Objekt.

        GraphQL meldet Fehler oft mit HTTP 200 und einem 'errors'-Feld
        (dann ist 'data' null). Diese Fehler werden hier als TibberError geworfen,
        damit die eigentliche Meldung von Tibber im Log landet.
        """
        try:
            response = requests.post(
                GQL_URL,
                headers=self.headers,
                json={"query": query, "variables": variables or {}},
                timeout=TIMEOUT,
            )
        except requests.RequestException as e:
            raise TibberError(f"Anfrage an Tibber fehlgeschlagen: {e}") from e

        try:
            payload = response.json()
        except ValueError:
            raise TibberError(
                f"Ungültige Antwort von Tibber (HTTP {response.status_code}): {response.text[:300]}"
            ) from None

        errors = payload.get("errors") if isinstance(payload, dict) else None
        if errors:
            messages = "; ".join(
                str(err.get("message", err)) if isinstance(err, dict) else str(err) for err in errors
            )
            raise TibberError(f"Tibber meldet einen Fehler: {messages}")

        if not response.ok:
            raise TibberError(f"Tibber antwortet mit HTTP {response.status_code}: {response.text[:300]}")

        data = payload.get("data") if isinstance(payload, dict) else None
        if not data:
            raise TibberError(f"Tibber-Antwort enthält keine Daten: {str(payload)[:300]}")
        return data
