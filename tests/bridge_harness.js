/* Bismillah */

/*

bridge_harness.js - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
bridge.js and page.js in Node, for tests/test_bridge.py: a small fake of basic.js, of the document and of the view
(notebook.js) around them. It runs the code of a test (the body of an async function, from stdin) on that page and
prints what it returns as JSON.
Usage: echo 'return __ozdenuiPage.apply([]);' | node tests/bridge_harness.js ozdenui_jupyter/web/bridge.js ozdenui_jupyter/web/page.js

The fake page: a maker (Box, Label..., and Thing, a component of the tests) keeps the props it was given in obj.given
and writes its type into made; obj.remove() takes it off the page (obj.elem.isConnected is false). A script element
added to the head runs at once, as in a browser: its error goes to the "error" listeners of the window, not to the
code that added it. What the page gives the view is kept: emitted (window.pywebview.api.emit(): [number, target id,
event name, data]), readyCalls (api.ready()), uploads (__ozdenuiHost.upload()).

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

const fs = require("fs");
const vm = require("vm");

const BRIDGE_FILE = process.argv[2];
const PAGE_FILE = process.argv[3];
const TEST_CODE = fs.readFileSync(0, "utf8");
const BASIC_MAKERS = ["Box", "Label", "Button", "Input", "Icon", "VGroup", "HGroup"];
const BASIC_VERSION = "26.11.10";

class FakeElement {
    constructor() {
        this.isConnected = true;
    }
}

class FakeNode {}

class FakeEvent {}

const made = [];
const emitted = [];
const readyCalls = [];
const uploads = [];
const windowListeners = {};

// A maker of basic.js, Box(left, top, width, height, props), or of a component, Thing(props)
const fakeMaker = function (type) {
    return function (...args) {
        const obj = { type: type, args: args.slice(0, -1), given: Object.assign({}, args[args.length - 1]), handlers: {} };
        obj.elem = new FakeElement();
        obj.props = function (values) { Object.assign(obj.given, values); };
        obj.on = function (eventName, handler) { obj.handlers[eventName] = handler; };
        obj.remove = function () { obj.elem.isConnected = false; };
        made.push(type);
        return obj;
    };
};

const page = fakeMaker("MainBox")({});
page.width = 800;
page.height = 600;
made.length = 0;

let context = null;

const tellWindow = function (eventName, event) {
    (windowListeners[eventName] || []).forEach(function (handler) { handler(event); });
};

// WHY at once and the error to the window: a script element of a browser runs when it is added, and its error is an
// "error" event of the window; the code that added it goes on.
const fakeDocument = {
    createElement: function (tag) {
        return { tagName: tag, textContent: "" };
    },
    head: {
        appendChild: function (element) {
            if (element.tagName !== "script") return;
            try {
                vm.runInContext(element.textContent, context, { filename: "a script of the page" });
            } catch (error) {
                tellWindow("error", { message: String(error && error.message), filename: "a script of the page", lineno: 0 });
            }
        },
    },
};

context = {
    console: { log: function () {}, error: function () {}, warn: function () {} },
    performance: { now: function () { return performance.now(); } },
    setTimeout: setTimeout,
    Blob: Blob,
    btoa: function (text) { return Buffer.from(text, "latin1").toString("base64"); },
    Element: FakeElement,
    Node: FakeNode,
    Event: FakeEvent,
    Thing: fakeMaker("Thing"),
    createIn: function (parent, make) { return make(); },
    endGroup: function () {},
    page: page,
    basic: { version: BASIC_VERSION },
    document: fakeDocument,
    made: made,
    emitted: emitted,
    readyCalls: readyCalls,
    uploads: uploads,
    addEventListener: function (eventName, handler) {
        (windowListeners[eventName] = windowListeners[eventName] || []).push(handler);
    },
    // What notebook.js gives the page before its scripts run
    pywebview: {
        api: {
            emit: function (...args) { emitted.push(JSON.parse(JSON.stringify(args))); },
            ready: function (...args) { readyCalls.push(args); },
        },
    },
    __ozdenuiHost: { upload: function (part) { uploads.push(JSON.parse(JSON.stringify(part))); } },
};
BASIC_MAKERS.forEach(function (name) { context[name] = fakeMaker(name); });
context.window = context; // WHY: on a page window is the global object; bridge.js and page.js use both

vm.createContext(context);
vm.runInContext(fs.readFileSync(BRIDGE_FILE, "utf8"), context, { filename: BRIDGE_FILE });
vm.runInContext(fs.readFileSync(PAGE_FILE, "utf8"), context, { filename: PAGE_FILE });
const result = vm.runInContext("(async function () {\n" + TEST_CODE + "\n})()", context, { filename: "test code" });
Promise.resolve(result).then(function (value) {
    process.stdout.write(JSON.stringify(value === undefined ? null : value));
}, function (error) {
    process.stderr.write(String((error && error.stack) || error));
    process.exit(1);
});
