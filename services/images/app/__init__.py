import os

from flask import Flask, request, jsonify, send_from_directory, url_for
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

@app.route("/post/<int:post_id>")
def get_images(post_id):
    """
    Packs the images of a post and returns response with files
    """
    images = db.session.execute(
        select(PostImage.id)
        .where(PostImage.post_id == post_id)
    ).scalars().all()

    return jsonify(images), 200


@app.route("/<int:id>", methods=["GET"])
def get_image(id):
    """
    Returns a response of image located with the id of the image
    """
    image = db.session.execute(
        select(PostImage)
        .where(PostImage.id == id)
    ).scalar_one_or_none()
    
    if image is None:
        return {"error": "Image not found"}, 404
    
    return send_from_directory(app.config["IMAGES_FOLDER"], image.image_path)


@app.route("/", methods=["POST"])
def upload():
    """
    Uploads images associated with creation of a post
    """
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
    return jsonify({"success": "Images uploaded"}), 201
