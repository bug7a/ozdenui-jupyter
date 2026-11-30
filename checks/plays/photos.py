# Bismillah
"""photos.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/photos.ipynb: the picture of the last cell (Run All) is open; a click on a small picture opens it
large (its size comes back from the ImageView); the last cell runs again and puts its picture in the place of the old
one; another picture is chosen.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

NUMPY_CELL = 3  # add_picture("Waves", ...) (from 0, the Markdown cells too)
SIZE = "480 × 320 px"


def click_seen(app, text):
    """Clicks a small picture by its title. WHY scroll first: the list scrolls in itself, and click_text scrolls only
    the notebook."""
    tile = app.frame.get_by_text(text, exact=True).first
    tile.scroll_into_view_if_needed()
    app.click_element(tile)


def play(notebook):
    app = notebook.app()
    app.wait_text(f"Waves, {SIZE}")
    app.wait_text("9 pictures")

    click_seen(app, "Sunset")
    app.wait_text(f"Sunset, {SIZE}")

    notebook.run_cell(NUMPY_CELL)
    app.wait_text(f"Waves, {SIZE}")
    app.wait_text("9 pictures")  # WHY: a picture of the same title takes the place of the old one

    click_seen(app, "Forest")
    app.wait_text(f"Forest, {SIZE}")
