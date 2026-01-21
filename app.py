from flask import Flask, render_template, redirect, url_for, request
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import plotly.express as px

from utils.data_cleaning import load_clean_data
from utils.sentiment import sentiment_summary

# --------------------------------------------------
# App Config
# --------------------------------------------------
app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecretkey"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///auth.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --------------------------------------------------
# Login Manager
# --------------------------------------------------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# --------------------------------------------------
# User Model
# --------------------------------------------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --------------------------------------------------
# Create Database
# --------------------------------------------------
with app.app_context():
    db.create_all()

# --------------------------------------------------
# AUTH ROUTES
# --------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(
            username=request.form["username"]
        ).first()

        if user and check_password_hash(
            user.password,
            request.form["password"]
        ):
            login_user(user)
            return redirect(url_for("dashboard"))

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        hashed_pw = generate_password_hash(
            request.form["password"]
        )

        new_user = User(
            username=request.form["username"],
            password=hashed_pw
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

# --------------------------------------------------
# DASHBOARD ROUTES
# --------------------------------------------------
@app.route("/")
@login_required
def dashboard():
    df = load_clean_data()

    # KPI Metrics
    total_apps = len(df)
    avg_rating = round(df["Rating"].mean(), 2)
    free_apps = df[df["Type"] == "Free"].shape[0]
    paid_apps = df[df["Type"] == "Paid"].shape[0]

    # Charts
    category_fig = px.bar(
        df.groupby("Category").size().reset_index(name="Count"),
        x="Category",
        y="Count",
        title=""
    )

    rating_fig = px.histogram(
        df,
        x="Rating",
        nbins=20,
        title=""
    )

    return render_template(
        "index.html",
        total_apps=total_apps,
        avg_rating=avg_rating,
        free_apps=free_apps,
        paid_apps=paid_apps,
        category_chart=category_fig.to_html(full_html=False),
        rating_chart=rating_fig.to_html(full_html=False)
    )

@app.route("/sentiment")
@login_required
def sentiment():
    return render_template(
        "sentiment.html",
        sentiment=sentiment_summary()
    )

@app.route("/insights")
@login_required
def insights():
    return render_template("insights.html")

# --------------------------------------------------
# Run App
# --------------------------------------------------
if __name__ == "__main__":
    app.run()

