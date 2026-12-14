from conftest import TEST_IMAGE_1, TEST_IMAGE_2, POST_ID, EMAIL
from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from app import PostImage



def test_upload_valid(db: SQLAlchemy, client: FlaskClient, tmp_path):
    image1 = TEST_IMAGE_1
    image2 = TEST_IMAGE_2

    with open(image1, "rb") as f1, open(image2, "rb") as f2:
        response = client.post(
            "/",
            data={
                "user_email": EMAIL,
                "post_id": str(POST_ID),
                "images": [
                    # The tuples (file_name, fd, type  simulate real multipart data)
                    ("test1.png", f1, "image/png"),
                    ("test2.png", f2, "image/png"),
                ],
            },
            content_type="multipart/form-data",
        )

    assert response.status_code == 201
    assert response.json is not None
    assert response.json["success"] == "Images uploaded"

    images = db.session.execute(
        db.select(PostImage)
        .where(PostImage.post_id == POST_ID)
        .order_by(PostImage.id)
    ).scalars().all()

    assert len(images) == 2
    assert images[0].image_path == f"{EMAIL}/{POST_ID}/1"
    assert images[1].image_path == f"{EMAIL}/{POST_ID}/2"
    assert all(image.post_id == POST_ID for image in images)

    # Check if each upload was saved in order, with the right contents.
    assert (tmp_path / images[0].image_path).read_bytes() == image1.read_bytes()
    assert (tmp_path / images[1].image_path).read_bytes() == image2.read_bytes()