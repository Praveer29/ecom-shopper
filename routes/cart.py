

from flask import Blueprint, session, redirect, url_for, render_template, flash, request
from flask_login import login_required
from models import Product

bp = Blueprint("cart", __name__, url_prefix="/cart")


def _get_cart():
 
    if "cart" not in session:
        session["cart"] = {}
    return session["cart"]


def get_cart_details():

    cart = _get_cart()
    items = []
    total = 0.0

    for product_id_str, qty in cart.items():
        product = Product.query.get(int(product_id_str))
        if product:                           # guard: product may have been deleted
            subtotal = product.price * qty
            total   += subtotal
            items.append({
                "product":  product,
                "quantity": qty,
                "subtotal": subtotal,
            })

    return items, round(total, 2)


# ── View cart ─────────────────────────────────────────────────────────────────
@bp.route("/")
def view_cart():
    """Display the current cart contents."""
    items, total = get_cart_details()
    return render_template("cart/cart.html", items=items, total=total)


# ── Add to cart ───────────────────────────────────────────────────────────────
@bp.route("/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    product = Product.query.get_or_404(product_id)

    if product.stock < 1:
        flash(f"Sorry, {product.name} is out of stock.", "warning")
        return redirect(url_for("shop.product_detail", product_id=product_id))

    cart = _get_cart()
    key  = str(product_id)

    # Increment quantity if already in cart, otherwise start at 1
    cart[key] = cart.get(key, 0) + 1

    # Flask sessions are not mutated automatically on nested dict changes;
    # we must set modified=True so the session gets saved.
    session.modified = True

    flash(f"'{product.name}' added to your cart!", "success")

    # Go back to the page the user came from (product detail, catalogue, etc.)
    return redirect(request.referrer or url_for("shop.index"))


# ── Remove from cart ──────────────────────────────────────────────────────────
@bp.route("/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    """Remove a product entirely from the cart regardless of quantity."""
    cart = _get_cart()
    key  = str(product_id)

    if key in cart:
        del cart[key]
        session.modified = True
        flash("Item removed from cart.", "info")
    else:
        flash("Item was not in your cart.", "warning")

    return redirect(url_for("cart.view_cart"))


# ── Update quantity ───────────────────────────────────────────────────────────
@bp.route("/update/<int:product_id>", methods=["POST"])
def update_quantity(product_id):
    """
    Change the quantity of a cart item.
    If the new quantity is 0 or less, remove the item entirely.
    """
    cart = _get_cart()
    key  = str(product_id)

    try:
        new_qty = int(request.form.get("quantity", 1))
    except ValueError:
        new_qty = 1

    if new_qty <= 0:
        cart.pop(key, None)    # remove if quantity reaches zero
        flash("Item removed from cart.", "info")
    else:
        cart[key] = new_qty
        flash("Cart updated.", "success")

    session.modified = True
    return redirect(url_for("cart.view_cart"))


# ── Clear cart ────────────────────────────────────────────────────────────────
@bp.route("/clear", methods=["POST"])
def clear_cart():
    """Remove all items from the cart."""
    session.pop("cart", None)
    flash("Cart cleared.", "info")
    return redirect(url_for("cart.view_cart"))
