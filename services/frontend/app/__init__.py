from functools import wraps
import os
from typing import Literal
from datetime import timedelta
import requests

from flask import Flask, jsonify, redirect ,render_template, request, send_from_directory, session, url_for
from werkzeug.datastructures import CombinedMultiDict
from app.forms import RegisterForm, LoginForm, SearchForm, PostForm, DeleteAccForm, LogOutForm, LoadFeedForm, UpvoteForm


from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

# Encryption
# app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

app.config["SECRET_KEY"] = "Super Secret"

SECURE_COOKIE = os.getenv("SESSION_COOKIE_SECURE", "true") == "true"

# Session cookie parameters and security
# The first 3 are from slides
app.config['SESSION_COOKIE_SECURE'] = SECURE_COOKIE
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict' # CSRF mitigation
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")


# https://stackoverflow.com/questions/35307676/check-login-status-flask
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        user_email = session.get("user_email")

        if user_email is None:
            return redirect("/login")

        response = requests.get(f"http://users:5000/{user_email}")
        if not response.ok:
            session.clear()
            return redirect("/login")

        return f(*args, **kwargs)

    return wrap


@app.route("/")
def index():
    """
    Renders the homepage.
    """
    return render_template("index.html")


@app.route("/search", methods=["GET", "POST"])
def search():
    """
    Handles searching for users by display name or posts by title.
    The search matches patterns appearing anywhere in the display name or title,
    depending on the selected search type and is performing using a query on
    the corresponding table.
    """
    form = SearchForm(request.form)
    results = []
    search_users: bool = False
    if request.method == "POST" and form.validate():
        selected_type = str(form.type_select.data)
        search_users = selected_type == "users"
        like = form.search_bar.data
        assert like is not None

        response = requests.get(f"http://search:5000/{selected_type}?like={like}")

        if response.status_code == 200:
            results = response.json()
        else:
            return jsonify(response.json()), response.status_code

        if not search_users :
            for post in results:
                post["image_paths"] = get_image_paths(post["id"])

    return render_template("search.html", form=form, results=results, search_users=search_users)


@app.route("/feed", methods=["GET", "POST"])
def feed():
    """
    Loads and displays randomly selected posts. Previously loaded posts are
    tracked by storing their IDs in the user's session, allowing them to
    remain available when loading additional posts. Initially no posts are
    displayed.
    """
    form = LoadFeedForm()
    posts = []

    if request.method == "POST" and form.validate():
        user = session.get("user_email") if session.get("user_email") else "null"
        response = requests.get(f"http://feed:5000/{user}?page=0")

        if not response.ok:
            return jsonify(response.json()), response.status_code
        
        posts = response.json()

        for post in posts:
            post["image_paths"] = get_image_paths(post["id"])

    return render_template("feed.html", form=form, posts=posts)


