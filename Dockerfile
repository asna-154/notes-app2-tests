# Docker image that runs the Selenium tests in headless Chrome (Chromium)
FROM python:3.12-slim

# Chromium browser + matching ChromeDriver from the same Debian release
RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-driver fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

ENV CHROME_BIN=/usr/bin/chromium \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver \
    HOME=/tmp \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /tests
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY conftest.py test_notes_app.py ./

# Results (JUnit XML) are written to /tests/results, which Jenkins mounts from its workspace
CMD ["pytest", "-v", "-p", "no:cacheprovider", "--junitxml=results/results.xml"]
