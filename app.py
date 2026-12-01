from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, init_db

app = Flask(__name__)
app.secret_key = "cinema-secret-key"
app.config["DB_PATH"] = "cinema.db"

@app.route("/")
def index():
    conn = get_db(app.config["DB_PATH"])
    shows = conn.execute("""
        SELECT s.id AS showtime_id, m.title, m.genre, m.base_price, s.show_time, s.hall_name
        FROM showtimes s JOIN movies m ON s.movie_id = m.id
    """).fetchall()
    conn.close()
    return render_template("index.html", shows=shows)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = generate_password_hash(request.form["password"])
        conn = get_db(app.config["DB_PATH"])
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
        except Exception:
            flash("Username already exists.", "danger")
        finally:
            conn.close()
    return render_template("login.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        conn = get_db(app.config["DB_PATH"])
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("index"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/admin/add-movie", methods=["POST"])
def add_movie():
    if session.get("role") != "admin":
        flash("Admin access required.", "danger")
        return redirect(url_for("index"))
    title = request.form["title"]
    genre = request.form["genre"]
    base_price = float(request.form["base_price"])
    show_time = request.form["show_time"]
    hall_name = request.form["hall_name"]

    conn = get_db(app.config["DB_PATH"])
    cur = conn.cursor()
    cur.execute("INSERT INTO movies (title, genre, base_price) VALUES (?, ?, ?)", (title, genre, base_price))
    movie_id = cur.lastrowid
    cur.execute("INSERT INTO showtimes (movie_id, show_time, hall_name) VALUES (?, ?, ?)", (movie_id, show_time, hall_name))
    conn.commit()
    conn.close()
    flash("Movie & showtime added!", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db(app.config["DB_PATH"])
    app.run(debug=True)