# Bismillah
"""widget.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The widget of an app: the place in the output of a cell where its page is shown. Its view (web/notebook.js) makes a
frame for the page and carries the messages between the page and the app; what a view needs before the first message
(its size, its title, closed) is in its values.
WHY anywidget: a view of its own in JupyterLab, Notebook 7, VS Code and Colab with no extension to build or install.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import pathlib

import anywidget
import traitlets

_WEB_FOLDER = pathlib.Path(__file__).resolve().parent / "web"


class AppWidget(anywidget.AnyWidget):
    """The view of an App in a cell. The App makes it; a program never needs it."""

    _esm = _WEB_FOLDER / "notebook.js"
    _css = _WEB_FOLDER / "notebook.css"

    width = traitlets.Unicode("100%").tag(sync=True)  # a CSS width: "100%", "480px"
    height = traitlets.Int(480).tag(sync=True)  # px; the grip under the app changes it
    title = traitlets.Unicode("").tag(sync=True)
    resizable = traitlets.Bool(True).tag(sync=True)
    closed = traitlets.Bool(False).tag(sync=True)
    page_color = traitlets.Unicode("").tag(sync=True)  # the ground of the frame before the page draws it
    debug = traitlets.Bool(False).tag(sync=True)  # every message in the console of the browser
    version = traitlets.Unicode("").tag(sync=True)

    def __init__(self, description="", **values):
        super().__init__(**values)
        self._description = description

    def __repr__(self):
        # WHY: the text a notebook shows where it can not run the view (a viewer of saved notebooks, a terminal)
        return self._description or "OzdenUI app"
