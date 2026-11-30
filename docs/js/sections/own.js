/* Bismillah */

/*

own.js - the site of OzdenUI for Jupyter (Your own component)

A component of your own in plain Python: the code of a Card class next to its app (after a click on its button) and
three points. The code is SAMPLES.own, which tools/make_images.py runs for the picture (images/card.webp).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const OwnSection = function () {

    const L = SITE.L;
    const T = SITE.T;
    const columnWidth = L.stacked ? L.content : L.columns(2);

    SITE.startSection({ key: "own", color: SITE.BG_SOFT });

        SITE.sectionIntro(T.ownEyebrow, T.ownTitle, T.ownLead);

        // GROUP: The code and its app (one under the other on a phone and a tablet)
        HGroup({ width: "100%", height: "auto", align: "center top", gap: L.gap, wrap: 1 });
        that.clipContent = 0;

            SITE.codePanel({ title: "In [1]:", code: SAMPLES.own, language: "py", width: columnWidth });

            // GROUP: The app and the points
            VGroup({ width: columnWidth, height: "auto", align: "center top", gap: L.mobile ? 20 : 28 });
            that.clipContent = 0;

                if (SHOTS.has("card")) {
                    SHOTS.window({ name: "card", title: "Cards", alt: T.ownShotAlt, width: OwnSection.pictureWidth(columnWidth) });
                }

                T.ownPoints.forEach(function (point) {
                    CodeSection.point(point.title, point.text, columnWidth);
                });

            endGroup();

        endGroup();

    SITE.endSection();

};

// The picture at most its own size (it is 2x): the cards stay the size they are in a notebook
OwnSection.pictureWidth = function (columnWidth) {
    return Math.min(columnWidth, Math.round(IMAGE_SIZES.card[0] / 2));
};
