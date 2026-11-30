# 8. Data and pictures

A notebook is where the data already is: a DataFrame, a numpy array, a plot of matplotlib. This chapter puts them into
an app: a table you can filter and click, a chart that moves, a plot that follows a slider. None of it needs another
library on the page, and the data stays in Python.

## A DataFrame in a table

`SmartTable` takes columns and rows; a DataFrame gives both:

```python
SmartTable(columns=[{"key": name, "title": name} for name in df.columns], rows=df.to_dict("records"), height=300)
```

- A row is a dict by the keys of the columns. A key that is not a column (`"id": 7`) goes with the row and comes back
  in `on_select(table, row)`: keep the index of the DataFrame there, and find the whole row again with
  `df.loc[row["id"]]`.
- **A column formats its numbers: `number_format`** (`{"key": "price", "number_format": {"style": "currency",
  "currency": "USD"}}` shows 1200 as "$1,200.00"), and it still sorts by the number. A number you formatted in Python
  (`df["price"].map("{:,.2f}".format)`) sorts as a text; other values are shown as text.
- A value must be a text, a number, `True` / `False` or `None`. A date of pandas is not: write it as a text first
  (`df["day"].dt.strftime("%Y-%m-%d")`), or the line of the table tells you `a Timestamp can not go to the page`.
- A missing value (`NaN`, and an infinite one) is shown empty. To show something else, fill it first:
  `df.fillna("-")` or `df.fillna(0)`.
- **`SmartTable`** makes only the rows that are seen, so a big DataFrame stays fast: 100000 rows were drawn 1.6 s
  after their cell ran (JupyterLab on a Mac). It has a filter box and sorting on its titles. Give it a `height` in px:
  it draws its rows by it. **`DataTable`** is for up to a few hundred rows: its columns fit their texts.

### Filter and select

```python
from ozdenui_jupyter import App, HGroup, Label, SelectBox, SmartTable, VGroup
import pandas as pd

COLORS = {"light": {"page": "#F4F5F7", "soft": "#5A6270"}, "dark": {"page": "#1C1C1B", "soft": "#9AA3B5"}}
ALL_CITIES = "All cities"
sales = pd.DataFrame({
    "city": ["London", "Paris", "Berlin", "London", "Paris", "Rome", "Berlin", "Rome", "London", "Paris"],
    "product": ["Tea", "Coffee", "Tea", "Cake", "Tea", "Coffee", "Cake", "Tea", "Coffee", "Cake"],
    "units": [120, 85, 64, 40, 99, 70, 52, 33, 91, 27],
    "price": [2.5, 3.2, 2.4, 4.75, 2.6, 3.1, 4.5, 2.55, 3.3, 4.6],
})
sales["total"] = sales["units"] * sales["price"]
COLUMNS = [{"key": "city", "title": "City"}, {"key": "product", "title": "Product"},
           {"key": "units", "title": "Units", "type": "integer"}, {"key": "price", "title": "Price"},
           {"key": "total", "title": "Total"}]
view = {}

def start(page):
    colors = COLORS[page.app.theme]
    page.color = colors["page"]
    with VGroup(gap=10, padding=16, align="left top"):
        with HGroup(height=44, gap=12, align="left center"):
            cities = [ALL_CITIES] + sorted(sales["city"].unique())
            view["city"] = SelectBox(options=cities, value=ALL_CITIES, width=180, on_change=show_rows)
            view["count"] = Label(text="", font_size=13, text_color=colors["soft"])
        view["table"] = SmartTable(columns=COLUMNS, rows=[], height=300, on_select=show_row)
        view["detail"] = Label(text="Click a row.", font_size=14, height=24)
    show_rows()

def rows_of(frame):
    """The rows of the table: the prices as texts, and the index of the DataFrame as "id"."""
    shown = frame.assign(price=frame["price"].map("{:.2f}".format), total=frame["total"].map("{:,.2f}".format))
    rows = shown.to_dict("records")
    for row, index in zip(rows, frame.index):
        row["id"] = index
    return rows

def show_rows():
    city = view["city"].value
    frame = sales if city == ALL_CITIES else sales[sales["city"] == city]
    view["table"].rows = rows_of(frame)
    view["count"].text = f"{len(frame)} sales, {frame['units'].sum()} units"

def show_row(table, row):
    sale = sales.loc[row["id"]]
    view["detail"].text = f"{sale['units']} × {sale['product']} in {sale['city']}: {sale['total']:,.2f}"

App(start, title="Sales", size=("100%", 460))
```