@app.route("/post", methods=["GET", "POST"])
@login_required
def create_post():
    """
    Allows authenticated users to create posts with multiple images. Post information
    and image paths are stored in the database, while the actual image files
    are saved locally.
    """
    user_email = session["user_email"]
    
    form = PostForm(CombinedMultiDict([request.form, request.files]))
    title = "Create post"

    if request.method == "POST" and form.validate():
        images = request.files.getlist(form.images.name)

        # The form already enforced this
        # The assertions are just for pylance
        assert form.title.data is not None
        assert form.description.data is not None
        assert len(images)

        post_response = requests.post("http://posts:5000/create", json={
            "title": form.title.data,
            "description": form.description.data,
            "user_email" : user_email
        })
        post_id = post_response.json()["id"]
        image_response = requests.post("http://images:5000", data={
            "user_email": user_email,
            "post_id": post_id
        }, files = [
            # This differs from our monolith since the images are local to the
            # service, so send name, data and type
            ("images", (image.filename, image.stream, image.mimetype))
            for image in images
        ])

        return redirect(f"/post/{post_id}")
        

    return render_template("create_post.html", form=form, title=title)


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    Allows visitors to create an account. Initially only an email and password
    are required. Other information such as display name is set to
    default values. The same email is not allowed to be reused.
    """
    form = RegisterForm(request.form)
    title = "Create account"
    errors = []

    if request.method == "POST" and form.validate():
        email = form.email.data
        password = form.password.data

        response = requests.post("http://users:5000", json={
            "email": email,
            "password": password,
        })

        if response.status_code == 201:
            return redirect("/login")

        errors.append(response.json().get("error"))

    return render_template("register.html", form=form, title=title, errors=errors)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Allows users to log in using their email and password. The corresponding
    account is retrieved using the email, and the entered password is run
    against the stored password hash. If the remember me is set a permenant
    cookie with life time = 30 is set.
    """
    form = LoginForm(request.form)
    title = "Login"
    errors = []

    if request.method == "POST" and form.validate():
        email = form.email.data
        password = form.password.data
        assert password is not None

        response = requests.put("http://users:5000", json = {
            "email": email,
            "password": password,
        })

        if response.status_code == 200:
            session.clear()
            session["user_email"] = email

            if form.remember_me.data:
                session.permanent = True

            return redirect("/")

        elif response.status_code == 429:
            errors.append("Too Many Requests")
        
        else:
            errors.append(response.json().get("error"))

    return render_template("login.html", form=form, title=title, errors=errors)


@app.route("/post/<id>")
def get_post(id: int):
    """
    Retrieves and displays a specific post along with its creator's information.
    Returns an error if the requested post does not exist.
    """
    form = UpvoteForm()

    post_response = requests.get(f"http://posts:5000/{id}")
    if not post_response.ok:
        return post_response
    post = post_response.json()
    email = post_response.json()["user_email"]
    
    user_response = requests.get(f"http://users:5000/{email}")
    if user_response.status_code == 404:
        creator = "Unknown User"
    else:
        creator = user_response.json()["display_name"]

    post["creator"] = creator

    voting_response = requests.get(f"http://voting:5000/post/{post['id']}")
    voting = voting_response.json()

    post["upvotes"] = voting["upvotes"]

    images = get_image_paths(post["id"])

    return render_template("post.html", post=post, images=images, form=form)


@app.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    """
    Allows users to logout by clearing their cookie sessions.
    """
    form = LogOutForm()
    title = "Log out"
    errors = []

    if request.method == "POST" and form.validate():
        session.clear()
        return redirect("/")

    return render_template("logout.html", form=form, title=title, errors=errors)


@app.route("/delete_account", methods=["GET", "POST"])
@login_required
def delete_account():
    """
    Deletes the current user's account after verifying their password to
    ensure authenticity. Currently only the account is deleted, meaning that
    posts and comments created using this accound are left untouched.
    """
    email = session.get("user_email")

    form = DeleteAccForm(request.form)
    title = "Delete account"
    errors = []

    if request.method == "POST" and form.validate():
        password = form.password.data
        assert password is not None

        response = requests.delete("http://users:5000", json = {
            "email": email,
            "password": password
        })

        if response.status_code == 200:
            session.clear()
            return redirect("/login")

        data = response.json()
        errors.append(data.get("message", "Something went wrong!"))

    return render_template("delete_account.html", form=form, title=title, errors=errors)

@app.route("/post/<post_id>/upvote", methods=["POST"])
@login_required
def upvote(post_id):
    email = session.get("user_email")

    response = requests.post(f"http://voting:5000/post/{post_id}", json = {
        "user_email": email,
    })

    return redirect(f"/post/{post_id}?has_voted=1")



@app.route("/serve_image/<int:id>")
def serve_image(id):
    """
    Proxy for the images service, such that it is only the frontend that is
    exposed to the client.
    """
    response = requests.get(f"http://images:5000/{id}")
    return response.content, response.status_code


def get_image_paths(post_id: int) -> list[str]:
    """
    Returns the paths to a posts images specified by the id.
    """
    response = requests.get(f"http://images:5000/post/{post_id}")
    image_ids = response.json()
    return [
        url_for("serve_image", id=id)
        for id in image_ids
    ]
