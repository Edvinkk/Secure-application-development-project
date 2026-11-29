from uuid import uuid4

from playwright.sync_api import Page, expect


def test_student_login(page: Page):
    # Create a fresh account so the test can run more than once.
    username = f"student_{uuid4().hex[:12]}"
    password = "test"

    page.goto("http://127.0.0.1:5000/register")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("Account created.", exact=True)).to_be_visible()

    # A wrong password should leave the student on the login page.
    page.goto("http://127.0.0.1:5000/login")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill("wrong-password")
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url("http://127.0.0.1:5000/login")
    expect(page.get_by_text("Invalid username or password.", exact=True)).to_be_visible()

    # The correct password should open this student's homepage.
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page).to_have_url("http://127.0.0.1:5000/")
    expect(page.get_by_text(f"You are logged in as {username}.", exact=True)).to_be_visible()

def test_duplicate_username_is_rejected(page: Page):
    username = f"student_{uuid4().hex[:12]}"
    page.goto("http://127.0.0.1:5000/register")

    # Register the account for the first time.
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill("Campus-Test-2026!")
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("Account created.", exact=True)).to_be_visible()

    # Try the same username with a different password.
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill("Second-Test-Password!")
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("That username is already taken.", exact=True)).to_be_visible()