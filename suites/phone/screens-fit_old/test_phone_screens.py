"""jewels' app screens fit a phone: at a small and a large iPhone size, nothing scrolls but the
parts meant to (the chat, Free play's and the Gallery's lists, the shelf), nothing is cut off,
and pinch-to-zoom stays on for the page.

The app is served by hotel (see hotel.toml). Every call to jewels' server is answered here with
fake replies, and nothing else leaves the machine, so no real account, save or catseye event is
touched.
"""

import json
import os
from pathlib import Path

import pytest

from hotel.phone import SIZES, fit_problems, input_problems, viewport_problems

URL = os.environ.get("JEWELS_URL", "http://127.0.0.1:4180/")
APP = Path(os.environ.get("HOTEL_APP_ROOT", "."))

# The parts of jewels' screens that are meant to scroll.
SCROLLING_PARTS = ".chat-messages, .screen-body, .shelf"

PLAYER, FRIEND = "billy", "bob"
ACCOUNT = {"name": PLAYER, "token": "test-token", "friends": [FRIEND], "id": 1}
ME = {"id": 1, "name": PLAYER, "friends": [FRIEND], "unread": {}, "prefs": {}}
NO_MESSAGES = {"messages": [], "puzzles": [], "unread": {}, "start": True}


def chat_with(count):
    """A chat history of `count` text messages, alternating between the two players."""
    messages = [{"id": i + 1, "from": (PLAYER, FRIEND)[i % 2], "to": (FRIEND, PLAYER)[i % 2], "kind": "text",
                 "client_id": f"c{i}", "at": 1_765_000_000_000 + i * 60_000,
                 "text": f"Message {i}: a longer line of chat so that the bubbles wrap onto two lines"}
                for i in range(count)]
    return {**NO_MESSAGES, "messages": messages}


def many_puzzles(count):
    """`count` saved pictures with long names, made from one of the built-in pictures."""
    art = json.loads((APP / "assets/puzzles/baby-dragon-v1.json").read_text())
    return [{**art, "id": f"custom-{i}", "title": f"A long puzzle name, number {i}, that keeps on going"}
            for i in range(count)]


def open_app(page, size, signed_in=False, messages=NO_MESSAGES, puzzles=()):
    """Open jewels' start screen at `size`, as a guest or signed in, with fake server replies."""
    replies = {"/api/me": ME, "/api/messages": messages, "/api/notifications": {},
               "/api/saves": {"saves": [], "puzzles": [], "next": 0}}

    def answer(route):
        path = route.request.url.split(":8787", 1)[1].split("?", 1)[0]
        if not signed_in:
            return route.fulfill(status=401, json={"error": "Sign in."})
        return route.fulfill(status=200, json=replies.get(path, {}),
                             headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"})

    page.route("http://localhost:8787/**", answer)
    page.route(lambda url: not url.startswith(("http://127.0.0.1", "http://localhost")), lambda route: route.abort())
    if signed_in:
        page.add_init_script(f"localStorage.setItem('little-jewel:account', {json.dumps(json.dumps(ACCOUNT))})")
    if puzzles:
        page.add_init_script(f"localStorage.setItem('little-jewel:custom-puzzles', {json.dumps(json.dumps(list(puzzles)))})")
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto(URL)
    page.wait_for_selector("#levels li", state="attached")
    if signed_in:
        page.wait_for_selector("#chatButton:not([hidden])", state="attached")


def settle(page):
    page.wait_for_timeout(400)  # let a screen change and its transitions finish


def open_settings(page):
    page.click("#accountButton")
    page.click("#openSettings")


# Each screen, and how to get to it from the start screen.
SCREENS = {
    "start": lambda page: None,
    "start, Spider-Man levels": lambda page: page.click("#setNext"),
    "game": lambda page: page.click("#startGame"),
    "free play": lambda page: page.click("#freePlay"),
    "gallery": lambda page: page.click("#gallery"),
}
SIGNED_IN_SCREENS = {
    **SCREENS,
    "chat": lambda page: page.click("#chatButton"),
    "settings": open_settings,
}


@pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
@pytest.mark.parametrize("screen", SCREENS)
def test_each_screen_fits_as_a_guest(page, size, screen):
    open_app(page, size)
    SCREENS[screen](page)
    settle(page)
    assert fit_problems(page) == []


@pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
@pytest.mark.parametrize("screen", SIGNED_IN_SCREENS)
def test_each_screen_fits_signed_in(page, size, screen):
    open_app(page, size, signed_in=True)
    SIGNED_IN_SCREENS[screen](page)
    settle(page)
    assert fit_problems(page) == []
    assert input_problems(page) == []


@pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
def test_a_long_free_play_list_scrolls_by_itself(page, size):
    open_app(page, size, puzzles=many_puzzles(40))
    page.click("#freePlay")
    settle(page)
    assert any("screen-body scrolls" in p for p in fit_problems(page)), "the crowded list should need to scroll"
    assert fit_problems(page, may_scroll=SCROLLING_PARTS) == []


@pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
def test_a_long_chat_scrolls_by_itself_and_keeps_the_text_box_on_screen(page, size):
    open_app(page, size, signed_in=True, messages=chat_with(60))
    page.click("#chatButton")
    page.wait_for_selector(".chat-messages li >> nth=59", state="attached")
    settle(page)
    assert any("chat-messages" in p and "scrolls" in p for p in fit_problems(page)), "the long chat should need to scroll"
    assert fit_problems(page, may_scroll=SCROLLING_PARTS) == []
    assert page.is_visible("#chatText")


def test_pinch_to_zoom_stays_on_for_the_page(page):
    open_app(page, SIZES[0])
    assert viewport_problems(page) == []