- The DataFrame stays as it is; the table gets a copy made for the eye. Filtering is pandas: the app only shows the
  result (`table.rows = ...`).
- `examples/dataframe.ipynb` has a search, a filter and the detail of a row; `examples/dashboard.ipynb` puts a table,
  a chart and a few numbers together.

## Charts: GraphBox

```python
by_city = sales.groupby("city")["total"].sum()
GraphBox(type="bar", labels=list(by_city.index), values=by_city, format_value="{:,.0f}")
```

- `type`: `"line"`, `"area"`, `"bar"`, `"pie"`, `"doughnut"`, `"radar"`, `"scatter"`, `"bubble"`.
- **The values may be lists, numpy arrays or a pandas Series.** The labels are texts: `list(series.index)`, or
  `df["day"].dt.strftime("%d %b")` for dates.
- More lines or bars, one for each column: `datasets=[{"label": name, "data": df[name]} for name in ["Tea", "Coffee"]]`.
- A scatter of numpy: `data=[{"x": x, "y": y} for x, y in zip(xs.tolist(), ys.tolist())]`.
- `format_value` is a format text, not a function, because the page needs the text of a number while it draws:
  `"{}"`, `"{:.2f}"`, `"{:,}"`, `"{:,.0f} €"`, `"{:.1%}"`.
- Later: `graph.set_values([...])`, `graph.set_labels([...])`, `graph.set_type("line")`, `graph.add_value("Apr", 15)`.
  `on_click(graph, item)`: `item["label"]`, `item["value"]`.

### A live chart and a log

```python
from ozdenui_jupyter import App, GraphBox, LogView, VGroup, every
import random
import time

POINTS = 30
history = [round(20 + random.uniform(-3, 3), 1) for _ in range(12)]   # outside start(): it stays

def start(page):
    with VGroup(gap=12, padding=16):
        chart = GraphBox(type="area", title_text="Temperature", labels=[""] * len(history), values=history,
                         curve="smooth", show_points=False, max_count=POINTS, format_value="{:.1f}°",
                         width="100%", height=220)
        log = LogView(fill=True)
    every(1000, lambda: measure(chart, log))

def measure(chart, log):
    value = round(20 + random.uniform(-3, 3), 1)
    history.append(value)
    del history[:-POINTS]                               # the chart keeps POINTS values: the list too
    chart.add_value(time.strftime("%H:%M:%S"), value)   # after POINTS values the oldest goes
    if value > 22:
        log.warn(f"Warm: {value}°")
    else:
        log.info(f"{value}°")

App(start, title="A sensor", size=("100%", 480))
```

- `max_count` keeps the last values of a chart that grows; `every()` set in `start()` is set again when the page is
  made again.
- `examples/charts.ipynb` has bars you can click, a doughnut and a chart of a DataFrame.

## Plots of matplotlib

An `ImageView` shows a figure of matplotlib, and `view.set_image(figure)` puts a new one in its place. A new picture of
the same size keeps the zoom and does not blink, so a plot can follow a slider:

