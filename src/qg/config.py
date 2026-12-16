import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime configuration loaded from environment variables."""

    base_url: str
    mailcatcher_url: str
    request_timeout_seconds: float


def get_settings() -> Settings:
    """Return validated runtime settings with sensible local defaults."""
    base_url = os.getenv("SUT_BASE_URL", "http://localhost:3000").rstrip("/")
    mailcatcher_url = os.getenv("MAILCATCHER_URL", "http://localhost:1080").rstrip("/")
    timeout_raw = os.getenv("REQUEST_TIMEOUT_SECONDS", "10.0")

    try:
        timeout_seconds = float(timeout_raw)
    except ValueError as exc:
        raise ValueError(
            f"Invalid REQUEST_TIMEOUT_SECONDS value: '{timeout_raw}'. Expected a float."
        ) from exc

    if timeout_seconds <= 0:
        raise ValueError("REQUEST_TIMEOUT_SECONDS must be greater than 0.")

    return Settings(
        base_url=base_url,
        mailcatcher_url=mailcatcher_url,
        request_timeout_seconds=timeout_seconds,
    )
