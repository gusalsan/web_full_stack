import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks."""
    user_id = session["user_id"]

    # Obtain portfolio
    stocks = db.execute(
        "SELECT symbol, shares FROM portfolio WHERE user_id = ?",
        user_id
    )

    # Obtain cash
    cash_row = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
    cash = cash_row[0]["cash"]

    # Add name and stock to symbols
    total = cash
    for stock in stocks:
        quote = lookup(stock["symbol"])
        if quote:
            stock["name"] = quote["name"]
            stock["price"] = quote["price"]
            stock["total"] = stock["price"] * stock["shares"]
            total += stock["total"]
        else:
            stock["name"] = "Unknown"
            stock["price"] = 0
            stock["total"] = 0

    return render_template("index.html", stocks=stocks, cash=cash, grand_total=total)


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":
        # Check if symbol exists
        symbol = request.form.get("symbol")
        if not symbol:
            return apology("You must write a symbol")

        # Check if quantity exists and is a positive number
        shares = request.form.get("shares")
        if not shares:
            return apology("You must provide a quantity")
        try:
            shares = int(shares)
            if shares <= 0:
                return apology("You must buy at least 1")
        except ValueError:
            return apology("You must provide a positive number")

        # Take the price of one symbol (if exists)
        symbol_value = lookup(symbol)
        if not symbol_value:
            return apology("Your symbol does not exist")

        # Multiply the price by quantity
        price = symbol_value["price"]
        total_cost = price * shares

        # Take the cash of the usuary
        user_id = session["user_id"]
        cash_row = db.execute("SELECT cash FROM users WHERE id=?", user_id)
        cash = cash_row[0]["cash"]

        # Check if the user can make the transaction
        if cash < total_cost:
            return apology("Your cash is not enough for make the transaction")

        # Register the transaction
        db.execute(
            "INSERT INTO transactions (user_id, symbol, shares, price, type) VALUES(?, ?, ?, ?, 'buy')",
            user_id, symbol, shares, price
        )

        # Update salary
        db.execute(
            "UPDATE users SET cash = cash - ? WHERE id = ?", total_cost, user_id
        )
        # Update portfolio
        portfolio = db.execute(
            "SELECT shares FROM portfolio WHERE user_id = ? AND symbol = ?",
            user_id, symbol
        )

        if len(portfolio) == 0:
            db.execute(
                "INSERT INTO portfolio (user_id, symbol, shares) VALUES (?, ?, ?)",
                user_id, symbol, shares
            )
        else:
            db.execute(
                "UPDATE portfolio SET shares = shares + ? WHERE user_id= ? AND symbol = ?",
                shares, user_id, symbol
            )

        return redirect("/")

    else:
        return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    user_id = session["user_id"]

    # Obtain the transactions of the user
    transactions = db.execute(
        "SELECT symbol, type, shares, price, timestamp FROM transactions WHERE user_id = ? ORDER BY timestamp DESC",
        user_id
    )

    return render_template("history.html", transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():

    if request.method == "POST":
        symbol = request.form.get("symbol")
        """Get stock quote."""
        if not symbol:
            return apology("You must write a symbol")

        symbol_value = lookup(symbol)
        if not symbol_value:
            return apology("This symbol does not exist")

        return render_template("quoted.html", symbol=symbol_value["symbol"],
                               name=symbol_value["name"], price=symbol_value["price"])

    else:
        return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        """Register user"""
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        if not username:
            return apology("Please provide a username")

        if not password:
            return apology("Please provide a password")

        if confirmation != password:
            return apology("Password dont match")

        hash_password = generate_password_hash(request.form.get("password"))

        try:
            db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)", username, hash_password)

        except:
            return apology("Username already exists")

        return redirect("/")

    else:
        return render_template("register.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    if request.method == "POST":
        # Check if symbol exists
        symbol = request.form.get("symbol")
        symbol = symbol.upper()
        if not symbol:
            return apology("Write a symbol")

        # Check if quantity exists and is a positive number
        shares = request.form.get("shares")
        if not shares:
            return apology("Write an amount")
        try:
            shares = int(shares)
            if shares <= 0:
                return apology("You must buy at least 1")
        except ValueError:
            return apology("Invalid amount")

        # Obtain value of symbol, check if exists and obtain total value
        symbol_value = lookup(symbol)
        if not symbol_value:
            return apology("Your symbol does not exist")
        price = symbol_value["price"]
        total_cost = price * shares

        # Check if symbol is in portfolio and the quantity is equal or less than the number of shares in portfolio
        portfolio = db.execute(
            "SELECT shares FROM portfolio WHERE user_id = ? AND symbol = ?",
            session["user_id"], symbol
        )

        if len(portfolio) == 0 or portfolio[0]["shares"] < shares:
            return apology("You dont have enough shares to sell")

        # Register the transaction
        db.execute(
            "INSERT INTO transactions (user_id, symbol, shares, price, type) VALUES(?, ?, ?, ?, 'sell')",
            session["user_id"], symbol, shares, price
        )
        # Update cash
        db.execute(
            "UPDATE users SET cash = cash + ? WHERE id = ?",
            total_cost, session["user_id"]
        )

        # Update portfolio
        db.execute(
            "UPDATE portfolio SET shares = shares - ? WHERE user_id = ? AND symbol = ?",
            shares, session["user_id"], symbol
        )

        return redirect("/")

    else:
        return render_template("sell.html")
