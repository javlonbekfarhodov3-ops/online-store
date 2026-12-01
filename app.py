import os
from flask import Flask, render_template, request, redirect, url_for, flash
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "maxfiy_kalit_2026")
DATABASE_URL = os.getenv("DATABASE_URL")
def get_db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    conn = get_db()
    cur = conn.cursor()
    if search:
        cur.execute("SELECT * FROM products WHERE title ILIKE %s ORDER BY id DESC", (f"%{search}%",))
    else:
        cur.execute("SELECT * FROM products ORDER BY id DESC")
    products = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", products=products, search=search)

@app.route("/products/add", methods=["POST"])
def add_product():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    price = request.form.get("price", type=float)
    stock = request.form.get("stock", type=int)
    if not title or not category or price is None or price < 0 or stock is None or stock < 0:
        flash("Barcha maydonlarni to‘g‘ri kiriting.")
        return redirect(url_for("index"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO products (title, category, price, stock) VALUES (%s, %s, %s, %s)",
        (title, category, price, stock)
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))
@app.route("/products/update/<int:product_id>", methods=["POST"])
def update_product(product_id):
    price = request.form.get("price", type=float)
    stock = request.form.get("stock", type=int)
    if price is None or price < 0 or stock is None or stock < 0:
        return redirect(url_for("index"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE products SET price = %s, stock = %s WHERE id = %s", (price, stock, product_id))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))
@app.route("/products/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))

@app.route("/orders/create", methods=["POST"])
def create_order():
    customer_id = request.form.get("customer_id", type=int)
    product_id = request.form.get("product_id", type=int)
    quantity = request.form.get("quantity", type=int)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT title, price, stock FROM products WHERE id = %s", (product_id,))
    product = cur.fetchone()

    if not product or quantity <= 0 or product["stock"] < quantity:
        cur.close()
        conn.close()
        flash("Mahsulot yetarli emas yoki noto‘g‘ri ma’lumot kiritildi.")
        return redirect(url_for("index"))

    total_amount = float(product["price"]) * quantity
    cur.execute(
        "INSERT INTO orders (customer_id, total_amount, status) VALUES (%s, %s, %s) RETURNING id",
        (customer_id, total_amount, "Tasdiqlandi")
    )
    order_id = cur.fetchone()["id"]
    cur.execute(
        "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
        (order_id, product_id, quantity, product["price"])
    )
    cur.execute("UPDATE products SET stock = stock - %s WHERE id = %s", (quantity, product_id))
    conn.commit()
    cur.close()
    conn.close()

    send_order_notification_monolith(order_id, customer_id, total_amount)
    return redirect(url_for("index"))

def send_order_notification_monolith(order_id, customer_id, total_amount):
    print(f"Xabarnoma: Buyurtma #{order_id}, Mijoz #{customer_id}, Summa: {total_amount}")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
