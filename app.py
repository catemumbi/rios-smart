from flask import Flask, render_template, request, redirect
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import pool

# ✅ IMPORT LOGIC MODULES
from models.prediction import spoilage_risk
from models.optimization import procurement_recommendation
from models.alerts import generate_alerts

app = Flask(__name__)

# -----------------------------
# DATABASE CONNECTION (RENDER READY)
# -----------------------------
DATABASE_URL = os.getenv("DATABASE_URL")

db_pool = psycopg2.pool.SimpleConnectionPool(
    1, 10,
    dsn=DATABASE_URL
)

def get_db_connection():
    return db_pool.getconn()

def release_connection(conn):
    db_pool.putconn(conn)

# -----------------------------
# DASHBOARD ROUTE
# -----------------------------
@app.route("/")
def dashboard():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT p.id, p.name, p.category, p.unit_price, p.reorder_level,
               COALESCE(i.stock_quantity, 0) AS stock_quantity,
               i.expiry_date
        FROM products p
        LEFT JOIN inventory i ON p.id = i.product_id
        ORDER BY p.id
    """)
    products = cur.fetchall()

    # DSS LOGIC
    for product in products:
        risk = spoilage_risk(product['expiry_date'], product['stock_quantity'])
        product['risk'] = risk

        product['recommendation'] = procurement_recommendation(
            stock=product['stock_quantity'],
            reorder_level=product['reorder_level'],
            risk=risk
        )

        alerts, discount = generate_alerts(
            stock=product['stock_quantity'],
            reorder_level=product['reorder_level'],
            risk=risk
        )
        product['alerts'] = alerts
        product['discount'] = discount

    cur.execute("""
        SELECT * FROM market_prices
        ORDER BY date_recorded DESC
        LIMIT 50
    """)
    market_prices = cur.fetchall()

    release_connection(conn)

    return render_template("dashboard.html",
                           products=products,
                           market_prices=market_prices)

# -----------------------------
# ADD PRODUCT
# -----------------------------
@app.route("/add_product", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO products (name, category, unit_price, reorder_level)
            VALUES (%s, %s, %s, %s)
        """, (
            request.form["name"],
            request.form["category"],
            request.form["unit_price"],
            request.form["reorder_level"]
        ))

        conn.commit()
        release_connection(conn)
        return redirect("/")

    return render_template("add_product.html")

# -----------------------------
# UPDATE STOCK
# -----------------------------
@app.route("/update_stock/<int:product_id>", methods=["GET", "POST"])
def update_stock(product_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cur.fetchone()

    if request.method == "POST":
        stock_quantity = request.form["stock_quantity"]
        expiry_date = request.form["expiry_date"]

        cur.execute("SELECT * FROM inventory WHERE product_id = %s", (product_id,))
        inventory = cur.fetchone()

        if inventory:
            cur.execute("""
                UPDATE inventory
                SET stock_quantity = %s, expiry_date = %s
                WHERE product_id = %s
            """, (stock_quantity, expiry_date, product_id))
        else:
            cur.execute("""
                INSERT INTO inventory (product_id, stock_quantity, expiry_date, date_added)
                VALUES (%s, %s, %s, NOW())
            """, (product_id, stock_quantity, expiry_date))

        conn.commit()
        release_connection(conn)
        return redirect("/")

    release_connection(conn)
    return render_template("update_stock.html", product=product)

# -----------------------------
# MARKET PRICE
# -----------------------------
@app.route("/market-price", methods=["GET", "POST"])
def market_price():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT id, name FROM products ORDER BY name")
    products = cur.fetchall()

    if request.method == "POST":
        cur.execute("""
            INSERT INTO market_prices (product_id, product_name, market_price, date_recorded)
            VALUES (%s, (SELECT name FROM products WHERE id=%s), %s, NOW())
        """, (
            request.form["product_id"],
            request.form["product_id"],
            request.form["market_price"]
        ))

        conn.commit()
        release_connection(conn)
        return redirect("/")

    release_connection(conn)
    return render_template("market_price.html", products=products)

# -----------------------------
# EDIT PRICE
# -----------------------------
@app.route("/edit_price/<int:id>", methods=["GET", "POST"])
def edit_price(id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT * FROM market_prices WHERE id = %s", (id,))
    price = cur.fetchone()

    if request.method == "POST":
        cur.execute("""
            UPDATE market_prices
            SET market_price = %s
            WHERE id = %s
        """, (request.form["market_price"], id))

        conn.commit()
        release_connection(conn)
        return redirect("/")

    release_connection(conn)
    return render_template("edit_price.html", price=price)

# -----------------------------
# DELETE PRICE
# -----------------------------
@app.route("/delete_price/<int:id>")
def delete_price(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM market_prices WHERE id = %s", (id,))
    conn.commit()

    release_connection(conn)
    return redirect("/")

# -----------------------------
# ANALYTICS
# -----------------------------
@app.route("/analytics")
def analytics():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("""
        SELECT p.name,
               COALESCE(i.stock_quantity, 0) AS stock_quantity,
               i.expiry_date
        FROM products p
        LEFT JOIN inventory i ON p.id = i.product_id
    """)
    products = cur.fetchall()

    names, stock, risks = [], [], []

    for p in products:
        names.append(p['name'])
        stock.append(p['stock_quantity'])
        risks.append(spoilage_risk(p['expiry_date'], p['stock_quantity']))

    release_connection(conn)

    return render_template("analytics.html",
                           names=names,
                           stock=stock,
                           risks=risks)

# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":
    app.run()