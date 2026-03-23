# Iteration 2 – Trading Demo

A simple Python stock/ETF training platform for Iteration 2.
The project now uses a simple browser-based frontend with Python backend modules for auth, accounts, trading, tickers, prices, admin tools, and a small market update server.

## Features

- User and admin login
- Create a new user account
- User profile with account balance and owned tickers
- Deposit and withdraw funds
- Transaction history for deposits, withdrawals, buys, and sells
- Buy and sell tickers from the browser
- Exchange page with available funds and ticker list
- Highscores page for top daily profit and top lifetime profit
- Admin pages to add/remove users and add/remove tickers
- Simple server that updates ticker prices by a random `0%` to `25%` increase or decrease

## Layout

```text
Iteration2/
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
    market_server.py  # Random price update logic
  frontend/
    __init__.py
    web_app.py        # Browser-based frontend
    main.py           # Front-end entry point
  docs/
    UML-Diagrams.md
  scripts/
    setup.sh           # Create a local virtual environment and install dependencies
    run_app.sh         # Start the browser app
    run_tests.sh       # Run the unit test suite
    run_platform_tutorials_tests.sh  # TDD template only (expected RED until tutorials exist)
    run_market_server.sh  # Run the market price update demo
  tests/
    red_tutorials_template.py  # Platform tutorials TDD template (not auto-discovered)
  run.py              # Run the browser app
  server.py           # Run the market update server
  requirements.txt
  README.md
```

## Quick start for a new developer

From the `Iteration2` folder:

```bash
./scripts/setup.sh
./scripts/run_tests.sh
./scripts/run_app.sh
```

The setup script creates a local `.venv` virtual environment. The project currently uses only the Python standard library, so `requirements.txt` may remain empty until new packages are added.

## How to set up the project

From the `Iteration2` folder:

```bash
./scripts/setup.sh
```

What the setup script does:

- Checks that `python3` is available.
- Creates `.venv/` if it does not already exist.
- Upgrades `pip` inside the virtual environment.
- Installs anything listed in `requirements.txt`.

## How to run the app

From the `Iteration2` folder:

```bash
./scripts/run_app.sh
```

The script above is the recommended entry point. These direct commands also work:

```bash
python3 run.py
```

or:

```bash
python3 -m frontend.main
```

When the app starts, it runs a small local server and opens the site in your browser.
If the browser does not open by itself, open this address manually:

```text
http://127.0.0.1:8000/login
```

If port `8000` is already being used, the app will try the next free port.

## How to run the tests

From the `Iteration2` folder:

```bash
./scripts/run_tests.sh
```

Direct command:

```bash
python3 -m unittest discover -s tests -t .
```

### Platform tutorials (TDD red template)

The file `tests/red_tutorials_template.py` is **not** named `test_*.py`, so it is **not** included in the command above. That keeps the main suite green while the tutorials feature is unimplemented.

To run only those template tests (expected **RED** until you add `backend/tutorials.py`):

```bash
./scripts/run_platform_tutorials_tests.sh
```

See also `Lab9/Lab9-Platform-Tutorials-Feature-Template.md`.

## How to use the app

### User flow

1. Open the login page.
2. Choose one of these options:
   - `Login as User`
   - `Create Account`
3. After login, use the left-side menu:
   - `User Profile`: view account info, owned tickers, transaction history, and profit/loss
   - `Exchange`: view all tickers and buy or sell shares
   - `Highscores`: view top 10 daily profit and top 10 lifetime profit
   - `Logout`
4. On the profile page, you can also deposit or withdraw money.

### Admin flow

1. Log in with the admin account from the login page.
2. Use the left-side menu:
   - `Manage Users`: add or remove users
   - `Manage Tickers`: add or remove tickers
   - `Logout`

## How to run the market price server

To run the price update server:

```bash
./scripts/run_market_server.sh
```

Direct command:

```bash
python3 server.py
```

This updates ticker prices in memory for that run only.

## Demo accounts

| Role  | Username | Password   | Starting cash |
|-------|----------|------------|---------------|
| User  | user     | pass123    | $1000.00      |
| User  | bob      | pass456    | $500.00       |
| Admin | admin    | admin123   | N/A           |

Sample tickers: **AAPL**, **GOOGL**, **SPY**
All prices are stored in **USD**.

## Simple behavior notes

- Trades use the latest stored closing price for the selected ticker.
- Users can only buy whole shares.
- A purchase is rejected if the user does not have enough cash.
- A sale is rejected if the user does not own enough shares.
- Holdings track both share count and weighted average cost.
- The user profile shows cash balance, market value, and total account value.
- Highscores are based on simple daily profit and lifetime profit calculations.

## Notes

- This project uses an in-memory store only; there is no database or persistence between runs.
- The app is meant for local use on one machine.
- Running `server.py` updates current ticker prices in memory for that run only.
- Documentation for the current design is in `docs/UML-Diagrams.md`.
