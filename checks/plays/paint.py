# Bismillah
"""paint.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/paint.ipynb: a pen and a width are chosen on the bar, lines are drawn with the mouse and counted
in Python, Undo takes the last one back, and Save gives the browser drawing.png (a real PNG).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import math
from pathlib import Path

DOWNLOAD_SECONDS = 20
PNG_START = b"\x89PNG\r\n\x1a\n"
WAVE = [(40 + step * 12, 150 + 50 * math.sin(step / 3)) for step in range(40)]  # x, y in the canvas
SCRIBBLE = [(120, 300), (200, 260), (280, 320), (360, 260), (440, 320)]
CIRCLE = [(600 + 60 * math.cos(turn / 12 * math.pi), 200 + 60 * math.sin(turn / 12 * math.pi)) for turn in range(25)]


def draw(app, points):
    """A line drawn with the mouse, as a person does: down, the moves, up."""
    canvas = app.frame.locator("canvas").first
    box = app.bring_into_view(canvas)
    mouse = app.notebook.page.mouse
    mouse.move(box["x"] + points[0][0], box["y"] + points[0][1])
    mouse.down()
    for x, y in points[1:]:
        mouse.move(box["x"] + x, box["y"] + y, steps=2)
    mouse.up()


def play(notebook):
    app = notebook.app()
    app.wait_text("0 lines")

    app.click("[aria-label='The pen: Cyan']")
    app.wait_text("The pen: Cyan")
    app.click("[aria-label='Width 8']")
    app.wait_text("The width: 8")
    draw(app, WAVE)
    app.wait_text("1 line")
    draw(app, SCRIBBLE)
    app.wait_text("2 lines")

    app.click("[aria-label='Undo the last line']")
    app.wait_text("1 line")

    app.click("[aria-label='The pen: Orange']")
    app.wait_text("The pen: Orange")
    draw(app, CIRCLE)
    app.wait_text("2 lines")

    with notebook.page.expect_download(timeout=DOWNLOAD_SECONDS * 1000) as download:
        app.click_text("Save")
    if download.value.suggested_filename != "drawing.png":
        raise AssertionError(f"the download is named {download.value.suggested_filename}")
    if Path(download.value.path()).read_bytes()[:8] != PNG_START:
        raise AssertionError("the download is not a PNG")
    app.wait_text("drawing.png goes to the downloads of the browser")
