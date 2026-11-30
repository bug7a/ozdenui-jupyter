# Bismillah
"""test_headers.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Every code file of the project has the house header: Bismillah on its first line (after a #! line), its name and the
version, and the license block (Started Date, Webpage, the copyright line, the Apache lines). The files of this project
say "Copyright 2026" (its first year); the files copied from OzdenUI for Python (update_from_python.py) keep their
header of 2020-2026 and say on their second line that they are a copy. An example notebook has only Bismillah, on the
first line of its first code cell: the examples are written to be copied into the notebooks of other people.
WHY: a new file got its header only when somebody remembered it; Apache 2.0 4(c) wants the notice in every copy.
Usage: .venv/bin/python -m pytest tests/test_headers.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import json
import os
import re
import sys
from pathlib import Path

import pytest

SOURCE_FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SOURCE_FOLDER))
import update_from_python  # noqa: E402  (WHY here: a tool of the source folder, not of the package)

CODE_SUFFIXES = (".py", ".pyi", ".js", ".css", ".html", ".htm", ".sh", ".bat")
# Not the files of the project: the copy of the kit (its files have their own headers, the kit checks them), the probes
# of 2026-11-20, the pictures of the checks, and the site that _make-repo.sh writes into docs/.
SKIPPED_PATHS = ("ozdenui_jupyter/web/comp/", "ozdenui_jupyter/web/basic/", "_probes/", "pictures/", "docs/")
SKIPPED_FOLDERS = ("dist", "build", "__pycache__")
COPIED_FILES = tuple([f"ozdenui_jupyter/{name}" for name in update_from_python.PYTHON_FILES]
                     + [f"ozdenui_jupyter/web/{name}" for name in update_from_python.WEB_FILES])
OWN_YEARS = "2026"
PRODUCT = r"ozdenui-jupyter v\d+\.\d+ \(OzdenUI: basic\.js for Jupyter\)"
COPYRIGHT = re.compile(r"Copyright (\d{4}(?:-\d{4})?) Bugra Ozden <bugra\.ozden@gmail\.com> \(https://bug7a\.github\.io/\)")
STARTED_DATE = re.compile(r"Started Date: (January|February|March|April|May|June|July|August|September|October|November"
                          r"|December) \d{4}")
WEBPAGE = "Webpage: https://bug7a.github.io/ozdenui-jupyter/"
LICENSE_LINES = ("Licensed under the Apache License, Version 2.0", "SPDX-License-Identifier: Apache-2.0")


def is_skipped_folder(name):
    return name.startswith(".") or name in SKIPPED_FOLDERS or name.endswith(".egg-info")


def project_files(suffixes):
    """The files of the project with these endings, from its folder: "ozdenui_jupyter/app.py", "checks/run_all.py"..."""
    found = []
    for folder, folders, names in os.walk(SOURCE_FOLDER):
        folders[:] = sorted(name for name in folders if not is_skipped_folder(name))
        for name in sorted(names):
            relative = (Path(folder) / name).relative_to(SOURCE_FOLDER).as_posix()
            if name.endswith(suffixes) and not relative.startswith(SKIPPED_PATHS):
                found.append(relative)
    return found


def years_of_the_license():
    return COPYRIGHT.search((SOURCE_FOLDER / "LICENSE").read_text(encoding="utf-8")).group(1)


def has_bismillah_first(relative, text):
    """On the first line: # Bismillah (after a #! line), /* Bismillah */, @rem Bismillah; in a page before <html> (a page
    with no script of its own) or as the first line of its first script."""
    lines = text.splitlines()
    suffix = Path(relative).suffix
    if suffix in (".py", ".pyi", ".sh"):
        first = 1 if lines and lines[0].startswith("#!") else 0
        return len(lines) > first and lines[first] == "# Bismillah"
    if suffix in (".js", ".css"):
        return lines[:1] == ["/* Bismillah */"]
    if suffix == ".bat":
        return lines[:1] == ["@rem Bismillah"]
    head = text.split("<html", 1)[0]
    script = re.search(r"<script>\s*(?:\"use strict\";\s*)?(\S[^\n]*)", text)
    return "<!-- Bismillah -->" in head or (script is not None and script.group(1) == "/* Bismillah */")


def header_problems(relative, text, copy_years):
    """What the header of a code file misses ([]: nothing). copy_years: the years of a copy of OzdenUI for Python."""
    problems = []
    name = Path(relative).name
    is_copy = relative in COPIED_FILES
    if not has_bismillah_first(relative, text):
        problems.append("Bismillah is not on its first line")
    name_line = re.compile(PRODUCT if name == "__init__.py" else re.escape(name) + " - " + PRODUCT)
    lines = text.splitlines()
    place = next((index for index, line in enumerate(lines) if name_line.match(line.lstrip('"/*# '))), None)
    if place is None:
        problems.append(f'no "{name} - ozdenui-jupyter vX.Y (OzdenUI: basic.js for Jupyter)" line')
    else:
        says_copy = place + 1 < len(lines) and lines[place + 1].startswith("A copy of the same file of OzdenUI for Python")
        if says_copy != is_copy:
            problems.append("it is a copy and does not say it" if is_copy else "it says it is a copy")
    if not STARTED_DATE.search(text):
        problems.append('no "Started Date: Month YYYY"')
    if WEBPAGE not in text:
        problems.append(f'no "{WEBPAGE}"')
    copyright_line = COPYRIGHT.search(text)
    years = copy_years if is_copy else OWN_YEARS
    if copyright_line is None:
        problems.append("no copyright line")
    elif copyright_line.group(1) != years:
        problems.append(f"the years {copyright_line.group(1)}, not {years}")
    problems += [f'no "{line}"' for line in LICENSE_LINES if line not in text]
    return problems


def test_every_code_file_has_the_house_header():
    years = years_of_the_license()
    files = [relative for relative in project_files(CODE_SUFFIXES) if not relative.startswith("examples/")]
    assert len(files) > 20, files  # WHY: a walk that finds nothing passes every file
    assert set(COPIED_FILES) <= set(files)
    problems = []
    for relative in files:
        found = header_problems(relative, (SOURCE_FOLDER / relative).read_text(encoding="utf-8"), years)
        problems += [f"{relative}: {problem}" for problem in found]
    assert problems == [], "\n".join(problems)


def first_code(path):
    """The code an example starts with: the first code cell of a notebook, or a program."""
    if path.suffix != ".ipynb":
        return path.read_text(encoding="utf-8")
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    code = [cell for cell in cells if cell.get("cell_type") == "code"]
    source = code[0]["source"] if code else ""
    return "".join(source) if isinstance(source, list) else source


@pytest.mark.parametrize("relative", [relative for relative in project_files((".ipynb", ".py")) if relative.startswith("examples/")])
def test_an_example_has_only_bismillah(relative):
    path = SOURCE_FOLDER / relative
    assert first_code(path).splitlines()[:1] == ["# Bismillah"]
    text = path.read_text(encoding="utf-8")
    assert not COPYRIGHT.search(text) and "SPDX-License-Identifier" not in text, "an example is copied into other notebooks"


def test_the_license_and_the_notice_go_with_the_package():
    years = years_of_the_license()
    assert years == "2020-2026"  # WHY not 2026: they carry basic.js
    notice = (SOURCE_FOLDER / "NOTICE").read_text(encoding="utf-8")
    assert COPYRIGHT.search(notice).group(1) == years
    assert '"NOTICE"' in (SOURCE_FOLDER / "pyproject.toml").read_text(encoding="utf-8")  # license-files: in the wheel
    manifest = SOURCE_FOLDER / "MANIFEST.in"
    if manifest.exists():
        assert "NOTICE" in manifest.read_text(encoding="utf-8")  # in the source package


def test_the_check_finds_a_missing_header():
    """WHY: a check that finds nothing must be able to find something."""
    good = ("# Bismillah\n\"\"\"tool.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)\nA tool.\n\n"
            "Started Date: November 2026\nWebpage: https://bug7a.github.io/ozdenui-jupyter/\n\n"
            "Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)\n"
            "Licensed under the Apache License, Version 2.0\nSPDX-License-Identifier: Apache-2.0\n\"\"\"\n")
    assert header_problems("checks/tool.py", good, "2020-2026") == []
    assert header_problems("checks/tool.py", "\"\"\"A tool.\"\"\"\n", "2020-2026") != []
    assert header_problems("checks/tool.py", good.replace("# Bismillah\n", "") + "# Bismillah\n", "2020-2026") == [
        "Bismillah is not on its first line"]
    assert header_problems("checks/tool.py", good.replace("2026 Bugra", "2020-2026 Bugra"), "2020-2026") == [
        "the years 2020-2026, not 2026"]
    assert header_problems("checks/tool.py", good.replace("ozdenui-jupyter/", "ozdenui-python/"), "2020-2026") == [
        f'no "{WEBPAGE}"']
    copy = good.replace("tool.py", "values.py").replace("A tool.", "A copy of the same file of OzdenUI for Python.")
    assert header_problems("ozdenui_jupyter/values.py", copy, "2020-2026") == ["the years 2026, not 2020-2026"]
    assert header_problems("checks/values.py", copy, "2020-2026") == ["it says it is a copy"]
    assert header_problems("ozdenui_jupyter/values.py", good.replace("tool.py", "values.py"), "2026") == [
        "it is a copy and does not say it"]
    assert has_bismillah_first("a.sh", "#!/bin/sh\n# Bismillah\n") and has_bismillah_first("a.bat", "@rem Bismillah\n")
    assert has_bismillah_first("a.html", "<!DOCTYPE html>\n<!-- Bismillah -->\n<html>")
    assert not has_bismillah_first("a.js", "\"use strict\";\n/* Bismillah */\n")
