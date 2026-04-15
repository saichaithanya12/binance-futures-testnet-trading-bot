"""Configuration loading for the trading bot."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from .exceptions import ConfigurationError

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _parse_int(name: str, raw_value: str, *, minimum: int | None = None) -> int:
    try:
        value = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"{name} must be a valid integer.") from exc

    if minimum is not None and value < minimum:
        raise ConfigurationError(f"{name} must be greater than or equal to {minimum}.")
    return value


def _parse_float(name: str, raw_value: str, *, minimum: float | None = None) -> float:
    try:
        value = float(raw_value)
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(f"{name} must be a valid number.") from exc

    if minimum is not None and value < minimum:
        raise ConfigurationError(f"{name} must be greater than or equal to {minimum}.")
    return value


@dataclass(frozen=True)
class Settings:
    api_key: str | None
    api_secret: str | None
    base_url: str
    recv_window: int
    log_dir: Path
    request_timeout: float

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()

        raw_log_dir = os.getenv("LOG_DIR", "logs").strip() or "logs"
        log_dir = Path(raw_log_dir)
        if not log_dir.is_absolute():
            log_dir = PROJECT_ROOT / log_dir

        base_url = os.getenv("BASE_URL", "https://testnet.binancefuture.com").strip().rstrip("/")
        if not base_url:
            raise ConfigurationError("BASE_URL cannot be empty.")

        recv_window = _parse_int("RECV_WINDOW", os.getenv("RECV_WINDOW", "5000"), minimum=1)
        request_timeout = _parse_float(
            "REQUEST_TIMEOUT",
            os.getenv("REQUEST_TIMEOUT", "10"),
            minimum=0.1,
        )

        api_key = os.getenv("API_KEY", "").strip() or None
        api_secret = os.getenv("API_SECRET", "").strip() or None

        return cls(
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url,
            recv_window=recv_window,
            log_dir=log_dir,
            request_timeout=request_timeout,
        )

    def require_api_credentials(self) -> None:
        if not self.api_key or not self.api_secret:
            raise ConfigurationError(
                "API_KEY and API_SECRET are required. Add them to your environment or .env file."
            )