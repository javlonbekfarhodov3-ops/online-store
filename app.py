import os
from flask import Flask, render_template, render_template_string, request, redirect, url_for, flash
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "maxfiy_kalit_2026")
DATABASE_URL = os.getenv("DATABASE_URL")


def get_db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)


OVERVIEW_HTML = """
<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bulutli texnologiyalar — 3 ta mustaqil ish</title>
  <style>
    body {
      margin: 0;
      font-family: Arial, sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      padding: 28px 16px;
    }
    .wrap {
      max-width: 980px;
      margin: 0 auto;
    }
    .top {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 22px;
      margin-bottom: 20px;
    }
    .top h1 {
      margin: 0 0 8px;
      font-size: 24px;
      color: #f8fafc;
    }
    .top p {
      margin: 0 0 12px;
      color: #94a3b8;
      line-height: 1.5;
    }
    .back-link {
      display: inline-block;
      padding: 8px 14px;
      border-radius: 8px;
      background: #0284c7;
      color: #ffffff;
      text-decoration: none;
      font-size: 14px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 16px;
    }
    .card {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 20px;
    }
    .badge {
      display: inline-block;
      background: rgba(34, 197, 94, 0.16);
      color: #4ade80;
      border: 1px solid rgba(34, 197, 94, 0.35);
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: bold;
      margin-bottom: 10px;
    }
    .card h2 {
      margin: 0 0 10px;
      font-size: 18px;
      color: #f8fafc;
    }
    .card p {
      margin: 0 0 12px;
      color: #cbd5e1;
      font-size: 14px;
      line-height: 1.5;
    }
    ul {
      margin: 0;
      padding-left: 18px;
      color: #94a3b8;
      font-size: 13px;
      line-height: 1.6;
    }
    a {
      color: #38bdf8;
      text-decoration: none;
    }
    a:hover {
      text-decoration: underline;
    }
    code {
      color: #f8fafc;
      background: #0f172a;
      padding: 2px 5px;
      border-radius: 4px;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top">
      <h1>«Bulutli texnologiyalar» — №3 Variant (Onlayn do‘kon)</h1>
      <p>1-, 2- va 3-mustaqil ta’lim topshiriqlarining yagona bulut ko‘rinishi.</p>
      <a class="back-link" href="/">Asosiy do‘kon sahifasiga qaytish</a>
    </div>

    <div class="grid">
      <div class="card">
        <span class="badge">1-MUSTAQIL ISH</span>
        <h2>Monolit ilova va PostgreSQL</h2>
        <p>Mahsulot va buyurtmalar bilan ishlovchi Flask ilovasi Render bulutida PostgreSQL bazasi bilan ishga tushirilgan.</p>
        <ul>
          <li>Ilova: <a href="https://online-store-796b.onrender.com" target="_blank">online-store-796b.onrender.com</a></li>
          <li>Baza: Render PostgreSQL</li>
          <li>Server: Gunicorn + Flask</li>
        </ul>
      </div>

      <div class="card">
        <span class="badge">2-MUSTAQIL ISH</span>
        <h2>Docker va GitHub Actions CI</h2>
        <p>Ilova konteynerlash uchun <code>Dockerfile</code> va <code>.dockerignore</code>, avtomatik tekshiruv uchun esa CI workflow sozlangan.</p>
        <ul>
          <li>Ombor: <a href="https://github.com/javlonbekfarhodov3-ops/online-store" target="_blank">github.com/javlonbekfarhodov3-ops/online-store</a></li>
          <li>Fayllar: <code>Dockerfile</code>, <code>.dockerignore</code></li>
          <li>Avtomatlashtirish: GitHub Actions (<code>ci.yml</code>)</li>
        </ul>
      </div>

      <div class="card">
        <span class="badge">3-MUSTAQIL ISH</span>
        <h2>Xabarnoma mikroservisi</h2>
        <p>Buyurtmalar bo‘yicha xabarnomalarni qabul qilib jurnalga yozuvchi alohida mikroservis (<code>notification_service.py</code>).</p>
        <ul>
          <li>Lokal port: <code>5001</code> (<code>/api/notify</code>, <code>/api/notifications</code>)</li>
          <li>Arxitektura: REST API (JSON)</li>
          <li>Holat: Tekshirilgan va tayyor</li>
        </ul>
      </div>
    </div>
  </div>
</body>
</html>
"""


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


@app.route("/overview")
def overview():
    return render_template_string(OVERVIEW_HTML)


def send_order_notification_monolith(order_id, customer_id, total_amount):
    print(f"Xabarnoma: Buyurtma #{order_id}, Mijoz #{customer_id}, Summa: {total_amount}")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)