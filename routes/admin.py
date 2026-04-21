
from functools import wraps
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from extensions import db
from models import Product, Order, User

bp = Blueprint("admin", __name__, url_prefix="/admin")


# ── Custom decorator: admin-only access ───────────────────────────────────────
def admin_required(f):
 
    @wraps(f)           # preserve the original function's __name__ (needed for Flask routing)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)  # Flask will render the 403 error page
        return f(*args, **kwargs)
    return decorated


# ── Dashboard ─────────────────────────────────────────────────────────────────
@bp.route("/")
@admin_required
def dashboard():
    stats = {
        "products": Product.query.count(),
        "orders":   Order.query.count(),
        "users":    User.query.count(),
        "revenue":  db.session.query(db.func.sum(Order.total)).scalar() or 0,
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    return render_template("admin/dashboard.html", stats=stats, recent_orders=recent_orders)


# ── Product list ──────────────────────────────────────────────────────────────
@bp.route("/products")
@admin_required
def products():
    all_products = Product.query.order_by(Product.name).all()
    return render_template("admin/products.html", products=all_products)


# ── Add product ───────────────────────────────────────────────────────────────
@bp.route("/products/new", methods=["GET", "POST"])
@admin_required
def add_product():
    
    if request.method == "POST":
        name        = request.form.get("name",        "").strip()
        description = request.form.get("description", "").strip()
        price_str   = request.form.get("price",       "0")
        category    = request.form.get("category",    "General").strip()
        image_url   = request.form.get("image_url",   "").strip()
        stock_str   = request.form.get("stock",       "0")

        # Validate required fields
        if not name:
            flash("Product name is required.", "danger")
            return redirect(url_for("admin.add_product"))

        try:
            price = float(price_str)
            stock = int(stock_str)
        except ValueError:
            flash("Price must be a number and stock must be an integer.", "danger")
            return redirect(url_for("admin.add_product"))

        product = Product(
            name=name, description=description, price=price,
            category=category, image_url=image_url, stock=stock,
        )
        db.session.add(product)
        db.session.commit()
        flash(f"Product '{name}' added successfully.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", product=None, action="Add")


# ── Edit product ──────────────────────────────────────────────────────────────
@bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_product(product_id):
    
    product = Product.query.get_or_404(product_id)

    if request.method == "POST":
        product.name        = request.form.get("name",        product.name).strip()
        product.description = request.form.get("description", product.description).strip()
        product.category    = request.form.get("category",    product.category).strip()
        product.image_url   = request.form.get("image_url",   product.image_url).strip()

        try:
            product.price = float(request.form.get("price", product.price))
            product.stock = int(request.form.get("stock",   product.stock))
        except ValueError:
            flash("Price must be a number and stock must be an integer.", "danger")
            return redirect(url_for("admin.edit_product", product_id=product_id))

        db.session.commit()   # SQLAlchemy detects the changed attributes automatically
        flash(f"Product '{product.name}' updated.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", product=product, action="Edit")


# ── Delete product ────────────────────────────────────────────────────────────
@bp.route("/products/<int:product_id>/delete", methods=["POST"])
@admin_required
def delete_product(product_id):
   
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash(f"Product '{product.name}' deleted.", "info")
    return redirect(url_for("admin.products"))


# ── Order list ────────────────────────────────────────────────────────────────
@bp.route("/orders")
@admin_required
def orders():
    """List all orders placed by all users."""
    all_orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template("admin/orders.html", orders=all_orders)
