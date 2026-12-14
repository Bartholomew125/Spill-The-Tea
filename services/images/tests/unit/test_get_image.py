from conftest import TEST_IMAGES, POST_ID, IMAGE_PATH_1
from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from app import PostImage
import shutil



def test_get_image_valid(db: SQLAlchemy, client: FlaskClient, tmp_path):
    image = PostImage()
    image.post_id = POST_ID
    image.image_path = IMAGE_PATH_1

    db.session.add(image)
    db.session.commit()

    source = TEST_IMAGES / "test1.png"    
    destination = tmp_path / IMAGE_PATH_1
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source, destination)

    response = client.get(f"/{image.id}")

    assert response.status_code == 200
    # Verify that the returned image is equivelent to the local test image
    assert response.data == source.read_bytes()


def test_get_image_nonexistent(client: FlaskClient):
    response = client.get("/999")

    assert response.status_code == 404
    assert response.json is not None
    assert response.json["error"] == "Image not found"