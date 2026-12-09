from flask.testing import FlaskClient


def test_index_get(client: FlaskClient):
    response = client.get("/")

    assert response.status_code == 200
    assert b"<h1> Welcome to Spill The Tea! </h1>" in response.data
