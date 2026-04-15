"""Custom exception types for the trading bot."""

from typing import Any, Optional


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when CLI or business input validation fails."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration is missing or invalid."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns an API-level error response."""

    def __init__(
        self,
        message: str,
        *,
        error_code: Optional[int] = None,
        status_code: Optional[int] = None,
        response_payload: Optional[Any] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.response_payload = response_payload

    def __str__(self) -> str:
        parts = [self.message]
        if self.error_code is not None:
            parts.append(f"Binance code={self.error_code}")
        if self.status_code is not None:
            parts.append(f"HTTP status={self.status_code}")
        return " | ".join(parts)


class NetworkError(TradingBotError):
    """Raised when the application cannot reach Binance reliably."""