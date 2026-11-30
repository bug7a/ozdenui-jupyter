/* Bismillah */

/*

fit.js - the site of OzdenUI for Jupyter (Where it fits)

An honest place for the library: what it is good for, and what other tools are better for. Then the files of the two
computers (the browser of the person and the kernel): the words and their points next to the code (SAMPLES.files).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const FitSection = function () {

    const L = SITE.L;
    const T = SITE.T;

    SITE.startSection({ key: "fit" });

        SITE.sectionIntro(T.fitEyebrow, T.fitTitle);

        SITE.startGrid();
            FitSection.card(T.fitGoodTitle, T.fitGood, "check", SITE.RUN);
            FitSection.card(T.fitOtherTitle, T.fitOther, "arrow", SITE.TEXT_SOFT);
        SITE.endGrid();

        SITE.text(T.fitNote, Math.min(700, L.content), 0, 15);
        that.elem.style.textAlign = "center";
        that.elem.style.alignSelf = "center";
        that.elem.style.marginTop = (L.mobile ? 4 : 10) + "px";

        FitSection.files();

    SITE.endSection();

};

// GROUP: Files: two computers (the words on the left, the code on the right; one under the other on a phone and a tablet)
FitSection.files = function () {

    const L = SITE.L;
    const T = SITE.T;
    const columnWidth = L.stacked ? L.content : L.columns(2);

    HGroup({ width: "100%", height: "auto", align: "center top", gap: L.gap, wrap: 1 });
    that.clipContent = 0;
    that.elem.style.marginTop = (L.mobile ? 28 : 48) + "px";

        VGroup({ width: columnWidth, height: "auto", align: "left top", gap: 14 });
        that.clipContent = 0;
            SITE.iconBadge("download");
            SITE.h3(T.filesTitle);
            that.fontSize = L.mobile ? 20 : 24;
            SITE.text(T.filesText, "100%", 0, 16);
            T.filesPoints.forEach(function (point) {
                HGroup({ width: "100%", height: "auto", align: "left top", gap: 10 });
                    SITE.icon("check", SITE.RUN, 17, 2.4);
                    that.elem.style.marginTop = "4px"; // WHY: in the middle of the first line of the text
                    SITE.text(point, "auto", 0, 15);
                    that.elem.style.flex = "1 1 0";
                    that.elem.style.minWidth = "0";
                endGroup();
            });
        endGroup();

        SITE.codePanel({ title: "In [1]:", code: SAMPLES.files, language: "py", width: columnWidth });

    endGroup();

};

// GROUP: A card with a title and a list (an icon before each line)
FitSection.card = function (title, lines, iconName, iconColor) {

    const L = SITE.L;
    const width = L.columns(2);
    const ICON_SIZE = 17;
    const ICON_TOP = 4; // (a line of 15 px text is about 25 px high)

    SITE.startCard({ width: width, gap: 14, hover: 0 });

        SITE.h3(title);

        lines.forEach(function (line) {
            HGroup({ width: "100%", height: "auto", align: "left top", gap: 10 });
                SITE.icon(iconName, iconColor, ICON_SIZE, 2.4);
                that.elem.style.marginTop = ICON_TOP + "px"; // WHY: in the middle of the first line of the text
                SITE.text(line, "auto", 0, 15);
                that.elem.style.flex = "1 1 0";
                that.elem.style.minWidth = "0";
            endGroup();
        });

    SITE.endCard();

};
