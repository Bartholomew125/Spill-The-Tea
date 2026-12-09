from flask.testing import FlaskClient
from requests_mock import Mocker
from sqlalchemy import insert, select

from app import UserSeenPost, app, db

def test_feed_new_null_user(client: FlaskClient, mock: Mocker):
    # Arrange
    user = "null"
    mock.get(
        f"https://posts?page=1&per_page=1", 
        status_code=200,
        json=[{"id": 1}]
    )
    # Act
    response = client.get(f"/feed/{user}")
    # Aftermath
    with app.app_context():
        seen_ids = db.session.execute(
            select(UserSeenPost.post_id)
            .where(UserSeenPost.user_email == user)
        ).scalars().all()
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"id": 1}
    assert seen_ids == []


def test_feed_revisiting_user(client: FlaskClient, mock: Mocker):
    # Arrange
    user = "test@test.com"
    with app.app_context():
        db.session.execute(
            insert(UserSeenPost)
            .values({
                "user_email": user,
                "post_id": 1
            })
        )
        db.session.commit()
    mock.get(
        f"https://posts?page=1&per_page=1&filter=id not in (1,)", 
        status_code=200,
        json=[{"id": 2,}]
    )
    # Act
    response = client.get(f"/feed/{user}")
    # Aftermath
    with app.app_context():
        seen_ids = db.session.execute(
            select(UserSeenPost.post_id)
            .where(UserSeenPost.user_email == user)
        ).scalars().all()
    # Assert
    assert response.status_code == 200
    assert response.json is not None
    assert response.json[0] == {"id": 2}
    assert seen_ids == [1, 2]
