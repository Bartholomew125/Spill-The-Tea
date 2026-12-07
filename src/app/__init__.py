from functools import wraps
import os
from typing import Literal
from datetime import timedelta

from flask import Flask, redirect ,render_template, request, send_from_directory, session, url_for
from sqlalchemy import CheckConstraint, ForeignKey, PrimaryKeyConstraint, String, insert, select, func, update
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_sqlalchemy import SQLAlchemy
from werkzeug.datastructures import CombinedMultiDict
from app.forms import RegisterForm, LoginForm, SearchForm, PostForm, DeleteAccForm, LogOutForm, LoadFeedForm, UpvoteForm

from werkzeug.security import generate_password_hash, check_password_hash


class Base(DeclarativeBase): ...


app = Flask(__name__)

# Encryption
# app.config["SECRET_KEY"] = os.environ["FLASK_SECRET_KEY"]

app.config["SECRET_KEY"] = "Super Secret"

# Session cookie parameters and security
# The first 3 are from slides
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict' # CSRF mitigation
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["IMAGES_FOLDER"] = os.getenv("DATA_URL") + "/post_images"

# All images are currently saved locally in the following directory
os.makedirs(app.config["IMAGES_FOLDER"], exist_ok=True)

db = SQLAlchemy(app, model_class=Base)


class User(db.Model):
    __tablename__ = "users"

    email:         Mapped[str] = mapped_column(String(32), primary_key=True)
    password_hash: Mapped[str] = mapped_column(String(128)) # Depends on hashing algorithm.
    display_name:  Mapped[str] = mapped_column(String(32))
    biography:     Mapped[str] = mapped_column(String(1024))


class UserFollows(db.Model):
    __tablename__ = "user_follows"
    __table_args__ = (
        CheckConstraint("following_user <> follower_user"),
        PrimaryKeyConstraint("following_user", "follower_user")
    )

    following_user: Mapped[str] = mapped_column(ForeignKey(User.email))
    follower_user:  Mapped[str] = mapped_column(ForeignKey(User.email))


class Post(db.Model):
    __tablename__ = "posts"

    id:          Mapped[int] = mapped_column(primary_key=True)
    user_email:     Mapped[str] = mapped_column(ForeignKey(User.email))
    title:       Mapped[str] = mapped_column(String(32))
    description: Mapped[str] = mapped_column(String(1024))
    upvotes:     Mapped[int] = mapped_column(default=0)
    downvotes:   Mapped[int] = mapped_column(default=0)


class UserUpvotes(db.Model):
    __tablename__ = "user_votes"
    __table_args__ = (
        PrimaryKeyConstraint("user_email", "post_id"),
    )

    user_email: Mapped[str] = mapped_column(ForeignKey(User.email))
    post_id:    Mapped[int] = mapped_column(ForeignKey(Post.id))


class PostImage(db.Model):
    __tablename__ = "post_images"

    id:        Mapped[int] = mapped_column(primary_key=True)
    post_id:   Mapped[int] = mapped_column(ForeignKey(Post.id))
    image_path:Mapped[str] = mapped_column(String(255))


class Comment(db.Model):
    __tablename__ = "comments"

    id:      Mapped[int] = mapped_column(primary_key=True)
    user_email: Mapped[str] = mapped_column(ForeignKey(User.email))
    post_id: Mapped[int] = mapped_column(ForeignKey(Post.id))
    text:    Mapped[str] = mapped_column(String(128))


