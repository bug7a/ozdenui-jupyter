# OzdenUI for Jupyter: rules for an AI assistant

This project uses **OzdenUI for Jupyter** (`pip install ozdenui-jupyter`, `import ozdenui_jupyter`): an app in the
output of a notebook cell (JupyterLab, Notebook 7, VS Code, Colab), written in plain Python. It is a new library, so do
not guess from ipywidgets, Streamlit, Panel or a web framework: there is no `widgets.VBox`, no `interact`, no HTML, no
CSS file and no JavaScript to write. Everything below is the whole way of working. The classes are the ones of OzdenUI
for Python (`pip install ozdenui`, desktop windows): a program of a window runs in a cell when only its import changes.

## Where the truth is

- **The params, callbacks and methods of a class:** `help(ozdenui_jupyter.SelectBox)` in a cell, or the file
  `__init__.pyi` in the installed package (`import ozdenui_jupyter; print(ozdenui_jupyter.__path__[0])`). Read it before
  you use a class for the first time; never invent a param.
- **The handbook** (10 short chapters, whole cells): https://bug7a.github.io/ozdenui-jupyter/handbook/
- **Example notebooks:** https://github.com/bug7a/ozdenui-jupyter/tree/main/examples (`gallery.ipynb` shows every
  component).

## An app (one cell)

```python
from ozdenui_jupyter import App, HGroup, Label, ScrollArea, SmartButton, TextField, Toast, VGroup

PAGE_COLOR = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}                                       # the objects the app changes later
notes = []                                      # the data of the app is plain Python

def start(page):                                # App(...) runs it at once: make the objects here
    page.color = PAGE_COLOR[page.app.theme]
    with VGroup(gap=0):                         # a group is as large as its box: here the whole app
        with HGroup(height=52, padding=[16, 0], gap=10, align="left center"):
            view["name"] = TextField(placeholder="A new note", width=260, on_enter=add_note)
            SmartButton(text="Add", tone="cyan", on_click=add_note)
        with ScrollArea(padding=16, gap=10, align="left top") as view["notes"]:   # takes the room that is left
            for note in notes:                  # start() may run again: draw from the data
                Label(text=note, font_size=15)
        view["count"] = Label(text=f"Notes: {len(notes)}", font_size=13, height=28)

def add_note():
    typed = view["name"].text.strip()           # the state is in Python: reading asks nothing of the page
    if not typed:
        Toast.warning("Write a note first.")
        return
    notes.append(typed)
    with view["notes"]:                         # objects made later go into a box the same way
        Label(text=typed, font_size=15)
    view["name"].text = ""
    view["count"].text = f"Notes: {len(notes)}"

App(start, title="Notes", size=("100%", 420))  # the last line of the cell shows the app
```

- `App(start, size=(width, height), theme="auto" | "light" | "dark", style="" | "minimal", accent="#2A78D6",
  resizable=True, title=, language="en")`. `language="tr"`: the capitals of Turkish (İ). The width is px or a CSS text (`"100%"`: the width of the cell, the default); the height is
  px (480 by default; the grip under the app changes it). `theme="auto"` (the default) takes the theme of the notebook.
- **The last line of the cell shows it** (`App(...)`, or `app = App(...)` then `app`). `App(...).run()` and
  `app.show()` show it too (a program of OzdenUI for Python ends with `.run()` and runs as it is). Never `run()` and
  the App as the last value together: the app is shown twice.
- The app goes on after its cell: its events and timers run when they come. **Running the cell again closes the app
  that cell made before.** `page.app.close()` closes it from the code.
- `App(...)` runs `start()` at once, before the cell goes on: the next cells find its objects, also with Run All.
- **`start()` may run again**: when the page of the app is made again (the notebook was opened again, the cell was
  moved, `page.app.set_theme()`, the first app of a kernel in a dark notebook with `theme="auto"`). Keep the data in variables outside `start()`, draw from them in `start()`, and set
  the timers there. Inside the functions the App is `page.app`.

## Objects and values

- Five plain objects: `Box`, `Label`, `Button`, `Input`, `Icon`. The rest are components (below).
- A value is a keyword when the object is made and an attribute later: `label.text = "Hi"`,
  `label.set(text="Hi", font_size=20)`. Names are snake_case (`font_size`, `text_color`, `title_text`).
