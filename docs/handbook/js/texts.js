/* Bismillah */

/*

texts.js - the site of OzdenUI for Jupyter (the handbook page)

The texts of the page in English and Turkish (the same keys). The chapters come from the Markdown files.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const TEXTS = {

    en: {
        htmlLang: "en",
        siteTitle: "OzdenUI for Jupyter Handbook",
        pageTitle: "OzdenUI for Jupyter – The Handbook",
        pageDescription: "Learn OzdenUI for Jupyter step by step: the first app in a notebook cell, objects, layout, events and cells, components, dialogs and files, looks, data and pictures, and a component of your own. Short chapters for people who know Python.",
        languageButton: "TR",
        languageHint: "Türkçe",

        // HEADER
        searchPlaceholder: "Search the handbook",
        searchHint: "Press / to search",
        searchEmpty: "Nothing found for \"{query}\"",
        searchKeys: "↑ ↓ to move · Enter to open · Esc to close",
        menu: "Menu",
        closeMenu: "Close the menu",
        navSite: "OzdenUI for Jupyter",
        navSiteHint: "The page of the package",
        navGithub: "GitHub",

        // SIDEBAR GROUPS
        groups: {
            start: "Start here",
            basics: "The basics",
            components: "Components and looks",
            more: "Further",
        },

        // ARTICLE
        onThisPage: "On this page",
        previous: "Previous",
        next: "Next",
        loading: "Loading the handbook…",
        loadError: "The handbook could not be loaded.",
        fileProtocol: "The chapters are read with fetch, which does not work when the page is opened as a file (file://). Open this folder with a web server, for example VS Code Live Server.",
        retry: "Try again",
        noChapters: "The chapters of the handbook are being written. Until they are here, the page of the package shows the code of a first app.",
        openSite: "The page of the package",

        // CODE BLOCKS
        copy: "Copy",
        copied: "The code is copied.",
        copyFailed: "The code could not be copied.",

        // FOOTER
        footerText: "OzdenUI for Jupyter is open source (Apache 2.0). This page is made with basic.js and reads the handbook from its Markdown files; the same files are in the handbook folder of the package.",
    },

    tr: {
        htmlLang: "tr",
        siteTitle: "OzdenUI for Jupyter El Kitabı",
        pageTitle: "OzdenUI for Jupyter – El Kitabı",
        pageDescription: "OzdenUI for Jupyter'i adım adım öğrenin: bir defter hücresinde ilk uygulama, nesneler, yerleşim, olaylar ve hücreler, bileşenler, diyaloglar ve dosyalar, görünüm, veri ve resimler ve kendi bileşeniniz. Python bilenler için kısa bölümler.",
        languageButton: "EN",
        languageHint: "English",

        // HEADER
        searchPlaceholder: "El kitabında ara",
        searchHint: "Aramak için / tuşuna basın",
        searchEmpty: "\"{query}\" için bir sonuç yok",
        searchKeys: "↑ ↓ ile gezin · Enter ile açın · Esc ile kapatın",
        menu: "Menü",
        closeMenu: "Menüyü kapat",
        navSite: "OzdenUI for Jupyter",
        navSiteHint: "Paketin sayfası",
        navGithub: "GitHub",

        // SIDEBAR GROUPS
        groups: {
            start: "Buradan başlayın",
            basics: "Temeller",
            components: "Bileşenler ve görünüm",
            more: "İleri",
        },

        // ARTICLE
        onThisPage: "Bu sayfada",
        previous: "Önceki",
        next: "Sonraki",
        loading: "El kitabı yükleniyor…",
        loadError: "El kitabı yüklenemedi.",
        fileProtocol: "Bölümler fetch ile okunur; sayfa dosya olarak (file://) açıldığında bu çalışmaz. Bu klasörü bir web sunucusu ile açın, örneğin VS Code Live Server.",
        retry: "Tekrar dene",
        noChapters: "El kitabının bölümleri yazılıyor. Gelene kadar paketin sayfası ilk uygulamanın kodunu gösteriyor.",
        openSite: "Paketin sayfası",

        // CODE BLOCKS
        copy: "Kopyala",
        copied: "Kod kopyalandı.",
        copyFailed: "Kod kopyalanamadı.",

        // FOOTER
        footerText: "OzdenUI for Jupyter açık kaynaktır (Apache 2.0). Bu sayfa basic.js ile yapıldı ve el kitabını Markdown dosyalarından okur; aynı dosyalar paketin handbook klasöründedir.",
    },

};
