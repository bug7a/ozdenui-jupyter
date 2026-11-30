# Bismillah
"""greeting.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/greeting.ipynb: Greet with no name, then a name with Enter and another one with the button.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""


def type_into(app, placeholder, text):
    """Clicks the field of this placeholder with the mouse and types the text. WHY not app.type(): its click of
    Playwright hit the top bar of JupyterLab when the field was near the top of the notebook."""
    field = app.frame.get_by_placeholder(placeholder, exact=True)
    app.click_element(field)
    field.fill("")
    app.notebook.page.keyboard.type(text)


def play(notebook):
    app = notebook.app()
    app.wait_text("What is your name?")
    app.click_text("Greet")
    app.wait_text("Write your name first.")
    type_into(app, "Ada", "Ada")
    app.press("Enter")
    app.wait_text("Hello, Ada!")
    type_into(app, "Ada", "Grace")
    app.click_text("Greet")
    app.wait_text("Hello, Grace!")
