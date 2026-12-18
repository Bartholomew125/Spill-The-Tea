from conftest import POST_ID, IMAGE_PATH_1, IMAGE_PATH_2
from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from app import PostImage


def test_get_images_valid(db: SQLAlchemy, client: FlaskClient):
    image1 = PostImage()
    image1.post_id = POST_ID
    image1.image_path = IMAGE_PATH_1

    image2 = PostImage()
    image2.post_id = POST_ID
    image2.image_path = IMAGE_PATH_2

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