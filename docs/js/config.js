/* Bismillah */

/*

config.js - the site of OzdenUI for Jupyter

The values of the site in one place: the brand, the links, the facts and the state of the package.
The site is a copy of the site of OzdenUI for Python (the same theme, header and build), made true for Jupyter.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const CONFIG = {

    // *** BRAND:
    familySelf: "jupyter", // this site in the strip of the family (js/sections/family.js)
    brandName: "OzdenUI",
    logoFile: "assets/ozdenui-jupyter-dark.svg", // the logo of OzdenUI FOR JUPYTER (366 x 130), its version for the dark bar
    logoWidth: 366,  // the viewBox of the logo (a logo of another shape changes these two)
    logoHeight: 130,

    // *** PATHS: (relative to this page)
    rootPath: "./",
    imagesPath: "images/",

    // *** THE PACKAGE:
    packageName: "ozdenui-jupyter", // pip install ozdenui-jupyter, import ozdenui_jupyter
    version: "0.1.0",
    // false until the package is on PyPI: the page says to install from the source (no "pip install" that fails)
    isOnPypi: false,
    pypiURL: "https://pypi.org/project/ozdenui-jupyter/",
    githubURL: "https://github.com/bug7a/ozdenui-jupyter", // the repository (https://github.com/bug7a/ozdenui-jupyter; "": not opened yet, the GitHub button is hidden)
    pythonVersion: "3.9",

    // *** LINKS:
    basicjsURL: "https://bug7a.github.io/basic.js/", // the site of basic.js
    handbookURL: "handbook/", // the handbook of the package: a page of this site (handbook/index.htm); its language follows the page
    componentsURL: "https://bug7a.github.io/js-components/",
    authorURL: "https://bug7a.github.io/",

    // *** FACTS: (ozdenui-jupyter v0.1.0: its plan.md and the code)
    // the classes of ozdenui_jupyter that are components of the kit (components.py, Dialog, Toast: the same as OzdenUI for
    //     Python) and the names of web/components.js
    componentClasses: 53,
    componentCount: 88,
    // the versions it was tried in (plan.md, "Doğrulananlar")
    testedIn: "JupyterLab 4.5 and Notebook 7.5",
    testedInTr: "JupyterLab 4.5 ve Notebook 7.5",
    license: "Apache 2.0",

    // *** THE SECTIONS OF THE HEADER:
    navKeys: ["code", "why", "components", "examples", "start"],

    // *** LANGUAGE:
    defaultLanguage: "en", // "tr", "en"
    languageStorageKey: "bjsjupyter_lang",

    // *** SEO:
    // The published address of this page. "": not known yet (no canonical / hreflang / og:url until then).
    // When the site is published (https://bug7a.github.io/ozdenui-jupyter/), write it here or in the copy that is published.
    siteURL: "https://bug7a.github.io/ozdenui-jupyter/",
    ogImage: "assets/og-image.jpg", // the link preview: the first screen of the page at 1200 x 630 (test/screenshot.js --og)

    // *** BEHAVIOR:
    rebuildOnResizeDelay: 180, // ms: the page is built again when the width changes

};
