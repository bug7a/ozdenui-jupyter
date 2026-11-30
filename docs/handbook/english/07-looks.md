# 7. Looks

Three levels, from the widest to the smallest: the **theme** of the app (light or dark), the **style** of the app (the
usual look or the minimal one, in your color), and the **look of one component** (its package and its colors). A look
your code gives always wins over the one of the app.

## The theme of the notebook

```python
App(start)                   # theme="auto" (the default): light in a light notebook, dark in a dark one
App(start, theme="dark")     # always dark; theme="light": always light
```

- **`"auto"` follows the notebook.** JupyterLab, Notebook 7 and VS Code tell their theme; elsewhere (Colab) the color
  of the text of the notebook tells it. The theme is read when the page of the app is made: after you switch the theme
  of JupyterLab, run the cell again.
- Every component takes its dark look; the dialogs and the toasts too.
- The page, a `Label`, a `Box` and an `Input` follow: a dark ground, a light text.
- A `tone` of a `SmartButton` becomes its dark tone (`"cyan"` → `"cyanDark"`).

### Your own colors: page.app.theme

`page.app.theme` is `"light"` or `"dark"` (also after `"auto"`). A color you give yourself is the same in both themes,
so give each one two values and choose by the theme:

```python
TEXT_SOFT = {"light": "#5A6270", "dark": "#9AA3B5"}
Label(text="Updated today", text_color=TEXT_SOFT[page.app.theme])
```

A white card in a dark notebook is a hole of light; a dark text on a dark ground is not seen. Every program of this
handbook keeps its colors this way.

### Changing the theme while the app runs

```python
from ozdenui_jupyter import App, HGroup, Label, SmartButton, TextField, VGroup

COLORS = {
    "light": {"page": "#F4F5F7", "card": "#FFFFFF", "soft": "#5A6270"},
    "dark": {"page": "#1C1C1B", "card": "#262625", "soft": "#9AA3B5"},
}
data = {"name": "Ada"}                       # outside start(): it stays when the page is made again

def start(page):
    colors = COLORS[page.app.theme]
    page.color = colors["page"]
    with VGroup(gap=16, padding=24, align="left top"):
        with VGroup(width=360, height="auto", padding=20, gap=12, align="left top", color=colors["card"], round=12):
            Label(text="Profile", font_size=18, bold=True)
            Label(text=f"This app is {page.app.theme} now.", text_color=colors["soft"])
            TextField(title_text="Name", text=data["name"], width="100%", on_change=keep_name)
        with HGroup(hug=True, gap=8):
            SmartButton(text="Light", on_click=lambda: page.app.set_theme("light"))
            SmartButton(text="Dark", on_click=lambda: page.app.set_theme("dark"))
            SmartButton(text="As the notebook", on_click=lambda: page.app.set_theme("auto"))

def keep_name(field):
    data["name"] = field.text

App(start, title="Themes", size=("100%", 380))
```

- `page.app.set_theme("dark")` (`"light"`, `"auto"`): the page is made again and **`start()` runs again**, so every
  object takes its new look. What your program keeps in its own variables stays; the objects start again. Here the
  name lives in `data`, so it is in the field again after a switch.
- A timer set in `start()` is set again there; the old one has stopped.

Fifteen components can change their theme while they are on the page (`log.set_theme("dark")`, also
`log.theme = "dark"`): `LogView`, `ImageView`, `MarkdownView`, `JsonView`, `ChatView`, `RangeSlider`, `StepBar`,
`Canvas`, `MenuBar`, `ToolBar`, `StatusBar`, `Splitter`, `CodeEditor`, `Accordion` and `GraphBox`. The others take
their look when they are made.

## The minimal look, in your color

```python
App(start, style="minimal")                          # small and made of lines, light or dark by the theme
App(start, style="minimal", accent="#2A78D6")        # the same, in your color
```

**`style="minimal"`** gives about 40 components their minimal look: 28 px controls, a 13 px text, no fill and no shadow
of their own, so they take the ground of the app. A tool, a form, a panel of settings look calm in it, and it sits
quietly in a notebook.

