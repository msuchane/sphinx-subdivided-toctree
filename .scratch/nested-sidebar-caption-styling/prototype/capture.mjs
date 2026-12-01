// Throwaway capture helper: no dependencies; uses Node 22's WebSocket and installed Chromium.

import { spawn } from "node:child_process";
import { mkdir, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { setTimeout as delay } from "node:timers/promises";

const root = path.dirname(fileURLToPath(import.meta.url));
const iteration = process.argv[2] ?? "iteration-7";
const screenshotDirectory = `screenshots-${iteration}`;
const screenshots = path.join(root, screenshotDirectory);
await mkdir(screenshots, { recursive: true });

const port = 9300 + (process.pid % 500);
const profile = `/tmp/nested-caption-prototype-${process.pid}`;
const browser = spawn("/snap/bin/chromium", [
  "--headless=new",
  "--no-sandbox",
  "--disable-gpu",
  "--disable-background-networking",
  "--hide-scrollbars",
  "--no-first-run",
  "--no-default-browser-check",
  "--force-device-scale-factor=1",
  "--window-size=1440,1100",
  `--remote-debugging-port=${port}`,
  "--remote-allow-origins=*",
  `--user-data-dir=${profile}`,
  "about:blank",
], { stdio: ["ignore", "ignore", "pipe"] });

let browserErrors = "";
browser.stderr.on("data", (chunk) => {
  browserErrors = (browserErrors + chunk.toString()).slice(-10000);
});

let socket;

try {
  let targets;
  for (let attempt = 0; attempt < 100; attempt += 1) {
    try {
      const response = await fetch(`http://127.0.0.1:${port}/json/list`);
      targets = await response.json();
      if (targets.some((target) => target.type === "page")) break;
    } catch {
      // Chromium is still starting.
    }
    await delay(100);
  }
  const page = targets?.find((target) => target.type === "page");
  if (!page) throw new Error("Chromium did not expose a page target");

  socket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });

  let nextId = 0;
  const pending = new Map();
  socket.addEventListener("message", ({ data }) => {
    const message = JSON.parse(data);
    if (!message.id) return;
    const request = pending.get(message.id);
    if (!request) return;
    pending.delete(message.id);
    if (message.error) request.reject(new Error(JSON.stringify(message.error)));
    else request.resolve(message.result);
  });

  function send(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = ++nextId;
      pending.set(id, { resolve, reject });
      socket.send(JSON.stringify({ id, method, params }));
    });
  }

  await send("Page.enable");
  await send("Runtime.enable");
  await send("DOM.enable");
  await send("CSS.enable");
  await send("Emulation.setDeviceMetricsOverride", {
    width: 1440,
    height: 1100,
    deviceScaleFactor: 1,
    mobile: false,
  });

  const reports = [];
  const variants = ["group-gap-hover", "group-dividers"];
  const themes = ["light", "dark"];
  const labelStates = [
    { key: "original", long: false },
    { key: "long", long: true },
  ];

  for (const variant of variants) {
    for (const theme of themes) {
      for (const labels of labelStates) {
        const hoverStates = variant === "group-gap-hover" ? [null, "first", "deep", "gap"] : [null];
        for (const hoverState of hoverStates) {
          const hovered = hoverState !== null;
          const deep = hoverState === "deep";
          const gap = hoverState === "gap";
          const pinned = hovered && !gap;
          const url = pathToFileURL(path.join(root, "index.html"));
          url.searchParams.set("variant", variant);
          url.searchParams.set("theme", theme);
          if (labels.long) url.searchParams.set("long", "1");
          if (hovered) url.searchParams.set("hover", deep || gap ? "deep" : "1");
          await send("Page.navigate", { url: url.href });
          await delay(750);
          if (pinned) {
            const documentNode = await send("DOM.getDocument", { depth: 0 });
            const link = await send("DOM.querySelector", {
              nodeId: documentNode.root.nodeId,
              selector: deep
                ? '.sidebar-tree a[href="disk-encryption/encrypt-your-disk-with-tpm/"]'
                : ".sidebar-tree li.current-page > ul > li.toctree-l2 > a",
            });
            if (!link.nodeId) throw new Error("Could not find the hover-test link");
            await send("CSS.forcePseudoState", {
              nodeId: link.nodeId,
              forcedPseudoClasses: ["hover"],
            });
          }

          let gapTarget = null;
          if (gap) {
            const gapResult = await send("Runtime.evaluate", {
              expression: `(() => {
                const link = document.querySelector(
                  '.sidebar-tree a[href="disk-encryption/encrypt-your-disk-with-tpm/"]'
                );
                const activeGroups = () => [...document.querySelectorAll(
                  '.prototype-group-hover'
                )].map((item) => item.dataset.prototypeGroup);
                link.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }));
                const afterDeep = activeGroups();
                const list = document.getElementById('toctree-checkbox-2')
                  .parentElement.querySelector(':scope > ul');
                const captions = list.querySelectorAll(':scope > li.toctree-caption');
                const nextCaption = captions[1];
                const box = nextCaption.getBoundingClientRect();
                const margin = parseFloat(getComputedStyle(nextCaption).marginTop);
                const x = box.x + 20;
                const y = box.y - margin / 2;
                const target = document.elementFromPoint(x, y);
                target.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }));
                const afterGap = activeGroups();
                return { tag: target.tagName, className: target.className, x, y, afterDeep, afterGap };
              })()`,
              returnByValue: true,
            });
            gapTarget = gapResult.result.value;
          }

          const evaluation = await send("Runtime.evaluate", {
            expression: `(async () => {
              await Promise.race([
                document.fonts.ready,
                new Promise((resolve) => setTimeout(resolve, 3000)),
              ]);
              await new Promise((resolve) => requestAnimationFrame(
                () => requestAnimationFrame(resolve)
              ));
              return document.getElementById("prototype-report").textContent;
            })()`,
            awaitPromise: true,
            returnByValue: true,
          });
          if (evaluation.exceptionDetails) {
            throw new Error(JSON.stringify(evaluation.exceptionDetails));
          }
          const report = JSON.parse(evaluation.result.value);
          const interaction = gap ? "gap" : deep ? "deep-hover" : hovered ? "hover" : "rest";
          const name = `${variant}-${theme}-${labels.key}-${interaction}`;
          reports.push({ name, interaction, linkHoverForced: pinned, gapTarget, ...report });

          const cropped = await send("Page.captureScreenshot", {
            format: "png",
            captureBeyondViewport: false,
            clip: { x: 0, y: 60, width: 303, height: 1040, scale: 1 },
          });
          await writeFile(
            path.join(screenshots, `${name}.png`),
            Buffer.from(cropped.data, "base64"),
          );

          if (theme === "light" && !labels.long) {
            const full = await send("Page.captureScreenshot", {
              format: "png",
              captureBeyondViewport: false,
            });
            await writeFile(
              path.join(screenshots, `full-${variant}-${interaction}.png`),
              Buffer.from(full.data, "base64"),
            );
          }
          const dividerSummary = report.visibleDividers === null
            ? ""
            : `; dividers=${report.visibleDividers}/${report.visibleCaptionGroups}`;
          console.log(`${name}: ${report.allHeightsUnchanged ? "heights unchanged" : "HEIGHT CHANGED"}; hovered=${report.hoveredGroups.length}${dividerSummary}`);
        }
      }
    }
  }

  await writeFile(
    path.join(root, `measurements-${iteration}.json`),
    `${JSON.stringify(reports, null, 2)}\n`,
  );

  const figures = reports.map((report) => `
    <figure>
      <figcaption><strong>${report.name}</strong><br>
        ${report.visibleCaptions} visible captions;
        ${report.allHeightsUnchanged ? "all heights unchanged" : "HEIGHT CHANGED"}${report.visibleDividers === null ? "" : `;<br>${report.visibleDividers}/${report.visibleCaptionGroups} visible groups have dividers`}
      </figcaption>
      <img src="${screenshotDirectory}/${report.name}.png" alt="${report.name} caption prototype">
    </figure>`).join("\n");
  const comparison = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nested caption prototype comparison</title>
<style>
  body { font: 16px/1.4 system-ui, sans-serif; margin: 2rem; }
  main { max-width: 1100px; margin: auto; }
  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }
  figure { margin: 0; }
  figcaption { margin-bottom: 0.5rem; }
  img { border: 1px solid #aaa; max-width: 100%; }
  @media (max-width: 900px) { .grid { grid-template-columns: 1fr; } }
</style>
<main>
  <h1>Nested caption prototypes</h1>
  <p>Throwaway comparison. <a href="index.html">Open the interactive prototype</a>.</p>
  <p>Revision 7: compare the selected hover/focus group inset with always-visible group-ending horizontal dividers.</p>
  <div class="grid">${figures}</div>
</main>
</html>
`;
  await writeFile(path.join(root, `comparison-${iteration}.html`), comparison);
} catch (error) {
  console.error(error);
  console.error(browserErrors.slice(-3000));
  process.exitCode = 1;
} finally {
  if (socket) socket.close();
  browser.kill("SIGTERM");
  await rm(profile, { recursive: true, force: true });
}
