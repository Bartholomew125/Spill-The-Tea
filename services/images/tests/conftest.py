import pytest
from pathlib import Path
from flask import Flask
from app import app as APP, db as DB


TEST_IMAGES = Path(__file__).parent / "test_images"
TEST_IMAGE_1 = TEST_IMAGES / "test1.png"
TEST_IMAGE_2 = TEST_IMAGES / "test2.png"

EMAIL = "test@gmail.com"
POST_ID = 1
IMAGE_PATH_1 = "test@gmail.com/1/1"
IMAGE_PATH_2 = "test@gmail.com/1/2"


@pytest.fixture
def app(tmp_path):
    APP.config.update({
        "TESTING": True,
        "IMAGES_FOLDER": str(tmp_path)
    })

    yield APP


@pytest.fixture
def client(app: Flask):
    return app.test_client()


@pytest.fixture
def runner(app: Flask):
    return app.test_cli_runner()


# Create a fresh database before each test and
# remove it afterwards.
@pytest.fixture(autouse=True)
def db(app: Flask):
    with app.app_context():
        DB.create_all()
        yield DB
        DB.session.remove()
        DB.drop_all()