**`accent`** gives the minimal look one color (it needs `style="minimal"`). It goes where the look draws its ink: an
on toggle, a checked box, the fill of a slider and of a progress bar, the selected tab, row and step, the edge of a
field while typing, and the main button. The lines, the texts and the focus ring stay as they are.

```python
from ozdenui_jupyter import App, CheckBox, HGroup, Label, ProgressBar, SmartButton, Tabs, Toggle, VGroup

ACCENT = "#2A78D6"         # a color that reads on white: it is the text of a selected tab too
GROUND = {"light": "#FFFFFF", "dark": "#1A1A19"}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=14, padding=30, align="left top"):
        Label(text="Account", font_size=18, bold=True)
        Tabs(tabs=["General", "Privacy", "Advanced"], panels=False, width=300)
        CheckBox(text="Remember me", checked=True)
        with HGroup(hug=True, gap=10):
            Toggle(value=True)
            Label(text="Sounds", font_size=13)
        ProgressBar(title_text="Uploading", value=62, width=260)
        with HGroup(hug=True, gap=8):
            SmartButton(text="Cancel")
            SmartButton(text="Save", tone="accent")
            SmartButton(text="Delete", style_name="minimalDanger")

App(start, title="Minimal", size=("100%", 380), style="minimal", accent=ACCENT)
```

- **`tone="accent"`** is the main action of any app: the accent color here, the ink of the minimal look without an
  accent, `"cyan"` in the usual look.
- **`style_name="minimalDanger"`**: a delete in the minimal look (in a dark app its dark twin).
- **In a dark app** the color is made lighter until it reads on the dark ground. `accent_dark="#7FB6DE"` chooses it.
- **The text on the color** (a selected day, the main button) is white or dark, the one that reads better.
- A component without a minimal look keeps its usual one. `examples/minimal_theme.ipynb` shows them.

## The look of one component

### A package: style_name

Most components have a few looks, called packages. The docstring of a class names them (`help(CheckBox)` in a cell):

```python
CheckBox(text="Remember me", style_name="modern")
ItemList(items=photos, layout="grid", style_name="gallery")
SmartButton(text="Next", style_name="pill", tone="blue")
```

A package you name stays in both themes; in a dark app a light package with a dark twin takes the twin
(`"gallery"` → `"galleryDark"`, `"minimalDanger"` → `"minimalDangerDark"`).

### Your colors: style

`style` changes the parts of a component. Its keys may be written in snake_case, like every param:

```python
SmartButton(text="Go", style={"box": {"color": "#2A78D6"}, "hover": {"color": "#2367BA"},
                              "label": {"text_color": "white"}})
ItemList(items=fruits, style={"box": {"color": CARD[page.app.theme]}})
Toggle(value=True, background_style={"selected_color": "#6AC966"})
```

- `style={...}` goes over the package: what you give wins, the rest stays. A color you give here is yours in both
  themes: choose it by `page.app.theme`, as above.
- The names of the parts (`box`, `hover`, `label`...) are the ones of the component in basic.js; the
  [catalog](https://bug7a.github.io/js-components/) shows the code of every component.
- A param that ends in `_style` (`background_style`, `button_style`) is a style too.
- `framed=False` takes the frame of a component (no border, no rounded corners on its box): a `LogView` or a
  `CodeEditor` that fills the room between two bars. It is `style={"box": {"border": 0, "round": 0}}` in one word.

### Plain objects

A `Box`, a `Label`, a group take their colors from their values (`color`, `text_color`, `border_color`):
[chapter 2](02-objects.md). Keep the colors of a cell at its top, as names with a value for each theme, so a change is
one line:

```python
COLORS = {
    "light": {"page": "#F4F5F7", "card": "#FFFFFF", "soft": "#5A6270"},
    "dark": {"page": "#1C1C1B", "card": "#262625", "soft": "#9AA3B5"},
}
```

## Next

[Chapter 8: Data and pictures](08-data-and-pictures.md): DataFrames, charts, plots and pictures in an app.
