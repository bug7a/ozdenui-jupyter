/* Bismillah */

/*

samples.js - the site of OzdenUI for Jupyter

The Python code of the page (shown, not run).
NOTE: SAMPLES.counter is the cell of examples/counter.ipynb of the package (its picture is images/counter.webp: change
them together). SAMPLES.others and SAMPLES.own are run by tools/make_images.py as they are written here (it reads them
from this file: images/gauge.webp, images/card.webp), so keep each line a text in single quotes.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const SAMPLES = {};

SAMPLES.counter = [
    'from ozdenui_jupyter import App, HGroup, Label, SmartButton, VGroup',
    '',
    'GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}',
    '',
    '',
    'def start(page):',
    '    page.color = GROUND[page.app.theme]',
    '    with VGroup(gap=16):',
    '        count = Label(text="0", font_size=64, bold=True)',
    '        with HGroup(hug=True, gap=12):',
    '            SmartButton(text="−", on_click=lambda: change(count, -1))',
    '            SmartButton(text="+", tone="cyan", on_click=lambda: change(count, +1))',
    '',
    '',
    'def change(count, step):',
    '    count.text = str(int(count.text) + step)',
    '',
    '',
    'App(start, title="Counter", size=(400, 320))',
].join("\n");

SAMPLES.dialogs = [
    'from ozdenui_jupyter import Dialog, Toast',
    '',
    '',
    'def replace_file():          # a function of the app: a click, a timer',
    '    if Dialog.confirm("The old copy will be replaced.",',
    '                      title="Replace it?", confirm_text="Replace"):',
    '        write_the_new_copy()',
    '        Toast.success("Replaced.")',
    '',
    '',
    'def new_folder():',
    '    # the text, or None when it is cancelled',
    '    name = Dialog.prompt("A name for the folder:", value="Photos")',
    '',
    '',
    'def close_report():',
    '    # the text of the pressed button',
    '    choice = Dialog.ask("Save the changes?",',
    '                        buttons=["Save", "Don\'t save", "Cancel"])',
].join("\n");

SAMPLES.others = [
    'from ozdenui_jupyter import App, Component',
    '',
    '',
    'def start(page):',
    '    Component("Gauge", 20, 20, 180, 180,',
    '              value=72, sub_text="Disk")',
    '',
    '',
    'App(start, title="Disk", size=(220, 220))',
].join("\n");

SAMPLES.own = [
    'from ozdenui_jupyter import App, HGroup, Label, SmartButton, VGroup',
    '',
    'PAGE_COLOR = {"light": "#F4F5F7", "dark": "#1C1C1B"}',
    'CARD_COLOR = {"light": "white", "dark": "#2A2A29"}',
    '',
    '',
    'class Card:',
    '    """A card: a title, a text and a button."""',
    '',
    '    def __init__(self, title, text, color, on_open=None):',
    '        self.on_open = on_open',
    '        with VGroup(width=220, height="auto", align="left top", padding=16,',
    '                    gap=8, color=color, round=12) as self.box:',
    '            self.title = Label(text=title, font_size=18, bold=True)',
    '            Label(text=text, opacity=0.7)',
    '            SmartButton(text="Open", on_click=self.open)',
    '',
    '    def open(self):',
    '        if self.on_open:',
    '            self.on_open(self)',
    '',
    '    def set_title(self, title):',
    '        self.title.text = title',
    '',
    '',
    'def start(page):',
    '    theme = page.app.theme',
    '    page.color = PAGE_COLOR[theme]',
    '    with HGroup(gap=16, padding=24, wrap=True):',
    '        for name in ["Sales", "Stock", "Orders"]:',
    '            Card(name, "Updated today.", CARD_COLOR[theme],',
    '                 on_open=lambda card: card.set_title("Opened"))',
    '',
    '',
    'App(start, title="Cards", size=("100%", 220))',
].join("\n");

// The two computers: the files of the person come to the kernel, the files of the kernel go to the person
SAMPLES.files = [
    'import pandas as pd',
    'from ozdenui_jupyter import App, FilePicker, SmartButton, VGroup, download, open_file',
    '',
    'tables = []',
    '',
    '',
    'def start(page):',
    '    with VGroup(gap=12, padding=16, align="left top"):',
    '        FilePicker(accept=".csv", on_change=take_upload)',
    '        SmartButton(text="A file of the kernel", on_click=take_kernel_file)',
    '        SmartButton(text="Download", tone="cyan", on_click=give_back)',
    '',
    '',
    'def take_upload(picker):',
    '    # a copy on the computer of the kernel',
    '    tables.append(pd.read_csv(picker.files[0]["path"]))',
    '',
    '',
    'def take_kernel_file():',
    '    # the files of the kernel, in a dialog of the app',
    '    path = open_file(file_types=("CSV (*.csv)",))',
    '    if path:',
    '        tables.append(pd.read_csv(path))',
    '',
    '',
    'def give_back():',
    '    # the browser saves it on the computer of the person',
    '    download(tables[-1].to_csv(index=False), "table.csv")',
    '',
    '',
    'App(start, title="Files", size=("100%", 300))',
].join("\n");

// One line for each component of the COMPONENTS section (the same order as the texts)
SAMPLES.componentLines = {
    SmartButton: 'SmartButton(text="Save", on_click=save)',
    TextField: 'TextField(title_text="Name", on_enter=fn)\nif email.check(): send()',
    TextAreaField: 'TextAreaField(title_text="Note")',
    "UrlField, PhoneField": 'UrlField(text="github.com")\nPhoneField(text=number)\nCurrencyField(value=1234.5)',
    SearchInput: 'SearchInput(on_change=find)',
    CheckBox: 'CheckBox(text="Remember me", checked=True)',
    Toggle: 'Toggle(value=True, on_change=fn)',
    RadioButton: 'RadioButton(group="size", value="M")',
    SelectBox: 'SelectBox(options=["Apple", "Pear"])',
    "Slider, RangeSlider": 'Slider(value=5, min_value=0, max_value=10)\nRangeSlider(low=2, high=8, max_value=10)\nSliderField(text="Size", value=5)',
    Stepper: 'Stepper(value=2, min_value=0, max_value=10)',
    DatePicker: 'DatePicker(on_change=fn)\nTimePicker(value="19:30")\nColorPicker(value="#3871E0")',
    FilePicker: 'FilePicker(accept=".csv", on_change=fn)\npd.read_csv(picker.files[0]["path"])',
    "ProgressBar, StepBar": 'bar.value = 40\nStepBar(steps=STEPS, step=1)',
    ItemList: 'ItemList(items=["Apple", "Pear"])\nItemList(items=PHOTOS, layout="grid", style_name="gallery")',
    SortableList: 'SortableList(items=["Sales", "Stock"], on_change=fn)\nlst.items',
    SmartTable: 'SmartTable(columns=COLUMNS,\n  rows=df.to_dict("records"))',
    TreeView: 'TreeView(items=NODES, on_select=fn)',
    Tabs: 'with tabs.panel("General"): ...',
    Accordion: 'with acc.section("More"): ...',
    GridGroup: 'with GridGroup(columns=3, gap=8): ...',
    GraphBox: 'GraphBox(type="bar", values=df["sales"],\n  format_value="{:,} TL")',
    LogView: 'log.capture_print()\nlog.error("It failed")',
    ImageView: 'view.set_image(figure)',
    Canvas: 'canvas.circle(100, 80, 30, fill="orange", draggable=True)',
    "MarkdownView, JsonView": 'view = MarkdownView(text="# A report")\nview.append_text("The next words")\nJsonView(value=answer)',
    JsonEditor: 'JsonEditor(value=rows, on_change=fn)\nJsonEditor.open(value=prefs, on_apply=fn)',
    ChatView: 'key = chat.add_message()\nchat.append_text(key, piece)',
    WebView: 'WebView(html=fig.to_html())\nWebView(url=address)',
    "MenuBar, ToolBar": 'MenuBar(menus=[{"text": "File", "items": ITEMS}])\nToolBar(items=[{"icon": "save", "on_click": save}])',
    "StatusBar, Splitter": 'bar.set_message("Saved", "success", 3000)\nwith split.first: ...',
    CodeEditor: 'CodeEditor(language="python", value=text)',
    "ContextMenu, Tooltip": 'ContextMenu(target=tree, items=ITEMS)\nTooltip(target=button, text="Saves it")',
    "Dialog, Toast": 'if Dialog.confirm("Delete it?"):\n    Toast.success("Deleted.")',
};

SAMPLES.dark = [
    'from ozdenui_jupyter import App',
    '',
    '',
    'def start(page):',
    '    ...  # the same objects',
    '',
    '',
    'App(start)                  # theme="auto": the theme of the notebook',
    'App(start, theme="dark")    # always dark',
].join("\n");

SAMPLES.installPypi = 'pip install ozdenui-jupyter';

// The first step on PyPI: a terminal, or a cell of Colab
SAMPLES.installPypiSteps = [
    'pip install ozdenui-jupyter',
    '',
    '# or in a cell of Colab',
    '!pip install ozdenui-jupyter',
].join("\n");

SAMPLES.installSource = [
    'python3 -m venv .venv',
    'source .venv/bin/activate',
    'pip install --upgrade pip',
    'pip install path/to/ozdenui-jupyter jupyterlab',
    'jupyter lab',
].join("\n");

SAMPLES.hello = [
    'from ozdenui_jupyter import App, Label, VGroup',
    '',
    'view = {}',
    '',
    '',
    'def start(page):',
    '    with VGroup():',
    '        view["hello"] = Label(text="Hello, notebook!", font_size=32)',
    '',
    '',
    'App(start, title="Hello", size=("100%", 200))',
].join("\n");

// A later cell: the app goes on after its cell
SAMPLES.later = 'view["hello"].text = "Hello again!"';

SAMPLES.agents = [
    '# the rules of OzdenUI for your assistant, into AGENTS.md',
    'python -m ozdenui_jupyter agents',
    '',
    '# a picture of the app of a notebook, without Jupyter',
    'python -m ozdenui_jupyter look report.ipynb',
].join("\n");
