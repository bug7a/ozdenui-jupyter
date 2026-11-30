# 1. The first app

## Install

```
pip install ozdenui-jupyter
```

Install it in the environment of Jupyter, where its kernel runs. In a cell of the notebook,
`%pip install ozdenui-jupyter` does that for you. In Colab, run `!pip install ozdenui-jupyter` in a cell.

It needs Python 3.9 or newer. It brings [anywidget](https://anywidget.dev/), which shows the app in the output of a
cell; there is no extension to build or turn on. It works in JupyterLab, Notebook 7, VS Code (with its Jupyter
extension) and Colab. A JupyterLab that was open during the install shows the app after a reload of its page in the
browser.

## An app with a counter

Paste this into a cell and run it:

```python
from ozdenui_jupyter import App, HGroup, Label, SmartButton, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=16):
        count = Label(text="0", font_size=64, bold=True)
        with HGroup(hug=True, gap=12):
            SmartButton(text="−", on_click=lambda: change(count, -1))
            SmartButton(text="+", tone="cyan", on_click=lambda: change(count, +1))

def change(count, step):
    count.text = str(int(count.text) + step)

App(start, title="Counter", size=(400, 320))
```

Read it from the bottom:

- **`App(start, title=..., size=...)`** is the app. As the last line of the cell, it is shown under the cell, as a
  table or a plot is. `size=(400, 320)` is 400 px wide and 320 px high.
- **`start(page)`** makes the objects. `App(...)` runs it at once, before the cell goes on, and its drawing goes to the
  page when the page is there. `page` is the ground of the app: it has a `color`, a `width` and a `height`, and every
  object without a box of its own is on it.
- **`GROUND[page.app.theme]`**: the app takes the theme of the notebook, so it may be light or dark. `page.app.theme`
  says which one (`"light"` or `"dark"`), and the dict has a ground color for each. The buttons and the text change
  their colors by themselves; your own colors are yours to choose (chapter 7).
- **`with VGroup(gap=16):`** opens a group: the objects made inside the block go into it, one under the other, 16 px
  apart. The `HGroup` inside it puts the two buttons side by side; `hug=True` makes it only as large as its buttons.
- **`Label(text="0", font_size=64, bold=True)`** is a text. Its values are keywords.
- **`on_click=lambda: change(count, -1)`** is the event: a click runs the function, in Python.
- **`count.text = ...`** changes the label. `count.text` also reads it back, without asking the page.

`examples/counter.ipynb` of the package is this cell.

## How it works

The kernel runs your Python code. The page of the app runs in the browser, in a frame of its own in the output of the
cell; it holds basic.js and its components. The package carries them: nothing is loaded from the internet.

```
a cell ──▶ the kernel: your Python code ──commands──▶ the page of the app (basic.js), in the output of the cell
                     ▲                                               │
                     └──────────────── events (a click) ◀────────────┘
```

- Every object in Python is a small object that sends commands to the page. All the commands of one function
  (`start`, an event, a timer) go together, in one message.
- A click on the page calls your Python function in the kernel; its changes go back to the page at once.
- The page of an app gets basic.js and its fonts first; in JupyterLab, Notebook 7 and VS Code the other apps of the
  notebook take them from the first one. The file of a component comes with its first object, so an app that uses
  three components loads three.
- Your code runs in Python, in the kernel, with every library you like: pandas, numpy, matplotlib, files, databases,
  `requests`, an AI client.

## The App

```python
App(start,
    size=("100%", 480),     # the width: px, or a CSS text ("100%": the width of the cell); the height: px
    resizable=True,         # a grip under the app changes its height; False takes it away
    theme="auto",           # "auto" (the theme of the notebook), "light" or "dark": chapter 7
    style="",               # "" or "minimal": chapter 7
    accent="",              # the color of the minimal look, "#2A78D6": chapter 7
    title="OzdenUI",        # the name of the app for a screen reader
    language="en",          # the language of the page: "tr" writes the capitals of Turkish (İ)
    components=(),          # more components to load at the start: chapter 5
    debug=False)            # True: every message between the kernel and the page in the console of the browser
```

The values above are the defaults: `App(start)` is an app as wide as the cell and 480 px high. A notebook has no
height of its own, so the height is always a number.

`page.app` is the same `App` inside your functions:

```python
page.app.theme                  # "light" or "dark": the theme the app is drawn in now
page.app.size                   # (width, height): the height the grip gave too
page.app.set_size(height=600)   # a new size in the cell
page.app.set_theme("dark")      # the app again in another theme: chapter 7
page.app.close()                # ends the app: its place says it was closed
```

## The cell shows the app

The last line of the cell shows the app, as it shows any value:

```python
App(start)              # the last line: the app is shown under the cell

app = App(start)        # kept in a variable...
app                     # ...and shown by the last line

App(start).run()        # run() shows it too, and returns at once
app.show()              # the same as run()
```

`run()` is there so that a program of OzdenUI for Python, which ends with `App(...).run()`, runs in a cell as it is.
Use one way, not both: `app.run()` followed by `app` as the last line shows the app twice. `app = App(start)` alone
shows nothing: its `start()` runs and its objects are there, but no page draws them until the app is shown.

The cell ends at once; the app goes on under it. Its clicks and its timers run when they come, while you work in other
cells. (While another cell runs, the clicks wait for it: chapter 4.)

## A program in more than one function

Most programs keep the objects they change later. A dict at the top of the cell is the simplest place:

```python
from ozdenui_jupyter import App, Label, SmartButton, TextField, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=14, padding=40):
        view["name"] = TextField(title_text="What is your name?", placeholder="Ada", width=300, on_enter=greet)
        SmartButton(text="Greet", tone="cyan", on_click=greet)
        view["answer"] = Label(text="", font_size=18)

def greet():
    typed = view["name"].text.strip()
    view["answer"].text = f"Hello, {typed}!" if typed else "Write your name first."

App(start, title="Greeting", size=("100%", 320))
```

`view["name"].text` is always the text in the field: the page sends it with every key. A `Label` shows a typed text
as it is (a `<b>` stays `<b>`).

The cells of a notebook share their variables, so `view` is there in the next cell too. Write a name in the field,
then run this in a new cell:

```python
view["name"].text
```

It answers with what is in the field now. Chapter 4 does more from other cells. `examples/greeting.ipynb` is this
app.

A class works just as well (`self.name = TextField(...)`, then `App(Greeting().start)`); chapter 9 makes a component
of yours with a class.

## Running the cell again

Running the cell again closes the app that cell made before and starts a new one. The old app stops, and so do its
timers.

Every line of the cell runs again too: `view = {}` is a new dict, and a list of data at the top of the cell is empty
again. Data that must outlive a new run goes into a cell of its own, above the cell of the app.

`page.app.close()` closes an app from the code; its place says so, and its cell starts it again.

## When the page is made again

The page of an app is sometimes made again while the app goes on:

- the notebook was opened again (a reload of the browser page) while the kernel runs,
- the cell was moved in the notebook,
- `page.app.set_theme()` draws the app in another theme.

Then **`start()` runs again** on the new page. Every object is made again, so what was typed in a field is gone.
Keep the data in variables outside `start()` and draw from them in `start()`: the app comes back as it was.

```python
names = []                       # outside start(): it stays

def start(page):
    with VGroup(gap=8):
        for name in names:       # drawn from the data, every time
            Label(text=name, font_size=15)
```

A notebook opened after the kernel stopped (or after a restart of the kernel) has no app behind its outputs: run its
cells again. A viewer of saved notebooks (GitHub, nbviewer) shows a line of text in the place of an app.

## Next

[Chapter 2: Objects](02-objects.md): the five plain objects and their values.
