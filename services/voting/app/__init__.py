import os

from flask import Flask, request, jsonify
from sqlalchemy import String, insert, select, PrimaryKeyConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")


class Base(DeclarativeBase): ...
db = SQLAlchemy(app, model_class=Base)


class UserVotes(db.Model):
    __tablename__ = "user_votes"
    __table_args__ = (
        PrimaryKeyConstraint("user_email", "post_id"),
    )

    user_email:         Mapped[str] = mapped_column(String(32))
    post_id:          Mapped[int] = mapped_column()

with app.app_context():
    db.create_all()

@app.route("/upvote", methods=["POST"])
def upvote():
    data = request.get_json()
    assert data is not None

    user_email = data["user_email"]
    post_id = data["post_id"]

    existing_vote = db.session.execute(
            select(UserVotes)
            .where(UserVotes.post_id == post_id)
            .where(UserVotes.user_email == user_email)
        ).scalar_one_or_none()

    if not existing_vote:
            db.session.execute(
                insert(UserVotes)
                .values(user_email=user_email, post_id=post_id)
            )
            db.session.commit()
            return jsonify({"message": "Vote recorded"}), 201

    return jsonify({"message": "Vote already exists"}), 200
