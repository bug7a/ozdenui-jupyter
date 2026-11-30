# Bismillah
"""test_bridge.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The page of an app in Node (tests/bridge_harness.js: bridge.js and page.js with a small fake of basic.js, of the
document and of the view): the "script" commands run in their place between the commands of the bridge, the errors of
every part come in one answer, the questions of Python (read, ask, evaluate) get their answers, and a FilePicker sends
the bytes of its new files in parts, which files.py writes back into the same file. Skipped on a computer without node.
WHY: page.js runs only in the frame of a notebook; the checks in a real JupyterLab take minutes, these take a second.
Usage: .venv/bin/python -m pytest tests/test_bridge.py

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import base64
import json
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from ozdenui_jupyter import _look, files

TESTS_FOLDER = Path(__file__).resolve().parent
WEB_FOLDER = TESTS_FOLDER.parent / "ozdenui_jupyter" / "web"
HARNESS_FILE = TESTS_FOLDER / "bridge_harness.js"
NODE = shutil.which("node")
PAGE_SECONDS = 30
PART_BYTES = 512 * 1024  # UPLOAD_PART_BYTES of page.js
# Waits in the page until the uploads of page.js (async) have come: as many as asked, or a time is over
WAIT_FOR_UPLOADS = """
    const until = Date.now() + 5000;
    while (uploads.length < COUNT && Date.now() < until) await new Promise(function (done) { setTimeout(done, 5); });
