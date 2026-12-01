from selenium import webdriver
from selenium.webdriver.edge.options import Options

def test_homepage_loads_movies():
    options = Options()
    options.add_argument("--headless=new")
    driver = webdriver.Edge(options=options)
    try:
        driver.get("http://127.0.0.1:5000")
        assert "CineBook" in driver.title
        assert "Inception" in driver.page_source
    finally:
        driver.quit()