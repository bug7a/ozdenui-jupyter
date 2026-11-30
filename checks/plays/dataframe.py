# Bismillah
"""dataframe.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/dataframe.ipynb: a click on a row, a region in the SelectBox, then the cell that changes the
data runs again and the app shows its new numbers.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

CHANGE_CELL = 4  # the cell that gives July to the app (from 0, the Markdown cells too)


def count_line(app):
    """The line over the table: "42 rows · $123,456"."""
    return next(line for line in app.text().splitlines() if " rows · $" in line)


def choose_option(app, text):
    """Clicks an option of an open list (SelectBox). WHY not click_text: the same text is in the rows of the table."""
    app.click_element(app.frame.locator("[role=option]", has_text=text).first)


def play(notebook):
    app = notebook.app()
    app.wait_text("168 rows")  # "Run all" gave July before the page of the app was ready

    app.click_text("Coffee")  # the first row: the table is sorted by its first column
    app.wait_text("Coffee, North")
    app.wait_text("Jan: ")

    app.click_text("All regions")
    choose_option(app, "South")
    app.wait_text("42 rows")

    before = count_line(app)
    notebook.run_cell(CHANGE_CELL)  # July again, with other numbers
    app.wait_no_text(before)
    app.wait_text("42 rows")