"""

pytestmark = pytest.mark.skipif(NODE is None, reason="node is not on this computer")


def run_page(code):
    """What code (the body of an async JavaScript function) returns on a page with bridge.js and page.js, as JSON."""
    finished = subprocess.run([NODE, str(HARNESS_FILE), str(WEB_FOLDER / "bridge.js"), str(WEB_FOLDER / "page.js")],
                              input=code, capture_output=True, text=True, encoding="utf-8", timeout=PAGE_SECONDS)
    assert finished.returncode == 0, finished.stderr
    return json.loads(finished.stdout)


def create(object_id, kind="Box", props=None):
    """A create command of Python, as a JavaScript value."""
    return json.dumps({"op": "create", "id": object_id, "type": kind, "args": [], "props": props or {}, "parent": "page",
                       "state": None, "src": f"In[1]:{object_id[1:]}"})


def script(file, code):
    return json.dumps({"op": "script", "file": file, "code": code})


def wait_for_uploads(count):
    return WAIT_FOR_UPLOADS.replace("COUNT", str(count))


# *** APPLY

def test_the_scripts_run_in_their_place_between_the_commands_of_the_bridge():
    seen = run_page(f"""
        const answer = __ozdenuiPage.apply([
            {create("o1")},
            {script("comp/later.js", "made.push('script'); const Later = function (props) { return Thing(props); };")},
            {create("o2", "Later")},
            {{ op: "set", id: "o1", props: {{ color: "red" }}, src: "In[1]:4" }},
            {script("comp/after.js", "made.push('after: ' + __bp.objectOf('o2').type + ' ' + __bp.objectOf('o1').given.color);")},
        ]);
        return {{ answer: answer, made: made }};
    """)
    assert seen["made"] == ["Box", "script", "Thing", "after: Thing red"]
    assert seen["answer"]["errors"] == [] and seen["answer"]["removed"] == []


def test_a_component_comes_only_after_its_script_and_the_errors_of_every_part_are_in_one_answer():
    answer = run_page(f"""
        return __ozdenuiPage.apply([
            {create("o1", "Later")},
            {script("comp/later.js", "const Later = function (props) { return Thing(props); };")},
            {create("o2")},
            {{ op: "set", id: "o9", props: {{}}, src: "In[1]:3" }},
            {{ op: "upload", id: "o8", answer: "upload-1", skip: [] }},
            {{ op: "remove", id: "o2", src: "In[1]:5" }},
        ]);
    """)
    errors = [(error["op"], error["id"], error["src"], error["message"]) for error in answer["errors"]]
    assert errors == [
        ("create", "o1", "In[1]:1", 'Later is not loaded (App(components=["Later"]) loads it)'),
        ("set", "o9", "In[1]:3", "There is no object o9 (removed?)"),
        ("upload", "o8", "", "There is no object o8 (removed?)"),
    ]
    assert answer["removed"] == ["o2"]
    assert answer["lastEvent"] == 0 and answer["ms"] >= 0


def test_a_broken_script_is_told_to_python_and_the_commands_after_it_run():
    seen = run_page(f"""
        window.start();  // the page is ready: its messages go to Python
        const answer = __ozdenuiPage.apply([
            {script("comp/broken.js", "throw new Error('broken file');")},
            {create("o1")},
        ]);
        return {{ answer: answer, made: made, emitted: emitted }};
    """)
    assert seen["made"] == ["Box"] and seen["answer"]["errors"] == []
    messages = [data for _number, target, name, data in seen["emitted"] if (target, name) == ("page", "__message")]
    assert messages and messages[0]["kind"] == "error" and "broken file" in messages[0]["text"]


def test_the_page_tells_python_it_is_ready_and_takes_its_ground_from_the_name_of_the_frame():
    seen = run_page("""
        window.name = "ozdenui-page-color:#1C1C1B";
        window.start();
        return { ready: readyCalls, color: page.color };
    """)
    assert seen["ready"] == [["26.11.10", 800, 600, False]]
    assert seen["color"] == "#1C1C1B"
    assert _look.app_module_early_prefix() == "ozdenui-page-color:"


# *** THE QUESTIONS OF PYTHON

def test_read_ask_and_evaluate_answer_the_questions_of_python():
    answers = run_page(f"""
        __ozdenuiPage.apply([{create("o1", "Thing")}]);
        const thing = __bp.objectOf("o1");
        thing.width = 120;
        thing.double = function (value) {{ return value * 2; }};
        thing.self = function () {{ return thing; }};
        const ask = function (message) {{ return __ozdenuiPage.request(message); }};
        return [
            await ask({{ kind: "read", id: "o1", key: "width" }}),
            await ask({{ kind: "ask", id: "o1", method: "double", args: [21] }}),
            await ask({{ kind: "ask", id: "o1", method: "self" }}),
            await ask({{ kind: "evaluate", script: "1 + 1" }}),
            await ask({{ kind: "evaluate", script: "Promise.resolve({{ total: [1, 2] }})" }}),
            await ask({{ kind: "evaluate", script: "(function () {{ const loop = {{}}; loop.self = loop; return loop; }})()" }}),
            await ask({{ kind: "evaluate", script: "undefined" }}),
            await ask({{ kind: "evaluate", script: "throw new Error('no')" }}),
            await ask({{ kind: "evaluate", script: "Promise.reject(new Error('later no'))" }}),
            await ask({{ kind: "read", id: "o9", key: "width" }}),
            await ask({{ kind: "ask", id: "o1", method: "nope", args: [] }}),
            await ask({{ kind: "guess" }}),
        ];
    """)
    assert answers == [
        {"value": 120},
        {"value": 42},
        {"value": {"__bpObject": "o1"}},
        {"value": 2},
        {"value": {"total": [1, 2]}},
        {"value": None},  # a value that holds itself has no JSON
        {"value": None},
        {"error": "no"},
        {"error": "later no"},
        {"error": "There is no object o9 (removed?)"},
        {"error": "There is no method nope"},
        {"error": "no such question: guess"},
    ]


# *** UPLOAD: the files of a FilePicker

PICKER_FILES = """
    const big = new Uint8Array(PART_BYTES + 5);
    for (let index = 0; index < big.length; index++) big[index] = index % 251;
    __ozdenuiPage.apply([{create}]);
    const picker = __bp.objectOf("o1");
    picker.getFiles = function () {
        return [
            { name: "big.bin", size: big.length, lastModified: 11, file: new Blob([big]) },
            { name: "old.txt", size: 3, lastModified: 22, file: new Blob(["old"]) },
            { name: "on-the-kernel.txt", size: 4, lastModified: 33, path: "/data/on-the-kernel.txt" },
            { name: "hello.txt", size: 5, lastModified: 44, file: new Blob(["hello"], { type: "text/plain" }) },
        ];
    };
