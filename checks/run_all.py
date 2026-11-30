# Bismillah
"""run_all.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Runs every example notebook (examples/*.ipynb) in a real JupyterLab with a hidden Chrome: all its cells, then every
app must draw, print no error line under it, and play its own play (checks/plays/<name>.py: play(notebook), the
steps a person would do). A picture of the last app of each notebook goes into pictures/ (light, and dark with --dark).
The notebooks are copied into a folder of the run first (WHY: JupyterLab saves a notebook it ran by itself, with its
outputs, and the examples must stay clean).
Usage:
    .venv/bin/python checks/run_all.py                 every example, light: a few minutes
    .venv/bin/python checks/run_all.py counter todo    some of them
    .venv/bin/python checks/run_all.py --dark          in JupyterLab Dark (the apps take theme="auto")
    .venv/bin/python checks/run_all.py --kind notebook in Notebook 7
CHECK_BROWSER=chromium takes the Chromium of Playwright (the CI).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import argparse
import importlib.util
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jupyter import Jupyter  # noqa: E402

PROJECT = Path(__file__).resolve().parent.parent
EXAMPLES = PROJECT / "examples"
PLAYS = Path(__file__).resolve().parent / "plays"
PICTURES = PROJECT / "pictures"


def play_of(name):
    """The play(notebook) of an example, or None (it is only drawn and its lines read)."""
    path = PLAYS / f"{name}.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"play_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.play


def check_notebook(jupyter, name, theme):
    """None when the notebook passed, else what went wrong."""
    notebook = jupyter.open(f"{name}.ipynb")
    try:
        started = time.monotonic()
        notebook.run_all()
        drawn = time.monotonic() - started
        plates = [text for text in notebook.plate_texts() if "another output" not in text]
        if plates:
            return f"a plate instead of the app: {plates}"
        play = play_of(name)
        if play is not None:
            play(notebook)
        time.sleep(0.5)
        errors = [view_error for view_error in (notebook.app(number).error_lines() for number in range(len(notebook.views())))
                  if view_error.strip()]
        if errors:
            return "error lines under an app:\n" + "\n".join(errors)[-1500:]
        if notebook.page_errors():
            return f"errors of the page: {notebook.page_errors()[:3]}"
        PICTURES.mkdir(exist_ok=True)
        notebook.picture(PICTURES / f"{name}{'-dark' if theme == 'dark' else ''}.png")
        print(f"  {name}: drawn in {drawn:.1f} s")
        return None
    finally:
        notebook.close()


def main(words):
    parser = argparse.ArgumentParser(description="Every example notebook in a real JupyterLab.")
    parser.add_argument("names", nargs="*", help="the examples (default: all)")
    parser.add_argument("--dark", action="store_true", help="JupyterLab Dark")
    parser.add_argument("--kind", choices=("lab", "notebook"), default="lab")
    arguments = parser.parse_args(words)
    names = arguments.names or sorted(path.stem for path in EXAMPLES.glob("*.ipynb"))
    root = Path(tempfile.mkdtemp(prefix="ozdenui-run-all-"))
    for path in EXAMPLES.iterdir():
        if path.is_file():
            shutil.copy(path, root / path.name)
        elif path.is_dir() and not path.name.startswith("."):
            shutil.copytree(path, root / path.name)
    theme = "dark" if arguments.dark else "light"
    failed = []
    with Jupyter(root, kind=arguments.kind, theme=theme) as jupyter:
        for name in names:
            try:
                problem = check_notebook(jupyter, name, theme)
            except Exception:
                problem = traceback.format_exc(limit=3)
            if problem:
                failed.append(name)
                print(f"FAIL {name}: {problem}")
            else:
                print(f"PASS {name}")
    shutil.rmtree(root, ignore_errors=True)
    print(f"\n{len(names) - len(failed)} / {len(names)} passed ({arguments.kind}, {theme})"
          + (f"; failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
