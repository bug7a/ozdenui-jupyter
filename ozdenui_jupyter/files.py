# Bismillah
"""files.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
Files in a notebook. There are two computers: the one of the person (the browser) and the one of the kernel (where
Python runs; in Colab or on a server it is far away). So:
- FilePicker: the files the person drops on it or chooses in the dialog of the browser come to the kernel with their
  bytes; each one is kept in a folder of the kernel, and file["path"] is that copy.
- open_file(), save_file(), choose_folder(): a dialog of the app that shows the files of the kernel (file_dialog.py).
- download(): a file of the kernel (or bytes, a text) goes to the browser, which saves it for the person.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import atexit
import base64
import binascii
import itertools
import mimetypes
import os
import shutil
import sys
import tempfile
import threading

from . import components as _components
from .components import TypedComponent
from .values import call_with_count, picture_address, positional_count

_upload_folders = []  # the folders of this kernel that hold the files of a FilePicker: removed at the end
_folder_lock = threading.Lock()
_upload_numbers = itertools.count(1)


def _remove_upload_folders():
    for folder in _upload_folders:
        shutil.rmtree(folder, ignore_errors=True)


atexit.register(_remove_upload_folders)


def _upload_folder():
    """A folder of its own for the files of this kernel (made once)."""
    with _folder_lock:
        if not _upload_folders:
            _upload_folders.append(tempfile.mkdtemp(prefix="ozdenui-files-"))
        return _upload_folders[0]


def _free_path(folder, name):
    """A path in the folder for a file of this name: name, then 1/name, 2/name... (WHY a folder and not "name (1)": the
    copy keeps the name the person gave it)."""
    safe_name = os.path.basename(name.replace("\\", "/")) or "file"
    path = os.path.join(folder, safe_name)
    number = 1
    while os.path.exists(path):
        path = os.path.join(folder, str(number), safe_name)
        number += 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


class _Upload:
    """The files of one change of a FilePicker on their way to the kernel."""

    def __init__(self, count):
        self.count = count
        self.done = 0
        self.paths = {}  # the key of a file -> its path
        self.open_files = {}  # the key of a file -> the file being written


def take_upload_part(app, message):
    """A part of a file of a FilePicker (page.js): it is written into its copy; the answer of the upload is called when
    every file has come. On the main thread: it only writes and puts the answer in the queue."""
    answer = message.get("answer")
    if not answer:
        return
    count = int(message.get("files", 0) or 0)
    upload = app._uploads.setdefault(answer, _Upload(count))
    if message.get("error"):
        print(f"ozdenui: a file could not come from the page: {message['error']}", file=sys.stderr)
    if count == 0:
        _finish_upload(app, answer, upload)
        return
    key = message.get("key")
    file = upload.open_files.get(key)
    if file is None:
        path = _free_path(_upload_folder(), str(message.get("name") or "file"))
        upload.paths[key] = path
        file = upload.open_files[key] = open(path, "wb")
    try:
        file.write(base64.b64decode(message.get("data") or ""))
    except (binascii.Error, ValueError):
        print(f"ozdenui: a part of {message.get('name')!r} came broken", file=sys.stderr)
    if int(message.get("part", 0)) + 1 >= int(message.get("parts", 1)):
        file.close()
        upload.open_files.pop(key, None)
        upload.done += 1
    if upload.done >= upload.count:
        _finish_upload(app, answer, upload)


def _finish_upload(app, answer, upload):
    app._uploads.pop(answer, None)
    data = {"args": [upload.paths], "state": None}
    app.call_soon(lambda: app._run_callback(answer, data))


class FilePicker(_components.FilePicker):
    """A place for files: a file dropped on it, or chosen in the dialog of the browser after a click:
    FilePicker(accept=".csv,.txt", multiple=True, on_change=fn). on_change(picker) runs when the files are here.
    picker.files: [{"name", "path", "size", "size_text", "type", "extension", "last_modified"}]: "path" is a copy of the
    file on the computer of the kernel (a folder of its own, removed when the kernel stops), so open(file["path"]) reads
    it. picker.paths: only the paths.
    accept: ".pdf,.txt", "image/*"; max_size (bytes), max_files: what does not pass goes to on_error(picker, errors).
    multiple=True adds to the list; without it a new file takes the place of the old one. directory=True: a click
    chooses a folder (its files come). picker.add_paths([...]): files that are already on the computer of the kernel.
    picker.remove_file(0), picker.clear(), picker.open() (the browser opens its dialog only right after a click).
    title_text, description_text: its texts. icon_file: a picture of yours in the place of its icon.
    style_name: "light" (default), "dark" (a dark page)."""

    def __init__(self, *position, on_change=None, **params):
        self._on_change = on_change
        self._copies = {}  # (name, size, lastModified) -> the path of its copy on the kernel
        params["on_change"] = self._on_page_change
        if params.get("icon_file"):
            params["icon_file"] = picture_address(params["icon_file"])
        # WHY not the __init__ of OzdenUI for Python: it opens the dialog of the system and listens to the drops of a
        #     window; here the dialog of the browser and its drops give the files, with their bytes.
        TypedComponent.__init__(self, *position, **params)

    def _real_path(self, file):
        path = file.get("path") or ""
        if os.path.isabs(path):
            return path
        return self._copies.get((file.get("name"), file.get("size"), file.get("lastModified")))

    def _on_page_change(self):
        """The list changed on the page: the bytes of its new files come first, then on_change runs."""
        skip = [_key_of(file) for file in self._values.get("files", []) if self._real_path(file)]
        answer_id = f"upload-{self._id}-{next(_upload_numbers)}"

        def on_files_here(paths):
            self._app._forget_callback(answer_id)  # WHY: one answer for each change; kept, they piled up
            self._take_copies(paths)

        self._app._register_callback(answer_id, on_files_here, self._id)
        self._app._send({"op": "upload", "id": self._id, "answer": answer_id, "skip": skip})

    def _take_copies(self, paths):
        for key, path in (paths or {}).items():
            name, size, last_modified = _parts_of_key(key)
            self._copies[(name, size, last_modified)] = path
        if self._on_change:
            call_with_count(self._on_change, positional_count(self._on_change), [self])

    def _open_dialog(self):
        """The dialog of the browser (page.js gives the bytes of what is chosen)."""
        return self.call("open")

    def open(self):
        """The dialog of the browser. NOTE: a browser opens it only right after a click of the person."""
        return self._open_dialog()


def _key_of(file):
    return f"{file.get('name')}|{file.get('size')}|{file.get('lastModified')}"


def _parts_of_key(key):
    name, size, last_modified = str(key).rsplit("|", 2)
    return name, _number_or_text(size), _number_or_text(last_modified)


def _number_or_text(text):
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


# *** DOWNLOAD: a file for the browser

def download_message(data, file_name="", media_type=""):
    """{"name", "type", "data"}: what the view needs to give the browser a file. data: a path (str or pathlib), bytes or
    a text (saved as UTF-8)."""
    if isinstance(data, (bytes, bytearray, memoryview)):
        content = bytes(data)
        name = file_name or "download"
    elif isinstance(data, os.PathLike) or (isinstance(data, str) and _looks_like_a_path(data)):
        path = os.fspath(data)
        with open(path, "rb") as file:
            content = file.read()
        name = file_name or os.path.basename(path)
    elif isinstance(data, str):
        content = data.encode("utf-8")
        name = file_name or "download.txt"
    else:
        raise TypeError(f"download({type(data).__name__}): a path, bytes or a text")
    kind = media_type or mimetypes.guess_type(name)[0] or "application/octet-stream"
    return {"name": name, "type": kind, "data": base64.b64encode(content).decode("ascii")}


def _looks_like_a_path(text):
    """A text that names a file that is there (else it is the text to save)."""
    return "\n" not in text and len(text) < 4096 and os.path.isfile(text)


# *** THE FILE DIALOGS of the app (the files of the kernel)

def open_file_dialog(app, file_types=(), directory="", multiple=False):
    from . import file_dialog

    return file_dialog.ask(app, "open", file_types=file_types, directory=directory, multiple=multiple)


def save_file_dialog(app, file_name="", file_types=(), directory=""):
    from . import file_dialog

    return file_dialog.ask(app, "save", file_types=file_types, directory=directory, file_name=file_name)


def choose_folder_dialog(app, directory=""):
    from . import file_dialog

    return file_dialog.ask(app, "folder", directory=directory)
