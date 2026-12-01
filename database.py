import sqlite3
from werkzeug.security import generate_password_hash

def get_db(db_path="cinema.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path="cinema.db"):
    conn = get_db(db_path)
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'customer'
        );
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            genre TEXT NOT NULL,
            base_price REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS showtimes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER NOT NULL,
            show_time TEXT NOT NULL,
            hall_name TEXT NOT NULL,
            FOREIGN KEY (movie_id) REFERENCES movies(id)
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            showtime_id INTEGER NOT NULL,
            seat_no TEXT NOT NULL,
            ticket_type TEXT NOT NULL,
            addons TEXT,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'CONFIRMED',
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (showtime_id) REFERENCES showtimes(id)
        );
    """)

    # Seed default admin if not exists
    cur.execute("SELECT id FROM users WHERE username = 'admin'")
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", generate_password_hash("admin123"), "admin"),
        )

    # Seed sample movies if empty
    cur.execute("SELECT COUNT(*) FROM movies")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO movies (title, genre, base_price) VALUES ('Inception', 'Sci-Fi', 500)")
        cur.execute("INSERT INTO movies (title, genre, base_price) VALUES ('Interstellar', 'Sci-Fi', 600)")
        cur.execute("INSERT INTO showtimes (movie_id, show_time, hall_name) VALUES (1, '2026-12-05 18:00', 'Hall A')")
        cur.execute("INSERT INTO showtimes (movie_id, show_time, hall_name) VALUES (2, '2026-12-05 20:30', 'Hall B')")

    conn.commit()
    conn.close()