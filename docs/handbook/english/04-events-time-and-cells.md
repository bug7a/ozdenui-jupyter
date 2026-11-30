# 4. Events, time and cells

## An event is a function

```python
Button(text="Save", on_click=save)          # when it is made
button.on_click = save                      # later: it takes the place of the one before
remove = button.on("click", log_click)      # one more handler; remove() takes it away
```

Any event of the page works: `on_click`, `on_dblclick`, `on_mouse_enter`, `on_mouse_leave`, `on_key_down`,
`on_input`, `on_focus`, `on_blur`... In `on()` it is written as the page writes it: `"click"`, `"mouseenter"`,
`"keydown"`.

### The handler takes what it needs

```python
def save(): ...                     # nothing
def save(button): ...               # the object
def save(button, event): ...        # the object and the event: a dict
```

The values of the event go only to the parameters without a default value. **In a loop, a default value keeps the
value**, as in other toolkits:

```python
for number in range(1, 6):
    SmartButton(text=str(number), on_click=lambda number=number: pick(number))
```

`functools.partial(pick, number)` does the same.

The event dict has what the event knows:

| Key | When |
|---|---|
| `key`, `code` | a key: `"Enter"`, `"a"`, `"ArrowLeft"`; `code` is the place on the keyboard (`"KeyA"`) |
| `shift`, `ctrl`, `alt`, `meta` | a key: `True` while held (`meta` is Cmd on a Mac) |
| `x`, `y` | the mouse, in px from the top left corner of the app |
| `text` | an `Input`: its text |

```python
from ozdenui_jupyter import App, Box, Label, VGroup

QUIET = {"light": "#5A6270", "dark": "#9AA3B5"}

def start(page):
    with VGroup(gap=14):
        pressed = Label(text="Click here, then press a key", font_size=24, bold=True)
        spot = Box(width=160, height=60, color="#5BBAC1", round=10)
        where = Label(text="", font_size=14, text_color=QUIET[page.app.theme])

    page.on("keydown", lambda page_, event: show_key(pressed, event))
    spot.on("mouseenter", lambda: spot.set(color="#E0A038"))
    spot.on("mouseleave", lambda: spot.set(color="#5BBAC1"))
    spot.on("click", lambda box, event: where.set(text=f"Clicked at {event['x']}, {event['y']}"))

def show_key(label, event):
    held = [name for name in ("ctrl", "alt", "shift", "meta") if event.get(name)]
    label.text = " + ".join(held + [event["key"]])

App(start, title="Events", size=("100%", 300))
```

`page.on("keydown", ...)` hears every key of the app; a field that has the focus hears its own keys too. **The keys go
to the app after a click on it**: before that, they go to the notebook. A click outside the app gives them back to the
notebook. `examples/game.ipynb` moves a box with the arrow keys, and `examples/calculator.ipynb` takes the keys of the
keyboard after a click.

## One thread: no locks

`start()`, every event and every timer run **one at a time, on one thread** (the app thread). Two clicks never run at
the same time, and a value you read is the value of now. You need no locks.

The other side of it: while one function runs, the app waits. A function that takes 3 seconds freezes the app for 3
seconds. Never `time.sleep()` in an event: a timer waits for you (below), and a slow job goes to the background.

The cells of the notebook run on another thread, the main thread of the kernel. The last part of this chapter is about
them.

## Time: every() and after()

```python
from ozdenui_jupyter import App, Label, SmartButton, VGroup, after, every
import time

view = {}

def start(page):
    with VGroup(gap=12):
        view["clock"] = Label(text=time.strftime("%H:%M:%S"), font_size=48, bold=True)
        SmartButton(text="Stop the clock", on_click=stop_clock)
    view["stop"] = every(1000, tick)          # again and again, every 1000 ms
    after(5000, lambda: print("5 s passed"))  # once

def tick():
    view["clock"].text = time.strftime("%H:%M:%S")

def stop_clock():
    view["stop"]()

App(start, title="Clock", size=("100%", 220))
```

- `every(ms, fn)` returns a function that stops it; `after(ms, fn)` one that cancels it.
- They and the other functions of the app (`run_in_background()` below, `open_file()` of chapter 6) come from
  `ozdenui_jupyter` and work in any function of the app. The app has them too: `page.app.every(1000, tick)`.
- A timer is an event too: it runs on the app thread, between the clicks.
- **Set the timers in `start()`.** When the page is made again (chapter 1), every timer stops and `start()` runs again,
  so the timers of `start()` come back. A timer set in a click does not.
- `examples/dashboard.ipynb` changes its cards and its chart with a timer.

## A slow job: run_in_background()

```python
from ozdenui_jupyter import App, Label, ProgressBar, SmartButton, VGroup, run_in_background
import time

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=14):
        view["bar"] = ProgressBar(title_text="Working", value=0, width=320)
        view["button"] = SmartButton(text="Start", tone="cyan", on_click=begin)
        view["result"] = Label(text="", font_size=16)

def begin():
    view["button"].waiting = True        # a clock on the button: it does not take clicks now
    run_in_background(work, 100)

def work(steps):
    for step in range(1, steps + 1):
        time.sleep(0.03)                   # the slow part: a big file, a download, a model
        view["bar"].value = step
    view["button"].waiting = False
    view["result"].text = "Done."

App(start, title="A slow job", size=("100%", 260))
```

