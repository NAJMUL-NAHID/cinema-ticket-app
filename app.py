from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, init_db
from patterns import TicketFactory, PopcornAddon, Glasses3DAddon, get_pricing_strategy
from services import PaymentGateway, NotificationService, BookingService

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

ALL_SEATS = ["A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4"]

@app.route("/book/<int:showtime_id>", methods=["GET", "POST"])
def book_seat(showtime_id):
    if not session.get("user_id"):
        flash("Please login to book seats.", "warning")
        return redirect(url_for("login"))

    conn = get_db(app.config["DB_PATH"])
    show = conn.execute("""
        SELECT s.id AS showtime_id, m.title, m.base_price, s.show_time, s.hall_name
        FROM showtimes s JOIN movies m ON s.movie_id = m.id
        WHERE s.id = ?
    """, (showtime_id,)).fetchone()

    booked_rows = conn.execute(
        "SELECT seat_no FROM bookings WHERE showtime_id = ? AND status = 'CONFIRMED'",
        (showtime_id,)
    ).fetchall()
    booked_seats = {r["seat_no"] for r in booked_rows}

    if request.method == "POST":
        seat_no = request.form["seat_no"]
        if seat_no in booked_seats:
            conn.close()
            flash("Seat already booked!", "danger")
            return redirect(url_for("book_seat", showtime_id=showtime_id))

        ticket_type = request.form["ticket_type"]
        addons = request.form.getlist("addons")
        strategy_name = request.form["pricing_strategy"]

        ticket = TicketFactory.create_ticket(ticket_type, show["base_price"])
        if "popcorn" in addons:
            ticket = PopcornAddon(ticket)
        if "3d_glass" in addons:
            ticket = Glasses3DAddon(ticket)

        strategy = get_pricing_strategy(strategy_name)
        total_price = strategy.apply_discount(ticket.get_cost())

        conn.execute("""
            INSERT INTO bookings (user_id, showtime_id, seat_no, ticket_type, addons, total_price)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (session["user_id"], showtime_id, seat_no, ticket_type, ", ".join(addons), total_price))
        conn.commit()
        conn.close()
        flash(f"Booking confirmed! Seat {seat_no} | Total: {total_price} BDT", "success")
        return redirect(url_for("index"))

    conn.close()
    return render_template("seats.html", show=show, all_seats=ALL_SEATS, booked_seats=booked_seats)

@app.route("/history")
def history():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    conn = get_db(app.config["DB_PATH"])
    bookings = conn.execute("""
        SELECT b.id, m.title, s.show_time, b.seat_no, b.ticket_type, b.addons, b.total_price, b.status
        FROM bookings b
        JOIN showtimes s ON b.showtime_id = s.id
        JOIN movies m ON s.movie_id = m.id
        WHERE b.user_id = ?
        ORDER BY b.id DESC
    """, (session["user_id"],)).fetchall()
    conn.close()
    return render_template("history.html", bookings=bookings)

@app.route("/cancel/<int:booking_id>", methods=["POST"])
def cancel_booking(booking_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))
    conn = get_db(app.config["DB_PATH"])
    conn.execute(
        "UPDATE bookings SET status = 'CANCELLED' WHERE id = ? AND user_id = ?",
        (booking_id, session["user_id"])
    )
    conn.commit()
    conn.close()
    flash("Booking cancelled.", "info")
    return redirect(url_for("history"))

if __name__ == "__main__":
    init_db(app.config["DB_PATH"])
    app.run(debug=True)