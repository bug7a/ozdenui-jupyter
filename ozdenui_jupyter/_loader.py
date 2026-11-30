# Bismillah
"""_loader.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The files of the page of an app: what a new page gets at once (basic.js, its style with the fonts in it, the bridge,
page.js) and the file of a component with the files it needs, when a command needs it for the first time.
WHY a component only when it is needed: the components of the classes are 2 MB; an app uses a few of them, and every
file goes through the connection of the kernel (far away in a notebook on a server).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import base64
import hashlib
import re
from functools import lru_cache
from pathlib import Path

WEB_FOLDER = Path(__file__).resolve().parent / "web"
BOOT_SCRIPTS = ("basic/basic.min.js", "basic/scroll-bar.min.js", "bridge.js", "page.js")
BOOT_FILES = frozenset(BOOT_SCRIPTS)
# WHY its own line: minimal-accent.js is not in the list of the loader (components.js); the page of the window loads it
#     after every component, and here it comes before the first one that takes an accent.
ACCENT_FILE = "comp/minimal-accent.js"
# WHY: addPackages() gives these their accent by functions of their own (addButtonLooks...), not by its list
ACCENT_EXTRAS = frozenset(("SmartButton", "Toast", "Tooltip"))
_FONT_TYPES = {".ttf": "font/ttf", ".woff2": "font/woff2", ".woff": "font/woff", ".otf": "font/otf"}
_CSS_ADDRESS = re.compile(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)")
_ENTRY = re.compile(r'^\s+(\w+): \["([^"]+)", \[([^\]]*)\]\]', re.M)


def _data_address(path):
    media_type = _FONT_TYPES.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{media_type};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


@lru_cache(maxsize=None)
def boot_files():
    """{"key", "css", "scripts": [{"name", "code"}]}: the style of basic.js with its fonts as data: addresses (WHY: the
    frame of a page has no folder of its own to load them from) and the scripts every page runs first. key changes when
    any of them changes (a view keeps the files of a key and does not ask for them again)."""
    css_folder = WEB_FOLDER / "basic"
    css = (css_folder / "basic.min.css").read_text(encoding="utf-8")
    css = _CSS_ADDRESS.sub(lambda match: f"url({_data_address(css_folder / match.group(1))})", css)
    scripts = [{"name": name, "code": script_of(name)} for name in BOOT_SCRIPTS]
    digest = hashlib.sha1(css.encode("utf-8"))
    for script in scripts:
        digest.update(script["code"].encode("utf-8"))
    return {"key": digest.hexdigest()[:16], "css": css, "scripts": scripts}


@lru_cache(maxsize=None)
def script_of(file):
    """The text of a file of the page (a path inside web/)."""
    return (WEB_FOLDER / file).read_text(encoding="utf-8")


@lru_cache(maxsize=None)
def component_entries():
    """The name of a component -> (its file, the components it needs), from the list of the loader (components.js)."""
    text = (WEB_FOLDER / "components.js").read_text(encoding="utf-8")
    entries = {}
    for name, file, needs in _ENTRY.findall(text):
        entries[name] = (file, tuple(need.strip().strip('"') for need in needs.split(",") if need.strip()))
    entries.setdefault("MinimalAccent", (ACCENT_FILE, ()))
    return entries


@lru_cache(maxsize=None)
def files_of(type_name):
    """The files a type needs on the page, in the order they load (the needed ones first); () for an object of basic.js
    itself and for a name the list does not know (the bridge tells that one: "X is not loaded")."""
    entries = component_entries()
    files = []
    seen = set()  # WHY: two components may need each other

    def add(name):
        if name in seen or name not in entries:
            return
        seen.add(name)
        file, needs = entries[name]
        for need in needs:
            add(need)
        if file not in files:
            files.append(file)

    add(type_name)
    return tuple(files)


@lru_cache(maxsize=None)
def components_of_file(file):
    """The names of the components a file makes (Ex: "comp/text-field.js" -> ("TextField",))."""
    return tuple(name for name, (entry_file, _needs) in component_entries().items() if entry_file == file)


@lru_cache(maxsize=None)
def accent_components():
    """The components MinimalAccent gives the packages of App(accent=...) to (MinimalAccent.COMPONENTS)."""
    text = script_of(ACCENT_FILE)
    block = re.search(r"MinimalAccent\.COMPONENTS\s*=\s*\[(.*?)\]", text, re.S)
    listed = frozenset(re.findall(r'"(\w+)"', block.group(1))) if block else frozenset()
    return listed | ACCENT_EXTRAS
