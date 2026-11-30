# Bismillah
"""test_agents.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The rules for an AI assistant (ozdenui_jupyter/AGENTS.md) stay true, and python -m ozdenui_jupyter agents writes them
into a project without touching the lines of the user: the cell in the rules shows its app and its start() makes the
objects without a warning (then a note is added as a click would add it), every class of the package is named in them
(the table of the components too), and the names they give in code marks are names of the package.
Usage: .venv/bin/python -m pytest tests/test_agents.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import inspect
import re

import pytest

import ozdenui_jupyter
from ozdenui_jupyter import App
from ozdenui_jupyter import __main__ as command

from fake_link import app_lines, on_app_thread, settle
from test_handbook import CELL_START, CODE_BLOCK, WRONG_LINES, run_whole_cell

RULES = command.RULES_FILE.read_text(encoding="utf-8")
# Left out of the rules: the error of a closed app and a helper of the pictures
NOT_NAMED = ("WindowClosed", "picture_address")
PYTHON_WORDS = ("None", "True", "False")


def wrong_lines(printed):
    return [line for line in printed.splitlines() if any(word in line for word in WRONG_LINES)]


def test_the_cell_of_the_rules_shows_its_app_and_adds_a_note(fake_links):
    cells = [code for code in CODE_BLOCK.findall(RULES) if code.startswith(CELL_START) and "App(" in code]
    assert len(cells) == 1
    [app], printed, scope = run_whole_cell(cells[0], fake_links, "AGENTS.md")
    assert wrong_lines(printed) == [], printed
    link = app._link
    mark = link.count()
    with app_lines():
        scope["view"]["name"].text = "Milk"  # as a cell would set it (the page sends the typed text the same way)
        on_app_thread(app, scope["add_note"])
        on_app_thread(app, scope["add_note"])  # an empty name: a warning in a Toast, no note
        settle(app)
    assert scope["notes"] == ["Milk"]
    assert scope["view"]["count"].text == "Notes: 1" and scope["view"]["name"].text == ""
    commands = link.commands(mark)
    assert any(command["op"] == "create" and command["props"].get("plainText") == "Milk" for command in commands)
    assert any(command["op"] == "static" and command["target"] == "Toast" for command in commands)
    assert wrong_lines(link.printed(after=mark)) == []


def test_every_public_name_of_the_package_is_in_the_rules():
    missing = [name for name in ozdenui_jupyter.__all__ if name not in NOT_NAMED and not re.search(rf"\b{name}\b", RULES)]
    assert missing == []


def test_the_rules_name_call_soon():
    assert re.search(r"\bcall_soon\b", RULES)


def test_every_class_of_the_table_of_the_components_is_a_class_of_the_package():
    table = RULES.split("## Components", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in table.splitlines() if line.startswith("|") and not line.startswith(("| For", "|---"))]
    named = {name for row in rows for name in re.findall(r"`([A-Z][A-Za-z]+)[`(.]", row.split("|")[2])}
    assert len(rows) >= 8 and len(named) > 40
    assert sorted(named - set(ozdenui_jupyter.__all__)) == []


def test_a_class_named_in_the_rules_is_a_class_of_the_package():
    named = set(re.findall(r"`([A-Z][A-Za-z]+)(?:\(|`)", RULES))
    unknown = sorted(name for name in named if name not in PYTHON_WORDS and not hasattr(ozdenui_jupyter, name))
    assert unknown == []


def test_the_params_of_the_app_in_the_rules_are_its_params():
    line = re.search(r"`App\(start, size=.*?\)`", RULES, re.DOTALL).group(0)
    known = inspect.signature(App.__init__).parameters
    given = re.findall(r"(\w+)=", line)
    assert {"size", "theme", "style", "accent", "resizable", "title"} <= set(given)
    assert [name for name in given if name not in known] == []


def test_the_command_makes_the_file(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert command.main(["agents"]) == 0
    text = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert text.startswith(command.START_MARK) and text.endswith(command.END_MARK + "\n")
    assert "## Layout" in text
    assert "made" in capsys.readouterr().out


def test_the_command_keeps_the_lines_of_the_user_and_writes_the_rules_once(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    target = tmp_path / "CLAUDE.md"
    target.write_text("# My project\n\nAnswer in Turkish.\n", encoding="utf-8")
    assert command.main(["agents", "CLAUDE.md"]) == 0
    first = target.read_text(encoding="utf-8")
    assert first.startswith("# My project\n\nAnswer in Turkish.\n\n" + command.START_MARK)
    assert "added" in capsys.readouterr().out
    command.main(["agents", "CLAUDE.md"])
    assert target.read_text(encoding="utf-8") == first
    assert "already" in capsys.readouterr().out


def test_the_command_changes_only_its_own_part(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    target = tmp_path / "AGENTS.md"
    target.write_text(f"# Mine\n\n{command.START_MARK}\nold rules\n{command.END_MARK}\n\n## After\nMine too.\n", encoding="utf-8")
    command.main(["agents"])
    text = target.read_text(encoding="utf-8")
    assert "old rules" not in text and text.count(command.START_MARK) == 1
    assert text.startswith("# Mine\n\n") and text.endswith(command.END_MARK + "\n## After\nMine too.\n")
    assert "updated" in capsys.readouterr().out


def test_print_writes_no_file_and_a_wrong_word_shows_the_usage(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert command.main(["agents", "--print"]) == 0
    assert "## Layout" in capsys.readouterr().out
    assert command.main(["agent"]) == 2
    assert "python -m ozdenui_jupyter agents" in capsys.readouterr().out
    assert command.main([]) == 0
    assert list(tmp_path.iterdir()) == []


def test_the_package_points_an_assistant_to_the_rules():
    # WHY: an assistant that was not given the rules opens the package to learn it; its first lines send it to them
    stubs = (command.RULES_FILE.parent / "__init__.pyi").read_text(encoding="utf-8")
    assert "read AGENTS.md next to this file" in ozdenui_jupyter.__doc__
    assert "read AGENTS.md next to this file" in stubs[:800]


def test_the_rules_are_short():
    assert len(RULES.splitlines()) < 230  # WHY: CLAUDE.md of the project: "short (about 180 lines)"
