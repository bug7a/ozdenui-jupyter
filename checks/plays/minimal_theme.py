# Bismillah
"""minimal_theme.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/minimal_theme.ipynb: in both apps (the one of the notebook's theme and the dark one) a check box,
a radio button, a row of the table and the accent button do their work, each in its own app.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""


def play_one(app, box_text, told):
    app.wait_text("Change something.")
    app.click_text(box_text)
    app.wait_text(told)
    app.click_text("Yearly")
    app.wait_text("Plan: Yearly")
    app.click_text("Grace Hopper")
    app.wait_text("Row: Grace Hopper")
    app.click_text("Send")
    app.wait_text("Sent.")


def play(notebook):
    first, dark = notebook.app(0), notebook.app(1)
    play_one(first, "Remember me", "Remember me: False")
    play_one(dark, "Send the news", "Send the news: True")
    if "Send the news: True" in first.text():
        raise AssertionError("a change of the dark app was told in the first one")
