/* Bismillah */

/*

texts.js - the site of OzdenUI for Jupyter

The texts of the page in English and Turkish (the same keys). TEXTS.fill(text) writes the facts of CONFIG into
{version}, {python}, {classes}, {components}, {tested}, {license}.
The examples (examples: key, title, text) are the notebooks of the package; which of them are there and which have a
picture is in js/example-pictures.js.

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
        pageTitle: "OzdenUI for Jupyter – Modern apps in a notebook cell, in plain Python",
        pageDescription: "OzdenUI for Jupyter shows an app in the output of a notebook cell: boxes, texts, buttons, tables, charts and the ready components of basic.js, written in plain Python. No JavaScript, no HTML, no CSS.",
        languageButton: "TR",
        languageHint: "Türkçe",
        nav: { code: "Code", why: "Why", components: "Components", examples: "Examples", start: "Start" },
        navBasicJs: "basic.js",
        navHandbook: "Handbook",
        navComponents: "Components of basic.js",
        menu: "Menu",
        copy: "Copy",
        copied: "The code is copied.",
        copyFailed: "The code could not be copied.",

        // HERO
        heroEyebrow: "v{version} · experimental · Python {python}+ · tried in {tested}", // WHY  : on a phone "tried in ..." goes to the second line together
        heroTitle: "Modern apps in a notebook cell, in plain Python", // WHY  : the line breaks before "in", not after it
        heroLead: "Write the app in Python: boxes, texts, buttons, tables and charts appear in the output of the cell and keep working while you go on with the notebook. Only Python: no JavaScript, no HTML, no CSS.",
        heroPrimary: "Get started",
        heroSecondary: "See the examples",
        heroFacts: ["{classes} components with a Python class", "all {components} of basic.js by name", "the classes of OzdenUI for Python", "{license}"],
        heroSlidesLabel: "The examples in JupyterLab",
        heroShotAlts: {
            "hero-notebook": "JupyterLab with examples/counter.ipynb: the cell of the counter and, under it, its app: the number 0 and two buttons, − and +.",
            "hero-notebook-dark": "The same notebook in JupyterLab Dark: the app took the dark look by itself.",
        },
        installSoon: "Not on PyPI yet: install it from its source (see Start).",

        // CODE
        codeEyebrow: "THE CELL IS THE APP",
        codeTitle: "A counter in one cell",
        codeLead: "Groups place the objects for you, and a function given to a button runs in Python, in the kernel, when it is clicked.",
        codePoints: [
            { title: "with blocks", text: "The objects of a with block go into its group: the shape of the code is the shape of the app." },
            { title: "Values in Python", text: "count.text is read in Python, with no question to the page. Setting it changes the app at once." },
            { title: "The app goes on", text: "Its events and timers run after the cell. A later cell can read its values and change it; running its cell again makes it again." },
        ],
        codeShotAlt: "The app of the counter in the output of its cell: the number 0 and two buttons, − and +.",
        codeShotTitle: "the output of the cell",

        // WHY
        whyEyebrow: "WHY",
        whyTitle: "One package, its own frame, easy to read",
        why: [
            { icon: "feather", title: "One package", text: "basic.js and its components come inside, and anywidget shows the app. A component goes to the page only when the app uses it, so a far kernel sends little." },
            { icon: "layout", title: "An app in its own frame", text: "Each app is a page of its own in the output of its cell: basic.js has the whole page, and the notebook around it stays as it is." },
            { icon: "code", title: "Code that reads like the app", text: "with blocks for groups, the names of basic.js, values read back without asking the page. What the app prints goes under it; an error names your cell and line." },
            { icon: "grid", title: "Components ready", text: "{classes} components have a Python class: buttons, fields, lists, a table, a chart, dialogs. All {components} of basic.js work with Component()." },
        ],

        // COMPONENTS
        componentsEyebrow: "COMPONENTS",
        componentsTitle: "Ready components, Python classes",
        componentsLead: "Each one takes its params in snake_case and a Python function for a callback. Its state is kept in Python: box.checked, select.value, table.rows, so a later cell reads it too.",
        componentsDarkTitle: "The look of the notebook, by itself",
        componentsDarkText: "theme=\"auto\" (the default) takes the theme of the notebook: in JupyterLab Dark every component takes its dark look, the dialogs and the page too. theme=\"dark\" or \"light\" fixes it; page.app.set_theme() changes it while the app runs.",
        componentsDarkShotAlts: {
            "gallery-dark": "The gallery in JupyterLab Dark: buttons, check boxes, a list and a table on dark cards.",
            "counter-dark": "The counter in JupyterLab Dark: the same code, the dark look.",
        },
        components: [
            { name: "SmartButton", text: "The default button: a text, an icon, a waiting clock." },
            { name: "TextField", text: "A text field with a title and warnings. EmailField, PasswordField and NumberField are made from it." },
            { name: "UrlField, PhoneField", text: "An address with its protocol, a phone number in its mask; CurrencyField writes an amount in groups of three." },
            { name: "TextAreaField", text: "A text of more lines." },
            { name: "SearchInput", text: "A search box with a clear button; a text at every change." },
            { name: "CheckBox", text: "A check with its label." },
            { name: "Toggle", text: "An on / off switch." },
            { name: "RadioButton", text: "One choice of a group." },
            { name: "SelectBox", text: "A drop-down list, with search." },
            { name: "Slider, RangeSlider", text: "A number on a thin bar with a round knob, or a range with two knobs. SliderField is a number in the shape of a field." },
            { name: "Stepper", text: "A number with - and + buttons. A typed number too." },
            { name: "DatePicker", text: "A date from a calendar. TimePicker and ColorPicker are the same kind of field." },
            { name: "FilePicker", text: "A place to drop files, or a click for the dialog of the browser. The files come to the kernel: each one has a path there." },
            { name: "ProgressBar, StepBar", text: "The progress of a job, from a background job or a later cell too; and the steps of a job in a row." },
            { name: "ItemList", text: "A list to choose from, or a gallery of pictures." },
            { name: "SortableList", text: "A list whose order the user changes: drag a row, or Space and the arrows. Your items come back in the new order." },
            { name: "SmartTable", text: "A table of any size, a DataFrame too: 100000 rows stay fast. Sorting and a filter." },
            { name: "TreeView", text: "A tree of nodes: a folder is read when it opens." },
            { name: "Tabs", text: "Pages in one app." },
            { name: "Accordion", text: "Sections that fold, one or more open. A closed one keeps its objects." },
            { name: "GridGroup", text: "Objects in columns and rows: a form, the keys of a calculator." },
            { name: "GraphBox", text: "Charts with no other library: line, bar, pie, radar, scatter. A Series or an array of numpy as it is." },
            { name: "LogView", text: "The output of your program in colored lines; print() and logging go into it." },
            { name: "ImageView", text: "A picture or a matplotlib plot, with a zoom. A plot drawn again does not blink." },
            { name: "Canvas", text: "Lines, shapes, texts and pictures, each with a key: a click finds it, a drag moves it, a pen draws free lines." },
            { name: "MarkdownView, JsonView", text: "A text in Markdown: a report, or the answer of an AI as it comes. And a value as a tree: the path of a row, a list of a million items." },
            { name: "JsonEditor", text: "A list or a dict of JSON written in a table: rows, columns, switches, a JSON view, undo. The whole value comes to Python." },
            { name: "ChatView", text: "A conversation with an AI: bubbles, answers in Markdown that come piece by piece, three dots while one is waited for, Send and Stop." },
            { name: "WebView", text: "A web page or an HTML text with its scripts: a plotly chart, a folium map, a table of pandas." },
            { name: "MenuBar, ToolBar", text: "File, Edit, View with submenus, and the row of small buttons under them. What does not fit goes into a menu." },
            { name: "StatusBar, Splitter", text: "A short message at the bottom of the app; and two areas with a line between them: a drag changes their sizes." },
            { name: "CodeEditor", text: "Line numbers and colors for seven languages. A big file stays fast." },
            { name: "ContextMenu, Tooltip", text: "A menu on a right click. A hint under the mouse, a bubble at an object, a popover that holds objects." },
            { name: "Dialog, Toast", text: "Dialogs that return their answer, and a short message in a corner." },
        ],
        componentsOthersTitle: "And the others of basic.js",
        componentsOthersText: "All {components} components of basic.js come in the package. One without a Python class works by its name: its file goes to the page with the first command that needs it.",
        componentsShotAlt: "The app of the gauge: a ring that shows 72%, with the word Disk under the number.",

        // YOUR OWN COMPONENT
        ownEyebrow: "YOUR OWN COMPONENTS",
        ownTitle: "A component of your own, in plain Python",
        ownLead: "A class that makes its objects in a with block is a component: use it again and again, change it with its methods, keep it in a .py file next to the notebook. No JavaScript is needed.",
        ownPoints: [
            { title: "A class and a with block", text: "Its objects go into its group, and the class keeps them: <code>self.box</code>, <code>self.title</code>." },
            { title: "Methods change it", text: "<code>card.set_title()</code> changes its title, as the <code>setX()</code> methods of the components of basic.js do." },
            { title: "A file to share", text: "Put it in <code>card.py</code> next to the notebook, then <code>from card import Card</code> in any cell that needs it." },
        ],
        ownShotAlt: "The app of the cards: three white cards, Sales, Stock and Orders, each with a text and an Open button. The first one was clicked: its title says Opened.",

        // DIALOGS
        dialogsEyebrow: "DIALOGS",
        dialogsTitle: "A dialog that returns its answer",
        dialogsLead: "Dialog.confirm() waits for the answer and returns it, like input(). The app keeps working meanwhile: timers run and the page is drawn.",
        dialogsPoints: [
            "alert, confirm, prompt, and ask with your own buttons",
            "in the functions of the app: a click, a timer, a background job",
            "in a cell it is a clear error: the answer comes through the kernel, which is busy with that cell",
        ],
        dialogsShotAlt: "A dialog over the app asks 'Replace it?' with the buttons Cancel and Replace.",

        // EXAMPLES
        examplesEyebrow: "EXAMPLES",
        examplesTitle: "{count} example notebooks", // {count}: the examples that are there, in words (numberWords)
        numberWords: { 10: "Ten", 11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen", 16: "Sixteen", 17: "Seventeen", 18: "Eighteen", 19: "Nineteen", 20: "Twenty", 21: "Twenty-one", 22: "Twenty-two", 23: "Twenty-three", 24: "Twenty-four", 25: "Twenty-five" },
        examplesLead: "In the examples folder of the source. Each one is checked in a real JupyterLab: a test runs all its cells, then clicks and types as a person would.",
        examplesNoPicture: "Its picture comes soon.",
        examples: [
            { key: "counter", title: "Counter", text: "A number and two buttons: the smallest app." },
            { key: "greeting", title: "Greeting", text: "A TextField read in Python; Enter or a button." },
            { key: "todo", title: "To do", text: "Add, tick and delete the done ones with a question; a later cell adds a task." },
            { key: "form", title: "A sign-up form", text: "Text, e-mail, password, phone and number fields, a drop-down list, a date and check boxes; Send checks them." },
            { key: "calculator", title: "Calculator", text: "The keys in a GridGroup; the keys of the keyboard work too." },
            { key: "dialogs", title: "Dialogs", text: "A dialog returns its answer, like input(); toasts and a tooltip." },
            { key: "files", title: "Files of the kernel", text: "open_file(), save_file() and choose_folder() in a dialog of the app; Download gives the text to the browser." },
            { key: "upload", title: "Upload a CSV", text: "A CSV dropped on the app comes to the kernel; pandas cleans it, and Download CSV gives it back." },
            { key: "long_cell", title: "A long cell", text: "The loop of a cell moves the bar of the app while the cell runs; then the same work in run_in_background()." },
            { key: "gallery", title: "Gallery", text: "Every component in one app, a tab for each group; it draws itself again in the other theme." },
            { key: "dataframe", title: "A DataFrame", text: "A pandas DataFrame in a SmartTable: a filter, sorting, a click on a row; later cells change the data." },
            { key: "charts", title: "Charts", text: "A line, bars and a doughnut from a DataFrame, and a live chart fed by a timer." },
            { key: "plot_explorer", title: "Plot explorer", text: "Sliders draw a new matplotlib Figure into an ImageView at every change." },
            { key: "dashboard", title: "A dashboard", text: "Four numbers, a chart and a table that a timer changes; a later cell sets a number." },
            { key: "chat", title: "A chat", text: "A ChatView with a made-up assistant; a later cell asks it too." },
            { key: "documents", title: "Documents", text: "One dict as a Markdown report, a JSON tree, an editor and its text: a change shows on every tab." },
            { key: "minimal_theme", title: "The minimal look", text: "Fields, choices and a table in the minimal look, in an accent color: App(style=\"minimal\", accent=...)." },
            { key: "game", title: "A game", text: "Catch the dots: boxes in places of their own, the arrow keys and a timer." },
            { key: "photos", title: "Photos", text: "Pictures made with Pillow in a gallery; a click opens one large." },
            { key: "paint", title: "Paint", text: "A Canvas with pens and widths, Undo, and Save as a download." },
        ],

        // WHERE IT FITS
        fitEyebrow: "WHERE IT FITS",
        fitTitle: "Data apps, teaching, dashboards",
        fitGoodTitle: "A good choice for",
        fitGood: [
            "a small app over your data: a table to filter, a plot to explore with sliders",
            "teaching Python with something to see and to click",
            "a dashboard in a notebook, kept up to date by a timer",
            "people who already use basic.js or OzdenUI for Python",
        ],
        fitOtherTitle: "Something else is better for",
        fitOther: [
            "a window of its own on the desktop: OzdenUI for Python, with the same classes",
            "a web application for many users: a web framework",
            "one slider over one function: interact() of ipywidgets is shorter",
            "a notebook read without a kernel (GitHub, nbviewer): there the app shows only its name",
        ],
        fitNote: "OzdenUI is small on purpose. When it is not enough, these are good choices.",
        filesTitle: "Files: two computers",
        filesText: "The browser of the person and the kernel can be two computers (Colab, a server). Each way has its function:",
        filesPoints: [
            "<code>FilePicker</code> brings the files the person drops or chooses to the kernel: <code>file[\"path\"]</code> is a copy there, so <code>open()</code> and <code>pd.read_csv()</code> read it",
            "<code>open_file()</code>, <code>save_file()</code> and <code>choose_folder()</code> show the files of the kernel in a dialog of the app",
            "<code>download(data, \"report.csv\")</code> gives a file to the browser, which saves it for the person",
        ],

        // START
        startEyebrow: "GET STARTED",
        startTitle: "Three steps",
        steps: [
            { title: "Install", textOnPypi: "One package, in a terminal or in a cell of Colab. It brings anywidget, which shows the app in the output of a cell.", textSoon: "Not on PyPI yet. Until then, install it from its source folder, in a virtual environment, with JupyterLab (on Windows: <code>.venv\\Scripts\\activate</code>). It brings anywidget, which shows the app in the output of a cell." },
            { title: "Write start(page) in a cell", text: "Make the objects of the app in it. Groups place them; a function runs on a click. The last line of the cell, App(start), shows the app." },
            { title: "Run the cell", text: "Shift + Enter: the app appears under the cell and goes on working. A later cell can change it; running its cell again makes it again." },
        ],
        startHandbook: "Then the handbook: from the first app to a component of your own, in English and Turkish.",
        readHandbook: "Read the handbook", // the hero and the end of Start: a verb, as the other buttons
        agentsTitle: "With an AI assistant",
        agentsText: "OzdenUI is new, so an assistant does not know it yet. One command writes its rules (the layout, the events, the cells, the components, the mistakes to avoid) into AGENTS.md of your project, where an assistant reads them. And look takes a picture of the app of a notebook without Jupyter, so the assistant can see what it made.",
        startNote: "Python {python}+. Tried in {tested} (macOS, Chrome). Made for VS Code and Colab too, through anywidget: not tried there yet.",

        // FOOTER
        footerText: "OzdenUI for Jupyter is open source under the {license} license.",
        footerMade: "This page is built with basic.js. Developed with the help of Claude Code (Anthropic).",

    },

    tr: {

        htmlLang: "tr",
        pageTitle: "OzdenUI for Jupyter – Düz Python ile defter hücresinde modern uygulamalar",
        pageDescription: "OzdenUI for Jupyter, bir defter hücresinin çıktısında bir uygulama gösterir: kutular, metinler, düğmeler, tablolar, grafikler ve basic.js'in hazır bileşenleri, düz Python ile yazılır. JavaScript, HTML ve CSS yok.",
        languageButton: "EN",
        languageHint: "English",
        nav: { code: "Kod", why: "Neden", components: "Bileşenler", examples: "Örnekler", start: "Başlangıç" },
        navBasicJs: "basic.js",
        navHandbook: "El kitabı",
        navComponents: "basic.js bileşenleri",
        menu: "Menü",
        copy: "Kopyala",
        copied: "Kod kopyalandı.",
        copyFailed: "Kod kopyalanamadı.",

        // HERO
        heroEyebrow: "v{version} · deneysel · Python {python}+ · {tested} ile denendi",
        heroTitle: "Düz Python ile defter hücresinde modern uygulamalar",
        heroLead: "Uygulamayı Python ile yazın: kutular, metinler, düğmeler, tablolar ve grafikler hücrenin çıktısında görünür ve siz deftere devam ederken çalışmayı sürdürür. Yalnız Python: JavaScript yok, HTML yok, CSS yok.",
        heroPrimary: "Başlayın",
        heroSecondary: "Örneklere bakın",
        heroFacts: ["Python sınıfı olan {classes} bileşen", "basic.js'in {components} bileşeninin hepsi adıyla", "OzdenUI for Python'un sınıfları", "{license}"],
        heroSlidesLabel: "JupyterLab'da örnekler",
        heroShotAlts: {
            "hero-notebook": "JupyterLab'da examples/counter.ipynb: sayacın hücresi ve altında uygulaması: 0 sayısı ve iki düğme, − ve +.",
            "hero-notebook-dark": "Aynı defter JupyterLab Dark'ta: uygulama koyu görünüşünü kendiliğinden aldı.",
        },
        installSoon: "Henüz PyPI'da değil: kaynağından kurun (Başlangıç bölümü).",

        // CODE
        codeEyebrow: "HÜCRE UYGULAMANIN KENDİSİ",
        codeTitle: "Tek hücrede bir sayaç",
        codeLead: "Gruplar nesneleri sizin için yerleştirir; bir düğmeye verilen fonksiyon, düğmeye tıklanınca Python'da, çekirdekte çalışır.",
        codePoints: [
            { title: "with blokları", text: "Bir with bloğunun nesneleri grubuna girer: kodun şekli uygulamanın şeklidir." },
            { title: "Değerler Python'da", text: "count.text sayfaya sorulmadan Python'da okunur. Değiştirmek uygulamayı hemen değiştirir." },
            { title: "Uygulama sürer", text: "Olayları ve zamanlayıcıları hücreden sonra da çalışır. Sonraki bir hücre değerlerini okur ve onu değiştirir; hücresini yeniden çalıştırmak onu yeniden yapar." },
        ],
        codeShotAlt: "Sayacın uygulaması hücresinin çıktısında: 0 sayısı ve iki düğme, − ve +.",
        codeShotTitle: "hücrenin çıktısı",

        // WHY
        whyEyebrow: "NEDEN",
        whyTitle: "Tek paket, kendi çerçevesi, kolay okunan kod",
        why: [
            { icon: "feather", title: "Tek paket", text: "basic.js ve bileşenleri içinde gelir, uygulamayı anywidget gösterir. Bir bileşen sayfaya yalnız uygulama onu kullanınca gider; uzaktaki bir çekirdek az şey gönderir." },
            { icon: "layout", title: "Kendi çerçevesinde bir uygulama", text: "Her uygulama, hücresinin çıktısında kendi sayfasıdır: bütün sayfa basic.js'indir, çevresindeki defter olduğu gibi kalır." },
            { icon: "code", title: "Uygulama gibi okunan kod", text: "Gruplar için with blokları, basic.js'in adları, sayfaya sormadan okunan değerler. Uygulamanın yazdıkları altına gelir; bir hata hücrenizi ve satırınızı söyler." },
            { icon: "grid", title: "Hazır bileşenler", text: "{classes} bileşenin Python sınıfı var: düğmeler, alanlar, listeler, tablo, grafik, diyaloglar. basic.js'in {components} bileşeninin hepsi Component() ile çalışır." },
        ],

        // COMPONENTS
        componentsEyebrow: "BİLEŞENLER",
        componentsTitle: "Hazır bileşenler, Python sınıfları",
        componentsLead: "Her biri parametrelerini snake_case adlarıyla, geri çağrıları bir Python fonksiyonu olarak alır. Durumu Python'da tutulur: box.checked, select.value, table.rows; sonraki bir hücre de okur.",
        componentsDarkTitle: "Defterin görünüşü, kendiliğinden",
        componentsDarkText: "theme=\"auto\" (varsayılan) defterin temasını alır: JupyterLab Dark'ta her bileşen koyu görünüşünü alır, diyaloglar ve sayfa da. theme=\"dark\" ya da \"light\" onu sabitler; page.app.set_theme() uygulama çalışırken değiştirir.",
        componentsDarkShotAlts: {
            "gallery-dark": "JupyterLab Dark'ta galeri: koyu kartlarda düğmeler, onay kutuları, bir liste ve bir tablo.",
            "counter-dark": "JupyterLab Dark'ta sayaç: aynı kod, koyu görünüş.",
        },
        components: [
            { name: "SmartButton", text: "Varsayılan düğme: bir metin, bir ikon, bekleme saati." },
            { name: "TextField", text: "Başlıklı ve uyarılı metin alanı. EmailField, PasswordField ve NumberField ondan yapılır." },
            { name: "UrlField, PhoneField", text: "Protokolüyle bir adres, maskesinde bir telefon numarası; CurrencyField bir tutarı üçlü gruplarla yazar." },
            { name: "TextAreaField", text: "Birden çok satırlık metin." },
            { name: "SearchInput", text: "Temizleme düğmeli arama kutusu; her değişiklikte metni verir." },
            { name: "CheckBox", text: "Etiketiyle bir onay kutusu." },
            { name: "Toggle", text: "Açma-kapama düğmesi." },
            { name: "RadioButton", text: "Bir grubun seçeneklerinden biri." },
            { name: "SelectBox", text: "Aramalı açılır liste." },
            { name: "Slider, RangeSlider", text: "İnce çubukta yuvarlak düğmeli sayı ya da iki düğmeli aralık. SliderField, alan şeklinde bir sayıdır." },
            { name: "Stepper", text: "- ve + düğmeli sayı. Yazarak da girilir." },
            { name: "DatePicker", text: "Takvimden tarih. TimePicker ve ColorPicker aynı türden alanlar." },
            { name: "FilePicker", text: "Dosya bırakılan bir yer ya da tıklayınca tarayıcının dosya diyaloğu. Dosyalar çekirdeğe gelir: her birinin orada bir yolu olur." },
            { name: "ProgressBar, StepBar", text: "Bir işin ilerleyişi, arka plandaki işten ya da sonraki bir hücreden de; bir de işin adımları bir satırda." },
            { name: "ItemList", text: "Seçim yapılan bir liste ya da resim galerisi." },
            { name: "SortableList", text: "Sırasını kullanıcının değiştirdiği bir liste: bir satırı sürükleyin ya da Boşluk ve oklarla taşıyın. Öğeleriniz yeni sırasıyla geri gelir." },
            { name: "SmartTable", text: "Her boyutta tablo, bir DataFrame de: 100000 satırda bile hızlı. Sıralama ve süzme." },
            { name: "TreeView", text: "Düğümlerden bir ağaç: klasör açılınca okunur." },
            { name: "Tabs", text: "Bir uygulamada birkaç sayfa." },
            { name: "Accordion", text: "Katlanan bölümler, biri ya da birkaçı açık. Kapalı olan nesnelerini korur." },
            { name: "GridGroup", text: "Sütun ve satırlarda nesneler: bir form, hesap makinesinin tuşları." },
            { name: "GraphBox", text: "Başka kütüphanesiz grafikler: çizgi, çubuk, pasta, radar, dağılım. Bir Series ya da numpy dizisi olduğu gibi." },
            { name: "LogView", text: "Programınızın çıktısı renkli satırlarla; print() ve logging oraya gider." },
            { name: "ImageView", text: "Yakınlaştırmalı resim ya da matplotlib grafiği. Yeniden çizilen grafik yanıp sönmez." },
            { name: "Canvas", text: "Çizgi, şekil, yazı ve resim, her biri bir anahtarla: tıklama onu bulur, sürükleme taşır, kalem serbest çizer." },
            { name: "MarkdownView, JsonView", text: "Markdown metni: bir rapor ya da gelirken yapay zekâ cevabı. Bir de değeri ağaç olarak gösterir: satırın yolu, bir milyon öğelik liste." },
            { name: "JsonEditor", text: "Bir tabloda yazılan JSON listesi ya da sözlüğü: satırlar, sütunlar, anahtarlar, JSON görünümü, geri alma. Değerin bütünü Python'a gelir." },
            { name: "ChatView", text: "Bir yapay zekâyla konuşma: balonlar, parça parça gelen Markdown cevaplar, beklenirken üç nokta, Gönder ve Durdur." },
            { name: "WebView", text: "Bir web sayfası ya da betikleriyle bir HTML metni: bir plotly grafiği, bir folium haritası, bir pandas tablosu." },
            { name: "MenuBar, ToolBar", text: "Dosya, Düzenle, Görünüm, alt menülerle; altında küçük düğmeler. Sığmayan menüye girer." },
            { name: "StatusBar, Splitter", text: "Uygulamanın altında kısa mesaj; bir de aralarında çizgi olan iki alan: sürükleyince boyutları değişir." },
            { name: "CodeEditor", text: "Yedi dil için satır numaraları ve renkler. Büyük dosyada bile hızlı." },
            { name: "ContextMenu, Tooltip", text: "Sağ tıkla menü. Fare altında ipucu, bir nesnenin yanında baloncuk, içinde nesne tutan açılır kutu." },
            { name: "Dialog, Toast", text: "Cevabını döndüren diyaloglar ve köşede kısa bir mesaj." },
        ],
        componentsOthersTitle: "Ve basic.js'in ötekileri",
        componentsOthersText: "basic.js'in {components} bileşeninin hepsi pakette. Python sınıfı olmayan bir bileşen adıyla çalışır: dosyası, onu gerektiren ilk komutla sayfaya gider.",
        componentsShotAlt: "Göstergenin uygulaması: %72 gösteren bir halka, sayının altında Disk yazıyor.",

        // YOUR OWN COMPONENT
        ownEyebrow: "KENDİ BİLEŞENİNİZ",
        ownTitle: "Düz Python ile kendi bileşeniniz",
        ownLead: "Nesnelerini bir with bloğunda yapan bir sınıf bir bileşendir: tekrar tekrar kullanılır, kendi yöntemleriyle değişir, defterin yanında bir .py dosyasında durur. JavaScript gerekmez.",
        ownPoints: [
            { title: "Bir sınıf ve bir with bloğu", text: "Nesneleri grubuna girer, sınıf da onları tutar: <code>self.box</code>, <code>self.title</code>." },
            { title: "Yöntemlerle değişir", text: "<code>card.set_title()</code> başlığını değiştirir; basic.js bileşenlerinin <code>setX()</code> yöntemleri gibi." },
            { title: "Paylaşılan bir dosya", text: "Defterin yanındaki <code>card.py</code> dosyasına koyun, onu gereken her hücrede <code>from card import Card</code> yazın." },
        ],
        ownShotAlt: "Kartların uygulaması: üç beyaz kart (Sales, Stock, Orders), her birinde bir metin ve bir Open düğmesi. İlkine tıklandı: başlığı Opened oldu.",

        // DIALOGS
        dialogsEyebrow: "DİYALOGLAR",
        dialogsTitle: "Cevabını döndüren bir diyalog",
        dialogsLead: "Dialog.confirm() cevabı bekler ve input() gibi döndürür. Uygulama bu sırada çalışmaya devam eder: zamanlayıcılar çalışır, sayfa çizilir.",
        dialogsPoints: [
            "alert, confirm, prompt ve kendi düğmelerinizle ask",
            "uygulamanın fonksiyonlarında: bir tıklama, bir zamanlayıcı, bir arka plan işi",
            "bir hücrede açık bir hata verir: cevap, o hücreyle meşgul olan çekirdekten geçer",
        ],
        dialogsShotAlt: "Uygulamanın üstünde bir diyalog 'Replace it?' diye soruyor; Cancel ve Replace düğmeleri var.",

        // EXAMPLES
        examplesEyebrow: "ÖRNEKLER",
        examplesTitle: "{count} örnek defter",
        numberWords: { 10: "On", 11: "On bir", 12: "On iki", 13: "On üç", 14: "On dört", 15: "On beş", 16: "On altı", 17: "On yedi", 18: "On sekiz", 19: "On dokuz", 20: "Yirmi", 21: "Yirmi bir", 22: "Yirmi iki", 23: "Yirmi üç", 24: "Yirmi dört", 25: "Yirmi beş" },
        examplesLead: "Kaynağın examples klasöründe. Her biri gerçek bir JupyterLab'da denenir: bir test bütün hücrelerini çalıştırır, sonra bir kişi gibi tıklar ve yazar.",
        examplesNoPicture: "Resmi yakında.",
        examples: [
            { key: "counter", title: "Sayaç", text: "Bir sayı ve iki düğme: en küçük uygulama." },
            { key: "greeting", title: "Selam", text: "Python'da okunan bir TextField; Enter ya da düğme." },
            { key: "todo", title: "Yapılacaklar", text: "Ekle, işaretle, bitenleri sorarak sil; sonraki bir hücre bir iş ekler." },
            { key: "form", title: "Bir kayıt formu", text: "Metin, e-posta, parola, telefon ve sayı alanları, açılır liste, tarih ve onay kutuları; Send onları denetler." },
            { key: "calculator", title: "Hesap makinesi", text: "Tuşlar bir GridGroup'ta; klavyenin tuşları da çalışır." },
            { key: "dialogs", title: "Diyaloglar", text: "Bir diyalog cevabını input() gibi döndürür; toast'lar ve bir ipucu." },
            { key: "files", title: "Çekirdeğin dosyaları", text: "Uygulamanın bir diyaloğunda open_file(), save_file() ve choose_folder(); Download metni tarayıcıya verir." },
            { key: "upload", title: "Bir CSV yükleme", text: "Uygulamaya bırakılan CSV çekirdeğe gelir; pandas onu temizler, Download CSV geri verir." },
            { key: "long_cell", title: "Uzun bir hücre", text: "Bir hücrenin döngüsü, hücre çalışırken uygulamanın çubuğunu yürütür; sonra aynı iş run_in_background() ile." },
            { key: "gallery", title: "Galeri", text: "Her bileşen tek uygulamada, her grup bir sekmede; kendini öbür temada yeniden çizer." },
            { key: "dataframe", title: "Bir DataFrame", text: "Bir SmartTable'da pandas DataFrame'i: süzme, sıralama, satıra tıklama; sonraki hücreler veriyi değiştirir." },
            { key: "charts", title: "Grafikler", text: "Bir DataFrame'den çizgi, çubuklar ve halka, bir de zamanlayıcının beslediği canlı grafik." },
            { key: "plot_explorer", title: "Grafik gezgini", text: "Kaydırıcılar her değişiklikte bir ImageView'a yeni bir matplotlib Figure çizer." },
            { key: "dashboard", title: "Bir pano", text: "Bir zamanlayıcının değiştirdiği dört sayı, bir grafik ve bir tablo; sonraki bir hücre bir sayıyı koyar." },
            { key: "chat", title: "Bir sohbet", text: "Uydurma bir yardımcıyla bir ChatView; sonraki bir hücre de ona soru sorar." },
            { key: "documents", title: "Belgeler", text: "Tek bir sözlük: Markdown raporu, JSON ağacı, bir düzenleyici ve metni; bir değişiklik her sekmede görünür." },
            { key: "minimal_theme", title: "Minimal görünüm", text: "Alanlar, seçimler ve bir tablo, vurgu renginde minimal görünümle: App(style=\"minimal\", accent=...)." },
            { key: "game", title: "Bir oyun", text: "Noktaları yakala: kendi yerindeki kutular, ok tuşları ve bir zamanlayıcı." },
            { key: "photos", title: "Fotoğraflar", text: "Pillow ile çizilmiş resimler bir galeride; tıklanan büyük açılır." },
            { key: "paint", title: "Çizim", text: "Kalemleri ve kalınlıklarıyla bir Canvas, Geri al ve indirilen bir resim olarak Kaydet." },
        ],

        // WHERE IT FITS
        fitEyebrow: "NEREDE UYGUN",
        fitTitle: "Veri uygulamaları, öğretim, panolar",
        fitGoodTitle: "İyi bir seçim",
        fitGood: [
            "verinizin üstünde küçük bir uygulama için: süzülen bir tablo, kaydırıcılarla gezilen bir grafik",
            "görecek ve tıklayacak bir şeyle Python öğretmek için",
            "bir zamanlayıcının güncel tuttuğu, defterde bir pano için",
            "zaten basic.js ya da OzdenUI for Python kullananlar için",
        ],
        fitOtherTitle: "Başka bir şey daha iyi",
        fitOther: [
            "masaüstünde kendi penceresi için: aynı sınıflarla OzdenUI for Python",
            "çok kullanıcılı bir web uygulaması için: bir web çatısı",
            "tek bir fonksiyonun üstünde tek bir kaydırıcı için: ipywidgets'in interact()'i daha kısa",
            "çekirdeksiz okunan bir defter için (GitHub, nbviewer): orada uygulama yalnız adını gösterir",
        ],
        fitNote: "OzdenUI bilerek küçük. Yetmediğinde bunlar iyi seçimler.",
        filesTitle: "Dosyalar: iki bilgisayar",
        filesText: "Kişinin tarayıcısı ile çekirdek iki ayrı bilgisayar olabilir (Colab, bir sunucu). Her yönün kendi fonksiyonu var:",
        filesPoints: [
            "<code>FilePicker</code> kişinin bıraktığı ya da seçtiği dosyaları çekirdeğe getirir: <code>file[\"path\"]</code> oradaki bir kopyadır, <code>open()</code> ve <code>pd.read_csv()</code> onu okur",
            "<code>open_file()</code>, <code>save_file()</code> ve <code>choose_folder()</code> çekirdeğin dosyalarını uygulamanın bir diyaloğunda gösterir",
            "<code>download(data, \"report.csv\")</code> tarayıcıya bir dosya verir, tarayıcı onu kişi için kaydeder",
        ],

        // START
        startEyebrow: "BAŞLANGIÇ",
        startTitle: "Üç adım",
        steps: [
            { title: "Kurun", textOnPypi: "Tek paket; bir terminalde ya da Colab'ın bir hücresinde. Uygulamayı hücrenin çıktısında gösteren anywidget'ı da getirir.", textSoon: "Henüz PyPI'da değil. O zamana kadar kaynak klasöründen, bir sanal ortama, JupyterLab ile kurun (Windows'ta: <code>.venv\\Scripts\\activate</code>). Uygulamayı hücrenin çıktısında gösteren anywidget'ı da getirir." },
            { title: "Bir hücreye start(page) yazın", text: "Uygulamanın nesnelerini içinde yapın. Gruplar onları yerleştirir; tıklanınca bir fonksiyon çalışır. Hücrenin son satırı App(start) uygulamayı gösterir." },
            { title: "Hücreyi çalıştırın", text: "Shift + Enter: uygulama hücrenin altında görünür ve çalışmayı sürdürür. Sonraki bir hücre onu değiştirebilir; hücresini yeniden çalıştırmak onu yeniden yapar." },
        ],
        startHandbook: "Sonra el kitabı: ilk uygulamadan kendi bileşeninize, İngilizce ve Türkçe.",
        readHandbook: "El kitabını okuyun",
        agentsTitle: "Bir yapay zekâ yardımcısıyla",
        agentsText: "OzdenUI yeni, bu yüzden yardımcılar onu henüz bilmez. Tek bir komut, kurallarını (yerleşim, olaylar, hücreler, bileşenler, kaçınılacak hatalar) projenizin AGENTS.md dosyasına yazar; yardımcı onları oradan okur. look da bir defterin uygulamasının resmini Jupyter'siz çeker: yardımcı yaptığını görebilir.",
        startNote: "Python {python}+. {tested} ile denendi (macOS, Chrome). anywidget sayesinde VS Code ve Colab için de yapıldı: oralarda henüz denenmedi.",

        // FOOTER
        footerText: "OzdenUI for Jupyter, {license} lisansı ile açık kaynaktır.",
        footerMade: "Bu sayfa basic.js ile yapılmıştır. Claude Code (Anthropic) yardımıyla geliştirildi.",

    },

};

TEXTS.fill = function (text) {
    const tested = (SITE.lang == "tr") ? CONFIG.testedInTr : CONFIG.testedIn;
    return String(text)
        .replace(/\{version\}/g, CONFIG.version)
        .replace(/\{python\}/g, CONFIG.pythonVersion)
        .replace(/\{classes\}/g, CONFIG.componentClasses)
        .replace(/\{components\}/g, CONFIG.componentCount)
        .replace(/\{tested\}/g, tested)
        .replace(/\{license\}/g, CONFIG.license);
};
