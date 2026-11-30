# Bismillah
"""game.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/game.ipynb: Play is clicked (so the keys come to the app), the arrow keys move the square by its
steps, and the timer counts the seconds down.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import time

STEP = 22  # STEP of the notebook: px of one key
KEYS = ["ArrowRight", "ArrowRight", "ArrowRight", "ArrowDown", "ArrowDown"]
MOVE_SECONDS = 5


def place_of(player):
    """The place of the square in its field. WHY not its box on the screen: an arrow key may scroll the notebook too."""
    return player.evaluate("(element) => [element.offsetLeft, element.offsetTop]")


def play(notebook):
    app = notebook.app()
    app.wait_text("Time: 30")
    player = app.frame.locator("[aria-label='The player']")
    app.click_text("Play")
    time.sleep(0.3)  # WHY: the square goes to the middle first
    start_left, start_top = place_of(player)
    for key in KEYS:
        app.press(key)
    end = time.monotonic() + MOVE_SECONDS
    while place_of(player) != [start_left + 3 * STEP, start_top + 2 * STEP]:
        if time.monotonic() > end:
            raise AssertionError(f"the square is at {place_of(player)}, not 3 steps right and 2 down of {start_left, start_top}")
        time.sleep(0.2)
    app.wait_text("Time: 28", seconds=5)
