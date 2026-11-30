# Bismillah
"""test_loader.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The files of the page of an app (_loader.py): what a new page gets at once (the style of basic.js with its fonts as
data: addresses, the boot scripts in their order, a key that changes only with them), the files of a component in the
order they load (the ones it needs first, each once), the components of a file, and the list of the components that
take the packages of App(accent=...).
Usage: .venv/bin/python -m pytest tests/test_loader.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import base64
import re

from ozdenui_jupyter import _loader

COMPONENTS_FILE = _loader.WEB_FOLDER / "components.js"


def test_the_boot_files_carry_their_fonts_and_their_scripts_in_order():
    boot = _loader.boot_files()
    addresses = re.findall(r"url\(([^)]*)\)", boot["css"])
    assert addresses, "the style of basic.js has its fonts"
    assert all(address.startswith("data:font/") for address in addresses), [a[:40] for a in addresses if not a.startswith("data:font/")]
    first_font = addresses[0].split(",", 1)[1]
    assert len(base64.b64decode(first_font)) > 1000
    assert [script["name"] for script in boot["scripts"]] == list(_loader.BOOT_SCRIPTS)
    for script in boot["scripts"]:
        assert script["code"] == (_loader.WEB_FOLDER / script["name"]).read_text(encoding="utf-8")
    assert re.fullmatch(r"[0-9a-f]{16}", boot["key"])


def test_the_key_of_the_boot_files_is_stable():
    key = _loader.boot_files()["key"]
    _loader.boot_files.cache_clear()
    try:
        assert _loader.boot_files()["key"] == key  # WHY: a view keeps the files of a key for the next apps
    finally:
        _loader.boot_files.cache_clear()


def test_the_files_of_a_component_come_in_the_order_they_load():
    assert _loader.files_of("SmartButton") == ("comp/tooltip.js", "comp/smart-button.js")
    assert _loader.files_of("Dialog") == ("comp/tooltip.js", "comp/smart-button.js", "comp/text-field.js", "comp/dialog.js")
    assert _loader.files_of("ScrollArea") == ("basic/scroll-bar.min.js", "comp/scroll-area.js")
    assert _loader.files_of("MinimalAccent") == (_loader.ACCENT_FILE,)
    assert _loader.files_of("Box") == () and _loader.files_of("NoSuchThing") == ()


def test_every_component_needs_files_that_are_there_each_once_before_its_own():
    problems = []
    for name, (own_file, needs) in sorted(_loader.component_entries().items()):
        files = _loader.files_of(name)
        if len(files) != len(set(files)) or files[-1] != own_file:
            problems.append(f"{name}: {files}")
        problems += [f"{name}: no {file}" for file in files if not (_loader.WEB_FOLDER / file).is_file()]
        for need in needs:
            late = [file for file in _loader.files_of(need) if file != own_file and files.index(file) > files.index(own_file)]
            problems += [f"{name}: {file} of {need} after its own file" for file in late]
    assert len(_loader.component_entries()) > 80
    assert problems == []


def test_the_list_of_the_loader_is_read_whole():
    lines = re.findall(r'^\s+\w+: \["[^"]+", \[', COMPONENTS_FILE.read_text(encoding="utf-8"), re.M)
    entries = _loader.component_entries()
    assert len(entries) == len(lines) + 1  # and MinimalAccent, which the list does not have
    assert entries["TextAreaField"] == ("comp/text-area-field.js", ("TextField", "ScrollBar"))


def test_the_components_of_a_file():
    assert _loader.components_of_file("comp/text-field.js") == ("TextField",)
    assert _loader.components_of_file(_loader.ACCENT_FILE) == ("MinimalAccent",)
    assert _loader.components_of_file("comp/no-such-file.js") == ()


def test_the_components_that_take_the_accent_are_components_of_the_list():
    taking = _loader.accent_components()
    assert {"TextField", "CheckBox", "ItemList", "ScrollArea", "Dialog"} <= taking
    assert taking <= set(_loader.component_entries())
    assert "MinimalAccent.COMPONENTS" in _loader.script_of(_loader.ACCENT_FILE)
