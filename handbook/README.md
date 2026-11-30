# OzdenUI for Jupyter — The Handbook

Build an app in the output of a notebook cell, in plain Python: objects, groups and ready components. It is made for
JupyterLab, Notebook 7, VS Code and Colab (tried in JupyterLab and Notebook 7). Only Python: no JavaScript, no HTML. A click runs your Python function, and
a later cell can read the app and change it. This handbook teaches it step by step, for people who know Python and have
never written a web page.

*Türkçe: [OzdenUI for Jupyter — El Kitabı](turkce/README.md)*

```python
from ozdenui_jupyter import App, Label, SmartButton, VGroup

def start(page):
    with VGroup(gap=12):
        hello = Label(text="Hello from Python", font_size=24, bold=True)
        SmartButton(text="Click me", tone="cyan", on_click=lambda: hello.set(text="Hello from a click"))

App(start, title="Hello", size=("100%", 200))
```

## The chapters

| | Chapter | You learn |
|---|---|---|
| 1 | [The first app](01-first-app.md) | install, `App`, `start(page)`, the cell and its app, how the page and your code talk |
| 2 | [Objects](02-objects.md) | `Box`, `Label`, `Button`, `Input`, `Icon`; values you set and read; removing |
| 3 | [Layout](03-layout.md) | `VGroup`, `HGroup`, `GridGroup`, `fill=True`, `ScrollArea`, the height of the app, a place of its own |
| 4 | [Events, time and cells](04-events-time-and-cells.md) | clicks and keys, timers, a job in the background, the lines under the app, a later cell that reads and changes the app |
| 5 | [Components](05-components.md) | the ready parts: buttons, fields, choices, lists, tables, tabs, bars |
| 6 | [Dialogs, messages and files](06-dialogs-and-files.md) | `Dialog.confirm()`, `Toast`, bubbles, the files of two computers: `FilePicker`, the file dialogs, `download()` |
| 7 | [Looks](07-looks.md) | `theme="auto"`, dark notebooks, the minimal look in your color, the colors of one component |
| 8 | [Data and pictures](08-data-and-pictures.md) | pandas tables, charts, matplotlib plots, logs, Markdown, JSON, code |
| 9 | [Your own component](09-your-own-component.md) | a class of yours made of objects, shared as a module |
| 10 | [Going further](10-going-further.md) | basic.js from Python, speed, threads, limits, finding a mistake, a picture of an app |

Read 1 to 4 in order: they are the whole idea. Then take the chapters you need.

## How to read it

- Every program that starts with `from ozdenui_jupyter import` and ends with an `App(...)` line is one whole cell:
  paste it into a cell and run it. The checks of the package run every one of them, so they stay true.
- A part that does not start with that line is a piece: a few lines of a program, or a later cell that works with the
  app of the cell above it.
- The example notebooks of the package (the `examples/` folder of its source) are longer: a to-do list, a form, a
  calculator, a table of a pandas DataFrame, live charts, a chat, a game, a paint program. The chapters name them where
  they fit.
- The classes are the ones of [OzdenUI for Python](https://bug7a.github.io/ozdenui-python/), which makes desktop
  windows: a program of a window runs in a cell when only its import line changes.
- A name in `code` is a name in Python. The page of the app is made with [basic.js](https://bug7a.github.io/basic.js/),
  a small JavaScript library; you never need to write JavaScript, but chapter 10 shows how to reach it.

## In one minute

- `App(start)` as the last line of a cell shows the app under the cell. `start(page)` makes its objects; `page` is the
  ground of the app.
- An object is made where it is written: inside a `with` block it goes into that box or group.
- A group places its objects: `VGroup` one under the other, `HGroup` side by side.
- A value is a keyword (`font_size=20`) and an attribute (`label.text = "Hi"`).
- An event is a function: `on_click=save`. It may take nothing, the object, or the object and the event.
- Components keep their state in Python: `box.checked`, `select.value`, `table.rows`. A later cell reads them, and a
  later cell may change the app: `bar.value = 70`.
- The code of the app (`start()`, the events, the timers) runs one function at a time, on a thread of the app. While a
  cell runs, the clicks of the app wait for it.
- Running the cell again closes its old app and starts a new one.
