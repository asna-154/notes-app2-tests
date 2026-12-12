"""
Selenium test cases for the Notes App (CSC418 DevOps Assignment 3, FA23-BDS-051).
Runs in headless Chrome. 21 test cases.
"""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# ---------- helper functions ----------

def wait_for(driver, by, value, timeout=15):
    return WebDriverWait(driver, timeout).until(EC.visibility_of_element_located((by, value)))


def flash_text(driver, kind, expected, timeout=15):
    """Wait until the flash message (kind = 'error' or 'success') contains the expected text,
    then return its text. Waiting for the exact text avoids reading a message from the previous page."""
    try:
        WebDriverWait(driver, timeout).until(
            EC.text_to_be_present_in_element((By.ID, f"flash-{kind}"), expected)
        )
    except TimeoutException:
        pass
    elements = driver.find_elements(By.ID, f"flash-{kind}")
    return elements[0].text if elements else ""


def wait_for_server_response(driver, css, timeout=15):
    """After clicking a submit button, wait until the server's reply page has loaded
    (shown by a flash message or the welcome heading) before doing anything else."""
    WebDriverWait(driver, timeout).until(lambda d: d.find_elements(By.CSS_SELECTOR, css))


def register(driver, base_url, username, password, confirm=None):
    driver.get(f"{base_url}/register")
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "confirm_password").send_keys(password if confirm is None else confirm)
    driver.find_element(By.ID, "register-btn").click()
    wait_for_server_response(driver, ".flash")


def login(driver, base_url, username, password):
    driver.get(f"{base_url}/login")
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-btn").click()
    wait_for_server_response(driver, ".flash, #welcome")


def register_and_login(driver, base_url, username, password):
    register(driver, base_url, username, password)
    login(driver, base_url, username, password)
    wait_for(driver, By.ID, "welcome")


def add_note(driver, title, content=""):
    driver.find_element(By.ID, "title").send_keys(title)
    driver.find_element(By.ID, "content").send_keys(content)
    driver.find_element(By.ID, "add-note-btn").click()


def note_titles(driver):
    return [el.text for el in driver.find_elements(By.CLASS_NAME, "note-title")]


# ---------- page load tests ----------

def test_01_home_redirects_to_login(driver, base_url):
    driver.get(base_url + "/")
    assert driver.current_url.endswith("/login")


def test_02_login_page_title(driver, base_url):
    driver.get(f"{base_url}/login")
    assert "Login" in driver.title


def test_03_login_form_elements_present(driver, base_url):
    driver.get(f"{base_url}/login")
    assert driver.find_element(By.ID, "username").is_displayed()
    assert driver.find_element(By.ID, "password").is_displayed()
    assert driver.find_element(By.ID, "login-btn").is_displayed()


def test_04_footer_shows_roll_number(driver, base_url):
    driver.get(f"{base_url}/login")
    assert "FA23-BDS-051" in driver.find_element(By.ID, "footer").text


def test_05_register_link_opens_register_page(driver, base_url):
    driver.get(f"{base_url}/login")
    driver.find_element(By.ID, "register-link").click()
    wait_for(driver, By.ID, "register-btn")
    assert driver.current_url.endswith("/register")
    assert "Register" in driver.title


# ---------- registration tests ----------

def test_06_register_with_empty_fields_shows_error(driver, base_url):
    driver.get(f"{base_url}/register")
    driver.find_element(By.ID, "register-btn").click()
    assert "All fields are required." in flash_text(driver, "error", "All fields are required.")


def test_07_register_with_short_password_shows_error(driver, base_url, unique_user):
    username, _ = unique_user
    register(driver, base_url, username, "123")
    assert "Password must be at least 6 characters." in flash_text(driver, "error", "Password must be at least 6 characters.")


def test_08_register_with_mismatched_passwords_shows_error(driver, base_url, unique_user):
    username, password = unique_user
    register(driver, base_url, username, password, confirm="different123")
    assert "Passwords do not match." in flash_text(driver, "error", "Passwords do not match.")


def test_09_register_success_redirects_to_login(driver, base_url, unique_user):
    username, password = unique_user
    register(driver, base_url, username, password)
    assert "Registration successful" in flash_text(driver, "success", "Registration successful")
    assert driver.current_url.endswith("/login")


def test_10_register_duplicate_username_shows_error(driver, base_url, unique_user):
    username, password = unique_user
    register(driver, base_url, username, password)
    register(driver, base_url, username, password)
    assert "Username already exists." in flash_text(driver, "error", "Username already exists.")


# ---------- login tests ----------

def test_11_login_with_empty_fields_shows_error(driver, base_url):
    driver.get(f"{base_url}/login")
    driver.find_element(By.ID, "login-btn").click()
    assert "All fields are required." in flash_text(driver, "error", "All fields are required.")


def test_12_login_with_wrong_password_shows_error(driver, base_url, unique_user):
    username, password = unique_user
    register(driver, base_url, username, password)
    login(driver, base_url, username, "wrongpass")
    assert "Invalid username or password." in flash_text(driver, "error", "Invalid username or password.")


def test_13_login_with_unknown_user_shows_error(driver, base_url):
    login(driver, base_url, "no_such_user_xyz", "whatever123")
    assert "Invalid username or password." in flash_text(driver, "error", "Invalid username or password.")


def test_14_login_success_shows_welcome(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    assert driver.current_url.endswith("/notes")
    assert f"Welcome, {username}" in driver.find_element(By.ID, "welcome").text


def test_15_notes_page_requires_login(driver, base_url):
    driver.get(f"{base_url}/notes")
    assert driver.current_url.endswith("/login")
    assert "Please log in first." in flash_text(driver, "error", "Please log in first.")


# ---------- notes (database) tests ----------

def test_16_new_user_has_no_notes(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    assert "You have no notes yet." in driver.find_element(By.ID, "no-notes").text


def test_17_add_note_appears_in_list(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    add_note(driver, "Selenium Note", "Created by an automated test")
    assert "Note added successfully." in flash_text(driver, "success", "Note added successfully.")
    assert "Selenium Note" in note_titles(driver)


def test_18_add_note_without_title_shows_error(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    add_note(driver, "", "content without a title")
    assert "Note title is required." in flash_text(driver, "error", "Note title is required.")


def test_19_delete_note_removes_it(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    add_note(driver, "Note To Delete")
    flash_text(driver, "success", "Note added successfully.")
    driver.find_element(By.CSS_SELECTOR, "button.delete").click()
    assert "Note deleted." in flash_text(driver, "success", "Note deleted.")
    assert "Note To Delete" not in note_titles(driver)


def test_20_notes_are_saved_in_database_after_relogin(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    add_note(driver, "Persistent Note")
    flash_text(driver, "success", "Note added successfully.")
    driver.find_element(By.ID, "nav-logout").click()
    wait_for(driver, By.ID, "login-btn")
    login(driver, base_url, username, password)
    wait_for(driver, By.ID, "welcome")
    assert "Persistent Note" in note_titles(driver)


def test_21_logout_shows_message_and_blocks_notes(driver, base_url, unique_user):
    username, password = unique_user
    register_and_login(driver, base_url, username, password)
    driver.find_element(By.ID, "nav-logout").click()
    assert "You have been logged out." in flash_text(driver, "success", "You have been logged out.")
    driver.get(f"{base_url}/notes")
    assert driver.current_url.endswith("/login")
