from flask.testing import FlaskClient
from flask_sqlalchemy import SQLAlchemy
from requests_mock import Mocker
from sqlalchemy import insert, select

from app import UserSeenPost

def test_feed_new_null_user(db: SQLAlchemy, client: FlaskClient, mock: Mocker):
    # Arrange
    user = "null"
    mock.get(
        f"http://posts:5000?page=1&per_page=1", 
        status_code=200,
        json=[{"id": 1}]
    )
    # Act
    response = client.get(f"/feed/{user}")
    # Aftermath
    seen_ids = db.session.execute(
        select(UserSeenPost.post_id)
        .where(UserSeenPost.user_email == user)
    ).scalars().all()
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"id": 1}
    assert seen_ids == []


def test_feed_revisiting_user(db: SQLAlchemy, client: FlaskClient, mock: Mocker):
    # Arrange
    user = "test@test.com"
    db.session.execute(
        insert(UserSeenPost)
        .values({
            "user_email": user,
            "post_id": 1
        })
    )
    db.session.commit()
    mock.get(
        f"http://posts:5000?page=1&per_page=1&filter=id not in (1,)", 
        status_code=200,
        json=[{"id": 2,}]
    )
    # Act
    response = client.get(f"/feed/{user}")
    # Aftermath
    seen_ids = db.session.execute(
        select(UserSeenPost.post_id)
        .where(UserSeenPost.user_email == user)
    ).scalars().all()
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"id": 2}
    assert seen_ids == [1, 2]