```python
from ozdenui_jupyter import App, HGroup, ImageView, Label, Slider, VGroup
from matplotlib.figure import Figure
import numpy as np

PLOT = {"light": {"ground": "#FFFFFF", "ink": "#30343B", "line": "#2A78D6"},
        "dark": {"ground": "#1C1C1B", "ink": "#D8DCE3", "line": "#7FB6DE"}}
view = {"frequency": 3}

def start(page):
    view["colors"] = PLOT[page.app.theme]
    page.color = view["colors"]["ground"]
    with VGroup(gap=10, padding=16, align="left top"):
        with HGroup(height=36, gap=12, align="left center"):
            Label(text="Frequency", font_size=14)
            Slider(value=view["frequency"], min_value=1, max_value=10, step=1, width=240, on_change_end=change)
            view["number"] = Label(text=str(view["frequency"]), font_size=14, bold=True)
        view["plot"] = ImageView(width="100%", fill=True, show_toolbar=False)
    draw()

def change(slider):
    view["frequency"] = int(slider.value)
    view["number"].text = str(view["frequency"])
    draw()

def draw():
    colors = view["colors"]
    figure = Figure(figsize=(8, 3), dpi=100, facecolor=colors["ground"])
    axes = figure.add_subplot(facecolor=colors["ground"])
    x = np.linspace(0, 2 * np.pi, 400)
    axes.plot(x, np.sin(view["frequency"] * x), color=colors["line"], linewidth=2)
    axes.tick_params(colors=colors["ink"])
    for edge in axes.spines.values():
        edge.set_color(colors["ink"])
    view["plot"].set_image(figure)

App(start, title="A plot", size=("100%", 420))
```

- **Make the figures with `matplotlib.figure.Figure`**, not with `pyplot`. A `Figure` belongs only to your code: it
  is gone when you drop it, and pyplot, the state every cell of the notebook shares, never sees it.
- With `pyplot` (`fig, ax = plt.subplots()`), call `plt.close(fig)` after `set_image(fig)`. Else pyplot keeps every
  figure the app makes in that shared state, one more at every move of the slider, until something closes them.
- `on_change_end` draws when the slider is let go; `on_change` draws while it moves (a plot that takes long to make
  falls behind the hand).
- Give the plot the colors of the theme, as here: a white plot in a dark app is a hole of light.
- `examples/plot_explorer.ipynb` has more sliders and a choice of plots.

## Pictures

A picture may be a file path, bytes, a Pillow image, a matplotlib figure or an address:

```python
Icon(width=48, height=48, picture="logo.png")              # a file of the kernel
view = ImageView(height=400, image=Image.open("photo.jpg"))  # a Pillow image: zoom with the wheel, drag to move
view.set_image(open("scan.png", "rb").read())              # bytes
```

- A path is a path of the kernel (chapter 6): a picture of the person comes through a `FilePicker`.
- A picture goes to the page in the call, through the connection of the kernel: a big one takes its time when the
  kernel is far away. Make it smaller in Python first (`image.thumbnail((800, 800))`).
- `picture_address(picture)` gives the address of a picture once, for a picture you show many times.

### A gallery made in Python

```python
from ozdenui_jupyter import App, ItemList, VGroup
from PIL import Image, ImageOps

COLORS = [("Sea", "#0B3D60", "#5FB7E5"), ("Sand", "#8A5A20", "#F2D49B"), ("Forest", "#123B1E", "#7CC47F"),
          ("Rose", "#5A1030", "#F29BB8"), ("Night", "#101020", "#6A6AD0"), ("Sun", "#7A3000", "#FFC04D")]

def tile(dark, light):
    """A picture of Pillow: a soft light from the top."""
    ground = Image.linear_gradient("L").resize((240, 160))
    return ImageOps.colorize(ground, black=light, white=dark)

pictures = [{"text": name, "icon_file": tile(dark, light)} for name, dark, light in COLORS]

def start(page):
    with VGroup(padding=16):
        ItemList(items=pictures, layout="grid", style_name="gallery", width="100%", fill=True)

App(start, title="Gallery", size=("100%", 420))
```

