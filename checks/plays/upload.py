# Bismillah
"""upload.py - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The play of examples/upload.ipynb: data/sales.csv chosen in the FilePicker (its bytes go to the kernel), the cleaned
rows in the table and the summary, then Download CSV (the file of the browser is read back).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0
"""

import csv
import io
from pathlib import Path

CLEAN_ROWS = 18  # sales.csv has 20 rows: one with empty cells and one repeated
DOWNLOAD_SECONDS = 15


def play(notebook):
    app = notebook.app()
    app.wait_text("No file yet.")
    sales = Path(notebook.jupyter.root) / "data" / "sales.csv"
    app.frame.set_input_files("input[type=file]", str(sales))
    app.wait_text(f"sales.csv: {CLEAN_ROWS} rows, 5 columns")
    app.wait_text("2 empty or repeated rows removed. Totals: units 133, amount 1,674.75")
    app.wait_text("Water bottle")

    with notebook.page.expect_download(timeout=DOWNLOAD_SECONDS * 1000) as download:
        app.click_text("Download CSV")
    if download.value.suggested_filename != "cleaned.csv":
        raise AssertionError(f"the download is named {download.value.suggested_filename}")
    rows = list(csv.DictReader(io.StringIO(Path(download.value.path()).read_text(encoding="utf-8"))))
    regions = {row["region"] for row in rows}
    if len(rows) != CLEAN_ROWS or regions != {"North", "South", "East", "West"}:
        raise AssertionError(f"cleaned.csv has {len(rows)} rows, regions {sorted(regions)}")
