# Bismillah
"""plot_explorer.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/plot_explorer.ipynb: the frequency goes up two steps with the arrow key (a new plot each time),
then the cell of set_params() runs again and the sliders and the plot come back to its values.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

SET_PARAMS_CELL = 3  # set_params(frequency=2.5, damping=0.1) (from 0, the Markdown cells too)
FREQUENCY_SLIDER = 1  # the sliders of the page in order: amplitude, frequency, damping, the two knobs of the range


def picture_address(app):
    """The address of the picture the ImageView shows now (a new plot is a new address)."""
    return app.evaluate("() => Array.from(document.querySelectorAll('img')).map(image => image.src).find(src => src.startsWith('data:image/png')) || ''")


def press_on_slider(app, number, key, times=1):
    """Gives the keys to a slider, as a person does after Tab: each key is one step of it."""
    slider = app.frame.locator("[role=slider]").nth(number)
    slider.focus()
    for _ in range(times):
        app.press(key)


def play(notebook):
    app = notebook.app()
    app.wait_text("sin(2π · 2.5x)")  # "Run all" ran set_params() before the page of the app was ready
    first_plot = picture_address(app)

    press_on_slider(app, FREQUENCY_SLIDER, "ArrowRight", times=2)
    app.wait_text("sin(2π · 2.7x)")
    if picture_address(app) == first_plot:
        raise AssertionError("the plot was not drawn again")

    notebook.run_cell(SET_PARAMS_CELL)
    app.wait_text("sin(2π · 2.5x)")
