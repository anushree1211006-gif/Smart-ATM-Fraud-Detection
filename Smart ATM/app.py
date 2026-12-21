 
from flask import Flask, render_template, request
from main import accounts

app = Flask(__name__)


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Login Page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        acc_no = request.form["account_number"]
        pin = request.form["pin"]

        # Check account number
        if acc_no not in accounts:
            return render_template(
                "login.html",
                error="Account not found!"
            )

        account = accounts[acc_no]

        # Check account status
        if account["status"] == "locked":
            return render_template(
                "login.html",
                error="Account is locked!"
            )

        # Check PIN
        if account["pin"] == pin:
            account["session_transactions"] = 0
            account["consecutive_withdrawals"] = 0
            account["failed_attempts"] = 0

            return render_template(
                "dashboard.html",
                name=account["name"],
                account_number=acc_no,
                balance=account["balance"]
            )

        else:

            account["failed_attempts"] += 1

            if account["failed_attempts"] >= 3:

                account["status"] = "locked"

                return render_template(
                    "login.html",
                    error="Account locked after 3 wrong attempts!"
                )

            return render_template(
                "login.html",
                error="Incorrect PIN! Attempts left: "
                + str(3 - account["failed_attempts"])
            )

    return render_template("login.html")
@app.route("/dashboard")
def dashboard():

    acc_no = request.args.get("account_number")

    if acc_no not in accounts:
        return "Account not found!"

    account = accounts[acc_no]
    account["session_transactions"] += 1
    account["consecutive_withdrawals"] = 0

    if account["session_transactions"] >= 5:
      account["suspicious"] = True
    return render_template(
        "dashboard.html",
        name=account["name"],
        account_number=acc_no,
        balance=account["balance"]
    )

@app.route("/deposit", methods=["GET", "POST"])
def deposit():

    if request.method == "POST":

        acc_no = request.form["account_number"]
        amount = float(request.form["amount"])

        account = accounts[acc_no]

        if amount <= 0:

            error = "Enter a valid deposit amount!"

            return render_template(
                "deposit.html",
                account_number=acc_no,
                error=error
            )

        else:

            # Update account balance
            account["balance"] += amount

            # Store transaction details
            account["transactions"].append({
                "type": "Deposit",
                "amount": amount,
                "balance": account["balance"]
            })

            # Count successful transactions
            account["session_transactions"] += 1

            # Deposit breaks consecutive withdrawals
            account["consecutive_withdrawals"] = 0

            # Suspicious activity detection
            if account["session_transactions"] >= 5:
                account["suspicious"] = True

            return render_template(
                "dashboard.html",
                name=account["name"],
                account_number=acc_no,
                balance=account["balance"],
                success="Money deposited successfully!"
            )

    acc_no = request.args.get("account_number")

    return render_template(
        "deposit.html",
        account_number=acc_no
    )

@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "POST":
        acc_no = request.form["account_number"]
        amount = float(request.form["amount"])
        account = accounts[acc_no]

        if amount <= 0:
            error = "Enter a valid amount!"

        elif amount > 10000:
            error = "Maximum withdrawal limit is Rs.10000!"

        elif amount > account["balance"]:
            error = "Insufficient balance!"

        else:
            account["balance"] -= amount

            account["transactions"].append({
                "type": "Withdrawal",
                "amount": amount,
                "balance": account["balance"]
            })

            account["session_transactions"] += 1
            account["consecutive_withdrawals"] += 1

            warning = ""

            if amount > 8000:
                warning = "Warning: High value withdrawal!"

            if account["consecutive_withdrawals"] >= 3:
                account["suspicious"] = True

            if account["session_transactions"] >= 5:
                account["suspicious"] = True

            return render_template(
                "dashboard.html",
                name=account["name"],
                account_number=acc_no,
                balance=account["balance"],
                success="Withdrawal successful! " + warning
            )

        return render_template(
            "withdraw.html",
            account_number=acc_no,
            error=error
        )

    acc_no = request.args.get("account_number")
    return render_template(
        "withdraw.html",
        account_number=acc_no
    )
@app.route("/change_pin", methods=["GET", "POST"])
def change_pin():
    if request.method == "POST":
        acc_no = request.form["account_number"]
        current_pin = request.form["current_pin"]
        new_pin = request.form["new_pin"]
        confirm_pin = request.form["confirm_pin"]

        account = accounts[acc_no]

        if current_pin != account["pin"]:
            error = "Current PIN is incorrect!"

        elif len(new_pin) != 4 or not new_pin.isdigit():
            error = "New PIN must contain 4 digits!"

        elif new_pin != confirm_pin:
            error = "New PIN and Confirm PIN do not match!"

        else:
            account["pin"] = new_pin

            return render_template(
                "dashboard.html",
                name=account["name"],
                account_number=acc_no,
                balance=account["balance"],
                success="PIN changed successfully!"
            )

        return render_template(
            "change_pin.html",
            account_number=acc_no,
            error=error
        )

    acc_no = request.args.get("account_number")
    return render_template(
        "change_pin.html",
        account_number=acc_no
    )
@app.route("/admin")
def admin():

    total_transactions = 0
    suspicious_count = 0
    locked_count = 0

    for acc_no in accounts:

        total_transactions += len(accounts[acc_no]["transactions"])

        if accounts[acc_no]["suspicious"] == True:
            suspicious_count += 1

        if accounts[acc_no]["status"] == "locked":
            locked_count += 1

    return render_template(
        "admin.html",
        accounts=accounts,
        total_transactions=total_transactions,
        suspicious_count=suspicious_count,
        locked_count=locked_count
    )
@app.route("/unlock/<acc_no>")
def unlock_account(acc_no):

    if acc_no in accounts:
        accounts[acc_no]["status"] = "active"
        accounts[acc_no]["failed_attempts"] = 0

    return admin()
@app.route("/reset_suspicious/<acc_no>")
def reset_suspicious(acc_no):

    if acc_no in accounts:
        accounts[acc_no]["suspicious"] = False
        accounts[acc_no]["consecutive_withdrawals"] = 0

    return admin()
@app.route("/statement")
def statement():

    acc_no = request.args.get("account_number")

    if acc_no not in accounts:
        return "Account not found!"

    account = accounts[acc_no]

    transactions = account["transactions"][-5:]
    transactions = transactions[::-1]

    return render_template(
        "statement.html",
        name=account["name"],
        account_number=acc_no,
        transactions=transactions
    )

# Run Application
if __name__ == "__main__":
    app.run(debug=True)
