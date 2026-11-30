# Bismillah
"""fake_link.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The fake view of the tests, in the place of the widget of an app (App takes it from app._look["make_link"], as the look
of _look.py does): it keeps every message the app posts, and sends the messages a view of notebook.js sends (hello,
ready, event, applied, reply, upload, gone). Its helpers wait with a time limit, so a broken test fails and never hangs.
Usage (the fixtures of conftest.py put it in place): app, link = started_app(start); link.callback(...); link.wait_for(...)
app_lines(): the print() of the apps (_output.py) in place, over the fake streams of a kernel, in a "with" block.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import contextlib
import sys
import threading
import time
from types import SimpleNamespace

from ozdenui_jupyter import App, _output

WAIT_SECONDS = 5
POLL_SECONDS = 0.005
PAGE_WIDTH = 800
PAGE_HEIGHT = 480


def wait_until(test, what="the condition", seconds=WAIT_SECONDS):
    """The first true value of test(); an AssertionError after the time (WHY: a broken app must fail the test, not
    hang it)."""
    end = time.monotonic() + seconds
    while True:
        value = test()
        if value:
            return value
        if time.monotonic() > end:
            raise AssertionError(f"waited {seconds} s for {what}")
        time.sleep(POLL_SECONDS)


def on_app_thread(app, task, seconds=WAIT_SECONDS):
    """Runs task() on the app thread (after the tasks before it) and returns its value, or raises its error."""
    done = threading.Event()
    result = {}

    def run():
        try:
            result["value"] = task()
        except BaseException as error:  # WHY: the error goes to the test, not to the lines of the app
            result["error"] = error
        finally:
            done.set()

    app.call_soon(run)
    assert done.wait(seconds), "the app thread did not run the task"
    if "error" in result:
        raise result["error"]
    return result.get("value")


def settle(app):
    """Waits until the app thread has run every task queued before (the events sent, the answers taken)."""
    on_app_thread(app, lambda: None)


def wait_for_first_draw(app):
    """Until start() has sent its drawing (or waits for an answer: a dialog in start())."""
    wait_until(lambda: "first_draw_sent" in app.timings or app._pending_answers, "the first drawing of start()")


class FakeStream:
    """sys.stdout or sys.stderr of a kernel: keeps what is written to it (the output of the cell)."""

    def __init__(self):
        self.parts = []
        self.parents = []

    def write(self, text):
        self.parts.append(text)
        return len(text)

    def flush(self):
        pass

    def set_parent(self, parent):
        self.parents.append(parent)  # WHY: the kernel calls it on sys.stdout at every cell

    @property
    def text(self):
        return "".join(self.parts)


@contextlib.contextmanager
def app_lines():
    """_output.install() over two fake streams: what an app prints goes into its "print" messages, what the test (the
    cell) prints into the streams. Everything comes back at the end of the block.
    WHY a block and not a fixture: pytest puts its own sys.stdout and sys.stderr back when the test itself starts."""
    saved = (sys.stdout, sys.stderr, _output._is_installed)
    streams = SimpleNamespace(out=FakeStream(), err=FakeStream())
    sys.stdout, sys.stderr = streams.out, streams.err
    _output._is_installed = False
    try:
        _output.install()
        yield streams
    finally:
        sys.stdout, sys.stderr, _output._is_installed = saved


class FakeLink:
    """The link of an app to a fake view "v1": what App calls (post, set_value, show, mimebundle), what the tests read
    (the messages), and what a view sends."""

    def __init__(self, app, values):
        self.app = app
        self.values = dict(values)
        self.messages = []
        self.lock = threading.Lock()
        self.view = "v1"
        self.page = 0
        self.event_number = 0
        self.shown = 0

    # *** THE LINK (App calls these):

    def post(self, message):
        with self.lock:
            self.messages.append(message)

    def set_value(self, name, value):
        self.values[name] = value

    def show(self, app):
        self.shown += 1

    def mimebundle(self, **options):
        self.shown += 1
        return {"text/plain": repr(self.app)}

    # *** WHAT THE APP POSTED:

    def count(self):
        """A mark: wait_for(..., after=mark) looks only at the messages posted after it."""
        with self.lock:
            return len(self.messages)

    def posted(self, kind=None, after=0):
        with self.lock:
            found = self.messages[after:]
        return [message for message in found if kind is None or message.get("t") == kind]

    def wait_for(self, kind, test=lambda message: True, after=0, seconds=WAIT_SECONDS):
        """The first message of this kind (after the mark) that passes test."""

        def find():
            return next((message for message in self.posted(kind, after) if test(message)), None)

        return wait_until(find, f'a "{kind}" message', seconds)

    def commands(self, after=0):
        """Every command of the "apply" messages after the mark, in order."""
        return [command for message in self.posted("apply", after) for command in message["commands"]]

    def wait_for_command(self, op, test=lambda command: True, after=0, seconds=WAIT_SECONDS):
        def find():
            return next((command for command in self.commands(after) if command["op"] == op and test(command)), None)

        return wait_until(find, f'a command "{op}"', seconds)

    def created(self, obj, after=0):
        """The create command of an object."""
        return next(command for command in self.commands(after) if command["op"] == "create" and command["id"] == obj._id)

    def callback_id(self, obj, prop):
        """The id of the Python function given to a param of the object (Ex: "onClick")."""
        return self.created(obj)["props"][prop]["__bpCallback"]

    def printed(self, stream=None, after=0):
        """The text of the lines under the app, as the view shows them ("out", "err" or both): a message that sends the
        kept lines again (again: 1, to a new view) takes the place of the ones before it."""
        lines = []
        for message in self.posted("print", after):
            if message.get("again"):
                lines = []
            lines.extend(message["lines"])
        return "".join(text for line_stream, text in lines if stream is None or line_stream == stream)

    # *** WHAT A VIEW SENDS (notebook.js):

    def send(self, **message):
        self.app._on_message(message)

    def hello(self, have=None):
        self.send(t="hello", view=self.view, have=have)

    def ready(self, width=PAGE_WIDTH, height=PAGE_HEIGHT, dark=False, view=None):
        """A new page of the view is ready: its event numbers start at 1 again. Returns its number."""
        self.view = view or self.view
        self.page += 1
        self.event_number = 0
        self.send(t="ready", view=self.view, page=self.page, basic="test", width=width, height=height, dark=dark)
        return self.page

    def event(self, target, name, data=None, number=None, page=None):
        """An event of the page, with the next number of the page (or the one given)."""
        if number is None:
            self.event_number += 1
            number = self.event_number
        self.send(t="event", view=self.view, page=page or self.page, number=number, target=target, name=name,
                  data=data if data is not None else {})

    def callback(self, callback_id, *args, state=None):
        """The page calls a Python function given to a component (bridge.js makeCallback)."""
        self.event(callback_id, "callback", {"args": list(args), "state": state})

    def applied(self, errors=(), removed=(), last_event=0):
        self.send(t="applied", view=self.view, page=self.page,
                  answer={"errors": list(errors), "removed": list(removed), "lastEvent": last_event, "ms": 0})

    def reply(self, request, value=None, error=None):
        """The answer of the page to a "request" message, from a thread of its own (as the kernel takes it)."""
        message = {"t": "reply", "view": self.view, "page": self.page, "request": request["request"]}
        message.update({"error": error} if error else {"value": value})
        thread = threading.Thread(target=self.app._on_message, args=(message,), daemon=True)
        thread.start()
        thread.join(WAIT_SECONDS)

    def gone(self):
        self.send(t="gone", view=self.view)


def started_app(start=lambda page: None, **params):
    """An app whose page is ready and whose start() has drawn: (app, its link)."""
    app = App(start, **params)
    app._link.ready()
    wait_for_first_draw(app)
    settle(app)
    return app, app._link


def object_ref(obj):
    """An object of Python as the page sends it (toJson of bridge.js)."""
    return {"__bpObject": obj._id}