- `run_in_background(job, *args)` runs `job(*args)` on a thread of its own; the app keeps working.
- The job may change objects (the bar above) and wait for a dialog (`Dialog.confirm()` of chapter 6).
- It may not ask the page (`measure()`, `ask()`): give it what it needs before it starts.
- `examples/chat.ipynb` writes its answers piece by piece from a job like this.

### A thread of your own

A thread you started yourself (a server, a socket) gives its changes to the app thread with `call_soon()`:

```python
call_soon(lambda: status.set(text="A message came"))
```

## The lines under the app

What a function of the app prints (`start()`, an event, a timer, a job) goes **under the app**, in the lines of its
output, not into the cell you run at that moment. An error of a click is there too, in red, with the line of your code
that raised it; the app goes on. The "Clear" button of those lines empties them.

```python
def save():
    print("Saving", len(rows), "rows")    # a line under the app
```

Read those lines after a change: a misspelled name is told there too
(`ozdenui: In[3]:12: Label: "txet" is not a param of Label`). What a cell prints goes into that cell, as always.

## The order of events

Events reach Python in the order they happened, also when many come at once (fast typing). A fast and continuous one
(the mouse moving, a drag) sends every move to Python: let the page do those (chapter 9 shows how), and listen to the
start and the end.

## The other cells of the notebook

The app goes on after its cell. The cells you run later share the variables of the notebook, so they can reach the app
through them: through `view` in the programs of this handbook.

### A later cell changes the app

```python
view["result"].text = "Changed from another cell"
view["bar"].value = 70
```

The app shows the change at once. This works **even inside a long loop of a cell**: every change is on the page while
the cell still runs. A cell can drive the app, as a report of its own progress:

```python
from ozdenui_jupyter import App, Label, ProgressBar, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=12):
        view["bar"] = ProgressBar(title_text="The next cell", value=0, width=360)
        view["status"] = Label(text="Run the next cell.", font_size=16)

App(start, title="Progress", size=("100%", 200))
```

Then, in the next cell:

```python
import time

view["status"].text = "Working..."
for step in range(1, 101):
    time.sleep(0.05)                # the work of the cell: a model, a big file
    view["bar"].value = step        # the app shows each step at once
view["status"].text = "Done."
```

`examples/long_cell.ipynb` does this, and gives the same work to `run_in_background()` in a third cell: that cell ends
at once, and the app goes on by itself.

### Run All: the next cells come at once

`App(...)` runs `start()` before its cell goes on, so the objects are there for the next cells even with "Run All",
when the page of the app is not drawn yet: `view["bar"].value = 40` in the next cell works, and the page shows it as
soon as it is there.

One case draws the app twice: the first app of a kernel with `theme="auto"` in a **dark** notebook. `start()` first
runs in the light theme (the kernel learns the theme of the notebook from the page), and runs again in the dark one when
the page comes; a change a later cell made before that is gone. Keep what a later cell changes in the data too, and
let `start()` draw from it:

```python
progress = {"step": 0}               # at the top of the cell of the app

def show(step):
    progress["step"] = step          # the data: start() draws the bar from it
    view["bar"].value = step         # and the page now
```

`start()` then draws the bar at `progress["step"]`, whenever it runs. `examples/todo.ipynb` adds a task from a later
cell this way.

### A later cell reads the app

The components keep their state in Python, so a cell reads it at once:

```python
name = view["name"].text            # what is in a field now
size = view["size"].value           # a SelectBox, a Slider...
done = view["remember"].checked     # a CheckBox
```

A cell may make objects too: `with view["list"]: Label(text="From a cell")` puts a label into a box of the app. They
are gone when the page is made again, because `start()` does not make them. Keep what the app shows in data, and draw
it in `start()`.

A cell talks to the app made last. `with app:` (an `App` kept in a variable) gives the objects of its block to another
one.

### What a cell can not do

Some things wait for an answer of the page: `measure()`, `ask()`, `evaluate()`, a `Dialog`, and the file dialogs
(`open_file()`, `save_file()`, `choose_folder()`). The answer comes back through the kernel, and the kernel waits for
the cell, so a cell can not wait for it. They work only in the functions of the app: `start()`, an event, a timer. (A
job of `run_in_background()` may wait for a dialog, but not for `measure()`, `ask()` or `evaluate()`.)

In a cell, `measure()`, `ask()`, `evaluate()`, a `Dialog` and the file dialogs stop with an error that says this: put
them in an event of the app (a button that asks), where they wait as they should.

### While a cell runs, the clicks wait

A click, a key or a text typed in the app is a message to the kernel, and the kernel takes it when the cell ends. So
while a cell runs (a long loop, a model that learns), the app draws every change but its clicks wait; they all run
when the cell ends. The timers of the app go on, because they do not come from the page.

- A long job that must leave the app working goes to `run_in_background()`, not into a cell.
- A cell that waits in a loop for a click of the app waits for ever: the click comes after the cell. Use an event of
  the app instead.

### Showing an app again

`app` as the last line of another cell moves the app there: the new output shows it, `start()` runs again, and the old
output says "This app is shown in another output." Running the cell of the app again makes a new app (chapter 1).

## Next

[Chapter 5: Components](05-components.md): the ready parts of an app.
