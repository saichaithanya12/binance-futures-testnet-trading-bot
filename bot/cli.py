from __future__ import annotations

import argparse
import logging
import sys
from typing import Dict

from .client import BinanceFuturesClient
from .config import Settings
from .exceptions import BinanceAPIError, ConfigurationError, NetworkError, ValidationError
from .logging_config import setup_logging
from .orders import OrderService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, for example 0.01")
    parser.add_argument("--price", help="Order price. Required for LIMIT orders.")
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation prompt and submit immediately.",
    )
    return parser


def print_request_summary(order_request: Dict[str, str]) -> None:
    print("\n=== Order Request Summary ===")
    for key in ("symbol", "side", "type", "quantity", "price", "timeInForce"):
        if key in order_request:
            print(f"{key}: {order_request[key]}")
    print()


def confirm_order() -> bool:
    while True:
        choice = input("Confirm order? [y/N]: ").strip().lower()

        if choice in {"y", "yes"}:
            return True
        if choice in {"", "n", "no"}:
            return False

        print("Please enter 'y' for yes or 'n' for no.")


def print_order_summary(summary: Dict[str, str]) -> None:
    print("\nSubmitting order...\n")
    print("=== Order Response Details ===")
    for key in ("symbol", "side", "type", "orderId", "status", "origQty", "executedQty", "price", "avgPrice"):
        print(f"{key}: {summary.get(key, 'N/A')}")
    print("\nSUCCESS: Order submitted successfully.")


def print_error(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def _log_exception(logger: logging.Logger | None, message: str) -> None:
    if logger is not None:
        logger.error(message)


def main() -> int:
    logger: logging.Logger | None = None
    client: BinanceFuturesClient | None = None

    try:
        settings = Settings.from_env()
        logger = setup_logging(settings.log_dir)
        args = build_parser().parse_args()

        client = BinanceFuturesClient(settings, logger)
        order_service = OrderService(client, logger)

        prepared_order = order_service.prepare_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        print_request_summary(prepared_order)

        if not args.yes:
            if not confirm_order():
                if logger is not None:
                    logger.info("Order cancelled by user before submission.")
                print("CANCELLED: Order was not submitted.")
                return 0

        result = order_service.submit_prepared_order(prepared_order)
        print_order_summary(result["summary"])
        return 0

    except ValidationError as exc:
        _log_exception(logger, f"Validation failed: {exc}")
        print_error(str(exc))
        return 2
    except ConfigurationError as exc:
        _log_exception(logger, f"Configuration error: {exc}")
        print_error(str(exc))
        return 3
    except BinanceAPIError as exc:
        _log_exception(logger, f"Binance API error: {exc}")
        print_error(str(exc))
        return 4
    except NetworkError as exc:
        _log_exception(logger, f"Network error: {exc}")
        print_error(str(exc))
        return 5
    except Exception as exc:
        _log_exception(logger, f"Unexpected error: {exc}")
        print_error(f"Unexpected error: {exc}")
        return 1
    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    raise SystemExit(main())