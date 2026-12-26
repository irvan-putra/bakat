#!/usr/bin/env node
// Measures what the listing page runs in a real browser.
//
//     node tools/coverage.mjs
//
// site/index.html carries the whole filter in one inline script: audience chips,
// type chips, and a list of cards that is shown and hidden by them. The harness
// serves site/, loads the page, and presses the chips the way a visitor does,
// checking that the list narrows and that clearing a chip brings everything back.
//
// Prints the ranges V8 executed per document. Exits non-zero when a check fails.
//
// Needs Node 22 or newer (the CDP client is the global WebSocket) and a
// Chrome/Chromium binary (CHROME_PATH overrides the search).

import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { collect } = require('./v8-coverage.cjs');

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SITE = join(ROOT, 'site');
const PREFIX = '/bakat/';
const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
};

const server = createServer(async (request, response) => {
  let path = normalize(decodeURIComponent(new URL(request.url, 'http://x').pathname));
  if (!path.startsWith(PREFIX)) {
    response.writeHead(404);
    response.end('not found');
    return;
  }
  path = path.slice(PREFIX.length - 1);
  if (path === '/' || path.endsWith('/')) path += 'index.html';
  try {
    const body = await readFile(join(SITE, path));
    response.writeHead(200, { 'content-type': TYPES[extname(path)] || 'application/octet-stream' });
    response.end(body);
  } catch {
    response.writeHead(404);
    response.end('not found');
  }
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const base = `http://127.0.0.1:${server.address().port}${PREFIX}`;

const checks = [];
function check(name, ok, detail) {
  checks.push({ name, ok, detail });
}

async function evaluate(cdp, sessionId, expression) {
  const result = await cdp.send(
    'Runtime.evaluate',
    { expression, returnByValue: true, awaitPromise: true },
    sessionId
  );
  if (result.exceptionDetails) {
    throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
  }
  return result.result.value;
}

let result;
try {
  result = await collect({
    url: base,
    settleMs: 200,
    setup: async ({ cdp, sessionId }) => {
      const start = JSON.parse(
        await evaluate(
          cdp,
          sessionId,
          `JSON.stringify({
            cards: document.querySelectorAll("#list .ev").length,
            visible: [...document.querySelectorAll("#list .ev")].filter((c) => c.style.display !== "none").length,
            audiences: document.querySelectorAll("#audiences .chip").length,
            types: document.querySelectorAll("#types .chip").length,
            emptyHidden: document.getElementById("empty").hidden,
          })`
        )
      );
      check('the page lists opportunities', start.cards > 0 && start.visible === start.cards, JSON.stringify(start));
      check('both filter rows are there', start.audiences > 0 && start.types > 0, JSON.stringify([start.audiences, start.types]));
      check('the empty message is hidden while everything is shown', start.emptyHidden === true, String(start.emptyHidden));

      const audience = JSON.parse(
        await evaluate(
          cdp,
          sessionId,
          `(function () {
            const chip = document.querySelector("#audiences .chip");
            chip.click();
            const visible = [...document.querySelectorAll("#list .ev")].filter((c) => c.style.display !== "none").length;
            const on = document.querySelector("#audiences .chip").classList.contains("on");
            chip.click();
            const cleared = [...document.querySelectorAll("#list .ev")].filter((c) => c.style.display !== "none").length;
            return JSON.stringify({visible, on, cleared});
          })()`
        )
      );
      check(
        'an audience chip narrows the list, marks itself, and clears',
        audience.on === true && audience.visible <= start.cards && audience.cleared === start.cards,
        JSON.stringify(audience)
      );

      const type = JSON.parse(
        await evaluate(
          cdp,
          sessionId,
          `(function () {
            const chip = document.querySelector("#types .chip");
            chip.click();
            const visible = [...document.querySelectorAll("#list .ev")].filter((c) => c.style.display !== "none").length;
            const on = document.querySelector("#types .chip").classList.contains("on");
            const emptyShown = document.getElementById("empty").hidden === false;
            chip.click();
            const cleared = [...document.querySelectorAll("#list .ev")].filter((c) => c.style.display !== "none").length;
            return JSON.stringify({visible, on, emptyShown, cleared});
          })()`
        )
      );
      check(
        'a type chip narrows the list and says so when nothing matches',
        type.on === true && type.visible <= start.cards && type.cleared === start.cards && (type.visible > 0 || type.emptyShown),
        JSON.stringify(type)
      );
    },
  });
} finally {
  server.close();
}

for (const { name, ok, detail } of checks) {
  console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${ok ? '' : ' :: got ' + detail}`);
}

const totals = new Map();
for (const entry of result.scripts) {
  if (!entry.url) continue;
  let covered = 0;
  let total = 0;
  for (const fn of entry.functions) {
    for (const range of fn.ranges) {
      total += 1;
      if (range.count > 0) covered += 1;
    }
  }
  const previous = totals.get(entry.url) || { covered: 0, total: 0 };
  totals.set(entry.url, { covered: previous.covered + covered, total: previous.total + total });
}
const files = [...totals.entries()]
  .map(([url, counts]) => ({ url, ...counts }))
  .sort((a, b) => a.url.localeCompare(b.url));
const covered = files.reduce((n, f) => n + f.covered, 0);
const total = files.reduce((n, f) => n + f.total, 0);
console.log(`browser coverage (bakat): ${files.length} documents, ranges ${covered}/${total}`);
for (const f of files) console.log(`  ${new URL(f.url).pathname} ${f.covered}/${f.total}`);
for (const error of result.consoleErrors) console.error(`page error: ${error}`);

process.exit(checks.every((c) => c.ok) ? 0 : 1);
