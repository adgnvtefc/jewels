"""The one-time note about Mail, on a phone: an account that hasn't seen it gets it once on the start
screen, word for word, and the server is told it was seen; one that has seen it doesn't."""

import pytest
from fake_jewels import ME, FakeServer, open_app, settle

from hotel.phone import SIZES, fit_problems

sizes = pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
NOTE = ("Hi!! I made some changes to puzzle generation. You can now exit the creation screen as soon as you click "
        "generate. Results show up in the mailbox. You can have up to 5 generations running at a time. Enjoy :)")


@sizes
def test_the_note_shows_once_and_is_marked_seen(page, size):
    server = FakeServer(**{"GET /api/me": {**ME, "prefs": {}}, "PUT /api/prefs": {"notes_seen": ["mail"]}})
    open_app(page, size, server)
    page.wait_for_selector("#noteOk")
    assert page.inner_text("#modalContent p") == NOTE
    assert fit_problems(page) == []
    assert server.sent("PUT", "/api/prefs") == [{"notes_seen": ["mail"]}]
    page.click("#noteOk")
    settle(page)
    assert not page.is_visible("#modal")
    assert page.errors == []


def test_an_account_that_saw_it_does_not_get_it_again(page):
    server = FakeServer()
    open_app(page, SIZES[0], server)
    settle(page)
    assert not page.is_visible("#noteOk")
    assert server.sent("PUT", "/api/prefs") == []
