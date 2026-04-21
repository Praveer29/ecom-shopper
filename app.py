

from flask import Flask
from sqlalchemy import inspect, text

from extensions import db, login_manager
from models import Product, User
import routes.admin as admin_bp
import routes.auth as auth_bp
import routes.cart as cart_bp
import routes.checkout as checkout_bp
import routes.shop as shop_bp


PRODUCT_CATALOG = [
    {
        "name": "Mechanical Keyboard",
        "price": 6499.00,
        "category": "Electronics",
        "description": "Compact mechanical keyboard with tactile switches, RGB backlight, hot-swappable keys, and a comfortable typing feel for long work or gaming sessions.",
        "image_url": "https://images.unsplash.com/photo-1541140532154-b024d705b90a?w=800&q=80",
        "stock": 18,
    },
    {
        "name": "Noise-Cancelling Headphones",
        "price": 12499.00,
        "category": "Electronics",
        "description": "Wireless over-ear headphones with active noise cancellation, clear voice pickup, 40-hour battery life, and plush ear cushions for travel and office use.",
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800&q=80",
        "stock": 12,
    },
    {
        "name": "Ergonomic Mouse",
        "price": 2899.00,
        "category": "Electronics",
        "description": "Vertical ergonomic mouse with adjustable DPI, programmable buttons, and silent clicks to reduce wrist strain during long computer sessions.",
        "image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=800&q=80",
        "stock": 24,
    },
    {
        "name": "USB-C Hub (7-in-1)",
        "price": 3499.00,
        "category": "Electronics",
        "description": "Aluminium USB-C hub with HDMI, USB-A, SD card support, and pass-through charging for laptops, tablets, and hybrid work setups.",
        "image_url": "https://m.media-amazon.com/images/I/61stxcrwNyL.jpg",
        "stock": 30,
    },
    {
        "name": "Desk Lamp (LED)",
        "price": 2199.00,
        "category": "Home",
        "description": "Modern LED desk lamp with touch dimming, multiple color modes, and a clean compact design that works for bedside tables and study desks.",
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=800&q=80",
        "stock": 16,
    },
    {
        "name": "Notebook - Dotted A5",
        "price": 449.00,
        "category": "Stationery",
        "description": "Premium dotted notebook with thick pages, lay-flat binding, and a textured cover for journaling, note taking, or sketching.",
        "image_url": "https://images.unsplash.com/photo-1531346878377-a5be20888e57?w=800&q=80",
        "stock": 60,
    },
    {
        "name": "Standing Desk Mat",
        "price": 3199.00,
        "category": "Home",
        "description": "Anti-fatigue mat with layered cushioning and a non-slip base to support standing desks and reduce leg strain throughout the day.",
        "image_url": "https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?w=800&q=80",
        "stock": 14,
    },
    {
        "name": "Webcam 1080p",
        "price": 4299.00,
        "category": "Electronics",
        "description": "Full HD webcam with autofocus, built-in microphones, privacy shutter, and simple plug-and-play setup for meetings and streaming.",
        "image_url": "https://images.unsplash.com/photo-1587826080692-f439cd0b70da?w=800&q=80",
        "stock": 22,
    },
    {
        "name": "Smart Fitness Band",
        "price": 2499.00,
        "category": "Fitness",
        "description": "Slim fitness band with heart-rate tracking, step counter, sleep insights, and a bright display made for daily health tracking.",
        "image_url": "https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=800&q=80",
        "stock": 35,
    },
    {
        "name": "Yoga Mat Pro",
        "price": 1899.00,
        "category": "Fitness",
        "description": "High-grip yoga mat with dense cushioning and sweat-resistant texture for stretching, strength routines, and home workouts.",
        "image_url": "https://images.unsplash.com/photo-1518611012118-696072aa579a?w=800&q=80",
        "stock": 28,
    },
    {
        "name": "Stainless Steel Water Bottle",
        "price": 899.00,
        "category": "Lifestyle",
        "description": "Double-wall insulated bottle that keeps drinks cool for hours and fits easily into backpacks, gym bags, and car cup holders.",
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=800&q=80",
        "stock": 48,
    },
    {
        "name": "Travel Backpack 28L",
        "price": 4599.00,
        "category": "Travel",
        "description": "Structured 28 litre backpack with laptop sleeve, hidden pocket, and padded straps for commuting, flights, and weekend travel.",
        "image_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=800&q=80",
        "stock": 20,
    },
    {
        "name": "Minimalist Wrist Watch",
        "price": 3999.00,
        "category": "Fashion",
        "description": "Clean everyday wrist watch with a brushed metal case, lightweight strap, and understated dial suitable for work and casual wear.",
        "image_url": "https://images.unsplash.com/photo-1523170335258-f5ed11844a49?w=800&q=80",
        "stock": 10,
    },
    {
        "name": "Cotton Overshirt",
        "price": 1799.00,
        "category": "Fashion",
        "description": "Breathable cotton overshirt with a relaxed fit and soft finish that layers comfortably across seasons and everyday looks.",
        "image_url": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800&q=80",
        "stock": 26,
    },
    {
        "name": "Ceramic Coffee Mug Set",
        "price": 1299.00,
        "category": "Kitchen",
        "description": "Set of ceramic mugs with comfortable handles, durable glaze, and a simple finish for tea, coffee, and daily use.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRIfdwE6rRDdpp6_rtrKDJPp7SK-bSSnS8X7g&s",
        "stock": 32,
    },
    {
        "name": "Air Fryer 4L",
        "price": 6799.00,
        "category": "Kitchen",
        "description": "Compact air fryer with a spacious basket, simple controls, and preset cooking modes for crisp meals with less oil.",
        "image_url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRpKnxGaUH4r71Aqv2GJMtT1qmEvVaSeKLlbQ&s",
        "stock": 9,
    },
    {
        "name": "Bluetooth Speaker Mini",
        "price": 2399.00,
        "category": "Electronics",
        "description": "Portable Bluetooth speaker with punchy sound, dependable wireless pairing, and splash resistance for indoor and outdoor listening.",
        "image_url": "https://images.unsplash.com/photo-1589003077984-894e133dabab?w=800&q=80",
        "stock": 27,
    },
    {
        "name": "Phone Tripod Stand",
        "price": 799.00,
        "category": "Accessories",
        "description": "Foldable phone tripod with adjustable angle and stable legs for video calls, short-form content, and hands-free viewing.",
        "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=800&q=80",
        "stock": 40,
    },
    {
        "name": "Portable SSD 1TB",
        "price": 7499.00,
        "category": "Electronics",
        "description": "High-speed external SSD with 1TB storage, shock-resistant build, and fast transfers for backups, editing, and large files.",
        "image_url": "https://images.unsplash.com/photo-1591489378430-ef2f4c626b35?w=800&q=80",
        "stock": 11,
    },
    {
        "name": "Indoor Plant Pot",
        "price": 699.00,
        "category": "Home",
        "description": "Minimal indoor planter with matching tray and a compact profile that suits desks, window sills, and living room shelves.",
        "image_url": "https://images.unsplash.com/photo-1485955900006-10f4d324d411?w=800&q=80",
        "stock": 34,
    },
    {
        "name": "Bedside Alarm Clock",
        "price": 1599.00,
        "category": "Home",
        "description": "Simple digital alarm clock with a soft-lit display, snooze control, and an easy-to-read face for bedside use.",
        "image_url": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=800&q=80",
        "stock": 21,
    },
    {
        "name": "Sketch Pen Pack",
        "price": 549.00,
        "category": "Stationery",
        "description": "Colour sketch pen set with smooth ink flow and durable tips for art, school projects, planning pages, and journaling.",
        "image_url": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=800&q=80",
        "stock": 55,
    },
    {
        "name": "Reading Light Clip",
        "price": 649.00,
        "category": "Books",
        "description": "Clip-on reading light with flexible neck and adjustable brightness for bedtime reading, travel, and focused desk use.",
        "image_url": "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=800&q=80",
        "stock": 38,
    },
    {
        "name": "Wireless Charging Pad",
        "price": 1499.00,
        "category": "Electronics",
        "description": "Slim wireless charging pad with fast charging support and anti-slip finish for tidy desks and bedside tables.",
        "image_url": "https://images.unsplash.com/photo-1585336261022-680e295ce3fe?w=800&q=80",
        "stock": 29,
    },
    {
        "name": "Leather Card Wallet",
        "price": 1699.00,
        "category": "Accessories",
        "description": "Slim leather wallet designed for cards and folded cash, with a compact profile that sits comfortably in smaller pockets.",
        "image_url": "https://images.unsplash.com/photo-1627123424574-724758594e93?w=800&q=80",
        "stock": 19,
    },
]


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "lab-secret-change-in-production"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///shoplab.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    app.register_blueprint(auth_bp.bp)
    app.register_blueprint(shop_bp.bp)
    app.register_blueprint(cart_bp.bp)
    app.register_blueprint(admin_bp.bp)
    app.register_blueprint(checkout_bp.bp)

    @app.template_filter("inr")
    def inr(amount):
        amount = float(amount or 0)
        return f"₹{amount:,.2f}"

    @app.context_processor
    def inject_branding():
        return {"store_name": "Shopper"}

    @app.errorhandler(403)
    def forbidden(error):
        from flask import render_template
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        from flask import render_template
        return render_template("404.html"), 404

    with app.app_context():
        db.create_all()
        _ensure_order_columns()
        _seed_data()

    return app


def _ensure_order_columns():
    inspector = inspect(db.engine)
    order_columns = {column["name"] for column in inspector.get_columns("order")}

    if "full_name" not in order_columns:
        db.session.execute(text('ALTER TABLE "order" ADD COLUMN full_name VARCHAR(120) DEFAULT ""'))
    if "address" not in order_columns:
        db.session.execute(text('ALTER TABLE "order" ADD COLUMN address TEXT DEFAULT ""'))

    db.session.commit()


def _seed_data():
    from werkzeug.security import generate_password_hash

    if not User.query.filter_by(email="admin@lab.com").first():
        db.session.add(
            User(
                username="admin",
                email="admin@lab.com",
                password_hash=generate_password_hash("admin123"),
                is_admin=True,
            )
        )

    existing_products = {product.name: product for product in Product.query.all()}
    current_count = Product.query.count()

    for product_data in PRODUCT_CATALOG:
        product = existing_products.get(product_data["name"])
        if product:
            product.price = product_data["price"]
            product.category = product_data["category"]
            product.description = product_data["description"]
            product.image_url = product_data["image_url"]
            product.stock = product_data["stock"]
            continue

        if current_count >= 25:
            break

        db.session.add(Product(**product_data))
        current_count += 1

    db.session.commit()


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
