# 9. Your own component

A part you need more than once (a card, a row of a form, a rating) becomes a class of yours. It makes its objects in a
`with` block, keeps the ones it changes, and has methods. No JavaScript is needed.

## A card

```python
from ozdenui_jupyter import App, HGroup, Label, SmartButton, VGroup

COLORS = {
    "light": {"page": "#F4F5F7", "card": "#FFFFFF", "soft": "#5A6270"},
    "dark": {"page": "#1C1C1B", "card": "#262625", "soft": "#9AA3B5"},
}

class Card:
    """A card: a title, a text and a button. theme: page.app.theme. on_open(card) runs when its button is clicked."""

    def __init__(self, title, text, theme="light", on_open=None):
        colors = COLORS[theme]
        self.on_open = on_open
        with VGroup(width=220, height="auto", align="left top", padding=16, gap=8, color=colors["card"],
                    round=12) as self.box:
            self.title = Label(text=title, font_size=18, bold=True)
            Label(text=text, text_color=colors["soft"])
            SmartButton(text="Open", on_click=self.open)

    def open(self):
        if self.on_open:
            self.on_open(self)

    def set_title(self, title):
        self.title.text = title

def start(page):
    page.color = COLORS[page.app.theme]["page"]
    with HGroup(gap=16, padding=24, wrap=True):
        for name in ["Sales", "Stock", "Orders"]:
            Card(name, "Updated today.", theme=page.app.theme, on_open=lambda card: card.set_title("Opened"))

App(start, title="Cards", size=("100%", 240))
```

- **A plain class, not a subclass of `Box`.** The class keeps its objects (`self.box`, `self.title`). A name set on an
  OzdenUI object goes to the page as one of its values: `box.title = ...` changes the box, it keeps nothing.
- **Methods change it** (`set_title()`), as the methods of the components do.
- **It takes the theme** as a param and chooses its colors by it, so it looks right in a light and in a dark notebook.
- **Its objects are ordinary objects:** `card.box.remove()` removes the card and everything in it;
  `card.box.on("mouseenter", fn)` and `card.title.measure("width")` work as on any object.

## State and a callback of its own

A component of yours keeps its state in Python and tells the program when the person changes it:

```python
from ozdenui_jupyter import App, HGroup, Label, VGroup
from functools import partial

STAR_ON = "#E0A038"
STAR_OFF = "#9AA0A8"      # a gray that reads on a light and on a dark ground

class Rating:
    """Five stars: rating.value (0 to 5); on_change(rating) when the person clicks a star."""

    def __init__(self, value=0, on_change=None):
        self.value = value
        self.on_change = on_change
        with HGroup(hug=True, gap=4) as self.box:
            self.stars = [Label(text="★", font_size=28, on_click=partial(self.click, number)) for number in range(1, 6)]
        self.show()

    def set_value(self, value):
        """From code: it does not call on_change, as the components do."""
        self.value = value
        self.show()

    def click(self, number):
        self.set_value(number)
        if self.on_change:
            self.on_change(self)

    def show(self):
        for number, star in enumerate(self.stars, start=1):
            star.text_color = STAR_ON if number <= self.value else STAR_OFF

def start(page):
    with VGroup(gap=12):
        said = Label(text="Rate it", font_size=16)
        Rating(value=3, on_change=lambda rating: said.set(text=f"{rating.value} stars"))

App(start, title="Rating", size=("100%", 200))
```

`partial(self.click, number)` gives each star its number (`lambda number=number: self.click(number)` does too).

## A component that holds objects

Give the box it holds objects in a name, as `Tabs` gives `tabs.panel()`:

```python
SOFT = {"light": "#5A6270", "dark": "#9AA3B5"}

class Section:
    """A titled part of a form: section = Section("Sound", page.app.theme); with section.body: ..."""

    def __init__(self, title, theme="light"):
        with VGroup(width="100%", height="auto", gap=8, align="left top") as self.box:
            Label(text=title.upper(), font_size=11, bold=True, text_color=SOFT[theme])
            self.body = VGroup(width="100%", height="auto", gap=10, align="left top")

sound = Section("Sound", page.app.theme)
with sound.body:
    CheckBox(text="Play a sound")
    Slider(value=7, min_value=0, max_value=10)
```

## Where the class lives

- **In a cell of its own**, above the cell of the app: run it first, then every app of the notebook may use the class.
  A change of the class needs that cell to run again, then the cell of the app.
- **In a module next to the notebook**: put it in `card.py`, in the folder of the notebook, then
  `from card import Card` in every notebook (and every desktop program of OzdenUI for Python) that needs it. The kernel
  starts in the folder of the notebook, so Python finds the file there.
  - Python imports a module once: after you change `card.py`, restart the kernel, or run
    `importlib.reload(card)` (with `import card` and `import importlib`), or turn on `%load_ext autoreload` and
    `%autoreload 2` in the first cell.
  - In Colab the notebook has no folder of its own: upload `card.py` into the files of the session, or write it from
    a cell that starts with `%%writefile card.py`.
- A module of yours imports what it uses from `ozdenui_jupyter`, as a cell does. The same class runs in a desktop
  window when its import is `ozdenui`.

## What belongs to Python, what to the page

**"A click, then a change" belongs to Python.** Your function runs, and the page shows the change a moment later: on
your own computer you do not see the delay; with a kernel far away (Colab, a server) it is the time of a trip over the
network.

**"Every frame, every mouse move" belongs to the page.** A motion made of many steps sent from Python would stutter.
Tell the page how to move, then give the end:

```python
ball.call("setMotion", "left 0.3s, opacity 0.2s")   # these values now change smoothly
ball.left = 300                                      # the page moves it there in 0.3 s
```

A `Canvas` does so by itself: the page draws the free lines and moves the dragged shapes, Python hears only their ends.
`examples/game.ipynb` moves a box with the keys, `examples/paint.ipynb` draws on a `Canvas`.

### A callback that must answer at once

Some callbacks of basic.js components must return an answer at once (a function that draws a row of a list, a check
that stops a click). Python's answer comes a little later, through the kernel, so such a callback can not be a Python
function: format the values in Python before they go to the page instead, and use the params the components give
(chapter 10 lists them).

## Next

[Chapter 10: Going further](10-going-further.md).
