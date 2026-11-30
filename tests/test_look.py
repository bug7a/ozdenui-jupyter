# Bismillah
"""test_look.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
python -m ozdenui_jupyter look (_look.py): the code cells of a notebook (without the lines of the notebook itself), a
cell run as a notebook runs it (its last expression is shown), the page Chrome draws (its scripts can not be ended by a
text, the commands of the app are in it), the way to Chrome, and look() itself: with the picture taken by a fake (no
Chrome), and once with a real hidden Chrome when this computer has one (a PNG of the size of the app).
Usage: .venv/bin/python -m pytest tests/test_look.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import json
import os
import re
import struct
import sys
import time

import pytest

from ozdenui_jupyter import App, __main__ as command
from ozdenui_jupyter import _loader, _look
from ozdenui_jupyter import app as app_module

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
LOOK_WAIT = 0.3  # seconds after the first drawing: the first page takes the commands of start() meanwhile
TINY_APP = """from ozdenui_jupyter import App, Label

def start(page):
    page.color = "#F4F5F7"
    Label(text="Hello look", font_size=20)

App(start, title="Tiny", size=(200, 120))"""


def notebook(path, cells):
    """A notebook of the cells: a text that starts with "# " is Markdown, the others are code."""
    notebook_cells = []
    for text in cells:
        kind = "markdown" if text.startswith("# ") else "code"
        notebook_cells.append({"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)})
    path.write_text(json.dumps({"cells": notebook_cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 5}), encoding="utf-8")
    return path


def png_size(path):
    data = path.read_bytes()
    assert data[:8] == PNG_SIGNATURE
    return struct.unpack(">II", data[16:24])


@pytest.fixture(autouse=True)
def look_folders(tmp_path, monkeypatch):
    """The folders a look makes (its pages, the profile of Chrome) go into the folder of the test.
    WHY: look() leaves the folder of its pages behind (it did, before the fix), about 700 KB for each run of the tests."""
    folder = tmp_path / "temp"
    folder.mkdir()
    make_folder = _look.tempfile.mkdtemp
    monkeypatch.setattr(_look.tempfile, "mkdtemp", lambda suffix=None, prefix=None, dir=None: make_folder(suffix, prefix, str(folder)))
    return folder


# *** THE CELLS

def test_code_cells_skips_the_lines_and_the_cells_of_the_notebook_itself(tmp_path):
    path = notebook(tmp_path / "x.ipynb", [
        "# A title",
        "!pip install ozdenui-jupyter\nimport math\n  %matplotlib inline\nvalue = math.pi",
        "%%time\nsum(range(10))",
        "print(value)",
    ])
    data = json.loads(path.read_text(encoding="utf-8"))
    data["cells"][3]["source"] = "print(value)"  # a source as one text, not a list of lines
    path.write_text(json.dumps(data), encoding="utf-8")
    assert _look.code_cells(path) == ["import math\nvalue = math.pi", "print(value)"]


class Shown:
    """A value with the method a notebook calls to show it."""

    def __init__(self):
        self.times = 0

    def _repr_mimebundle_(self, **options):
        self.times += 1
        return {"text/plain": "shown"}


def test_run_cell_shows_the_last_expression_as_a_notebook_does():
    namespace = {"thing": Shown()}
    _look.run_cell("x = 1\nthing", namespace, "cell 1")
    assert namespace["thing"].times == 1 and namespace["x"] == 1
    _look.run_cell("y = thing", namespace, "cell 2")  # an assignment shows nothing
    _look.run_cell("thing\nz = 2", namespace, "cell 3")  # only the last line is shown
    _look.run_cell("", namespace, "cell 4")
    assert namespace["thing"].times == 1 and namespace["z"] == 2
    _look.run_cell("x + 41", namespace, "cell 5")  # a value without the method is only computed
    with pytest.raises(ZeroDivisionError):
        _look.run_cell("1 / 0", namespace, "cell 6")


def test_an_app_as_the_last_line_of_a_cell_is_shown(fake_links):
    namespace = {"__name__": "__main__"}
    _look.run_cell(TINY_APP, namespace, "cell 1")
    assert len(fake_links) == 1 and isinstance(fake_links[0], App)
    _look.run_cell("app = App(lambda page: None)\napp.run()", namespace, "cell 2")
    assert len(fake_links) == 2


# *** THE PAGE

def script_bodies(html):
    return re.findall(r"<script>(.*?)</script>", html, re.S)


def test_page_html_has_the_boot_files_and_the_commands_and_no_text_ends_a_script():
    app = App(lambda page: None, theme="dark")
    commands = [{"op": "create", "id": "o1", "type": "Label", "props": {"plainText": "</script><b>x</b> <!-- y"}}]
    html = _look.page_html(app, commands)
    boot = _loader.boot_files()
    assert html.startswith("<!DOCTYPE html>") and f"<style>{boot['css']}</style>" in html
    bodies = script_bodies(html)
    assert len(bodies) == 1 + len(boot["scripts"]) + 1  # the start, the boot scripts, the commands
    assert "ozdenui-page-color:#1C1C1B" in bodies[0]
    assert "<!--" not in bodies[-1]
    data = bodies[-1][len("window.__ozdenuiLook = "):-1].replace("<\\!--", "<!--")
    assert json.loads(data) == commands
    for script in boot["scripts"]:
        assert _look._script_text(script["code"]) in bodies
    assert _look.app_module_early_prefix() == "ozdenui-page-color:"


def test_the_prefix_of_the_page_color_is_the_same_on_every_side():
    prefix = _look.app_module_early_prefix()
    for name in ("bridge.js", "notebook.js"):
        assert f'"{prefix}"' in (_loader.WEB_FOLDER / name).read_text(encoding="utf-8"), name


def test_the_size_of_the_picture_is_the_size_of_the_app():
    assert _look.page_size_of(App(lambda page: None, size=(300, 200))) == (300, 200)
    assert _look.page_size_of(App(lambda page: None, size=("100%", 200))) == (_look.DEFAULT_WIDTH, 200)
    assert _look.page_size_of(App(lambda page: None, size=("40em", 150))) == (_look.DEFAULT_WIDTH, 150)
    frame = _look.frame_html("app.html", 300, 200)
    assert 'src="app.html"' in frame and "width: 300px; height: 200px;" in frame


def test_a_look_tells_the_app_the_version_of_basic_js():
    assert re.fullmatch(r"\d+\.\d+\.\d+", _look.basic_version())


def test_find_chrome_takes_the_path_given_and_then_the_known_places(monkeypatch, tmp_path):
    browser = tmp_path / "my-chrome"
    browser.write_text("")
    monkeypatch.setenv("OZDENUI_CHROME", str(browser))
    assert _look.find_chrome() == str(browser)
    monkeypatch.setenv("OZDENUI_CHROME", str(tmp_path / "not there"))
    assert _look.find_chrome() is None
    monkeypatch.delenv("OZDENUI_CHROME")
    monkeypatch.setattr(_look, "_CHROME_PATHS", {})
    monkeypatch.setattr(_look.shutil, "which", lambda name: "/opt/bin/chromium" if name == "chromium" else None)
    assert _look.find_chrome() == "/opt/bin/chromium"
    monkeypatch.setattr(_look.shutil, "which", lambda name: None)
    assert _look.find_chrome() is None
    assert _look.take_picture("x.html", str(tmp_path / "x.png"), 10, 10, 1) == _look.NO_CHROME


# *** look()

@pytest.fixture
def drawn_pages(monkeypatch):
    """take_picture() without Chrome: it keeps the page it would draw and writes a picture of one byte."""
    pages = []

    def fake_picture(html_path, picture, width, height, scale):
        folder = os.path.dirname(html_path)
        with open(os.path.join(folder, "app.html"), encoding="utf-8") as file:
            pages.append({"html": file.read(), "size": (width, height), "scale": scale})
        with open(picture, "wb") as file:
            file.write(b"x")
        return None

    monkeypatch.setattr(_look, "take_picture", fake_picture)
    return pages


def test_look_runs_a_notebook_and_draws_the_commands_of_its_last_app(tmp_path, drawn_pages):
    path = notebook(tmp_path / "tiny.ipynb", ["# Tiny", "!pip install ozdenui-jupyter", TINY_APP])
    assert _look.look(str(path), str(tmp_path / "tiny.png"), wait_seconds=LOOK_WAIT, theme="dark") is None
    [page] = drawn_pages
    assert page["size"] == (200, 120) and page["scale"] == 2
    assert "Hello look" in page["html"] and "ozdenui-page-color:#1C1C1B" in page["html"]
    assert app_module._look is None and app_module._apps == []


def test_look_of_a_program_takes_the_app_asked_and_tells_what_went_wrong(tmp_path, drawn_pages):
    program = tmp_path / "two.py"
    program.write_text("from ozdenui_jupyter import App, Label\n"
                       "App(lambda page: Label(text='first app'), size=(300, 150)).run()\n"
                       "App(lambda page: Label(text='second app'), size=(320, 160)).run()\n", encoding="utf-8")
    assert _look.look(str(program), str(tmp_path / "two.png"), wait_seconds=LOOK_WAIT, app_number=1) is None
    assert "first app" in drawn_pages[-1]["html"] and drawn_pages[-1]["size"] == (300, 150)
    assert "the program showed 2 app(s), not 3" == _look.look(str(program), str(tmp_path / "x.png"), LOOK_WAIT, app_number=3)
    plain = tmp_path / "plain.py"
    plain.write_text("from ozdenui_jupyter import App\napp = App(lambda page: None)\n", encoding="utf-8")
    assert _look.look(str(plain), str(tmp_path / "plain.png"), LOOK_WAIT).startswith("the program showed no app")


def test_a_program_that_ends_with_its_app_is_shown_as_a_cell_shows_it(tmp_path, drawn_pages):
    program = tmp_path / "cell.py"
    program.write_text("import sys\nassert __file__.endswith('cell.py') and sys.argv[0].endswith('cell.py')\n"
                       + TINY_APP.replace("Hello look", "Hello program"), encoding="utf-8")
    argv = list(sys.argv)
    assert _look.look(str(program), str(tmp_path / "cell.png"), wait_seconds=LOOK_WAIT) is None
    assert "Hello program" in drawn_pages[-1]["html"] and drawn_pages[-1]["size"] == (200, 120)
    assert sys.argv == argv
    two = tmp_path / "two_lines.py"
    two.write_text("from ozdenui_jupyter import App\nApp(lambda page: None)\nApp(lambda page: None)\n", encoding="utf-8")
    # only the last line of a cell is shown
    assert _look.look(str(two), str(tmp_path / "two.png"), wait_seconds=LOOK_WAIT, app_number=2) == "the program showed 1 app(s), not 2"


def test_a_look_with_no_wait_still_has_the_first_drawing(tmp_path, drawn_pages, monkeypatch):
    take_first_page = App._take_first_page

    def busy_take_first_page(app):
        time.sleep(0.1)  # WHY: an app thread that is busy for a moment; the look must wait for the first page
        take_first_page(app)

    monkeypatch.setattr(App, "_take_first_page", busy_take_first_page)
    program = tmp_path / "tiny.py"
    program.write_text(TINY_APP, encoding="utf-8")
    assert _look.look(str(program), str(tmp_path / "tiny.png"), wait_seconds=0) is None
    assert "Hello look" in drawn_pages[-1]["html"]


def test_a_look_leaves_no_folder_behind(tmp_path, drawn_pages, look_folders):
    program = tmp_path / "tiny.py"
    program.write_text(TINY_APP, encoding="utf-8")
    assert _look.look(str(program), str(tmp_path / "tiny.png"), wait_seconds=LOOK_WAIT) is None
    assert drawn_pages
    assert list(look_folders.iterdir()) == []


def test_nothing_answers_a_question_in_a_look(tmp_path, drawn_pages):
    program = tmp_path / "measure.py"
    program.write_text("from ozdenui_jupyter import App, Label\n"
                       "def start(page):\n"
                       "    label = Label(text='x')\n"
                       "    Label(text='width: ' + str(label.measure('width')))\n"
                       "App(start).run()\n", encoding="utf-8")
    assert _look.look(str(program), str(tmp_path / "m.png"), wait_seconds=LOOK_WAIT) is None
    assert "width: None" in drawn_pages[-1]["html"]


def test_the_command_look_asks_for_a_file_that_is_there(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert command.main(["look", "no_such.ipynb"]) == 2
    assert "no such file" in capsys.readouterr().out


def test_look_with_a_real_chrome_writes_the_picture_of_the_app(tmp_path):
    if _look.find_chrome() is None:
        pytest.skip(_look.NO_CHROME)
    path = notebook(tmp_path / "tiny.ipynb", [TINY_APP])
    picture = tmp_path / "tiny.png"
    assert _look.look(str(path), str(picture), wait_seconds=0.2, scale=1) is None
    width, height = png_size(picture)
    assert height == 120 and width >= 200
