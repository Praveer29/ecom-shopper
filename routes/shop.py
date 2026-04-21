"""
Public storefront routes.
"""

from flask import Blueprint, render_template, request

from models import Product

bp = Blueprint("shop", __name__)


CATEGORY_STORIES = {
    "Accessories": "Useful add-ons picked for daily carry, small desks, and quick setup wins.",
    "Books": "Reading essentials that make quiet time easier and more comfortable.",
    "Electronics": "Reliable tech that fits work, study, gaming, and modern hybrid routines.",
    "Fashion": "Clean everyday style choices that balance comfort, utility, and polish.",
    "Fitness": "Simple gear that supports movement, recovery, and sustainable routines at home.",
    "Home": "Practical home upgrades that add comfort without crowding your space.",
    "Kitchen": "Everyday kitchen picks made for quick prep, easy cleaning, and repeat use.",
    "Lifestyle": "Daily essentials designed to travel well and stay useful beyond impulse buys.",
    "Personal Care": "Small comfort-focused picks that help reset after packed schedules.",
    "Stationery": "Desk and notebook tools that make planning, sketching, and learning feel better.",
    "Travel": "Organized travel gear for commutes, weekend escapes, and light packing.",
}


def _product_highlights(product):
    description_sentences = [
        sentence.strip()
        for sentence in product.description.split(". ")
        if sentence.strip()
    ]
    highlights = description_sentences[:3]

    highlights.append(f"Category: {product.category}")
    if product.stock > 0:
        highlights.append(f"Ready to ship with {product.stock} unit(s) currently available.")
    else:
        highlights.append("Currently out of stock, but still visible for browsing.")

    return highlights[:4]


@bp.route("/")
def index():
    search_query = request.args.get("q", "").strip()

    if search_query:
        products = Product.query.filter(Product.name.ilike(f"%{search_query}%")).all()
    else:
        products = Product.query.all()

    all_categories = sorted({p.category for p in Product.query.all()})

    return render_template(
        "shop/index.html",
        products=products,
        search_query=search_query,
        categories=all_categories,
    )


@bp.route("/category/<category_name>")
def by_category(category_name):
    products = Product.query.filter_by(category=category_name).all()
    all_categories = sorted({p.category for p in Product.query.all()})

    return render_template(
        "shop/index.html",
        products=products,
        search_query="",
        categories=all_categories,
        active_category=category_name,
    )


@bp.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    related_products = (
        Product.query.filter(Product.category == product.category, Product.id != product.id)
        .limit(4)
        .all()
    )

    return render_template(
        "shop/product_detail.html",
        product=product,
        highlights=_product_highlights(product),
        category_story=CATEGORY_STORIES.get(
            product.category,
            "Thoughtfully chosen products made for practical everyday use.",
        ),
        related_products=related_products,
    )