- Every object: `color` (the background), `border`, `border_color`, `round`, `opacity`, `visible`, `width`, `height`,
  `css={...}`. A size is a number (px) or a text: `"100%"`, `"auto"`.
- `text` is shown exactly as written (a `<b>` stays `<b>`); HTML goes in as `html=`.
- `obj.remove()` removes it for good; to hide it for a while: `obj.visible = False`.

## Layout

- **Only a `Box` and the groups hold objects**, with a `with` block. `with Label():` is an error.
- `VGroup` (one under the other), `HGroup` (side by side), `GridGroup(columns=4)`:
  `gap`, `padding` (`20` or `[x, y]`), `align` (`"center"` is the default; `"left top"`, `"right center"`...), `wrap=True`.
- **A group is `width="100%"`, `height="100%"` by default.** A group inside another one almost always needs one of:
  `hug=True` (as large as its objects), `height="auto"` / a number, or `fill=True` (the room the others leave: the
  height in a `VGroup`, the width in an `HGroup`). Two groups of 100% in one `VGroup` squeeze each other.
- A typical app: `VGroup(gap=0)` holding a bar of a fixed height, a middle part with `fill=True` (or a `ScrollArea`,
  which takes the room by itself and scrolls), a line at the bottom. The app has a fixed height in the cell: what is
  taller goes into a `ScrollArea`.
- In a group an object needs only its size. Outside a group it has a place: `Box(20, 20, 100, 100)` is
  `left, top, width, height` (for a game or a drawing).

## Events and cells

- `on_click=fn` when the object is made, `obj.on_click = fn` later, `obj.on("keydown", fn)` for one more handler.
- A handler takes what it needs: `fn()`, `fn(obj)` or `fn(obj, event)` (`event` is a dict: `key`, `x`, `y`, `shift`...).
- In a loop keep the value with a default: `on_click=lambda number=number: pick(number)`.
- A component tells a change with a callback param: `on_change=fn`. **A change made by the code does not call it**,
  only the user's does.
- The functions of the app (`start`, events, timers) run one at a time on a thread of the app, so no locks; a slow
  function freezes the app. Never `time.sleep()` in an event: `after(ms, fn)` once, `every(ms, fn)` again and again
  (both return a function that stops it), and a slow job (a download, a big file, an AI call) goes to
  `run_in_background(job, *args)`, which may change the objects directly. A thread of your own uses
  `call_soon(fn)`: fn runs on the thread of the app.
- **What a function of the app prints goes under the app** (the lines of the app, with its errors in red), not into
  another cell. Read them after a change: a misspelled param is told there with its cell and line
  (`ozdenui: In[3]:12: Label: "txet" is not a param of Label`).
- **A later cell may change the app** (`view["title"].text = "Done"`, `bar.value = 70`, even inside a long loop of
  that cell: the app shows it at once) and read its state (`select.value`). But `measure()`, `ask()`, `evaluate()`,
  a `Dialog` and the file dialogs work only in the functions of the app (the answer of the page comes through the
  kernel, which waits for the cell).
- While a cell runs, the clicks of the app wait for it: keep long work in `run_in_background()`.

## Components

**A component for a control, plain objects for the view.** A control with behavior that is hard to get right (a
field, a choice, a dialog, tabs, a table, a list with selection and keys, a picker, a page that scrolls) is a
component: its keys, focus and states are done and tested. The rest (the layout, cards, headers, texts, pictures, a
view of the program's own, things repeated many times) is made of the plain objects and the groups (`Box`, `Label`,
`Icon`, `VGroup`, `HGroup`): they are lighter and take any look. A component that needs many style keys to look as
you want is the wrong piece: make that part of plain objects. A plain object that can be pressed gets `on_click=` and
a look that says so (an edge, a color); a button that must work with the keys and has states (disabled, waiting)
stays a `SmartButton`.

Each component is a class of `ozdenui_jupyter`; its state is read from Python (`field.text`, `select.value`, `box.checked`).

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

- A dialog returns its answer, like `input()`: `if Dialog.confirm("Delete it?", danger=True):`,
  `name = Dialog.prompt("Name:")` (`None`: cancelled), `Dialog.alert(...)`, `Dialog.ask(..., buttons=[...])`.
