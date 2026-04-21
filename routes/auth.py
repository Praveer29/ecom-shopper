
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db
from models import User

# A Blueprint is a mini-app that groups related routes.
# We register it in app.py with app.register_blueprint().
bp = Blueprint("auth", __name__, url_prefix="/auth")


# ── Sign Up ───────────────────────────────────────────────────────────────────
@bp.route("/signup", methods=["GET", "POST"])
def signup():
  
    if current_user.is_authenticated:
        return redirect(url_for("shop.index"))   # already logged in → go home

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email    = request.form.get("email",    "").strip().lower()
        password = request.form.get("password", "")

        # Basic server-side validation (never trust the client alone)
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for("auth.signup"))

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return redirect(url_for("auth.signup"))

        # Check email uniqueness before inserting
        if User.query.filter_by(email=email).first():
            flash("Email already registered. Please log in.", "warning")
            return redirect(url_for("auth.login"))

        # Hash the password — NEVER store plain text passwords
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.session.add(new_user)
        db.session.commit()

        # Log the user in immediately after sign-up (better UX)
        login_user(new_user)
        flash(f"Welcome, {username}! Your account has been created.", "success")
        return redirect(url_for("shop.index"))

    # GET request — just show the form
    return render_template("auth/signup.html")


# ── Login ─────────────────────────────────────────────────────────────────────
@bp.route("/login", methods=["GET", "POST"])
def login():
   
    if current_user.is_authenticated:
        return redirect(url_for("shop.index"))

    if request.method == "POST":
        email    = request.form.get("email",    "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        # check_password_hash compares plaintext against the stored hash safely
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=True)   # remember=True → cookie survives browser close
            flash(f"Welcome back, {user.username}!", "success")

            # If Flask-Login redirected here (e.g., from a @login_required page),
            # send the user back to where they originally wanted to go.
            next_page = request.args.get("next")
            return redirect(next_page or url_for("shop.index"))
        else:
            flash("Invalid email or password.", "danger")

    return render_template("auth/login.html")


# ── Logout ────────────────────────────────────────────────────────────────────
@bp.route("/logout")
@login_required                # can't log out if you're not logged in
def logout():
   
    session.pop("cart", None)   # clear cart data from server-side session
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("shop.index"))
