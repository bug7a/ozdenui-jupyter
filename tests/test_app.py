# Bismillah
"""test_app.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The App and the messages of its views, without a notebook: a fake link (fake_link.py) stands for the widget. start()
runs on the app thread when the App is made; a view says hello (it gets the files of a page, once) and ready (the
drawing of start() comes as one "apply", with the file of each component before its first create, or start() runs
again in the theme of the notebook), and sends events (in their order), the answers of "apply" (errors, removed
objects), the replies to the questions of measure() / ask() / evaluate(), and gone. Then the life of a page (start()
again, set_theme(), close()), the dialogs a cell can not wait for, the rule of a cell that runs again, and where
print() and the errors go.
Usage: .venv/bin/python -m pytest tests/test_app.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import sys
import threading
import time
from types import SimpleNamespace

import pytest

from ozdenui_jupyter import (App, Box, CheckBox, Dialog, Label, ScrollArea, SmartButton, TextField, VGroup,
                             WindowClosed, every, run_in_background)
from ozdenui_jupyter import _loader, _output
from ozdenui_jupyter import app as app_module

from fake_link import WAIT_SECONDS, app_lines, object_ref, on_app_thread, settle, started_app, wait_for_first_draw, wait_until

DARK_PAGE_COLOR = "#1C1C1B"


def scripts_of(commands):
    return [command["file"] for command in commands if command["op"] == "script"]


def index_of(commands, test):
    return next(index for index, command in enumerate(commands) if test(command))


def is_accent(command):
    return command["op"] == "static" and command["target"] == "MinimalAccent"


def app_thread_of(app):
    return next(thread for thread in threading.enumerate() if thread.ident == app._app_thread_id)


# *** A NEW VIEW: hello, boot

def test_hello_gets_the_files_of_a_page_and_not_again_when_the_view_has_them():
    app = App(lambda page: None)
    link = app._link
    boot = _loader.boot_files()
    link.hello()
    first = link.wait_for("boot")
    assert (first["view"], first["key"]) == ("v1", boot["key"])
    assert first["css"] == boot["css"]
    assert [script["name"] for script in first["scripts"]] == list(_loader.BOOT_SCRIPTS)
    mark = link.count()
    link.hello(have=boot["key"])
    again = link.wait_for("boot", after=mark)
    assert again["key"] == boot["key"] and "css" not in again and "scripts" not in again
    mark = link.count()
    link.hello(have="an old key")
    assert "scripts" in link.wait_for("boot", after=mark)


# *** START AND READY: start() and its drawing

def test_start_runs_on_the_app_thread_and_its_drawing_is_one_apply():
    seen = {}

    def start(page):
        seen["thread"] = threading.get_ident()
        seen["size"] = (page.width, page.height)
        with VGroup(gap=10):
            Label(text="One")
            SmartButton(text="Two")

    app, link = started_app(start)
    assert seen["thread"] == app._app_thread_id != threading.get_ident()
    assert seen["size"] == (800, 480)
    active = link.wait_for("active")
    assert (active["view"], active["page"]) == ("v1", 1)
    applies = link.posted("apply")
    assert len(applies) == 1
    assert (applies[0]["view"], applies[0]["page"]) == ("v1", 1)
    types = [command["type"] for command in applies[0]["commands"] if command["op"] == "create"]
    assert types == ["VGroup", "Label", "SmartButton"]
    assert {"first_draw_sent", "page_ready"} <= set(app.timings)


def test_start_runs_when_the_app_is_made_and_its_drawing_waits_for_the_first_page():
    # WHY: Run All runs the next cells before the page is ready; a cell that read view["label"] got a KeyError
    view = {}
    starts = []

    def start(page):
        starts.append(threading.get_ident())
        view["label"] = Label(text="Made before the page")
        SmartButton(text="Go")

    app = App(start)
    link = app._link
    assert "label" in view and starts == [app._app_thread_id]
    settle(app)
    assert link.posted("apply") == []  # no page yet
    link.ready()
    first = link.wait_for("apply")
    assert (first["view"], first["page"]) == ("v1", 1)
    created = [command["id"] for command in first["commands"] if command["op"] == "create"]
    assert view["label"]._id in created
    assert index_of(first["commands"], lambda command: command.get("file") == "comp/smart-button.js") < \
        index_of(first["commands"], lambda command: command.get("type") == "SmartButton")
    settle(app)
    assert len(starts) == 1 and len(link.posted("apply")) == 1 and app._early_commands == []


def test_the_size_of_the_first_page_comes_from_the_last_page_of_the_notebook():
    sizes = []
    first = App(lambda page: sizes.append((page.width, page.height)), size=("100%", 300))
    App(lambda page: sizes.append((page.width, page.height)), size=(420, 300))
    assert sizes == [(800, 300), (420, 300)]  # a guess of 800 px for "100%" before any page
    first._link.ready(width=1000, height=300)
    settle(first)
    assert (first.page.width, first.page.height) == (1000, 300)
    App(lambda page: sizes.append((page.width, page.height)), size=("100%", 200))
    assert sizes[-1] == (1000, 200)


def test_too_many_commands_before_the_first_page_make_start_run_again_for_it(monkeypatch):
    monkeypatch.setattr(app_module, "_EARLY_COMMANDS_MAX", 5)
    starts = []

    def start(page):
        starts.append(1)
        for number in range(10):
            Label(text=str(number))

    app = App(start)
    assert app._early_overflow and app._early_commands == []
    app._link.ready()
    wait_until(lambda: len(starts) == 2, "start() again for the first page")
    texts = [command["props"]["plainText"] for command in app._link.wait_for("apply")["commands"] if command["op"] == "create"]
    assert texts == [str(number) for number in range(10)]


def test_making_an_app_does_not_wait_for_a_start_that_waits_for_a_dialog_or_is_slow(monkeypatch):
    answers = []
    began = time.monotonic()
    app = App(lambda page: answers.append(Dialog.confirm("Start?")))
    assert time.monotonic() - began < WAIT_SECONDS / 2 and answers == []
    app._link.ready()
    confirm = app._link.wait_for_command("static", lambda command: command["method"] == "confirm")
    app._link.callback(confirm["answer"], False)
    wait_until(lambda: answers, "the answer in start()")
    assert answers == [False]
    monkeypatch.setattr(app_module, "_EARLY_START_SECONDS", 0.1)
    began = time.monotonic()
    App(lambda page: time.sleep(0.5))
    assert time.monotonic() - began < 0.4


def test_the_file_of_a_component_comes_once_before_its_first_create():
    made = {}

    def make_later():
        CheckBox(text="Later")
        SmartButton(text="Three")

    def start(page):
        with VGroup():
            SmartButton(text="One")
            SmartButton(text="Two")
            with ScrollArea():  # WHY: it needs ScrollBar, whose file is one of the boot files
                Label(text="Inside")
            made["box"] = Box(0, 0, 10, 10, on_click=make_later)

    app, link = started_app(start)
    commands = link.commands()
    scripts = scripts_of(commands)
    assert len(scripts) == len(set(scripts))
    assert not set(scripts) & _loader.BOOT_FILES
    assert "comp/scroll-area.js" in scripts and "comp/smart-button.js" in scripts
    for command in commands:
        if command["op"] == "script":
            assert command["code"] == _loader.script_of(command["file"])
    for type_name in ("SmartButton", "ScrollArea"):
        first_create = index_of(commands, lambda command: command.get("type") == type_name)
        for file in _loader.files_of(type_name):
            if file not in _loader.BOOT_FILES:
                assert index_of(commands, lambda command: command.get("file") == file) < first_create
    mark = link.count()
    link.event(made["box"]._id, "click")
    later = link.wait_for("apply", after=mark)["commands"]
    assert [command.get("type") for command in later if command["op"] == "create"] == ["CheckBox", "SmartButton"]
    assert scripts_of(later) == ["comp/check-box.js"]  # SmartButton came with start(): not again on this page
    assert index_of(later, lambda command: command["op"] == "script") < index_of(later, lambda command: command.get("type") == "CheckBox")


def test_app_components_come_before_start_and_a_need_command_is_not_sent():
    app, link = started_app(lambda page: Label(text="x"), components=["Gauge"])
    commands = link.commands()
    assert "comp/gauge.js" in scripts_of(commands)
    assert all(command["op"] != "need" for command in commands)


def test_an_unknown_name_in_components_is_told():
    with app_lines():
        app, link = started_app(components=["Gaueg"])
        settle(app)
    assert "unknown component Gaueg" in link.printed("err")


def test_the_accent_packages_come_first_and_again_after_every_file_of_a_component_that_takes_them():
    def start(page):
        Label(text="A label takes no accent")
        TextField(title_text="Name")
        SmartButton(text="Go", tone="accent")

    app, link = started_app(start, style="minimal", accent="#2A78D6")
    commands = link.commands()
    accents = [index for index, command in enumerate(commands) if is_accent(command)]
    assert commands[accents[0]]["args"] == ["minimalAccent", "#2A78D6", ""]
    assert index_of(commands, lambda command: command.get("file") == _loader.ACCENT_FILE) < accents[0]
    assert accents[0] < index_of(commands, lambda command: command["op"] == "create")
    taking = [index for index, command in enumerate(commands) if command["op"] == "script"
              and set(_loader.components_of_file(command["file"])) & _loader.accent_components()]
    assert {"comp/tooltip.js", "comp/text-field.js", "comp/smart-button.js"} <= {commands[index]["file"] for index in taking}
    assert [index + 1 for index in taking] == accents[1:]  # right after the file, before its first object


def test_a_button_made_after_the_accent_packages_gets_them():
    # WHY: MinimalAccent gives SmartButton, Toast and Tooltip their looks too, though they are not in its COMPONENTS
    app, link = started_app(lambda page: SmartButton(text="Go", tone="accent"), style="minimal", accent="#D62A2A")
    commands = link.commands()
    button_file = index_of(commands, lambda command: command.get("file") == "comp/smart-button.js")
    button = index_of(commands, lambda command: command.get("type") == "SmartButton")
    assert any(is_accent(command) for command in commands[button_file:button])
    assert {"SmartButton", "Toast", "Tooltip"} <= _loader.accent_components()


# *** THE ANSWER OF APPLY

def test_the_errors_of_an_applied_answer_go_to_the_lines_of_the_app():
    with app_lines() as streams:
        app, link = started_app()
        link.applied(errors=[{"op": "set", "id": "o9", "src": "In[3]:4", "message": "There is no object o9"}])
        wait_until(lambda: "In[3]:4" in link.printed("err"), "the error in the lines of the app")
    assert "ozdenui: In[3]:4: set o9: There is no object o9" in link.printed("err")
    assert "o9" not in streams.err.text  # not in the output of the cell


def test_a_dialog_whose_object_the_page_could_not_make_answers_none():
    answers = []

    def start(page):
        Box(0, 0, 10, 10, on_click=lambda: answers.append(Dialog.ask("Save?", buttons=["Save", "Cancel"])))

    app, link = started_app(start)
    box = next(obj for obj in app._objects.values() if type(obj).__name__ == "Box")
    mark = link.count()
    link.event(box._id, "click")
    dialog = link.wait_for_command("create", lambda command: command["type"] == "Dialog", after=mark)
    link.applied(errors=[{"op": "create", "id": dialog["id"], "src": "", "message": "it failed"}])
    wait_until(lambda: answers, "the answer of the dialog")
    assert answers == [None]


def test_a_removed_object_is_forgotten_after_the_events_it_sent_before():
    clicks = []
    made = {}

    def start(page):
        made["button"] = SmartButton(text="Go", on_click=lambda button: clicks.append(button))

    app, link = started_app(start)
    button = made["button"]
    click_id = link.callback_id(button, "onClick")
    link.applied(removed=[button._id], last_event=1)  # the page sent event 1 before it removed the button
    settle(app)
    assert button._id not in app._objects
    assert click_id in app._callbacks  # WHY still: event 1 (its click) is not handled yet
    link.callback(click_id, object_ref(button))
    wait_until(lambda: clicks, "the click of the removed button")
    settle(app)
    assert clicks == [button]  # the handler got its object from the leaving ones
    assert click_id not in app._callbacks and button._id not in app._leaving


# *** EVENTS

def test_events_are_delivered_in_their_order_when_their_numbers_come_out_of_order():
    seen = []
    made = {}

    def start(page):
        made["box"] = Box(0, 0, 10, 10)
        made["box"].on("click", lambda box, event: seen.append(event["x"]))

    app, link = started_app(start)
    for number in (3, 2, 1):
        link.event(made["box"]._id, "click", {"x": number}, number=number)
    wait_until(lambda: len(seen) == 3, "three clicks")
    assert seen == [1, 2, 3]


def test_a_lost_event_holds_the_next_ones_only_for_a_while_and_a_late_one_still_comes(monkeypatch):
    monkeypatch.setattr(app_module, "_GAP_SECONDS", 0.2)
    seen = []
    made = {}

    def start(page):
        made["box"] = Box(0, 0, 10, 10)
        made["box"].on("click", lambda box, event: seen.append(event["x"]))

    app, link = started_app(start)
    link.event(made["box"]._id, "click", {"x": 2}, number=2)
    link.event(made["box"]._id, "click", {"x": 3}, number=3)
    wait_until(lambda: len(seen) == 2, "the clicks after the hole")
    link.event(made["box"]._id, "click", {"x": 1}, number=1)
    wait_until(lambda: len(seen) == 3, "the late click")
    assert seen == [2, 3, 1]


def test_an_event_of_another_page_is_not_delivered():
    seen = []
    made = {}

    def start(page):
        made["box"] = Box(0, 0, 10, 10, on_click=lambda: seen.append("click"))

    app, link = started_app(start)
    link.event(made["box"]._id, "click", page=7)
    settle(app)
    assert seen == []


def test_a_callback_event_runs_its_handler_on_the_app_thread_with_the_state_of_the_page():
    seen = []
    made = {}

    def start(page):
        made["button"] = SmartButton(text="Go", on_click=lambda button: seen.append((button, threading.get_ident())))
        made["check"] = CheckBox(text="Yes", on_change=lambda box: seen.append(box.checked))

    app, link = started_app(start)
    link.callback(link.callback_id(made["button"], "onClick"), object_ref(made["button"]))
    link.callback(link.callback_id(made["check"], "onChange"), object_ref(made["check"]), state={"checked": 1})
    wait_until(lambda: len(seen) == 2, "the two handlers")
    assert seen[0] == (made["button"], app._app_thread_id)
    assert seen[1] == 1 and made["check"].checked == 1


# *** QUESTIONS TO THE PAGE: request / reply

def test_measure_ask_and_evaluate_in_a_handler_wait_for_the_reply_of_the_page():
    answers = {}
    made = {}

    def on_click():
        label = made["label"]
        label.text = "Measured"
        answers["width"] = label.measure("width")
        answers["asked"] = label.ask("getThing", 2)
        answers["evaluated"] = app.evaluate("1 + 1")
        try:
            label.measure("height")
        except RuntimeError as error:
            answers["error"] = str(error)

    def start(page):
        made["label"] = Label(text="Hi")
        made["box"] = Box(0, 0, 10, 10, on_click=on_click)

    app, link = started_app(start)
    label = made["label"]
    mark = link.count()
    link.event(made["box"]._id, "click")
    read = link.wait_for("request", after=mark)
    assert (read["kind"], read["id"], read["key"], read["view"], read["page"]) == ("read", label._id, "width", "v1", 1)
    sent_before = link.posted(after=mark)
    assert [message["t"] for message in sent_before][:2] == ["apply", "request"]  # the waiting commands go first
    assert sent_before[0]["commands"][0]["props"] == {"plainText": "Measured"}
    link.reply(read, 120)
    asked = link.wait_for("request", lambda message: message["kind"] == "ask", after=mark)
    assert (asked["id"], asked["method"], asked["args"]) == (label._id, "getThing", [2])
    link.reply(asked, object_ref(label))
    evaluated = link.wait_for("request", lambda message: message["kind"] == "evaluate", after=mark)
    assert evaluated["script"] == "1 + 1"
    link.reply(evaluated, 2)
    last = link.wait_for("request", lambda message: message.get("key") == "height", after=mark)
    link.reply(last, error="no such thing")
    wait_until(lambda: "error" in answers, "the handler to end")
    assert (answers["width"], answers["asked"], answers["evaluated"]) == (120, label, 2)
    assert answers["error"] == "ozdenui: the page: no such thing"


def test_measure_ask_evaluate_and_flush_in_a_cell_raise_a_clear_error():
    made = {}
    app, link = started_app(lambda page: made.setdefault("label", Label(text="Hi")))
    with pytest.raises(RuntimeError, match=r"measure\(\) works only in start\(\)"):
        made["label"].measure("width")
    with pytest.raises(RuntimeError, match=r"ask\(\) works only in start\(\)"):
        made["label"].ask("getThing")
    with pytest.raises(RuntimeError, match=r"evaluate\(\) works only in start\(\)"):
        app.evaluate("1")
    with pytest.raises(RuntimeError, match=r"flush\(\) works only in start\(\)"):
        app.flush()


def test_a_cell_may_change_an_object_and_its_command_goes_through_the_app_thread():
    made = {}
    app, link = started_app(lambda page: made.setdefault("label", Label(text="Hi")))
    mark = link.count()
    made["label"].text = "From a cell"
    command = link.wait_for_command("set", after=mark)
    assert command == {"op": "set", "id": made["label"]._id, "props": {"plainText": "From a cell"}, "src": command["src"]}
    assert made["label"].text == "From a cell"


# *** THE LIFE OF A PAGE

def test_a_second_ready_runs_start_again_on_the_new_page_and_stops_the_timers_of_the_old_one():
    starts = []
    ticks = []
    stops = []

    def start(page):
        starts.append(page)
        SmartButton(text="Go")
        stops.append(every(20, lambda: ticks.append(1)))

    app, link = started_app(start)
    wait_until(lambda: len(ticks) >= 2, "two ticks")
    old_page = starts[0]
    mark = link.count()
    assert link.ready() == 2
    wait_until(lambda: len(starts) == 2, "start() again")
    wait_for_first_draw(app)
    first_timer, second_timer = (stop.__self__ for stop in stops)
    assert first_timer._stopped.is_set() and not second_timer._stopped.is_set()
    assert app._timers == {second_timer}
    assert starts[1] is not old_page and app.page is starts[1]
    again = link.wait_for("apply", after=mark)
    assert again["page"] == 2
    assert "comp/smart-button.js" in scripts_of(again["commands"])  # a new page has none of the files


def test_gone_drops_the_commands_and_stops_the_timers_and_a_new_view_starts_again():
    starts = []
    ticks = []
    made = {}

    def start(page):
        starts.append(1)
        made["label"] = Label(text="Hi")
        every(20, lambda: ticks.append(1))

    app, link = started_app(start)
    wait_until(lambda: ticks, "a tick")
    link.gone()
    settle(app)
    assert app._timers == set()
    mark = link.count()
    made["label"].text = "Nobody sees it"
    settle(app)
    assert link.posted("apply", after=mark) == []
    assert on_app_thread(app, lambda: made["label"].measure("width")) is None  # no page takes the question
    assert link.posted("request", after=mark) == []
    link.ready(view="v2")
    wait_until(lambda: len(starts) == 2, "start() for the new view")
    assert link.wait_for("apply", after=mark)["view"] == "v2"


def test_set_theme_makes_the_page_again_and_start_runs_in_the_new_theme():
    themes = []
    made = {}

    def start(page):
        themes.append(page.app.theme)
        made["label"] = Label(text="Hi")

    app, link = started_app(start, theme="light")
    mark = link.count()
    app.set_theme("dark")
    reload = link.wait_for("reload", after=mark)
    assert (reload["view"], reload["page"], reload["pageColor"]) == ("v1", 1, DARK_PAGE_COLOR)
    assert link.values["page_color"] == DARK_PAGE_COLOR
    made["label"].text = "Lost with the old page"
    settle(app)
    assert link.posted("apply", after=mark) == []
    link.ready()
    wait_until(lambda: len(themes) == 2, "start() again")
    assert themes == ["light", "dark"]
    page_color = link.wait_for_command("set", lambda command: command["id"] == "page", after=mark)
    assert page_color["props"] == {"color": DARK_PAGE_COLOR}


def test_the_theme_auto_is_the_one_of_the_notebook_and_the_next_app_guesses_it():
    themes = []
    app = App(lambda page: themes.append(page.app.theme))
    assert themes == ["light"]  # the guess of the first app of a kernel
    app._link.ready(dark=True)
    wait_until(lambda: len(themes) == 2, "start() again in the theme of the notebook")
    assert themes == ["light", "dark"] and app.theme == "dark"
    assert app_module._notebook_hint["dark"] is True
    next_themes = []
    next_app = App(lambda page: next_themes.append(page.app.theme))
    next_app._link.ready(dark=True)
    settle(next_app)
    assert next_themes == ["dark"]  # the right guess: start() once


def test_close_stops_the_timers_and_a_dialog_that_waits_raises_window_closed():
    seen = []
    made = {}

    def on_click():
        try:
            Dialog.confirm("Sure?")
        except WindowClosed:
            seen.append("closed")
            raise

    def start(page):
        made["box"] = Box(0, 0, 10, 10, on_click=on_click)
        every(20, lambda: None)

    app, link = started_app(start)
    mark = link.count()
    link.event(made["box"]._id, "click")
    confirm = link.wait_for_command("static", lambda command: command["method"] == "confirm", after=mark)
    assert confirm["target"] == "Dialog" and confirm["answer"]
    app.close()
    wait_until(lambda: seen, "WindowClosed in the handler")
    assert app.is_closed and link.values["closed"] is True
    assert app._timers == set() and app not in app_module._apps
    app_thread = next((thread for thread in threading.enumerate() if thread.ident == app._app_thread_id), None)
    if app_thread is not None:
        app_thread.join(WAIT_SECONDS)
        assert not app_thread.is_alive()
    app.close()  # a second close does nothing


def test_a_dialog_returns_the_answer_of_the_page_and_the_app_works_while_it_waits():
    seen = []
    made = {}

    def start(page):
        made["ask"] = Box(0, 0, 10, 10, on_click=lambda: seen.append(Dialog.confirm("Sure?")))
        made["other"] = Box(0, 0, 10, 10, on_click=lambda: seen.append("other"))

    app, link = started_app(start)
    mark = link.count()
    link.event(made["ask"]._id, "click")
    confirm = link.wait_for_command("static", lambda command: command["method"] == "confirm", after=mark)
    link.event(made["other"]._id, "click")
    wait_until(lambda: seen == ["other"], "the other click while the dialog waits")
    link.callback(confirm["answer"], True)
    wait_until(lambda: len(seen) == 2, "the answer of the dialog")
    assert seen == ["other", True]
    assert confirm["answer"] not in app._callbacks


def test_a_dialog_in_a_cell_raises_a_clear_error_and_leaves_nothing_on_the_page():
    app, link = started_app()
    mark = link.count()
    for show in (lambda: Dialog.confirm("Sure?"), lambda: Dialog.alert("Done."), lambda: Dialog.prompt("Name:")):
        with pytest.raises(RuntimeError, match=r"waits for its answer only in start\(\), an event, a timer or a job"):
            show()
    settle(app)
    assert link.commands(mark) == []  # WHY: no dialog that nobody waits for
    assert not any(callback_id.startswith("answer-") for callback_id in app._callbacks)
    with pytest.raises(RuntimeError, match="waits for its answer only in start"):
        Dialog.ask("Save?", buttons=["Save", "Cancel"])
    created = link.wait_for_command("create", lambda command: command["type"] == "Dialog", after=mark)
    link.wait_for_command("remove", lambda command: command["id"] == created["id"], after=mark)
    assert app._pending_answers == {}


def test_a_job_of_the_app_still_waits_for_a_dialog():
    answers = []
    app, link = started_app()
    mark = link.count()
    job = run_in_background(lambda: answers.append(Dialog.confirm("Go on?")))
    confirm = link.wait_for_command("static", lambda command: command["method"] == "confirm", after=mark)
    assert job.is_alive() and answers == []
    link.callback(confirm["answer"], True)
    job.join(WAIT_SECONDS)
    assert answers == [True]


def test_a_closed_app_leaves_its_thread_to_the_program():
    app, link = started_app()
    app_thread = app_thread_of(app)
    app.close()
    app_thread.join(WAIT_SECONDS)
    assert not app_thread.is_alive()
    assert app not in _output._thread_apps.values()


# *** THE CELL: running a cell again closes its old app

def test_running_a_cell_again_closes_the_app_it_made_before(monkeypatch):
    runs = iter([("cell-1", "run-1"), ("cell-1", "run-1"), ("cell-2", "run-2"), ("cell-1", "run-3")])
    monkeypatch.setattr(app_module, "_this_run_of_a_cell", lambda: next(runs))
    first, same_run, other_cell = App(lambda page: None), App(lambda page: None), App(lambda page: None)
    assert not (first.is_closed or same_run.is_closed or other_cell.is_closed)  # two apps of one run stay
    again = App(lambda page: None)
    assert first.is_closed and same_run.is_closed
    assert first._link.values["closed"] is True
    assert not other_cell.is_closed and not again.is_closed
    assert app_module._apps[-2:] == [other_cell, again]


def fake_shell(parent):
    kernel = SimpleNamespace(get_parent=lambda: parent)
    return SimpleNamespace(kernel=kernel)


def test_the_cell_id_comes_from_the_request_of_the_kernel(monkeypatch):
    parent = {"header": {"msg_id": "m1"}, "metadata": {"cellId": "cell-a"}}
    monkeypatch.setattr(app_module, "_shell", lambda: fake_shell(parent))
    assert app_module._this_run_of_a_cell() == ("cell-a", "m1")
    first = App(lambda page: None)
    parent["header"] = {"msg_id": "m2"}
    second = App(lambda page: None)
    assert first.is_closed and not second.is_closed
    old_kernel = SimpleNamespace(kernel=SimpleNamespace(_parent_header=parent))
    monkeypatch.setattr(app_module, "_shell", lambda: old_kernel)
    assert app_module._this_run_of_a_cell() == ("cell-a", "m2")
    monkeypatch.setattr(app_module, "_shell", lambda: fake_shell({"header": {"msg_id": "m3"}, "metadata": {}}))
    assert app_module._this_run_of_a_cell() is None  # a notebook that does not tell its cells


def test_no_kernel_and_a_kernel_of_another_kind_give_no_cell(monkeypatch):
    monkeypatch.setattr(app_module, "_shell", lambda: None)
    assert app_module._this_run_of_a_cell() is None

    def broken():
        raise RuntimeError("another kind of kernel")

    monkeypatch.setattr(app_module, "_shell", lambda: SimpleNamespace(kernel=SimpleNamespace(get_parent=broken)))
    assert app_module._this_run_of_a_cell() is None


# *** PRINT: the lines of the app

def test_print_in_a_handler_goes_to_the_lines_of_the_app_and_a_cell_keeps_its_own():
    made = {}

    def on_click():
        print("clicked")
        print("careful", file=sys.stderr)

    def start(page):
        print("started")
        made["box"] = Box(0, 0, 10, 10, on_click=on_click)
        made["broken"] = Box(0, 0, 10, 10, on_click=lambda: 1 / 0)

    with app_lines() as streams:
        app, link = started_app(start)
        print("from the cell")
        link.event(made["box"]._id, "click")
        link.event(made["broken"]._id, "click")
        wait_until(lambda: "ZeroDivisionError" in link.printed("err"), "the error of the handler")
        sys.stdout.set_parent({"header": "a cell"})  # WHY: the kernel calls its own methods on sys.stdout
    assert link.printed("out") == "started\nclicked\n"
    assert "careful\n" in link.printed("err") and "Traceback" in link.printed("err")
    assert streams.out.text == "from the cell\n" and streams.err.text == ""
    assert streams.out.parents == [{"header": "a cell"}]


def test_the_error_of_a_handler_names_its_cell_and_leaves_out_the_package(monkeypatch):
    cell_file = "/tmp/ipykernel_77/2093.py"  # the file name the kernel gives the code of a cell
    shell = SimpleNamespace(compile=SimpleNamespace(_filename_map={cell_file: 3}))
    monkeypatch.setattr(app_module, "_shell", lambda: shell)
    scope = {}
    exec(compile("def on_click():\n    return 1 / 0\n", cell_file, "exec"), scope)
    made = {}
    with app_lines():
        app, link = started_app(lambda page: made.setdefault("box", Box(0, 0, 10, 10, on_click=scope["on_click"])))
        link.event(made["box"]._id, "click")
        wait_until(lambda: "ZeroDivisionError" in link.printed("err"), "the error of the handler")
    error = link.printed("err")
    assert error.startswith("Traceback (most recent call last):\n")
    assert "In[3], line 2, in on_click" in error
    assert "ozdenui_jupyter" not in error and cell_file not in error


def test_a_job_prints_under_the_app_and_its_thread_is_forgotten_after_it():
    done = threading.Event()
    made = {}

    def job(word):
        print(word)
        made["ident"] = threading.get_ident()
        done.set()

    with app_lines():
        app, link = started_app(lambda page: run_in_background(job, "from a job"))
        assert done.wait(WAIT_SECONDS)
        wait_until(lambda: "from a job" in link.printed("out"), "the line of the job")
        wait_until(lambda: made["ident"] not in _output._thread_apps, "the job thread to be forgotten")


def test_the_lines_printed_before_a_view_came_are_sent_to_the_next_view():
    starts = []

    def start(page):
        starts.append(page)
        if len(starts) == 1:
            raise ValueError("broken start")

    with app_lines():
        app = App(start)
        app._link.ready()
        wait_until(lambda: "broken start" in app._link.printed("err"), "the error of start()")
        mark = app._link.count()
        app._link.ready(view="v2")
        kept = app._link.wait_for("print", lambda message: message.get("again"), after=mark)
        wait_until(lambda: len(starts) == 2, "start() for the new view")
    assert "ValueError: broken start" in "".join(text for _stream, text in kept["lines"])


# *** THE APP ITSELF

def test_the_params_of_an_app_are_checked():
    with pytest.raises(ValueError, match="light"):
        App(lambda page: None, theme="blue")
    with pytest.raises(ValueError, match="minimal"):
        App(lambda page: None, style="round")
    with pytest.raises(ValueError, match='style="minimal"'):
        App(lambda page: None, accent="#2A78D6")
    with pytest.raises(ValueError, match="accent_dark"):
        App(lambda page: None, style="minimal", accent_dark="#2A78D6")
    with pytest.raises(TypeError, match="a color as a text"):
        App(lambda page: None, style="minimal", accent=0x2A78D6)
    with pytest.raises(TypeError, match="start is a function"):
        App("start")
    with pytest.raises(TypeError, match="the width"):
        App(lambda page: None, size=(True, 300))
    with pytest.raises(TypeError, match="the height"):
        App(lambda page: None, size=("100%", "300px"))


def test_the_size_and_the_title_go_to_the_view():
    app = App(lambda page: None, size=(400, 50), title="Counter")
    link = app._link
    assert app.size == ("400px", app_module._MIN_HEIGHT)
    assert (link.values["width"], link.values["height"], link.values["title"]) == ("400px", 120, "Counter")
    assert link.values["version"] and link.values["resizable"] is True and "closed" not in link.values
    app.set_size(width="50%", height=300)
    app.set_title("Two")
    assert (link.values["width"], link.values["height"], link.values["title"]) == ("50%", 300, "Two")
    link.send(t="size", height=90)
    assert app.size == ("50%", app_module._MIN_HEIGHT)
    link.send(t="size", height="tall")  # a wrong value of a view changes nothing
    link.send(t="no such message")
    assert app.size == ("50%", app_module._MIN_HEIGHT)


def test_the_last_line_of_a_cell_run_and_show_show_the_app(fake_links):
    app = App(lambda page: None)
    app._repr_mimebundle_()
    app.run()
    app.show()
    assert fake_links == [app, app, app]
    assert repr(app) == "<OzdenUI app 'OzdenUI'>"


def test_without_a_notebook_run_says_where_an_app_is_shown(monkeypatch):
    monkeypatch.setattr(app_module, "_look", None)
    app = App(lambda page: None, title="Real widget", size=(300, 200))
    widget = app._link.widget
    assert (widget.width, widget.height, widget.title, widget.closed) == ("300px", 200, "Real widget", False)
    assert "shown in a notebook" in repr(widget)
    with pytest.raises(RuntimeError, match="is shown in a cell of a notebook"):
        app.run()
    app.close()
    assert widget.closed is True


def test_with_app_sends_the_objects_of_a_cell_to_that_app_and_no_app_is_a_clear_error(monkeypatch):
    first, first_link = started_app()
    second, second_link = started_app()
    mark = first_link.count()
    with first:
        label = Label(text="Into the first one")
    assert label._app is first
    first_link.wait_for_command("create", lambda command: command["id"] == label._id, after=mark)
    assert Label(text="Into the last one")._app is second
    monkeypatch.setattr(app_module, "_current", None)
    with pytest.raises(RuntimeError, match=r"make the objects in start\(page\)"):
        Label(text="No app")


def test_a_language_goes_to_the_first_page_before_its_objects():
    app, link = started_app(lambda page: Label(text="Fiyat"), language="tr")
    commands = link.posted("apply")[0]["commands"]
    first = next(command for command in commands if command["op"] != "script")
    assert first == {"op": "language", "value": "tr"} and app.language == "tr"
    with pytest.raises(ValueError, match="language"):
        App(lambda page: None, language="tr_TR")
