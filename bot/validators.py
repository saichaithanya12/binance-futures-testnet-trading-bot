"""Validation and normalization helpers."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Optional

from .exceptions import ValidationError

ALLOWED_SIDES = {"BUY", "SELL"}
ALLOWED_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9_]{1,20}$")


def _normalize_required_text(value: str | None, field_name: str) -> str:
    if value is None:
        raise ValidationError(f"{field_name} is required.")

    normalized = str(value).strip()
    if not normalized:
        raise ValidationError(f"{field_name} cannot be empty.")
    return normalized


def validate_symbol(symbol: str | None) -> str:
    normalized = _normalize_required_text(symbol, "symbol").replace(" ", "").upper()
    if not SYMBOL_PATTERN.fullmatch(normalized):
        raise ValidationError(
            "Symbol must contain only letters, numbers, or underscores, for example BTCUSDT."
        )
    return normalized


def validate_side(side: str | None) -> str:
    normalized = _normalize_required_text(side, "side").upper()
    if normalized not in ALLOWED_SIDES:
        raise ValidationError("side must be either BUY or SELL.")
    return normalized


def validate_order_type(order_type: str | None) -> str:
    normalized = _normalize_required_text(order_type, "type").upper()
    if normalized not in ALLOWED_ORDER_TYPES:
        raise ValidationError("type must be either MARKET or LIMIT.")
    return normalized


def _parse_positive_decimal(raw_value: str | Decimal | None, field_name: str) -> Decimal:
    if raw_value is None:
        raise ValidationError(f"{field_name} is required.")

    try:
        value = Decimal(str(raw_value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"{field_name} must be a valid decimal number.") from exc

    if not value.is_finite():
        raise ValidationError(f"{field_name} must be a finite decimal number.")

    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return value


def validate_quantity(quantity: str | Decimal | None) -> Decimal:
    return _parse_positive_decimal(quantity, "quantity")


def validate_price(price: str | Decimal | None) -> Decimal:
    return _parse_positive_decimal(price, "price")


def validate_order_constraints(order_type: str, price: Optional[Decimal]) -> None:
    if order_type == "LIMIT" and price is None:
        raise ValidationError("price is required for LIMIT orders.")

    if order_type == "MARKET" and price is not None:
        raise ValidationError("price must not be provided for MARKET orders.")


def format_decimal(value: Decimal) -> str:
    normalized = value.normalize()
    formatted = format(normalized, "f")
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return formatted or "0"