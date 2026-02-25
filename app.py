from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1405",  
        database="billing_db"
    )

# Login
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin":
            session["user"] = "admin"
            return redirect("/dashboard")
    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html")


# Customers
@app.route("/customers", methods=["GET", "POST"])
def customers():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]

        cursor.execute(
            "INSERT INTO customers (name, phone) VALUES (%s,%s)",
            (name, phone)
        )
        conn.commit()

    cursor.execute("SELECT * FROM customers")
    data = cursor.fetchall()
    conn.close()
    return render_template("customers.html", customers=data)


# Products
@app.route("/products", methods=["GET", "POST"])
def products():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]

        cursor.execute(
            "INSERT INTO products (name, price) VALUES (%s,%s)",
            (name, price)
        )
        conn.commit()

    cursor.execute("SELECT * FROM products")
    data = cursor.fetchall()
    conn.close()
    return render_template("products.html", products=data)


# Billing
@app.route("/billing", methods=["GET", "POST"])
def billing():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        customer_id = request.form["customer_id"]
        total = request.form["total"]

        cursor.execute(
            "INSERT INTO bills (customer_id, total_amount) VALUES (%s,%s)",
            (customer_id, total)
        )
        conn.commit()

    cursor.execute("""
        SELECT b.bill_id, c.name, b.total_amount, b.bill_date
        FROM bills b
        JOIN customers c ON b.customer_id = c.customer_id
    """)
    bills = cursor.fetchall()

    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()

    conn.close()
    return render_template("billing.html", bills=bills, customers=customers)


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)