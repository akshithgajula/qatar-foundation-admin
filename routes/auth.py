from flask import Blueprint, request, jsonify
from models import Admin
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user
from itsdangerous import URLSafeTimedSerializer
import re

auth_bp = Blueprint("auth", __name__)

SECRET_KEY = "supersecretkey"
serializer = URLSafeTimedSerializer(SECRET_KEY)


# ---------------- SIGNUP ----------------
@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()

    full_name = data.get("full_name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    confirm_password = data.get("confirm_password", "")

    if not full_name or not email or not password or not confirm_password:
        return jsonify({"error": "All fields required"}), 400

    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({"error": "Invalid email"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if password != confirm_password:
        return jsonify({"error": "Passwords do not match"}), 400

    existing = Admin.query.filter_by(email=email).first()
    if existing:
        return jsonify({"error": "Email already registered"}), 400

    hashed = generate_password_hash(password)

    user = Admin(
        full_name=full_name,
        email=email,
        password_hash=hashed
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Signup successful"}), 201


# ---------------- LOGIN ----------------
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    remember = data.get("remember", False)

    user = Admin.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401

    login_user(user, remember=remember)

    return jsonify({"message": "Login successful"}), 200


# ---------------- LOGOUT ----------------
@auth_bp.route("/logout", methods=["GET"])
def logout():
    logout_user()
    return jsonify({"message": "Logged out"}), 200


# ---------------- FORGOT PASSWORD ----------------
@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json()
    email = data.get("email", "").strip().lower()

    user = Admin.query.filter_by(email=email).first()

    if user:
        token = serializer.dumps(email, salt="reset-password")
        reset_link = f"http://127.0.0.1:5000/api/reset-password/{token}"
        print("Password Reset Link:", reset_link)

    return jsonify({"message": "If account exists, reset link generated"}), 200


# ---------------- RESET PASSWORD ----------------
@auth_bp.route("/reset-password/<token>", methods=["POST"])
def reset_password(token):
    try:
        email = serializer.loads(
            token,
            salt="reset-password",
            max_age=3600
        )
    except:
        return jsonify({"error": "Expired or invalid token"}), 400

    data = request.get_json()
    new_password = data.get("password", "")

    if len(new_password) < 8:
        return jsonify({"error": "Password min 8 chars"}), 400

    user = Admin.query.filter_by(email=email).first()

    user.password_hash = generate_password_hash(new_password)
    db.session.commit()

    return jsonify({"message": "Password reset successful"}), 200