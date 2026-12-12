import time

from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import insert, select
from werkzeug.test import TestResponse
from werkzeug.security import generate_password_hash
from faker import Faker

from app import User
from tests.conftest import PASSWORD


PASSWORD_HASH = generate_password_hash(PASSWORD)
DISPLAY_NAME  = "Distinguished Tea Enjoyer"
BIOGRAPHY     = "I really like tea, it tastes so good, yummy yummy"

def _time_get_response_seconds(client: FlaskClient, url: str) -> tuple[TestResponse, float]:
    t0 = time.time()
    response = client.get(url)
    t1 = time.time()
    return response, t1-t0

def _create_fake_users(db: SQLAlchemy, n: int, prefix: str = ""):
    users = []
    for i in range(n):
        user = {}
        user["email"] = f"{prefix}user{i}@test.com"
        user["password_hash"] = PASSWORD_HASH
        user["display_name"] = DISPLAY_NAME
        user["biography"] = BIOGRAPHY
        users.append(user)
    db.session.execute(
        insert(User), 
        users
    )
    db.session.commit()


def test_create_fake_users(db: SQLAlchemy):
    total = 0
    for n in range(1, 100):
        _create_fake_users(db, n, prefix=str(n))
        total += n
        users = len(db.session.execute(
            select(User)
        ).all())
        assert users == total


def test_search_users_speed(client: FlaskClient, db: SQLAlchemy):
    _create_fake_users(db, 10000)
    times = []
    for _ in range(100):
        response, t = _time_get_response_seconds(client, "/")
        assert response.status_code == 200
        assert response.json is not None
        times.append(t)

    print("test_search_users_speed")

    average = sum(times)/len(times)
    print(f"\tAverage time: {average} s")

    within_5_seconds = [t for t in times if t <= 5]
    print(f"\tWithin 5 seconds: {len(within_5_seconds)}%")

    percentile_95 = sorted(times)[95]
    print(f"\t95% of times are no more than: {percentile_95} s")

    print(f"\tSlowest time: {max(times)} s")
