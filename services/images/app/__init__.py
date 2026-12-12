import os

from flask import Flask, request, jsonify, url_for
from sqlalchemy import String, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
IMAGES_FOLDER = os.getenv("IMAGES_FOLDER")
if not IMAGES_FOLDER:
    raise ValueError("IMAGES_FOLDER variable is required")
app.config["IMAGES_FOLDER"] = IMAGES_FOLDER


class Base(DeclarativeBase): ...
db = SQLAlchemy(app, model_class=Base)


class PostImage(db.Model):
    __tablename__ = "post_images"

    id:        Mapped[int] = mapped_column(primary_key=True)
    post_id:   Mapped[int] = mapped_column()
    image_path:Mapped[str] = mapped_column(String(255))

with app.app_context():
    db.create_all()

@app.route("/<int:id>")
def get_images(id):

    images = db.session.execute(
            select(PostImage.image_path)
            .where(PostImage.post_id == id)
        ).scalars().all()
    
    images = [
        url_for("image", image_path=image_path)
        for image_path in images
    ]

    return jsonify({"images": images}), 200

@app.route("/upload", methods=["POST"])
def upload():
    images = request.files.getlist("images")
    user_email = request.form["user_email"]
    post_id = int(request.form["post_id"])

    for i, image in enumerate(images, start=1):
        assert image.filename is not None
        image_path = f"{user_email}/{post_id}/{i}"
        absolute_path = str(app.config["IMAGES_FOLDER"]) + "/" + image_path
        directory = os.path.dirname(absolute_path)
        os.makedirs(directory, exist_ok=True)
        image.save(absolute_path)

        new_image = PostImage()
        new_image.post_id = post_id
        new_image.image_path = image_path

        db.session.add(new_image)

    db.session.commit()
    return jsonify({"message": "Images uploaded"}), 201