- `Toast.success("Saved.")`, `.error()`, `.warning()`, `.info()` never wait.
- **Data:** a pandas DataFrame goes into a table as `SmartTable(columns=[{"key": c, "title": c} for c in df.columns],
  rows=df.to_dict("records"))`; numpy arrays and pandas Series go into `GraphBox(values=...)` as they are. Numbers stay
  numbers in the rows; a column formats them: `{"key": "price", "number_format": {"style": "currency", "currency":
  "USD"}}` (a text you formatted, "$1,200.00", sorts as a text). A row may carry keys that are not columns (`"id": 7`);
  `table.selected_row` and `on_select(table, row)` give them back.
- A picture (`Icon(picture=)`, `ImageView`) takes a path, bytes, a Pillow image or a matplotlib figure
  (`view.set_image(fig)` draws a new plot in place; `plt.close(fig)` after it, or the notebook shows it too).
- A component of the kit without a class: `Component("Gauge", value=72)`.

## Files: two computers

- The browser of the person and the kernel can be two computers (Colab, a server). `FilePicker(on_change=fn)` brings
  the files the person drops or chooses: `picker.files[0]["path"]` is a copy on the computer of the kernel, so
  `open(path)` and `pd.read_csv(path)` read it.
- `open_file()`, `save_file()`, `choose_folder()` show the files **of the kernel** in a dialog of the app and return a
  real path or `None` (in the functions of the app, not in a cell).
- `download(data, "report.csv")` gives a file to the browser, which saves it for the person: data is a path, bytes or a
  text (`df.to_csv(index=False)`).

## Looks

- `theme="auto"` follows the notebook; `theme="dark"` / `"light"` fixes it. Every component takes its dark look by
  itself. For your own colors use `page.app.theme` (`"light"` or `"dark"`):
  `TEXT = {"light": "#5A6270", "dark": "#9AA3B5"}[page.app.theme]`.
- `App(start, style="minimal", accent="#2A78D6")`: a small look made of lines, in one color; the main button is
  `SmartButton(tone="accent")`.
- `page.app.set_theme("dark")` changes the theme while the app runs: the page is made again and `start()` runs again.
- One component: `style_name="..."` (its packages are named in its docstring), or `style={"box": {"color": "#FFF"}}`.
- Keep the colors of an app as names at the top of its cell.

## Mistakes to avoid

1. A param that does not exist. The lines under the app say it with the cell and the line: **read them**.
2. A nested group without `hug=True`, `fill=True` or a height (see Layout).
3. Reading a value that was never given (`label.width` of an `"auto"` label) raises an error: `obj.measure("width")`
   asks the page, only in a function of the app. Keep `measure()` and `ask()` out of loops.
4. Putting an object into a `Label` or a button. Make it next to it, in the same box.
5. Waiting in an event (`time.sleep`, a download): the app freezes. Waiting in a cell for a click of the app: the
   click waits for the cell (use an event of the app, not a loop in a cell).
6. Objects made outside `start()` (in a later cell) are gone when the page is made again: make them in `start()` from
   the data.
7. Colors written for a light notebook only (`theme="auto"` may be dark).
8. A path of the person's computer in the code of a notebook on a server: use a `FilePicker`.
9. A callback that must answer at once (a validator that returns `False`) can not be a Python function.
10. Saying an app is right without a look at it (`python -m ozdenui_jupyter look`, below).

## Running and checking

- **Look at the app you made:** `python -m ozdenui_jupyter look report.ipynb` runs the code cells of the notebook in
  order without Jupyter (the `!pip` and `%magic` lines are skipped), saves a picture of its last app as `report.png`,
  and prints what the app printed. Read the picture: an app that runs without an error can still have a part
  covered, cut or squeezed. `--app 1`: the first app of the notebook; `--theme dark`; `--wait 3`: more seconds before
  the picture; a `.py` file works too. It needs Google Chrome, Chromium or Edge (`OZDENUI_CHROME`: its path). Nothing
  answers in a look (a `measure()` is `None`, a `Dialog` waits): the picture shows what was drawn until then.
- `App(start, debug=True)`: every message between the kernel and the page in the console of the browser.
- After a restart of the kernel, run the cells again: an app lives in its kernel.
- JupyterLab, Notebook 7, VS Code and Colab show the app through anywidget; a viewer of saved notebooks (GitHub,
  nbviewer) shows only its name.
