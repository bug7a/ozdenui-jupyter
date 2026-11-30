# Bismillah
"""dialogs.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/dialogs.ipynb: the tooltip of a button under the mouse, each dialog answered (the answer shown
as a Python value), the four toasts.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

TOASTS = {"Success": "The file was saved.", "Error": "The disk is full.", "Warning": "The battery is low.",
          "Info": "A new version is out."}


def hover(app, text):
    """Moves the mouse over a text of the app, as a person does."""
    box = app.bring_into_view(app.frame.get_by_text(text, exact=True).first)
    app.notebook.page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)


def wait_line(app, text, seconds=10):
    """Until a line of the page is exactly this text (WHY: the answer "True" is in the tooltip "True or False" too)."""
    app.frame.wait_for_function("(text) => document.body.innerText.split('\\n').some(line => line.trim() === text)",
                                arg=text, timeout=seconds * 1000)


def answer(app, button, title, choice, expected):
    """Opens a dialog with its button, presses a button of the dialog and waits for the answer under them."""
    app.click_text(button)
    app.wait_text(title)
    app.click_text(choice)
    app.wait_no_text(title)
    wait_line(app, expected)


def play(notebook):
    app = notebook.app()
    hover(app, "Confirm")
    app.wait_text("True or False")
    hover(app, "Dialogs")
    app.wait_no_text("True or False")
    answer(app, "Alert", "The report is ready.", "OK", "None")
    answer(app, "Confirm", "Replace it?", "Replace", "True")
    answer(app, "Confirm", "Replace it?", "Cancel", "False")
    app.click_text("Prompt")
    app.wait_text("New folder")
    app.frame.locator("input").first.fill("Holidays")
    app.click_text("OK")
    app.wait_no_text("New folder")
    wait_line(app, "'Holidays'")
    answer(app, "Ask", "Save them?", "Don't save", '"Don\'t save"')
    for button, message in TOASTS.items():
        app.click_text(button)
        app.wait_text(message)
