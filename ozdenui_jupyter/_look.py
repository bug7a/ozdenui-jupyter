# Bismillah
"""_look.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
python -m ozdenui_jupyter look: runs a program (a .py file) or the code cells of a notebook (an .ipynb file) without
Jupyter, takes a picture of the first drawing of an app and saves it as a PNG. For an AI assistant (and a person in a
hurry) that must see what an app draws: a program that runs without an error can still have a part covered or cut.
How: the app runs as in a cell, but its page is a file: every command it sends in the first seconds is written into a
page with basic.js and the components, and a hidden Chrome (or Edge) draws that page into the picture. Nothing answers
from the page (a measure() is None, a Dialog waits), and the picture shows what was drawn until then.
WHY in the package: an assistant that wrote an app could only say "no error"; one look at the picture shows a covered
or a squeezed part.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

from . import _loader
from . import app as app_module

DEFAULT_WAIT_SECONDS = 1.5
DEFAULT_WIDTH = 800  # the width of an app of "100%" (the width of a cell)
START_SECONDS = 20  # an app whose page never started (an error in start()) is not waited for longer
CHROME_SECONDS = 60
PAGE_SECONDS_IN_CHROME = 3000  # the time of the page in Chrome before its picture (ms): its own timers and motions
LOOK_VIEW = "look"
LOOK_PAGE = 1
_CHROME_PATHS = {
    "darwin": ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
               "/Applications/Chromium.app/Contents/MacOS/Chromium",
               "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
               "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"),
    "win32": (r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe",
              r"%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe",
              r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe",
              r"%PROGRAMFILES(X86)%\Microsoft\Edge\Application\msedge.exe",
              r"%PROGRAMFILES%\Microsoft\Edge\Application\msedge.exe"),
}
_CHROME_NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome")
NO_CHROME = ("the picture needs Google Chrome, Chromium or Microsoft Edge; give its path in OZDENUI_CHROME if it is "
             "somewhere else")


def find_chrome():
    """The path of a Chrome (or Edge) of this computer, or None."""
    given = os.environ.get("OZDENUI_CHROME")
    if given:
        return given if os.path.exists(given) else None
    for path in _CHROME_PATHS.get(sys.platform, ()):
        path = os.path.expandvars(path)
        if os.path.exists(path):
            return path
    for name in _CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return found
    return None


class RecordLink:
    """The link of an app in a look: a view that keeps what the app sends and answers its questions with nothing."""

    def __init__(self, app, values):
        self.app = app
        self.values = dict(values)
        self.commands = []
        self.is_shown = False
        self.lock = threading.Lock()

    def post(self, message):
        kind = message.get("t")
        if kind == "apply":
            with self.lock:
                self.commands.extend(message.get("commands", []))
        elif kind == "request":
            # WHY at once: nobody answers in a look; the code that asked goes on with None
            self.app._on_message({"t": "reply", "request": message.get("request"), "value": None})
        elif kind == "print":
            for stream, text in message.get("lines", []):
                (sys.stderr if stream == "err" else sys.stdout).write(text)

    def set_value(self, name, value):
        self.values[name] = value

    def show(self, app):
        """The page of the look is ready at once: start() runs."""
        if self.is_shown:
            return
        self.is_shown = True
        width, height = page_size_of(app)
        dark = (app._wanted_theme == "dark")
        app._on_message({"t": "ready", "view": LOOK_VIEW, "page": LOOK_PAGE, "basic": basic_version(), "width": width,
                         "height": height, "dark": dark})

    def mimebundle(self, **options):
        self.show(self.app)
        return {"text/plain": repr(self.app)}

    def recorded(self):
        with self.lock:
            return list(self.commands)


def basic_version():
    """The version of the basic.js of the package (basic.min.js writes it as version:"26.11.10")."""
    match = re.search(r'\bversion\s*[:=]\s*"(\d+(?:\.\d+)+)"', _loader.script_of("basic/basic.min.js"))
    return match.group(1) if match else ""


def page_size_of(app):
    width, height = app.size
    width_px = int(width[:-2]) if width.endswith("px") and width[:-2].isdigit() else DEFAULT_WIDTH
    return width_px, int(height)


def _script_text(code):
    """WHY: a "</script" in the code (a text of a component) ends the script element of the page."""
    return code.replace("</script", "<\\/script").replace("</SCRIPT", "<\\/SCRIPT").replace("<!--", "<\\!--")


def page_html(app, commands):
    """A page that draws the commands of the app, with nothing behind it: basic.js, the bridge, page.js, then the
    commands when the page is ready."""
    boot = _loader.boot_files()
    page_color = app_module._DARK_PAGE_COLOR if app.theme == "dark" else ""
    head = [
        "<!DOCTYPE html>",
        "<html lang=\"en\"><head><meta charset=\"utf-8\"><title>OzdenUI look</title>",
        f"<style>{boot['css']}</style>",
        "<script>window.name = " + json.dumps(app_module_early_prefix() + page_color) + ";"
        "window.__ozdenuiHost = { upload: function () {} };"
        "window.pywebview = { api: { emit: function () {}, ready: function () {"
        " window.__ozdenuiPage.apply(window.__ozdenuiLook); } } };</script>",
    ]
    for script in boot["scripts"]:
        head.append(f"<script>{_script_text(script['code'])}</script>")
    commands_text = _script_text(json.dumps(commands, ensure_ascii=False)).replace("</", "<\\/")
    head.append(f"<script>window.__ozdenuiLook = {commands_text};</script>")
    head.append("</head><body></body></html>")
    return "\n".join(head)


def app_module_early_prefix():
    return "ozdenui-page-color:"  # the same as bridge.js and notebook.js


def frame_html(app_file, width, height):
    """The page Chrome draws: the page of the app in a frame of its size at the top left.
    WHY a frame: Chrome without a window is at least 500 px wide, so a smaller app was laid out wider than its picture
    (its middle was not in the middle)."""
    return ("<!DOCTYPE html><html><head><meta charset=\"utf-8\"><style>html, body { margin: 0; background: #FFFFFF; }"
            f"iframe {{ position: fixed; left: 0; top: 0; width: {width}px; height: {height}px; border: 0; }}</style>"
            f"</head><body><iframe src=\"{app_file}\"></iframe></body></html>")


def take_picture(html_path, picture, width, height, scale):
    """Chrome draws the page into the picture. Returns None, or what went wrong."""
    chrome = find_chrome()
    if chrome is None:
        return NO_CHROME
    profile = tempfile.mkdtemp(prefix="ozdenui-look-chrome-")
    command = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--hide-scrollbars", "--mute-audio", f"--user-data-dir={profile}", f"--window-size={width},{height}",
               f"--force-device-scale-factor={scale}", f"--virtual-time-budget={PAGE_SECONDS_IN_CHROME}",
               f"--screenshot={os.path.abspath(picture)}", "file://" + os.path.abspath(html_path).replace(os.sep, "/")]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=CHROME_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"Chrome could not draw the page: {error}"
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not os.path.exists(picture):
        return f"Chrome made no picture: {(result.stderr or result.stdout).strip()[-400:]}"
    return None


# *** RUNNING THE CODE

def _run_python_file(path):
    old_argv, old_path = sys.argv, list(sys.path)
    sys.argv = [path]
    sys.path.insert(0, os.path.dirname(path))  # as python program.py does: the modules next to the program
    # WHY as one cell: a program that ends with App(...) (as a cell does) showed no app when it ran as a script
    with open(path, encoding="utf-8") as file:
        code = file.read()
    try:
        run_cell(code, {"__name__": "__main__", "__file__": path}, path)
    finally:
        sys.argv, sys.path[:] = old_argv, old_path


def code_cells(notebook_path):
    """The code of the code cells of a notebook, without the lines of the notebook itself (!pip, %magic, %%cell)."""
    with open(notebook_path, encoding="utf-8") as file:
        notebook = json.load(file)
    cells = []
    for cell in notebook.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source", "")
        text = "".join(source) if isinstance(source, list) else str(source)
        if text.lstrip().startswith("%%"):
            continue
        lines = [line for line in text.splitlines() if not line.lstrip().startswith(("!", "%"))]
        cells.append("\n".join(lines))
    return cells


def run_cell(code, namespace, name):
    """Runs a cell as a notebook does: its last line, when it is an expression, is shown (an App there is shown)."""
    tree = ast.parse(code, filename=name)
    last = tree.body[-1] if tree.body else None
    if isinstance(last, ast.Expr):
        tree.body = tree.body[:-1]
        exec(compile(tree, name, "exec"), namespace)
        value = eval(compile(ast.Expression(last.value), name, "eval"), namespace)
        if hasattr(value, "_repr_mimebundle_"):
            value._repr_mimebundle_()
        return
    exec(compile(tree, name, "exec"), namespace)


def _run_notebook(path):
    namespace = {"__name__": "__main__", "__file__": path}
    old_path = list(sys.path)
    sys.path.insert(0, os.path.dirname(path))
    try:
        for number, code in enumerate(code_cells(path), start=1):
            if code.strip():
                run_cell(code, namespace, f"{os.path.basename(path)}, cell {number}")
    finally:
        sys.path[:] = old_path


def look(program, picture, wait_seconds=DEFAULT_WAIT_SECONDS, theme="", app_number=0, scale=2, keep_html=""):
    """Runs the program (or the notebook), saves the picture of its app and closes it. app_number: which app (1: the
    first one shown; 0: the last one). keep_html: a folder that keeps the pages Chrome drew (to open them in a browser).
    Returns None, or what went wrong."""
    program = os.path.abspath(program)
    shown = []

    def make_link(app, values):
        return RecordLink(app, values)

    def on_app(app):
        if app not in shown:
            shown.append(app)
        app._link.show(app)

    app_module._look = {"theme": theme, "make_link": make_link, "on_app": on_app}
    try:
        if program.endswith(".ipynb"):
            _run_notebook(program)
        else:
            _run_python_file(program)
        if not shown:
            return "the program showed no app (no App(...) as the last line of a cell, no App(...).run())"
        if app_number > len(shown):
            return f"the program showed {len(shown)} app(s), not {app_number}"
        app = shown[app_number - 1] if app_number else shown[-1]
        if not app._ready.wait(START_SECONDS):
            return "the app did not start"
        _wait_for_start(app, START_SECONDS)
        time.sleep(wait_seconds)
        commands = app._link.recorded()
        width, height = page_size_of(app)
        folder = keep_html or tempfile.mkdtemp(prefix="ozdenui-look-")
        os.makedirs(folder, exist_ok=True)
        try:
            with open(os.path.join(folder, "app.html"), "w", encoding="utf-8") as file:
                file.write(page_html(app, commands))
            with open(os.path.join(folder, "look.html"), "w", encoding="utf-8") as file:
                file.write(frame_html("app.html", width, height))
            return take_picture(os.path.join(folder, "look.html"), picture, width, height, scale)
        finally:
            if not keep_html:
                shutil.rmtree(folder, ignore_errors=True)  # WHY: every look left about 700 KB behind
    finally:
        for app in list(app_module._apps):
            app.close()
        app_module._look = None


def _wait_for_start(app, seconds):
    """Until the first drawing went to the page of the look (or start() waits for a dialog: its drawing goes then
    too). WHY the drawing and not the end of start(): start() runs before the page, its drawing goes a moment later."""
    end = time.monotonic() + seconds
    while time.monotonic() < end and "first_draw_sent" not in app.timings and not app._pending_answers:
        time.sleep(0.02)
