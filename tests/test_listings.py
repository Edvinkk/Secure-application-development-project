from uuid import uuid4

from playwright.sync_api import Page, expect


def test_post_and_search_listing(page: Page):
    # Gives this run its own account and listing so old data cannot affect it.
    reference = uuid4().hex[:12]
    username = f"student_{reference}"
    password = "test"
    description = f"Blue notebook {reference}"
    location = f"Library desk {reference}"
    base_url = "http://127.0.0.1:5000"

    page.goto(f"{base_url}/register")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Register").click()
    expect(page.get_by_text("Account created.", exact=True)).to_be_visible()

    page.goto(f"{base_url}/login")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()

    # UC-3: Post a found item and check it is still there after a refresh.
    page.get_by_role("link", name="Post a lost or found item").click()
    page.get_by_label("Did you lose or find the item?").select_option("found")
    page.get_by_label("Description", exact=True).fill(description)
    page.get_by_label("Location", exact=True).fill(location)
    page.get_by_role("button", name="Post item").click()
    expect(page).to_have_url(f"{base_url}/")
    page.reload()

    listing = page.get_by_role("listitem").filter(has_text=description)
    expect(listing).to_contain_text(f"Found — {description} ({location})")

    # UC-4: Check that both description and location can find the item.
    search_box = page.get_by_label("Search by description or location")
    search_button = page.get_by_role("button", name="Search", exact=True)

    for keyword in (description, location):
        search_box.fill(keyword)
        search_button.click()
        expect(page.get_by_role("listitem")).to_have_count(1)
        expect(listing).to_be_visible()

    # Checks the message shown when nothing matches.
    search_box.fill(f"missing-{reference}")
    search_button.click()
    expect(page.get_by_text("No listings found.", exact=True)).to_be_visible()