class Collection(db.Model):
    __tablename__ = "collections"

    id:      Mapped[int] = mapped_column(primary_key=True)
    title:   Mapped[str] = mapped_column(String(32), nullable=False)
    user_email: Mapped[str] = mapped_column(ForeignKey(User.email))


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
        user_email = session.get("user_email")

        if user_email is None:
            return redirect("/login")

        user = db.session.execute(
            select(User).where(User.email == user_email)
        ).scalar_one_or_none()

        if user is None:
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
    res = []
    search_users: bool = False
    if request.method == "POST" and form.validate():
        selected_type: Literal["users", "posts"] = form.type_select.data
        query = form.search_bar.data
        assert query is not None

        match selected_type:
            case "posts":
                first_image = (
                    select(PostImage.image_path)
                    .where(PostImage.post_id == Post.id)
                    .order_by(PostImage.id)
                    .limit(1)
                    .scalar_subquery()
                )

                res = db.session.execute(
                    select(first_image, Post.title, User.display_name, Post.description)
                    .where(
                        Post.title.like(f"%{query}%")
                        | Post.description.like(f"%{query}%")
                        | User.display_name.like(f"%{query}%")
                    )
                    .join(User, User.email == Post.user_email)
                ).tuples().all()

                res = list(map(
                    lambda x: (url_for("image", image_path=x[0]), x[1], x[2], x[3]),
                    res
                ))

            case "users":
                search_users = True
                res = db.session.execute(
                    select(User.display_name, User.biography)
                    .where(
                        User.display_name.like(f"%{query}%")
                        | User.biography.like(f"%{query}%")
                    )
                ).tuples().all()

            case _:
                return {"error": "Unknown search type selected"}, 400

    return render_template("search.html", form=form, res=res, search_users=search_users)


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
        post_ids = db.session.execute(
            # Randomly sort the posts and then pick from top
            select(Post.id).order_by(func.random()).limit(n)
        ).scalars().all()

        # Its not possible to save the posts themselves
        # Nor is it efficient
        session["post_ids"].extend(post_ids)

    # https://docs.sqlalchemy.org/en/21/tutorial/data_select.html#scalar-and-correlated-subqueries
    first_image = (
        select(PostImage.image_path)
        .where(PostImage.post_id == Post.id)
        .order_by(PostImage.id)
        .limit(1)
        .scalar_subquery()
    )

    posts = db.session.execute(
        select(Post, User.display_name, first_image.label("image_path"))
        .join(User, User.email == Post.user_email)
        .where(Post.id.in_(session["post_ids"]))
    ).tuples().all()

    posts = [
        (p, dn, url_for("image", image_path=image_path))
        for p, dn, image_path in posts
    ]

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
        assert len(images)

        for image in images:
            name = image.filename
            assert name is not None
            if name.split(".")[-1].lower() not in supported_formats:
                errors.append(f"Unsupported image format: {name}")

        if not errors:
            new_post = Post()
            new_post.user_email = user_email
            new_post.title = post_title
            new_post.description = post_description

            db.session.add(new_post)
            db.session.flush()


            for i, image in enumerate(images):
                assert image.filename is not None
                image_path = f"{user_email}/{new_post.id}/{i}"
                absolute_path = str(app.config["IMAGES_FOLDER"]) + "/" + image_path
                directory = os.path.dirname(absolute_path)
                os.makedirs(directory, exist_ok=True)
                image.save(absolute_path)

                new_image = PostImage()
                new_image.post_id = new_post.id
                new_image.image_path = image_path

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
            select(User).where(User.email == email)
        ).one_or_none()

        if row is None:
            row = db.session.execute(
                insert(User).values({
                    "email": email,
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
            select(User).where(User.email == email)
        ).scalar_one_or_none()

        if user and check_password_hash(user.password_hash, entered_password):
            session.clear()
            session["user_email"] = user.email

            if form.remember_me.data:
                session.permanent = True

            return redirect("/")
            
        else:
            errors.append("Invalid email or password")

    return render_template("login.html", form=form, title=title, errors=errors)


@app.route("/api/images/<path:image_path>")
def image(image_path):
    return send_from_directory(app.config["IMAGES_FOLDER"]+"/", image_path)


@app.route("/post/<id>")
def post(id: int):
    """
    Retrieves and displays a specific post along with its creator's information.
    Returns an error if the requested post does not exist.
    """
    post = db.session.get(Post, id)
    if not post:
        return {"error": "Post not found"}, 404
    user = db.session.get(User, post.user_email)
    creator = user.display_name if user else "Unknown User"
    images = db.session.execute(
        select(PostImage.image_path)
        .join(Post, Post.id == PostImage.post_id)
        .where(Post.id == post.id)
    ).scalars().all()

    images = [
        url_for("image", image_path=image_path)
        for image_path in images
    ]

    form = UpvoteForm()

    return render_template("post.html", post=post, creator=creator, images=images, form=form)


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
    user_email = session.get("user_email")

    form = DeleteAccForm(request.form)
    title = "Delete account"
    errors = []

    if request.method == "POST" and form.validate():
        entered_password = form.password.data
        assert entered_password is not None

        user = db.session.execute(
            select(User).where(User.email == user_email)
        ).scalar_one_or_none()

        if user and check_password_hash(user.password_hash, entered_password):
            db.session.delete(user)
            db.session.commit()
            session.clear()

            return redirect("/login")
        else:
            errors.append("Incorrect password")

    return render_template("delete_account.html", form=form, title=title, errors=errors)

@app.route("/post/<post_id>/upvote", methods=["POST"])
@login_required
def upvote(post_id):
    user_email = session.get("user_email")

    existing_vote = db.session.execute(
        select(UserUpvotes)
        .where(UserUpvotes.post_id == post_id)
        .where(UserUpvotes.user_email == user_email)
    ).scalar_one_or_none()

    if not existing_vote:
        db.session.execute(
            update(Post)
            .where(Post.id == post_id)
            .values(upvotes=Post.upvotes + 1)
        )
        db.session.execute(
            insert(UserUpvotes)
            .values(user_email=user_email, post_id=post_id)
        )
        db.session.commit()

    return redirect(f"/post/{post_id}?has_voted=1")
