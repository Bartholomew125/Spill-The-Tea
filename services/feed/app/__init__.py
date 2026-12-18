import os
import random
from typing import Any

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import requests
from sqlalchemy import PrimaryKeyConstraint, String, insert, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")


class Base(DeclarativeBase): ...
db = SQLAlchemy(app, model_class=Base)


class UserSeenPost(db.Model):
    __tablename__ = "user_seen_post"
    __table_args__ = (
        PrimaryKeyConstraint("user_email", "post_id"),
    )

    user_email: Mapped[str] = mapped_column(String(32))
    post_id:    Mapped[int] = mapped_column()


with app.app_context():
    db.create_all()


@app.route("/<user>")
def feed(user: str):
    """
    Packs the posts of feeds and returns reponse to frontend
    """
    page = request.args.get("page")
    page = page if page else 0
    result = []

    if user == "null":
        response = requests.get(f"http://posts:5000?page={page}&per_page=1")
        if response.ok:
            result = response.json()

    else:
        seen_ids = db.session.execute(
            select(UserSeenPost.post_id)
            .where(UserSeenPost.user_email == user)
        ).scalars().all()

        response = requests.get(
            f"http://posts:5000"
          + f"?page={page}"
          +  "&per_page=1"
          +  "&not_in=" + ",".join(map(str, seen_ids))
        )

        if response.ok:
            result: list[dict[str, Any]] = response.json()

        random.shuffle(result)

        new_ids: list[int] = [post["id"] for post in result]

        for new_id in new_ids:
            db.session.execute(
                insert(UserSeenPost)
                .values({
                    "user_email": user,
                    "post_id": new_id
                })
            )
        db.session.commit()

    return jsonify(result), response.status_code
