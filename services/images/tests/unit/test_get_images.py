
from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy

from app import PostImage


def test_get_images_valid(db: SQLAlchemy, client: FlaskClient):
    image1 = PostImage()
    image1.post_id = 1
    image1.image_path = "test@gmail.com/1/1"

    image2 = PostImage()
    image2.post_id = 1
    image2.image_path = "test@gmail.com/1/2"

    db.session.add_all([image1, image2])
    db.session.commit()

    response = client.get("/post/1")

    assert response.status_code == 200
    assert response.json is not None
    assert len(response.json) == 2
    assert response.json == [image1.id, image2.id]


def test_get_images_empty(client: FlaskClient):
    response = client.get("/post/1")

    # Currently no special handling is done if the directory is empty
    assert response.status_code == 200
    assert response.json == []