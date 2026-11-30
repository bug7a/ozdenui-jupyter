# Bismillah
"""gallery.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/gallery.ipynb: a field, a check box, a row of a table, a toast, a dialog, a log line and an
accordion, each on its own tab; then the app is drawn in the other theme and back.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import time

OTHER_THEME = {"light": "dark", "dark": "light"}


def show_tab(app, name):
    app.click_text(name)
    app.wait_text(f"Tab: {name}")


def click_seen(app, text, nth=0):
    """Clicks a text that may be lower in a ScrollArea of the app: the area scrolls to it first.
    WHY: click_text scrolls the notebook, not an area inside the app."""
    locator = app.frame.get_by_text(text, exact=True).nth(nth)
    locator.scroll_into_view_if_needed()
    app.click_element(locator)


def type_into(app, selector, text):
    """Clicks a field with the mouse and types with the keys, as a person does (on_change runs at every key)."""
    app.click_element(app.frame.locator(selector).first)
    app.notebook.page.keyboard.type(text)


def app_after_reload(notebook, text, seconds=20):
    """The app once its page was made again (set_theme), with a text of the new page.
    WHY notebook.app() again: the new page is in a new frame, and the old one is gone."""
    end = time.monotonic() + seconds
    while True:
        try:
            app = notebook.app()
            app.wait_text(text, seconds=2)
            return app
        except Exception:
            if time.monotonic() > end:
                raise
            time.sleep(0.3)


def play(notebook):
    app = notebook.app()
    app.wait_text("Change something.")
    theme = "dark" if "Theme: dark" in app.text() else "light"

    show_tab(app, "Fields")
    type_into(app, "input:visible", "Ada")
    app.wait_text("Name: Ada")

    show_tab(app, "Choices")
    app.click_text("Remember me")
    app.wait_text("Remember me: False")

    show_tab(app, "Lists")
    click_seen(app, "Mehmet Kaya")
    app.wait_text("Row: Mehmet Kaya")

    show_tab(app, "Messages")
    app.click_text("Success")
    app.wait_text("Saved.")
    app.wait_no_text("Saved.")  # WHY: the toast stands over the right end of the tabs until it goes
    app.click_text("Confirm")
    app.wait_text("The file will be deleted.")
    app.click_text("Yes, delete")
    app.wait_text("Deleted.")
    app.wait_no_text("The file will be deleted.")

    show_tab(app, "Views")
    click_seen(app, "Write a line")
    app.wait_text("A new line")

    show_tab(app, "Bars")
    app.click_text("Closed at the start")
    app.wait_text("Open: ['more', 'Closed at the start']")

    # The last button of the ToolBar draws the app again in the other theme (start() runs again), then back
    other = OTHER_THEME[theme]
    app.click_text(other.title())
    app = app_after_reload(notebook, f"Theme: {other}")
    show_tab(app, "Bars")  # WHY: a new page opens on the first tab
    app.click_text(theme.title())
    app = app_after_reload(notebook, f"Theme: {theme}")
    app.wait_text("Change something.")
