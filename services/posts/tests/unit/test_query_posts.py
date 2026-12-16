from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy

from app import Post

def _setup_fake_posts(db: SQLAlchemy):
    for i in range(1, 101):
        post = Post()
        post.user_email = f"user{i}@gmail.com"
        post.title = f"title{i}"
        post.description =  f"description{i}"
        db.session.add(post)
    db.session.commit()

def test_empty(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json is not None
    assert len(response.json) == 100
    assert response.json[50] == {
        "id": 51,
        "user_email": "user51@gmail.com",
        "title": "title51",
        "description": "description51",
        "upvotes": 0,
        "downvotes": 0
    }

def test_like(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    response = client.get("/?like=5")

    assert response.status_code == 200
    assert response.json is not None
    # 5, 15, 25, 35, 45, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 65, 75, 85, 95
    assert len(response.json) == 19
    assert response.json[3] == {
        "id": 35,
        "user_email": "user35@gmail.com",
        "title": "title35",
        "description": "description35",
        "upvotes": 0,
        "downvotes": 0
    }

def test_not_in(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    response = client.get("/?not_in=1,2,3,4,5,6,7,8,9,10")

    assert response.status_code == 200
    assert response.json is not None
    assert len(response.json) == 90
    assert response.json[0] == {
        "id": 11,
        "user_email": "user11@gmail.com",
        "title": "title11",
        "description": "description11",
        "upvotes": 0,
        "downvotes": 0
    }

def test_per_page(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    response = client.get("/?per_page=17")

    assert response.status_code == 200
    assert response.json is not None
    assert len(response.json) == 17
    assert response.json[-1] == {
        "id": 17,
        "user_email": "user17@gmail.com",
        "title": "title17",
        "description": "description17",
        "upvotes": 0,
        "downvotes": 0
    }

def test_page(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    response = client.get("/?page=1")

    assert response.status_code == 200
    assert response.json is not None
    assert response.json == []

def test_page_and_per_page(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    response = client.get("/?page=1&per_page=12")

    assert response.status_code == 200
    assert response.json is not None
    assert len(response.json) == 12
    assert response.json[-1] == {
        "id": 24,
        "user_email": "user24@gmail.com",
        "title": "title24",
        "description": "description24",
        "upvotes": 0,
        "downvotes": 0
    }

def test_all(db: SQLAlchemy, client: FlaskClient):
    _setup_fake_posts(db)

    # page0 = 27, 37, 47, 57, 67
    # page1 = 70, 71, 72, 73, 74
    # page2 = 75, 76, 77, 78, 79
    # page3 = 87, 97
    response = client.get("/?page=2&per_page=5&like=7&not_in=7,17")
    
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[1] == {
        "id": 76,
        "user_email": "user76@gmail.com",
        "title": "title76",
        "description": "description76",
        "upvotes": 0,
        "downvotes": 0
    }
