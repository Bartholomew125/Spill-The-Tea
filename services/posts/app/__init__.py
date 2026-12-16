import os
import requests

from flask import Flask, request, jsonify
from sqlalchemy import String, insert, select, update
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")


class Base(DeclarativeBase): ...
db = SQLAlchemy(app, model_class=Base)


class Post(db.Model):
    __tablename__ = "posts"

    id:          Mapped[int] = mapped_column(primary_key=True)
    user_email:  Mapped[str] = mapped_column(String(32))
    title:       Mapped[str] = mapped_column(String(32))
    description: Mapped[str] = mapped_column(String(1024))
    upvotes:     Mapped[int] = mapped_column(default=0)
    downvotes:   Mapped[int] = mapped_column(default=0)

with app.app_context():
    db.create_all()

@app.route("/<int:id>")
def get_post(id):
    post = db.session.get(Post, id)
    if not post:
        return {"error": "Post not found"}, 404
    json = jsonify({
        "id": post.id,
        "user_email": post.user_email,
        "title": post.title,
        "description": post.description,
        "upvotes": post.upvotes,
        "downvotes": post.downvotes
    })
    return json, 200

# Maybe it should be the http query method. But requests does not support it
@app.route("/", methods=["GET"])
def query_posts():
    page = request.args.get("page")
    per_page = request.args.get("per_page")
    not_in = request.args.get("not_in")
    like = request.args.get("like")

    if page is None:
        page = 0

    if per_page is None:
        per_page = 100

    page = int(page)
    per_page = int(per_page)

    stmt = select(Post)

    if not_in is not None:
        not_in = not_in.split(",")
        stmt = stmt.where(Post.id.not_in(not_in))

    if like is not None:
        stmt = stmt.where(
            Post.title.like(f"%{like}%")
          | Post.description.like(f"%{like}%")
        )

    posts = db.session.execute(
        stmt
        .offset(page * per_page)
        .limit(per_page)
    ).scalars().all()

    return jsonify([
        {
            "id": post.id,
            "user_email": post.user_email,
            "title": post.title,
            "description": post.description,
            "upvotes": post.upvotes,
            "downvotes": post.downvotes
        }
        for post in posts
    ]), 200

@app.route("/create", methods=["POST"])
def create_post():
    data = request.get_json()

    title = data.get("title")
    if title is None:
        return jsonify({"error": "'title' is required"}), 400
    description = data.get("description")
    if description is None:
        return jsonify({"error": "'description' is required"}), 400
    user_email = data.get("user_email")
    if user_email is None:
        return jsonify({"error": "'user_email' is required"}), 400

    new_post = Post()
    new_post.user_email = user_email
    new_post.title = title
    new_post.description = description

    db.session.add(new_post)
    db.session.commit()

    json = jsonify({
        "id": new_post.id,
        "user_email": user_email,
        "title": title,
        "description": description
    })

    return json, 201

@app.route("/voting", methods=["POST"])
def upvote():
    data = request.get_json()
    response = requests.post("http://voting:5000/upvote", json=data)

    post_id = data["post_id"]

    if response.status_code == 201:
        db.session.execute(
            update(Post)
            .where(Post.id == post_id)
            .values(upvotes=Post.upvotes + 1)
        )
        db.session.commit()
    
    return jsonify(response.json()), response.status_code
