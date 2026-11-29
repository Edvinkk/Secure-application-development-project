from uuid import uuid4

from playwright.sync_api import Browser, Page, expect


BASE_URL = "http://127.0.0.1:5000"


def register_and_login(page: Page, username: str):
    password = "Campus-Test-2026!"

    page.goto(f"{BASE_URL}/register")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("Account created.", exact=True)).to_be_visible()

    page.goto(f"{BASE_URL}/login")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()
    expect(page.get_by_text(f"You are logged in as {username}.", exact=True)).to_be_visible()


def test_submit_and_view_private_claim(browser: Browser):
    reference = uuid4().hex[:12]
    description = f"Found keys {reference}"
    message = f"The keyring has a blue tag marked {reference}"

    # Each student gets a separate login session.
    with (
        browser.new_context() as poster_session,
        browser.new_context() as claimant_session,
        browser.new_context() as third_session,
    ):
        poster = poster_session.new_page()
        claimant = claimant_session.new_page()
        third_student = third_session.new_page()

        # The first student posts a found item.
        register_and_login(poster, f"poster_{reference}")
        poster.get_by_role("link", name="Post a lost or found item").click()
        poster.get_by_label("Did you lose or find the item?").select_option("found")
        poster.get_by_label("Description", exact=True).fill(description)
        poster.get_by_label("Location", exact=True).fill("NCI library")
        poster.get_by_role("button", name="Post item").click()

        listing = poster.get_by_role("listitem").filter(has_text=description)
        listing.get_by_role("link", name="View claims").click()
        claims_url = poster.url

        # UC-5: The second student submits a claim and sees their own message.
        register_and_login(claimant, f"claimant_{reference}")
        claimant.goto(claims_url)
        claimant.get_by_label("Describe a detail that identifies your item").fill(message)
        claimant.get_by_role("button", name="Send private claim").click()
        expect(claimant.get_by_role("heading", name="Your claims")).to_be_visible()
        expect(claimant.get_by_role("listitem")).to_contain_text(message)

        # UC-6: The student who posted the item can read the claim.
        poster.reload()
        expect(poster.get_by_role("heading", name="Claims received")).to_be_visible()
        expect(poster.get_by_role("listitem")).to_contain_text(message)

        # The third student opens the same URL but receives no private message.
        register_and_login(third_student, f"third_{reference}")
        response = third_student.goto(claims_url)
        assert response is not None and response.status == 200
        expect(third_student.get_by_role("heading", name=description)).to_be_visible()
        expect(third_student.get_by_text("No claims to show.", exact=True)).to_be_visible()
        assert message not in response.text()