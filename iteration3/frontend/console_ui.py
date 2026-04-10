"""
Console UI for the trading platform demo.
Shows menus and results in the terminal. Calls backend for all logic.
"""
from backend import account, admin_tools, auth, tickers, store, trading


def print_header(text: str) -> None:
    print("\n" + "=" * 50)
    print(f"  {text}")
    print("=" * 50)


def print_menu(options: list) -> None:
    for i, (key, label) in enumerate(options, 1):
        print(f"  {i}. {label}")
    print("  0. Back / Exit")


def run_login_menu() -> bool:
    """Show login options. Returns True if user logged in (user or admin)."""
    print_header("Login")
    print("  1. Login as User")
    print("  2. Login as Admin")
    print("  3. Register New User")
    print("  0. Exit")
    choice = input("Choice: ").strip()
    if choice == "0":
        return False
    if choice == "1":
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        if auth.login_user(username, password):
            print(f"\n  Welcome, {username}!")
            return True
        print("  Invalid username or password.")
        return run_login_menu()
    if choice == "2":
        username = input("Admin username: ").strip()
        password = input("Password: ").strip()
        if auth.login_admin(username, password):
            print(f"\n  Welcome, admin {username}!")
            return True
        print("  Invalid admin credentials.")
        return run_login_menu()
    if choice == "3":
        return run_register_user()
    print("  Invalid choice.")
    return run_login_menu()


def run_user_menu() -> None:
    """Main menu for a logged-in user."""
    while True:
        print_header("Main Menu (User)")
        print_menu([
            (1, "Search / Find tickers"),
            (2, "View ticker info and performance"),
            (3, "List all tickers"),
            (4, "Buy ticker"),
            (5, "Sell ticker"),
            (6, "View portfolio"),
            (7, "User profile"),
            (8, "Logout"),
        ])
        choice = input("Choice: ").strip()
        if choice == "0" or choice == "8":
            auth.logout()
            print("  Logged out.")
            return
        if choice == "1":
            run_search_tickers()
        elif choice == "2":
            run_ticker_info()
        elif choice == "3":
            run_list_tickers()
        elif choice == "4":
            run_buy_ticker()
        elif choice == "5":
            run_sell_ticker()
        elif choice == "6":
            run_view_portfolio()
        elif choice == "7":
            run_profile_menu()
        else:
            print("  Invalid choice.")


def run_admin_menu() -> None:
    """Main menu for admin."""
    while True:
        print_header("Main Menu (Admin)")
        print_menu([
            (1, "List all tickers"),
            (2, "Add ticker"),
            (3, "Remove ticker"),
            (4, "Add user"),
            (5, "Remove user"),
            (6, "Logout"),
        ])
        choice = input("Choice: ").strip()
        if choice == "0" or choice == "6":
            auth.logout()
            print("  Logged out.")
            return
        if choice == "1":
            run_list_tickers()
        elif choice == "2":
            run_admin_add_ticker()
        elif choice == "3":
            run_admin_remove_ticker()
        elif choice == "4":
            run_admin_add_user()
        elif choice == "5":
            run_admin_remove_user()
        else:
            print("  Invalid choice.")


def run_list_tickers() -> None:
    print_header("All Tickers")
    items = tickers.list_tickers()
    if not items:
        print("  No tickers in the platform.")
        return
    for t in items:
        print(f"  {t['symbol']:8}  {t['name']}  ({t['type']})")


def run_search_tickers() -> None:
    print_header("Search Tickers")
    query = input("Search by symbol or name: ").strip()
    items = tickers.search_tickers(query)
    if not items:
        print("  No tickers found.")
        return
    for t in items:
        print(f"  {t['symbol']:8}  {t['name']}  ({t['type']})")


