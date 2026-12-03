from functools import wraps
import os
from typing import Literal

from flask import Flask, redirect ,render_template, request, session
from sqlalchemy import CheckConstraint, ForeignKey, PrimaryKeyConstraint, String, insert, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy
from app.forms import RegisterForm, LoginForm, SearchForm, PostForm, DeleteAccForm, LogOutForm, LoadFeedForm, ProfileForm

from werkzeug.security import generate_password_hash, check_password_hash


class Base(DeclarativeBase): ...


app = Flask(__name__)

# Encryption
# app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

app.config["SECRET_KEY"] = "Super Secret"

# Session cookie parameters
# app.config['SESSION_COOKIE_SECURE'] = True
# app.config['SESSION_COOKIE_HTTPONLY'] = True
# app.config['SESSION_COOKIE_SAMESITE'] = 'Strict' # CSRF mitigation

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")

db = SQLAlchemy(app, model_class=Base)


class User(db.Model):
    __tablename__ = "users"

    id:            Mapped[int] = mapped_column(primary_key=True)
    username:      Mapped[str] = mapped_column(String(32), unique=True)
    password_hash: Mapped[str] = mapped_column(String(128)) # Depends on hashing algorithm.
    display_name:  Mapped[str] = mapped_column(String(32))
    biography:     Mapped[str] = mapped_column(String(1024))


class UserFollows(db.Model):
    __tablename__ = "user_follows"
    __table_args__ = (
        CheckConstraint("following_user <> follower_user"),
        PrimaryKeyConstraint("following_user", "follower_user")
    )

    following_user: Mapped[int] = mapped_column(ForeignKey(User.id))
    follower_user:  Mapped[int] = mapped_column(ForeignKey(User.id))


class Post(db.Model):
    __tablename__ = "posts"

    id:          Mapped[int] = mapped_column(primary_key=True)
    user_id:     Mapped[int] = mapped_column(ForeignKey(User.id))
    title:       Mapped[str] = mapped_column(String(32))
    description: Mapped[str] = mapped_column(String(1024))
    upvotes:     Mapped[int] = mapped_column(default=0)
    downvotes:   Mapped[int] = mapped_column(default=0)


class PostImage(db.Model):
    __tablename__ = "post_images"

    id:        Mapped[int] = mapped_column(primary_key=True)
    post_id:   Mapped[int] = mapped_column(ForeignKey(Post.id))
    image_path: Mapped[str] = mapped_column(String(255))


class Comment(db.Model):
    __tablename__ = "comments"

    id:      Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id))
    post_id: Mapped[int] = mapped_column(ForeignKey(Post.id))
    text:    Mapped[str] = mapped_column(String(128))


class Collection(db.Model):
    __tablename__ = "collections"

    id:      Mapped[int] = mapped_column(primary_key=True)
    title:   Mapped[str] = mapped_column(String(32), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id))


class CollectionPost(db.Model):
    __tablename__ = "collection_posts"
    __table_args__ = (
        PrimaryKeyConstraint("collection_id", "post_id"),
    )

    collection_id: Mapped[int] = mapped_column(ForeignKey(Collection.id))
    post_id:       Mapped[int] = mapped_column(ForeignKey(Post.id))


with app.app_context():
    db.create_all()


