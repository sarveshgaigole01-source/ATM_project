from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "atm_project"

def get_connection():

    conn = sqlite3.connect("atm.db")

    conn.row_factory = sqlite3.Row

    return conn

@app.route("/")
def home():

    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():

    entered_pin = request.form["pin"]

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM account WHERE pin=?", (entered_pin,))

    user = cursor.fetchone()

    conn.close()

    if user:

        session["login"] = True

        return redirect("/dashboard")

    return render_template(
        "login.html",
        error="❌ Wrong PIN! Please Try Again."
    )

@app.route("/dashboard")
def dashboard():

    if "login" not in session:

        return redirect("/")

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT balance FROM account WHERE id=1")

    account = cursor.fetchone()

    conn.close()

    return render_template(
        "dashboard.html",
        balance=account["balance"]
    )

@app.route("/deposit", methods=["GET", "POST"])
def deposit():

    if "login" not in session:
        return redirect("/")

    if request.method == "POST":

        amount = int(request.form["amount"])

        conn = get_connection()
        cursor = conn.cursor()

        
        cursor.execute("SELECT balance FROM account WHERE id=1")
        account = cursor.fetchone()

        new_balance = account["balance"] + amount

       
        cursor.execute(
            "UPDATE account SET balance=? WHERE id=1",
            (new_balance,)
        )

        
        cursor.execute(
            "INSERT INTO history(details) VALUES(?)",
            (f"Deposited ₹{amount}",)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("deposit.html")

@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():

    if "login" not in session:
        return redirect("/")

    if request.method == "POST":

        amount = int(request.form["amount"])

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT balance FROM account WHERE id=1")
        account = cursor.fetchone()

        balance = account["balance"]

        if amount > balance:

            conn.close()

            return render_template(
                "withdraw.html",
                error="❌ Insufficient Balance!"
            )

        new_balance = balance - amount

        cursor.execute(
            "UPDATE account SET balance=? WHERE id=1",
            (new_balance,)
        )

        cursor.execute(
            "INSERT INTO history(details) VALUES(?)",
            (f"Withdraw ₹{amount}",)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("withdraw.html")

@app.route("/history")
def history():

    if "login" not in session:
        return redirect("/")

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM history ORDER BY id DESC")

    transactions = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        transactions=transactions
    )

@app.route("/change_pin", methods=["GET", "POST"])
def change_pin():

    if "login" not in session:
        return redirect("/")

    if request.method == "POST":

        old_pin = request.form["old_pin"]
        new_pin = request.form["new_pin"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT pin FROM account WHERE id=1")
        account = cursor.fetchone()

        if account["pin"] == old_pin:

            cursor.execute(
                "UPDATE account SET pin=? WHERE id=1",
                (new_pin,)
            )

            conn.commit()
            conn.close()

            return redirect("/dashboard")

        conn.close()

        return render_template(
            "change_pin.html",
            error="❌ Old PIN is Incorrect!"
        )

    return render_template("change_pin.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

if __name__ == "__main__":

    app.run(debug=True)