def run_ticker_info() -> None:
    print_header("Ticker Info & Performance")
    symbol = input("Enter symbol (e.g. AAPL): ").strip().upper()
    if not symbol:
        return
    info = tickers.get_ticker_info(symbol)
    if not info:
        print(f"  Ticker '{symbol}' not found.")
        return
    print(f"  Symbol:     {info['symbol']}")
    print(f"  Name:       {info['name']}")
    print(f"  Type:       {info['type']}")
    print(f"  Currency:   {info['currency']}")
    if info["latest_price"] is not None:
        print(f"  Last close: ${info['latest_price']:.2f}")
        if info.get("change_percent") is not None:
            print(f"  Change:     {info['change_percent']}%")
    else:
        print("  No price data yet.")


def run_profile_menu() -> None:
    """Profile area for balance and transaction history."""
    while True:
        print_header("User Profile")
        print_menu([
            (1, "View profile"),
            (2, "Add money"),
            (3, "Withdraw money"),
            (4, "View transaction history"),
        ])
        choice = input("Choice: ").strip()
        if choice == "0":
            return
        if choice == "1":
            run_view_profile()
        elif choice == "2":
            run_add_money()
        elif choice == "3":
            run_withdraw_money()
        elif choice == "4":
            run_transaction_history()
        else:
            print("  Invalid choice.")


def run_view_profile() -> None:
    print_header("Profile Details")
    profile = account.get_current_user_profile()
    if not profile:
        print("  No user profile is available.")
        return

    print(f"  Username:           {profile['username']}")
    print(f"  Cash balance:       ${profile['cash_balance']:.2f}")
    print(f"  Portfolio value:    ${profile['portfolio_value']:.2f}")
    print(f"  Total account value: ${profile['total_account_value']:.2f}")
    print(f"  Holdings tracked:   {profile['holdings_count']}")
    print(f"  Transactions total: {profile['transaction_count']}")
    if not profile["holdings"]:
        print("  Holdings:           None")
        return

    print("\n  Holdings:")
    for item in profile["holdings"]:
        print(
            f"  {item['symbol']:6}  "
            f"{item['shares']} share(s)  "
            f"Value: ${item['market_value']:.2f}"
        )


def run_add_money() -> None:
    print_header("Add Money")
    amount = input("Amount to deposit (USD): ").strip()
    if not amount:
        return

    try:
        new_balance = account.deposit_money(amount)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(f"  Deposit successful. New balance: ${new_balance:.2f}")


def run_withdraw_money() -> None:
    print_header("Withdraw Money")
    amount = input("Amount to withdraw (USD): ").strip()
    if not amount:
        return

    try:
        new_balance = account.withdraw_money(amount)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(f"  Withdrawal successful. New balance: ${new_balance:.2f}")


def run_transaction_history() -> None:
    print_header("Transaction History")
    history = account.get_transaction_history()
    if not history:
        print("  No transactions found.")
        return

    for entry in history:
        details = ""
        if "symbol" in entry and "shares" in entry and "price_per_share" in entry:
            details = (
                f"  {entry['symbol']} x{entry['shares']} "
                f"@ ${entry['price_per_share']:.2f}"
            )
        print(
            f"  {entry['timestamp']}  "
            f"{entry['type'].title():8}  "
            f"${entry['amount']:.2f}"
            f"{details}  "
            f"Balance: ${entry['balance_after']:.2f}"
        )


def run_register_user() -> bool:
    print_header("Register New User")
    username = input("Choose a username: ").strip()
    password = input("Choose a password: ").strip()
    confirm_password = input("Confirm password: ").strip()
    if password != confirm_password:
        print("  Passwords do not match.")
        return run_login_menu()

    try:
        auth.register_user(username, password)
        auth.login_user(username, password)
    except ValueError as exc:
        print(f"  {exc}")
        return run_login_menu()

    print(f"\n  Account created. Welcome, {username}!")
    return True


