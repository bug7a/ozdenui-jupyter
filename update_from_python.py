# Bismillah
"""update_from_python.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Copies the shared part from OzdenUI for Python (../ozdenui-python) into this package: the Python layer of the objects
and the components (objects.py, components.py, values.py, _kit.py), the bridge of the page (web/bridge.js), the list of
the components (web/components.js) and the copy of the kit (web/basic/, web/comp/). Then it writes the stubs again.
Only the first lines of a header change (the name of this package, its web page, a line that says it is a copy).
Usage: .venv/bin/python update_from_python.py                 (the folder next to this one)
       .venv/bin/python update_from_python.py --from ~/Documents/GitHub/ozdenui-python
WHY a copy and not a dependency: a notebook needs no window, so the package must not bring pywebview; and a copy keeps
this package working when the other one changes its inner parts. A fix of the shared part goes into ozdenui-python
first, then comes here with this script (tests/test_copy.py says when the copy is old).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = HERE / "ozdenui_jupyter"
DEFAULT_SOURCE = HERE.parent / "ozdenui-python"
PYTHON_FILES = ("objects.py", "components.py", "values.py", "_kit.py")
WEB_FILES = ("bridge.js", "components.js")
WEB_FOLDERS = ("basic", "comp")
OLD_NAME = " - ozdenui v0.1 (OzdenUI: basic.js for Python)"
NEW_NAME = " - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)"
OLD_PAGE = "Webpage: https://bug7a.github.io/ozdenui-python/"
NEW_PAGE = "Webpage: https://bug7a.github.io/ozdenui-jupyter/"
COPY_NOTE = ("A copy of the same file of OzdenUI for Python (update_from_python.py): change it there, then copy it "
             "again.")
SKIPPED_NAMES = (".DS_Store", "__pycache__")


def with_new_header(name, text):
    """The text with the header of this package. Raises an error when a line it changes is not there (a copy that
    went on without a word would carry the name of the other package)."""
    first_line = name + OLD_NAME
    if first_line not in text or OLD_PAGE not in text:
        raise SystemExit(f"{name}: its header has no {first_line!r} or {OLD_PAGE!r} (nothing was copied)")
    text = text.replace(first_line, name + NEW_NAME + "\n" + COPY_NOTE, 1)
    return text.replace(OLD_PAGE, NEW_PAGE, 1)


def copy_text(source, target, name):
    text = (source / name).read_text(encoding="utf-8")
    (target / name).write_text(with_new_header(name, text), encoding="utf-8")


def copy_folder(source, target):
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(*SKIPPED_NAMES))


def main(words):
    parser = argparse.ArgumentParser(description="Copies the shared part from OzdenUI for Python.")
    parser.add_argument("--from", dest="source", default=str(DEFAULT_SOURCE), help="the folder of ozdenui-python")
    arguments = parser.parse_args(words)
    source = Path(arguments.source).expanduser().resolve()
    python_source = source / "ozdenui"
    # WHY before anything is changed: a wrong folder left the package half copied
    missing = [name for name in PYTHON_FILES if not (python_source / name).is_file()]
    missing += [name for name in WEB_FILES + WEB_FOLDERS if not (python_source / "web" / name).exists()]
    if missing:
        raise SystemExit(f"{source}: not the folder of ozdenui-python (no {', '.join(missing)}; nothing was copied)")
    for name in PYTHON_FILES:
        copy_text(python_source, PACKAGE, name)
    web = PACKAGE / "web"
    web.mkdir(exist_ok=True)
    for name in WEB_FILES:
        copy_text(python_source / "web", web, name)
    for name in WEB_FOLDERS:
        copy_folder(python_source / "web" / name, web / name)
    version = (python_source / "__init__.py").read_text(encoding="utf-8").split('__version__ = "', 1)[1].split('"', 1)[0]
    (PACKAGE / "_copied_from.txt").write_text(f"ozdenui {version}\n", encoding="utf-8")
    count = len(list((web / "comp").glob("*.js")))
    print(f"Copied the shared part of ozdenui {version} ({count} components) from {source}")
    # WHY: the stubs hold the params of the components; a new param of the kit is offered by an editor only after this
    subprocess.run([sys.executable, str(HERE / "make_stubs.py")], check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
