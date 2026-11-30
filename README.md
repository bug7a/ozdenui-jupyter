<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bug7a/ozdenui-jupyter/main/images/logo-dark.png">
    <img src="https://raw.githubusercontent.com/bug7a/ozdenui-jupyter/main/images/logo.png" width="380" alt="OzdenUI for Jupyter">
  </picture>
</p>

# OzdenUI for Jupyter

A real app in the output of a notebook cell, in plain Python, made of [basic.js](https://bug7a.github.io/basic.js/)
objects and components. Only Python: no JavaScript, no HTML, no widgets to wire together. Your code makes the objects,
and the app works under its cell: its clicks run your Python functions.

<p align="center">
  <img src="https://raw.githubusercontent.com/bug7a/ozdenui-jupyter/main/images/notebook.png" width="800"
       alt="A notebook in JupyterLab: a cell of Python code and, under it, the app the cell made">
</p>

It is made for JupyterLab, Jupyter Notebook 7, VS Code and Google Colab: [anywidget](https://anywidget.dev) shows the
app, with no extension to build. The classes are the ones of [OzdenUI for Python](https://github.com/bug7a/ozdenui-python),
whose apps are desktop windows: a program of a window runs in a cell when only its import changes.

## A first cell

```python
from ozdenui_jupyter import App, HGroup, Label, SmartButton, VGroup

def start(page):
    with VGroup(gap=16):
        count = Label(text="0", font_size=64, bold=True)
        with HGroup(hug=True, gap=12):
            SmartButton(text="−", on_click=lambda: change(count, -1))
            SmartButton(text="+", tone="cyan", on_click=lambda: change(count, +1))

def change(count, step):
    count.text = str(int(count.text) + step)

App(start, title="Counter", size=(400, 320))    # the last line of the cell shows the app
```

Run the cell: the app is under it. A click runs `change()` in the kernel, and the new number is on the page at once.

```
pip install ozdenui-jupyter
```

## Why OzdenUI for Jupyter

- **Only Python.** The app is made of Python objects: no HTML, CSS or JavaScript, no server of your own, no callbacks
  to link one widget to another.
- **A real app in a cell, not a row of controls.** Groups place their objects, so the shape of the code is the shape of
  the app. A tool bar, a table for very many rows, a dialog that returns its answer as `input()` does, timers, a job in
  the background. The app goes on after its cell has ended.
- **The components of basic.js.** 53 components of the [OzdenUI kit](https://bug7a.github.io/js-components/) have a
  Python class: buttons, fields, lists, tables, charts, a date picker, a chat, a JSON editor, a canvas. The app takes
  the theme of the notebook by itself, light or dark.
- **Made for data.** A pandas DataFrame goes into a table, a numpy array into a chart, a matplotlib figure into a
  picture. A later cell can change the app, and a long loop of a cell moves its progress bar while it runs.
- **The same code as a desktop window.** What you learn here makes the windows of OzdenUI for Python too, with the same
  classes and the same names.
- **Easy to learn, with an AI assistant too.** A handbook of ten short chapters in English and Turkish, twenty example
  notebooks. `python -m ozdenui_jupyter agents` teaches your assistant the package, and `python -m ozdenui_jupyter look`
  lets it see the app it made.
- **Small and offline.** One dependency, anywidget. The package carries basic.js and its components (about 4 MB), so
  the app needs no internet. Open source, Apache 2.0.

## Install

```
pip install ozdenui-jupyter
```

- **In a cell of the notebook:** `%pip install ozdenui-jupyter` installs it into the Python of its kernel.
- **In Google Colab:** `!pip install ozdenui-jupyter` in the first cell.
- Python 3.9 or newer. Nothing else is needed: anywidget comes with the package.
- **The Jupyter server in another environment than the kernel** (a kernel of a virtual environment, registered with
  `python -m ipykernel install`): the view of the app comes from anywidget in the environment of the server, so install
  it there too (`pip install anywidget`), then start JupyterLab again.

## How it works

- The page of an app is a basic.js page in a frame of its own, in the output of its cell (a view of anywidget). Each app
  has its own page, and the notebook around it stays as it was.
- Your code runs in the kernel. Every object is a small Python object that sends commands to the page; all the commands
  of a function (`start`, an event, a timer) go together, in one message. A click on the page comes back to the kernel
  as a message and runs your function there.
- The functions of the app (`start`, the events, the timers) run one at a time, on a thread of the app: no locks are
  needed, and a cell never waits for the app.
- The first app of a notebook brings basic.js, its style and its fonts to the browser (about 0.7 MB); the file of a
  component comes with the first command that needs it. Every file goes through the connection of the kernel, which may
  be far away (Colab, a server).
- What a function of the app prints, and its errors, go to the lines under the app ("Output of the app"), not into
  the cell that ran last. What a cell prints goes into the cell, as always.
- In JupyterLab on a Mac the counter above is drawn about a quarter of a second after its cell runs.

## Objects

| Python | basic.js |
|---|---|
| `Box`, `VGroup`, `HGroup`, `GridGroup`, `Label`, `Button`, `Input`, `Icon` | the same names |
| `Box(20, 20, 100, 100, color="red")` | `Box(20, 20, 100, 100, { color: "red" })` |
| `font_size=20` | `fontSize: 20` |
| `with VGroup(gap=10):` ... | `VGroup({ gap: 10 })` ... `endGroup()` |
| `label.text = "Hi"` or `label.set(text="Hi", bold=True)` | `label.text = "Hi"` |
| `on_click=fn` or `obj.on("click", fn)` | `obj.on("click", fn)` |
| `obj.remove()` | `obj.remove()` (the objects inside it too) |

- **Values:** a value you gave is read back without asking the page (`count.text`). A value of the page is asked with
  `obj.measure("width")`, in a function of the app. Every text is shown as it is written (a typed `<b>` stays `<b>`);
  HTML of your own goes in as `html="<b>3</b> new"`.
- **A misspelled name** (`Label(txet="Hi")`) is told under the app once, with its cell and its line:
  `ozdenui: In[3]:12: Label: "txet" is not a param of Label`. An editor (VS Code, PyCharm) offers the params of every
  class and marks such a name before the code runs (the stubs of the package, `ozdenui_jupyter/__init__.pyi`).
- **Events:** a handler takes what it needs: `fn()`, `fn(obj)` or `fn(obj, event)`; `event` is a dict (`key`, `x`,
  `y`, `shift`...). `obj.on_click = fn` replaces the handler; `obj.on("keydown", fn)` adds one more. In a loop, keep the
  value with a default: `on_click=lambda number=number: pick(number)`.
- **The page:** `page.color = "#F4F5F7"`, `page.width` and `page.height` (always current), `page.on("resize", fn)`,
  `page.on("keydown", fn)`. Inside the functions of the app the App is `page.app`.

## Layout

- **Groups place their objects.** `VGroup` puts them one under the other, `HGroup` side by side, `GridGroup(columns=3)`
  in columns and rows (`gap`, `padding`, `align="left top"`, `wrap=True`).
- **A group is 100% x 100% by default.** A group inside another one needs `hug=True` (as large as its objects), a
  height, or `fill=True` (the room the others leave: the height in a `VGroup`, the width in an `HGroup`).
- **`ScrollArea()`** takes the room that is left and scrolls what is in it. The app has a fixed height in the cell (480
  px by default, the grip under it changes it), so what is taller goes into a `ScrollArea`.
- **Outside a group** an object has a place of its own: `Box(left, top, width, height)`, for a game or a drawing.
- **Only a Box or a group holds other objects:** `with Label():` is an error.

A typical app: a bar of a fixed height, a part that scrolls, a line at the bottom.

```python
from ozdenui_jupyter import App, HGroup, Label, ScrollArea, SmartButton, TextField, Toast, VGroup

view = {}                                       # the objects the app changes later
notes = []                                      # the data of the app is plain Python

def start(page):
    with VGroup(gap=0):
        with HGroup(height=52, padding=[16, 0], gap=10, align="left center"):
            view["name"] = TextField(placeholder="A new note", width=260, on_enter=add_note)
            SmartButton(text="Add", tone="cyan", on_click=add_note)
        with ScrollArea(padding=16, gap=10, align="left top") as view["notes"]:
            for note in notes:                  # start() may run again: draw from the data
                Label(text=note, font_size=15)
        view["count"] = Label(text=f"Notes: {len(notes)}", font_size=13, height=28)

def add_note():
    typed = view["name"].text.strip()
    if not typed:
        Toast.warning("Write a note first.")
        return
    notes.append(typed)
    with view["notes"]:                         # objects made later go into a box the same way
        Label(text=typed, font_size=15)
    view["name"].text = ""
    view["count"].text = f"Notes: {len(notes)}"

App(start, title="Notes", size=("100%", 420))
```

## Components

Each is a class of `ozdenui_jupyter`. It takes its params by their names in snake_case and a Python function for a
callback; its state is read from Python (`field.text`, `select.value`, `box.checked`). A change made by the code does
not call its `on_change`: only the person's does.

<p align="center">
  <img src="https://raw.githubusercontent.com/bug7a/ozdenui-jupyter/main/images/gallery.png" width="800"
       alt="The app of examples/gallery.ipynb: the components of the kit in one app, under its cell">
</p>

| For | Classes |
|---|---|
| Buttons | `SmartButton(text=, tone="cyan" main / "orange" delete / "accent", on_click=)`; `button.waiting = True` |
| Fields | `TextField`, `EmailField`, `PasswordField`, `NumberField`, `CurrencyField`, `PhoneField`, `UrlField`, `TextAreaField`, `SearchInput`, `TagInput` (`title_text`, `placeholder`, `required=True` then `field.check()`) |
| Choices | `CheckBox(text=, checked=)`, `Toggle`, `RadioButton` (`RadioButton.value_of(group)`), `SelectBox(options=, value=)`, `Slider`, `SliderField`, `RangeSlider`, `Stepper`, `DatePicker`, `TimePicker`, `ColorPicker` |
| Lists and tables | `ItemList(items=)`, `SortableList`, `TreeView`, `SmartTable(columns=, rows=)` (very many rows), `DataTable` |
| Areas that hold objects | `ScrollArea`, `Tabs` (`with tabs.panel("Name"):`), `Accordion` (`with acc.section("Name"):`), `Splitter` (`split.first`, `split.second`), `SidePanel` (`panel.body`) |
| Bars | `MenuBar`, `ToolBar`, `StatusBar`, `ContextMenu` |
| Messages | `Dialog`, `Toast`, `Tooltip`, `LoadingScreen`, `ProgressBar`, `StepBar` |
| Views | `GraphBox` (charts), `LogView`, `ImageView`, `MarkdownView`, `JsonView`, `JsonEditor`, `CodeEditor`, `Canvas`, `ChatView`, `WebView`, `FilePicker` |

`help(ozdenui_jupyter.SelectBox)` in a cell gives every param, callback and method of a class.
[The README of OzdenUI for Python](https://github.com/bug7a/ozdenui-python#components) shows each component with an
example; the classes and their names are the same here.

**Data.** A DataFrame goes into a table, a column into a chart:

```python
import pandas as pd
from ozdenui_jupyter import App, GraphBox, HGroup, SmartTable

sales = pd.DataFrame({"city": ["Izmir", "Ankara", "Bursa"], "orders": [120, 85, 64]})

def start(page):
    with HGroup(gap=16, padding=16):
        SmartTable(columns=[{"key": name, "title": name.title()} for name in sales.columns],
                   rows=sales.to_dict("records"), width=300, height="100%")
        GraphBox(type="bar", labels=list(sales["city"]), values=sales["orders"], fill=True, height="100%")

App(start, size=("100%", 360))
```

<p align="center">
  <img src="https://raw.githubusercontent.com/bug7a/ozdenui-jupyter/main/images/dataframe.png" width="800"
       alt="The app of examples/dataframe.ipynb: a pandas DataFrame in a SmartTable, with a filter and a chosen row">
</p>

- A column of a table formats its numbers with `number_format` (`{"style": "currency", "currency": "USD"}`) and
  sorts by the number; other values are shown as text. A row may carry keys that are not columns
  (`"id": 7`); `table.selected_row` and `on_select(table, row)` give them back.
- numpy arrays and pandas Series go into `GraphBox(values=...)` as they are.
- A picture (`Icon(picture=)`, `ImageView`) takes a path, bytes, a Pillow image or a matplotlib figure:
  `view.set_image(figure)` draws a new plot in its place. Make the figure with `matplotlib.figure.Figure()`, or
  `plt.close(figure)` after it, or the notebook shows it too.
- A component of the kit without a class of its own (about 40 more are in the package): `Component("Gauge", value=72)`.

## Dialogs and files

Each dialog returns its answer, as `input()` does:

```python
from ozdenui_jupyter import Dialog, Toast

def delete_row():                               # a function of the app: an event, start(), a timer
    if Dialog.confirm("The row will be deleted.", title="Delete it?", confirm_text="Delete", danger=True):
        ...
    name = Dialog.prompt("A name for the copy:", value="Sales")        # the text, or None
    choice = Dialog.ask("Save the changes?", buttons=["Save", "Don't save", "Cancel"])
    Dialog.alert("Done.")
    Toast.success("Saved.")     # also Toast.error / warning / info: a toast never waits
```

A dialog waits only in a function of the app. In a cell it gives a clear error: its answer comes back through the
kernel, and the kernel is busy with the cell.

**Two computers.** The browser of the person and the kernel may be two computers (Colab, a server), so a notebook
has two kinds of files:

- `FilePicker(accept=".csv", on_change=fn)`: the files the person drops on it or chooses come to the kernel with their
  bytes. `picker.files[0]["path"]` is a copy on the computer of the kernel (removed when the kernel stops), so
  `pd.read_csv(path)` and `open(path)` read it.
- `open_file()`, `save_file()`, `choose_folder()` show the files **of the kernel** in a dialog of the app and return a
  real path or `None`, as the dialogs of a desktop do (in the functions of the app).
- `download(data, "report.csv")` gives a file to the browser, which saves it for the person: a path, bytes or a text
  (`df.to_csv(index=False)`).

## Looks

```python
App(start, theme="auto")             # the default: the theme of the notebook; also "light" or "dark"
page.app.theme                       # "light" or "dark": for the colors of your own objects
page.app.set_theme("dark")           # the app again in another theme: its page is made again, start() runs again
App(start, style="minimal", accent="#2A78D6")   # small and made of lines, in one color of yours
SmartButton(text="Send", tone="accent")         # the main action in that color
App(start, language="tr")            # the language of the page: the capitals of Turkish (İ)
```

- Every component takes its dark look by itself, the dialogs and the toasts too. Your own colors go by the theme:
  `TEXT = {"light": "#5A6270", "dark": "#9AA3B5"}[page.app.theme]`. Keep them as names at the top of the cell.
- One component: `style_name="..."` (its looks are named in its docstring), or `style={"box": {"color": "#FFF"}}`.

## Cells

- **The last line of the cell shows the app:** `App(...)`, or `app = App(...)` then `app`. `App(...).run()` and
  `app.show()` show it too, so a program of OzdenUI for Python runs as it is; never both, or the app is shown twice.
- **The app goes on after its cell.** Its events and timers run when they come.
- **A later cell may change the app** and read its state:

  ```python
  import time

  view["title"].text = "Done"            # the app shows it at once
  print(view["city"].value)              # what the person chose

  for step in range(101):                # a long loop of a cell: the bar moves while the cell runs
      view["bar"].value = step
      time.sleep(0.05)
  ```

  While a cell runs, the clicks of the app wait for it: keep a long job of the app in `run_in_background(job)`.
- **Running a cell again closes the app that cell made before.** `page.app.close()` closes it from the code.
- **`start()` may run again:** when the page of the app is made again (the notebook was opened again, the cell was
  moved, `set_theme()`). Keep the data in variables outside `start()` and draw from them in it; objects made by a later
  cell are gone then.
- `every(1000, tick)`, `after(500, later)` (both return a function that stops them) and `run_in_background(job, x)` are
  the timers and the jobs of the app. Never `time.sleep()` in an event: the app waits for it.
- After a restart of the kernel, run the cells again: an app lives in its kernel.

## Examples

The notebooks of the [examples/](https://github.com/bug7a/ozdenui-jupyter/tree/main/examples) folder. At every push
each one runs in a real JupyterLab, where its app is drawn and played as a person would:

- **The first steps:** `counter` (a number and two buttons), `greeting` (a TextField read in Python), `todo` (an
  ItemList; a later cell adds a task), `form` (fields, a drop-down list, a date and check boxes, checked with
  `field.check()`), `calculator` (a GridGroup, and the keys of the keyboard).
- **Dialogs and files:** `dialogs` (confirm, prompt, ask, toasts, a tooltip), `files` (`open_file()`, `save_file()`
  and `choose_folder()` on the files of the kernel, a download), `upload` (a CSV dropped on a FilePicker, cleaned with
  pandas, shown in a SmartTable and downloaded), `long_cell` (a loop of a later cell moves a progress bar; the same work
  in `run_in_background()`).
- **Data:** `gallery` (every component, a tab for each group), `dataframe` (a DataFrame in a SmartTable: a filter, a
  chosen row), `charts` (GraphBox, a live line), `plot_explorer` (sliders that draw a matplotlib figure again),
  `dashboard` (cards, a chart and a table, a timer).
- **More:** `chat` (a ChatView with a made-up assistant; a later cell asks it too), `documents` (one dict as a
  Markdown report, a JsonView tree, a JsonEditor and its JSON text; a change on one tab shows on the others),
  `minimal_theme` (the minimal look in an accent color, light and dark), `game` (boxes of their own, the arrow keys and
  a timer), `photos` (pictures made with Pillow in an ItemList gallery, one of them large in an ImageView), `paint` (a
  Canvas with pens and widths, Undo, and Save as a download).

## With an AI assistant

Claude Code, Codex, Cursor, Copilot... OzdenUI is new, so an assistant does not know it yet. One command writes its
rules (how an app is made, the layout, the events, the cells, the components, the mistakes to avoid) into the folder of
your project, where the assistant reads them by itself:

```
python -m ozdenui_jupyter agents              # into AGENTS.md
python -m ozdenui_jupyter agents CLAUDE.md    # into the file Claude Code reads
```

A file that is there keeps your lines; run it again after an upgrade of the package. An assistant can not see the app
it made: `python -m ozdenui_jupyter look report.ipynb` runs the code cells of the notebook without Jupyter (the `!pip`
and `%magic` lines are skipped), saves a picture of its last app as `report.png` and prints what the app printed
(`--app 1`: the first app, `--theme dark`, `--wait 3`; a `.py` file works too). It needs Google Chrome, Chromium or
Edge (`OZDENUI_CHROME`: its path).

**Learn it step by step:** [the handbook](https://bug7a.github.io/ozdenui-jupyter/handbook/), ten short chapters for
people who know Python and have never written a web page (the first app, objects, layout, events and cells, components,
dialogs and files, looks, data and pictures, your own component, going further). In Turkish too.

## Limits of v0.1

- **Tried in JupyterLab 4.5 and Notebook 7.5, on macOS with Chrome.** VS Code and Colab show anywidget views, but they
  have not been tried yet.
- **A viewer of saved notebooks** (GitHub, nbviewer) shows only the name of the app: an app needs its kernel.
- `measure()`, `ask()`, `evaluate()`, a `Dialog` and the file dialogs work in the functions of the app, not in a cell.
- A callback that must answer at once can not be a Python function, because the answer comes later: the
  `on_before_click` of a SmartButton, the `validate` of a TagInput, the functions that build the rows of a list
  (`createItemView`). Format the values of a table in Python (its numbers: `number_format`); a number of a `GraphBox` takes a format text
  (`format_value="{:,.0f} TL"`).
- `set_theme()` makes the page again: the objects start again (a text typed in a field is gone); what the program keeps
  in its own variables stays.

## Development

```
python3 -m venv .venv && .venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e . pytest build jupyterlab notebook playwright pandas numpy matplotlib pillow
.venv/bin/python -m pytest tests                    # the Python side, without a browser
.venv/bin/python checks/run_all.py                  # every example notebook in a real JupyterLab with a hidden Chrome,
                                                    # played as a person would; a picture of each app in pictures/
.venv/bin/python checks/run_all.py --dark           # in JupyterLab Dark (the apps take theme="auto")
.venv/bin/python checks/run_all.py --kind notebook  # in Notebook 7
CHECK_BROWSER=chromium .venv/bin/python checks/run_all.py   # the Chromium of Playwright (python -m playwright install chromium)
.venv/bin/python -m ozdenui_jupyter look examples/gallery.ipynb gallery.png   # a picture without Jupyter
.venv/bin/python update_from_python.py --from ../ozdenui-python   # the shared part again from OzdenUI for Python
.venv/bin/python make_stubs.py                      # ozdenui_jupyter/__init__.pyi again
.venv/bin/python -m build                           # the wheel and the source package
```

The objects, the components and the copy of basic.js are the ones of
[OzdenUI for Python](https://github.com/bug7a/ozdenui-python): `update_from_python.py` copies them from a clone of it,
so a fix of the shared part goes there first. The notebook part is this package's own: the view in the cell
(`web/notebook.js`), the app and its thread (`app.py`), the files of the two computers (`files.py`, `file_dialog.py`).

## License

Copyright 2020-2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0 (see `LICENSE` and `NOTICE`), the same as basic.js.

Developed with the help of Claude Code (Anthropic).
