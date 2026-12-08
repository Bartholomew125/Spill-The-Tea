import random
from typing import Any

from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
import requests
from sqlalchemy import PrimaryKeyConstraint, insert, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

app = Flask(__name__)

class Base(DeclarativeBase): ...
db = SQLAlchemy(app, model_class=Base)


class UserSeenPost(db.Model):
    __tablename__ = "user_seen_post"
    __table_args__ = (
        PrimaryKeyConstraint("user_email", "post_id")
    )

    user_email: Mapped[str] = mapped_column(String(32))
    post_id:    Mapped[int] = mapped_column()


@app.route("/feed/<str:user>")
def feed(user: str):
    page = request.args.get("page")

    seen_ids = db.session.execute(
        select(UserSeenPost.post_id)
        .where(UserSeenPost.user_email == user)
    ).scalars().all()
    seen_ids = tuple(map(str, seen_ids))

    response = requests.get(f"https://posts?page={page}&per_page=1&filter=id not in {seen_ids}")

    if not response.ok:
        return response

    result: list[dict[str, Any]] = response.json()["result"]
    random.shuffle(result)

    new_ids: list[int] = [post["id"] for post in result]

    db.session.execute(
        insert(UserSeenPost)
        .values({
            "user_email": user,
            "post_id": new_ids
        })
    )

    db.session.commit()

    return {
        "result": result
    }

