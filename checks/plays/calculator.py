# Bismillah
"""calculator.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/calculator.ipynb: 7 × 6 with the mouse, 12 + 7 with the keyboard (Enter after a clicked key),
a division by zero.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""



def wait_screen(app, text, seconds=10):
    """Until the screen (the first line of the page) shows this text."""
    app.frame.wait_for_function("(text) => document.body.innerText.trim().split('\\n')[0].trim() === text", arg=text,
                                timeout=seconds * 1000)


def play(notebook):
    app = notebook.app()
    wait_screen(app, "0")
    for key in ("7", "×", "6", "="):
        app.click_text(key)
    wait_screen(app, "42")
    # WHY Enter after a click: a key clicked with the mouse must not be pressed again by the Enter of the keyboard
    app.click_text("C")
    for key in ("1", "2", "+", "7", "Enter"):
        app.press(key)
    wait_screen(app, "19")
    app.press("Escape")
    wait_screen(app, "0")
    app.click_text("8")
    app.click_text("÷")
    # WHY the last "0": the screen may show a 0 too, above the key, or not (it shows 8 after the click on 8)
    app.click_element(app.frame.get_by_text("0", exact=True).last)
    app.click_text("=")
    wait_screen(app, "Error")
