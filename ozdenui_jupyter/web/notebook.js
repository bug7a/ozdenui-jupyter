/* Bismillah */

/*

notebook.js - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The view of an app in the output of a cell (a module of anywidget): a frame for the page of the app, a grip under it
that changes its height, and the lines the app prints. It carries the messages between the page and Python.
- From Python: boot (the files of a page), apply (commands), request (a question), reload (set_theme), active (which
  view draws the app), print (lines), download (a file for the browser).
- To Python: hello (a new view), ready (a page that can take commands), event, applied, reply, upload, gone (the view
  left the notebook).
- A frame made again (a cell moved in the notebook, set_theme) is a new page of the view: every message names its view
  and its page, and Python takes only the ones of the page it draws on.
WHY a frame: basic.js takes the whole page it runs in (its page object, its style); in a frame of its own each app has
its own page and leaves the notebook as it is.
WHY every message as a text into the frame and out of it: an object of another frame is not a plain object there
(its Object is another one), and a merge of the kit would take it for something else.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

const EARLY_PAGE_COLOR_PREFIX = "ozdenui-page-color:"; // bridge.js reads the ground of a new page from window.name
const BOOT_CACHE = "__ozdenuiJupyterBoot"; // the files of a page, kept for the other apps of the notebook
const MIN_HEIGHT = 120;
const MAX_LINES = 500;
const NO_KERNEL_MS = 6000;
const STARTING_TEXT_MS = 1500;
const LINK_LIFE_MS = 60000;
const DARK_LUMINANCE = 0.5; // a text lighter than this is the text of a dark notebook
const SCROLL_KEYS = ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", " ", "PageUp", "PageDown", "Home", "End"];
const PAGE_HTML = "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
    + "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>OzdenUI</title></head>"
    + "<body></body></html>";
const TEXTS = {
    starting: "Starting the app…",
    noKernel: "The app runs when its cell runs. (The kernel did not answer: run the cell again.)",
    closed: "This app was closed. Run its cell again to start it.",
    elsewhere: "This app is shown in another output.",
    noPage: "The page of the app could not start: ",
    output: "Output of the app",
    clear: "Clear",
};

let nextViewNumber = 1;

// *** PRIVATE FUNCTIONS:

const newViewId = function () {
    const random = Math.random().toString(36).slice(2, 8);
    return "v" + Date.now().toString(36) + "-" + (nextViewNumber++) + "-" + random;
};

const luminanceOf = function (cssColor) {
    const match = /rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/.exec(cssColor || "");
    if (!match) return null;
    const channel = function (value) {
        const part = Number(value) / 255;
        return (part <= 0.03928) ? part / 12.92 : Math.pow((part + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * channel(match[1]) + 0.7152 * channel(match[2]) + 0.0722 * channel(match[3]);
};

// The theme of the notebook around the app: JupyterLab and Notebook 7 tell it, VS Code too; elsewhere (Colab) the
// color of its text says it.
const isNotebookDark = function (el) {
    const body = document.body;
    const labTheme = body.dataset.jpThemeLight;
    if (labTheme === "false") return true;
    if (labTheme === "true") return false;
    const classes = body.classList;
    if (classes.contains("vscode-dark")) return true;
    if (classes.contains("vscode-high-contrast") && !classes.contains("vscode-high-contrast-light")) return true;
    if (classes.contains("vscode-light") || classes.contains("vscode-high-contrast-light")) return false;
    const luminance = luminanceOf(getComputedStyle(el).color);
    if (luminance !== null) return luminance > DARK_LUMINANCE;
    return !!(window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
};

const cachedBoot = function () {
    const cache = globalThis[BOOT_CACHE];
    return (cache && cache.key) ? cache : null;
};

const bytesOf = function (base64) {
    const text = atob(base64 || "");
    const bytes = new Uint8Array(text.length);
    for (let index = 0; index < text.length; index++) bytes[index] = text.charCodeAt(index);
    return bytes;
};

const makeElement = function (tag, className, parent) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (parent) parent.appendChild(element);
    return element;
};

// *** THE VIEW:

class AppView {

    constructor(model, el) {
        this.model = model;
        this.el = el;
        this.id = newViewId();
        this.pageNumber = 0;
        this.isReady = false;
        this.isElsewhere = false;
        this.files = null;
        this.frame = null;
        this.lines = [];
        this.timers = [];
        this.onMessage = this.onMessage.bind(this);
        this.onSize = this.onSize.bind(this);
        this.onTitle = this.onTitle.bind(this);
        this.onClosed = this.onClosed.bind(this);
        this.build();
        this.model.on("msg:custom", this.onMessage);
        this.model.on("change:width", this.onSize);
        this.model.on("change:height", this.onSize);
        this.model.on("change:title", this.onTitle);
        this.model.on("change:closed", this.onClosed);
        if (this.model.get("closed")) {
            this.onClosed();
            return;
        }
        const boot = cachedBoot();
        this.post({ t: "hello", view: this.id, have: boot ? boot.key : null });
        this.later(NO_KERNEL_MS, () => {
            if (!this.files) this.showPlate(TEXTS.noKernel);
        });
    }

    // *** DOM:

    build() {
        this.isDark = isNotebookDark(this.el);
        this.root = makeElement("div", "ozdenui-jupyter" + (this.isDark ? " is-dark" : ""), this.el);
        this.box = makeElement("div", "ozdenui-jupyter-box", this.root);
        const pageColor = this.model.get("page_color");
        if (pageColor) this.box.style.background = pageColor;
        this.plate = makeElement("div", "ozdenui-jupyter-plate", this.box);
        this.plateText = makeElement("div", "ozdenui-jupyter-plate-text", this.plate);
        if (this.model.get("resizable")) this.buildGrip();
        this.console = makeElement("div", "ozdenui-jupyter-console", this.root);
        const bar = makeElement("div", "ozdenui-jupyter-console-bar", this.console);
        makeElement("span", "", bar).textContent = TEXTS.output;
        const clear = makeElement("button", "ozdenui-jupyter-console-clear", bar);
        clear.type = "button";
        clear.textContent = TEXTS.clear;
        clear.addEventListener("click", () => this.clearLines());
        this.lineBox = makeElement("pre", "ozdenui-jupyter-console-lines", this.console);
        this.onSize();
        this.later(STARTING_TEXT_MS, () => {
            if (!this.isReady && !this.plate.classList.contains("is-shown")) this.showPlate(TEXTS.starting, "is-quiet");
        });
    }

    buildGrip() {
        const grip = makeElement("div", "ozdenui-jupyter-grip", this.root);
        grip.title = "Drag to change the height";
        makeElement("div", "ozdenui-jupyter-grip-mark", grip);
        grip.addEventListener("pointerdown", (event) => {
            event.preventDefault();
            grip.setPointerCapture(event.pointerId);
            const startY = event.clientY;
            const startHeight = this.box.getBoundingClientRect().height;
            this.root.classList.add("is-resizing"); // WHY: the frame took the moves of the pointer
            const move = (moveEvent) => {
                this.box.style.height = Math.max(MIN_HEIGHT, Math.round(startHeight + moveEvent.clientY - startY)) + "px";
            };
            const end = () => {
                grip.removeEventListener("pointermove", move);
                grip.removeEventListener("pointerup", end);
                grip.removeEventListener("pointercancel", end);
                this.root.classList.remove("is-resizing");
                this.model.set("height", Math.round(this.box.getBoundingClientRect().height));
                this.model.save_changes();
            };
            grip.addEventListener("pointermove", move);
            grip.addEventListener("pointerup", end);
            grip.addEventListener("pointercancel", end);
        });
    }

    // WHY the width on the root: the grip and the lines under the app are as wide as the app
    onSize() {
        this.root.style.width = this.model.get("width") || "100%";
        this.box.style.height = Math.max(MIN_HEIGHT, Number(this.model.get("height")) || MIN_HEIGHT) + "px";
    }

    onTitle() {
        if (this.frame) this.frame.title = this.model.get("title") || "OzdenUI app";
    }

    onClosed() {
        if (!this.model.get("closed")) return;
        this.isReady = false;
        this.removeFrame();
        this.showPlate(TEXTS.closed);
    }

    showPlate(text, kind) {
        this.plateText.textContent = text;
        this.plate.className = "ozdenui-jupyter-plate is-shown" + (kind ? " " + kind : "");
    }

    hidePlate() {
        this.plate.className = "ozdenui-jupyter-plate";
    }

    later(ms, task) {
        this.timers.push(setTimeout(task, ms));
    }

    // *** THE PAGE:

    makePage(pageColor) {
        this.removeFrame();
        this.isReady = false;
        if (pageColor !== undefined) this.box.style.background = pageColor || "";
        const frame = document.createElement("iframe");
        frame.className = "ozdenui-jupyter-frame";
        frame.title = this.model.get("title") || "OzdenUI app";
        frame.name = EARLY_PAGE_COLOR_PREFIX + (pageColor || "");
        frame.setAttribute("allow", "clipboard-read; clipboard-write; fullscreen");
        frame.srcdoc = PAGE_HTML;
        // WHY on every load: the frame loads itself again when the notebook moves its cell; a new page is filled again
        frame.addEventListener("load", () => this.fillPage(frame));
        this.box.insertBefore(frame, this.plate);
        this.frame = frame;
    }

    removeFrame() {
        if (!this.frame) return;
        this.frame.remove();
        this.frame = null;
    }

    fillPage(frame) {
        const win = frame.contentWindow;
        const doc = frame.contentDocument;
        if (frame !== this.frame || !win || !doc || win.__ozdenuiFilled) return;
        win.__ozdenuiFilled = true;
        this.pageNumber += 1;
        const page = this.pageNumber;
        this.isReady = false;
        win.pywebview = {
            api: {
                ready: (version, width, height) => this.onPageReady(page, version, width, height),
                emit: (number, target, name, data) => this.onPageEvent(page, number, target, name, data),
            },
        };
        win.__ozdenuiHost = {
            upload: (part) => this.postFromPage(page, Object.assign({ t: "upload" }, JSON.parse(JSON.stringify(part)))),
        };
        // WHY: a button of the app takes no focus when it is clicked, so the keys went on to the notebook (in its
        //      command mode a "1" made the cell a heading); a press in the app gives the keys to the app.
        doc.addEventListener("pointerdown", () => {
            if (document.activeElement !== frame) frame.focus();
        }, true);
        // WHY: the page of an app does not scroll, so an arrow key of the app (a game) scrolled the notebook too. Only
        //      when no field or list has the keys: those keep their own keys.
        doc.addEventListener("keydown", (event) => {
            const isOnPage = (!doc.activeElement || doc.activeElement === doc.body || doc.activeElement === doc.documentElement);
            if (isOnPage && SCROLL_KEYS.includes(event.key)) event.preventDefault();
        });
        try {
            const style = doc.createElement("style");
            style.textContent = this.files.css;
            doc.head.appendChild(style);
            this.files.scripts.forEach(function (script) {
                const tag = doc.createElement("script");
                tag.textContent = script.code + "\n//# sourceURL=ozdenui-jupyter/" + script.name;
                doc.head.appendChild(tag);
            });
            // WHY by hand: basic.js starts its page at the load of the page, which came before its script
            win.basic.start();
        } catch (error) {
            this.showPlate(TEXTS.noPage + ((error && error.message) || error));
        }
    }

    onPageReady(page, version, width, height) {
        if (page !== this.pageNumber) return;
        this.isReady = true;
        if (!this.isElsewhere) this.hidePlate();
        this.post({ t: "ready", view: this.id, page: page, basic: version, width: width, height: height, dark: isNotebookDark(this.el) });
    }

    onPageEvent(page, number, target, name, data) {
        if (page !== this.pageNumber) return;
        this.postFromPage(page, { t: "event", number: number, target: target, name: name, data: JSON.parse(JSON.stringify(data === undefined ? null : data)) });
    }

    postFromPage(page, message) {
        if (page !== this.pageNumber) return;
        this.post(Object.assign(message, { view: this.id, page: page }));
    }

    isPageOf(message) {
        return message.view === this.id && message.page === this.pageNumber && this.isReady && !!this.frame;
    }

    // A value of this frame as a value of the page: the page parses the text with its own JSON.
    toPage(value) {
        return this.frame.contentWindow.JSON.parse(JSON.stringify(value));
    }

    fromPage(value) {
        return JSON.parse(this.frame.contentWindow.JSON.stringify(value === undefined ? null : value));
    }

    // *** MESSAGES:

    post(message) {
        if (this.model.get("debug")) console.debug("ozdenui ⇒", message);
        this.model.send(message);
    }

    onMessage(message) {
        if (this.model.get("debug")) console.debug("ozdenui ⇐", message);
        if (!message || typeof message !== "object") return;
        if (message.t === "boot" && message.view === this.id) this.takeBoot(message);
        else if (message.t === "apply" && this.isPageOf(message)) this.applyCommands(message);
        else if (message.t === "request" && this.isPageOf(message)) this.answerRequest(message);
        else if (message.t === "reload" && this.isPageOf(message)) this.makePage(message.pageColor);
        else if (message.t === "active") this.setElsewhere(message.view !== this.id);
        else if (message.t === "print") this.addLines(message.lines || [], !!message.again);
        else if (message.t === "download" && (!message.view || message.view === this.id)) this.download(message);
    }

    takeBoot(message) {
        let files = null;
        if (message.css !== undefined) {
            files = { key: message.key, css: message.css, scripts: message.scripts };
            globalThis[BOOT_CACHE] = files;
        } else {
            const cache = cachedBoot();
            if (cache && cache.key === message.key) files = cache;
        }
        if (!files) {
            this.post({ t: "hello", view: this.id, have: null }); // WHY: the kept files went away: ask for them
            return;
        }
        this.files = files;
        if (this.model.get("closed")) return;
        this.makePage(this.model.get("page_color"));
    }

    applyCommands(message) {
        let answer;
        try {
            answer = this.fromPage(this.frame.contentWindow.__ozdenuiPage.apply(this.toPage(message.commands)));
        } catch (error) {
            // WHY: a page whose scripts did not run (page.js missing) must still tell Python why nothing is drawn
            answer = { errors: [{ op: "apply", id: "", src: "", message: (error && error.message) || String(error) }], removed: [] };
        }
        this.post({ t: "applied", view: this.id, page: message.page, answer: answer });
    }

    answerRequest(message) {
        const page = this.frame.contentWindow.__ozdenuiPage;
        const pageNumber = message.page;
        page.request(this.toPage(message)).then((reply) => {
            const value = (this.frame && pageNumber === this.pageNumber) ? this.fromPage(reply) : { error: "the page was made again" };
            this.post(Object.assign({ t: "reply", view: this.id, page: pageNumber, request: message.request }, value));
        });
    }

    setElsewhere(isElsewhere) {
        this.isElsewhere = isElsewhere;
        if (isElsewhere) this.showPlate(TEXTS.elsewhere);
        else if (this.isReady) this.hidePlate();
    }

    // *** THE LINES THE APP PRINTS:

    addLines(lines, isAgain) {
        if (isAgain) this.lines = [];
        lines.forEach((line) => this.lines.push({ stream: line[0], text: String(line[1]) }));
        if (this.lines.length > MAX_LINES) this.lines = this.lines.slice(-MAX_LINES);
        this.paintLines();
    }

    clearLines() {
        this.lines = [];
        this.paintLines();
    }

    paintLines() {
        this.lineBox.textContent = "";
        this.lines.forEach((line) => {
            makeElement("span", line.stream === "err" ? "is-error" : "", this.lineBox).textContent = line.text;
        });
        this.console.classList.toggle("is-shown", this.lines.length > 0);
        this.lineBox.scrollTop = this.lineBox.scrollHeight;
    }

    // *** A FILE FOR THE BROWSER (app.download()):

    download(message) {
        const blob = new Blob([bytesOf(message.data)], { type: message.type || "application/octet-stream" });
        const address = URL.createObjectURL(blob);
        const link = makeElement("a", "", document.body);
        link.href = address;
        link.download = message.name || "download";
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(address), LINK_LIFE_MS);
    }

    // *** END:

    destroy() {
        this.timers.forEach(clearTimeout);
        this.model.off("msg:custom", this.onMessage);
        this.model.off("change:width", this.onSize);
        this.model.off("change:height", this.onSize);
        this.model.off("change:title", this.onTitle);
        this.model.off("change:closed", this.onClosed);
        this.removeFrame();
        try {
            this.model.send({ t: "gone", view: this.id });
        } catch (error) {
            // WHY: the notebook may be closing: nobody is left to tell
        }
    }
}

export default {
    render({ model, el }) {
        const view = new AppView(model, el);
        return () => view.destroy();
    },
};
