# 10. Going further

## Finding a mistake

- **A mistake in a cell** (a wrong name at the top of the cell) stops at its line, as always: the traceback is under
  the cell.
- **A mistake in a function of the app** (`start()`, an event, a timer, a job) comes when the cell has ended, so its
  traceback goes to the lines under the app ("Output of the app"), in red. Read it from the end: the last lines name
  the error, your function and its line. The kernel gives the code of every cell a file of its own, so the file of
  your line has a name like `ipykernel_99726/393649911.py`, and the number is the line in that cell. The app goes on;
  the "Clear" button of the lines empties them.
- **A mistake of the page** (a value the page could not use, a component that failed) is written there too, with the
  line of your code that sent it:

  ```
  ozdenui: In[3]:24: create o17: <what the page said>
  ```

- **A warning of a component** comes the same way: `ozdenui (page warn): SmartButton: tone not found: cyann`.
- **A name an object does not have** (a typo) is told once, at its line. The page would keep it without a word:

  ```
  ozdenui: In[3]:12: Label: "txet" is not a param of Label (did you mean "text"?)
  ```

  A name of the kit written in camelCase is told with its Python name, because a class reads its params by their
  Python names: `TextField: "titleText" is written "title_text" in Python`. A value of your own on an object goes
  under a name that starts with `_`: `row._price = 12` stays in Python.
- `help(TextField)` in a cell shows the params, the callbacks and the methods of a class. VS Code offers the params of
  every class as you type (the package has stubs for editors).
- Reading a value that was never given raises an error that names `measure()` ([chapter 2](02-objects.md)).
- `App(start, debug=True)` writes every message between the kernel and the page into the console of the browser
  (`ozdenui ⇒` and `ozdenui ⇐`): open the developer tools of the browser to read them.

## basic.js from Python

Everything of basic.js is reachable, also what has no Python name yet:

```python
gauge.call("setValue", 80)                 # calls a method of the object on the page; does not wait
text = editor.ask("getSelectedText")       # calls a method and returns its result
width = page.app.evaluate(f"{label.js}.elem.offsetWidth")   # any JavaScript; label.js is the object
```

- `call()` goes with the other commands of the function, also from a cell.
- `ask()` and `evaluate()` wait for the page, so they work only in the functions of the app
  ([chapter 4](04-events-time-and-cells.md)); keep them out of loops. `evaluate()` waits for a Promise too.
