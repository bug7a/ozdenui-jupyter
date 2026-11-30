# Bismillah
"""files.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/files.ipynb: data/notes.txt opened in the file dialog of the app, changed and saved as a copy
(the file on the disk is read back), the folder of the dialogs chosen, Escape, and the text downloaded by the browser.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

from pathlib import Path

COPY_NAME = "notes-copy.txt"
ADDED_LINE = "- Written by the play."
DOWNLOAD_SECONDS = 15
TOAST_SECONDS = 15


def field_with_value(app, value):
    """The text field of the page that holds this value (the name field of the save dialog)."""
    fields = app.frame.locator("input")
    for index in range(fields.count()):
        if fields.nth(index).input_value() == value:
            return fields.nth(index)
    raise AssertionError(f"no field holds {value!r}")


def play(notebook):
    app = notebook.app()
    data = Path(notebook.jupyter.root) / "data"
    notes = (data / "notes.txt").read_text(encoding="utf-8")

    app.click_text("Open…")
    app.wait_text("Open a file")
    app.click_text("data")
    app.wait_text("notes.txt")
    app.click_text("notes.txt")
    app.click_text("Open")
    app.wait_no_text("Open a file")
    app.wait_text("File: ./data/notes.txt")
    app.wait_text("Water the plants on Monday.")

    changed = notes.rstrip("\n") + "\n" + ADDED_LINE + "\n"
    app.frame.locator("textarea").first.fill(changed)
    app.click_text("Save as…")
    app.wait_text("Save a file")
    field_with_value(app, "notes.txt").fill(COPY_NAME)
    app.click_text("Save", nth=1)  # WHY 1: the first "Save" is the button of the app, under the dialog
    app.wait_no_text("Save a file")
    app.wait_text(f"File: ./data/{COPY_NAME}")
    saved = (data / COPY_NAME).read_text(encoding="utf-8")
    if saved != changed:
        raise AssertionError(f"the saved copy holds {saved!r}")
    app.wait_no_text(f"Saved {COPY_NAME}.", seconds=TOAST_SECONDS)  # WHY: the toast is over the end of the bar

    app.click_text("Folder…")
    app.wait_text("Choose a folder")
    app.click_text("data")
    app.click_text("Choose")
    app.wait_text("The dialogs open in ./data")
    app.click_text("Open…")
    app.wait_text(COPY_NAME)
    app.press("Escape")
    app.wait_no_text("Open a file")

    with notebook.page.expect_download(timeout=DOWNLOAD_SECONDS * 1000) as download:
        app.click_text("Download")
    downloaded = Path(download.value.path()).read_text(encoding="utf-8")
    if download.value.suggested_filename != COPY_NAME or downloaded != changed:
        raise AssertionError(f"the download is {download.value.suggested_filename}: {downloaded!r}")
