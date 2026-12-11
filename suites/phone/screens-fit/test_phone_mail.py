"""Mail, on a phone: the name sits top left and Mail top right, with a red count of ready jobs.
Mail lists each job's words and whether it's ready, under "Mail X/5". A ready one opens the same
Pick one screen as Create; picking takes it out of Mail, and one started from the chat offers
Send to chat. Closing Create while it's made leaves the job in Mail, not ready, until it is.
The Mac is faked: nothing is painted."""

import pytest
from fake_jewels import FakeServer, open_app, picture, settle

from hotel.phone import SIZES, fit_problems

sizes = pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
FAST = "a" * 32
CHAT = "b" * 32
LATER = "c" * 32


def row(job_id, prompt, ready, chat=False, photo=False):
    return {"id": job_id, "prompt": prompt, "photo": photo, "chat": chat, "ready": ready}


def job(job_id, prompt, count, chat=False):
    return {**row(job_id, prompt, True, chat), "candidates": [{"variant": "current", "art": picture(f"custom-{n}", prompt)} for n in range(count)]}


def full_mail():
    return FakeServer(**{
        "GET /api/mail": {"limit": 5, "mail": [row(FAST, "a fox in a teacup", True), row(CHAT, "a frog in a raincoat", True, chat=True),
                                               row(LATER, "a lighthouse at night", False)]},
        f"GET /api/mail/{FAST}": job(FAST, "a fox in a teacup", 4),
        f"GET /api/mail/{CHAT}": job(CHAT, "a frog in a raincoat", 4, chat=True),
    })


def corner(page, selector):
    box = page.locator(selector).bounding_box()
    return box["x"], box["x"] + box["width"]


@sizes
def test_mail_lists_jobs_ready_or_not_and_counts_the_ready_ones(page, size):
    open_app(page, size, full_mail())
    page.wait_for_selector("#mailBadge:not([hidden])")
    assert page.inner_text("#mailBadge") == "2", "two are ready"
    name_left, _ = corner(page, "#accountButton")
    _, mail_right = corner(page, "#mailButton")
    assert name_left < size[0] / 2 < mail_right, "name top left, Mail top right"
    assert fit_problems(page) == []
    page.click("#mailButton")
    settle(page)
    assert page.inner_text("#mailBox h2") == "Mail3/5"
    rows = page.locator(".mail-row")
    assert rows.count() == 3
    assert [rows.nth(n).inner_text().split("\n") for n in range(3)] == [
        ["a fox in a teacup", "Ready"], ["a frog in a raincoat", "Ready"], ["a lighthouse at night", "Not ready"]]
    assert fit_problems(page) == []
    assert page.errors == []


@sizes
def test_a_ready_job_opens_pick_one_and_picking_takes_it_out_of_mail(page, size):
    server = full_mail()
    open_app(page, size, server)
    page.click("#mailButton")
    settle(page)
    page.locator(".mail-row.waiting").click(force=True)  # marked disabled; tapped anyway
    settle(page)
    assert page.is_visible("#mailBox"), "a job still being made can't be opened"
    page.locator(".mail-row").first.click()
    page.wait_for_selector("text=Pick one")
    assert page.locator("#candidates .candidate").count() == 4
    assert page.is_visible("#again"), "Try again, as in Create"
    assert fit_problems(page) == []
    assert server.sent("DELETE", f"/api/mail/{FAST}") == [], "still in Mail until one is picked"
    page.locator("#candidates .candidate").first.click()
    page.wait_for_selector("text=YOUR NEW PUZZLE")
    assert not page.is_visible("#sendMade"), "made from the start screen: no Send to chat"
    assert fit_problems(page) == []
    assert len(server.sent("DELETE", f"/api/mail/{FAST}")) == 1
    assert page.errors == []


def test_a_job_started_from_the_chat_offers_send_to_chat(page):
    open_app(page, SIZES[0], full_mail())
    page.click("#mailButton")
    settle(page)
    page.locator(".mail-row").nth(1).click()
    page.wait_for_selector("text=Pick one")
    page.locator("#candidates .candidate").first.click()
    page.wait_for_selector("text=YOUR NEW PUZZLE")
    assert page.is_visible("#sendMade")
    assert fit_problems(page) == [], "four buttons still fit on a small phone"
    assert page.errors == []


def test_closing_create_leaves_the_job_in_mail_until_it_is_ready(page):
    waiting = {"limit": 5, "mail": [row(LATER, "a lighthouse at night", False)]}
    ready = {"limit": 5, "mail": [row(LATER, "a lighthouse at night", True)]}
    server = FakeServer(**{
        "POST /api/jobs": {"id": LATER},
        f"GET /api/jobs/{LATER}": {"id": LATER, "status": "painting", "subject": "a lighthouse", "painted": 1, "total": 4},
        "GET /api/mail": {"limit": 5, "mail": []},
    })
    open_app(page, SIZES[0], server)
    page.click("#createHome")
    settle(page)
    page.fill("#prompt", "a lighthouse at night")
    server.replies["GET /api/mail"] = waiting  # the server has it now, being made
    page.click("#createGo")
    page.wait_for_selector("#createStatus:has-text('Painting')")
    page.click("#close")
    settle(page)
    page.click("#mailButton")
    settle(page)
    assert page.locator(".mail-row").inner_text().split("\n") == ["a lighthouse at night", "Not ready"]
    page.click("#close")
    assert page.is_hidden("#mailBadge"), "nothing ready yet"
    server.replies["GET /api/mail"] = ready  # done on the Mac; Mail checks again every few seconds
    page.wait_for_selector("#mailBadge:not([hidden])", timeout=15000)
    assert page.inner_text("#mailBadge") == "1"
    assert page.errors == []


def test_a_full_mail_says_so(page):
    server = FakeServer(**{"POST /api/jobs": [(409, {"error": "Your mail is full (5/5). Pick from it to make more."})]})
    open_app(page, SIZES[0], server)
    page.click("#createHome")
    settle(page)
    page.fill("#prompt", "one more")
    page.click("#createGo")
    page.wait_for_selector("#createStatus:has-text('full')")
    assert page.inner_text("#createStatus") == "Your mail is full (5/5). Pick from it to make more."
    assert page.errors == []
