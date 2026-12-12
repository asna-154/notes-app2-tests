"""
Shared pytest setup: creates a headless Chrome browser for every test.
"""
import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service

# URL of the deployed app. Jenkins passes it in; default is the app on the same machine.
BASE_URL = os.environ.get("APP_URL", "http://localhost").rstrip("/")

CHROME_BINARY = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
CHROMEDRIVER_PATH = os.environ.get("CHROMEDRIVER_PATH", "/usr/bin/chromedriver")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")           # no screen on EC2 / in Docker
    options.add_argument("--no-sandbox")             # required when running inside a container
    options.add_argument("--disable-dev-shm-usage")  # avoid crashes from small /dev/shm in Docker
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,768")
    if os.path.exists(CHROME_BINARY):
        options.binary_location = CHROME_BINARY

    if os.path.exists(CHROMEDRIVER_PATH):
        browser = webdriver.Chrome(service=Service(CHROMEDRIVER_PATH), options=options)
    else:
        browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(5)
    yield browser
    browser.quit()


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def unique_user():
    """A new username for each test, so tests never clash with old data in the database."""
    return f"user_{uuid.uuid4().hex[:8]}", "secret123"
