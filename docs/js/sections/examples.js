/* Bismillah */

/*

examples.js - the site of OzdenUI for Jupyter

The example notebooks of the source that are there (EXAMPLE_NOTEBOOKS of js/example-pictures.js): the picture of the app
(when its key is in EXAMPLE_PICTURES and the picture is made; else the name of the notebook), its name, one line, its file.
On a wide screen the rows hold three cards each. What does not fill them goes in rows of two, at the top and at the end: no card is alone.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const ExamplesSection = function () {

    const T = SITE.T;

    SITE.startSection({ key: "examples", color: SITE.BG_SOFT });

        const examples = ExamplesSection.shown();

        SITE.sectionIntro(T.examplesEyebrow, ExamplesSection.title(examples.length), T.examplesLead);

        SITE.startGrid();
            examples.forEach(function (example, index) {
                ExamplesSection.card(example, ExamplesSection.isWide(index, examples.length));
            });
        SITE.endGrid();

    SITE.endSection();

};

ExamplesSection.ROW_COUNT = 3; // the cards of a row
ExamplesSection.WIDE_ROW_COUNT = 2; // the cards of a wide row
ExamplesSection.WIDE_CARDS_BY_REST = [0, 4, 2]; // by what is left over rows of three: how many cards go in wide rows
ExamplesSection.PICTURE_RATIO = 0.62; // the height of the picture area to its width
ExamplesSection.PICTURE_PADDING = 18;
ExamplesSection.PICTURE_GROUND = "#E4E6EA"; // cool, as the pages of the apps

ExamplesSection.isWide = function (index, count) {
    const wideCards = ExamplesSection.WIDE_CARDS_BY_REST[count % ExamplesSection.ROW_COUNT];
    const wideAtTop = Math.min(wideCards, ExamplesSection.WIDE_ROW_COUNT);
    const wideAtEnd = wideCards - wideAtTop;
    return (index < wideAtTop || index >= count - wideAtEnd) ? 1 : 0;
};

// The examples whose notebook is there (EXAMPLE_NOTEBOOKS of js/example-pictures.js), in the order of the texts
ExamplesSection.shown = function () {
    return SITE.T.examples.filter(function (example) { return EXAMPLE_NOTEBOOKS.indexOf(example.key) > -1; });
};

// The title with the count in words ("Fourteen example notebooks"); a count with no word: its number
ExamplesSection.title = function (count) {
    const T = SITE.T;
    const word = T.numberWords[count] || String(count);
    return T.examplesTitle.replace("{count}", word);
};

// Has the example a picture? (in the list and made)
ExamplesSection.hasPicture = function (key) {
    return EXAMPLE_PICTURES.indexOf(key) > -1 && SHOTS.has(key);
};

// The place of a picture that is not made yet: a notebook, its name and a short line (in the group of the picture)
ExamplesSection.noPicture = function (key) {
    SITE.icon("notebook", SITE.TEXT_FAINT, 34, 1.6);
    SITE.label(key + ".ipynb", { fontSize: 14, textColor: SITE.TEXT_SOFT });
    that.elem.style.fontFamily = SITE.MONO;
    SITE.label(SITE.T.examplesNoPicture, { fontSize: 12, textColor: SITE.TEXT_FAINT });
};

// GROUP: The card of an example
ExamplesSection.card = function (example, wide) {

    const L = SITE.L;
    const width = wide ? L.columns(2) : L.columns(3);
    const innerWidth = width - 2; // WHY: the border of the card (1 px on each side)
    const pictureHeight = Math.round(innerWidth * ExamplesSection.PICTURE_RATIO);
    const pad = ExamplesSection.PICTURE_PADDING;

    SITE.startCard({ width: width, gap: 0, padding: 0 });

        // GROUP: The picture, whole, on a calm ground (the apps have other ratios)
        VGroup({ width: innerWidth, height: pictureHeight, align: "center center", gap: 10, color: ExamplesSection.PICTURE_GROUND });
        that.clipContent = 0;
        that.elem.style.flexShrink = "0";
            if (ExamplesSection.hasPicture(example.key)) {
                SHOTS.thumbnail(example.key, example.title, innerWidth - pad * 2, pictureHeight - pad * 2);
            } else {
                ExamplesSection.noPicture(example.key);
            }
        endGroup();

        // GROUP: The words
        VGroup({ width: "100%", height: "auto", align: "left top", gap: 8, padding: L.mobile ? 18 : 22 });
            SITE.h3(example.title);
            SITE.text(example.text, "100%", 0, 14);
            const file = SITE.chip("examples/" + example.key + ".ipynb", { mono: 1, fontSize: 12, color: "rgba(0, 0, 0, 0.05)", textColor: SITE.TEXT_SOFT });
            file.elem.style.marginTop = "4px";
        endGroup();

    SITE.endCard();

};