# https://stackoverflow.com/questions/35307676/check-login-status-flask
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if session.get("user_id") is not None:
            return f(*args, **kwargs)
        else:
            return redirect("/login")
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
    The search matches patterns appearing anywhere in the username or title,
    depending on the selected search type and is performing using a query on
    the corresponding table.
    """
    form = SearchForm(request.form)
    res = []
    if request.method == "POST" and form.validate():
        selected_type: Literal["users", "posts"] = form.type_select.data
        query = form.search_bar.data
        assert query is not None

        match selected_type:
            case "posts":
                rows = db.session.execute(
                    select(Post).where(Post.title.like(f"%{query}%"))
                ).all()
                res = [row[0].title for row in rows]
            case "users":
                rows = db.session.execute(
                    select(User).where(User.display_name.like(f"%{query}%"))
                ).all()
                res = [row[0].display_name for row in rows]
            case _:
                return {"error": "Unknown search type selected"}, 400

    return render_template("search.html", form=form, res=res)


@app.route("/feed", methods=["GET", "POST"])
def feed():
    """
    Loads and displays randomly selected posts. Previously loaded posts are
    tracked by storing their IDs in the user's session, allowing them to
    remain available when loading additional posts. Initially no posts are
    displayed.
    """
    form = LoadFeedForm()
    n = 5

    # Cookie used to track what posts have previously been displayed
    if "post_ids" not in session:
        session["post_ids"] = []

    if request.method == "POST" and form.validate():
        new_posts = db.session.execute(
            # Randomly sort the posts and then pick from top
            select(Post).order_by(func.random()).limit(n)
        ).scalars().all()

        # Its not possible to save the posts themselves
        # Neither efficient
        session["post_ids"].extend([post.id for post in new_posts])

    posts = db.session.execute(
        select(Post, User.display_name).where(Post.id.in_(session["post_ids"]))
        .join(User, User.id == Post.user_id)
    ).tuples().all()

    return render_template("feed.html", form=form, posts=posts)


@app.route("/post", methods=["GET", "POST"])
@login_required
def create_post():
    """
    Allows authenticated users to create posts with multiple images. Post information
    and image paths are stored in the database, while the actual image files
    are saved locally.
    """
    user_id: int = session["user_id"]
    
    form = PostForm(request.form, request.files)
    title = "Create post"
    errors = []
    supported_formats = ["jpg", "jpeg", "png", "webp"]

    if request.method == "POST" and form.validate():
        post_title = form.title.data
        post_description = form.description.data
        images = request.files.getlist(form.images.name)

        # The form already enforced this
        # The assertions are just for pylance
        assert post_title is not None
        assert post_description is not None

        for image in images:
            name = image.filename
            assert name is not None
            if name.split(".")[-1].lower() not in supported_formats:
                errors.append(f"Unsupported image format: {name}")

        if not errors:
            new_post = Post()
            new_post.user_id = user_id
            new_post.title = post_title
            new_post.description = post_description

            db.session.add(new_post)
            db.session.flush()

            # All images are currently saved locally in the following directory
            os.makedirs(f"{app.static_folder}/post_images", exist_ok=True)

            for image in images:
                save_path = f"post_images/{image.filename}"
                image.save(f"{app.static_folder}/{save_path}")

                new_image = PostImage()
                new_image.post_id = new_post.id
                new_image.image_path = save_path

                db.session.add(new_image)

            db.session.commit()
            return redirect(f"/post/{new_post.id}")

    return render_template("create_post.html", form=form, title=title, errors=errors)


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

        # The assertion ensures pylance
        assert password is not None
        password_hash = generate_password_hash(password)

        row = db.session.execute(
            select(User).where(User.username == email)
        ).one_or_none()

        if row is None:
            row = db.session.execute(
                insert(User).values({
                    "username": email,
                    "password_hash": password_hash,
                    "display_name": f"Distinguished Tea Enjoyer",
                    "biography": ""
                })
            )
            db.session.commit()

            return redirect("/login")

        else:
            errors.append("User already exists")

    return render_template("register.html", form=form, title=title, errors=errors)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Allows users to log in using their email and password. The corresponding
    account is retrieved using the email, and the entered password is run
    against the stored password hash.
    """
    form = LoginForm(request.form)
    title = "Login"
    errors = []

    if request.method == "POST" and form.validate():
        email = form.email.data
        entered_password = form.password.data
        assert entered_password is not None

        user = db.session.execute(
            select(User).where(User.username == email)
        ).scalar_one_or_none()

        if user and check_password_hash(user.password_hash, entered_password):
            session.clear()
            # User id is preferred over username (email)
            # Since the id is fixed but username might change over time
            session["user_id"] = user.id
            # TODO: If remember_me was set, then maybe add permanant or longer session

            #TODO: Redirect to e.g. home page on successful login
            return redirect("/")
            
        else:
            errors.append("Invalid email or password")

    return render_template("login.html", form=form, title=title, errors=errors)


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    title = "Profile"
    form = ProfileForm()
    errors = []
    user_id = session["user_id"]

    user = db.session.execute(
        select(User).where(User.id == user_id)
    ).scalar_one()

    if request.method == "POST" and form.validate():
        new_display_name = form.display_name.data
        assert new_display_name is not None

        new_biography = form.biography.data
        assert new_biography is not None

        user.display_name = new_display_name
        user.biography = new_biography

        db.session.commit()
        return redirect("/profile")

    return render_template(
        "profile.html",
        title=title,
        form=form,
        curr_display_name=user.display_name,
        curr_biography=user.biography,
        errors=errors,
    )

@app.route("/post/<id>")
def post(id: int):
    """
    Retrieves and displays a specific post along with its creator's information.
    Returns an error if the requested post does not exist.
    """
    post = db.session.get(Post, id)
    if not post:
        return {"error": "Post not found"}, 404
    user = db.session.get(User, post.user_id)
    creator = user.display_name if user else "Unknown User"
    return render_template("post.html", post=post, creator=creator)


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
    user_id = session.get("user_id")

    form = DeleteAccForm(request.form)
    title = "Delete account"
    errors = []

    if request.method == "POST" and form.validate():
        entered_password = form.password.data
        assert entered_password is not None

        user = db.session.execute(
            select(User).where(User.id == user_id)
        ).scalar_one_or_none()

        if user and check_password_hash(user.password_hash, entered_password):
            db.session.delete(user)
            db.session.commit()
            session.clear()

            return redirect("/login")
        else:
            errors.append("Incorrect password")

    return render_template("delete_account.html", form=form, title=title, errors=errors)
