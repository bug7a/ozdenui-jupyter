# Bismillah
"""jupyter.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
A real JupyterLab (or Notebook 7) for the checks: a server of its own on a free port, with its own settings, kernels
and files in a folder of the check (nothing goes into the Jupyter folders of the person), and a hidden Chrome that
opens a notebook, runs its cells and plays its apps as a person would (Playwright).
Usage, from another check:
    with Jupyter(folder) as jupyter:
        notebook = jupyter.open("counter.ipynb")
        notebook.run_all()
        app = notebook.app()               # the last app of the notebook (its frame)
        app.click_text("+")
        app.wait_text("1")
        notebook.picture("counter.png")    # the app with its grip and its lines
The browser: Google Chrome of the computer (channel="chrome"); CHECK_BROWSER=chromium takes the Chromium of
Playwright (python -m playwright install chromium), as the CI does.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

TOKEN = "ozdenui-check"
SERVER_SECONDS = 60
KERNEL_SECONDS = 90
DRAW_SECONDS = 30
APP_SELECTOR = "iframe.ozdenui-jupyter-frame"
VIEW_SELECTOR = ".ozdenui-jupyter"
LAB_THEMES = {"light": "JupyterLab Light", "dark": "JupyterLab Dark"}
# WHY these settings: a popup of the news of Jupyter came over the apps in the pictures, and a check must not wait
#     for the internet.
LAB_SETTINGS = {
    "@jupyterlab/apputils-extension/notification.jupyterlab-settings": {"fetchNews": "false", "checkForUpdates": False},
    "@jupyterlab/apputils-extension/palette.jupyterlab-settings": {},
}


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def jupyter_command():
    """The jupyter command of the Python that runs the check (the one of the package)."""
    folder = Path(sys.executable).parent
    for name in ("jupyter", "jupyter.exe"):
        if (folder / name).exists():
            return [str(folder / name)]
    return [sys.executable, "-m", "jupyter"]


class Jupyter:
    """A server and a hidden browser. kind: "lab" or "notebook" (Notebook 7). theme: the theme of JupyterLab."""

    def __init__(self, root, kind="lab", theme="light", width=1200, height=900, scale=1, keep_home=False):
        self.root = Path(root).resolve()
        self.kind = kind
        self.theme = theme
        self.width = width
        self.height = height
        self.scale = scale
        self.home = Path(tempfile.mkdtemp(prefix="ozdenui-check-home-"))
        self.keep_home = keep_home
        self.port = free_port()
        self.server = None
        self.playwright = None
        self.browser = None
        self.log_path = self.home / "server.log"

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *error):
        self.stop()
        return False

    def environment(self):
        env = dict(os.environ)
        for name in ("JUPYTER_CONFIG_DIR", "JUPYTER_DATA_DIR", "JUPYTER_RUNTIME_DIR", "IPYTHONDIR"):
            env[name] = str(self.home / name.lower())
        env["PYTHONUNBUFFERED"] = "1"
        return env

    def write_settings(self):
        settings = self.home / "jupyter_config_dir" / "lab" / "user-settings"
        for name, values in LAB_SETTINGS.items():
            path = settings / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(values), encoding="utf-8")
        theme = settings / "@jupyterlab" / "apputils-extension" / "themes.jupyterlab-settings"
        theme.write_text(json.dumps({"theme": LAB_THEMES[self.theme]}), encoding="utf-8")

    def start(self):
        self.write_settings()
        app = "lab" if self.kind == "lab" else "notebook"
        command = jupyter_command() + [app, "--no-browser", f"--port={self.port}", f"--IdentityProvider.token={TOKEN}",
                                       f"--ServerApp.root_dir={self.root}", "--ServerApp.disable_check_xsrf=True"]
        # WHY: the commands of a check (run the cells) go through window.jupyterapp
        if self.kind == "lab":
            command.append("--LabApp.expose_app_in_browser=True")
        else:
            command.append("--JupyterNotebookApp.expose_app_in_browser=True")
        log = open(self.log_path, "w", encoding="utf-8")
        self.server = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, env=self.environment())
        end = time.monotonic() + SERVER_SECONDS
        while time.monotonic() < end:
            try:
                socket.create_connection(("127.0.0.1", self.port), timeout=0.2).close()
                break
            except OSError:
                if self.server.poll() is not None:
                    raise RuntimeError(f"the Jupyter server ended: {self.log_path.read_text()[-2000:]}")
                time.sleep(0.2)
        self.playwright = sync_playwright().start()
        browser_kind = os.environ.get("CHECK_BROWSER", "chrome")
        if browser_kind == "chromium":
            self.browser = self.playwright.chromium.launch(headless=True)
        else:
            self.browser = self.playwright.chromium.launch(channel="chrome", headless=True)

    def stop(self):
        try:
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
        finally:
            if self.server and self.server.poll() is None:
                self.server.terminate()
                try:
                    self.server.wait(15)
                except subprocess.TimeoutExpired:
                    self.server.kill()
            if not self.keep_home:
                shutil.rmtree(self.home, ignore_errors=True)

    def open(self, notebook):
        """Opens a notebook of the root folder in a new tab and waits for its kernel."""
        context = self.browser.new_context(viewport={"width": self.width, "height": self.height},
                                           device_scale_factor=self.scale, accept_downloads=True)
        page = context.new_page()
        result = Notebook(self, context, page, notebook)
        result.load()
        return result


class Notebook:
    """A notebook open in a tab: its cells, its apps, its pictures."""

    def __init__(self, jupyter, context, page, path):
        self.jupyter = jupyter
        self.context = context
        self.page = page
        self.path = path
        self.browser_messages = []
        page.on("console", lambda message: self.browser_messages.append((message.type, message.text)))
        page.on("pageerror", lambda error: self.browser_messages.append(("pageerror", str(error))))

    def load(self):
        base = f"http://127.0.0.1:{self.jupyter.port}"
        if self.jupyter.kind == "lab":
            # WHY reset: JupyterLab restored the tabs of the notebooks opened before, and a check found their apps
            address = f"{base}/lab/tree/{self.path}?token={TOKEN}&reset"
        else:
            address = f"{base}/notebooks/{self.path}?token={TOKEN}"
        self.page.goto(address)
        self.page.wait_for_selector(".jp-Notebook", timeout=KERNEL_SECONDS * 1000)
        self.wait_idle(KERNEL_SECONDS)

    def wait_idle(self, seconds=KERNEL_SECONDS):
        """Until the kernel is there and idle (Lab: through its app; Notebook 7: through the status of the page)."""
        script = """() => {
            const app = window.jupyterapp || window.jupyterlab;
            if (app && app.shell && app.shell.currentWidget && app.shell.currentWidget.sessionContext) {
                const session = app.shell.currentWidget.sessionContext.session;
                return !!(session && session.kernel && session.kernel.status === 'idle');
            }
            const status = document.querySelector('.jp-Notebook-ExecutionIndicator, [data-status]');
            return !!document.querySelector('.jp-Notebook') && (!status || status.getAttribute('data-status') === 'idle');
        }"""
        self.page.wait_for_function(script, timeout=seconds * 1000)

    def command(self, name, args=None):
        """A command of JupyterLab (notebook:run-all-cells...)."""
        return self.page.evaluate("([name, args]) => (window.jupyterapp || window.jupyterlab).commands.execute(name, args || {})",
                                  [name, args])

    def run_all(self, wait_for_apps=True):
        self.command("notebook:run-all-cells")
        time.sleep(0.3)
        self.wait_idle()
        if wait_for_apps:
            self.wait_for_apps()

    def run_cell(self, index):
        """Runs one cell (from 0) and waits for the kernel."""
        self.page.evaluate("""(index) => {
            const panel = (window.jupyterapp || window.jupyterlab).shell.currentWidget;
            panel.content.activeCellIndex = index;
        }""", index)
        self.command("notebook:run-cell")
        time.sleep(0.3)
        self.wait_idle()

    def wait_for_apps(self, seconds=DRAW_SECONDS):
        """Until every app frame of the notebook has a page that drew (its plate is hidden)."""
        script = """() => {
            const views = Array.from(document.querySelectorAll('.ozdenui-jupyter'));
            return views.length > 0 && views.every(view => {
                const frame = view.querySelector('iframe.ozdenui-jupyter-frame');
                const plate = view.querySelector('.ozdenui-jupyter-plate');
                const isDrawn = frame && frame.contentWindow && frame.contentWindow.page && frame.contentWindow.__ozdenuiPage;
                return (isDrawn && !plate.classList.contains('is-shown')) || plate.classList.contains('is-shown') && !plate.classList.contains('is-quiet');
            });
        }"""
        self.page.wait_for_function(script, timeout=seconds * 1000)
        time.sleep(0.4)  # WHY: the first commands come a moment after the page told it was ready

    def views(self):
        return self.page.query_selector_all(VIEW_SELECTOR)

    def app(self, number=-1):
        """The app of a view (0: the first one of the notebook, -1: the last one)."""
        views = self.views()
        if not views:
            raise AssertionError("the notebook shows no app")
        return App(self, views[number])

    def plate_texts(self):
        return self.page.evaluate("Array.from(document.querySelectorAll('.ozdenui-jupyter-plate.is-shown')).map(p => p.textContent)")

    def page_errors(self):
        """The errors of the browser that belong to an app (not the warnings of JupyterLab itself)."""
        return [text for kind, text in self.browser_messages if kind in ("error", "pageerror") and "ozdenui" in text.lower()]

    def picture(self, path, number=-1, whole_view=True):
        """A picture of an app: the whole view (its grip and its lines) or only the page."""
        view = self.views()[number]
        target = view if whole_view else view.query_selector(APP_SELECTOR)
        target.scroll_into_view_if_needed()
        target.screenshot(path=str(path))
        return path

    def notebook_picture(self, path, clip=None):
        self.page.screenshot(path=str(path), clip=clip)
        return path

    def close(self):
        """Shuts the kernel of the notebook down and closes its tab. WHY the kernel: the kernels of the notebooks
        checked before stayed alive and filled the memory."""
        try:
            self.page.evaluate("""async () => {
                const app = window.jupyterapp || window.jupyterlab;
                const widget = app && app.shell.currentWidget;
                if (widget && widget.sessionContext) await widget.sessionContext.shutdown();
            }""")
        except Exception:  # WHY: a tab that is gone already has no kernel to shut down
            pass
        self.context.close()


class App:
    """The page of one app (its frame) and the parts of its view."""

    def __init__(self, notebook, view):
        self.notebook = notebook
        self.view = view
        self.frame = view.query_selector(APP_SELECTOR).content_frame()

    def text(self):
        return self.frame.evaluate("document.body.innerText")

    def wait_text(self, text, seconds=10):
        self.frame.wait_for_function("(text) => document.body.innerText.includes(text)", arg=text, timeout=seconds * 1000)

    def wait_no_text(self, text, seconds=10):
        self.frame.wait_for_function("(text) => !document.body.innerText.includes(text)", arg=text, timeout=seconds * 1000)

    def click_text(self, text, exact=True, nth=0, double=False):
        """Clicks a text of the page as a person does: at its middle, with the mouse.
        WHY the mouse and not a click of Playwright: a text of basic.js lets the clicks through to its box
        (pointer-events: none), and an app lower in the notebook was "outside of the viewport" for Playwright: the
        text is brought into the middle of the notebook first (scrollIntoView moves the notebook too)."""
        self.click_element(self.frame.get_by_text(text, exact=exact).nth(nth), double)

    def click(self, selector, double=False):
        self.click_element(self.frame.locator(selector).first, double)

    def click_element(self, locator, double=False):
        locator.wait_for(state="attached", timeout=10000)
        box = self.bring_into_view(locator)
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        mouse = self.notebook.page.mouse
        if double:
            mouse.dblclick(x, y)
        else:
            mouse.click(x, y)

    def type(self, text, selector="input, textarea"):
        field = self.frame.locator(selector).first
        field.click()
        field.fill(text)

    def bring_into_view(self, locator, margin=40):
        """Scrolls the notebook until the element is in the window; returns its box.
        WHY the scroller of the notebook: a scrollIntoView() in the frame did not move JupyterLab."""
        page = self.notebook.page
        box = None
        for _attempt in range(12):
            box = locator.bounding_box()
            if box is None:
                raise AssertionError("the element is not shown")
            # WHY the box of the scroller: the bars of JupyterLab (its toolbar) are over the top of the window
            top, bottom = page.evaluate("""() => {
                const scroller = document.querySelector('.jp-WindowedPanel-outer');
                const rect = scroller ? scroller.getBoundingClientRect() : { top: 0, bottom: innerHeight };
                return [rect.top, rect.bottom];
            }""")
            if box["y"] >= top + margin and box["y"] + box["height"] <= bottom - margin:
                return box
            delta = box["y"] + box["height"] / 2 - (top + bottom) / 2
            page.evaluate("""(delta) => {
                const scroller = document.querySelector('.jp-WindowedPanel-outer') || document.scrollingElement;
                scroller.scrollBy(0, delta);
            }""", delta)
            page.wait_for_timeout(250)
        return box

    def press(self, key):
        self.frame.page.keyboard.press(key)

    def evaluate(self, script, arg=None):
        return self.frame.evaluate(script, arg)

    def lines(self):
        """The lines the app printed (the text under it)."""
        return self.view.evaluate("view => Array.from(view.querySelectorAll('.ozdenui-jupyter-console-lines span')).map(s => s.textContent).join('')")

    def error_lines(self):
        return self.view.evaluate("view => Array.from(view.querySelectorAll('.ozdenui-jupyter-console-lines span.is-error')).map(s => s.textContent).join('')")

    def plate(self):
        return self.view.evaluate("view => { const p = view.querySelector('.ozdenui-jupyter-plate'); return p.classList.contains('is-shown') ? p.textContent : ''; }")
