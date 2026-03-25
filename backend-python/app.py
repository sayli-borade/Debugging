"""
ShopEase E-Commerce — Python Flask Backend
⚠️  Contains intentional bugs for the Debugging Competition
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import random, string

app = Flask(__name__)
CORS(app)


# ==============================
#   IN-MEMORY DATA
# ==============================

products = [
  {"id":1,  "name":"Wireless Bluetooth Earbuds",     "cat":"electronics","price":1299,"original":2499,"rating":4.5,"stock":15, "sold":320 },
  {"id":2,  "name":"Smartphone Stand & Holder",       "cat":"electronics","price":349, "original":699, "rating":4.2,"stock":30, "sold":150 },
  {"id":3,  "name":"Mechanical Keyboard RGB",         "cat":"electronics","price":3499,"original":4999,"rating":4.7,"stock":8,  "sold":87  },
  {"id":4,  "name":"Men's Casual Slim Fit T-Shirt",  "cat":"fashion",    "price":399, "original":799, "rating":4.3,"stock":50, "sold":540 },
  {"id":5,  "name":"Women's Running Shoes",           "cat":"fashion",    "price":1899,"original":3499,"rating":4.6,"stock":20, "sold":210 },
  {"id":6,  "name":"Stainless Steel Water Bottle 1L","cat":"home",       "price":499, "original":999, "rating":4.4,"stock":100,"sold":890 },
  {"id":7,  "name":"Non-Stick Cookware Set 5-Piece", "cat":"home",       "price":2199,"original":3999,"rating":4.1,"stock":12, "sold":65  },
  {"id":8,  "name":"Atomic Habits — James Clear",    "cat":"books",      "price":299, "original":499, "rating":4.8,"stock":200,"sold":3400},
  {"id":9,  "name":"The Lean Startup",               "cat":"books",      "price":349, "original":599, "rating":4.6,"stock":80, "sold":1200},
  {"id":10, "name":"Yoga Mat Anti-Slip 6mm",         "cat":"sports",     "price":699, "original":1299,"rating":4.5,"stock":40, "sold":430 },
  {"id":11, "name":"Resistance Bands Set (5-Pack)",  "cat":"sports",     "price":449, "original":899, "rating":4.3,"stock":60, "sold":670 },
  {"id":12, "name":"4K Action Camera Waterproof",    "cat":"electronics","price":5999,"original":9999,"rating":4.6,"stock":5,  "sold":43  },
]

users = [
  {"id":1,"name":"Aryan Shah", "email":"aryan@shop.io","password":"aryan123","role":"admin"},
  {"id":2,"name":"Priya Mehta","email":"priya@shop.io","password":"priya456","role":"user" },
  {"id":3,"name":"Rahul Kumar","email":"rahul@shop.io","password":"rahul789","role":"user" },
]

orders   = []
reviews  = []
sessions = {}
coupons  = {"SAVE10": 10, "FLAT50": 50, "WELCOME20": 20}

def gen_id():
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))

def now():
    return datetime.now().isoformat()

# ==============================
#   PRODUCT ROUTES
# ==============================

@app.route("/api/products", methods=["GET"])
def get_products():
    cat    = request.args.get("cat")
    sort   = request.args.get("sort")
    search = request.args.get("search", "")

    result = products[:]

    if cat and cat != "all":
        result = [p for p in result if p["cat"] == cat]

    if search:
        q = search.lower()
        result = [p for p in result if q in p["name"].lower() or q in p["cat"].lower()]

    if sort == "price-asc":  result.sort(key=lambda p: p["price"])
    if sort == "price-desc": result.sort(key=lambda p: p["price"], reverse=True)
    if sort == "rating":     result.sort(key=lambda p: p["rating"], reverse=True)
    if sort == "newest":     result.sort(key=lambda p: p["id"], reverse=True)

    return jsonify({"success": True, "data": result, "count": len(result)})


@app.route("/api/products/<product_id>", methods=["GET"])
def get_product(product_id):
    try:
        pid = int(product_id)
    except (ValueError, TypeError):
        return jsonify({"success": False, "message": "Invalid product id"}), 400
    product = next((p for p in products if p["id"] == pid), None)
    if not product:
        return jsonify({"success": False, "message": "Product not found"}), 404
    return jsonify({"success": True, "data": product})


@app.route("/api/products", methods=["POST"])
def create_product():
    data  = request.get_json()
    name  = data.get("name")
    cat   = data.get("cat")
    price = data.get("price")

    if not name or not cat or not price:
        return jsonify({"success": False, "message": "name, cat and price are required"}), 400

    new_product = {
        "id": len(products) + 1, "name": name, "cat": cat,
        "price": price, "original": data.get("original", price),
        "rating": 0, "stock": data.get("stock", 0), "sold": 0
    }
    products.append(new_product)
    return jsonify({"success": True, "data": new_product}), 201


@app.route("/api/products/<int:product_id>/stock", methods=["PATCH"])
def update_stock(product_id):
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        return jsonify({"success": False, "message": "Product not found"}), 404

    data = request.get_json()
    qty  = data.get("qty", 0)

    product["stock"] -= qty

    return jsonify({"success": True, "data": product})

# ==============================
#   AUTH ROUTES
# ==============================

@app.route("/api/register", methods=["POST"])
def register():
    data     = request.get_json()
    name     = data.get("name")
    email    = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"success": False, "message": "All fields required"}), 400
    if any(u["email"] == email for u in users):
        return jsonify({"success": False, "message": "Email already registered"}), 409

    new_user = {"id": len(users)+1, "name": name, "email": email, "password": password, "role": "user"}
    users.append(new_user)
    return jsonify({"success": True, "message": "Account created", "user_id": new_user["id"]}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data     = request.get_json()
    email    = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"success": False, "message": "Email and password required"}), 400

    user = next((u for u in users if u["email"] == email and u["password"] == password), None)
    if not user:
        return jsonify({"success": False, "message": "Invalid email or password"}), 401

    token = gen_id()
    sessions[token] = {"user_id": user["id"], "name": user["name"]}

    safe_user = {k: v for k, v in user.items() if k != "password"}
    return jsonify({"success": True, "token": token, "user": safe_user})


@app.route("/api/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = next((u for u in users if u["id"] == user_id), None)
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404
    safe = {k: v for k, v in user.items() if k != "password"}
    return jsonify({"success": True, "data": safe})

# ==============================
#   ORDER ROUTES
# ==============================

@app.route("/api/orders", methods=["POST"])
def create_order():
    data    = request.get_json()
    user_id = data.get("userId")
    items   = data.get("items", [])
    address = data.get("address")
    coupon  = data.get("coupon", "")

    if not user_id or not items or not address:
        return jsonify({"success": False, "message": "userId, items and address required"}), 400

    subtotal = 0
    for item in items:
        product = next((p for p in products if p["id"] == item["productId"]), None)
        if not product:
            return jsonify({"success": False, "message": f"Product {item['productId']} not found"}), 400
        subtotal += product["price"] * item["qty"]

    discount = 0
    if coupon and coupon.upper() in coupons:
        discount = (subtotal * coupons[coupon.upper()]) / 100

    total = subtotal - discount

    order = {
        "id": gen_id(), "user_id": user_id, "items": items, "address": address,
        "subtotal": subtotal, "discount": discount, "total": total,
        "status": "pending", "created_at": now()
    }
    orders.append(order)

    for item in items:
        product = next((p for p in products if p["id"] == item["productId"]), None)
        if product:
            product["stock"] -= item["qty"]

    return jsonify({"success": True, "data": order}), 201


@app.route("/api/orders", methods=["GET"])
def get_orders():
    return jsonify({"success": True, "data": orders, "count": len(orders)})


@app.route("/api/orders/<order_id>", methods=["GET"])
def get_order(order_id):
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return jsonify({"success": False, "message": "Order not found"}), 404
    return jsonify({"success": True, "data": order})


@app.route("/api/orders/<order_id>/status", methods=["PATCH"])
def update_order_status(order_id):
    order = next((o for o in orders if o["id"] == order_id), None)
    if not order:
        return jsonify({"success": False, "message": "Order not found"}), 404

    data   = request.get_json()
    status = data.get("status")
    valid  = ["pending","confirmed","shipped","delivered","cancelled"]
    if status not in valid:
        return jsonify({"success": False, "message": "Invalid status"}), 400

    order["status"] = status
    return jsonify({"success": True, "data": order})

# ==============================
#   REVIEW ROUTES
# ==============================

@app.route("/api/products/<int:product_id>/reviews", methods=["POST"])
def add_review(product_id):
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        return jsonify({"success": False, "message": "Product not found"}), 404

    data    = request.get_json()
    user_id = data.get("userId")
    rating  = data.get("rating")
    comment = data.get("comment", "")

    if not user_id or rating is None:
        return jsonify({"success": False, "message": "userId and rating required"}), 400

    review = {"id": gen_id(), "product_id": product_id, "user_id": user_id,
              "rating": float(rating), "comment": comment, "created_at": now()}
    reviews.append(review)

    prod_reviews   = [r for r in reviews if r["product_id"] == product_id]
    product["rating"] = sum(r["rating"] for r in prod_reviews) / len(prod_reviews)

    return jsonify({"success": True, "data": review}), 201


@app.route("/api/products/<int:product_id>/reviews", methods=["GET"])
def get_reviews(product_id):
    result = [r for r in reviews if r["product_id"] == product_id]
    return jsonify({"success": True, "data": result})

# ==============================
#   STATS (Admin)
# ==============================

@app.route("/api/stats", methods=["GET"])
def get_stats():
    delivered = [o for o in orders if o["status"] == "delivered"]
    total_rev = sum(o["total"] for o in delivered)

    avg_order = (total_rev // len(delivered)) if delivered else 0

    return jsonify({
        "success":       True,
        "total_products":len(products),
        "total_users":   len(users),
        "total_orders":  len(orders),
        "total_revenue": total_rev,
        "avg_order":     avg_order,
    })

# ==============================
#   COUPON VALIDATE
# ==============================

@app.route("/api/coupon/validate", methods=["POST"])
def validate_coupon():
    data = request.get_json()
    code = data.get("code", "").upper()
    if not code:
        return jsonify({"success": False, "message": "Coupon code required"}), 400
    discount = coupons.get(code)
    if not discount:
        return jsonify({"success": False, "message": "Invalid coupon code"}), 404
    return jsonify({"success": True, "discount": discount, "message": f"{discount}% discount applied!"})

# ==============================
#   RUN
# ==============================

if __name__ == "__main__":
    print("ShopEase Flask API running at http://localhost:5000")
    print("CORS enabled for all origins.")
    app.run(debug=True, port=5000)
