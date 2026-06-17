"""Pluggable SMS gateway (replaces legacy core/sms.php iTexMo call).

`send_sms(number, message)` dispatches to the backend named by settings.SMS_BACKEND:
- "console" — logs the message, sends nothing (default; safe for dev/CI)
- "http"    — POSTs to settings.SMS_API_URL with the iTexMo-style payload

The API key now comes from the environment (settings.SMS_API_KEY), never from
source — unlike the legacy code, which hardcoded it.

In production, call this from a Celery/RQ task rather than inline so a slow or
failing gateway doesn't block the request. See `send_overdue_notices` command.
"""
import logging
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings

logger = logging.getLogger("sms")


def send_sms(number: str, message: str) -> dict:
    backend = settings.SMS_BACKEND
    if backend == "console":
        logger.info("SMS (console) to %s: %s", number, message)
        return {"ok": True, "backend": "console", "number": number}
    if backend == "http":
        return _send_http(number, message)
    raise ValueError(f"Unknown SMS_BACKEND: {backend!r}")


def _send_http(number: str, message: str) -> dict:
    if not settings.SMS_API_KEY:
        raise RuntimeError("SMS_API_KEY is not configured.")
    payload = urlencode({"1": number, "2": message, "3": settings.SMS_API_KEY}).encode()
    req = Request(settings.SMS_API_URL, data=payload,
                  headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urlopen(req, timeout=15) as resp:
            body = resp.read().decode(errors="replace")
        return {"ok": True, "backend": "http", "number": number, "response": body}
    except Exception as exc:  # network/provider failure
        logger.warning("SMS send to %s failed: %s", number, exc)
        return {"ok": False, "backend": "http", "number": number, "error": str(exc)}
