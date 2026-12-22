// Figure 1G: the live research chat answer to the case-study query (quick links and follow-up text hidden).
import { open, sleep, manuscriptExample } from "./cdp.mjs";
const p = await open({ scale: 3, width: 1500, height: 1200 });
await manuscriptExample(p);
await p.evaluate(`(()=>{const s=document.createElement('style'); s.textContent=\`
 #evd3x-agent-quick-links-box, #evd3x-agent-session-banner, #evd3x-agent-messages .evd3x-agent-msg ~ .evd3x-agent-msg { display:none !important }
 #chat-panel, #chat-panel-body, .evd3x-agent-root { height:auto !important; min-height:0 !important; max-height:none !important; flex:none !important }
 #chat-panel { width:460px !important } #evd3x-agent-messages { height:auto !important; max-height:none !important; flex:none !important; overflow:visible !important }\`;
 document.head.appendChild(s); document.getElementById('evd3x-agent-messages').scrollTop=0; return true})()`);
await sleep(2000);
await p.element("document.getElementById('chat-panel')", "r2_1G.png");
p.close();
