/* Bismillah */

/*

page.js - ozdenui-jupyter v0.1 (OzdenUI: basic.js for Jupyter)
The part of the page of an app that only a notebook needs; it runs after bridge.js.
- The files of the components come with the commands that need them first ({ op: "script", file, code }): apply()
  runs them in their place, between the commands of the bridge.
- The questions of Python (read, ask, evaluate) come from the view (notebook.js) and go back to it as a Promise.
- A FilePicker sends its files to Python ({ op: "upload", id, answer, skip }): the bytes of each new file, in parts.
The view gives the page window.__ozdenuiHost before the scripts run; the bridge talks to it through window.pywebview.api,
as it talks to pywebview in a window, so bridge.js is the same file as in OzdenUI for Python.

Started Date: November 2026
Webpage: https://bug7a.github.io/ozdenui-jupyter/

Copyright 2026 Bugra Ozden <bugra.ozden@gmail.com> (https://bug7a.github.io/)
Licensed under the Apache License, Version 2.0
SPDX-License-Identifier: Apache-2.0

*/

"use strict";

window.__ozdenuiPage = (function () {

    // *** PRIVATE VARIABLES:
    const host = window.__ozdenuiHost;
    const bridge = window.__bp;
    const UPLOAD_PART_BYTES = 512 * 1024; // WHY parts: a message of the browser to the kernel is cut at 10 MB by the server
    const BASE64_SLICE = 0x8000; // String.fromCharCode() takes this many values at once

    // *** PRIVATE FUNCTIONS:

    const messageOf = function (error) {
        return (error && error.message) ? error.message : String(error);
    };

    // WHY a script element: the components are top-level "const"s, which an eval keeps to itself.
    const runScript = function (command) {
        const script = document.createElement("script");
        script.textContent = command.code + "\n//# sourceURL=ozdenui-jupyter/" + command.file;
        document.head.appendChild(script);
    };

    const keyOf = function (info) {
        return info.name + "|" + info.size + "|" + info.lastModified;
    };

    const base64Of = function (bytes) {
        let text = "";
        for (let start = 0; start < bytes.length; start += BASE64_SLICE) {
            text += String.fromCharCode.apply(null, bytes.subarray(start, start + BASE64_SLICE));
        }
        return btoa(text);
    };

    const sendFiles = async function (answer, infos) {
        for (let index = 0; index < infos.length; index++) {
            const info = infos[index];
            const parts = Math.max(1, Math.ceil(info.file.size / UPLOAD_PART_BYTES));
            for (let part = 0; part < parts; part++) {
                const piece = info.file.slice(part * UPLOAD_PART_BYTES, (part + 1) * UPLOAD_PART_BYTES);
                const bytes = new Uint8Array(await piece.arrayBuffer());
                host.upload({
                    answer: answer, key: keyOf(info), name: info.name, size: info.file.size, type: info.file.type || "",
                    lastModified: info.lastModified, file: index, files: infos.length, part: part, parts: parts,
                    data: base64Of(bytes),
                });
            }
        }
        if (!infos.length) host.upload({ answer: answer, files: 0 }); // WHY: nothing new, the answer comes at once
    };

    const upload = function (command) {
        const picker = bridge.objectOf(command.id);
        const skip = new Set(command.skip || []);
        const infos = (typeof picker.getFiles === "function") ? picker.getFiles() : [];
        const newInfos = infos.filter(function (info) {
            return info.file instanceof Blob && !skip.has(keyOf(info));
        });
        sendFiles(command.answer, newInfos).catch(function (error) {
            host.upload({ answer: command.answer, files: 0, error: messageOf(error) });
        });
    };

    const OWN_OPS = { script: runScript, upload: upload };

    const jsonOf = function (value) {
        if (value === undefined) return null;
        try {
            return JSON.parse(JSON.stringify(value));
        } catch (error) {
            return null; // WHY: a value that holds itself, or an element of the page, has no JSON
        }
    };

    // *** PUBLIC FUNCTIONS:

    // The commands of Python in order: the ones of the bridge go to it in runs, the own ones of this file between them.
    const apply = function (commands) {
        const answer = { errors: [], removed: [], lastEvent: 0, ms: 0 };
        let run = [];
        const applyRun = function () {
            if (!run.length) return;
            const part = bridge.apply(run);
            answer.errors.push(...part.errors);
            answer.removed.push(...part.removed);
            answer.lastEvent = part.lastEvent;
            answer.ms += part.ms;
            run = [];
        };
        commands.forEach(function (command) {
            const own = OWN_OPS[command.op];
            if (!own) {
                run.push(command);
                return;
            }
            applyRun();
            try {
                own(command);
            } catch (error) {
                answer.errors.push({ op: command.op, id: command.id || command.file || "", src: command.src || "", message: messageOf(error) });
            }
        });
        applyRun();
        return answer;
    };

    // A question of Python: { value } or { error }.
    const request = async function (message) {
        try {
            if (message.kind === "read") return { value: bridge.read(message.id, message.key) };
            if (message.kind === "ask") return { value: bridge.ask(message.id, message.method, message.args || []) };
            if (message.kind === "evaluate") {
                const value = await (0, eval)(message.script); // WHY (0, eval): the script runs as one of the page
                return { value: jsonOf(value) };
            }
            return { error: "no such question: " + message.kind };
        } catch (error) {
            return { error: messageOf(error) };
        }
    };

    return { apply: apply, request: request };

})();
