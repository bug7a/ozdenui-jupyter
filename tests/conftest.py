# Bismillah
"""conftest.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The fixtures of the tests: every App of a test is made with the fake link of fake_link.py (no widget, no kernel) and is
closed after it.
Usage: .venv/bin/python -m pytest tests

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import os
import threading

import pytest

os.environ.setdefault("MPLBACKEND", "Agg")  # WHY: a plot of a handbook cell is made on the app thread, not in a window

from ozdenui_jupyter import _output  # noqa: E402
from ozdenui_jupyter import app as app_module  # noqa: E402

from fake_link import FakeLink  # noqa: E402

# WHY: the plots of the handbook bring warnings of the libraries of matplotlib, not of this package
THIRD_PARTY_WARNINGS = r"ignore::DeprecationWarning:matplotlib\..*"
REQUEST_SECONDS = 3  # WHY: a question nobody answers waits 10 s in the package
THREAD_END_SECONDS = 2


def pytest_configure(config):
    config.addinivalue_line("filterwarnings", THIRD_PARTY_WARNINGS)


def _app_threads():
    return [thread for thread in threading.enumerate() if thread.name == "ozdenui-app"]


@pytest.fixture(autouse=True)
def fake_links(monkeypatch):
    """Every App of the test gets a FakeLink; the apps are closed after the test. The apps shown (the last line of a
    cell, run()) are in the list it gives."""
    shown = []
    monkeypatch.setattr(app_module, "_REQUEST_SECONDS", REQUEST_SECONDS)
    if hasattr(app_module, "_notebook_hint"):
        # WHY: the package keeps what the last page told of the notebook (its theme, its width) for the next app
        monkeypatch.setattr(app_module, "_notebook_hint", {"dark": False, "width": 0})
    app_module._look = {"theme": "", "make_link": FakeLink, "on_app": shown.append}
    threads_before = set(_app_threads())
    yield shown
    for app in list(app_module._apps):
        app.close()
    for thread in set(_app_threads()) - threads_before:
        thread.join(THREAD_END_SECONDS)
    # WHY: the package keeps the thread of a closed app in _output (it did, before the fix); a thread of a
    #     later test with the same id would print into that app.
    for ident, app in list(_output._thread_apps.items()):
        if app.is_closed:
            _output._thread_apps.pop(ident, None)
    app_module._look = None
    app_module._current = None
    app_module._thread_state.app = None
