# Bismillah
"""test_files.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The files of a notebook, without a browser: download() (a path, bytes, a text), the parts of an upload written into
their copy on the kernel, a FilePicker whose files get the paths of their copies (driven by the messages of a fake
page), and the file dialog of the app (file_dialog.py: its helpers, and open / save / folder answered by the events of
its buttons and its list, as a person would press them).
Usage: .venv/bin/python -m pytest tests/test_files.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import base64
import pathlib
import threading

import pytest

from ozdenui_jupyter import Box, FilePicker, choose_folder, download, open_file, run_in_background, save_file
from ozdenui_jupyter import file_dialog, files

from fake_link import WAIT_SECONDS, object_ref, settle, started_app, wait_until


def encoded(data):
    return base64.b64encode(data).decode("ascii")


def decoded(message):
    return base64.b64decode(message["data"])


@pytest.fixture
def upload_folder(tmp_path, monkeypatch):
    """The copies of the uploads go into a folder of the test (not the one of the kernel, removed at its end)."""
    folder = tmp_path / "uploads"
    folder.mkdir()
    monkeypatch.setattr(files, "_upload_folders", [str(folder)])
    return folder


# *** DOWNLOAD

def test_download_message_takes_a_path_bytes_or_a_text(tmp_path):
    report = tmp_path / "report.csv"
    report.write_bytes(b"a,b\n1,2\n")
    for given in (str(report), report):
        message = files.download_message(given)
        assert (message["name"], message["type"], decoded(message)) == ("report.csv", "text/csv", b"a,b\n1,2\n")
    message = files.download_message(b"\x00\x01")
    assert (message["name"], message["type"], decoded(message)) == ("download", "application/octet-stream", b"\x00\x01")
    message = files.download_message(bytearray(b"xy"), "data.json")
    assert (message["name"], message["type"], decoded(message)) == ("data.json", "application/json", b"xy")
    message = files.download_message("çay, şeker")
    assert (message["name"], message["type"]) == ("download.txt", "text/plain")
    assert decoded(message).decode("utf-8") == "çay, şeker"
    message = files.download_message("not/a/file/that/is/there.csv", "notes.md", media_type="text/markdown")
    assert (message["name"], message["type"], decoded(message)) == ("notes.md", "text/markdown", b"not/a/file/that/is/there.csv")
    with pytest.raises(TypeError, match=r"download\(int\): a path, bytes or a text"):
        files.download_message(42)


def test_download_posts_the_file_for_the_browser():
    app, link = started_app()
    app.download("x = 1\n", "program.py")
    message = link.wait_for("download")
    assert (message["name"], decoded(message)) == ("program.py", b"x = 1\n")
    assert message["type"] in ("text/x-python", "text/plain", "application/x-python-code")


# *** THE PARTS OF AN UPLOAD

def part(answer, name, data, file=0, files_count=1, part_number=0, parts=1, size=None, last_modified=7):
    size = len(data) if size is None else size
    return {"t": "upload", "answer": answer, "key": f"{name}|{size}|{last_modified}", "name": name, "size": size,
            "type": "", "lastModified": last_modified, "file": file, "files": files_count, "part": part_number,
            "parts": parts, "data": encoded(data)}


def test_the_parts_of_two_files_are_written_into_their_copies_and_the_answer_gets_the_paths(upload_folder):
    app, link = started_app()
    answers = []
    app._register_callback("upload-1", lambda paths: answers.append((paths, threading.get_ident())), None)
    big = bytes(range(256)) * 10
    link.send(**part("upload-1", "big.bin", big[:1000], files_count=2, parts=2, size=len(big)))
    link.send(**part("upload-1", "big.bin", big[1000:], files_count=2, part_number=1, parts=2, size=len(big)))
    settle(app)
    assert answers == []  # one file of two has come
    link.send(**part("upload-1", "big.bin", b"second", file=1, files_count=2, last_modified=8))
    wait_until(lambda: answers, "the answer of the upload")
    paths, thread = answers[0]
    assert thread == app._app_thread_id
    first, second = paths[f"big.bin|{len(big)}|7"], paths["big.bin|6|8"]
    assert pathlib.Path(first).read_bytes() == big
    assert pathlib.Path(second).read_bytes() == b"second"
    assert first == str(upload_folder / "big.bin")
    assert second == str(upload_folder / "1" / "big.bin")  # the same name: a folder of its own, the name kept
    assert app._uploads == {}


def test_an_upload_with_no_new_file_answers_at_once_and_a_broken_part_is_told(upload_folder, capsys):
    app, link = started_app()
    answers = []
    app._register_callback("upload-2", answers.append, None)
    link.send(t="upload", answer="upload-2", files=0, error="the file could not be read")
    wait_until(lambda: answers, "the answer of an empty upload")
    assert answers == [{}]
    broken = part("upload-3", "x.txt", b"x")
    broken["data"] = "abc"  # no padding: not base64
    files.take_upload_part(app, broken)
    printed = capsys.readouterr().err
    assert "a file could not come from the page: the file could not be read" in printed
    assert "a part of 'x.txt' came broken" in printed
    files.take_upload_part(app, {"t": "upload"})  # no answer: nothing to do


def test_a_file_name_of_the_page_can_not_leave_the_folder(upload_folder):
    path = files._free_path(str(upload_folder), "../../etc/passwd")
    assert path == str(upload_folder / "passwd")
    assert files._free_path(str(upload_folder), "C:\\Users\\me\\a.txt") == str(upload_folder / "a.txt")
    assert files._free_path(str(upload_folder), "") == str(upload_folder / "file")


# *** A FILE PICKER

def test_a_file_picker_gets_the_paths_of_the_copies_and_skips_the_files_it_has(upload_folder):
    seen = []
    made = {}

    def start(page):
        made["picker"] = FilePicker(multiple=True, on_change=lambda picker: seen.append(picker.files))

    app, link = started_app(start)
    picker = made["picker"]
    change_id = link.callback_id(picker, "onChange")
    first = {"name": "a.csv", "size": 3, "lastModified": 111, "sizeText": "3 B", "type": "text/csv", "extension": "csv"}
    mark = link.count()
    link.callback(change_id, object_ref(picker), state={"files": [first]})
    upload = link.wait_for_command("upload", after=mark)
    assert (upload["id"], upload["skip"]) == (picker._id, [])
    assert seen == []  # on_change waits for the bytes
    link.send(**part(upload["answer"], "a.csv", b"abc", last_modified=111))
    wait_until(lambda: seen, "on_change")
    [file] = seen[0]
    assert (file["name"], file["size"], file["size_text"], file["type"]) == ("a.csv", 3, "3 B", "text/csv")
    assert pathlib.Path(file["path"]).read_bytes() == b"abc"
    assert picker.paths == [file["path"]]
    second = dict(first, name="b.csv", size=2, lastModified=222)
    mark = link.count()
    link.callback(change_id, object_ref(picker), state={"files": [first, second]})
    again = link.wait_for_command("upload", after=mark)
    assert again["skip"] == ["a.csv|3|111"] and again["answer"] != upload["answer"]
    assert upload["answer"] not in app._callbacks  # one answer for each change
    link.send(**part(again["answer"], "b.csv", b"bb", last_modified=222))
    wait_until(lambda: len(seen) == 2, "on_change again")
    assert [pathlib.Path(path).read_bytes() for path in picker.paths] == [b"abc", b"bb"]


def test_a_file_picker_of_a_notebook_opens_the_dialog_of_the_browser():
    made = {}
    app, link = started_app(lambda page: made.setdefault("picker", FilePicker(accept=".csv")))
    command = link.created(made["picker"])
    assert "onOpenDialog" not in command["props"]  # WHY: the dialog of the browser gives the bytes, not a path
    mark = link.count()
    made["picker"].open()
    call = link.wait_for_command("call", after=mark)
    assert (call["id"], call["method"]) == (made["picker"]._id, "open")


# *** THE HELPERS OF THE FILE DIALOG

def test_patterns_of_reads_the_patterns_of_a_file_type():
    assert file_dialog.patterns_of("Images (*.png;*.jpg)") == ["*.png", "*.jpg"]
    assert file_dialog.patterns_of("Tables (*.csv, *.tsv)") == ["*.csv", "*.tsv"]
    assert file_dialog.patterns_of("*.csv") == ["*.csv"]
    assert file_dialog.patterns_of("data_??.txt") == ["data_??.txt"]
    assert file_dialog.patterns_of("All files") == ["*"]
    assert file_dialog.patterns_of("Text (txt)") == ["*"]


def test_size_text_writes_a_size_for_a_person():
    assert file_dialog.size_text(0) == "0 B"
    assert file_dialog.size_text(1023) == "1023 B"
    assert file_dialog.size_text(1024) == "1.0 KB"
    assert file_dialog.size_text(1536) == "1.5 KB"
    assert file_dialog.size_text(5 * 1024 ** 2) == "5.0 MB"
    assert file_dialog.size_text(3 * 1024 ** 3) == "3.0 GB"
    assert file_dialog.size_text(5000 * 1024 ** 3) == "5000.0 GB"


def make_folder(root):
    (root / "Beta").mkdir()
    (root / "alpha").mkdir()
    (root / ".hidden-folder").mkdir()
    for name in ("x.CSV", "z.csv", "y.txt", ".hidden.csv"):
        (root / name).write_text("1")
    return root


def test_entries_of_gives_the_visible_folders_and_the_files_that_pass(tmp_path):
    folder = make_folder(tmp_path)
    assert file_dialog.entries_of(str(folder), "open", ["*.csv"]) == (["alpha", "Beta"], ["x.CSV", "z.csv"], 0)
    assert file_dialog.entries_of(str(folder), "save", ["*"]) == (["alpha", "Beta"], ["x.CSV", "y.txt", "z.csv"], 0)
    assert file_dialog.entries_of(str(folder), "folder", ["*"]) == (["alpha", "Beta"], [], 0)
    assert file_dialog.entries_of(str(folder / "no such folder"), "open", ["*"]) == ([], [], 0)


def test_entries_of_shows_a_big_folder_in_part(tmp_path, monkeypatch):
    folder = make_folder(tmp_path)
    monkeypatch.setattr(file_dialog, "MAX_ENTRIES", 3)
    assert file_dialog.entries_of(str(folder), "save", ["*"]) == (["alpha", "Beta"], ["x.CSV"], 2)
    monkeypatch.setattr(file_dialog, "MAX_ENTRIES", 1)
    assert file_dialog.entries_of(str(folder), "save", ["*"]) == (["alpha"], [], 4)


def test_short_path_keeps_the_end_of_a_long_path():
    assert file_dialog.short_path("/home/me/data") == "/home/me/data"
    long_path = "/home/me/" + "reports/" * 10 + "november"
    short = file_dialog.short_path(long_path)
    assert len(short) == 60 and short.startswith("…") and long_path.endswith(short[1:])
    assert file_dialog.short_path(long_path, limit=20) == "…" + long_path[-19:]


# *** THE FILE DIALOG IN AN APP

class DialogOnThePage:
    """The card of a file dialog as the page shows it: its list and its buttons, found in the commands of the app."""

    def __init__(self, link, after):
        self.link = link
        self.cover = link.wait_for_command("create", lambda command: command.get("props", {}).get("zIndex") == file_dialog.COVER_Z_INDEX, after=after)
        self.list = link.wait_for_command("create", lambda command: command["type"] == "ItemList", after=after)
        self.buttons = {command["props"]["labelText"]: command for command in link.commands(after)
                        if command["op"] == "create" and command["type"] == "SmartButton"}
        self.after = after

    def items(self):
        """The items of the list now (its last setItems)."""
        calls = [command for command in self.link.commands(self.after)
                 if command["op"] == "call" and command["id"] == self.list["id"] and command["method"] == "setItems"]
        return [item["key"] for item in calls[-1]["args"][0]]

    def press(self, text):
        callback_id = self.buttons[text]["props"]["onClick"]["__bpCallback"]
        self.link.callback(callback_id, {"__bpObject": self.buttons[text]["id"]})

    def click_item(self, key):
        callback_id = self.list["props"]["onItemClick"]["__bpCallback"]
        self.link.callback(callback_id, {"__bpObject": self.list["id"]}, {"key": key, "text": key[2:]}, 0)

    def select(self, keys):
        callback_id = self.list["props"]["onChange"]["__bpCallback"]
        self.link.callback(callback_id, {"__bpObject": self.list["id"]}, [{"key": key} for key in keys])

    def is_removed(self):
        return any(command["op"] == "remove" and command["id"] == self.cover["id"] for command in self.link.commands(self.after))


def app_with_a_button(task):
    """An app with a box whose click runs task() and keeps what it returns: (app, link, click(), answers)."""
    answers = []
    made = {}

    def start(page):
        made["box"] = Box(0, 0, 10, 10, on_click=lambda: answers.append(task()))

    app, link = started_app(start)
    return app, link, lambda: link.event(made["box"]._id, "click"), answers


def test_open_file_shows_the_files_of_the_kernel_and_returns_the_chosen_path(tmp_path):
    folder = make_folder(tmp_path)
    app, link, click, answers = app_with_a_button(lambda: open_file(["CSV (*.csv)", "All files (*.*)"], directory=str(folder)))
    mark = link.count()
    click()
    dialog = DialogOnThePage(link, mark)
    assert dialog.items() == ["d:alpha", "d:Beta", "f:x.CSV", "f:z.csv"]
    assert {"Open", "Cancel", "↑"} <= set(dialog.buttons)
    dialog.press("Open")  # nothing chosen yet: the dialog says so and waits
    wait_until(lambda: any(command["op"] == "set" and command["props"].get("plainText") == "Choose a file first."
                           for command in link.commands(mark)), "the line under the list")
    dialog.click_item("f:z.csv")
    dialog.press("Open")
    wait_until(lambda: answers, "the answer of the dialog")
    assert answers == [str(folder / "z.csv")]
    wait_until(dialog.is_removed, "the card to go")


def test_a_double_click_opens_a_file_and_a_folder_is_entered(tmp_path):
    folder = make_folder(tmp_path)
    (folder / "alpha" / "inside.txt").write_text("in")
    app, link, click, answers = app_with_a_button(lambda: open_file(directory=str(folder)))
    mark = link.count()
    click()
    dialog = DialogOnThePage(link, mark)
    dialog.click_item("d:alpha")
    wait_until(lambda: dialog.items() == ["f:inside.txt"], "the files of the folder")
    dialog.click_item("f:inside.txt")
    link.event(dialog.list["id"], "dblclick")
    wait_until(lambda: answers, "the answer of the double click")
    assert answers == [str(folder / "alpha" / "inside.txt")]


def test_open_file_with_multiple_gives_a_list_and_cancel_and_escape_give_none(tmp_path):
    folder = make_folder(tmp_path)
    app, link, click, answers = app_with_a_button(lambda: open_file(directory=str(folder), multiple=True))
    mark = link.count()
    click()
    dialog = DialogOnThePage(link, mark)
    dialog.select(["f:x.CSV", "d:alpha", "f:y.txt"])
    dialog.press("Open")
    wait_until(lambda: answers, "the answer of the dialog")
    assert answers == [[str(folder / "x.CSV"), str(folder / "y.txt")]]
    mark = link.count()
    click()
    DialogOnThePage(link, mark).press("Cancel")
    wait_until(lambda: len(answers) == 2, "the answer of Cancel")
    mark = link.count()
    click()
    DialogOnThePage(link, mark)
    link.event("page", "keydown", {"key": "Escape"})
    wait_until(lambda: len(answers) == 3, "the answer of Escape")
    assert answers[1:] == [None, None]


def test_save_file_and_choose_folder_return_a_path(tmp_path):
    folder = make_folder(tmp_path)
    app, link, click, answers = app_with_a_button(lambda: save_file("out.csv", directory=str(folder)))
    mark = link.count()
    click()
    dialog = DialogOnThePage(link, mark)
    field = link.wait_for_command("create", lambda command: command["type"] == "TextField", after=mark)
    assert field["props"]["value"] == "out.csv"
    dialog.press("Save")
    wait_until(lambda: answers, "the answer of the save dialog")
    assert answers == [str(folder / "out.csv")]

    app, link, click, answers = app_with_a_button(lambda: choose_folder(str(folder / "Beta")))
    mark = link.count()
    click()
    dialog = DialogOnThePage(link, mark)
    assert dialog.items() == ["empty"]  # no file in a folder dialog
    dialog.press("Choose")
    wait_until(lambda: answers, "the answer of the folder dialog")
    assert answers == [str(folder / "Beta")]


def test_a_job_of_the_app_may_wait_for_a_file_dialog(tmp_path):
    folder = make_folder(tmp_path)
    answers = []
    app, link = started_app()
    mark = link.count()
    job = app.run_in_background(lambda: answers.append(choose_folder(str(folder))))
    dialog = DialogOnThePage(link, mark)
    dialog.press("Choose")
    job.join(WAIT_SECONDS)
    assert answers == [str(folder)]


def test_the_file_dialogs_in_a_cell_raise_a_clear_error():
    started_app()
    with pytest.raises(RuntimeError, match=r"open_file\(\) works in start\(\), an event"):
        open_file()
    with pytest.raises(RuntimeError, match=r"save_file\(\) works in start\(\)"):
        save_file("x.txt")
    with pytest.raises(RuntimeError, match=r"choose_folder\(\) works in start\(\)"):
        choose_folder()


def test_download_from_a_handler_and_from_a_job():
    sent = []
    app, link = started_app(lambda page: run_in_background(lambda: sent.append(download(b"from a job", "job.bin"))))
    wait_until(lambda: sent, "the job")
    message = link.wait_for("download")
    assert (message["name"], decoded(message)) == ("job.bin", b"from a job")
