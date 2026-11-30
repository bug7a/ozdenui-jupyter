# Bismillah
"""file_dialog.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The file dialog of an app: open_file(), save_file() and choose_folder() show the folders and the files of the computer
of the kernel in a card over the app, and return a path (or None) as the dialogs of a desktop do. It is made of the
objects of the package, so it takes the theme and the look of the app.
WHY a dialog of its own: the dialog of the browser gives the bytes of a file of the person, never a path of the
kernel (a FilePicker takes those); and a program of OzdenUI for Python that opens a file runs here as it is.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import fnmatch
import os
import re
import threading
import time

from . import _output
from . import app as _app

MAX_ENTRIES = 2000  # a folder with more is shown in part (the list of the page draws every row)
DOUBLE_CLICK_SECONDS = 0.45
CARD_WIDTH = 560
CARD_HEIGHT = 480
CARD_MARGIN = 16
COVER_Z_INDEX = 3900  # WHY under 4000: a Dialog (Replace the file?) opens over it
TITLES = {"open": "Open a file", "save": "Save a file", "folder": "Choose a folder"}
OK_TEXTS = {"open": "Open", "save": "Save", "folder": "Choose"}
_TYPE_PATTERNS = re.compile(r"\(([^)]*)\)")
_COLORS = {
    "light": {"cover": "rgba(0, 0, 0, 0.32)", "card": "#FFFFFF", "quiet": "#6B7280", "error": "#B42318"},
    "dark": {"cover": "rgba(0, 0, 0, 0.55)", "card": "#232322", "quiet": "#9CA3AF", "error": "#FF8A80"},
}


def patterns_of(file_type):
    """"Images (*.png;*.jpg)" -> ["*.png", "*.jpg"]; "*.csv" -> ["*.csv"]; a text without a pattern: every file."""
    match = _TYPE_PATTERNS.search(file_type)
    text = match.group(1) if match else file_type
    patterns = [part.strip() for part in re.split(r"[;,\s]+", text) if part.strip()]
    return [pattern for pattern in patterns if "*" in pattern or "?" in pattern] or ["*"]


def size_text(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return ""


def entries_of(folder, kind, patterns):
    """(folders, files, more): the visible entries of a folder, each sorted by name; files only when they pass the
    patterns (none for a folder dialog). more: how many were left out (MAX_ENTRIES)."""
    folders, files = [], []
    try:
        with os.scandir(folder) as found:
            for entry in found:
                if entry.name.startswith("."):
                    continue
                try:
                    is_folder = entry.is_dir()
                except OSError:
                    continue
                if is_folder:
                    folders.append(entry.name)
                elif kind != "folder" and any(fnmatch.fnmatch(entry.name.lower(), pattern.lower()) for pattern in patterns):
                    files.append(entry.name)
    except OSError:
        return [], [], 0
    folders.sort(key=str.lower)
    files.sort(key=str.lower)
    total = len(folders) + len(files)
    room = max(0, MAX_ENTRIES - len(folders))
    shown_folders = folders[:MAX_ENTRIES]
    shown_files = files[:room]
    return shown_folders, shown_files, total - len(shown_folders) - len(shown_files)


def short_path(path, limit=60):
    """The end of a long path: ".../reports/2026/november"."""
    if len(path) <= limit:
        return path
    return "…" + path[-(limit - 1):]


class FileDialog:
    """The card of open_file(), save_file() and choose_folder(). ask() makes it, waits for the answer and removes it."""

    def __init__(self, app, kind, file_types=(), directory="", multiple=False, file_name=""):
        self.app = app
        self.kind = kind
        self.file_types = [str(file_type) for file_type in file_types] or ["All files (*.*)"]
        self.patterns = patterns_of(self.file_types[0])
        self.multiple = bool(multiple) and kind == "open"
        self.file_name = file_name
        start = os.path.abspath(os.path.expanduser(directory or os.getcwd()))
        self.folder = start if os.path.isdir(start) else os.getcwd()
        self.answer = _app._Answer()
        self.chosen = []  # the names of the files chosen in the list
        self.last_click = (None, 0.0)
        self.colors = _COLORS["dark" if app.theme == "dark" else "light"]

    # *** VIEW:

    def build(self):
        from .components import ItemList, SelectBox, SmartButton, TextField
        from .objects import Box, HGroup, Label, VGroup

        page = self.app.page
        width = min(CARD_WIDTH, max(260, (page.width or CARD_WIDTH) - 2 * CARD_MARGIN))
        height = min(CARD_HEIGHT, max(240, (page.height or CARD_HEIGHT) - 2 * CARD_MARGIN))
        self.cover = Box(0, 0, "100%", "100%", color=self.colors["cover"], z_index=COVER_Z_INDEX)
        with self.cover:
            with VGroup(align="center"):
                with VGroup(width=width, height=height, color=self.colors["card"], round=12, padding=16, gap=10,
                            align="left top", css={"boxShadow": "0 12px 40px rgba(0, 0, 0, 0.25)"}):
                    Label(text=TITLES[self.kind], font_size=17, bold=True)
                    with HGroup(height=36, gap=8, align="left center"):
                        self.up_button = SmartButton(text="↑", width=44, on_click=self.go_up)
                        self.path_label = Label(text="", font_size=13, fill=True, text_color=self.colors["quiet"],
                                                css={"whiteSpace": "nowrap", "overflow": "hidden", "textOverflow": "ellipsis"})
                    self.list = ItemList(fill=True, items=[], selection="multiple" if self.multiple else "single",
                                         on_item_click=self.on_item_click, on_change=self.on_selection)
                    # WHY the dblclick of the box: the list tells one click of a double click
                    self.list.on("dblclick", self.on_double_click)
                    if self.kind == "save":
                        self.name_field = TextField(title_text="File name", value=self.file_name, width="100%",
                                                    on_enter=self.accept)
                    self.status = Label(text="", font_size=13, text_color=self.colors["error"], height=18)
                    with HGroup(height=44, gap=10, align="right center"):
                        if len(self.file_types) > 1:
                            self.type_box = SelectBox(options=self.file_types, value=self.file_types[0], width=220,
                                                      on_change=self.on_type_change)
                            Box(fill=True, height=1, color="transparent")
                        SmartButton(text="Cancel", on_click=self.cancel)
                        SmartButton(text=OK_TEXTS[self.kind], tone="cyan", on_click=self.accept)
        self.remove_key_listener = page.on("keydown", self.on_key)
        self.show_folder(self.folder)

    def show_folder(self, folder):
        self.folder = folder
        folders, files, more = entries_of(folder, self.kind, self.patterns)
        items = [{"key": "d:" + name, "text": name, "description": "Folder"} for name in folders]
        for name in files:
            try:
                description = size_text(os.path.getsize(os.path.join(folder, name)))
            except OSError:
                description = ""
            items.append({"key": "f:" + name, "text": name, "description": description})
        if more:
            items.append({"key": "more", "text": f"… {more} more", "description": "Not shown", "enabled": False})
        if not items:
            items.append({"key": "empty", "text": "Nothing here", "enabled": False})
        self.list.set_items(items)
        self.chosen = []
        self.path_label.text = short_path(folder)
        self.up_button.set(enabled=os.path.dirname(folder) != folder)
        self.status.text = ""

    # *** EVENTS:

    def on_item_click(self, _list, item, _index):
        key = (item or {}).get("key", "")
        self.last_click = (key, time.monotonic())
        if key.startswith("d:"):
            self.show_folder(os.path.join(self.folder, key[2:]))
            return
        if not key.startswith("f:"):
            return
        name = key[2:]
        if not self.multiple:
            self.chosen = [name]  # WHY here too: the list tells its new selection after the click
        if self.kind == "save":
            self.name_field.text = name

    def on_selection(self, _list, selected):
        self.chosen = [item["key"][2:] for item in selected or [] if str(item.get("key", "")).startswith("f:")]

    def on_double_click(self):
        """A double click on a file opens it (one file: the one clicked last)."""
        key, when = self.last_click
        is_recent = (time.monotonic() - when) < DOUBLE_CLICK_SECONDS * 2
        if self.kind == "open" and not self.multiple and is_recent and key and key.startswith("f:"):
            self.answer.give(os.path.join(self.folder, key[2:]))

    def on_type_change(self, select_box):
        self.patterns = patterns_of(select_box.value)
        self.show_folder(self.folder)

    def on_key(self, _page, event):
        if event.get("key") == "Escape":
            self.cancel()

    def go_up(self):
        parent = os.path.dirname(self.folder)
        if parent != self.folder:
            self.show_folder(parent)

    def cancel(self):
        self.answer.give(None)

    def accept(self):
        if self.kind == "folder":
            self.answer.give(self.folder)
            return
        if self.kind == "save":
            self.accept_name()
            return
        names = list(self.chosen)
        if not names:
            self.status.text = "Choose a file first."
            return
        paths = [os.path.join(self.folder, name) for name in names]
        self.answer.give(paths if self.multiple else paths[0])

    def accept_name(self):
        from .components import Dialog

        name = self.name_field.text.strip()
        if not name or name in (".", "..") or "/" in name or (os.sep != "/" and os.sep in name):
            self.status.text = "Write a file name (only a name, no folder)."
            return
        path = os.path.join(self.folder, name)
        if os.path.isdir(path):
            self.show_folder(path)
            return
        if os.path.exists(path) and not Dialog.confirm(f"{name} is there already. Replace it?", title="Replace the file?",
                                                       confirm_text="Replace", danger=True):
            return
        self.answer.give(path)


def ask(app, kind, file_types=(), directory="", multiple=False, file_name=""):
    """Shows the dialog and waits for its answer: a path, a list of paths (multiple=True), or None. The app keeps working
    meanwhile. In start(), an event, a timer or a job of the app (a cell can not wait for the page: see app.py)."""
    is_app_thread = threading.get_ident() == app._app_thread_id
    if not is_app_thread and _output.app_of_thread() is not app:
        raise RuntimeError(f"ozdenui: {'open_file' if kind == 'open' else kind + '_file' if kind == 'save' else 'choose_folder'}() "
                           "works in start(), an event, a timer or a job of the app, not in a cell")
    if app._is_closed:
        raise _app.WindowClosed()
    dialog = FileDialog(app, kind, file_types, directory, multiple, file_name)
    containers = app._containers()
    outer_containers = list(containers)
    containers.clear()  # WHY: the card goes on the page, also when the code calls it inside a "with" block
    try:
        dialog.build()
    finally:
        containers.extend(outer_containers)
    try:
        return app._wait_for_answer(dialog.cover._id, dialog.answer)
    finally:
        dialog.remove_key_listener()
        if not app._is_closed:
            dialog.cover.remove()
