import requests

from utils import IMAGE1, URL, Account, get_unique_name


# def test_journey_make_post():
#     # Start a new session
#     user = requests.Session()
#     EMAIL = get_unique_name()+"@gmail.com"
#     PASSWORD = "012345678910"
#     TITLE = "My Tea"
#     DESCRIPTION = "It is very good, and i made it myself"
#
#     # Visit homepage
#     r = user.get(URL+"/")
#     assert r.status_code == 200
#     assert "Welcome to Spill The Tea" in r.text
#
#     # Visit register
#     r = user.get(URL+"/register")
#     assert r.status_code == 200
#     assert "Create Account" in r.text
#
#     # Create account
#     r = user.post(URL+"/register", data={
#         "email": EMAIL,
#         "password": PASSWORD
#     })
#     assert r.status_code == 200
#     assert "Login" in r.text
#     assert len(r.history) == 1
#     assert r.history[0].status_code == 302
#     assert r.history[0].headers["Location"] == URL+"/login"
#
#     # Visit login
#     r = user.get(URL+"/login")
#     assert r.status_code == 200
#     assert "Login" in r.text
#
#     # Login
#     r = user.post(URL+"/login", data={
#         "email": EMAIL,
#         "password": PASSWORD 
#     })
#     assert r.status_code == 200
#     assert "Welcome to Spill The Tea" in r.text
#     assert len(r.history) == 1
#     assert r.history[0].status_code == 302
#     assert r.history[0].headers["Location"] == URL+"/"
#     assert r.cookies.get("session") is not None
#
#     # Visit Create Post
#     r = user.get(URL+"/post")
#     assert r.status_code == 200
#     assert "Create Post" in r.text
#
#     # Create Post
#     r = user.post(URL+"/post", data={
#         "title": TITLE,
#         "description": DESCRIPTION
#     }, files={
#         "images": (IMAGE1, open(IMAGE1, "rb"), "image/png")
#     })
#     assert r.status_code == 200
#     assert "/post/" in r.url
#     assert TITLE in r.text
#     assert DESCRIPTION in r.text
#     assert len(r.history) == 1
#     assert r.history[0].status_code == 302
#     post_id = int(r.url.removeprefix(URL+"/post/"))
#
#     # Visit Post
#     r = user.get(URL+f"/post/{post_id}")
#     assert r.status_code == 200
#     assert TITLE in r.text
#     assert DESCRIPTION in r.text
#
#     # Upvote Post
#     r = user.post(URL+f"/post/{post_id}/upvote")
#     assert r.status_code == 200
#     assert r.url.endswith(f"/post/{post_id}?has_voted=1")
#     assert ">1<" in r.text
#
#     # Visit Feed
#     r = user.get(URL+"/feed")
#     assert r.status_code == 200
#     assert "Load" in r.text
#
#     # Log out
#     r = user.post(URL+"/logout")
#     assert r.status_code == 200
#     assert "Login" in r.text
#     assert r.cookies.get("session") is None
#
#
