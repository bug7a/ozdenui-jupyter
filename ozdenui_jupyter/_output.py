# Bismillah
"""_output.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Where print() of an app goes: what a function of the app writes (start(), an event, a timer, a job of
run_in_background) goes to the lines under the app in its cell; what a cell writes goes to the cell as always.
WHY: an event runs after its cell has ended. The kernel put those lines into whichever cell ran last, or into no cell
at all (the log of JupyterLab), so a print() or the error of a click was not seen where the app is.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import sys
import threading

_thread_apps = {}  # the id of a thread -> the app whose code it runs (its app thread, a job)
_lock = threading.Lock()
_is_installed = False


def app_of_thread():
    """The app whose code runs on this thread, or None (a cell, a thread of the program)."""
    return _thread_apps.get(threading.get_ident())


def keep_thread(app):
    """This thread runs the code of the app (its app thread, a job): what it prints goes under the app."""
    _thread_apps[threading.get_ident()] = app


def forget_thread():
    _thread_apps.pop(threading.get_ident(), None)


class _Lines:
    """sys.stdout or sys.stderr: the lines of a thread of an app go to it, the others to the stream that was there.
    WHY not io.TextIOBase: its own encoding and errors (None) hid the ones of the stream of the kernel."""

    def __init__(self, stream, name):
        self._stream = stream
        self._name = name

    def write(self, text):
        app = app_of_thread()
        if app is None:
            return self._stream.write(text)
        app._console_write(self._name, str(text))
        return len(text)

    def writelines(self, lines):
        for line in lines:
            self.write(line)

    def flush(self):
        app = app_of_thread()
        if app is not None:
            app._flush_console()
        return self._stream.flush()

    def isatty(self):
        return False

    def __getattr__(self, name):
        # WHY: the kernel calls its own methods on sys.stdout (set_parent at every cell)
        return getattr(self._stream, name)


def install():
    """Puts the two streams in place, once for the process. WHY once: a stream put in later (LogView.capture_print())
    holds this one; a second one over it would take the lines of the apps before it."""
    global _is_installed
    with _lock:
        if _is_installed:
            return
        _is_installed = True
        sys.stdout = _Lines(sys.stdout, "out")
        sys.stderr = _Lines(sys.stderr, "err")
