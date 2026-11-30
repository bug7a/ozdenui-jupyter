# Bismillah
"""app.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The app in the output of a cell, and the bridge to its page.

Threads:
- The main thread of the kernel runs the cells and takes the messages of the page (a click, an answer): it only puts
  them in the queue, so a cell never waits for the app and the app never runs inside a cell.
- The app thread runs the code of the app: start(page), every event handler, every timer and call_soon() task, one at
  a time. The code of the app never needs a lock.
- A cell, a background job (run_in_background) or another thread may change objects too: their commands go to the app
  thread, in order.

The commands of a task are sent to the page together, when the task ends (flush): one message for a whole start().
The page is a frame of its own in the output of the cell (web/notebook.js makes it), with basic.js, the bridge and the
components the commands need (they come with the first command that needs them).
A page that is made again (the notebook was opened again, a cell was moved, set_theme()) runs start() again.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import itertools
import os
import queue
import re
import sys
import threading
import time
import traceback

from . import _loader, _output
from . import values as _values

_THEMES = ("light", "dark", "auto")
_PAGE_LANGUAGE = "en"  # the lang of the page of a view (notebook.js) and of a look
_STYLES = ("", "minimal")
_DARK_PAGE_COLOR = "#1C1C1B"
_LIGHT_PAGE_COLOR = "#FFFFFF"
_DEFAULT_SIZE = ("100%", 480)
_MIN_HEIGHT = 120  # the grip of the view stops here too
_GAP_SECONDS = 1.0  # a missing event (a message of the page that was lost) holds the ones after it at most this long
_MIN_REPEAT_SECONDS = 0.001  # WHY: every(0) waited 0 s, so its thread spun a whole CPU core
_REQUEST_SECONDS = 10  # an answer of the page (measure(), ask(), evaluate()) is waited for at most this long
_CONSOLE_DELAY_SECONDS = 0.1  # the lines printed by the app go to the view together, at most this late
_CONSOLE_KEPT_LINES = 500  # the last lines printed while no view was there: the next view shows them
_current = None  # the app made last: a cell that makes or changes objects talks to it
_thread_state = threading.local()  # with app: in a cell, the app of the objects made in the block
_apps = []  # the apps of this kernel that are not closed
_look = None  # python -m ozdenui_jupyter look: {"theme", "on_app"} (_look.py), else None
_request_numbers = itertools.count(1)
_page_numbers = itertools.count(1)
_EARLY_START_SECONDS = 10  # the cell that makes an app waits at most this long for its first start()
_EARLY_COMMANDS_MAX = 20000  # an app nobody shows keeps no more commands than this for its first page
_notebook_hint = {"dark": False, "width": 0}  # what the last page told of the notebook: the guess of the next app


def _check_accent(style, accent, accent_dark):
    for name, color in (("accent", accent), ("accent_dark", accent_dark)):
        if not isinstance(color, str):
            raise TypeError(f'App({name}={color!r}): a color as a text, Ex: "#2A78D6"')
    if accent_dark and not accent:
        raise ValueError("App(accent_dark=...): it goes with accent=...")
    if accent and style != "minimal":
        raise ValueError('App(accent=...): the color of the minimal look; give style="minimal" too')


_LANGUAGE = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*")


def _check_language(language):
    if not isinstance(language, str) or not _LANGUAGE.fullmatch(language):
        raise ValueError(f'App(language={language!r}): a language tag, Ex: "en", "tr", "de-CH"')


def _css_width(width):
    if isinstance(width, bool) or not isinstance(width, (int, float, str)):
        raise TypeError(f'App(size=({width!r}, ...)): the width is a number (px) or a text like "100%"')
    if isinstance(width, str):
        return width.strip() or _DEFAULT_SIZE[0]
    return f"{int(width)}px"


def _check_height(height):
    if isinstance(height, bool) or not isinstance(height, (int, float)):
        raise TypeError(f"App(size=(..., {height!r})): the height is a number of px (a notebook has no height of its own)")
    return max(_MIN_HEIGHT, int(height))


def current_app():
    """The app of this thread (its start(), an event, a timer, a job), the one of a "with app:" block, or the app made
    last (a cell)."""
    app = getattr(_thread_state, "app", None) or _output.app_of_thread() or _current
    if app is None:
        raise RuntimeError("ozdenui: make the objects in start(page): App(start) shows the app in the cell")
    return app


def _shell():
    try:
        from IPython import get_ipython
    except ImportError:
        return None
    return get_ipython()


def _kernel():
    """The kernel of Jupyter this code runs in, or None (a terminal, a script, an IPython without a notebook)."""
    return getattr(_shell(), "kernel", None)


def _this_run_of_a_cell():
    """(the id of the cell, the id of this run of it), or None when the notebook does not tell its cells
    (JupyterLab, Notebook 7 and VS Code do)."""
    kernel = _kernel()
    if kernel is None:
        return None
    try:
        parent = kernel.get_parent() if hasattr(kernel, "get_parent") else kernel._parent_header
    except Exception:  # WHY: a kernel of another kind; only the closing of old apps is lost
        return None
    cell = ((parent or {}).get("metadata") or {}).get("cellId")
    run = ((parent or {}).get("header") or {}).get("msg_id")
    return (cell, run) if cell and run else None


# *** THE TIME AND THE FILES OF THE APP, from any function: from ozdenui_jupyter import every, open_file

def every(milliseconds, task):
    """Runs task() again and again (the loop() of basic.js). Returns a function that stops it."""
    return current_app().every(milliseconds, task)


def after(milliseconds, task):
    """Runs task() once, after a time. Returns a function that cancels it."""
    return current_app().after(milliseconds, task)


def call_soon(task):
    """Runs task() on the app thread, after the task that runs now. Any thread may call it."""
    current_app().call_soon(task)


def run_in_background(job, *args):
    """Runs job(*args) on a thread of its own, so the app does not wait for it (see App.run_in_background).
    Returns the thread."""
    return current_app().run_in_background(job, *args)


def open_file(file_types=(), directory="", multiple=False):
    """The path of a file chosen in the file dialog of the app (a list with multiple=True), or None. The files are the
    ones of the computer of the kernel. file_types: ("Images (*.png;*.jpg)", ...)"""
    return current_app().open_file(file_types, directory, multiple)


def save_file(file_name="", file_types=(), directory=""):
    """The path to save to (on the computer of the kernel), or None."""
    return current_app().save_file(file_name, file_types, directory)


def choose_folder(directory=""):
    """The path of the chosen folder (on the computer of the kernel), or None."""
    return current_app().choose_folder(directory)


def download(data, file_name="", media_type=""):
    """Gives a file to the browser, which saves it on the computer of the person (not of the kernel). data: a path, bytes
    or a text."""
    return current_app().download(data, file_name, media_type)


class WindowClosed(Exception):
    """The app was closed while the code waited for an answer (a dialog)."""


class _Answer:
    """An answer the code waits for (a dialog, a question to the page): from the page, or None when it can not come
    (the object could not be made, the page was made again, the app was closed). Only the first one counts."""

    def __init__(self):
        self.value = None
        self.is_given = threading.Event()

    def give(self, value):
        if self.is_given.is_set():
            return
        self.value = value
        self.is_given.set()


class _EventOrder:
    """Puts the events of the page back in the order they happened (the numbers of send() in bridge.js) and gives each
    one to deliver(event). WHY the gap timer: an event that never came left a hole in the numbers, and every event
    after it waited for ever; the hole is skipped after _GAP_SECONDS."""

    def __init__(self, deliver):
        self._deliver = deliver
        self._lock = threading.Lock()
        self._next_number = 1
        self._waiting = {}
        self._actions = []  # (number, action): what waits until every event up to number is delivered
        self._gap_timer = None

    def add(self, number, event):
        with self._lock:
            if number < self._next_number:
                self._deliver(event)  # WHY: it came after its hole was skipped; late is better than lost
                return
            self._waiting[number] = event
            self._deliver_in_order()

    def when_delivered(self, number, action):
        """Calls action() once every event up to this number is delivered (or skipped as a hole): what it puts in the
        queue comes after them."""
        with self._lock:
            if number < self._next_number:
                action()
                return
            self._actions.append((number, action))
            self._deliver_in_order()

    def _deliver_in_order(self):
        has_moved = False
        while self._next_number in self._waiting:
            self._deliver(self._waiting.pop(self._next_number))
            self._next_number += 1
            has_moved = True
        self._run_due_actions()
        is_waiting = bool(self._waiting or self._actions)
        # WHY again when it moved: the hole in front is a new one and gets its own _GAP_SECONDS
        if self._gap_timer is not None and (has_moved or not is_waiting):
            self._gap_timer.cancel()
            self._gap_timer = None
        if is_waiting and self._gap_timer is None:
            timer = threading.Timer(_GAP_SECONDS, lambda: self._skip_gap(timer))
            timer.daemon = True
            self._gap_timer = timer
            timer.start()

    def _run_due_actions(self):
        due = [entry for entry in self._actions if entry[0] < self._next_number]
        if not due:
            return
        self._actions = [entry for entry in self._actions if entry[0] >= self._next_number]
        for _number, action in due:
            action()

    def _skip_gap(self, timer):
        with self._lock:
            if self._gap_timer is not timer:
                return  # WHY: cancelled while it waited for the lock
            self._gap_timer = None
            if self._waiting:
                self._next_number = min(self._waiting)
            elif self._actions:
                self._next_number = min(number for number, _action in self._actions) + 1
            self._deliver_in_order()


class _Timer:
    """Runs a task on the app thread after a time, once or again and again. stop() ends it."""

    def __init__(self, app, milliseconds, task, repeat):
        self._app = app
        self._seconds = max(0, milliseconds) / 1000
        if repeat:
            self._seconds = max(self._seconds, _MIN_REPEAT_SECONDS)
        self._task = task
        self._repeat = repeat
        self._stopped = threading.Event()
        self._is_queued = False  # WHY: a slow task must not pile up ticks in the queue
        if app._is_closed:
            self._stopped.set()
            return
        app._timers.add(self)
        threading.Thread(target=self._wait_and_queue, name="ozdenui-timer", daemon=True).start()

    def stop(self):
        self._stopped.set()
        self._app._timers.discard(self)

    def _wait_and_queue(self):
        while not self._stopped.wait(self._seconds):
            if not self._is_queued:
                self._is_queued = True
                self._app.call_soon(self._run)
            if not self._repeat:
                self._app._timers.discard(self)
                return

    def _run(self):
        self._is_queued = False
        if self._stopped.is_set():
            return
        self._task()


class _WidgetLink:
    """The way to the views of the app in a notebook: its widget. Every view gets every message; each one takes what
    is written to it (the view and the page in the message)."""

    def __init__(self, app, values):
        from .widget import AppWidget

        self.widget = AppWidget(description=f"OzdenUI app {app._title!r}: it is shown in a notebook that runs it", **values)
        self.widget.on_msg(lambda _widget, content, _buffers: app._on_message(content))

    def post(self, message):
        self.widget.send(message)

    def set_value(self, name, value):
        setattr(self.widget, name, value)

    def show(self, app):
        from IPython.display import display

        display(self.widget)

    def mimebundle(self, **options):
        return self.widget._repr_mimebundle_(**options)


class App:
    """An app in the output of a cell: App(start, size=("100%", 420)). The last line of the cell shows it (App(...) or
    App(...).run()); start(page) makes its objects: App(...) runs it at once, and its drawing goes to the page when the
    page is there (also with Run All, the next cells find its objects).
    size: (width, height): the width is px or a CSS text ("100%", the width of the cell), the height px; the grip under
    the app changes the height (resizable=False takes it away).
    theme: "auto" (default: the theme of the notebook), "light" or "dark". In a dark app every component takes its dark
    look unless it is given another one, and the plain objects and the page are dark too. app.theme: "light" or "dark".
    app.set_theme("dark") draws the app again in another theme: the page is made again and start() runs again.
    style: "" (default: the usual looks) or "minimal": small and made of lines (minimal / minimalDark, by the theme), for
    the components that have it. accent: a color of the minimal look ("#2A78D6"), accent_dark: its color in a dark app.
    title: the name of the app for a screen reader (the title of its frame).
    language: the language of the page ("en"; "tr", "de"...): the capitals of the texts (a Turkish "i" becomes "İ") and
    the numbers a component writes itself (the counts of a table) follow it; the values you give stay as they are.
    app.language.
    Running the cell again closes the app the cell made before; app.close() closes it from the code."""

    def __init__(self, start, title="OzdenUI", size=_DEFAULT_SIZE, components=(), debug=False, theme="auto", style="",
                 accent="", accent_dark="", resizable=True, language="en"):
        global _current
        if theme not in _THEMES:
            raise ValueError(f'App(theme={theme!r}): it is "light", "dark" or "auto"')
        if _look and _look["theme"]:
            theme = _look["theme"]
        if style not in _STYLES:
            raise ValueError(f'App(style={style!r}): it is "" or "minimal"')
        _check_accent(style, accent, accent_dark)
        _check_language(language)
        if not callable(start):
            raise TypeError("App(start): start is a function that takes the page: def start(page): ...")
        width, height = size
        self.style = style
        self.accent = accent
        self.accent_dark = accent_dark
        self.language = language
        self._wanted_theme = theme
        self.theme = "dark" if theme == "dark" else "light"  # "auto": the view tells it before start() runs
        self.size = (_css_width(width), _check_height(height))
        self._start = start
        self._title = str(title)
        self._components = list(components)  # more components to load before start() (Ex: ["Gauge"])
        self._debug = bool(debug)
        self._tasks = queue.Queue()
        self._ready = threading.Event()
        self._event_order = _EventOrder(self._queue_event)
        self._timers = set()
        self._app_thread_id = None
        self._commands = []
        self._other_thread_commands = []
        self._other_thread_lock = threading.Lock()
        self._is_other_thread_flush_queued = False
        self._objects = {}  # id -> object, so an event finds its object
        self._leaving = {}  # id -> an object the page removed, until the events it sent before are handled
        self._callbacks = {}  # id -> (handler, positional count, owner id): Python functions given to the page
        self._pending_answers = {}  # a callback id or an object id -> the _Answer a code waits for
        self._requests = {}  # the number of a question to the page -> its _Answer
        self._failed_ids = set()  # the objects the page could not make (an answer that belongs to one gets None)
        self._page_end_tasks = []  # run when the objects of the page are gone (closed, made again)
        self._uploads = {}  # files that come from the page (a FilePicker): see files.py
        self._is_closed = False
        self._is_loading_for_theme = False  # set_theme() makes the page again: no command goes to it until it is ready
        self._notebook_dark = False  # what the view told of the notebook around it
        self._page_size = (0, 0)
        self._newest_page = None  # (view, page): the page that told it was ready last (the main thread)
        self._live_page = None  # (view, page): the page the commands go to (the app thread)
        self._loaded_files = set()  # the files the live page has (the app thread)
        self._early_commands = []  # the commands of the first start(), until the first page is ready
        self._early_overflow = False  # too many of them: the first page runs start() again instead
        self._early_theme = ""  # the theme the first start() took
        self._early_done = threading.Event()
        self._console_lock = threading.Lock()
        self._console_waiting = []  # (stream, text) not sent yet
        self._console_kept = []  # the last lines, for a view that comes later
        self._console_timer = None
        self._cell = _this_run_of_a_cell()
        self.page = None
        self.basic_version = ""
        self.timings = {}  # milliseconds from the App: "start_done", "page_ready", "first_draw_sent"
        self.started_at = time.perf_counter()
        page_color = _DARK_PAGE_COLOR if theme == "dark" else ""
        values = {"width": self.size[0], "height": self.size[1], "title": self._title, "resizable": bool(resizable),
                  "page_color": page_color, "debug": self._debug, "version": _version()}
        if _look:
            self._link = _look["make_link"](self, values)
        else:
            if _kernel() is not None:
                _output.install()
            self._link = _WidgetLink(self, values)
        self._close_older_runs_of_this_cell()
        _apps.append(self)
        _current = self
        threading.Thread(target=self._run_app_thread, name="ozdenui-app", daemon=True).start()
        self._wait_for_early_start()

    def _wait_for_early_start(self):
        """WHY: Run All runs the next cells before the page of the app is ready; a cell that read view["label"] got a
        KeyError. start() runs at once, before the cell goes on, and its commands wait for the page."""
        end = time.monotonic() + _EARLY_START_SECONDS
        while not self._early_done.wait(0.01):
            if self._pending_answers or time.monotonic() > end:
                return  # WHY: start() waits for a dialog (it needs the page), or is slow: the cell goes on

    # *** SHOWING IT:

    def run(self):
        """Shows the app in the output of the cell (as the last line of a cell does with App(...)). It returns at once:
        the app goes on after the cell, and its events run when they come. WHY run(): a program of OzdenUI for Python
        ends with App(...).run(), and runs here as it is."""
        if _look:
            _look["on_app"](self)
            return None
        if _kernel() is None:
            raise RuntimeError("ozdenui: an app of ozdenui_jupyter is shown in a cell of a notebook (JupyterLab, Notebook, "
                               "VS Code, Colab). In a terminal, a window of OzdenUI for Python opens it: pip install ozdenui")
        self._link.show(self)
        return None

    def show(self):
        """The same as run(): shows the app in the output of the cell."""
        return self.run()

    def _repr_mimebundle_(self, **options):
        # WHY: App(...) as the last line of a cell shows the app, as a widget does
        if _look:
            _look["on_app"](self)
            return {"text/plain": repr(self)}
        return self._link.mimebundle(**options)

    def __repr__(self):
        return f"<OzdenUI app {self._title!r}>"

    def __enter__(self):
        """with app: in a cell, the objects made in the block go to this app (not to the one made last)."""
        _thread_state.app = self
        return self

    def __exit__(self, *error):
        _thread_state.app = None
        return False

    # *** RUN:

    def close(self):
        """Ends the app (from any thread): its timers stop, the code that waits for a dialog gets WindowClosed, and its
        place in the notebook says it was closed."""
        if self._is_closed:
            return
        self._is_closed = True
        if self in _apps:
            _apps.remove(self)
        for timer in list(self._timers):
            timer.stop()
        self._end_page_tasks()
        for answer in list(self._pending_answers.values()) + list(self._requests.values()):
            answer.give(None)
        self._link.set_value("closed", True)
        self._flush_console()
        self._early_done.set()
        self._tasks.put(None)

    @property
    def is_closed(self):
        return self._is_closed

    def set_title(self, title):
        """The name of the app for a screen reader (the title of its frame)."""
        self._title = str(title)
        self._link.set_value("title", self._title)

    def set_size(self, width=None, height=None):
        """A new size of the app in the cell: the width in px or a CSS text ("100%"), the height in px."""
        new_width = self.size[0] if width is None else _css_width(width)
        new_height = self.size[1] if height is None else _check_height(height)
        self.size = (new_width, new_height)
        self._link.set_value("width", new_width)
        self._link.set_value("height", new_height)

    def set_theme(self, theme):
        """Draws the app again in another theme: "light", "dark" or "auto" (the theme of the notebook). The page is made
        again and start() runs again: its objects start again (a text typed in a field is gone), what the program keeps
        in its own variables stays. app.theme is the new one in that start(). Any thread may call it."""
        if theme not in _THEMES:
            raise ValueError(f'set_theme({theme!r}): it is "light", "dark" or "auto"')
        self.call_soon(lambda: self._change_theme(theme))

    def call_soon(self, task):
        """Runs task() on the app thread, after the task that runs now. Any thread may call it."""
        self._tasks.put(task)

    def every(self, milliseconds, task):
        """Runs task() again and again (the loop() of basic.js). Returns a function that stops it."""
        return _Timer(self, milliseconds, task, repeat=True).stop

    def after(self, milliseconds, task):
        """Runs task() once, after a time. Returns a function that cancels it."""
        return _Timer(self, milliseconds, task, repeat=False).stop

    def run_in_background(self, job, *args):
        """Runs job(*args) on a thread of its own, so the app does not wait for it. The job may change objects (a
        progress bar) and wait for a dialog (Dialog.confirm); it may not measure(), ask() or flush(). What it prints
        goes under the app. Returns the thread."""

        def run_job():
            _output.keep_thread(self)
            try:
                job(*args)
            except Exception:
                _print_error()
            finally:
                self._flush_console()
                _output.forget_thread()

        thread = threading.Thread(target=run_job, name="ozdenui-job", daemon=True)
        thread.start()
        return thread

    def flush(self):
        """Sends the waiting commands to the page now (a long task can show its progress)."""
        self._check_app_thread("flush()")
        if not self._commands:
            return None
        commands, self._commands = self._commands, []
        if self._live_page is None and not self._ready.is_set() and not self._is_closed:
            self._keep_early(commands)
            return None
        if self._is_closed or self._is_loading_for_theme or self._live_page is None:
            return None  # WHY: no page takes them; the next page runs start() again
        view, page = self._live_page
        self._link.post({"t": "apply", "view": view, "page": page, "commands": self._with_scripts(commands)})
        if "first_draw_sent" not in self.timings:
            self._mark("first_draw_sent")
        return None

    def evaluate(self, script):
        """Runs JavaScript on the page and returns its value (after the waiting commands). A Promise is waited for."""
        return self._python_value(self._request("evaluate", script=str(script)))

    # *** FILES: the dialogs of the app show the files of the computer of the kernel (files.py).

    def open_file(self, file_types=(), directory="", multiple=False):
        """The path of the chosen file (a list with multiple=True), or None."""
        from . import files

        return files.open_file_dialog(self, file_types, directory, multiple)

    def save_file(self, file_name="", file_types=(), directory=""):
        """The path to save to, or None."""
        from . import files

        return files.save_file_dialog(self, file_name, file_types, directory)

    def choose_folder(self, directory=""):
        """The path of the chosen folder, or None."""
        from . import files

        return files.choose_folder_dialog(self, directory)

    def download(self, data, file_name="", media_type=""):
        """Gives a file to the browser, which saves it on the computer of the person: data is a path, bytes or a text.
        file_name: the name it gets ("" : the name of the path, else "download")."""
        from . import files

        message = files.download_message(data, file_name, media_type)
        self._link.post(dict(message, t="download"))

    # *** THE APP THREAD:

    def _run_app_thread(self):
        self._app_thread_id = threading.get_ident()
        _output.keep_thread(self)
        try:
            self._run_task(self._start_early)
            self._mark("start_done")
            self._early_done.set()
            self._run_tasks_until(lambda: False)
        except WindowClosed:
            return
        finally:
            self._early_done.set()
            self._flush_console()
            _output.forget_thread()  # WHY: a later thread of the program may get the same id

    def _start_early(self):
        """The first start(), before any page is there: in the theme and the width the last page of the notebook told
        (a guess for the first app of a kernel: light). Its commands wait in _early_commands."""
        if self._wanted_theme == "auto":
            self.theme = "dark" if _notebook_hint["dark"] else "light"
        self._early_theme = self.theme
        width = self.size[0]
        guessed_width = int(width[:-2]) if width.endswith("px") and width[:-2].isdigit() else (_notebook_hint["width"] or 800)
        self._page_size = (guessed_width, self.size[1])
        self._live_page = None
        self._loaded_files = set(_loader.BOOT_FILES)
        self._make_page()
        self._load_components()
        self._add_accent_packages()
        self._start(self.page)

    def _keep_early(self, commands):
        if self._early_overflow:
            return
        self._early_commands.extend(commands)
        if len(self._early_commands) > _EARLY_COMMANDS_MAX:
            self._early_commands = []
            self._early_overflow = True  # WHY: a timer of an app nobody showed filled the memory

    def _take_first_page(self):
        """The first page is ready: the commands of the first start() go to it. Another theme than the guess (an
        "auto" app in a notebook of the other theme), or too many commands: start() runs again for it."""
        self._mark("page_ready")
        if self._newest_page is None:
            return  # WHY: the view went away before this task ran
        if self._early_overflow or self.theme != self._early_theme:
            self._early_commands = []
            self._start_again()
            return
        self._live_page = self._newest_page
        self._loaded_files = set(_loader.BOOT_FILES)
        width, height = self._page_size
        self.page._values.update(width=width, height=height)
        self._commands = self._early_commands + self._commands
        self._early_commands = []

    def _start_page(self):
        self._live_page = self._newest_page
        self._loaded_files = set(_loader.BOOT_FILES)
        self._make_page()
        self._load_components()
        self._add_accent_packages()
        self._start(self.page)

    def _make_page(self):
        from .objects import Page

        if self.language != _PAGE_LANGUAGE:
            self._send({"op": "language", "value": self.language})  # WHY first: a component reads it when it is made
        self.page = Page(self, *self._page_size)
        if self.theme == "dark":
            self.page.color = _DARK_PAGE_COLOR

    def _run_tasks_until(self, is_done):
        while not is_done():
            task = self._tasks.get()
            if task is None:
                self._tasks.put(None)  # WHY: an outer loop (a dialog waits in a task) must stop too
                raise WindowClosed()
            self._run_task(task)

    def _run_task(self, task):
        # WHY its own "with" blocks: a task that runs while another one waits for a dialog (a click, a timer) made
        #      its objects in the open block of that one; a task that failed in a block leaves nothing open either.
        outer_containers = self._containers()
        _thread_state.containers = []
        try:
            task()
        except WindowClosed:
            raise
        except Exception:
            _print_error()
        finally:
            _thread_state.containers = outer_containers
        try:
            self.flush()
        except Exception:
            traceback.print_exc()
        self._flush_console()

    def _wait_for(self, is_done):
        """Runs the other tasks until is_done(): the code that waits (Dialog.confirm()) keeps the app working."""
        self._check_app_thread("waiting for an answer")
        self.flush()
        self._run_tasks_until(is_done)

    def _call_static(self, target, method, page_args, wait_for_answer=False, keep=None):
        """Calls a function of a component (Toast.show, Dialog.confirm). wait_for_answer: the function gives a
        Promise; its value is returned, and the app keeps working while the code waits for it.
        keep: the id of the Python object that stands for what the function returns (a bubble)."""
        command = {"op": "static", "target": target, "method": method, "args": page_args}
        if keep:
            command["keep"] = keep
        if not wait_for_answer:
            self._send(command)
            return None
        self._check_can_wait(f"{target}.{method}()")  # WHY before the command: no dialog nobody waits for
        answer = _Answer()
        callback_id = f"answer-{id(answer)}"
        self._register_callback(callback_id, answer.give, None)
        command["answer"] = callback_id
        self._send(command)
        value = self._wait_for_answer(callback_id, answer)
        self._callbacks.pop(callback_id, None)
        return value

    def _wait_for_answer(self, key, answer):
        """Waits for an answer (the app keeps working). key: the callback id of the answer, or the id of the object
        that gives it (a Dialog). It is None when it can not come: the object could not be made, or the page was made
        again (WHY: the code waited for ever)."""
        if self._is_closed:
            raise WindowClosed()
        if threading.current_thread() is threading.main_thread():
            leftover = self._objects.get(key)
            if leftover is not None:
                leftover.remove()  # WHY: Dialog.ask() made its dialog before it waited
            self._check_can_wait("a Dialog")
        self._pending_answers[key] = answer
        if key in self._failed_ids:
            answer.give(None)  # WHY: a background job: the page refused the object before the answer was kept
        try:
            self._wait_for_event(answer.is_given)
        finally:
            self._pending_answers.pop(key, None)
        if self._is_closed:
            raise WindowClosed()
        return answer.value

    def _wait_for_event(self, event):
        """Waits until event is set: on the app thread the other tasks run meanwhile (the app keeps working)."""
        if threading.get_ident() == self._app_thread_id:
            self._wait_for(event.is_set)
        else:
            event.wait()  # WHY: a background job may wait: the app thread shows the dialog meanwhile

    def _check_can_wait(self, what):
        """WHY: the main thread runs the cells and takes the messages of the page; a cell that waited for an answer of
        the page waited for ever (the kernel froze until it was interrupted)."""
        if threading.current_thread() is threading.main_thread():
            raise RuntimeError(f"ozdenui: {what} waits for its answer only in start(), an event, a timer or a job of the "
                               "app, not in a cell (the answer of the page comes through the kernel, which waits for the "
                               "cell)")

    def _check_app_thread(self, what):
        if threading.get_ident() != self._app_thread_id:
            raise RuntimeError(f"ozdenui: {what} works only in start(), an event or a timer of the app, not in a cell "
                               "or another thread (the answer of the page comes through the kernel, which waits for the "
                               "cell)")

    def _mark(self, name):
        self.timings[name] = round((time.perf_counter() - self.started_at) * 1000, 1)

    def _load_components(self):
        if not self._components:
            return
        known = _loader.component_entries()
        for name in self._components:
            if name not in known:
                print(f"ozdenui: App(components=[...]): unknown component {name}", file=sys.stderr)
        self._send({"op": "need", "types": [name for name in self._components if name in known]})

    def _add_accent_packages(self):
        """The packages of App(accent=...) on the page (comp/minimal-accent.js). A component that comes later gets them
        when it comes (_with_scripts)."""
        if not self.accent:
            return
        self._send(self._accent_command())

    def _accent_command(self):
        from .objects import ACCENT_STYLE_NAME

        return {"op": "static", "target": "MinimalAccent", "method": "addPackages",
                "args": [ACCENT_STYLE_NAME, self.accent, self.accent_dark]}

    def _with_scripts(self, commands):
        """The commands with the file of every component they need first (once on a page), and the packages of the
        accent again after a component that takes them."""
        result = []
        for command in commands:
            for type_name in _types_needed_by(command):
                for file in _loader.files_of(type_name):
                    if file in self._loaded_files:
                        continue
                    self._loaded_files.add(file)
                    result.append({"op": "script", "file": file, "code": _loader.script_of(file)})
                    takes_accent = set(_loader.components_of_file(file)) & _loader.accent_components()
                    if self.accent and takes_accent and _loader.ACCENT_FILE in self._loaded_files:
                        result.append(self._accent_command())
            if command["op"] != "need":
                result.append(command)
        return result

    # *** FROM THE OBJECTS:

    def _containers(self):
        state = _thread_state
        if not hasattr(state, "containers"):
            state.containers = []
        return state.containers

    def _register(self, obj):
        self._objects[obj._id] = obj

    def _register_callback(self, callback_id, handler, owner_id):
        self._callbacks[callback_id] = (handler, _values.positional_count(handler), owner_id)

    def _forget_callback(self, callback_id):
        self._callbacks.pop(callback_id, None)

    def _send(self, command):
        if threading.get_ident() == self._app_thread_id:
            self._commands.append(command)
            return
        # Another thread (a cell, a background job): the command goes to the app thread, in order.
        with self._other_thread_lock:
            self._other_thread_commands.append(command)
            if self._is_other_thread_flush_queued:
                return
            self._is_other_thread_flush_queued = True
        self.call_soon(self._take_other_thread_commands)

    def _take_other_thread_commands(self):
        with self._other_thread_lock:
            self._commands.extend(self._other_thread_commands)
            self._other_thread_commands = []
            self._is_other_thread_flush_queued = False

    def _container_id(self):
        containers = self._containers()
        return containers[-1] if containers else "page"

    def _open_container(self, object_id):
        self._containers().append(object_id)

    def _close_container(self, object_id):
        containers = self._containers()
        if containers and containers[-1] == object_id:
            containers.pop()

    def _read(self, object_id, key):
        return self._request("read", id=object_id, key=key)

    def _ask(self, object_id, method, page_args):
        """Calls a method on the page and returns its result."""
        return self._python_value(self._request("ask", id=object_id, method=method, args=page_args))

    def _request(self, kind, **fields):
        """A question to the page; returns its answer. None: no page took it (no view, a page made again, no answer in
        _REQUEST_SECONDS)."""
        self._check_app_thread(f"{'measure()' if kind == 'read' else kind + '()'}")
        self.flush()
        if self._live_page is None or self._is_closed or self._is_loading_for_theme:
            return None
        number = next(_request_numbers)
        answer = _Answer()
        self._requests[number] = answer
        view, page = self._live_page
        # WHY "request" and not "id": the fields of a question have the id of their object
        self._link.post(dict(fields, t="request", view=view, page=page, request=number, kind=kind))
        try:
            if not answer.is_given.wait(_REQUEST_SECONDS):
                print(f"ozdenui: the page did not answer {kind}() in {_REQUEST_SECONDS} s (a cell still runs?)",
                      file=sys.stderr)
        finally:
            self._requests.pop(number, None)
        reply = answer.value or {}
        if reply.get("error"):
            raise RuntimeError(f"ozdenui: the page: {reply['error']}")
        return reply.get("value")

    def _listen_for_dropped_files(self):
        """WHY nothing: a file dropped on a FilePicker comes with its bytes in a notebook (files.py)."""

    def _dropped_path(self, name, size, last_modified=None):
        return None

    def _after_apply(self, answer):
        if not answer:
            return
        for error in answer.get("errors", []):
            where = f"{error.get('src', '')}: {error.get('op', '')} {error.get('id') or ''}"
            print(f"ozdenui: {where}: {error.get('message', '')}", file=sys.stderr)
            if error.get("op") == "create" and error.get("id"):
                self._give_up_answer_of(error["id"])
        removed = set(answer.get("removed", []))
        if not removed:
            return
        for object_id in removed:
            obj = self._objects.pop(object_id, None)
            if obj is not None:
                self._leaving[object_id] = obj
        # WHY later: a component sends an event and then leaves the page (a Dialog: onClose, then remove()). Its
        #     functions are forgotten only after that event was handled.
        forget = lambda: self._forget_removed(removed)  # noqa: E731
        self._event_order.when_delivered(answer.get("lastEvent", 0), lambda: self._tasks.put(forget))

    def _forget_removed(self, removed):
        """WHY: the functions given to a removed object were kept for ever (a list made again every second grew)."""
        for object_id in removed:
            self._leaving.pop(object_id, None)
        for callback_id, (handler, count, owner_id) in list(self._callbacks.items()):
            if owner_id in removed:
                self._callbacks.pop(callback_id, None)

    # *** FROM THE VIEWS (the main thread of the kernel):

    def _on_message(self, message):
        kind = message.get("t")
        handler = getattr(self, f"_on_{kind}_message", None) if isinstance(kind, str) and kind.isidentifier() else None
        if handler is None:
            return
        try:
            handler(message)
        except Exception:
            traceback.print_exc()

    def _on_hello_message(self, message):
        """A new view: it gets the files of a page (not again when it has them from another app of the notebook)."""
        boot = _loader.boot_files()
        reply = {"t": "boot", "view": message.get("view"), "key": boot["key"]}
        if message.get("have") != boot["key"]:
            reply["css"] = boot["css"]
            reply["scripts"] = boot["scripts"]
        self._link.post(reply)

    def _on_ready_message(self, message):
        if self._is_closed:
            return
        page = (message.get("view"), message.get("page"))
        self._newest_page = page
        self.basic_version = message.get("basic", "")
        self._page_size = (message.get("width", 0), message.get("height", 0))
        self._notebook_dark = bool(message.get("dark"))
        if self._wanted_theme == "auto":
            self.theme = "dark" if self._notebook_dark else "light"
        # WHY now: the questions of the old page never get an answer; the app thread waits for one
        for answer in list(self._requests.values()):
            answer.give(None)
        # WHY a new order at once: the numbers of the new page start at 1 again, the old order waited for the next one
        self._event_order = _EventOrder(self._queue_event)
        _notebook_hint["dark"] = self._notebook_dark
        if message.get("width"):
            _notebook_hint["width"] = message.get("width")
        self._link.post({"t": "active", "view": page[0], "page": page[1]})
        self._send_kept_lines()
        if not self._ready.is_set():
            self._ready.set()
            self.call_soon(self._take_first_page)
            return
        self.call_soon(self._start_again)

    def _on_gone_message(self, message):
        """A view left the notebook (its output was cleared, the cell runs again)."""
        if self._newest_page and self._newest_page[0] == message.get("view"):
            self._newest_page = None
            self.call_soon(self._lose_page)

    def _on_applied_message(self, message):
        if (message.get("view"), message.get("page")) != self._newest_page:
            return
        answer = message.get("answer") or {}
        self.call_soon(lambda: self._after_apply(answer))

    def _on_event_message(self, message):
        if (message.get("view"), message.get("page")) != self._newest_page:
            return  # WHY: an event of a page that is not the one of the app any more
        target_id, event_name, data = message.get("target"), message.get("name"), message.get("data")
        self._event_order.add(int(message.get("number", 0)), (target_id, event_name, data))

    def _on_reply_message(self, message):
        answer = self._requests.get(message.get("request"))
        if answer is not None:
            answer.give(message)

    def _on_upload_message(self, message):
        from . import files

        files.take_upload_part(self, message)

    def _on_size_message(self, message):
        """The grip of the view changed the height."""
        height = message.get("height")
        if isinstance(height, (int, float)) and not isinstance(height, bool):
            self.size = (self.size[0], max(_MIN_HEIGHT, int(height)))

    def _start_again(self):
        """A page made again (the notebook opened again, a cell moved, set_theme()): its objects start again."""
        if self._newest_page is None:
            return  # WHY: the view went away before this task ran
        self._end_page_tasks()
        if self._is_loading_for_theme:
            self._is_loading_for_theme = False
        # WHY: the dialogs of the old page are gone; the code that waits for one of them gets None (it waited for ever)
        for pending in list(self._pending_answers.values()):
            pending.give(None)
        self._failed_ids = set()
        for timer in list(self._timers):
            timer.stop()
        self._commands = []
        self._objects = {}
        self._leaving = {}
        self._callbacks = {}
        self._start_page()

    def _lose_page(self):
        """No view shows the app now: the commands wait for nobody, the timers stop (a new view runs start() again and
        sets them again). WHY the timers: an app whose cell ran again, or whose output was cleared, went on drawing for
        nobody."""
        if self._newest_page is not None:
            return  # WHY: a new view came before this task ran
        self._live_page = None
        self._commands = []
        for timer in list(self._timers):
            timer.stop()
        for pending in list(self._pending_answers.values()):
            pending.give(None)

    def _give_up_answer_of(self, object_id):
        """The page could not make an object: an answer that belongs to it (a Dialog) is None."""
        self._failed_ids.add(object_id)
        pending = self._pending_answers.get(object_id)
        if pending is not None:
            pending.give(None)

    def _change_theme(self, theme):
        """WHY the page is made again: a component takes its look when it is made, and a new page keeps nothing of the
        old one (an open menu or bubble, a listener of a component)."""
        if self._is_closed or theme == self._wanted_theme:
            return
        self._wanted_theme = theme
        if theme == "auto":
            theme = "dark" if self._notebook_dark else "light"  # the view tells it again when the page is ready
        self.theme = theme
        for timer in list(self._timers):
            timer.stop()  # WHY: a tick sent its commands to a page that was being made
        page_color = _DARK_PAGE_COLOR if theme == "dark" else ""
        self._link.set_value("page_color", page_color)
        if self._live_page is None:
            return  # WHY: no view: the next one makes its page in the new theme
        self._is_loading_for_theme = True
        view, page = self._live_page
        self._link.post({"t": "reload", "view": view, "page": page, "pageColor": page_color})

    def _queue_event(self, event):
        self._tasks.put(lambda: self._dispatch(*event))

    def _dispatch(self, target_id, event_name, data):
        data = data or {}
        if event_name == "callback":
            self._run_callback(target_id, data)
            return
        if event_name == "__message":
            print(f"ozdenui (page {data.get('kind')}): {data.get('text')}", file=sys.stderr)
            return
        if event_name == "__drop":
            return  # WHY: a FilePicker takes its files with their bytes (files.py); the page tells of every drop
        obj = self._objects.get(target_id)
        if obj is None:
            return  # WHY: an event of an object removed in the meantime
        obj._receive(event_name, data)

    def _run_callback(self, callback_id, data):
        entry = self._callbacks.get(callback_id)
        if entry is None:
            return
        handler, count, owner_id = entry
        owner = self._objects.get(owner_id) or self._leaving.get(owner_id)
        if owner is not None and data.get("state"):
            owner._values.update(data["state"])
            if hasattr(owner, "_state_changed"):
                owner._state_changed()
        args = [self._python_value(value) for value in data.get("args", [])]
        _values.call_with_count(handler, count, args)

    def _python_value(self, value):
        """A value from the page: a basic.js object becomes its Python object; JSON data that came whole (the wholeArgs of
        a callback) becomes its value."""
        if isinstance(value, dict):
            if "__bpObject" in value:
                return self._object_value(value)
            if "__bpJson" in value:
                import json

                return json.loads(value["__bpJson"])
            return {key: self._python_value(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self._python_value(item) for item in value]
        return value

    def _object_value(self, value):
        """A basic.js object from the page: its Python object, or {"id", "data"} for a part of a component, or None."""
        obj = self._objects.get(value["__bpObject"]) or self._leaving.get(value["__bpObject"])
        if obj is not None:
            return obj
        rest = {key: self._python_value(item) for key, item in value.items() if key != "__bpObject"}
        return rest or None

    def _end_page_tasks(self):
        """The tasks of _page_end_tasks, the last one first (two capture_print() give the streams back in order)."""
        for task in reversed(list(self._page_end_tasks)):
            try:
                task()
            except Exception:
                traceback.print_exc()

    def _close_older_runs_of_this_cell(self):
        """WHY: a cell that runs again makes a new app; the old one went on (its timers drew for nobody)."""
        if self._cell is None:
            return
        cell, run = self._cell
        for app in list(_apps):
            if app._cell and app._cell[0] == cell and app._cell[1] != run:
                app.close()

    # *** THE LINES PRINTED BY THE APP (_output.py): they go under the app.

    def _console_write(self, stream, text):
        if not text:
            return
        with self._console_lock:
            self._console_waiting.append((stream, text))
            if self._console_timer is not None:
                return
            timer = threading.Timer(_CONSOLE_DELAY_SECONDS, self._flush_console)
            timer.daemon = True
            self._console_timer = timer
        timer.start()

    def _flush_console(self):
        with self._console_lock:
            waiting, self._console_waiting = self._console_waiting, []
            if self._console_timer is not None:
                self._console_timer.cancel()
                self._console_timer = None
            if not waiting:
                return
            self._console_kept = (self._console_kept + waiting)[-_CONSOLE_KEPT_LINES:]
        self._link.post({"t": "print", "lines": [[stream, text] for stream, text in waiting]})

    def _send_kept_lines(self):
        """The lines printed before this view came (an error in start() of a page nobody saw)."""
        with self._console_lock:
            kept = list(self._console_kept)
        if kept:
            self._link.post({"t": "print", "lines": [[stream, text] for stream, text in kept], "again": 1})


def _print_error():
    """The error of a function of the app, as its own lines: the frames of this package left out, a cell named as
    In[3]. WHY: the frames of the package (the queue, the handlers) hid the line of the person, and a cell was
    /var/folders/.../ipykernel_77/2093.py."""
    kind, error, trace = sys.exc_info()
    package = _values.PACKAGE_DIR
    frames = [frame for frame in traceback.extract_tb(trace)
              if os.path.dirname(os.path.abspath(frame.filename)) != package]
    if not frames:
        traceback.print_exc()  # WHY: an error of the package itself: every frame helps
        return
    lines = ["Traceback (most recent call last):\n"]
    for frame in frames:
        lines.append(f"  {_place_of(frame.filename, frame.lineno)}, in {frame.name}\n")
        if frame.line:
            lines.append(f"    {frame.line}\n")
    lines.extend(traceback.format_exception_only(kind, error))
    sys.stderr.write("".join(lines))


def _place_of(file_name, line):
    """In[3], line 5 for a cell; "path", line 5 for a file."""
    shell = _shell()
    cells = getattr(getattr(shell, "compile", None), "_filename_map", None) or {}
    if file_name in cells:
        return f"In[{cells[file_name]}], line {line}"
    return f'File "{file_name}", line {line}'


def _types_needed_by(command):
    """The names of the components a command needs on the page."""
    op = command.get("op")
    if op == "create":
        return (command.get("type"),)
    if op == "static":
        return (command.get("target"),)
    if op == "need":
        return tuple(command.get("types", ()))
    return ()


def _version():
    from . import __version__

    return __version__
