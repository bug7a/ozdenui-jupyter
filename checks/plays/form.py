# Bismillah
"""form.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/form.ipynb: Send with empty fields and with a wrong e-mail (the fields are marked), then a whole
form (a course from the list, the rules ticked): the summary shows it, the second cell shows `sent`, Clear empties it.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

SENT_CELL = 2  # the cell that shows `sent` (0 is the Markdown cell)
TOAST_SECONDS = 15
MARKED = "Look at the marked fields."
KEY_DELAY_MS = 60  # WHY: keys with no pause scrambled the masked phone on a slow CI machine ("+1 (535) 501-0200")
CLEARED = ["Ada Lovelace", "ada@example.com", "8 letters or more", "+1 (555) 010-2030", "30"]  # by their placeholders


def type_into(app, placeholder, text):
    """Clicks the field of this placeholder and types the text key by key, as a person does (the phone field writes
    its own marks around the digits)."""
    app.click_element(app.frame.get_by_placeholder(placeholder, exact=True))
    app.notebook.page.keyboard.type(text, delay=KEY_DELAY_MS)


def cell_output(notebook, index):
    return notebook.page.evaluate("""(index) => {
        const area = document.querySelectorAll('.jp-Cell')[index].querySelector('.jp-OutputArea');
        return area ? area.innerText : '';
    }""", index)


def play(notebook):
    app = notebook.app()
    app.wait_text("Sign up for a course")
    app.click_text("Send")
    app.wait_text(MARKED)
    app.wait_no_text(MARKED, seconds=TOAST_SECONDS)
    type_into(app, "Ada Lovelace", "Ada Lovelace")
    type_into(app, "ada@example.com", "ada@example")
    type_into(app, "8 letters or more", "analytical-engine")
    type_into(app, "+1 (555) 010-2030", "5550102030")
    type_into(app, "30", "36")
    app.click_text("Send")
    app.wait_text(MARKED)
    type_into(app, "ada@example.com", ".com")
    app.click_text("Send")
    app.wait_text("Choose a course.")
    app.click_text("Choose a course")
    app.click_text("Data with pandas")
    app.click_text("Send")
    app.wait_text("Accept the rules of the course first.")
    app.click_text("I accept the rules of the course")
    app.click_text("Send")
    app.wait_text("Sent.")
    for value in ("Ada Lovelace", "ada@example.com", "17 letters", "+1 (555) 010-2030", "36", "Data with pandas"):
        try:
            app.wait_text(value)
        except Exception as error:
            # WHY: a timeout alone did not say which value of the summary was missing (the first CI run)
            shown = app.frame.evaluate("() => document.body.innerText")
            raise AssertionError(f"the summary has no {value!r}; the app shows: {shown!r}") from error
    notebook.run_cell(SENT_CELL)
    shown = cell_output(notebook, SENT_CELL)
    if "Ada Lovelace" not in shown or "Data with pandas" not in shown:
        raise AssertionError(f"the cell of `sent` shows: {shown!r}")
    app.click_text("Clear")
    app.frame.wait_for_function("""(placeholders) => placeholders.every(
        text => document.querySelector(`input[placeholder="${text}"]`).value === '')""", arg=CLEARED, timeout=10000)