def run_admin_add_ticker() -> None:
    print_header("Add Ticker")
    symbol = input("Ticker symbol: ").strip().upper()
    name = input("Ticker name: ").strip()
    ticker_type = input("Ticker type (stock/etf): ").strip().lower()
    initial_price = input("Initial price (USD): ").strip()

    try:
        result = admin_tools.add_ticker_listing(symbol, name, ticker_type, initial_price)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(
        f"  Added ticker {result['symbol']} - {result['name']} "
        f"({result['type']}) at ${result['initial_price']:.2f}."
    )


def run_admin_remove_ticker() -> None:
    print_header("Remove Ticker")
    symbol = input("Ticker symbol to remove: ").strip().upper()
    if not symbol:
        return

    try:
        admin_tools.remove_ticker_listing(symbol)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(f"  Removed ticker '{symbol}'.")


def run_admin_add_user() -> None:
    print_header("Add User")
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    starting_balance = input("Starting balance (leave blank for 0): ").strip()

    try:
        result = admin_tools.add_user_account(username, password, starting_balance)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(
        f"  Added user '{result['username']}' "
        f"with starting balance ${result['starting_balance']:.2f}."
    )


def run_admin_remove_user() -> None:
    print_header("Remove User")
    username = input("Username to remove: ").strip()
    if not username:
        return

    try:
        admin_tools.remove_user_account(username)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(f"  Removed user '{username}'.")


def run_buy_ticker() -> None:
    print_header("Buy Ticker")
    symbol = input("Ticker symbol: ").strip().upper()
    shares = input("Shares to buy: ").strip()
    if not symbol or not shares:
        return

    try:
        result = trading.buy_ticker(symbol, shares)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(
        f"  Bought {result['shares']} share(s) of {result['symbol']} "
        f"at ${result['price_per_share']:.2f} each."
    )
    print(f"  Total cost:         ${result['total_cost']:.2f}")
    print(f"  New cash balance:   ${result['balance_after']:.2f}")


def run_sell_ticker() -> None:
    print_header("Sell Ticker")
    symbol = input("Ticker symbol: ").strip().upper()
    shares = input("Shares to sell: ").strip()
    if not symbol or not shares:
        return

    try:
        result = trading.sell_ticker(symbol, shares)
    except ValueError as exc:
        print(f"  {exc}")
        return

    print(
        f"  Sold {result['shares']} share(s) of {result['symbol']} "
        f"at ${result['price_per_share']:.2f} each."
    )
    print(f"  Total proceeds:     ${result['total_proceeds']:.2f}")
    print(f"  New cash balance:   ${result['balance_after']:.2f}")


def run_view_portfolio() -> None:
    print_header("Portfolio")
    portfolio = trading.get_portfolio_summary()
    print(f"  Username:           {portfolio['username']}")
    print(f"  Cash balance:       ${portfolio['cash_balance']:.2f}")
    print(f"  Portfolio value:    ${portfolio['portfolio_value']:.2f}")
    print(f"  Total account value: ${portfolio['total_account_value']:.2f}")

    if not portfolio["holdings"]:
        print("  No holdings yet.")
        return

    print("\n  Holdings:")
    for item in portfolio["holdings"]:
        print(
            f"  {item['symbol']:6}  "
            f"{item['shares']} share(s)  "
            f"Avg: ${item['average_cost']:.2f}  "
            f"Last: ${item['latest_price']:.2f}  "
            f"Value: ${item['market_value']:.2f}  "
            f"P/L: ${item['gain_loss']:.2f}"
        )


def run_app() -> None:
    """Load demo data and run the console app loop."""
    store.load_demo_data()
    print("\n  Trading Platform Demo (Iteration 2)")
    print("  All prices in USD. Console front-end only.")
    while True:
        if not auth.is_logged_in():
            if not run_login_menu():
                print("\n  Goodbye.")
                break
        if auth.is_logged_in():
            if auth.current_role() == "admin":
                run_admin_menu()
            else:
                run_user_menu()
