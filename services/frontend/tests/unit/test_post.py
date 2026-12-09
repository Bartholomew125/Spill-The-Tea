from flask.testing import FlaskClient


def test_create_post_user_get(logged_in_client: FlaskClient):
    response = logged_in_client.get("/post")
    assert response.status_code == 200
    assert b'Create post' in response.data


def test_create_post_visitor_get(client: FlaskClient):
    response = client.get("/post", follow_redirects=True)
    print(response.data)
    assert response.status_code == 200
    assert response.request.path == "/login"
    assert response.history[0].status_code == 302
    assert b'Create post' not in response.data
    assert b'Login' in response.data
