# Iteration 2 – Trading Demo

A simple Python stock/ETF training platform for Iteration 2.  
**Front-end:** console only. **Back-end:** separate Python modules for auth, accounts, trading, tickers, prices, and a simple market update server.

## Features

- User and admin login
- View ticker list, search tickers, and inspect ticker info/performance
- User profile with account balance
- Deposit and withdraw funds
- Transaction history for deposits, withdrawals, buys, and sells
- Buy tickers using available funds
- Sell owned shares
- Portfolio view with holdings, average cost, current value, and gain/loss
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
    market_server.py  # Random price update logic
  frontend/
    __init__.py
    console_ui.py     # Console menus and user interaction
    main.py           # Front-end entry point
  docs/
    UML-Diagrams.md
  run.py              # Run the console app
  server.py           # Run the market update server
  requirements.txt
  README.md
```

## How to run

From the `Iteration2` folder:

```bash
python3 run.py
```

Or:

```bash
python3 -m frontend.main
```

To run the price update server:

```bash
python3 server.py
```

## Demo accounts

| Role  | Username | Password   | Starting cash |
|-------|----------|------------|---------------|
| User  | user     | pass123    | $1000.00      |
| User  | bob      | pass456    | $500.00       |
| Admin | admin    | admin123   | N/A           |

Sample tickers: **AAPL**, **GOOGL**, **SPY**  
All prices are stored in **USD**.

## Trading behavior

- Trades use the latest stored closing price for the selected ticker.
- Users can only buy whole shares.
- A purchase is rejected if the user does not have enough cash.
- A sale is rejected if the user does not own enough shares.
- Holdings track both share count and weighted average cost.
- The portfolio view shows cash balance, market value, and total account value.

## Notes

- This project uses an in-memory store only; there is no database or persistence between runs.
- Running `server.py` updates current ticker prices in memory for that run only.
- Documentation for the current design is in `docs/UML-Diagrams.md`.
