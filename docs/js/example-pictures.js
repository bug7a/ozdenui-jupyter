/* Bismillah */

/*

example-pictures.js - the site of OzdenUI for Jupyter

The lists of pictures of the page, filled by hand as the pictures come (tools/make_images.py makes them and writes their
sizes into IMAGE_SIZES, js/image-sizes.js; a name that is not there yet is left out by the page).
- EXAMPLE_NOTEBOOKS: the examples the page shows (the key of an example in TEXTS.examples: the name of its notebook in
  examples/ of the package), in the order of TEXTS.examples. Add a key when its notebook is there and passes
  (checks/run_all.py of the package); the title of the section counts them.
- EXAMPLE_PICTURES: the examples whose card shows a picture (images/<key>.webp). A card of an example that is not here
  shows the name of its notebook on a calm ground. Add a key when tools/make_images.py made its picture and it looks
  right.
- HERO_PICTURES: the slides at the top of the page, in their order (one size: tools/make_images.py HERO_NOTEBOOK,
  hero-notebook and hero-notebook-dark). A picture that is not made yet is left out.
- DARK_PICTURES: the picture of "The look of the notebook" in Components: the first one that is made.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const EXAMPLE_NOTEBOOKS = [
    "counter", "greeting", "todo", "form", "calculator", "dialogs", "files", "upload", "long_cell", "gallery",
    "dataframe", "charts", "plot_explorer", "dashboard", "chat", "documents", "minimal_theme", "game", "photos", "paint",
];

const EXAMPLE_PICTURES = [
    "counter", "greeting", "todo", "form", "calculator", "dialogs", "files", "upload", "long_cell", "gallery",
    "dataframe", "charts", "plot_explorer", "dashboard", "chat", "documents", "minimal_theme", "game", "photos", "paint",
];

// file: the title of the frame (the notebook); picture: its name in images/
const HERO_PICTURES = [
    { file: "examples/counter.ipynb", picture: "hero-notebook" },
    { file: "examples/counter.ipynb", picture: "hero-notebook-dark" },
];

const DARK_PICTURES = ["gallery-dark", "counter-dark"];