`ItemList(layout="grid", style_name="gallery")` shows many pictures as tiles (in a dark app its dark twin).
`examples/photos.ipynb` shows the photos of a folder.

## Logs: LogView

```python
log = LogView(height=300)
log.info("Reading the file")
log.success("Done")
log.error("The file is not there")
log.capture_print()                                     # print() goes into it (and the errors, as errors)
logging.getLogger().addHandler(log.logging_handler())   # and the logging module
```

- What a function of the app prints already goes under the app (chapter 10); `capture_print()` sends it into the
  `LogView` instead, where it is part of the app.
- The view follows the last line until the reader scrolls up. A text is never read as HTML.

## Texts, JSON and code

| | |
|---|---|
| `MarkdownView(text="# A report\n\nSome **bold** words")` | `view.append_text(piece)` adds to the end: the answer of an AI as it comes; `view.load_file("notes.md")` |
| `JsonView(value=data, height=400, on_select=fn)` | any value, a million items too; a click tells the path: `view.selected_path_text` (`users[0].name`), `view.selected_value` |
| `JsonEditor(value=rows, height=360, on_change=fn)` | a list or a dict of JSON written in a table; `on_change(editor, value)` gets the whole value |
| `CodeEditor(value="x = 1", language="python", height=300, on_change=fn)` | Python, JavaScript, JSON, HTML, CSS, SQL, Bash; `editor.value` |
| `ChatView(empty_text="Ask something", on_send=answer)` | a conversation with an AI: `on_send(chat, text)`; an answer is Markdown: `key = chat.add_message(role="assistant")`, then `chat.append_text(key, piece)` |
| `WebView(html=df.to_html(), height=300)` | an HTML text with its scripts: a pandas table, a chart of plotly (`fig.to_html()`) |

- A Markdown text is never read as HTML and no script of it runs. `![A plot](plot.png)` reads a file of the kernel;
  a figure of matplotlib goes in as `f"![A plot]({picture_address(figure)})"`.
- A `JsonEditor` takes JSON data only (texts, numbers, True / False, None, lists and dicts): a date is refused, as the
  `json` module does.
- The pieces of an answer of a `ChatView` may come from a background job (`run_in_background`): the app keeps working
  (`examples/chat.ipynb`).
- `examples/documents.ipynb` shows the views of texts.

## A later cell, new data

The app goes on after its cell, and a later cell may change it: the objects are Python objects, and the commands go to
the page in order.

```python
# a later cell, under the app of "Filter and select": a new sale, and the app shows it
from ozdenui_jupyter import call_soon

sales.loc[len(sales)] = ["Madrid", "Tea", 80, 2.7, 216.0]
call_soon(show_rows)                        # a function of the app, on the thread of the app
view["detail"].text = "Madrid is new."      # an object changes at once
```

- **Change objects directly** (`label.text = ...`, `table.rows = ...`, `chart.set_values(...)`), or give a function
  of the app to **`call_soon(fn)`**: it runs on the app thread, one at a time with the clicks.
- **Read what Python keeps**: `select.value`, `table.rows`, `field.text`, `slider.value`. A value the docstring says it
  asks the page for (`table.selected_row` of a `SmartTable`, `editor.value` of a `CodeEditor`) works only in the
  functions of the app, as `measure()` does.
- **A long cell may drive the app**: a loop that sets `bar.value = ...` at every step shows each step at once (the
  progress of a calculation). Meanwhile the clicks of the app wait for the cell. `examples/long_cell.ipynb`.
- **Run All** works: `App(...)` runs `start()` before its cell goes on, so `view["detail"]` is there for the next
  cells (chapter 4, "Run All" tells the one case of a dark notebook).
- A cell runs once; to follow data that keeps changing, put a timer in the app (`every()`), or a job in
  `run_in_background()`.

## Next

[Chapter 9: Your own component](09-your-own-component.md).
