// R2 captures (Reviewer 4, major 6): same live views as R1, with interface controls hidden and text enlarged
// so labels stay legible at print size. Nothing about the data or the layout of results is changed.
import { open, sleep, clickId, clickText, manuscriptExample } from "./cdp.mjs";
const job = process.argv[2];
const widths = { f6: 900, f2: 1800, f2b: 1000, f2c: 1300, f5: 1480 };
const p = await open({ scale: 3, width: widths[job] || 1100, height: 1400 });
await manuscriptExample(p);
await p.evaluate(clickText("1+2 (Analysis)")); await sleep(1500);
const css = (rules) => p.evaluate(`(()=>{const s=document.createElement('style'); s.textContent=${JSON.stringify(rules)}; document.head.appendChild(s); return true})()`);
if (job === "f6") {
  await p.evaluate(clickId("lr-analysis-tab-btn")); await sleep(15000);
  // pick JAG1 -> NOTCH2 first (needed for panel B), then hide the pickers for panel A
  console.log("pick", await p.evaluate(`(()=>{const [l,r]=[...document.querySelectorAll('#lr-analysis-dashboard select')]; const set=(s,v)=>{s.value=[...s.options].find(o=>o.textContent.trim()===v).value; s.dispatchEvent(new Event('change',{bubbles:true}))}; set(l,'JAG1'); set(r,'NOTCH2'); [...document.querySelectorAll('#lr-analysis-dashboard button')].find(x=>x.textContent.includes('Find Interaction')).click(); return true})()`));
  await sleep(6000);
  await css(`#lr-pair-detail button, #lr-pair-detail .btn { display:none !important }
             #lr-pair-detail { font-size: 17px !important; max-width: 440px !important } #lr-pair-detail .badge { font-size: 15px !important }`);
  await p.element("document.getElementById('lr-pair-detail')", "r2_6B.png", 4);
  // panel A: arc flow without the picker row and the detail sections below it
  await css(`#lr-analysis-dashboard > .row.g-2.align-items-end, #lr-analysis-dashboard > .lens-status-bar, #lr-bridge-summary, #lr-hover-bridge-badges,
             #lr-selected-pair-chip, #lr-pair-detail, #lr-analysis-dashboard > h6.mt-3, #lr-analysis-dashboard > .row.g-3 { display:none !important }
             #lr-arc-container svg text { font-size: 22px !important; font-weight: 600 }`);
  await p.evaluate(`[...document.querySelectorAll('#lr-analysis-dashboard button')].find(x=>x.textContent.trim()==='Clear')?.click()`); await sleep(2500);
  await p.element("document.getElementById('lr-analysis-dashboard')", "r2_6A.png", 4);
}
if (job === "f6d") {
  await p.evaluate(clickId("lr-analysis-tab-btn")); await sleep(15000);
  await p.evaluate(`(()=>{const [l,r]=[...document.querySelectorAll('#lr-analysis-dashboard select')]; const set=(s,v)=>{s.value=[...s.options].find(o=>o.textContent.trim()===v).value; s.dispatchEvent(new Event('change',{bubbles:true}))}; set(l,'JAG1'); set(r,'NOTCH2'); [...document.querySelectorAll('#lr-analysis-dashboard button')].find(x=>x.textContent.includes('Find Interaction')).click()})()`);
  await sleep(6000);
  console.log("bridge", await p.evaluate(`(()=>{const b=[...document.querySelectorAll('#lr-pair-detail button')].find(x=>x.textContent.includes('Highlight bridge')); if(b) b.click(); return !!b})()`));
  await sleep(5000);
  await p.evaluate(clickText("2+1 (Graph)")); await sleep(4000);
  await css(`#cy-controls, #cy-layer-toggles, #cy-ppi-tree-btn, [id*=ppi-tree-toggle], #cy-legend-toggle, #cy .btn, #cy button, .cy-overlay-btn { display:none !important }
             #cy { height: 600px !important; min-height: 600px !important; max-width: 520px !important }`);
  await sleep(1000);
  console.log("cy", await p.evaluate(`(()=>{const cy=document.getElementById('cy')._cyreg.cy; cy.resize();
    const focus=cy.elements().not('.cy-dimmed'); const prot=cy.nodes().filter(n=>n.data('label')==='NOTCH2 protein [P]'||n.data('label')==='NOTCH2 protein'); const nb=prot.union(prot.edgesWith(focus.nodes())); prot.removeClass('cy-dimmed'); nb.removeClass('cy-dimmed');
    cy.style().selector('node').style({'font-size':24,'min-zoomed-font-size':0}).selector('.cy-dimmed').style({'opacity':0.12,'text-opacity':0}).update();
    cy.elements('.cy-dimmed').style({'opacity':0.07,'text-opacity':0});
    // spread the three seed miRNAs side by side (as a user would drag them), keeping every edge
    const g=focus.nodes().filter(n=>n.data('label')==='NOTCH2'||/NOTCH2 \[G\]/.test(n.data('label'))); const gp=g.position();
    const seeds=focus.nodes().filter(n=>/miR/.test(n.data('label'))).sort((a,b)=>a.data('label').localeCompare(b.data('label')));
    seeds.forEach((s,i)=>s.position({x:gp.x-260+i*260, y:gp.y+260}));
    prot.position({x:gp.x+300, y:gp.y-200});
    cy.fit(focus.union(nb), 60);
    return focus.nodes().map(n=>n.data('label')).join(', ')+' | prot '+prot.length+' | btn '+[...document.querySelectorAll('#cy *')].filter(e=>e.offsetParent&&/PPI Tree/.test(e.textContent)&&e.children.length<3).map(e=>e.tagName+'#'+e.id+'.'+e.className).slice(0,2)})()`));
  await sleep(2500);
  await p.element("document.getElementById('cy')", "r2_6D.png");
}
if (job === "f2" || job === "f2b" || job === "f2c") {
  await css(`#summary-tab, #evidence-tab { font-size: 17px !important } #summary-tab td, #summary-tab th, #evidence-tab td, #evidence-tab th { font-size: 16px !important }
             #evidence-tab table th:nth-child(6), #evidence-tab table td:nth-child(6) { display:none }`);
  await p.evaluate(clickText("Overview")); await sleep(6000);
  await p.evaluate(`(()=>{const t=[...document.querySelectorAll('.node-overview-card__title')].find(e=>e.textContent.includes('Recommended Nodes')&&e.offsetParent); const c=(t.closest('.node-overview-card')||t.parentElement); const e=[...c.querySelectorAll('*')].find(x=>x.children.length===0 && x.textContent.trim()==='PSEN1 protein'); (e.closest('button,[role=button]')||e.parentElement).click()})()`);
  await sleep(9000);
  if (job === "f2b") { await p.evaluate(clickId("summary-tab-btn")); await sleep(4000);
    console.log("clamp", await p.evaluate(`(()=>{const c=[...document.querySelectorAll('#summary-tab *')].filter(e=>e.textContent.trim().startsWith('Catalytic subunit')&&e.textContent.length<4000).pop(); if(!c) return 'none';
      c.style.cssText+=';display:-webkit-box;-webkit-line-clamp:6;-webkit-box-orient:vertical;overflow:hidden'; return c.tagName})()`));
    await sleep(800);
    await p.element("(document.getElementById('summary-tab')||document.querySelector('#details-pills-content .tab-pane.active'))", "r2_2B.png"); }
  if (job === "f2") { await p.evaluate(clickId("evidence-tab-btn")); await sleep(7000);
    await p.element("document.getElementById('evidence-tab')", "r2_2D.png"); }
  if (job === "f2c") {
    await p.evaluate(clickText("2+1 (Graph)")); await sleep(3000);
    await p.evaluate(clickId("ppi-tree-toggle")); await sleep(3000);
    console.log("overlay", await p.evaluate(`(()=>{const b=document.getElementById('ppi-overlay-toggle'); b.click(); return b.textContent.trim()})()`));
    await sleep(9000);
    await p.evaluate(clickId("ppi-tree-toggle")); await sleep(1500);
    await css(`#cy-controls, #cy-layer-toggles, #cy-legend-toggle, #ppi-tree-toggle, #ppi-tree-panel, .graph-overlay-toggle, .graph-overlay-panel { display:none !important }
               #cy { height: 900px !important; min-height: 900px !important; max-width: 900px !important } [class*=toolbar], [class*=node-actions], [class*=quick-actions], .cy-node-menu { display:none !important }`);
    await sleep(1000);
    console.log("ppi", await p.evaluate(`(()=>{const cy=document.getElementById('cy')._cyreg.cy; cy.resize();
      const hub=cy.nodes().filter(n=>/^PSEN1 protein/.test(n.data('label'))); 
      const ppiE=hub.connectedEdges().filter(e=>e.connectedNodes().every(n=>n.data('type')==='Protein'||/protein/.test(n.data('label'))));
      const keep=ppiE.union(ppiE.connectedNodes());
      cy.elements().not(keep).style({'display':'none'});
      cy.style().selector('node').style({'font-size':26,'min-zoomed-font-size':0,'font-family':'Inter, Arial, sans-serif','text-background-opacity':0,'color':'#14212E'}).update();
      keep.nodes().style({'font-size':26,'font-family':'Arial','text-background-opacity':0,'color':'#14212E','text-outline-width':0});
      cy.nodes().unselect();
      const ring=keep.nodes().not(hub).sort((a,b)=>a.data('label').localeCompare(b.data('label'))); const R=520;
      hub.position({x:0,y:0}); ring.forEach((n,i)=>{const a=-Math.PI/2+2*Math.PI*i/ring.length; n.position({x:R*Math.cos(a), y:R*Math.sin(a)});
        n.style({'label': n.data('label').replace(/ protein.*$/,''), 'text-valign': Math.sin(a)<-0.2?'top':'bottom', 'text-halign':'center', 'font-size':34});});
      hub.style({'label':'PSEN1 protein','font-size':38,'font-weight':'bold','text-valign':'bottom'});
      cy.fit(keep, 60);
      return 'hub '+hub.length+' edges '+ppiE.length+' nodes '+keep.nodes().length})()`));
    await sleep(1500);
    console.log("toolbar", await p.evaluate(`(()=>{const hits=[...document.querySelectorAll('[class*=trash],[class*=bi-],[class*=fa-]')].filter(e=>e.offsetParent&&/trash/.test(e.className)); const out=[];
      hits.forEach(h=>{let a=h; while(a&&a.parentElement&&getComputedStyle(a).position!=='absolute'&&getComputedStyle(a).position!=='fixed') a=a.parentElement; if(a){out.push(a.className.toString().slice(0,40)); a.style.setProperty('display','none','important');}}); return out.join(';')})()`));
    await sleep(800);
    await p.element("document.getElementById('cy')", "r2_2C.png");
  }
}
if (job === "f5") {
  await css(`#cell-comm-system-summary-container, #cell-comm-system-summary-container td, #cell-comm-system-summary-container th { font-size: 17px !important } #cell-comm-system-summary-container { max-width: 600px !important }
             #cell-comm-heatmap-container svg text { font-size: 15px !important } #cell-comm-heatmap-container svg { overflow: visible !important } #cell-comm-heatmap-container svg text[transform*="rotate(-90"] { display: none } #cell-comm-heatmap-container { padding: 70px 30px 10px 95px !important; overflow: visible !important }`);
  await p.evaluate(clickId("cell-specificity-tab-btn")); await sleep(15000);
  await p.evaluate(`(()=>{const f=document.getElementById('cell-comm-disease-linked-only'); if(f.checked) f.click(); document.getElementById('cell-comm-rerun-btn').click();})()`);
  await sleep(25000);
  await p.evaluate(`[...document.querySelectorAll('#cell-comm-dashboard button')].find(x=>x.textContent.trim()==='500').click()`);
  await sleep(35000);
  await p.element("document.getElementById('cell-comm-heatmap-container')", "r2_5Cheat.png");
  await p.element("document.getElementById('cell-comm-system-summary-container')", "r2_5Ctable.png");
  console.log("click", await p.evaluate(`(()=>{const c=[...document.querySelectorAll('#cell-comm-heatmap-container circle')].find(k=>{const t=k.querySelector('title')?.textContent||''; return t.startsWith('Oligodendrocytes') && t.includes('→ Microglial Cells')}); if(!c) return 'none'; c.dispatchEvent(new MouseEvent('click',{bubbles:true})); return 'ok'})()`));
  await sleep(9000);
  console.log("hide", await p.evaluate(`(()=>{const d=document.getElementById('cell-comm-details-container'); let n=0;
    const sels=[...d.querySelectorAll('select')]; let a=sels[0]; while(a && !sels.every(s=>a.contains(s))) a=a.parentElement;
    while(a && a.parentElement!==d && !a.parentElement.querySelector('table')) a=a.parentElement;
    if(a && !a.querySelector('table')){a.style.display='none'; n++}
    d.querySelectorAll('details').forEach(x=>{x.style.display='none'; n++}); return n})()`));
  await sleep(800);
  await p.element("document.getElementById('cell-comm-details-container')", "r2_5D.png");
}
p.close();
