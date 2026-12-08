"""Error reporting to Sentry, without tokens or user text."""

import logging
import os
import re
from typing import Any

import sentry_sdk
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.types import Event, Hint

# Bot tokens appear in Bot API URLs, which network errors quote.
_TOKEN = re.compile(r"\d{6,}:[A-Za-z0-9_-]{30,}")


def _redact(value: Any) -> Any:
    if isinstance(value, str):
        return _TOKEN.sub("[token]", value)
    if isinstance(value, dict):
        return {key: _redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


def scrub(event: Event, hint: Hint) -> Event:
    """Keep the message template only: log arguments carry user and chat ids."""
    entry = event.get("logentry")
    if entry:
        event["logentry"] = {"message": str(entry.get("message", ""))}
    event.pop("extra", None)
    cleaned: Event = _redact(event)
    return cleaned


def start_error_reporting() -> None:
    dsn = os.getenv("SENTRY_DSN")
    if not dsn:
        return
    sentry_sdk.init(
        dsn=dsn,
        environment=os.getenv("ENVIRONMENT", "dev"),
        before_send=scrub,
        integrations=[LoggingIntegration(event_level=logging.ERROR)],
        max_breadcrumbs=0,
        auto_enabling_integrations=False,
    )
