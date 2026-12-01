import pytest
from app import app
from database import init_db

@pytest.fixture
def client(tmp_path):
    db_file = str(tmp_path / "test.db")
    app.config["DB_PATH"] = db_file
    app.config["TESTING"] = True
    init_db(db_file)
    with app.test_client() as client:
        yield client

def test_home_shows_seeded_movies(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Inception" in res.data

def test_register_and_login(client):
    res = client.post("/register", data={"username": "najmul", "password": "123"}, follow_redirects=True)
    assert b"Registration successful" in res.data

    res = client.post("/login", data={"username": "najmul", "password": "123"}, follow_redirects=True)
    assert b"Hi, najmul" in res.data

def test_admin_can_add_movie(client):
    client.post("/login", data={"username": "admin", "password": "admin123"})
    res = client.post("/admin/add-movie", data={
        "title": "Dune", "genre": "Sci-Fi", "base_price": "550",
        "show_time": "2026-12-08 18:00", "hall_name": "Hall C"
    }, follow_redirects=True)
    assert b"Dune" in res.data