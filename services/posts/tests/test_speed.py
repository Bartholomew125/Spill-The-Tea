import time

from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import insert, select
from werkzeug.test import TestResponse
from werkzeug.security import generate_password_hash

from app import Post
from tests.conftest import EMAIL, PASSWORD

PASSWORD_HASH = generate_password_hash(PASSWORD)

def _time_get_response_seconds(client: FlaskClient, url: str) -> tuple[TestResponse, float]:
    t0 = time.time()
    response = client.get(url)
    t1 = time.time()
    return response, t1-t0

def _create_fake_posts(db: SQLAlchemy, n: int):
    posts = []
    for i in range(n):
        post = {}
        post["title"] = f"title{i}"
        post["user_email"] = EMAIL
        post["description"] = "description"
        posts.append(post)
    db.session.execute(
        insert(Post), 
        posts
    )
    db.session.commit()


def test_create_fake_posts(db: SQLAlchemy):
    total = 0
    for n in range(1, 100):
        _create_fake_posts(db, n)
        total += n
        posts = len(db.session.execute(
            select(Post)
        ).all())
        assert posts == total


def test_search_posts_speed(client: FlaskClient, db: SQLAlchemy):
    _create_fake_posts(db, 10000)
    times = []
    for _ in range(100):
        response, t = _time_get_response_seconds(client, "/")
        assert response.status_code == 200
        assert response.json is not None
        times.append(t)

    print("test_search_posts_speed")

    average = sum(times)/len(times)
    print(f"\tAverage time: {average} s")

    within_5_seconds = [t for t in times if t <= 5]
    print(f"\tWithin 5 seconds: {len(within_5_seconds)}%")

    percentile_95 = sorted(times)[95]
    print(f"\t95% of times are no more than: {percentile_95} s")

    print(f"\tSlowest time: {max(times)} s")
