// Minimal DevTools-protocol driver for the installed Chrome for Testing (no packages).
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { homedir } from "node:os";
export const OUT = dirname(fileURLToPath(import.meta.url));
const CHROME = join(homedir(), "Library/Caches/ms-playwright/chromium-1208/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing");
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export async function open({ width = 1700, height = 1300, scale = 3 } = {}) {
  const dir = mkdtempSync(join(OUT, "profile-"));
  const proc = spawn(CHROME, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--no-first-run", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
  const portFile = join(dir, "DevToolsActivePort");
  for (let i = 0; i < 100 && !existsSync(portFile); i++) await sleep(100);
  await sleep(300);
  const port = readFileSync(portFile, "utf8").split("\n")[0];
  const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0; const waiting = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (waiting.has(d.id)) { waiting.get(d.id)(d); waiting.delete(d.id); } };
  const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; waiting.set(i, (d) => d.error ? rej(new Error(method + ": " + d.error.message)) : res(d.result)); ws.send(JSON.stringify({ id: i, method, params })); });
  await send("Page.enable"); await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: scale, mobile: false });
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }] });
  const evaluate = async (expression) => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || "eval failed"); return r.result.value; };
  return {
    evaluate,
    async goto(url) { await send("Page.navigate", { url }); await sleep(4000); },
    async shot(name) { const r = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(join(OUT, name), Buffer.from(r.data, "base64")); console.log("saved", name); },
    // capture one element (full height, even beyond the viewport)
    async element(selectorExpr, name, pad = 0) {
      const box = await evaluate(`(() => { const e = ${selectorExpr}; if (!e) return null; e.scrollIntoView({block:'start'}); const r = e.getBoundingClientRect(); return {x:r.x+scrollX, y:r.y+scrollY, width:r.width, height:r.height}; })()`);
      if (!box || !box.width || !box.height) { console.log("MISSING", name, JSON.stringify(box)); return null; }
      await sleep(600);
      const r = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: box.x - pad, y: box.y - pad, width: box.width + 2 * pad, height: box.height + 2 * pad, scale: 1 } });
      writeFileSync(join(OUT, name), Buffer.from(r.data, "base64")); console.log("saved", name, Math.round(box.width), Math.round(box.height)); return box;
    },
    resize: (w, h) => send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: scale, mobile: false }),
    close() { ws.close(); proc.kill(); },
  };
}
export const clickText = (text) => `(() => { const e = [...document.querySelectorAll('button,a,[role=button],.nav-link,span,div')].filter(x => x.offsetParent && x.textContent.trim() === ${JSON.stringify(text)}); if (!e.length) return false; e[e.length-1].click(); return true; })()`;
export const clickId = (id) => `(() => { const e = document.getElementById(${JSON.stringify(id)}); if (!e) return false; e.click(); return true; })()`;
export async function manuscriptExample(page) {
  await page.goto("https://evd3x.com/");
  await page.evaluate("document.body.classList.remove('dark-mode'); localStorage.setItem('theme','light')");
  console.log("launch", await page.evaluate(`(() => { const e=[...document.querySelectorAll('button,a')].find(x=>x.textContent.trim().startsWith("Alzheimer")); if(!e) return false; e.click(); return true; })()`));
  await sleep(22000);
}
