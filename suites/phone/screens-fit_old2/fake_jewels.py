"""Shared by jewels' phone tests: jewels opened in Chrome at a phone size, with every call to
its server answered here by fake replies. Nothing leaves the machine, so no real account,
save or catseye event is touched.
"""

import json
import os
from pathlib import Path

URL = os.environ.get("JEWELS_URL", "http://127.0.0.1:4180/")
APP = Path(os.environ.get("HOTEL_APP_ROOT", "."))

PLAYER, FRIEND = "billy", "bob"
ACCOUNT = {"name": PLAYER, "token": "test-token", "friends": [FRIEND], "id": 1}
ME = {"id": 1, "name": PLAYER, "friends": [FRIEND], "unread": {}, "prefs": {"notes_seen": ["mail"]}}  # one-time notes already seen
NO_MESSAGES = {"messages": [], "puzzles": {}, "unread": {}, "start": True}
NO_CHANGES = {"rev": 0, "saves": [], "library": []}
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*"}


def picture(puzzle_id, title, source="baby-dragon-v1"):
    """A made puzzle: one of the built-in pictures under a new id and title."""
    art = json.loads((APP / f"assets/puzzles/{source}.json").read_text())
    return {**art, "id": puzzle_id, "title": title}


def many_puzzles(count):
    """`count` saved pictures with long names."""
    return [picture(f"custom-{i}", f"A long puzzle name, number {i}, that keeps on going") for i in range(count)]


def first_level_id():
    """The id of level 1: the first file the levels list names."""
    first = json.loads((APP / "assets/puzzles.json").read_text())[0]
    return json.loads((APP / "assets" / first).read_text())["id"]


def chat_with(count):
    """A chat history of `count` text messages, taking turns."""
    messages = [{"id": i + 1, "from": (PLAYER, FRIEND)[i % 2], "to": (FRIEND, PLAYER)[i % 2], "kind": "text",
                 "client_id": f"c{i}", "at": 1_765_000_000_000 + i * 60_000,
                 "text": f"Message {i}: a longer line of chat so that the bubbles wrap onto two lines"}
                for i in range(count)]
    return {**NO_MESSAGES, "messages": messages}


class FakeServer:
    """jewels' server, faked. `replies` maps "METHOD /path" to a reply body, or to a list of
    (status, body) pairs given out in turn (the last one repeats). Every request is kept in
    `requests` as (method, path, body)."""

    def __init__(self, signed_in=True, **replies):
        self.signed_in = signed_in
        self.requests = []
        self.replies = {"GET /api/me": ME, "GET /api/messages": NO_MESSAGES, "GET /api/notifications": {},
                        "GET /api/saves": NO_CHANGES, "PUT /api/saves": {"results": {}},
                        "GET /api/mail": {"mail": [], "limit": 5}, **replies}

    def answer(self, route):
        request = route.request
        if request.method == "OPTIONS":
            return route.fulfill(status=204, headers=CORS)
        path = request.url.split(":8787", 1)[1].split("?", 1)[0]
        body = json.loads(request.post_data) if request.post_data else None
        self.requests.append((request.method, path, body))
        if not self.signed_in:
            return route.fulfill(status=401, json={"error": "Sign in."}, headers=CORS)
        reply = self.replies.get(f"{request.method} {path}", {})
        status = 200
        if isinstance(reply, list):
            status, reply = reply.pop(0) if len(reply) > 1 else reply[0]
        return route.fulfill(status=status, json=reply, headers=CORS)

    def sent(self, method, path):
        return [body for m, p, body in self.requests if m == method and p == path]


def open_app(page, size, server=None, puzzles=()):
    """Open jewels' start screen at `size` with `server` answering (a guest without one).
    Page errors are kept in page.errors, for the test to check."""
    server = server or FakeServer(signed_in=False)
    page.errors = []
    page.on("pageerror", lambda error: page.errors.append(str(error)))
    page.route("http://localhost:8787/**", server.answer)
    page.route(lambda url: not url.startswith(("http://127.0.0.1", "http://localhost")), lambda route: route.abort())
    if server.signed_in:
        page.add_init_script(f"localStorage.setItem('little-jewel:account', {json.dumps(json.dumps(ACCOUNT))})")
    if puzzles:
        page.add_init_script(f"localStorage.setItem('little-jewel:custom-puzzles', {json.dumps(json.dumps(list(puzzles)))})")
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto(URL)
    page.wait_for_selector("#levels li", state="attached")
    if server.signed_in:
        page.wait_for_selector("#chatButton:not([hidden])", state="attached")
    return server


def settle(page):
    page.wait_for_timeout(400)  # let a screen change and its transitions finish
