// Figure 2A and 2F from the live site after the target-table correction (2F now lists HPA tissues).
import { open, sleep, clickId, clickText, manuscriptExample } from "./cdp.mjs";
const p = await open({ scale: 3, width: 1100, height: 1400 });
await manuscriptExample(p);
await p.evaluate(clickText("1+2 (Analysis)")); await sleep(1500);
await p.evaluate(clickText("Overview")); await sleep(6000);
await p.evaluate(`(()=>{const s=document.createElement("style"); s.textContent=".system-summary-item { max-width: 620px !important } .node-overview-card { max-width: 640px !important }"; document.head.appendChild(s); return true})()`);
const card = `(()=>{const t=[...document.querySelectorAll('.node-overview-card__title')].find(e=>e.textContent.includes('Recommended Nodes')&&e.offsetParent); return t.closest('.node-overview-card')||t.parentElement})()`;
await p.element(card, "r2_2A.png", 4);
await p.evaluate(`(()=>{const e=[...${card}.querySelectorAll('*')].find(x=>x.children.length===0 && x.textContent.trim()==='PSEN1 protein'); (e.closest('button,[role=button]')||e.parentElement).click()})()`);
await sleep(9000);
await p.evaluate(`document.querySelector('#localization-tab-btn, #localization-tab, [data-bs-target="#localization-tab"]')?.click()`); await sleep(7000);
await p.evaluate(`(()=>{const h=[...document.querySelectorAll('.system-summary-header')].find(e=>/Male Repro/i.test(e.innerText)); h.click()})()`);
await sleep(2000);
await p.element(`[...document.querySelectorAll('.system-summary-item')].find(e=>/Male Repro/i.test(e.innerText))`, "r2_2F.png", 4);
p.close();
