# Bismillah
"""write_notebook.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Writes a notebook from a list of cells: a text that starts with "## " or "# " is a Markdown cell, any other text is a
code cell. The notebooks of examples/ are made with it, so they all have the same kernel and no outputs.
Usage, from a script of yours:
    from write_notebook import write_notebook
    write_notebook("examples/counter.ipynb", ["# Counter\\nA number and two buttons.", "from ozdenui_jupyter import ..."])

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import json
from pathlib import Path

KERNEL = {"kernelspec": {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"},
          "language_info": {"name": "python"}}


def cell_of(text):
    text = text.strip("\n")
    lines = [line + "\n" for line in text.split("\n")]
    lines[-1] = lines[-1].rstrip("\n")
    if text.startswith("#") and not text.startswith(("#!", "# Bismillah")) and text.split(" ", 1)[0].strip("#") == "":
        return {"cell_type": "markdown", "metadata": {}, "source": lines}
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": lines}


def write_notebook(path, cells):
    """Writes the cells as a notebook (nbformat 4.5, with ids, no outputs)."""
    notebook = {"cells": [], "metadata": KERNEL, "nbformat": 4, "nbformat_minor": 5}
    for number, text in enumerate(cells, start=1):
        cell = cell_of(text)
        cell["id"] = f"{Path(path).stem.replace('_', '-')}-{number}"
        notebook["cells"].append(cell)
    Path(path).write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
