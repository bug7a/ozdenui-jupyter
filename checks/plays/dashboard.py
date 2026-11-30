# Bismillah
"""dashboard.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/dashboard.ipynb: the timer changes the numbers, the switch stops it, Refresh changes them at once,
then the cell of set_kpi() sets the visitors from code.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

SET_KPI_CELL = 3  # set_kpi("visitors", 12500) (from 0, the Markdown cells too)
TICK_SECONDS = 3


def play(notebook):
    app = notebook.app()
    app.wait_text("Updated by the timer", seconds=TICK_SECONDS * 3)

    app.click("[role=switch]")  # the timer stops: the numbers change only when asked from now on
    app.wait_text("stopped")

    app.click_text("Refresh")
    app.wait_text("Updated by Refresh")
    app.wait_text("▲")

    notebook.run_cell(SET_KPI_CELL)
    app.wait_text("12,500")
    app.wait_text("Visitors was set from a cell")
