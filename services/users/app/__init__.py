import os
from datetime import timedelta

from flask import Flask, request, jsonify
from sqlalchemy import String, insert, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy

from werkzeug.security import generate_password_hash, check_password_hash


class Base(DeclarativeBase): ...


app = Flask(__name__)

# Encryption
# app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

app.config["SECRET_KEY"] = "Super Secret"

# Session cookie parameters and security
# The first 3 are from slides
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict' # CSRF mitigation
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["IMAGES_FOLDER"] = os.getenv("DATA_URL") + "/post_images"

# All images are currently saved locally in the following directory
os.makedirs(app.config["IMAGES_FOLDER"], exist_ok=True)

db = SQLAlchemy(app, model_class=Base)


class User(db.Model):
    __tablename__ = "users"

    email:         Mapped[str] = mapped_column(String(32), primary_key=True)
    password_hash: Mapped[str] = mapped_column(String(128)) # Depends on hashing algorithm.
    display_name:  Mapped[str] = mapped_column(String(32))
    biography:     Mapped[str] = mapped_column(String(1024))

with app.app_context():
    db.create_all()


app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if email is None or password is None:
        return jsonify({"message": "Missing arguments"}), 400

    user = db.session.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()

    if user is not None:
        return jsonify({"message": "User already exists"}), 409

    password_hash = generate_password_hash(password)

    db.session.execute(
        insert(User).values(
            {
                "email": email,
                "password_hash": password_hash,
                "display_name": "Distinguished Tea Enjoyer",
                "biography": ""
            }
        )
    )

    db.session.commit()
    return jsonify({"message": "User created"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if email is None or password is None:
        return jsonify({"message": "Missing arguments"}), 400

    user = db.session.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()

    if user is not None and check_password_hash(user.password_hash, password):
        return jsonify({"message": "Successful login"}), 200

    else:
        return jsonify({"message": "Incorrect password or email"}), 401


@app.route("/delete", methods=["DELETE"])
def delete():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if email is None or password is None:
        return jsonify({"message": "Missing arguments"}), 400

    user = db.session.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()

    if user is None or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify({"message": "Incorrect password or email"}), 401
    

    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "Account successfully deleted"}), 200