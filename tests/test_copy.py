# Bismillah
"""test_copy.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The shared part is the same as in OzdenUI for Python (../ozdenui-python): objects.py, components.py, values.py, _kit.py,
web/bridge.js and web/components.js differ only in the lines of their header that update_from_python.py changes, the
copy of the kit (web/basic/, web/comp/) is the same file by file, and _copied_from.txt names the version it came from.
Skipped where that folder is not (a clone of this repository alone).
WHY: a fix made here in a copy was lost at the next copy; a copy that is old says so here.
Usage: .venv/bin/python -m pytest tests/test_copy.py (an old copy: .venv/bin/python update_from_python.py)

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import sys
from pathlib import Path

import pytest

SOURCE_FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SOURCE_FOLDER))
import update_from_python as update  # noqa: E402  (WHY here: a tool of the source folder, not of the package)

PYTHON_PACKAGE = update.DEFAULT_SOURCE / "ozdenui"
OLD_COPY = "the copy is old: .venv/bin/python update_from_python.py"

pytestmark = pytest.mark.skipif(not PYTHON_PACKAGE.is_dir(), reason=f"no {PYTHON_PACKAGE} on this computer")


def files_of(folder):
    """{the path inside the folder: its bytes}, without what the copy leaves out."""
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in sorted(folder.rglob("*"))
            if path.is_file() and not set(path.relative_to(folder).parts) & set(update.SKIPPED_NAMES)}


@pytest.mark.parametrize("name", update.PYTHON_FILES)
def test_a_python_file_is_the_one_of_ozdenui_python(name):
    source = (PYTHON_PACKAGE / name).read_text(encoding="utf-8")
    assert (update.PACKAGE / name).read_text(encoding="utf-8") == update.with_new_header(name, source), OLD_COPY


@pytest.mark.parametrize("name", update.WEB_FILES)
def test_a_file_of_the_page_is_the_one_of_ozdenui_python(name):
    source = (PYTHON_PACKAGE / "web" / name).read_text(encoding="utf-8")
    assert (update.PACKAGE / "web" / name).read_text(encoding="utf-8") == update.with_new_header(name, source), OLD_COPY


@pytest.mark.parametrize("folder", update.WEB_FOLDERS)
def test_the_copy_of_the_kit_is_the_one_of_ozdenui_python(folder):
    ours, theirs = files_of(update.PACKAGE / "web" / folder), files_of(PYTHON_PACKAGE / "web" / folder)
    assert sorted(set(ours) ^ set(theirs)) == [], OLD_COPY
    changed = sorted(name for name in ours if ours[name] != theirs[name])
    assert changed == [], OLD_COPY
    assert len(ours) > 3


def test_copied_from_names_the_version_of_ozdenui_python():
    text = (PYTHON_PACKAGE / "__init__.py").read_text(encoding="utf-8")
    version = text.split('__version__ = "', 1)[1].split('"', 1)[0]
    assert (update.PACKAGE / "_copied_from.txt").read_text(encoding="utf-8") == f"ozdenui {version}\n", OLD_COPY


def test_the_header_of_a_copy_names_this_package_and_says_it_is_a_copy():
    text = (PYTHON_PACKAGE / "values.py").read_text(encoding="utf-8")
    copied = update.with_new_header("values.py", text)
    assert "values.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)\n" + update.COPY_NOTE in copied
    assert update.NEW_PAGE in copied and update.OLD_PAGE not in copied
    assert copied.count("\n") == text.count("\n") + 1  # one line more: the note
    with pytest.raises(SystemExit, match="nothing was copied"):
        update.with_new_header("values.py", "# Bismillah\n\"\"\"values.py - another package\"\"\"\n")
