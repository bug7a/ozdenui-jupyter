# Bismillah
"""ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter): an app in the output of a notebook cell, whose objects are
basic.js objects and components, written in Python.

    from ozdenui_jupyter import App, Label, SmartButton, VGroup

    def start(page):
        with VGroup(gap=16):
            count = Label(text="0", font_size=48)
            SmartButton(text="+1", on_click=lambda: count.set(text=str(int(count.text) + 1)))

    App(start, size=("100%", 300))

The same classes as OzdenUI for Python (pip install ozdenui), so a program of a window runs in a cell when only its
import changes.

AI assistants: read AGENTS.md next to this file before writing code with this package (how an app is made, the
layout, the events, the mistakes to avoid). python -m ozdenui_jupyter agents writes it into the folder of a project.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import os
import sys

from . import components as _components
from . import objects as _objects
from . import values as _values
from .app import (App, WindowClosed, after, call_soon, choose_folder, download, every, open_file, run_in_background,
                  save_file)
from .components import (Accordion, Canvas, ChatView, CheckBox, CodeEditor, ColorPicker, ContextMenu, CurrencyField, DataTable, DatePicker, Dialog, EmailField,
                         GraphBox, ImageView, ItemList, JsonEditor, JsonView, LoadingScreen, LogView, MarkdownView, MenuBar, NumberField, PasswordField, PhoneField,
                         ProgressBar, RadioButton, RangeSlider, ScrollArea, SearchInput, SelectBox, SidePanel, Slider, SliderField, SmartButton, SmartTable, SortableList,
                         Splitter, StatusBar, StepBar, Stepper, Tabs, TagInput, TextAreaField, TextField, TimePicker, Toast, Toggle, ToolBar,
                         Tooltip, TreeView, UrlField, WebView, picture_address)
from .files import FilePicker
from .objects import Box, Button, Component, GridGroup, HGroup, Icon, Input, Label, VGroup

__version__ = "0.1.0"
__all__ = [
    "App", "WindowClosed", "every", "after", "call_soon", "run_in_background", "open_file", "save_file", "choose_folder",
    "download",
    "Box", "VGroup", "HGroup", "GridGroup", "ScrollArea", "Label", "Button", "Input", "Icon", "Component",
    "SmartButton", "CheckBox", "Toggle", "RadioButton", "SelectBox", "TextAreaField", "SliderField", "ProgressBar",
    "ItemList", "SmartTable", "Tabs", "Dialog", "Toast",
    "LogView", "ImageView", "MenuBar", "ToolBar", "StatusBar", "Splitter", "CodeEditor", "picture_address",
    "TextField", "EmailField", "PasswordField", "NumberField", "UrlField", "PhoneField", "CurrencyField", "Slider", "SearchInput", "GraphBox", "TreeView", "ContextMenu",
    "Tooltip", "DatePicker", "TimePicker", "ColorPicker", "Stepper", "FilePicker", "Accordion", "MarkdownView", "JsonView",
    "RangeSlider", "StepBar", "Canvas", "SidePanel", "LoadingScreen", "TagInput", "DataTable", "JsonEditor", "SortableList", "WebView", "ChatView",
]


def _number_of_cell(file_name):
    """The number of the cell (In[3]) whose code has this file name, or None. WHY: the kernel gives every cell a file
    name of its own (/tmp/ipykernel_77/2093.py), which says nothing to the person."""
    shell = sys.modules.get("IPython") and sys.modules["IPython"].get_ipython()
    names = getattr(getattr(shell, "compile", None), "_filename_map", None) or {}
    return names.get(file_name)


def _source_line():
    """file:line of the code that made the call: the first frame outside this package; In[3]:5 in a cell."""
    frame = sys._getframe(1)
    while frame and os.path.dirname(os.path.abspath(frame.f_code.co_filename)) == _values.PACKAGE_DIR:
        frame = frame.f_back
    if frame is None:
        return ""
    cell = _number_of_cell(frame.f_code.co_filename)
    if cell is not None:
        return f"In[{cell}]:{frame.f_lineno}"
    return f"{os.path.basename(frame.f_code.co_filename)}:{frame.f_lineno}"


# WHY here and not in the copied files: objects.py, components.py and values.py are copies of OzdenUI for Python
#     (update_from_python.py) and stay as they are; only this package knows the cells of a notebook.
for _module in (_values, _objects, _components):
    _module.source_line = _source_line
_components.FilePicker = FilePicker
