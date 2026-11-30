# Bismillah
"""todo.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/todo.ipynb: the task of the second cell is in the list; the cell runs again and adds its task
while the app is shown; a typed task is added; three tasks are ticked and deleted (the confirm dialog); one is ticked.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

ADD_CELL = 2  # the cell that adds a task from code (0 is the Markdown cell)


def type_into(app, placeholder, text):
    """Clicks the field of this placeholder with the mouse and types the text. WHY not app.type(): its click of
    Playwright hit the top bar of JupyterLab when the field was near the top of the notebook."""
    field = app.frame.get_by_placeholder(placeholder, exact=True)
    app.click_element(field)
    field.fill("")
    app.notebook.page.keyboard.type(text)


def play(notebook):
    app = notebook.app()
    app.wait_text("Answer the e-mails")
    app.wait_text("4 tasks, 0 done")
    notebook.run_cell(ADD_CELL)
    app.wait_text("5 tasks, 0 done")
    type_into(app, "Buy milk", "Buy milk")
    app.press("Enter")
    app.wait_text("6 tasks, 0 done")
    app.click_text("Buy bread")
    app.click_text("Call the bank")
    app.click_text("Answer the e-mails")  # WHY the first one: the second one is below the end of the list
    app.wait_text("6 tasks, 3 done")
    app.click_text("Delete the done ones")
    app.wait_text("Delete them?")
    app.click_text("Delete")
    app.wait_text("3 tasks, 0 done")
    app.wait_no_text("Buy bread")
    app.click_text("Water the plants")
    app.wait_text("3 tasks, 1 done")
