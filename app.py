
from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "food_secret_key"

# Database connection
def get_db():
    return sqlite3.connect("food.db")

# Create database and food table
def create_table():
    db = get_db()
    cur = db.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS food(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        category TEXT,
        food_type TEXT,
        price INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        items TEXT,
        total INTEGER
    )
    """)

    cur.execute("SELECT COUNT(*) FROM food")

    if cur.fetchone()[0] == 0:
        foods = [
            ("Pizza", "Fast Food", "Veg", 200),
            ("Burger", "Fast Food", "Veg", 100),
            ("Paneer Tikka", "Indian", "Veg", 180),
            ("Biryani", "Indian", "Non-Veg", 250),
            ("Sandwich", "Snacks", "Veg", 80),
            ("Chicken Burger", "Fast Food", "Non-Veg", 160),
            ("Pasta", "Italian", "Veg", 150),
            ("Fried Rice", "Chinese", "Veg", 120),
            ("Chicken Pizza", "Fast Food", "Non-Veg", 280),
            ("Noodles", "Chinese", "Veg", 100)
        ]

        cur.executemany(
            "INSERT INTO food(name,category,food_type,price) VALUES(?,?,?,?)",
            foods
        )

    db.commit()
    db.close()


# AI Recommendation System
def recommend_food(category, food_type, budget):

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT * FROM food")
    foods = cur.fetchall()
    db.close()

    recommendations = []

    for food in foods:
        score = 0

        if food[2].lower() == category.lower():
            score += 3

        if food[3].lower() == food_type.lower():
            score += 3

        if food[4] <= budget:
            score += 2

        if score >= 5:
            recommendations.append(food)

    return recommendations


# Home Page
@app.route("/")
def home():

    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT * FROM food")
    foods = cur.fetchall()

    db.close()

    return render_template("index.html", foods=foods)


# Food Recommendation
@app.route("/recommend", methods=["POST"])
def recommendation():

    category = request.form["category"]
    food_type = request.form["food_type"]
    budget = int(request.form["budget"])

    foods = recommend_food(category, food_type, budget)

    return render_template(
        "index.html",
        foods=foods,
        message="Recommended Food For You"
    )


# Add to Cart
@app.route("/add/<int:food_id>")
def add_to_cart(food_id):

    cart = session.get("cart", [])
    cart.append(food_id)

    session["cart"] = cart

    return redirect("/")


# View Cart
@app.route("/cart")
def view_cart():

    cart = session.get("cart", [])

    db = get_db()
    cur = db.cursor()

    items = []
    total = 0

    for food_id in cart:
        cur.execute("SELECT * FROM food WHERE id=?", (food_id,))
        food = cur.fetchone()

        if food:
            items.append(food)
            total += food[4]

    db.close()

    return render_template(
        "cart.html",
        items=items,
        total=total
    )


# Place Order
@app.route("/order", methods=["POST"])
def place_order():

    cart = session.get("cart", [])

    if not cart:
        return redirect("/cart")

    db = get_db()
    cur = db.cursor()

    items = []
    total = 0

    for food_id in cart:
        cur.execute("SELECT * FROM food WHERE id=?", (food_id,))
        food = cur.fetchone()

        if food:
            items.append(food[1])
            total += food[4]

    cur.execute(
        "INSERT INTO orders(items,total) VALUES(?,?)",
        (", ".join(items), total)
    )

    db.commit()
    db.close()

    session["cart"] = []

    return render_template(
        "success.html",
        total=total
    )


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
