"""Order preparation and response summarization."""

from __future__ import annotations

import json
import logging
from typing import Any, Dict

from .client import BinanceFuturesClient
from .validators import (
    format_decimal,
    validate_order_constraints,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


class OrderService:
    """Business logic layer for order preparation and submission."""

    def __init__(self, client: BinanceFuturesClient, logger: logging.Logger) -> None:
        self.client = client
        self.logger = logger

    def prepare_order_request(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
    ) -> Dict[str, str]:
        normalized_symbol = validate_symbol(symbol)
        normalized_side = validate_side(side)
        normalized_type = validate_order_type(order_type)
        normalized_quantity = validate_quantity(quantity)
        normalized_price = validate_price(price) if price is not None else None

        validate_order_constraints(normalized_type, normalized_price)

        payload: Dict[str, str] = {
            "symbol": normalized_symbol,
            "side": normalized_side,
            "type": normalized_type,
            "quantity": format_decimal(normalized_quantity),
            "newOrderRespType": "RESULT",
        }

        if normalized_type == "LIMIT":
            payload["price"] = format_decimal(normalized_price)
            payload["timeInForce"] = "GTC"

        return payload

    def submit_prepared_order(self, prepared_order: Dict[str, str]) -> Dict[str, Any]:
        self.logger.info(
            "Validated order payload | payload=%s",
            json.dumps(prepared_order, sort_keys=True),
        )
        raw_response = self.client.create_order(prepared_order)
        summary = self._summarize_order_response(raw_response)

        self.logger.info(
            "Order placed successfully | summary=%s",
            json.dumps(summary, sort_keys=True),
        )

        return {
            "request": prepared_order,
            "response": raw_response,
            "summary": summary,
        }

    @staticmethod
    def _safe_value(payload: Dict[str, Any], key: str, default: str = "N/A") -> str:
        value = payload.get(key)
        if value in (None, ""):
            return default
        return str(value)

    def _summarize_order_response(self, response: Dict[str, Any]) -> Dict[str, str]:
        return {
            "symbol": self._safe_value(response, "symbol"),
            "side": self._safe_value(response, "side"),
            "type": self._safe_value(response, "type"),
            "orderId": self._safe_value(response, "orderId"),
            "status": self._safe_value(response, "status"),
            "origQty": self._safe_value(response, "origQty"),
            "executedQty": self._safe_value(response, "executedQty"),
            "price": self._safe_value(response, "price"),
            "avgPrice": self._safe_value(response, "avgPrice"),
        }