"""


def test_a_file_picker_sends_the_bytes_of_its_new_files_in_parts():
    setup = PICKER_FILES.replace("PART_BYTES", str(PART_BYTES)).replace("{create}", create("o1", "Thing"))
    parts = run_page(setup + """
        const answer = __ozdenuiPage.apply([{ op: "upload", id: "o1", answer: "upload-7", skip: ["old.txt|3|22"] }]);
    """ + wait_for_uploads(3) + """
        await new Promise(function (done) { setTimeout(done, 20); });  // nothing more comes
        return { answer: answer, uploads: uploads };
    """)
    assert parts["answer"]["errors"] == []
    uploads = parts["uploads"]
    heads = [(part["name"], part["file"], part["files"], part["part"], part["parts"], part["key"]) for part in uploads]
    big_key = f"big.bin|{PART_BYTES + 5}|11"
    assert heads == [("big.bin", 0, 2, 0, 2, big_key), ("big.bin", 0, 2, 1, 2, big_key), ("hello.txt", 1, 2, 0, 1, "hello.txt|5|44")]
    assert [len(base64.b64decode(part["data"])) for part in uploads] == [PART_BYTES, 5, 5]
    assert uploads[2]["type"] == "text/plain" and uploads[0]["answer"] == "upload-7"


def test_the_parts_of_the_page_make_the_same_files_on_the_kernel(tmp_path, monkeypatch):
    setup = PICKER_FILES.replace("PART_BYTES", str(PART_BYTES)).replace("{create}", create("o1", "Thing"))
    uploads = run_page(setup + """
        __ozdenuiPage.apply([{ op: "upload", id: "o1", answer: "upload-8", skip: [] }]);
    """ + wait_for_uploads(4) + """
        return uploads;
    """)
    monkeypatch.setattr(files, "_upload_folders", [str(tmp_path)])
    answers = []
    app = SimpleNamespace(_uploads={}, call_soon=lambda task: task(),
                          _run_callback=lambda answer, data: answers.append((answer, data["args"][0])))
    for part in uploads:
        files.take_upload_part(app, dict(part, t="upload", view="v1", page=1))
    [(answer, paths)] = answers
    assert answer == "upload-8"
    big = bytes(index % 251 for index in range(PART_BYTES + 5))
    assert Path(paths[f"big.bin|{PART_BYTES + 5}|11"]).read_bytes() == big
    assert Path(paths["old.txt|3|22"]).read_bytes() == b"old"
    assert Path(paths["hello.txt|5|44"]).read_bytes() == b"hello"
    assert len(paths) == 3  # the file that is on the kernel already does not come


def test_an_upload_with_nothing_new_or_a_file_that_can_not_be_read_answers_at_once():
    uploads = run_page(f"""
        __ozdenuiPage.apply([{create("o1", "Thing")}, {create("o2", "Thing")}, {create("o3", "Thing")}]);
        __bp.objectOf("o2").getFiles = function () {{ return []; }};
        const unreadable = Object.create(Blob.prototype);  // a Blob of nothing: reading its size fails
        __bp.objectOf("o3").getFiles = function () {{ return [{{ name: "x", size: 1, lastModified: 1, file: unreadable }}]; }};
        __ozdenuiPage.apply([
            {{ op: "upload", id: "o1", answer: "upload-1", skip: [] }},
            {{ op: "upload", id: "o2", answer: "upload-2", skip: [] }},
            {{ op: "upload", id: "o3", answer: "upload-3", skip: [] }},
        ]);
    """ + wait_for_uploads(3) + """
        return uploads;
    """)
    by_answer = {part["answer"]: part for part in uploads}
    assert by_answer["upload-1"] == {"answer": "upload-1", "files": 0}  # a picker without getFiles()
    assert by_answer["upload-2"] == {"answer": "upload-2", "files": 0}
    assert by_answer["upload-3"]["files"] == 0 and by_answer["upload-3"]["error"]
