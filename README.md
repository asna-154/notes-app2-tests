# Notes App – Selenium Tests (CSC418 DevOps Assignment 3 – FA23-BDS-051)

21 automated Selenium test cases (Python + pytest) for the Notes App, running in **headless Chrome**.

- `test_notes_app.py` – the test cases
- `conftest.py` – headless Chrome setup
- `Dockerfile` – image with Python, Chromium, ChromeDriver, Selenium and pytest

Run manually (app must be running on the same machine):

    docker build -t notes-tests .
    docker run --rm --network host --shm-size=1g -e APP_URL=http://localhost notes-tests
