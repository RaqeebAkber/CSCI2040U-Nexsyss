# Nexsys – Trading Platform

A browser-based stock and ETF paper-trading simulation platform, developed by **Team Nexsys** for CSCI 2040U – Software Design and Analysis (Iteration 3).

## Team

| Name | Role |
|------|------|
| Omar Husain | Project Manager |
| Raqeeb Akber | Technical Manager |
| Hamza Khan | Front-End Lead |
| Alex Facey | Back-End Lead |
| Caelan Schweizer | Software Quality Lead |

## Features

- User and admin login
- Create a new user account
- User profile with account balance and owned tickers
- Deposit and withdraw funds
- Transaction history for deposits, withdrawals, buys, and sells
- Buy and sell tickers from the browser
- Exchange page with available funds and ticker list
- Personal watchlist – monitor tickers without buying
- Highscores page for top daily profit and top lifetime profit
- Admin pages to add/remove users and add/remove tickers
- Market server that updates ticker prices by a random 0% to 25% change

## Project Layout

```text
iteration3/
  backend/
    __init__.py
    store.py          # In-memory data store for users, holdings, tickers, prices
    auth.py           # User and admin login/session logic
    account.py        # Profile, balance, deposit, withdraw, transaction history
    trading.py        # Buy, sell, and portfolio summary logic
    tickers.py        # Ticker search, list, and info/performance
    prices.py         # Daily closing prices (USD)
    performance.py    # Daily profit, lifetime profit, and highscores
    admin_tools.py    # Admin actions for users and tickers
    watchlist.py      # Per-user watchlist with live price data
    market_server.py  # Random price update logic
  frontend/
    __init__.py
    web_app.py        # Browser-based frontend (HTTP server + HTML)
    main.py           # Front-end entry point
  scripts/
    setup.sh                        # Create venv and install dependencies
    run_app.sh                      # Start the browser app
    run_tests.sh                    # Run the full unit test suite
    run_market_server.sh            # Run the market price update demo
    run_platform_tutorials_tests.sh # TDD red template (expected RED)
  tests/
    test_account.py       # Account and balance tests
    test_admin_tools.py   # Admin operation tests
    test_auth.py          # Authentication tests
    test_performance.py   # Leaderboard and profit/loss tests
    test_watchlist.py     # Watchlist feature tests
    red_tutorials_template.py  # TDD red template – not auto-discovered
  run.py              # Entry point: run the browser app
  server.py           # Entry point: run the market update server
  requirements.txt
  README.md
```

## Quick Start (New Developer)

From the `iteration3/` folder:

```bash
./scripts/setup.sh
./scripts/run_tests.sh
./scripts/run_app.sh
```

## How to Set Up the Project

```bash
./scripts/setup.sh
```

What the setup script does:
- Checks that `python3` is available
- Creates `.venv/` if it does not already exist
- Upgrades `pip` inside the virtual environment
- Installs anything listed in `requirements.txt`

> The project currently uses only the Python standard library, so setup is instant.

## How to Run the App

```bash
./scripts/run_app.sh
```

Direct commands also work:

```bash
python3 run.py
# or
python3 -m frontend.main
```

When the app starts it opens your browser automatically. If it doesn't, navigate to:

```
http://127.0.0.1:8000/login
```

If port 8000 is in use, the app will try the next available port.

## How to Run the Tests

```bash
./scripts/run_tests.sh
```

Direct command:

```bash
python3 -m unittest discover -s tests -t .
```

Expected output: **59 tests, 0 failures.**

### Platform tutorials TDD red template

`tests/red_tutorials_template.py` is intentionally not named `test_*.py` so it is excluded from the main suite. To run it separately (expected RED):

```bash
./scripts/run_platform_tutorials_tests.sh
```

## How to Run the Market Server

```bash
./scripts/run_market_server.sh
# or
python3 server.py
```

Applies a random 0-25% price change to all tickers for that session.

## Demo Accounts

| Role  | Username | Password  | Starting Cash |
|-------|----------|-----------|---------------|
| User  | user     | pass123   | $1,000.00     |
| User  | bob      | pass456   | $500.00       |
| Admin | admin    | admin123  | N/A           |

Sample tickers: **AAPL** (Apple Inc.), **GOOGL** (Alphabet Inc.), **SPY** (SPDR S&P 500 ETF)
All prices are in **USD**.

## Behaviour Notes

- Trades use the latest stored closing price for the selected ticker.
- Users can only buy whole shares.
- A purchase is rejected if the user does not have enough cash.
- A sale is rejected if the user does not own enough shares.
- Holdings track both share count and weighted average cost.
- The user profile shows cash balance, market value, and total account value.
- Highscores are based on daily profit and lifetime profit calculations.
- Watchlist entries are per-user and sorted alphabetically by symbol.
- All data is stored in memory only — no persistence between runs.