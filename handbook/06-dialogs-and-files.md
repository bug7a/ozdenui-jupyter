# 6. Dialogs, messages and files

## Dialogs return their answer

A dialog in OzdenUI is a function call that returns the answer, as `input()` does:

```python
if Dialog.confirm("The file will be deleted.", title="Delete it?", confirm_text="Delete", danger=True):
    delete_the_file()

name = Dialog.prompt("A name for the folder:", value="Photos")    # the text, or None (cancelled)
choice = Dialog.ask("Save the changes?", buttons=["Save", "Don't save", "Cancel"])   # the text of the button, or None
Dialog.alert("The copy is done.", title="Done")
```

- **A dialog works in the functions of the app**: `start()`, an event, a timer, a job of `run_in_background()`. The
  app keeps working while your code waits: other events and timers run, a clock keeps ticking. Only the function that
  asked waits for the answer.
- **Not in a cell.** The answer of the person comes through the kernel, and the kernel waits for the cell to end, so
  a cell can not wait for it (chapter 4). Put the question in a function of the app: a button that asks.
- `danger=True` draws the confirm button as a delete. `Dialog.ask()` makes the first button the main one.
- Escape or a click outside is "no": `False` for `confirm()`, `None` for the others.
- The dialog covers the app, not the notebook: it is as large as the app in its cell.

### A list with three questions

```python
from ozdenui_jupyter import App, Dialog, HGroup, ItemList, SmartButton, Toast, VGroup

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
names = ["sales.csv", "stock.csv", "orders.csv", "notes.txt"]
view = {}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=12, padding=20, align="left top"):
        with HGroup(hug=True, gap=8):
            SmartButton(text="Rename", on_click=rename)
            SmartButton(text="Sort", on_click=sort)
            SmartButton(text="Delete", tone="orange", on_click=delete)
        view["list"] = ItemList(items=names, width=320, fill=True)

def chosen_name():
    """The name selected in the list, or None (a toast asks for one)."""
    selected = view["list"].selected
    if not selected:
        Toast.warning("Choose a file in the list first.")
        return None
    return selected[0]["text"]

def rename():
    name = chosen_name()
    if name is None:
        return
    new_name = Dialog.prompt("A new name:", title="Rename", value=name)
    if not new_name:
        return
    names[names.index(name)] = new_name
    view["list"].set_items(names)
    Toast.success(f"{name} is {new_name} now.")

def sort():
    order = Dialog.ask("Sort the files by:", buttons=["Name", "Length", "Cancel"])
    if order == "Name":
        names.sort()
    elif order == "Length":
        names.sort(key=len)
    view["list"].set_items(names)

def delete():
    name = chosen_name()
    if name and Dialog.confirm(f"{name} goes away.", title="Delete it?", confirm_text="Delete", danger=True):
        names.remove(name)
        view["list"].set_items(names)

App(start, title="Files", size=("100%", 460))
```

`examples/dialogs.ipynb` shows every dialog and toast.

## Short messages: Toast

```python
Toast.success("Saved.")
Toast.error("Could not save the file.", title="Error")
Toast.warning("The disk is almost full.")
Toast.info("3 new messages", duration=0)      # ms; 0 stays until it is closed
```

A toast comes in a corner of the app and goes by itself. It never waits, so a cell may show one too: it goes to the app
made last.

## Bubbles: Tooltip

```python
Tooltip(target=save_button, text="Saves the file")             # under the mouse
bubble = Tooltip.show(save_button, "Saved.", time=2000)          # at the button now, for 2 s
```

A popover is a bubble that stays and holds objects; your function makes them each time it opens:

```python
def make_filters():
    CheckBox(text="Only the new ones")
    CheckBox(text="With a picture")

filters = Tooltip.popover(filter_button, make_filters)   # a click on the button opens and closes it
filters.close()                                           # also: filters.open(), filters.is_open
```

`position` (`"top"`, `"bottom"`, `"left"`, `"right"`) places a tooltip; `side` does the same for `show()` and
`popover()`.

## A cover while it works: LoadingScreen

```python
from ozdenui_jupyter import App, Label, LoadingScreen, VGroup, run_in_background
import time

view = {}

def start(page):
    with VGroup(gap=8):
        Label(text="Orders this month", font_size=15)
        view["result"] = Label(text="…", font_size=40, bold=True)
    view["loading"] = LoadingScreen(title_text="Sales", message_text="Reading the orders…")
    run_in_background(read_orders)

def read_orders():
    for step in range(1, 6):
        time.sleep(0.4)                              # a slow job: a download, a big file
        view["loading"].set_progress(step / 5)       # 0 to 1: a bar under the spinner
    view["result"].text = "1,204"
    view["loading"].close()                          # it fades out

App(start, title="Loading", size=("100%", 260))
```

- The screen covers the whole app (`cover=box`: only that box). `set_message(text)` changes its text, `open()` shows it
  again.
- The job runs on a thread of its own, so the app stays alive under the cover (chapter 4).

## Files: two computers

A notebook has two computers, even when they are the same one:

- **the computer of the person**, where the browser runs and the notebook is shown;
- **the computer of the kernel**, where Python runs.

With JupyterLab on your own computer they are the same computer. In Colab, on a server of a school or a company, they
are far apart: a path in your code is always a path of the kernel, and the browser can not give Python a path of the
person's computer. So there are three ways for a file:

| | the file is on | in Python you get |
|---|---|---|
| `FilePicker` | the computer of the person | a copy of it on the kernel: `file["path"]` |
| `open_file()`, `save_file()`, `choose_folder()` | the computer of the kernel | a real path, or `None` |
| `download(data, name)` | the computer of the kernel (or in memory) | nothing: the browser saves it for the person |

### The files of the person: FilePicker