- A component of the kit without a class of its own: `Component("Gauge", value=72)`; its file comes with it.
- The methods and params of every component are in its source and in the
  [catalog](https://bug7a.github.io/js-components/). In Python a param is written in snake_case; a method keeps its
  name (`setValue`).

## Speed

- **The commands of one function go together.** `start()` sends one message, however many objects it makes: 500
  objects in a loop are one message, not 500.
- **A component comes when it is first needed.** A new page gets basic.js, its style and its fonts; the file of a
  component comes with the first object of it (all the components together are about 2 MB, and every file goes
  through the connection of the kernel). The first `SmartTable` of a page takes a little longer than the next ones.
- Measured with JupyterLab and its kernel on one Mac: an app of a few objects is drawn about a quarter of a second after
  "Run All"; 100000 rows reach a `SmartTable` 1.6 s after their cell runs. A kernel far away (Colab, a server) adds the
  trip over the network to every message.
- What makes an app slow is usually a loop that asks the page (`measure()`, `ask()`) or a slow job on the app thread.
- A long task on the app thread can show its progress with `page.app.flush()`: the commands made until then go to the
  page at once. A long job is better in `run_in_background()` ([chapter 4](04-events-time-and-cells.md)).

## Threads, again

| | may change objects | may wait for a dialog | may ask the page (`measure()`, `ask()`) |
|---|---|---|---|
| `start()`, events, timers (the app thread) | yes | yes | yes |
| a job of `run_in_background()` | yes | yes | no |
| a cell (the main thread of the kernel) | yes | no | no |
| a thread of your own | through `call_soon(fn)` | | |

- What a cell or a job changes goes to the app thread, in order, between the clicks.
- `call_soon(fn)` runs a function on the app thread: from a cell, from a thread of your own.
- While a cell runs, the clicks of the app wait for it; the timers go on.

## Limits of v0.1

- **Where it was tried:** JupyterLab 4.5 and Notebook 7.5 (macOS, Chrome). VS Code and Colab show it through anywidget
  as well, but they have not been tried yet.
- **An app lives in its kernel.** A viewer of saved notebooks (GitHub, nbviewer) shows only a line with the name of
  the app; after a restart of the kernel, run the cells again ([chapter 1](01-first-app.md)).
- **The first app of a kernel in a dark notebook** (`theme="auto"`) is drawn twice: `start()` runs again when the
  page tells the theme, and a change a later cell made before that is gone ([chapter 4](04-events-time-and-cells.md),
  "Run All").
- **A callback that must answer at once can not be a Python function**, because the answer comes later, through the
  kernel: the `on_before_click` of a `SmartButton`, an `on_close` of `Tabs` that returns `False`, the `validate` of a
  `TagInput`, and the functions that build objects inside a component (`create_item_view`, `create_cell_view`). Format
  the values of a table in Python; the numbers of a `GraphBox` or a `Stepper` take a format text.
- **Fifteen components change their theme while they are on the page**; the others take their look when they are
  made, and `set_theme()` makes the page again ([chapter 7](07-looks.md)).
- **The app has a height of its own** in the cell (the grip under it changes it, `page.app.set_size()` too): what is
  taller goes into a `ScrollArea`.
- **The values that go to the page** are texts, numbers, `True` / `False`, `None`, lists and dicts (numpy arrays and
  pandas Series become lists). A date, a `NaN` or an object of yours: make it a text first
  ([chapter 8](08-data-and-pictures.md)).

## With an AI assistant

OzdenUI is new, so an AI assistant (Claude Code, Codex, Cursor, Copilot...) does not know it yet and guesses from the
toolkits it knows (ipywidgets, Streamlit). One command writes the rules of the package into the folder of your
project, where the assistant reads them by itself:

```
python -m ozdenui_jupyter agents              # into AGENTS.md
python -m ozdenui_jupyter agents CLAUDE.md    # into the file Claude Code reads
python -m ozdenui_jupyter agents --print      # only prints them
```

- The rules are short: how an app is made, the layout, the events and the cells, the components, the files of two
  computers, the mistakes to avoid, and where the params of every class are.
- A file that is there keeps your lines: the rules go to its end, between two marks. Run the command again after an
  upgrade of the package: only that part changes.

An assistant can not see the app it made. One more command takes a picture of it, without Jupyter:

```
python -m ozdenui_jupyter look report.ipynb                         # runs its code cells, saves report.png
python -m ozdenui_jupyter look report.ipynb dark.png --theme dark --wait 3 --app 1
```

- The code cells run in order (the `!pip` and `%magic` lines are skipped); the picture is of the last app the
  notebook shows (`--app 1`: the first one), 1.5 s after its first drawing (`--wait`).
- `--theme dark` draws the app dark, whatever the code asks: one look in each theme shows a color that is right in only
  one of them.
- A `.py` program works too, when it ends with `App(...).run()` (a cell shows the `App` of its last line; a program
  must ask for it).
- It needs Google Chrome, Chromium or Microsoft Edge (`OZDENUI_CHROME`: its path).
- Nothing answers in a look: a `measure()` is `None`, a `Dialog` waits, no click comes. The picture shows what was
  drawn until then, and the lines your code printed come in the terminal. The warnings of the page come only in a
  notebook.

## Where to go next

- **The example notebooks** of the package (`examples/`), from the smallest: `counter`, `greeting`, `calculator`,
  `todo`, `form`, `dialogs`, `files`, `upload`, `long_cell`, `dataframe`, `charts`, `plot_explorer`, `dashboard`,
  `chat`, `documents`, `photos`, `paint`, `game`, `minimal_theme`, and `gallery` (every component).
- **`help(ClassName)`** in a cell: the params, the callbacks and the methods of a component.
- **[OzdenUI for Python](https://bug7a.github.io/ozdenui-python/)**: the same classes in desktop windows. A program of
  this handbook becomes a program of a window when its import is `ozdenui` and its last line is `App(...).run()`.
- **[basic.js](https://bug7a.github.io/basic.js/)** and **[the components](https://bug7a.github.io/js-components/)**:
  the library under it, with a live example of every component.

[Back to the start](README.md)
