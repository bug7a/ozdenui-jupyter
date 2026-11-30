# Bismillah
"""long_cell.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/long_cell.ipynb: the loop of the second cell is run again and the app is read while the cell
still runs (it must show the steps one by one), then the third cell must end at once while its job moves the bar.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import time

LOOP_CELL = 2  # 0 is the Markdown cell, 1 the app
JOB_CELL = 3
LOOP_SECONDS = 15
MIN_STEPS_SEEN = 5  # at least this many steps read on the page while the loop ran (it has 30, 0.1 s each)
MAX_JOB_CELL_SECONDS = 2.5  # the job takes 3 s: a cell that waited for it would take longer
READ_EVERY_SECONDS = 0.15


def start_cell(notebook, index):
    """Runs a cell without waiting for it. WHY: run_cell() waits for the Promise of the command, so the page could be
    read only after the cell had ended."""
    notebook.page.evaluate("""(index) => {
        const lab = window.jupyterapp || window.jupyterlab;
        lab.shell.currentWidget.content.activeCellIndex = index;
        lab.commands.execute('notebook:run-cell');
    }""", index)


def kernel_is_busy(notebook):
    return notebook.page.evaluate("""() => {
        const session = (window.jupyterapp || window.jupyterlab).shell.currentWidget.sessionContext.session;
        return !!(session && session.kernel && session.kernel.status === 'busy');
    }""")


def note_of(app):
    """The line under the bar."""
    for line in app.text().splitlines():
        if line.startswith(("Step ", "Done ", "Run ")):
            return line.strip()
    return ""


def steps_seen_while_the_loop_runs(notebook, app):
    seen = set()
    end = time.monotonic() + LOOP_SECONDS
    while time.monotonic() < end:
        is_busy = kernel_is_busy(notebook)
        note = note_of(app)
        if is_busy and note.endswith("the cell is still running."):
            seen.add(note)
        if seen and not is_busy:
            break
        time.sleep(READ_EVERY_SECONDS)
    return seen


def play(notebook):
    app = notebook.app()
    # WHY first: Run All ran the loop and started the job; the job ends a moment after the cells
    app.wait_text("Done in the background.", seconds=20)

    start_cell(notebook, LOOP_CELL)
    seen = steps_seen_while_the_loop_runs(notebook, app)
    if len(seen) < MIN_STEPS_SEEN:
        raise AssertionError(f"while the loop ran, the app showed only {sorted(seen)}")
    notebook.wait_idle()
    app.wait_text("Done in the cell: the app showed every step while it ran.")

    started = time.monotonic()
    notebook.run_cell(JOB_CELL)
    cell_seconds = time.monotonic() - started
    if cell_seconds > MAX_JOB_CELL_SECONDS:
        raise AssertionError(f"the cell of run_in_background() took {cell_seconds:.1f} s")
    app.wait_text("in the background, the cell has ended.")
    app.wait_text("Done in the background.", seconds=10)
