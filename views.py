from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, register_schema, login_schema
import jwt, datetime
from app import app

# ------------------------
# REGISTER
# ------------------------
@app.route("/register", methods=["POST", "OPTIONS"])
def register():
    # handle preflight CORS
    if request.method == "OPTIONS":
        return "", 200

    try:
        data = request.get_json(force=True)
        validated_data = register_schema.load(data)

        if User.query.filter_by(email=validated_data["email"]).first():
            return jsonify({"message": "Account already exists"}), 400

        user = User(
            full_name=validated_data["full_name"],
            email=validated_data["email"],
            password=generate_password_hash(validated_data["password"])
        )

        db.session.add(user)
        db.session.commit()

        return jsonify({"message": "Registered successfully"}), 201

    except Exception as e:
        print("🔥 REGISTER ERROR:", e)
        return jsonify({"message": "Internal server error", "error": str(e)}), 500


# ------------------------
# LOGIN
# ------------------------
@app.route("/login", methods=["POST", "OPTIONS"])
def login():
    if request.method == "OPTIONS":
        return "", 200

    try:
        data = request.get_json(force=True)
        validated_data = login_schema.load(data)

        user = User.query.filter_by(email=validated_data["email"]).first()
        if not user or not check_password_hash(user.password, validated_data["password"]):
            return jsonify({"message": "Invalid credentials"}), 401

        token = jwt.encode(
            {"user_id": user.id, "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)},
            app.config["SECRET_KEY"],
            algorithm="HS256"
        )
        if isinstance(token, bytes):
            token = token.decode("utf-8")

        return jsonify({"message": "Logged in successfully", "token": token}), 200

    except Exception as e:
        print("🔥 LOGIN ERROR:", e)
        return jsonify({"message": "Internal server error", "error": str(e)}), 500
