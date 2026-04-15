# Binance Futures Testnet Trading Bot

A submission-ready Python CLI application for placing **MARKET** and **LIMIT** orders on the **Binance USDⓈ-M Futures Testnet**.

This project is designed as a clean internship assignment deliverable with:
- direct REST API integration
- signed private requests
- modular architecture
- CLI validation
- structured logging
- robust exception handling
- beginner-friendly documentation

---

## Overview

This bot accepts order details from the command line, validates them, prepares a signed Binance Futures request, submits it to the testnet, and prints a clear success or failure result.

It supports:
- **BUY** and **SELL**
- **MARKET** and **LIMIT**
- environment-based configuration
- file and console logging
- practical error handling
- a confirmation prompt before submission
- `--yes` mode to skip confirmation for fast execution

---

## Features

- Place **MARKET** orders
- Place **LIMIT** orders
- Support **BUY** and **SELL**
- Accept CLI arguments for:
  - `symbol`
  - `side`
  - `type`
  - `quantity`
  - `price` for LIMIT orders
- Print:
  - order request summary
  - order response details
  - success/failure status
- Validate inputs using `Decimal`
- Sign Binance private requests using HMAC SHA256
- Load credentials from environment variables
- Log validated payloads, requests, responses, and errors
- Confirmation prompt before order submission
- Optional `--yes` flag to skip confirmation prompt

---

## Tech Stack

- Python 3.x
- `requests`
- `python-dotenv`
- Standard library modules:
  - `argparse`
  - `logging`
  - `decimal`
  - `hashlib`
  - `hmac`
  - `time`
  - `pathlib`

---

## Folder Structure

```text
trading_bot/
  bot/
    __init__.py
    cli.py
    client.py
    orders.py
    validators.py
    logging_config.py
    config.py
    exceptions.py
  logs/
  .env.example
  README.md
  requirements.txt