import os

from flask import Flask, request, jsonify
from sqlalchemy import String, insert, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")

rate_limit = os.getenv("RATE_LIMITING")
if rate_limit is None:
    rate_limit = True
else:
    rate_limit = False

limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="memory://",
    enabled=rate_limit
)

class Base(DeclarativeBase): ...
db = SQLAlchemy(app, model_class=Base)


class User(db.Model):
    __tablename__ = "users"

    email:         Mapped[str] = mapped_column(String(32), primary_key=True)
    password_hash: Mapped[str] = mapped_column(String(128)) # Depends on hashing algorithm.
    display_name:  Mapped[str] = mapped_column(String(32))
    biography:     Mapped[str] = mapped_column(String(1024))


with app.app_context():
    db.create_all()


def get_credentials():
    """
    Extracts the credentials: email and password from the request.
    """
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    return email, password


def _get_user(email):
    """
    Returns a user object with the given email.
    """
    return db.session.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()


@app.route("/", methods=["POST"])
def register():
    """
    Processes registration requests.
    Emails are not allowed to be reused. Upon a successful request, a user
    object is saved to the DB with some default values.
    """
    email, password = get_credentials()

    if not email or not password:
        return jsonify({"error": "Missing arguments"}), 400

    user = _get_user(email)

    if user is not None:
        return jsonify({"error": "User already exists"}), 409

    password_hash = generate_password_hash(password)

    display_name = "Distinguished Tea Enjoyer"

    db.session.execute(
        insert(User).values(
            {
                "email": email,
                "password_hash": password_hash,
                "display_name": display_name,
                "biography": ""
            }
        )
    )

    db.session.commit()

    return jsonify({
        "email": email,
        "display_name": display_name,
        "biography": ""
    }), 201


@app.route("/", methods=["PUT"]) # Because loggin in is idempotent
@limiter.limit("10 per minute")
def login():
    """
    Processes login requests. Session management is done by, server requesting.
    """
    email, password = get_credentials()

    if email is None or password is None :
        return jsonify({"error": "Missing arguments"}), 400

    user = _get_user(email)

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Incorrect password or email"}), 401

    return jsonify({"success": "Login was successful"}), 200


@app.route("/", methods=["DELETE"])
def delete():
    """
    Processes and deletes a user object from the DB.
    """
    email, password = get_credentials()

    if email is None or password is None:
        return jsonify({"error": "Missing arguments"}), 400

    user = _get_user(email)

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Incorrect password or email"}), 401
    

    db.session.delete(user)
    db.session.commit()

    return jsonify({"success": "User was successfully deleted"}), 200


@app.route("/", methods=["GET"])
def get_users():
    """
    Returns tuples of (display_name, biography) for users
    matched to the query.
    """
    query = request.args.get("query")
    query = query if query else ""
    
    results = db.session.execute(
        select(User.display_name, User.biography)
        .where(User.display_name.like(f"%{query}%")
               | User.biography.like(f"%{query}%"))
    ).all()

    results = [
        {
            "display_name": display_name,
            "biography": biography
        }
        for display_name, biography in results
    ]

    return jsonify(results), 200

@app.route("/<user>")
def get_user(user: str):
    """
    Returns a tuple of (email, display_name, biography)
    """
    u = _get_user(user)
    if u is None:
        return {"error": "No such user"}, 404
    else:
        return {
            "email": u.email,
            "display_name": u.display_name,
            "biography": u.biography
        }
