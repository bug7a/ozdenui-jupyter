# Bismillah
"""counter.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/counter.ipynb: + twice, − once.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""


def play(notebook):
    app = notebook.app()
    app.wait_text("0")
    app.click_text("+")
    app.click_text("+")
    app.wait_text("2")
    app.click_text("−")
    app.wait_text("1")
