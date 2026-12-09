from flask import session
from flask.testing import FlaskClient
import requests
from requests_mock import Mocker
from sqlalchemy import select
from werkzeug.security import check_password_hash
from werkzeug.wrappers import response

from app import app
from tests.conftest import EMAIL, PASSWORD, logged_in_client

# def test_login_get(client: FlaskClient):
#     response = client.get("/login")
#     assert response.status_code == 200
#     assert b"Login" in response.data
#
# def test_login_post(client: FlaskClient):
#     # Needed to keep the context of the client when using the session coockie
#     # store
#     with client:
#         response = client.post("/login", data={
#             "email": EMAIL,
#             "password": PASSWORD,
#             "remember_me": True
#         }, follow_redirects=True)
#         assert len(response.history) == 1
#         assert response.request.path == "/"
#         assert response.status_code == 200
#         assert response.history[0].request.path == "/login"
#         assert response.history[0].request.method == "POST"
#         assert response.history[0].status_code == 302
#         assert session["user_email"] == EMAIL 
#
# def test_create_post_get(logged_in_client: FlaskClient):
#     response = logged_in_client.get("/post")
#     assert response.status_code == 200
#     assert b"Create Post" in response.data
#
# def test_create_post_post(logged_in_client: FlaskClient):
#     title = "Earl Grey"
#     image = "test.jpg"
#     description = "Very good tea"
#     # https://werkzeug.palletsprojects.com/en/stable/test/
#     response = logged_in_client.post("/post", data={
#         "title": title,
#         "images": [image],
#         "description": description,
#         "images": [(open(f"tests/{image}", "rb"), image)]
#     }, follow_redirects=True)
#     assert len(response.history) == 1
#     assert response.request.path == "/post/1"
#     assert response.status_code == 200
#     assert response.history[0].request.path == "/post"
#     assert response.history[0].request.method == "POST"
#     assert response.history[0].status_code == 302
#     with app.app_context():
#         post = db.session.execute(
#             select(Post)
#             .where(Post.user_email == EMAIL)
#         ).scalar_one_or_none()
#     assert post is not None
#     assert post.user_email == EMAIL
#     assert post.description == description
#     assert post.id == 1
#     with app.app_context():
#         post_images = db.session.execute(
#             select(PostImage)
#             .where(PostImage.post_id == 1)
#         ).scalars().all()
#     assert len(post_images) == 1
#     post_image = post_images[0]
#     assert post_image.id == 1
#     assert post_image.image_path == f"{EMAIL}/1/1"
