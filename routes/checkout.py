

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required

from extensions import db
from models import Order, OrderItem
from routes.cart import get_cart_details

bp = Blueprint("checkout", __name__, url_prefix="/checkout")


@bp.route("/", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = get_cart_details()

    if not items:
        flash("Your cart is empty. Add some products first!", "warning")
        return redirect(url_for("cart.view_cart"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        address = request.form.get("address", "").strip()
        card_number = request.form.get("card_number", "").strip()
        expiry = request.form.get("expiry", "").strip()
        cvv = request.form.get("cvv", "").strip()

        errors = []
        if not full_name:
            errors.append("Full name is required.")
        if not address:
            errors.append("Delivery address is required.")
        if len(card_number.replace(" ", "")) != 16:
            errors.append("Card number must be 16 digits.")
        if not expiry:
            errors.append("Card expiry is required.")
        if len(cvv) not in (3, 4):
            errors.append("CVV must be 3 or 4 digits.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "checkout/checkout.html",
                items=items,
                total=total,
                form_data=request.form,
            )

        order = Order(
            user_id=current_user.id,
            total=total,
            full_name=full_name,
            address=address,
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    product_id=item["product"].id,
                    quantity=item["quantity"],
                    unit_price=item["product"].price,
                )
            )

        db.session.commit()
        session.pop("cart", None)

        flash(f"Order #{order.id} placed successfully! Thank you, {current_user.username}.", "success")
        return redirect(url_for("checkout.success", order_id=order.id))

    return render_template("checkout/checkout.html", items=items, total=total, form_data={})


@bp.route("/success/<int:order_id>")
@login_required
def success(order_id):
    order = Order.query.get_or_404(order_id)

    if order.user_id != current_user.id and not current_user.is_admin:
        flash("Access denied.", "danger")
        return redirect(url_for("shop.index"))

    return render_template("checkout/success.html", order=order)


@bp.route("/history")
@login_required
def history():
    orders = (
        Order.query.filter_by(user_id=current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("checkout/history.html", orders=orders)
