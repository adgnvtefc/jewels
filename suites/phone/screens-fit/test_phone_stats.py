"""Stats, on a phone: opened from the name menu, it fits with only its list scrolling, shows the
four numbers and the fun facts from this account's saves, opens the longest puzzle's picture, and
shows the puzzles sent and received that the server counts."""

import json
import time

import pytest
from fake_jewels import APP, FakeServer, open_app, settle

from hotel.phone import SIZES, fit_problems

sizes = pytest.mark.parametrize("size", SIZES, ids=lambda s: f"{s[0]}x{s[1]}")
ASSETS = APP / "assets"
LEVELS = [json.loads((ASSETS / name).read_text()) for name in json.loads((ASSETS / "puzzles.json").read_text())[:3]]
DAY_MS = 86_400_000


def finished(art, moves, days_ago, rev):
    state = {"board": list(art["pixels"]), "shelf": [-1] * 24, "moves": moves, "selectedColor": None,
             "savedAt": int(time.time() * 1000) - days_ago * DAY_MS}
    return {"puzzle": art["id"], "state": state, "rev": rev}


def stats_server():
    saves = [finished(art, moves, days_ago, n + 1) for n, (art, moves, days_ago) in enumerate(zip(LEVELS, (120, 340, 75), (2, 1, 0), strict=True))]
    return FakeServer(**{"GET /api/saves": {"rev": len(saves), "saves": saves, "library": []},
                         "GET /api/stats": {"sent": 3, "received": 7}})


def open_stats(page, size):
    open_app(page, size, stats_server())
    settle(page)
    page.click("#accountButton")
    page.click("#openStats")
    page.wait_for_selector("#statSent:text('3')")
    settle(page)


@sizes
def test_stats_fit_and_show_the_numbers(page, size):
    open_stats(page, size)
    assert fit_problems(page, may_scroll=".stats-body") == []
    tiles = page.locator(".stat-tile").all_inner_texts()
    assert [t.split("\n")[-1] for t in tiles] == ["Levels done", "Free play done", "Total moves", "Average moves"]
    assert tiles[0].startswith("3/") and tiles[2].startswith("535") and tiles[3].startswith("178")
    facts = dict(t.split("\n", 1) for t in page.locator(".stat-words").all_inner_texts())
    assert facts["Longest puzzle"] == f"{LEVELS[1]['title']} · 340 moves"
    assert facts["Shortest puzzle"] == f"{LEVELS[2]['title']} · 75 moves"
    assert facts["Longest streak"] == "3 days" and facts["Current streak"] == "3 days"
    assert facts["Puzzles sent"] == "3" and facts["Puzzles received"] == "7"
    assert page.errors == []


def test_the_longest_puzzles_picture_opens(page):
    open_stats(page, SIZES[0])
    page.click("#statLongest")
    page.wait_for_selector("#savePicture")
    assert page.inner_text("#modalContent h2") == LEVELS[1]["title"]
    assert page.errors == []
