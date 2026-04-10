"""
Simple browser-based UI for Iteration 2.
Uses only the Python standard library so it works on machines without Tk support.
"""
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Timer
from typing import Dict, Optional
from urllib.parse import parse_qs, quote, urlparse
import webbrowser

from backend import account, admin_tools, auth, performance, store, tickers, trading, watchlist


def _format_money(value: float) -> str:
    return f"${value:.2f}"


def _sidebar_html(role: str, current_path: str) -> str:
    if role == "admin":
        links = [
            ("/admin/users", "Manage Users"),
            ("/admin/tickers", "Manage Tickers"),
            ("/logout", "Logout"),
        ]
    else:
        links = [
            ("/user/profile", "User Profile"),
            ("/user/exchange", "Exchange"),
            ("/user/watchlist", "Watchlist"),
            ("/user/highscores", "Highscores"),
            ("/help", "Help Guide"),
            ("/logout", "Logout"),
        ]

    items = []
    for href, label in links:
        active_class = "nav-link active" if href == current_path else "nav-link"
        items.append(f'<a class="{active_class}" href="{href}">{escape(label)}</a>')
    return "".join(items)


def _layout_html(title: str, body: str, role: Optional[str], current_path: str) -> str:
    sidebar = ""
    if role in ("user", "admin"):
        sidebar = f'<aside class="sidebar">{_sidebar_html(role, current_path)}</aside>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(title)}</title>
  <style>
    body {{
      margin: 0;
      font-family: Arial, sans-serif;
      background: #f5f7fb;
      color: #1f2937;
    }}
    .page {{
      display: flex;
      min-height: 100vh;
    }}
    .sidebar {{
      width: 220px;
      background: #1f3b73;
      padding: 20px 14px;
      box-sizing: border-box;
    }}
    .nav-link {{
      display: block;
      color: white;
      text-decoration: none;
      padding: 12px 14px;
      border-radius: 8px;
      margin-bottom: 8px;
      background: rgba(255, 255, 255, 0.08);
    }}
    .nav-link.active {{
      background: rgba(255, 255, 255, 0.22);
    }}
    .content {{
      flex: 1;
      padding: 24px;
      box-sizing: border-box;
    }}
    .card {{
      background: white;
      border-radius: 12px;
      padding: 18px;
      margin-bottom: 18px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }}
    h1, h2, h3 {{
      margin-top: 0;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
    }}
    .stat {{
      background: #eef3ff;
      border-radius: 10px;
      padding: 14px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 10px;
      background: white;
    }}
    th, td {{
      border: 1px solid #d7ddea;
      padding: 10px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #edf2ff;
    }}
    input, select, button {{
      padding: 8px;
      margin: 4px 0;
      border: 1px solid #bcc7dd;
      border-radius: 6px;
      font: inherit;
    }}
    input[type="number"] {{
      width: 80px;
    }}
    button {{
      background: #1f3b73;
      color: white;
      cursor: pointer;
    }}
    .row {{
      display: flex;
      gap: 10px;
      align-items: center;
      flex-wrap: wrap;
    }}
    .message {{
      padding: 12px 14px;
      border-radius: 8px;
      margin-bottom: 16px;
    }}
    .message.success {{
      background: #e8f7eb;
      color: #1e6a2f;
    }}
    .message.error {{
      background: #fdecec;
      color: #8a1f1f;
    }}
    .auth-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 18px;
    }}
    .tabs {{
      display: flex;
      gap: 10px;
      margin-bottom: 12px;
    }}
    .tab-link {{
      padding: 10px 14px;
      border-radius: 8px;
      text-decoration: none;
      background: #e6ecf9;
      color: #1f3b73;
    }}
    .help-fab {{
      position: fixed;
      bottom: 28px;
      right: 28px;
      width: 52px;
      height: 52px;
      border-radius: 50%;
      background: #1f3b73;
      color: white;
      font-size: 22px;
      font-weight: bold;
      border: none;
      cursor: pointer;
      box-shadow: 0 4px 14px rgba(0,0,0,0.25);
      display: flex;
      align-items: center;
      justify-content: center;
      text-decoration: none;
      z-index: 1000;
    }}
    .help-fab:hover {{ background: #2d52a0; }}
    .help-topic {{
      display: flex;
      align-items: center;
      gap: 14px;
      padding: 16px 18px;
      background: white;
      border-radius: 10px;
      margin-bottom: 10px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.07);
      text-decoration: none;
      color: inherit;
    }}
    .help-topic:hover {{ background: #f0f4ff; }}
    .help-icon {{
      width: 40px;
      height: 40px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      flex-shrink: 0;
    }}
    .help-topic-title {{ font-weight: bold; margin-bottom: 2px; }}
    .help-topic-desc {{ color: #666; font-size: 0.92em; }}
    .help-chevron {{ margin-left: auto; color: #bbb; font-size: 18px; }}
    .help-detail-box {{
      background: white;
      border-radius: 12px;
      padding: 26px 28px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.08);
      max-width: 700px;
    }}
    .help-search {{
      width: 100%;
      max-width: 420px;
      padding: 10px 14px;
      border: 1px solid #c5cfdf;
      border-radius: 8px;
      font: inherit;
      font-size: 0.97em;
      box-sizing: border-box;
      display: block;
      margin-bottom: 18px;
    }}
  </style>
</head>
<body>
  <div class="page">
    {sidebar}
    <main class="content">
      {body}
    </main>
  </div>
  <a href="/help" class="help-fab" title="Help Guide">?</a>
</body>
</html>"""


HELP_TOPICS = [
    {
        "id": "getting-started",
        "icon": "🚀",
        "bg": "#f9fbe7",
        "title": "Getting Started Quickly",
        "desc": "New here? A quick checklist to make your first trade.",
        "content": """
          <ol>
            <li><strong>Create an account</strong> on the Login page.</li>
            <li><strong>Deposit funds</strong> via User Profile &rarr; Account Actions.</li>
            <li><strong>Browse the Exchange</strong> to find tickers you like.</li>
            <li>Optionally <strong>add tickers to your Watchlist</strong> to monitor them first.</li>
            <li>Enter a share count and click <strong>Buy</strong>.</li>
            <li>Track your gains on the <strong>User Profile</strong> page.</li>
            <li>Compete on the <strong>Highscores</strong> leaderboard!</li>
          </ol>
        """,
    },
    {
        "id": "stock-trading",
        "icon": "📈",
        "bg": "#fff3e0",
        "title": "What is Stock Trading?",
        "desc": "Buy shares in companies, sell them later for a profit (or loss).",
        "content": """
          <p>Stock trading is the buying and selling of shares in publicly listed companies or ETFs.
          When you buy a share you own a small piece of that company.
          If the company grows in value your shares are worth more &mdash; sell them for a profit.</p>
          <p>On this platform you trade with <strong>virtual money</strong>, so you can practise risk-free.</p>
          <ul>
            <li><strong>Buy low, sell high</strong> &mdash; the classic goal of every trader.</li>
            <li>Prices update over time &mdash; watch the Exchange for opportunities.</li>
            <li>Your total account value = cash balance + market value of all holdings.</li>
          </ul>
        """,
    },
    {
        "id": "cash-balance",
        "icon": "💵",
        "bg": "#e8f5e9",
        "title": "Cash Balance &amp; Deposits",
        "desc": "Your cash balance is the money available to buy shares.",
        "content": """
          <p>Your <strong>cash balance</strong> is virtual money in your account ready to spend on shares.
          It does <em>not</em> include the value of shares you already own.</p>
          <h3>Depositing Funds</h3>
          <p>Go to <strong>User Profile &rarr; Account Actions</strong> and enter an amount in the Deposit field.
          Deposits appear in your balance immediately.</p>
          <h3>Withdrawing Funds</h3>
          <p>You can withdraw cash as long as you have sufficient balance.
          All transactions appear in your <strong>Transaction History</strong> table.</p>
        """,
    },
    {
        "id": "buy-shares",
        "icon": "🛒",
        "bg": "#e3f2fd",
        "title": "How to Buy Shares",
        "desc": "Pick a ticker on the Exchange, enter a share count, and hit Buy.",
        "content": """
          <ol>
            <li>Navigate to the <strong>Exchange</strong> page from the sidebar.</li>
            <li>Browse the list of available tickers &mdash; each row shows price and daily change.</li>
            <li>In the <em>Actions</em> column, type the number of shares you want.</li>
            <li>Click <strong>Buy</strong>. The total cost (shares &times; price) is deducted from your cash balance.</li>
          </ol>
          <p><strong>Note:</strong> You cannot buy more shares than your cash balance allows.</p>
        """,
    },
    {
        "id": "sell-shares",
        "icon": "💸",
        "bg": "#fce4ec",
        "title": "How to Sell Shares",
        "desc": "Sell shares you own from the Exchange or your Profile.",
        "content": """
          <p>You can sell from two places:</p>
          <ul>
            <li><strong>Exchange page</strong> &mdash; find the ticker and enter a quantity in the Sell box.</li>
            <li><strong>User Profile &rarr; Owned Tickers</strong> &mdash; sell directly from your holdings table.</li>
          </ul>
          <p>Proceeds (shares &times; current price) are added to your cash balance.
          If the price rose since you bought, you profit; if it fell, you take a loss.</p>
          <p>You cannot sell more shares than you own.</p>
        """,
    },
    {
        "id": "watchlist",
        "icon": "👁️",
        "bg": "#e0f7fa",
        "title": "Watchlist",
        "desc": "Track tickers you're interested in without buying them yet.",
        "content": """
          <p>The <strong>Watchlist</strong> lets you monitor tickers you are considering buying,
          without committing any funds.</p>
          <h3>Adding a Ticker</h3>
          <p>Go to <strong>Watchlist</strong> in the sidebar, choose a ticker from the dropdown,
          and click <em>Add to Watchlist</em>.</p>
          <h3>What You See</h3>
          <ul>
            <li>Current price of each watched ticker.</li>
            <li>Daily change percentage &mdash; green for gains, red for losses.</li>
          </ul>
          <h3>Removing Tickers</h3>
          <p>Click <em>Remove</em> next to any ticker to stop tracking it,
          or use <em>Clear Watchlist</em> to remove everything at once.</p>
          <p>Your watchlist is personal &mdash; other users cannot see it.</p>
        """,
    },
    {
        "id": "profit-loss",
        "icon": "📊",
        "bg": "#f3e5f5",
        "title": "Profit & Loss (P/L)",
        "desc": "P/L tells you how much money you've made or lost.",
        "content": """
          <p>Two P/L figures appear on your profile:</p>
          <ul>
            <li><strong>Daily P/L</strong> &mdash; gains or losses since today's session started.</li>
            <li><strong>Total (Lifetime) P/L</strong> &mdash; net profit or loss across all trades ever made.</li>
          </ul>
          <p>P/L = <code>(current market value + cash withdrawn) &minus; (cash deposited)</code>.</p>
          <p>These figures feed the <strong>Highscores</strong> leaderboard.</p>
        """,
    },
    {
        "id": "ticker",
        "icon": "🏷️",
        "bg": "#fff8e1",
        "title": "What is a Ticker?",
        "desc": "A short code that identifies a stock or ETF (e.g. AAPL, SPY).",
        "content": """
          <p>A <strong>ticker symbol</strong> is a unique abbreviation for a publicly traded asset.
          Apple Inc. trades as <strong>AAPL</strong>; the S&amp;P 500 ETF trades as <strong>SPY</strong>.</p>
          <p>On this platform tickers can be:</p>
          <ul>
            <li><strong>Stock</strong> &mdash; shares in an individual company.</li>
            <li><strong>ETF</strong> &mdash; a basket of assets that tracks an index or sector.</li>
          </ul>
        """,
    },
    {
        "id": "highscores",
        "icon": "🏆",
        "bg": "#fffde7",
        "title": "Highscores",
        "desc": "See how you rank against other users by daily or lifetime profit.",
        "content": """
          <p>The <strong>Highscores</strong> page shows two leaderboards:</p>
          <ul>
            <li><strong>Top 10 Daily Profit</strong> &mdash; who made the most money today.</li>
            <li><strong>Top 10 Lifetime Profit</strong> &mdash; who has the best all-time record.</li>
          </ul>
          <p>Climb the rankings by making smart trades!</p>
        """,
    },
    {
        "id": "average-cost",
        "icon": "🧮",
        "bg": "#fbe9e7",
        "title": "Average Cost",
        "desc": "The average price you paid per share across all your purchases.",
        "content": """
          <p>When you buy the same ticker at different prices the <strong>average cost</strong>
          is the weighted mean of all your purchase prices.</p>
          <p><strong>Example:</strong> 10 shares at $10 + 10 more at $20 = average cost of <strong>$15</strong>.</p>
          <p>This appears in your <em>Owned Tickers</em> table, helping you understand your position.</p>
        """,
    },
    {
        "id": "market-value",
        "icon": "🏦",
        "bg": "#e8eaf6",
        "title": "Market Value",
        "desc": "What your holdings are worth right now at current prices.",
        "content": """
          <p><strong>Market Value</strong> = number of shares &times; current price.</p>
          <p>Your <strong>Total Account Value</strong> is your cash balance <em>plus</em>
          the combined market value of all your holdings &mdash; the most complete picture of your account.</p>
        """,
    },
    {
        "id": "transaction-history",
        "icon": "🧾",
        "bg": "#e0f2f1",
        "title": "Transaction History",
        "desc": "A full log of every deposit, withdrawal, buy, and sell.",
        "content": """
          <p>Every action that changes your cash balance is recorded in <strong>Transaction History</strong>
          on your User Profile page. Each entry shows:</p>
          <ul>
            <li><strong>Timestamp</strong> &mdash; when the action occurred.</li>
            <li><strong>Type</strong> &mdash; Deposit, Withdrawal, Buy, or Sell.</li>
            <li><strong>Amount</strong> &mdash; the dollar value of the transaction.</li>
            <li><strong>Details</strong> &mdash; for trades: symbol, shares, and price per share.</li>
            <li><strong>Balance After</strong> &mdash; your cash balance immediately after.</li>
          </ul>
        """,
    },
]


class TradingRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path in ("/", "/login"):
            self._render_login_page(params)
            return
        if path == "/logout":
            auth.logout()
            self._redirect("/login?message=Logged%20out%20successfully.")
            return
        if path == "/user/profile":
            if not self._require_role("user"):
                return
            self._render_user_profile(params)
            return
        if path == "/user/exchange":
            if not self._require_role("user"):
                return
            self._render_exchange_page(params)
            return
        if path == "/user/highscores":
            if not self._require_role("user"):
                return
            self._render_highscores_page(params)
            return
        if path == "/user/watchlist":
            if not self._require_role("user"):
                return
            self._render_watchlist_page(params)
            return
        if path == "/help":
            self._render_help_page(params)
            return
        if path == "/admin/users":
            if not self._require_role("admin"):
                return
            self._render_admin_users_page(params)
            return
        if path == "/admin/tickers":
            if not self._require_role("admin"):
                return
            self._render_admin_tickers_page(params)
            return

        self.send_error(404, "Page not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        form = self._read_form_data()

        if path == "/login-user":
            self._handle_login_user(form)
            return
        if path == "/login-admin":
            self._handle_login_admin(form)
            return
        if path == "/register":
            self._handle_register(form)
            return
        if path == "/trade/buy":
            self._handle_buy(form)
            return
        if path == "/trade/sell":
            self._handle_sell(form)
            return
        if path == "/account/deposit":
            self._handle_deposit(form)
            return
        if path == "/account/withdraw":
            self._handle_withdraw(form)
            return
        if path == "/admin/add-user":
            self._handle_admin_add_user(form)
            return
        if path == "/admin/remove-user":
            self._handle_admin_remove_user(form)
            return
        if path == "/admin/add-ticker":
            self._handle_admin_add_ticker(form)
            return
        if path == "/admin/remove-ticker":
            self._handle_admin_remove_ticker(form)
            return
        if path == "/admin/update-ticker-price":
            self._handle_admin_update_ticker_price(form)
            return
        if path == "/watchlist/add":
            self._handle_watchlist_add(form)
            return
        if path == "/watchlist/remove":
            self._handle_watchlist_remove(form)
            return
        if path == "/watchlist/clear":
            self._handle_watchlist_clear(form)
            return

        self.send_error(404, "Action not found")

    def _read_form_data(self) -> Dict[str, str]:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw_data = self.rfile.read(content_length).decode("utf-8")
        parsed = parse_qs(raw_data)
        return {key: values[0] for key, values in parsed.items()}

    def _write_html(self, html: str) -> None:
        encoded = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def _redirect(self, location: str) -> None:
        self.send_response(303)
        self.send_header("Location", location)
        self.end_headers()

    def _require_role(self, expected_role: str) -> bool:
        if not auth.is_logged_in() or auth.current_role() != expected_role:
            self._redirect("/login?error=Please%20log%20in%20first.")
            return False
        return True

    def _messages_html(self, params: Dict[str, list]) -> str:
        parts = []
        message = params.get("message", [""])[0]
        error = params.get("error", [""])[0]
        if message:
            parts.append(f'<div class="message success">{escape(message)}</div>')
        if error:
            parts.append(f'<div class="message error">{escape(error)}</div>')
        return "".join(parts)

    def _render_login_page(self, params: Dict[str, list]) -> None:
        body = f"""
        <div class="card">
          <h1>Trading Platform</h1>
          <p>Log in, create an account, or sign in as admin.</p>
          {self._messages_html(params)}
          <div class="auth-grid">
            <section class="card">
              <h2>Login as User</h2>
              <form method="post" action="/login-user">
                <div><input name="username" placeholder="Username" required></div>
                <div><input type="password" name="password" placeholder="Password" required></div>
                <button type="submit">Login as User</button>
              </form>
            </section>
            <section class="card">
              <h2>Login as Admin</h2>
              <form method="post" action="/login-admin">
                <div><input name="username" placeholder="Admin username" required></div>
                <div><input type="password" name="password" placeholder="Password" required></div>
                <button type="submit">Login as Admin</button>
              </form>
            </section>
            <section class="card">
              <h2>Create Account</h2>
              <form method="post" action="/register">
                <div><input name="username" placeholder="Username" required></div>
                <div><input type="password" name="password" placeholder="Password" required></div>
                <div><input type="password" name="confirm_password" placeholder="Confirm password" required></div>
                <button type="submit">Create Account</button>
              </form>
            </section>
          </div>
        </div>
        """
        self._write_html(_layout_html("Login", body, None, "/login"))

    def _render_user_profile(self, params: Dict[str, list]) -> None:
        profile = account.get_current_user_dashboard_data()
        if not profile:
            self._redirect("/login?error=Please%20log%20in%20first.")
            return

        holdings_rows = []
        for item in profile["holdings"]:
            symbol = escape(item["symbol"])
            holdings_rows.append(
                f"""
                <tr>
                  <td>{symbol}</td>
                  <td>{escape(item['name'])}</td>
                  <td>{item['shares']}</td>
                  <td>{_format_money(item['average_cost'])}</td>
                  <td>{_format_money(item['latest_price'])}</td>
                  <td>{_format_money(item['market_value'])}</td>
                  <td>{_format_money(item['gain_loss'])}</td>
                  <td>
                    <form method="post" action="/trade/buy" class="row">
                      <input type="hidden" name="symbol" value="{symbol}">
                      <input type="hidden" name="next" value="/user/profile">
                      <input type="number" name="shares" min="1" value="1" required>
                      <button type="submit">Buy</button>
                    </form>
                    <form method="post" action="/trade/sell" class="row">
                      <input type="hidden" name="symbol" value="{symbol}">
                      <input type="hidden" name="next" value="/user/profile">
                      <input type="number" name="shares" min="1" value="1" required>
                      <button type="submit">Sell</button>
                    </form>
                  </td>
                </tr>
                """
            )
        if not holdings_rows:
            holdings_rows.append('<tr><td colspan="8">No tickers owned yet.</td></tr>')

        history_rows = []
        for entry in account.get_transaction_history():
            details = ""
            if "symbol" in entry:
                details = (
                    f"{escape(entry['symbol'])} x{entry.get('shares', 0)} "
                    f"@ {_format_money(entry.get('price_per_share', 0.0))}"
                )
            history_rows.append(
                f"""
                <tr>
                  <td>{escape(entry['timestamp'])}</td>
                  <td>{escape(entry['type'].title())}</td>
                  <td>{_format_money(entry['amount'])}</td>
                  <td>{escape(details)}</td>
                  <td>{_format_money(entry['balance_after'])}</td>
                </tr>
                """
            )
        if not history_rows:
            history_rows.append('<tr><td colspan="5">No transactions found.</td></tr>')

        body = f"""
        <h1>User Profile</h1>
        {self._messages_html(params)}
        <div class="card">
          <div class="grid">
            <div class="stat"><strong>Username</strong><br>{escape(profile['username'])}</div>
            <div class="stat"><strong>Cash Balance</strong><br>{_format_money(profile['cash_balance'])}</div>
            <div class="stat"><strong>Total Value</strong><br>{_format_money(profile['total_account_value'])}</div>
            <div class="stat"><strong>Daily Profit/Loss</strong><br>{_format_money(profile['daily_profit_loss'])}</div>
            <div class="stat"><strong>Total Profit/Loss</strong><br>{_format_money(profile['total_profit_loss'])}</div>
          </div>
        </div>
        <div class="card">
          <h2>Account Actions</h2>
          <div class="row">
            <form method="post" action="/account/deposit">
              <input type="hidden" name="next" value="/user/profile">
              <input name="amount" placeholder="Deposit amount" required>
              <button type="submit">Deposit</button>
            </form>
            <form method="post" action="/account/withdraw">
              <input type="hidden" name="next" value="/user/profile">
              <input name="amount" placeholder="Withdraw amount" required>
              <button type="submit">Withdraw</button>
            </form>
          </div>
        </div>
        <div class="card">
          <h2>Owned Tickers</h2>
          <table>
            <tr>
              <th>Symbol</th><th>Name</th><th>Shares</th><th>Avg Cost</th>
              <th>Last Price</th><th>Market Value</th><th>P/L</th><th>Actions</th>
            </tr>
            {''.join(holdings_rows)}
          </table>
        </div>
        <div class="card">
          <h2>Transaction History</h2>
          <table>
            <tr>
              <th>Timestamp</th><th>Type</th><th>Amount</th><th>Details</th><th>Balance After</th>
            </tr>
            {''.join(history_rows)}
          </table>
        </div>
        """
        self._write_html(_layout_html("User Profile", body, "user", "/user/profile"))

    def _render_exchange_page(self, params: Dict[str, list]) -> None:
        rows_html = []
        for row in tickers.list_exchange_rows():
            latest_price = "N/A" if row["latest_price"] is None else _format_money(row["latest_price"])
            daily_change = "N/A" if row["daily_change_percent"] is None else f"{row['daily_change_percent']:.2f}%"
            symbol = escape(row["symbol"])
            rows_html.append(
                f"""
                <tr>
                  <td>{symbol}</td>
                  <td>{escape(row['name'])}</td>
                  <td>{escape(row['type'])}</td>
                  <td>{latest_price}</td>
                  <td>{daily_change}</td>
                  <td>
                    <form method="post" action="/trade/buy" class="row">
                      <input type="hidden" name="symbol" value="{symbol}">
                      <input type="hidden" name="next" value="/user/exchange">
                      <input type="number" name="shares" min="1" value="1" required>
                      <button type="submit">Buy</button>
                    </form>
                    <form method="post" action="/trade/sell" class="row">
                      <input type="hidden" name="symbol" value="{symbol}">
                      <input type="hidden" name="next" value="/user/exchange">
                      <input type="number" name="shares" min="1" value="1" required>
                      <button type="submit">Sell</button>
                    </form>
                  </td>
                </tr>
                """
            )

        body = f"""
        <h1>Exchange</h1>
        {self._messages_html(params)}
        <div class="card">
          <strong>Available Funds:</strong> {_format_money(account.get_balance())}
        </div>
        <div class="card">
          <h2>Available Tickers</h2>
          <table>
            <tr>
              <th>Symbol</th><th>Name</th><th>Type</th>
              <th>Latest Price</th><th>Daily Change</th><th>Actions</th>
            </tr>
            {''.join(rows_html)}
          </table>
        </div>
        """
        self._write_html(_layout_html("Exchange", body, "user", "/user/exchange"))

    def _render_highscores_page(self, params: Dict[str, list]) -> None:
        daily_rows = []
        for row in performance.get_top_users_by_daily_profit():
            daily_rows.append(
                f"""
                <tr>
                  <td>{escape(row['username'])}</td>
                  <td>{_format_money(row['daily_profit_loss'])}</td>
                  <td>{_format_money(row['total_profit_loss'])}</td>
                  <td>{_format_money(row['total_account_value'])}</td>
                </tr>
                """
            )

        lifetime_rows = []
        for row in performance.get_top_users_by_lifetime_profit():
            lifetime_rows.append(
                f"""
                <tr>
                  <td>{escape(row['username'])}</td>
                  <td>{_format_money(row['daily_profit_loss'])}</td>
                  <td>{_format_money(row['total_profit_loss'])}</td>
                  <td>{_format_money(row['total_account_value'])}</td>
                </tr>
                """
            )

        body = f"""
        <h1>Highscores</h1>
        {self._messages_html(params)}
        <div class="tabs">
          <a class="tab-link" href="#daily">Top 10 Daily Profit</a>
          <a class="tab-link" href="#lifetime">Top 10 Lifetime Profit</a>
        </div>
        <div class="card" id="daily">
          <h2>Top 10 Daily Profit</h2>
          <table>
            <tr><th>Username</th><th>Daily P/L</th><th>Lifetime P/L</th><th>Total Value</th></tr>
            {''.join(daily_rows)}
          </table>
        </div>
        <div class="card" id="lifetime">
          <h2>Top 10 Lifetime Profit</h2>
          <table>
            <tr><th>Username</th><th>Daily P/L</th><th>Lifetime P/L</th><th>Total Value</th></tr>
            {''.join(lifetime_rows)}
          </table>
        </div>
        """
        self._write_html(_layout_html("Highscores", body, "user", "/user/highscores"))

    def _render_watchlist_page(self, params: Dict[str, list]) -> None:
        entries = watchlist.get_watchlist()
        rows_html = []
        for entry in entries:
            symbol = escape(entry["symbol"])
            price = "N/A" if entry["latest_price"] is None else _format_money(entry["latest_price"])
            change = "N/A" if entry["change_percent"] is None else f"{entry['change_percent']:.2f}%"
            change_color = "green" if entry["change_percent"] and entry["change_percent"] >= 0 else "red"
            rows_html.append(f"""
                <tr>
                  <td>{symbol}</td>
                  <td>{escape(entry['name'])}</td>
                  <td>{price}</td>
                  <td style="color:{change_color};font-weight:bold">{change}</td>
                  <td>
                    <form method="post" action="/watchlist/remove">
                      <input type="hidden" name="symbol" value="{symbol}">
                      <button type="submit">Remove</button>
                    </form>
                  </td>
                </tr>
            """)

        all_tickers = tickers.list_exchange_rows()
        options_html = "".join(
            f'<option value="{escape(t["symbol"])}">{escape(t["symbol"])} &mdash; {escape(t["name"])}</option>'
            for t in all_tickers
        )

        empty_msg = "" if rows_html else '<p style="color:#888">Your watchlist is empty. Add a ticker below.</p>'

        body = f"""
        <h1>Watchlist</h1>
        {self._messages_html(params)}
        <div class="card">
          <h2>Add Ticker to Watchlist</h2>
          <form method="post" action="/watchlist/add" class="row">
            <select name="symbol" required>
              <option value="">-- Select a ticker --</option>
              {options_html}
            </select>
            <button type="submit">Add to Watchlist</button>
          </form>
        </div>
        <div class="card">
          <h2>Your Watchlist</h2>
          {empty_msg}
          {'<table><tr><th>Symbol</th><th>Name</th><th>Price</th><th>Daily Change</th><th>Action</th></tr>' + "".join(rows_html) + "</table>" if rows_html else ""}
          {'''<form method="post" action="/watchlist/clear" style="margin-top:1rem">
            <button type="submit" onclick="return confirm(\'Clear your entire watchlist?\')">Clear Watchlist</button>
          </form>''' if rows_html else ""}
        </div>
        """
        self._write_html(_layout_html("Watchlist", body, "user", "/user/watchlist"))

    def _render_help_page(self, params: Dict[str, list]) -> None:
        role = auth.current_role() if auth.is_logged_in() else None
        topic_id = params.get("topic", [""])[0]

        if topic_id:
            matched = next((t for t in HELP_TOPICS if t["id"] == topic_id), None)
            if matched:
                body = f"""
                <a href="/help" style="color:#1f3b73;text-decoration:none;font-size:0.9em;">&#8592; Back to Help Guide</a>
                <h1 style="margin-top:10px;">{matched['icon']} {matched['title']}</h1>
                <div class="help-detail-box">
                  {matched['content']}
                </div>
                """
                role_for_layout = role if role in ("user", "admin") else None
                self._write_html(_layout_html(matched["title"] + " — Help", body, role_for_layout, "/help"))
                return

        topic_items = "".join(
            f"""<a class="help-topic" href="/help?topic={t['id']}">
              <span class="help-icon" style="background:{t['bg']}">{t['icon']}</span>
              <span>
                <div class="help-topic-title">{escape(t['title'])}</div>
                <div class="help-topic-desc">{escape(t['desc'])}</div>
              </span>
              <span class="help-chevron">&#9654;</span>
            </a>"""
            for t in HELP_TOPICS
        )

        body = f"""
        <h1>&#128218; Beginner's Guide</h1>
        <p style="color:#555;margin-bottom:16px;">
          New to trading? Click any topic to learn more.
          Return here any time by clicking the <strong>?</strong> button in the corner.
        </p>
        <input class="help-search" type="text" id="helpSearch" placeholder="Search topics..."
               oninput="filterTopics(this.value)">
        <div id="helpTopicList">
          {topic_items}
        </div>
        <script>
          function filterTopics(q) {{
            q = q.toLowerCase();
            document.querySelectorAll('.help-topic').forEach(function(el) {{
              el.style.display = el.innerText.toLowerCase().includes(q) ? 'flex' : 'none';
            }});
          }}
        </script>
        """
        role_for_layout = role if role in ("user", "admin") else None
        self._write_html(_layout_html("Help Guide", body, role_for_layout, "/help"))

    def _render_admin_users_page(self, params: Dict[str, list]) -> None:
        rows_html = []
        for username in sorted(store.get_users()):
            summary = performance.get_user_progress_summary(username)
            safe_username = escape(username)
            rows_html.append(
                f"""
                <tr>
                  <td>{safe_username}</td>
                  <td>{_format_money(summary['cash_balance'])}</td>
                  <td>{_format_money(summary['net_deposits'])}</td>
                  <td>{_format_money(summary['total_profit_loss'])}</td>
                  <td>
                    <form method="post" action="/admin/remove-user">
                      <input type="hidden" name="username" value="{safe_username}">
                      <button type="submit">Remove</button>
                    </form>
                  </td>
                </tr>
                """
            )

        body = f"""
        <h1>Manage Users</h1>
        {self._messages_html(params)}
        <div class="card">
          <h2>Add User</h2>
          <form method="post" action="/admin/add-user" class="row">
            <input name="username" placeholder="Username" required>
            <input name="password" placeholder="Password" required>
            <input name="starting_balance" placeholder="Starting balance" value="0">
            <button type="submit">Add User</button>
          </form>
        </div>
        <div class="card">
          <h2>Existing Users</h2>
          <table>
            <tr>
              <th>Username</th><th>Cash Balance</th><th>Net Deposits</th>
              <th>Lifetime P/L</th><th>Action</th>
            </tr>
            {''.join(rows_html)}
          </table>
        </div>
        """
        self._write_html(_layout_html("Manage Users", body, "admin", "/admin/users"))

    def _render_admin_tickers_page(self, params: Dict[str, list]) -> None:
        rows_html = []
        for row in tickers.list_exchange_rows():
            safe_symbol = escape(row["symbol"])
            latest_price = "N/A" if row["latest_price"] is None else _format_money(row["latest_price"])
            daily_change = "N/A" if row["daily_change_percent"] is None else f"{row['daily_change_percent']:.2f}%"
            rows_html.append(
                f"""
                <tr>
                  <td>{safe_symbol}</td>
                  <td>{escape(row['name'])}</td>
                  <td>{escape(row['type'])}</td>
                  <td>{latest_price}</td>
                  <td>{daily_change}</td>
                  <td>
                    <form method="post" action="/admin/remove-ticker">
                      <input type="hidden" name="symbol" value="{safe_symbol}">
                      <button type="submit">Remove</button>
                    </form>
                  </td>
                </tr>
                """
            )

        body = f"""
        <h1>Manage Tickers</h1>
        {self._messages_html(params)}
        <div class="card">
          <h2>Add Ticker</h2>
          <form method="post" action="/admin/add-ticker" class="row">
            <input name="symbol" placeholder="Ticker symbol" required>
            <input name="name" placeholder="Ticker name" required>
            <select name="ticker_type">
              <option value="stock">stock</option>
              <option value="etf">etf</option>
            </select>
            <input name="initial_price" placeholder="Initial price" required>
            <button type="submit">Add Ticker</button>
          </form>
        </div>
        <div class="card">
          <h2>Update Existing Ticker Price</h2>
          <form method="post" action="/admin/update-ticker-price" class="row">
            <input name="symbol" placeholder="Ticker symbol" required>
            <input name="updated_price" placeholder="New price" required>
            <input name="price_date" placeholder="Optional date or timestamp">
            <button type="submit">Update Price</button>
          </form>
        </div>
        <div class="card">
          <h2>Existing Tickers</h2>
          <table>
            <tr>
              <th>Symbol</th><th>Name</th><th>Type</th>
              <th>Latest Price</th><th>Daily Change</th><th>Action</th>
            </tr>
            {''.join(rows_html)}
          </table>
        </div>
        """
        self._write_html(_layout_html("Manage Tickers", body, "admin", "/admin/tickers"))

    # ── POST handlers ──────────────────────────────────────────────────────

    def _handle_login_user(self, form: Dict[str, str]) -> None:
        username = form.get("username", "").strip()
        password = form.get("password", "").strip()
        if auth.login_user(username, password):
            self._redirect("/user/profile?message=Welcome%20to%20your%20account.")
            return
        self._redirect("/login?error=Invalid%20username%20or%20password.")

    def _handle_login_admin(self, form: Dict[str, str]) -> None:
        username = form.get("username", "").strip()
        password = form.get("password", "").strip()
        if auth.login_admin(username, password):
            self._redirect("/admin/users?message=Welcome%20admin.")
            return
        self._redirect("/login?error=Invalid%20admin%20credentials.")

    def _handle_register(self, form: Dict[str, str]) -> None:
        username = form.get("username", "").strip()
        password = form.get("password", "").strip()
        confirm_password = form.get("confirm_password", "").strip()
        if password != confirm_password:
            self._redirect("/login?error=Passwords%20do%20not%20match.")
            return
        try:
            auth.register_user(username, password)
            auth.login_user(username, password)
        except ValueError as exc:
            self._redirect("/login?error=" + quote(str(exc)))
            return
        self._redirect("/user/profile?message=Account%20created%20successfully.")

    def _handle_buy(self, form: Dict[str, str]) -> None:
        if not self._require_role("user"):
            return
        next_page = form.get("next", "/user/exchange")
        try:
            trading.buy_ticker(form.get("symbol", ""), form.get("shares", ""))
        except ValueError as exc:
            self._redirect(next_page + "?error=" + quote(str(exc)))
            return
        self._redirect(next_page + "?message=" + quote("Ticker bought successfully."))

    def _handle_sell(self, form: Dict[str, str]) -> None:
        if not self._require_role("user"):
            return
        next_page = form.get("next", "/user/exchange")
        try:
            trading.sell_ticker(form.get("symbol", ""), form.get("shares", ""))
        except ValueError as exc:
            self._redirect(next_page + "?error=" + quote(str(exc)))
            return
        self._redirect(next_page + "?message=" + quote("Ticker sold successfully."))

    def _handle_deposit(self, form: Dict[str, str]) -> None:
        if not self._require_role("user"):
            return
        next_page = form.get("next", "/user/profile")
        try:
            account.deposit_money(form.get("amount", ""))
        except ValueError as exc:
            self._redirect(next_page + "?error=" + quote(str(exc)))
            return
        self._redirect(next_page + "?message=" + quote("Deposit completed."))

    def _handle_withdraw(self, form: Dict[str, str]) -> None:
        if not self._require_role("user"):
            return
        next_page = form.get("next", "/user/profile")
        try:
            account.withdraw_money(form.get("amount", ""))
        except ValueError as exc:
            self._redirect(next_page + "?error=" + quote(str(exc)))
            return
        self._redirect(next_page + "?message=" + quote("Withdrawal completed."))

    def _handle_admin_add_user(self, form: Dict[str, str]) -> None:
        if not self._require_role("admin"):
            return
        try:
            admin_tools.add_user_account(
                form.get("username", ""),
                form.get("password", ""),
                form.get("starting_balance", "0"),
            )
        except ValueError as exc:
            self._redirect("/admin/users?error=" + quote(str(exc)))
            return
        self._redirect("/admin/users?message=" + quote("User added successfully."))

    def _handle_admin_remove_user(self, form: Dict[str, str]) -> None:
        if not self._require_role("admin"):
            return
        try:
            admin_tools.remove_user_account(form.get("username", ""))
        except ValueError as exc:
            self._redirect("/admin/users?error=" + quote(str(exc)))
            return
        self._redirect("/admin/users?message=" + quote("User removed successfully."))

    def _handle_admin_add_ticker(self, form: Dict[str, str]) -> None:
        if not self._require_role("admin"):
            return
        try:
            admin_tools.add_ticker_listing(
                form.get("symbol", ""),
                form.get("name", ""),
                form.get("ticker_type", ""),
                form.get("initial_price", ""),
            )
        except ValueError as exc:
            self._redirect("/admin/tickers?error=" + quote(str(exc)))
            return
        self._redirect("/admin/tickers?message=" + quote("Ticker added successfully."))

    def _handle_admin_remove_ticker(self, form: Dict[str, str]) -> None:
        if not self._require_role("admin"):
            return
        try:
            admin_tools.remove_ticker_listing(form.get("symbol", ""))
        except ValueError as exc:
            self._redirect("/admin/tickers?error=" + quote(str(exc)))
            return
        self._redirect("/admin/tickers?message=" + quote("Ticker removed successfully."))

    def _handle_admin_update_ticker_price(self, form: Dict[str, str]) -> None:
        if not self._require_role("admin"):
            return
        try:
            result = admin_tools.update_ticker_price(
                form.get("symbol", ""),
                form.get("updated_price", ""),
                form.get("price_date", ""),
            )
        except ValueError as exc:
            self._redirect("/admin/tickers?error=" + quote(str(exc)))
            return
        message = (
            f"Updated {result['symbol']} price to "
            f"{_format_money(result['updated_price'])}."
        )
        self._redirect("/admin/tickers?message=" + quote(message))

    def _handle_watchlist_add(self, form: Dict[str, str]) -> None:
        symbol = form.get("symbol", "").strip()
        try:
            watchlist.add_to_watchlist(symbol)
            self._redirect(f"/user/watchlist?message={quote(symbol.upper() + ' added to watchlist.')}")
        except ValueError as exc:
            self._redirect(f"/user/watchlist?error={quote(str(exc))}")

    def _handle_watchlist_remove(self, form: Dict[str, str]) -> None:
        symbol = form.get("symbol", "").strip()
        try:
            watchlist.remove_from_watchlist(symbol)
            self._redirect(f"/user/watchlist?message={quote(symbol.upper() + ' removed from watchlist.')}")
        except ValueError as exc:
            self._redirect(f"/user/watchlist?error={quote(str(exc))}")

    def _handle_watchlist_clear(self, form: Dict[str, str]) -> None:
        watchlist.clear_watchlist()
        self._redirect("/user/watchlist?message=Watchlist+cleared.")

    def log_message(self, format: str, *args) -> None:
        return


def _build_server(start_port: int = 8000) -> ThreadingHTTPServer:
    port = start_port
    while True:
        try:
            return ThreadingHTTPServer(("127.0.0.1", port), TradingRequestHandler)
        except OSError:
            port += 1


def main() -> None:
    store.load_demo_data()
    server = _build_server()
    host, port = server.server_address
    url = f"http://{host}:{port}/login"
    print(f"Trading Platform running at {url}")
    print("Press Ctrl+C to stop the server.")
    Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
