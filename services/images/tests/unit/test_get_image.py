from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy

from app import PostImage


from pathlib import Path
import shutil

TEST_IMAGES = Path(__file__).parent / "test_images"


def test_get_image_valid(db: SQLAlchemy, client: FlaskClient, tmp_path):
    image_path = "test@gmail.com/1/1"

    image = PostImage()
    image.post_id = 1
    image.image_path = image_path

    db.session.add(image)
    db.session.commit()

    source = TEST_IMAGES / "test1.png"    
    destination = tmp_path / image_path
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