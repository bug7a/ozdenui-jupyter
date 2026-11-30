# Bismillah
"""charts.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/charts.ipynb: the live chart gets new values from its timer, then a channel of the SelectBox
draws only that channel.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import re

LIVE_LINE = re.compile(r"· (\d+) so far")


def live_count(app):
    """How many values the live chart got: its subtitle says it ("... · 7 so far")."""
    found = LIVE_LINE.search(app.text())
    if found is None:
        raise AssertionError("the live chart has no subtitle")
    return int(found.group(1))


def choose_option(app, text):
    """Clicks an option of an open list (SelectBox). WHY not click_text: the legends have the same texts."""
    app.click_element(app.frame.locator("[role=option]", has_text=text).first)


def play(notebook):
    app = notebook.app()
    app.wait_text("On the site now")
    count = live_count(app)
    app.wait_text(f"· {count + 2} so far")  # the timer of every() adds one each second

    app.click_text("All channels")  # the SelectBox (made before the charts, which say it too)
    choose_option(app, "Web")
    app.wait_text("Web only")