`FilePicker` is a place to drop files on, or to click for the dialog of the browser. Every file comes to the kernel with
its bytes; then your function runs:

```python
from ozdenui_jupyter import App, FilePicker, ItemList, SmartButton, VGroup, download
import csv

view = {"summary": []}

def start(page):
    with VGroup(gap=12, padding=20, align="left top"):
        FilePicker(accept=".csv", multiple=True, title_text="Drop CSV files here", width="100%", on_change=read_files)
        view["list"] = ItemList(items=view["summary"], empty_text="No file yet.", width="100%", fill=True)
        SmartButton(text="Download the summary", on_click=give_summary)

def read_files(picker):
    view["summary"] = []
    for file in picker.files:
        with open(file["path"], newline="", encoding="utf-8") as opened:
            rows = sum(1 for _row in csv.reader(opened)) - 1      # without the line of the titles
        view["summary"].append({"text": file["name"], "description": f"{rows} rows, {file['size_text']}"})
    view["list"].set_items(view["summary"])

def give_summary():
    lines = [f"{item['text']}: {item['description']}" for item in view["summary"]]
    download("\n".join(lines), "summary.txt")

App(start, title="CSV files", size=("100%", 440))
```

- A file is a dict: `name`, `path`, `size`, `size_text`, `type`, `extension`, `last_modified`. `picker.paths` is only
  the paths.
- **`file["path"]` is a copy on the computer of the kernel**, in a folder of its own: `open()`, `pd.read_csv()` and
  `Image.open()` read it. The folder is removed when the kernel stops: copy a file you want to keep
  (`shutil.copy(file["path"], "data/")`).
- `on_change(picker)` runs when every new file has come. A big file takes its time: the bytes go from the browser to the
  kernel, over the internet when the kernel is far away.
- `accept=".pdf,.txt"` or `"image/*"`; `max_size` (bytes) and `max_files`: what does not pass goes to
  `on_error(picker, errors)` and never comes to the kernel.
- `multiple=True` adds to the list; without it a new file takes the place of the old one. `directory=True`: a click
  chooses a folder, and its files come. `picker.remove_file(0)` and `picker.clear()` change the list;
  `picker.add_paths([...])` adds files that are already on the computer of the kernel.
- **The browser opens its dialog only after a click of the person.** A click on the picker always works;
  `picker.open()` from your code works only right after a click (in the function of a button), never from a timer or a
  cell.
- `title_text`, `description_text`: its texts; `icon_file`: a picture of yours in the place of its icon.

`examples/upload.ipynb` reads a CSV file with pandas and gives back a new one.

### The files of the kernel: open_file, save_file, choose_folder

These three show a dialog **inside the app**: a card with the folders and the files of the computer of the kernel. They
return a real path, so `open()` and `pathlib` work on it:

```python
path = open_file(file_types=("Images (*.png;*.jpg)", "All files (*.*)"))  # a path, or None
paths = open_file(multiple=True)                                          # a list, or None
target = save_file(file_name="report.csv", file_types=("CSV (*.csv)",))   # where to save, or None
folder = choose_folder(directory="data")                                  # a folder, or None
```

- The dialog starts in the folder of the kernel (usually the folder of the notebook); `directory=` starts it elsewhere.
- `save_file()` asks before it replaces a file that is there.
- Like every dialog, they work in the functions of the app, not in a cell (a cell gets a clear error).
- On a server they show the files of the server: the person sees only what the kernel can read.

### A small editor

```python
from ozdenui_jupyter import App, Dialog, HGroup, SmartButton, TextAreaField, Toast, VGroup, open_file, save_file
from pathlib import Path

GROUND = {"light": "#F4F5F7", "dark": "#1C1C1B"}
FILE_TYPES = ("Text files (*.txt;*.md)", "All files (*.*)")
view = {"path": None}

def start(page):
    page.color = GROUND[page.app.theme]
    with VGroup(gap=12, padding=20, align="left top"):
        with HGroup(hug=True, gap=8):
            SmartButton(text="Open", on_click=open_note)
            SmartButton(text="Save", tone="cyan", on_click=save_note)
            SmartButton(text="Clear", tone="orange", on_click=clear_note)
        view["note"] = TextAreaField(title_text="Note", width="100%", height=240)

def open_note():
    path = open_file(file_types=FILE_TYPES)
    if not path:
        return
    view["note"].text = Path(path).read_text(encoding="utf-8")
    view["path"] = path
    view["note"].title_text = Path(path).name

def save_note():
    path = view["path"] or save_file(file_name="note.txt", file_types=FILE_TYPES)
    if not path:
        return
    Path(path).write_text(view["note"].text, encoding="utf-8")
    view["path"] = path
    Toast.success("Saved.", title=Path(path).name)

def clear_note():
    if Dialog.confirm("The text in the app goes away.", title="Clear the note?", confirm_text="Clear", danger=True):
        view["note"].text = ""

App(start, title="Note", size=("100%", 380))
```

`examples/files.ipynb` has a tree of a folder of the kernel and the three dialogs.

### A file for the person: download

`download(data, name)` gives a file to the browser, which saves it on the computer of the person, as the download of a
web page does:

```python
download(df.to_csv(index=False), "report.csv")     # a text (saved as UTF-8)
download("results/plot.png")                       # a file of the kernel, by its path: it keeps its name
download(buffer.getvalue(), "plot.png")            # bytes
```

- `data` is a path (a text or a `pathlib.Path`), bytes or a text. A text that is the path of a file that is there is
  read as that file.
- The name is the name of the file for the person; the browser may ask where to save it, or put it into its Downloads
  folder.
- It works in a function of the app and in a cell (the app made last gives it).

## Next

[Chapter 7: Looks](07-looks.md): the theme of the notebook, the minimal look and your colors.
