import os

from flask import Flask, request, jsonify
from sqlalchemy import String, insert, select, PrimaryKeyConstraint, update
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

    user_email: Mapped[str] = mapped_column(String(32))
    post_id:    Mapped[int] = mapped_column()


class PostVotes(db.Model):
    __tablename__ = "post_votes"

    post_id: Mapped[int] = mapped_column(primary_key=True)
    upvotes: Mapped[int] = mapped_column(default=0)

with app.app_context():
    db.create_all()


@app.route("/post/<int:post_id>", methods=["GET"])
def get_post_votes(post_id: int):
    """
    Returns response with number of votes
    """
    voting = db.session.get(PostVotes, post_id)
    if voting is None:
        return jsonify({
            "upvotes": 0
        }), 200
    else:
        return jsonify({
            "upvotes": voting.upvotes
        }), 200

def _if_not_exists_create_post_votes(post_id: int):
    """
    Helper to create entry for post's vote if not existing
    """
    voting = db.session.get(PostVotes, post_id)
    if voting is None:
        voting = PostVotes()
        voting.post_id = post_id
        db.session.add(voting)

@app.route("/post/<int:post_id>", methods=["POST"])
def post_vote(post_id: int):
    """
    Increments a post and returns success or error
    """
    data = request.get_json()
    assert data is not None

    user_email = data["user_email"]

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
        _if_not_exists_create_post_votes(post_id)
        db.session.execute(
            update(PostVotes)
            .where(PostVotes.post_id == post_id)
            .values(upvotes=PostVotes.upvotes + 1)
        )
        db.session.commit()
        return jsonify({"success": "Vote recorded"}), 201

    return jsonify({"error": "Vote already exists"}), 409
