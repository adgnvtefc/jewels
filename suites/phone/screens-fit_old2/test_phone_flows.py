"""jewels' main flows work end to end in a phone-sized Chrome: the chat's cards and retries,
syncing with the server both ways, a move on the board, and pinching the board."""

import pytest
from fake_jewels import NO_CHANGES, NO_MESSAGES, FRIEND, PLAYER, FakeServer, first_level_id, open_app, picture, settle

from hotel.phone import SIZES, fit_problems

sizes = pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")


@pytest.fixture
def browser_context_args(browser_context_args):
    """A phone has a touch screen."""
    return {**browser_context_args, "has_touch": True}
GIFT, MINE = picture("custom-gift", "A gift"), picture("custom-mine", "My dragon")


def message(n, sender, kind, **fields):
    receiver = FRIEND if sender == PLAYER else PLAYER
    return {"id": n, "from": sender, "to": receiver, "kind": kind, "client_id": f"c{n}", "at": 1_765_000_000_000 + n, **fields}


@sizes
def test_chat_cards_say_who_sent_what_and_how_far_each_got(page, size):
    history = {**NO_MESSAGES, "puzzles": {GIFT["id"]: GIFT, MINE["id"]: MINE}, "messages": [
        message(1, FRIEND, "puzzle", puzzle=GIFT["id"]),            # sent to me, not started
        message(2, PLAYER, "puzzle", puzzle=MINE["id"]),            # sent by me
        message(3, FRIEND, "finished", puzzle=MINE["id"], moves=12),  # my friend finished it
        message(4, FRIEND, "puzzle", puzzle="custom-gone"),         # a puzzle no longer anywhere
    ]}
    open_app(page, size, FakeServer(**{"GET /api/messages": history}))
    page.click("#chatButton")
    page.wait_for_selector(".chat-messages .chat-card", state="attached")
    settle(page)
    cards = page.locator(".chat-messages li.chat-message")
    assert cards.nth(0).get_attribute("class").endswith("theirs")
    assert "from Bob · Not started" in cards.nth(0).inner_text()
    assert cards.nth(1).get_attribute("class").endswith("mine")
    assert "Bob finished it in 12 moves" in cards.nth(1).inner_text()
    assert "chat-note" in cards.nth(2).get_attribute("class")
    assert "Bob finished My dragon in 12 moves" in cards.nth(2).inner_text()
    assert "A puzzle that is no longer here." in cards.nth(3).inner_text()
    assert fit_problems(page, may_scroll=".chat-messages") == []
    assert page.errors == []


def test_a_message_that_fails_to_send_can_be_retried(page):
    reply = {"message": message(9, PLAYER, "text", text="Hello Bob")}
    server = open_app(page, SIZES[0], FakeServer(**{"POST /api/messages": [(500, {"error": "Busy."}), (200, reply)]}))
    page.click("#chatButton")
    page.fill("#chatText", "Hello Bob")
    page.press("#chatText", "Enter")
    page.wait_for_selector("button.chat-status:has-text('Not sent · Retry')")
    page.click("button.chat-status")
    page.wait_for_selector(".chat-status", state="detached")
    assert "Hello Bob" in page.inner_text(".chat-messages")
    assert [body["text"] for body in server.sent("POST", "/api/messages")] == ["Hello Bob", "Hello Bob"]
    assert page.errors == []


def test_sync_brings_in_a_puzzle_a_friend_sent(page):
    changes = {**NO_CHANGES, "rev": 3, "library": [{"puzzle": GIFT["id"], "removed": False, "rev": 3, "from": FRIEND, "art": GIFT}]}
    open_app(page, SIZES[0], FakeServer(**{"GET /api/saves": changes}))
    page.click("#freePlay")
    page.click("#sentTab")
    page.wait_for_selector("#freePlayBody :text('A gift')")
    assert page.errors == []


def make_a_move(page):
    """Select the first jewel that isn't home yet, with the keyboard, and put it on the shelf."""
    page.focus("#board")
    for _ in range(200):
        page.keyboard.press(" ")
        if "Tap the shelf" in page.inner_text("#instruction"):
            break
        page.keyboard.press("Escape")
        page.keyboard.press("ArrowRight")
    page.click(".shelf-slot >> nth=0")
    page.wait_for_function("document.getElementById('moveCount').textContent.startsWith('1 ')")


def test_a_move_on_the_board_is_saved_to_the_server(page):
    server = open_app(page, SIZES[0], FakeServer())
    page.click("#startGame")
    settle(page)
    make_a_move(page)
    # Saves go up a few seconds after a move, or at once when the page is hidden.
    page.evaluate("Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true });"
                  "document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(500)
    level = first_level_id()
    sent = [save for body in server.sent("PUT", "/api/saves") for save in body["saves"] if save["puzzle"] == level]
    assert sent, f"no save for {level} reached the server: {server.requests}"
    assert sent[-1]["state"]["moves"] == 1
    assert page.errors == []


def board_picture(page):
    return page.evaluate("document.getElementById('board').toDataURL()")


def test_pinching_the_board_zooms_the_board_not_the_page(page):
    open_app(page, SIZES[0])
    page.click("#startGame")
    settle(page)
    before = board_picture(page)
    # Two fingers on the middle of the board, spreading apart, through Chrome's own touch input.
    box = page.locator("#board").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    touch = page.context.new_cdp_session(page)
    fingers = lambda apart: [{"x": cx - apart, "y": cy, "id": 1}, {"x": cx + apart, "y": cy, "id": 2}]
    touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": fingers(20)})
    for apart in (40, 60, 80):
        touch.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": fingers(apart)})
    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    settle(page)
    assert board_picture(page) != before, "the board should have zoomed in"
    assert page.evaluate("visualViewport.scale") == 1, "the page itself should not zoom"
    assert page.inner_text("#moveCount").startswith("0 "), "a pinch never moves jewels"
    assert page.errors == []


def test_only_the_board_turns_down_safaris_pinch_gesture(page):
    open_app(page, SIZES[0])
    page.click("#startGame")
    settle(page)
    cancelled = """(id) => { const e = new Event('gesturestart', { cancelable: true, bubbles: true });
                             document.getElementById(id).dispatchEvent(e); return e.defaultPrevented; }"""
    assert page.evaluate(cancelled, "board") is True
    assert page.evaluate(cancelled, "puzzleName") is False
