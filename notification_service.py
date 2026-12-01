from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# Yuborilgan xabarnomalar saqlanadigan vaqtinchalik jurnal
notifications_log = []

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "xizmat": "Xabarnoma mikroservisi (Notification Service)",
        "holat": "Faol (Active)",
        "jami_xabarnomalar": len(notifications_log)
    })

@app.route("/api/notify", methods=["POST"])
def send_notification():
    data = request.get_json(silent=True) or {}
    customer = data.get("customer", "Mijoz")
    order_id = data.get("order_id", "101")
    amount = data.get("amount", 0)

    record = {
        "id": len(notifications_log) + 1,
        "vaqt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mijoz": customer,
        "buyurtma_raqami": order_id,
        "summa": amount,
        "xabar": f"Hurmatli {customer}, #{order_id}-sonli ({amount} so'm) buyurtmangiz qabul qilindi!"
    }
    notifications_log.append(record)
    print(f"[XABARNOMA YUBORILDI] {record['xabar']}")
    return jsonify({"status": "yuborildi", "malumot": record}), 201

@app.route("/api/notifications", methods=["GET"])
def get_notifications():
    return jsonify(notifications_log)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)