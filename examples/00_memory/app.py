"""起動ごとにリストが空になる実験用アプリ。"""
from datetime import datetime, timedelta, timezone
import secrets
from flask import Flask, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config["SECRET_KEY"] = secrets.token_hex(32)
csrf = CSRFProtect(app)
posts = []


@app.get("/")
def home():
    return render_template("feed.html", posts=posts, memory=True)


@app.post("/posts")
def create():
    body = request.form.get("body", "").strip()
    if not 1 <= len(body) <= 140:
        return render_template("feed.html", posts=posts, memory=True,
                               error="1〜140文字の範囲で入力してください。", draft=body), 400
    now = datetime.now(timezone(timedelta(hours=9)))
    posts.insert(0, {"body": body, "created_at": now})
    return redirect(url_for("home"))
