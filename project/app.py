from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify, send_from_directory
)
import sqlite3
import os
import time
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__, static_url_path='/static')
app.secret_key = "supersecretkey"

# -----------------------
# FILE UPLOAD CONFIG
# -----------------------
UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf", "doc", "docx", "txt"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# -----------------------
# DATABASE INITIALISATION
# -----------------------
def init_db():
    if not os.path.exists("tasks.db"):
        conn = sqlite3.connect("tasks.db")
        c = conn.cursor()

        # Users table
        c.execute("""
            CREATE TABLE users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        # Tasks table
        c.execute("""
            CREATE TABLE tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER DEFAULT 0,
                category TEXT DEFAULT 'General',
                priority TEXT DEFAULT 'Medium',
                deadline TEXT,
                attachment TEXT,
                position INTEGER DEFAULT 0,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

        conn.commit()
        conn.close()


init_db()


# -----------------------
# DATABASE HELPER
# -----------------------
def get_db():
    return sqlite3.connect("tasks.db")


# -----------------------
# AUTH ROUTES
# -----------------------
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("tasks"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
@app.route("/signup", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        if not username or not password:
            flash("Please fill all fields.", "danger")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password)

        conn = get_db()
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                      (username, hashed_pw))
            conn.commit()
            flash("Account created! You can now log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already exists. Try another.", "danger")
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT id, password FROM users WHERE username = ?", (username,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            session["username"] = username
            flash("Logged in successfully!", "success")
            return redirect(url_for("tasks"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("home"))


# -----------------------
# HELP PAGE
# -----------------------
@app.route("/help")
def help_page():
    return render_template("help.html")


# -----------------------
# TASK ROUTES (WITH SEARCH, FILTER, SORT, ATTACHMENTS, DRAG-DROP)
# -----------------------
@app.route("/tasks")
def tasks():
    if "user_id" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "")
    category_filter = request.args.get("category", "All")
    sort_by = request.args.get("sort", "none")

    query = """
        SELECT id, title, description, completed, category, priority,
               deadline, attachment, position
        FROM tasks
        WHERE user_id = ?
    """
    values = [session["user_id"]]

    # SEARCH
    if search:
        query += " AND (title LIKE ? OR description LIKE ?)"
        values.extend([f"%{search}%", f"%{search}%"])

    # CATEGORY FILTER
    if category_filter != "All":
        query += " AND category = ?"
        values.append(category_filter)

    # SORTING
    if sort_by == "deadline":
        query += " ORDER BY deadline ASC"
    elif sort_by == "priority":
        query += (
            " ORDER BY CASE priority "
            "WHEN 'High' THEN 1 "
            "WHEN 'Medium' THEN 2 "
            "WHEN 'Low' THEN 3 "
            "END ASC"
        )
    else:
        # default: manual order (drag-drop)
        query += " ORDER BY position ASC, id DESC"

    conn = get_db()
    c = conn.cursor()
    c.execute(query, values)
    task_list = c.fetchall()
    conn.close()

    return render_template(
        "tasks.html",
        tasks=task_list,
        search=search,
        category_filter=category_filter,
        sort_by=sort_by
    )


def handle_attachment_upload(file):
    """Save uploaded file and return stored filename, or None."""
    if not file or file.filename == "":
        return None
    if not allowed_file(file.filename):
        return None

    filename = secure_filename(file.filename)
    unique = f"{int(time.time())}_{filename}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], unique)
    file.save(save_path)
    return unique


@app.route("/add_task", methods=["POST"])
def add_task():
    if "user_id" not in session:
        return redirect(url_for("login"))

    title = request.form["title"]
    description = request.form.get("description", "")
    category = request.form.get("category", "General")
    priority = request.form.get("priority", "Medium")
    deadline = request.form.get("deadline", "")
    file = request.files.get("attachment")

    attachment_name = handle_attachment_upload(file)

    conn = get_db()
    c = conn.cursor()

    # Determine new position (at bottom)
    c.execute("SELECT COALESCE(MAX(position) + 1, 0) FROM tasks WHERE user_id = ?",
              (session["user_id"],))
    position = c.fetchone()[0] or 0

    c.execute("""
        INSERT INTO tasks (user_id, title, description, category, priority,
                           deadline, attachment, position)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (session["user_id"], title, description, category,
          priority, deadline, attachment_name, position))
    conn.commit()
    conn.close()

    flash("New task added!", "success")
    return redirect(url_for("tasks"))


@app.route("/complete/<int:task_id>")
def complete(task_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?",
              (task_id, session["user_id"]))
    conn.commit()
    conn.close()

    flash("Task marked as completed!", "info")
    return redirect(url_for("tasks"))


@app.route("/delete/<int:task_id>")
def delete(task_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    c = conn.cursor()
    # fetch attachment to delete file from disk
    c.execute("SELECT attachment FROM tasks WHERE id = ? AND user_id = ?",
              (task_id, session["user_id"]))
    row = c.fetchone()
    if row and row[0]:
        file_path = os.path.join(app.config["UPLOAD_FOLDER"], row[0])
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass

    c.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?",
              (task_id, session["user_id"]))
    conn.commit()
    conn.close()

    flash("Task deleted.", "danger")
    return redirect(url_for("tasks"))



# EDIT + UPDATE ROUTES

@app.route("/edit/<int:task_id>", methods=["GET"])
def edit_task(task_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT id, title, description, category, priority,
               deadline, attachment
        FROM tasks
        WHERE id = ? AND user_id = ?
    """, (task_id, session["user_id"]))
    task = c.fetchone()
    conn.close()

    if not task:
        flash("Task not found.", "danger")
        return redirect(url_for("tasks"))

    return render_template("edit_task.html", task=task)


@app.route("/update/<int:task_id>", methods=["POST"])
def update_task(task_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    title = request.form["title"]
    description = request.form.get("description", "")
    category = request.form.get("category", "General")
    priority = request.form.get("priority", "Medium")
    deadline = request.form.get("deadline", "")

    new_file = request.files.get("attachment")

    conn = get_db()
    c = conn.cursor()

    # Get old attachment name
    c.execute("""
        SELECT attachment FROM tasks
        WHERE id = ? AND user_id = ?
    """, (task_id, session["user_id"]))
    row = c.fetchone()
    old_attachment = row[0] if row else None

    attachment_name = old_attachment

    if new_file and new_file.filename:
       
        if old_attachment:
            old_path = os.path.join(app.config["UPLOAD_FOLDER"], old_attachment)
            if os.path.exists(old_path):
                try:
                    os.remove(old_path)
                except OSError:
                    pass
        # save new file
        attachment_name = handle_attachment_upload(new_file)

    c.execute("""
        UPDATE tasks
        SET title = ?, description = ?, category = ?, priority = ?,
            deadline = ?, attachment = ?
        WHERE id = ? AND user_id = ?
    """, (title, description, category, priority,
          deadline, attachment_name, task_id, session["user_id"]))
    conn.commit()
    conn.close()

    flash("Task updated successfully!", "success")
    return redirect(url_for("tasks"))



# DRAG & DROP REORDER ROUTE (AJAX)

@app.route("/reorder", methods=["POST"])
def reorder_tasks():
    if "user_id" not in session:
        return jsonify({"status": "unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    order = data.get("order", [])

    conn = get_db()
    c = conn.cursor()

    for index, task_id in enumerate(order):
        c.execute("""
            UPDATE tasks
            SET position = ?
            WHERE id = ? AND user_id = ?
        """, (index, task_id, session["user_id"]))

    conn.commit()
    conn.close()

    return jsonify({"status": "ok"})



# SERVICE WORKER FOR PWA
@app.route("/service-worker.js")
def service_worker():
    # file served from /static/service-worker.js
    return send_from_directory("static", "service-worker.js")


# -----------------------
# RUN APP
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)
