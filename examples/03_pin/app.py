"""Pico｜ローカルで短文を投稿して、保存の流れを学ぶ教材。"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import secrets

from flask import Flask, redirect, render_template, request, url_for
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config.update(
    SECRET_KEY=secrets.token_hex(32),
    SQLALCHEMY_DATABASE_URI="sqlite:///pico.sqlite",
)
db = SQLAlchemy(app)
migrate = Migrate(app, db)
csrf = CSRFProtect(app)


def jst_now():
    return datetime.now(timezone(timedelta(hours=9))).replace(tzinfo=None)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.String(140), nullable=False)
    created_at = db.Column(db.DateTime, default=jst_now, nullable=False)
    # A ここに列を追加
    liked = db.Column(db.Boolean, nullable=True)
    pinned = db.Column(db.Boolean, nullable=True)


def timeline(error=None, draft=""):
    # 固定したものを先に表示し、各グループ内では新しい順
    query = db.select(Post).order_by(
        Post.pinned.is_(True).desc(), Post.id.desc()
    )
    posts = db.session.scalars(query).all()
    return render_template("feed.html", posts=posts, error=error, draft=draft)


@app.get("/")
def home():
    return timeline()


@app.post("/posts")
def create():
    body = request.form.get("body", "").strip()
    if not 1 <= len(body) <= 140:
        return timeline("1〜140文字の範囲で入力してください。", body), 400
    post = Post(body=body)
    db.session.add(post)
    db.session.commit()
    return redirect(url_for("home"))


@app.route("/posts/<int:post_id>/edit", methods=["GET", "POST"])
def edit(post_id):
    post = db.get_or_404(Post, post_id)
    if request.method == "GET":
        return render_template("edit.html", post=post, draft=post.body)
    body = request.form.get("body", "").strip()
    if not 1 <= len(body) <= 140:
        return render_template("edit.html", post=post, draft=body,
                               error="1〜140文字の範囲で入力してください。"), 400
    post.body = body
    db.session.commit()
    return redirect(url_for("home"))


@app.post("/posts/<int:post_id>/delete")
def delete(post_id):
    post = db.get_or_404(Post, post_id)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("home"))


@app.cli.command("where-db")
def where_db():
    """使用中のデータベースのパスを表示します。"""
    print(Path(db.engine.url.database))


# B ここに処理を追加
@app.post("/posts/<int:post_id>/pin")
def pin(post_id):
    post = db.get_or_404(Post, post_id)
    post.pinned = not post.pinned
    db.session.commit()
    return redirect(url_for("home"))



@app.post("/posts/<int:post_id>/like")
def like(post_id):
    post = db.get_or_404(Post, post_id)
    post.liked = not post.liked
    db.session.commit()
    return redirect(url_for("home"))
