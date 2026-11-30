# Bismillah
"""test_handbook.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Every whole cell of the handbook (handbook/*.md and handbook/turkce/*.md: a Python block that starts with
"from ozdenui_jupyter import") runs as a notebook runs it, with the fake link of the tests: the apps it shows get a
page, their start() runs, and nothing is printed under them (no error, no "is not a param"). So the handbook stays
true when the package changes. A chapter that is not written yet is not a fault: the folder may be empty.
Usage: .venv/bin/python -m pytest tests/test_handbook.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import re
from pathlib import Path

import pytest

from ozdenui_jupyter import _look

from fake_link import app_lines, settle, wait_for_first_draw

HANDBOOK_FOLDER = Path(__file__).resolve().parent.parent / "handbook"
CODE_BLOCK = re.compile(r"```python\n(.*?)```", re.DOTALL)
CELL_START = "from ozdenui_jupyter import"
# What an app must not print under itself: an error, or a name its object does not have.
WRONG_LINES = ("Traceback", "Error", "is not a param", "is written \"")


def chapters():
    """[(its name, its file)]: "03-layout", "turkce/03-layout"."""
    pages = sorted(HANDBOOK_FOLDER.glob("*.md")) + sorted((HANDBOOK_FOLDER / "turkce").glob("*.md"))
    return [(page.relative_to(HANDBOOK_FOLDER).with_suffix("").as_posix(), page) for page in pages]


def blocks():
    """(the name of the block, its code) of every Python block of the handbook."""
    found = []
    for name, page in chapters():
        for number, code in enumerate(CODE_BLOCK.findall(page.read_text(encoding="utf-8")), start=1):
            found.append((f"{name}-{number}", code))
    return found


def whole_cells():
    return [pytest.param(code, id=name) for name, code in blocks() if code.startswith(CELL_START)]


def cell_code(code):
    """The code of a cell without the lines of the notebook itself (!pip, %magic), as python -m ozdenui_jupyter look."""
    return "\n".join(line for line in code.splitlines() if not line.lstrip().startswith(("!", "%")))


def run_whole_cell(code, shown, name="the cell"):
    """Runs the cell as a notebook does (its last line shows its app), gives every app it showed a page and waits for
    its start(). Returns (the apps, what they printed and what the cell printed on stderr)."""
    with app_lines() as streams:
        namespace = {"__name__": "__main__"}
        _look.run_cell(cell_code(code), namespace, name)
        apps = list(dict.fromkeys(shown))
        for app in apps:
            app._link.ready()
            wait_for_first_draw(app)
            settle(app)
    printed = "".join(app._link.printed() for app in apps) + streams.err.text
    return apps, printed, namespace


def test_every_python_block_of_the_handbook_is_python():
    problems = []
    for name, code in blocks():
        try:
            compile(cell_code(code), f"{name}.md", "exec")
        except SyntaxError as error:
            problems.append(f"{name}: {error}")
    assert problems == []


def test_a_turkish_chapter_has_the_name_of_an_english_one():
    english = {page.name for page in HANDBOOK_FOLDER.glob("*.md")}
    turkish = {page.name for page in (HANDBOOK_FOLDER / "turkce").glob("*.md")}
    assert turkish <= english


@pytest.mark.parametrize("code", whole_cells())
def test_a_whole_cell_of_the_handbook_makes_its_app(code, fake_links, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # WHY: a cell may save a file
    apps, printed, _namespace = run_whole_cell(code, fake_links)
    assert apps, "a whole cell shows its app (its last line, or run())"
    wrong = [line for line in printed.splitlines() if any(word in line for word in WRONG_LINES)]
    assert wrong == [], printed


def test_the_check_finds_a_wrong_param_and_an_error(fake_links):
    """WHY: a check that finds nothing must be able to find something."""
    code = ("from ozdenui_jupyter import App, Label\n"
            "def start(page):\n"
            "    Label(txet='Hi')\n"
            "    raise ValueError('broken')\n"
            "App(start)\n")
    apps, printed, _namespace = run_whole_cell(code, fake_links)
    assert len(apps) == 1
    assert '"txet" is not a param of Label' in printed and "ValueError: broken" in printed
