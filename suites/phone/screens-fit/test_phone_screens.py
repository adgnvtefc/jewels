"""jewels' app screens fit a phone: at a small and a large iPhone size, nothing scrolls but the
parts meant to (the chat, Free play's and the gallery's lists, the shelf), nothing is cut off,
and pinch-to-zoom stays on for the page."""

import pytest
from fake_jewels import FakeServer, chat_with, many_puzzles, open_app, settle

from hotel.phone import SIZES, fit_problems, input_problems, viewport_problems

# The parts of jewels' screens that are meant to scroll.
SCROLLING_PARTS = ".chat-messages, .screen-body, .shelf"


def open_settings(page):
    page.click("#accountButton")
    page.click("#openSettings")


# Each screen, and how to get to it from the start screen.
SCREENS = {
    "start": lambda page: None,
    "start, Places levels": lambda page: page.click("#setPrev"),
    "start, Spider-Man levels": lambda page: page.click("#setNext"),
    "game": lambda page: page.click("#startGame"),
    "free play": lambda page: page.click("#freePlay"),
    "gallery": lambda page: page.click("#gallery"),
}
SIGNED_IN_SCREENS = {**SCREENS, "chat": lambda page: page.click("#chatButton"), "settings": open_settings}
sizes = pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")


@sizes
@pytest.mark.parametrize("screen", SCREENS)
def test_each_screen_fits_as_a_guest(page, size, screen):
    open_app(page, size)
    SCREENS[screen](page)
    settle(page)
    assert fit_problems(page) == []
    assert page.errors == []


@sizes
@pytest.mark.parametrize("screen", SIGNED_IN_SCREENS)
def test_each_screen_fits_signed_in(page, size, screen):
    open_app(page, size, FakeServer())
    SIGNED_IN_SCREENS[screen](page)
    settle(page)
    assert fit_problems(page) == []
    assert input_problems(page) == []
    assert page.errors == []


@sizes
def test_a_long_free_play_list_scrolls_by_itself(page, size):
    open_app(page, size, puzzles=many_puzzles(40))
    page.click("#freePlay")
    settle(page)
    assert any("screen-body scrolls" in p for p in fit_problems(page)), "the crowded list should need to scroll"
    assert fit_problems(page, may_scroll=SCROLLING_PARTS) == []


@sizes
def test_a_long_chat_scrolls_by_itself_and_keeps_the_text_box_on_screen(page, size):
    open_app(page, size, FakeServer(**{"GET /api/messages": chat_with(60)}))
    page.click("#chatButton")
    page.wait_for_selector(".chat-messages li >> nth=59", state="attached")
    settle(page)
    assert any("chat-messages" in p and "scrolls" in p for p in fit_problems(page)), "the long chat should need to scroll"
    assert fit_problems(page, may_scroll=SCROLLING_PARTS) == []
    assert page.is_visible("#chatText")


def test_pinch_to_zoom_stays_on_for_the_page(page):
    open_app(page, SIZES[0])
    assert viewport_problems(page) == []
