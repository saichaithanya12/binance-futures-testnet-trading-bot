"""Low-level Binance Futures REST client."""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import time
from typing import Any, Dict
from urllib.parse import urlencode

import requests

from .config import Settings
from .exceptions import BinanceAPIError, NetworkError


class BinanceFuturesClient:
    """Minimal REST client for Binance USDⓈ-M Futures private endpoints."""

    ORDER_ENDPOINT = "/fapi/v1/order"

    def __init__(self, settings: Settings, logger: logging.Logger) -> None:
        settings.require_api_credentials()

        self.settings = settings
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update(self._build_headers())

    @staticmethod
    def _generate_timestamp() -> int:
        return int(time.time() * 1000)

    def _build_headers(self) -> Dict[str, str]:
        return {
            "X-MBX-APIKEY": self.settings.api_key or "",
        }

    def _build_query_string(self, params: Dict[str, Any]) -> str:
        filtered_params = {key: value for key, value in params.items() if value is not None}
        return urlencode(filtered_params)

    def _generate_signature(self, query_string: str) -> str:
        secret = (self.settings.api_secret or "").encode("utf-8")
        payload = query_string.encode("utf-8")
        return hmac.new(secret, payload, hashlib.sha256).hexdigest()

    def _build_signed_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        signed_params = {key: value for key, value in params.items() if value is not None}
        signed_params["recvWindow"] = self.settings.recv_window
        signed_params["timestamp"] = self._generate_timestamp()

        query_string = self._build_query_string(signed_params)
        signed_params["signature"] = self._generate_signature(query_string)
        return signed_params

    @staticmethod
    def _sanitize_params_for_logging(params: Dict[str, Any]) -> Dict[str, Any]:
        sanitized: Dict[str, Any] = {}
        for key, value in params.items():
            if key == "signature":
                sanitized[key] = "***masked***"
            else:
                sanitized[key] = value
        return sanitized

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        try:
            payload = response.json()
        except ValueError:
            payload = None

        if response.status_code >= 400:
            error_code = payload.get("code") if isinstance(payload, dict) else None
            error_message = (
                payload.get("msg")
                if isinstance(payload, dict)
                else response.text.strip() or "Unknown Binance API error."
            )

            self.logger.error(
                "Binance API error | status_code=%s error_code=%s message=%s",
                response.status_code,
                error_code,
                error_message,
            )
            raise BinanceAPIError(
                error_message,
                error_code=error_code,
                status_code=response.status_code,
                response_payload=payload,
            )

        if not isinstance(payload, dict):
            raise BinanceAPIError(
                "Received a non-JSON or unexpected response from Binance.",
                status_code=response.status_code,
                response_payload=payload,
            )

        self.logger.info(
            "Binance response received | status_code=%s payload=%s",
            response.status_code,
            json.dumps(payload, sort_keys=True),
        )
        return payload

    def send_signed_request(self, method: str, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.settings.base_url}{endpoint}"
        signed_params = self._build_signed_params(params)
        log_params = self._sanitize_params_for_logging(signed_params)

        self.logger.info(
            "Sending signed request | method=%s endpoint=%s params=%s",
            method.upper(),
            endpoint,
            json.dumps(log_params, sort_keys=True),
        )

        try:
            if method.upper() in {"GET", "DELETE"}:
                response = self.session.request(
                    method=method.upper(),
                    url=url,
                    params=signed_params,
                    timeout=self.settings.request_timeout,
                )
            else:
                response = self.session.request(
                    method=method.upper(),
                    url=url,
                    data=signed_params,
                    timeout=self.settings.request_timeout,
                )
        except requests.Timeout as exc:
            self.logger.error("Network timeout while calling Binance: %s", exc)
            raise NetworkError(
                f"Request timed out after {self.settings.request_timeout} seconds."
            ) from exc
        except requests.ConnectionError as exc:
            self.logger.error("Connection error while calling Binance: %s", exc)
            raise NetworkError("Could not connect to Binance. Check your network and BASE_URL.") from exc
        except requests.RequestException as exc:
            self.logger.error("Unexpected network error while calling Binance: %s", exc)
            raise NetworkError(f"Unexpected network error: {exc}") from exc

        return self._handle_response(response)

    def create_order(self, order_payload: Dict[str, Any]) -> Dict[str, Any]:
        return self.send_signed_request("POST", self.ORDER_ENDPOINT, order_payload)

    def close(self) -> None:
        self.session.close()