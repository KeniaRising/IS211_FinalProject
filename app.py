from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from pathlib import Path
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "blog.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    with open(BASE_DIR / "schema.sql", encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = get_db_connection()

    posts = conn.execute(
        "SELECT * FROM posts ORDER BY published_date DESC, id DESC"
    ).fetchall()

    conn.close()

    return render_template("index.html", posts=posts)

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "kenia123":
            session["logged_in"] = True
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password."

    return render_template("login.html", error=error) 
@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()

    posts = conn.execute(
        "SELECT * FROM posts ORDER BY published_date DESC, id DESC"
    ).fetchall()

    conn.close()

    return render_template("dashboard.html", posts=posts)
@app.route("/add_post", methods=["GET", "POST"])
def add_post():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        content = request.form["content"].strip()

        if not title or not author or not content:
            return "All fields are required.", 400

        conn = get_db_connection()

        conn.execute(
            "INSERT INTO posts (title, author, content) VALUES (?, ?, ?)",
            (title, author, content)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    return render_template("add_post.html")
@app.route("/edit_post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()

    post = conn.execute(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,)
    ).fetchone()

    if post is None:
        conn.close()
        return "Post not found.", 404

    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        content = request.form["content"].strip()

        if not title or not author or not content:
            conn.close()
            return "All fields are required.", 400

        conn.execute(
            "UPDATE posts SET title = ?, author = ?, content = ? WHERE id = ?",
            (title, author, content, post_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("dashboard"))

    conn.close()
    return render_template("edit_post.html", post=post)


@app.route("/delete_post/<int:post_id>", methods=["POST"])
def delete_post(post_id):
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM posts WHERE id = ?",
        (post_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run()