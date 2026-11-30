# Bismillah
"""chat.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/chat.ipynb: the message the last cell sent from code (with Run All) has its joke; a question typed
into the chat gets its answer after the dots (the weather: a table), a second one too (the time); New chat starts
again; the last cell (a question from code) runs again and its joke comes.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import time

SEND_CELL = 3  # the cell that sends a message from code (0 is the Markdown cell)
JOKE_ENDINGS = ("attracts bugs.", "those who do not.", "may I join you?")  # the last words of the jokes
ANSWER_SECONDS = 10


def ask(app, question):
    """Types into the field of the chat with the keys and presses Enter, as a person does."""
    app.click_element(app.frame.get_by_placeholder("Ask the time, the weather, a joke...", exact=True))
    app.notebook.page.keyboard.type(question)
    app.press("Enter")


def wait_for_a_joke(app):
    end = time.monotonic() + ANSWER_SECONDS
    while not any(ending in app.text() for ending in JOKE_ENDINGS):
        if time.monotonic() > end:
            raise AssertionError("no joke came after the message sent from code")
        time.sleep(0.2)


def play(notebook):
    app = notebook.app()
    app.wait_text("Write help to see what I know.")
    app.wait_text("Tell me a joke")
    wait_for_a_joke(app)  # WHY first: the chat takes no Enter while an answer is on its way (busy)

    ask(app, "What is the weather like?")
    app.wait_text("Tomorrow", seconds=ANSWER_SECONDS)
    tables = app.evaluate("document.querySelectorAll('table td').length")
    if tables != 6:
        raise AssertionError(f"the answer is not drawn as Markdown: {tables} cells of a table")

    ask(app, "And the time?")
    app.wait_text("on the computer of the kernel", seconds=ANSWER_SECONDS)

    app.click_text("New chat")
    app.wait_no_text("Tomorrow")
    app.wait_no_text("Tell me a joke")

    notebook.run_cell(SEND_CELL)
    app.wait_text("Tell me a joke")
    wait_for_a_joke(app)
