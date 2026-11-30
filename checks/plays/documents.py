# Bismillah
"""documents.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/documents.ipynb: the price the last cell set (with Run All) is in the report; a row of the tree
tells its path; a cell of the JsonEditor and a word of the JSON text are changed with the keys, and the report shows
both; the last cell runs again.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

PRICE_CELL = 3  # set_price("Cherry", 5.9) (from 0, the Markdown cells too)


def click_seen(app, text):
    """Clicks the shown one of a text. WHY: the panels of the other tabs hold the same texts, hidden."""
    app.click_element(app.frame.get_by_text(text, exact=True).locator("visible=true").first)


def show_tab(app, name):
    app.click_text(name)
    app.wait_text(f"Tab: {name}")


def play(notebook):
    app = notebook.app()
    app.wait_text("A shop in İzmir with 4 products, 3 of them in stock.")
    if "6.5" in app.text() or "5.9" not in app.text():
        raise AssertionError("the report does not show the price set by the last cell (5.9)")

    show_tab(app, "Tree")
    app.click_text("email")
    app.wait_text("owner.email (string)")

    show_tab(app, "Edit")
    click_seen(app, "İzmir")
    keyboard = notebook.page.keyboard
    keyboard.press("ControlOrMeta+A")
    keyboard.type("Ankara")
    app.press("Enter")
    app.wait_text("Changed on the Edit tab")

    show_tab(app, "JSON")
    code = app.frame.locator("textarea.code-editor-textarea")
    app.click_element(code)
    # WHY the place by code: End of macOS does not go to the end of a line, and a click lands where the text is drawn
    code.evaluate("(area) => { const at = area.value.indexOf('Fresh Fruit') + 'Fresh Fruit'.length; area.setSelectionRange(at, at); }")
    keyboard.type("s")
    app.wait_text("Changed on the JSON tab")

    show_tab(app, "Report")
    app.wait_text("Fresh Fruits")
    app.wait_text("A shop in Ankara")

    notebook.run_cell(PRICE_CELL)
    app.wait_text("The price of Cherry was set from a cell")
    app.wait_text("A shop in Ankara")  # WHY: the cell changed the dict the tabs changed before, not a copy
