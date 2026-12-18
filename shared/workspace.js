/* ============================== Risk Studio scenario workspace (end-to-end mode) ============================== */
// Shared by index.html, decision-tree.html and tabletop.html. The source is shared/workspace.js; tools/sync_shared.py
// copies it into the three pages between the RS-SHARED markers. Edit the source, then run the tool.
//
// Standalone mode (the default): each page keeps its own document in its own browser storage key, as before.
// End-to-end mode: the Bowtie page is the entry point. Each scenario is a workspace that holds one bowtie, its decision
// trees and its tabletop exercise, stored under riskstudio.ws.<id>.<kind>. All three pages open the same scenario, the
// trees and the tabletop always follow that scenario's bowtie, and a bar under the header shows which scenario is open.
// Nothing here trusts what it reads: every page still runs its own normalize() on the documents it loads.
const RS = (() => {
  const MODE_KEY = 'riskstudio.mode', LIST_KEY = 'riskstudio.workspaces';
  const LEGACY = {bowtie:'bowtie-studio.v1', trees:'decision-trees.v1', tabletop:'tabletop.v1'};
  const KINDS = ['bowtie', 'trees', 'tabletop'];
  const PAGES = {bowtie:'index.html', trees:'decision-tree.html', tabletop:'tabletop.html'};
  const NAMES = {bowtie:'Bowtie', trees:'Decision trees', tabletop:'Tabletop'};
  const WS_RE = /^w[a-z0-9]{4,30}$/, SEED_RE = /^[a-z][a-z0-9_]{0,59}$/;
  const MAX_WS = 30, MAX_FILE = 8e6;
  const get = k => { try { return localStorage.getItem(k); } catch(e) { return null; } };
  const put = (k, v) => { try { localStorage.setItem(k, v); return true; } catch(e) { return false; } };
  const del = k => { try { localStorage.removeItem(k); } catch(e) {} };
  const txt = (v, n) => typeof v === 'string' ? v.slice(0, n) : '';
  const own = (o, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(o, k);
  const e = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const newId = () => 'w' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  const wsKey = (id, kind) => 'riskstudio.ws.' + id + '.' + kind;
  let cfg = {page:'', openModal:null, closeModal:null, toast:null, onExternal:null, beforeLeave:null, current:null};

  function readList(){
    let raw = null; try { raw = JSON.parse(get(LIST_KEY)); } catch(err) {}
    const list = [], seen = new Set();
    for (const w of (raw && Array.isArray(raw.list) ? raw.list.slice(0, MAX_WS) : [])) {
      if (!w || typeof w !== 'object' || typeof w.id !== 'string' || !WS_RE.test(w.id) || seen.has(w.id)) continue;
      seen.add(w.id);
      list.push({id:w.id, name:txt(w.name, 120) || 'Untitled scenario', seed:typeof w.seed === 'string' && SEED_RE.test(w.seed) ? w.seed : '',
        created:txt(w.created, 40), updated:txt(w.updated, 40), demo:w.demo === true});
    }
    const active = raw && typeof raw.active === 'string' && seen.has(raw.active) ? raw.active : (list[0] ? list[0].id : '');
    return {active, list};
  }
  const writeList = l => put(LIST_KEY, JSON.stringify(l));
  const active = () => { const l = readList(); return l.list.find(w => w.id === l.active) || null; };
  const isOn = () => get(MODE_KEY) === 'e2e' && !!active();
  // The storage key a page reads and writes for a kind of document: the scenario's in end-to-end mode, else the old one.
  const key = kind => { const w = isOn() ? active() : null; return w ? wsKey(w.id, kind) : LEGACY[kind]; };
  const read = kind => { try { const v = JSON.parse(get(key(kind))); return v && typeof v === 'object' && !Array.isArray(v) ? v : null; } catch(err) { return null; } };
  function touch(){
    const l = readList(), w = l.list.find(x => x.id === l.active); if (!w) return;
    w.updated = new Date().toISOString(); writeList(l);
  }
  // Save a page's document. In end-to-end mode, a full browser storage is reported once instead of failing silently.
  function save(kind, json){
    const ok = put(key(kind), json);
    if (!ok && !save.warned && cfg.toast) { save.warned = true; cfg.toast('Browser storage is full: save this scenario to a file and delete old scenarios'); }
    if (ok && isOn()) { clearTimeout(save.t); save.t = setTimeout(touch, 1500); }
    return ok;
  }
  // Start a scenario from documents (raw JSON objects or null). Returns the new id, or '' when storage is full.
  // opts.demo: the scenario holds the sample bowtie the Bowtie page shows in a fresh browser, not the person's own work.
  // Such a scenario goes away when a real one starts, unless it was edited first (edited() below).
  function create(name, docs, seed, opts){
    const l = readList();
    if (!(opts && opts.demo)) for (const w of l.list.filter(x => x.demo)) { for (const k of KINDS) { del(wsKey(w.id, k)); del(wsKey(w.id, k) + '.unsaved'); } l.list = l.list.filter(x => x !== w); }
    if (l.list.length >= MAX_WS) { if (cfg.toast) cfg.toast('You have ' + MAX_WS + ' scenarios. Delete one first.'); return ''; }
    const id = newId(), now = new Date().toISOString();
    for (const k of KINDS) if (docs && docs[k]) { if (!put(wsKey(id, k), typeof docs[k] === 'string' ? docs[k] : JSON.stringify(docs[k]))) { for (const k2 of KINDS) del(wsKey(id, k2)); if (cfg.toast) cfg.toast('Browser storage is full: delete a scenario first'); return ''; } }
    l.list.unshift(Object.assign({id, name:txt(name, 120) || 'Untitled scenario', seed:typeof seed === 'string' && SEED_RE.test(seed) ? seed : '', created:now, updated:now}, opts && opts.demo ? {demo:true} : {}));
    l.active = id; writeList(l); put(MODE_KEY, 'e2e');
    return id;
  }
  function rename(id, name){ const l = readList(), w = l.list.find(x => x.id === id); if (!w) return; w.name = txt(name, 120).trim() || w.name; delete w.demo; writeList(l); }
  // The person changed something in the open scenario: it is theirs now, keep it.
  function edited(){ if (!isOn()) return; const l = readList(), w = l.list.find(x => x.id === l.active); if (w && w.demo) { delete w.demo; writeList(l); } }
  function remove(id){
    const l = readList(); if (!l.list.some(x => x.id === id)) return;
    for (const k of KINDS) { del(wsKey(id, k)); del(wsKey(id, k) + '.unsaved'); }
    l.list = l.list.filter(x => x.id !== id);
    if (l.active === id) l.active = l.list[0] ? l.list[0].id : '';
    writeList(l);
    if (!l.list.length) put(MODE_KEY, 'standalone');
  }
  const leave = () => { if (cfg.beforeLeave) try { cfg.beforeLeave(); } catch(err) {} };
  // Navigate a moment after the storage writes that come just before: a browser can drop a write made in the same instant
  // the page navigates away (seen in Chromium on file:// pages, where the next page then missed the new mode or scenario).
  const go = url => { setTimeout(() => { location.href = url; }, 120); };
  const reload = (page) => { leave(); go(page ? PAGES[page] : location.pathname.split('/').pop() || PAGES[cfg.page]); };
  function switchTo(id){ const l = readList(); if (!l.list.some(x => x.id === id)) return; l.active = id; writeList(l); put(MODE_KEY, 'e2e'); reload(); }
  // Turn end-to-end mode on. The first time, the bowtie open in standalone mode becomes the first scenario; its trees and
  // tabletop come along only when they are about the same bowtie. Standalone documents are copied, never moved.
  function turnOn(){
    leave();
    if (!readList().list.length) {
      let bt = null; try { bt = JSON.parse(get(LEGACY.bowtie)); } catch(err) {}
      // The Bowtie page may show a diagram it has not saved yet (a fresh browser): use the one on screen.
      let demo = false;
      if ((!bt || typeof bt !== 'object') && cfg.current) { try { bt = cfg.current(); demo = !!bt; } catch(err) { bt = null; } }
      if (!bt || typeof bt !== 'object') { put(MODE_KEY, 'e2e'); flag(); leave(); go(PAGES.bowtie + '#scenario=new'); return; }
      const top = s => String(s || '').trim().toLowerCase();
      const btTop = top(bt.topEvent && bt.topEvent.label), btTitle = top(bt.title);
      const docs = {bowtie:bt};
      try { const t = JSON.parse(get(LEGACY.trees)); if (t && t.btLink && top(t.btLink.title) && (top(t.btLink.title) === btTitle || top(t.btLink.title) === btTop)) docs.trees = t; } catch(err) {}
      try { const x = JSON.parse(get(LEGACY.tabletop)); if (x && x.bowtie && btTop && top(x.bowtie.topEvent) === btTop) docs.tabletop = x; } catch(err) {}
      if (!create(bt.title || (bt.topEvent && bt.topEvent.label) || 'First scenario', docs, '', {demo})) return;
    }
    put(MODE_KEY, 'e2e'); flag(); reload();
  }
  // After the page reloads, say what changed, so turning the mode on never looks like nothing happened.
  const flag = () => { try { sessionStorage.setItem('riskstudio.justOn', '1'); } catch(err) {} };
  function announce(){
    let f = null; try { f = sessionStorage.getItem('riskstudio.justOn'); sessionStorage.removeItem('riskstudio.justOn'); } catch(err) {}
    const w = isOn() ? active() : null;
    if (!f || !w || !cfg.toast) return;
    cfg.toast('End-to-end is on. Scenario: ' + w.name + '. Decision trees and Tabletop now follow this bowtie (see the purple bar).');
    const bar = document.getElementById('wsbar'); if (bar) { bar.classList.add('wsflash'); setTimeout(() => bar.classList.remove('wsflash'), 2600); }
  }
  // The Bowtie page in end-to-end mode with no scenario yet (the templates were closed without a pick): the bowtie on
  // screen becomes the first scenario, so the mode is never on without a scenario to show.
  function adoptCurrent(){
    if (get(MODE_KEY) !== 'e2e' || active() || !cfg.current) return false;
    let bt = null; try { bt = cfg.current(); } catch(err) {}
    if (!bt || typeof bt !== 'object') return false;
    if (!create(bt.title || (bt.topEvent && bt.topEvent.label) || 'First scenario', {bowtie:bt}, '', {demo:!get(LEGACY.bowtie)})) return false;
    flag(); reload(); return true;
  }
  const markOn = () => { if (get(MODE_KEY) !== 'e2e') put(MODE_KEY, 'e2e'); };
  function turnOff(){ leave(); put(MODE_KEY, 'standalone'); reload(); }

  /* ----- scenario files: one JSON file with all three documents ----- */
  function bundle(){
    const w = active(); if (!w) return null;
    const out = {format:'risk-studio-scenario', version:1, name:w.name, seed:w.seed, saved:new Date().toISOString()};
    for (const k of KINDS) { try { out[k] = JSON.parse(get(wsKey(w.id, k))); } catch(err) { out[k] = null; } }
    return out;
  }
  const fileName = n => (String(n || 'scenario').replace(/[^\w\- ]+/g, '').trim().replace(/\s+/g, '-').toLowerCase().slice(0, 70) || 'scenario') + '.scenario.json';
  async function saveFile(){
    const b = bundle(); if (!b) return;
    const json = JSON.stringify(b, null, 1), name = fileName(b.name);
    if (window.showSaveFilePicker) {
      try { const h = await window.showSaveFilePicker({suggestedName:name, types:[{description:'Risk Studio scenario', accept:{'application/json':['.json']}}]}); const wr = await h.createWritable(); await wr.write(json); await wr.close(); if (cfg.toast) cfg.toast('Saved the scenario to ' + h.name); return; }
      catch(err) { if (err && err.name === 'AbortError') return; }
    }
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([json], {type:'application/json'})); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    if (cfg.toast) cfg.toast('Downloaded ' + name);
  }
  const isBundle = v => !!v && typeof v === 'object' && v.format === 'risk-studio-scenario';
  // Import a scenario file as a new scenario. Each document must look like its page's format; the pages normalize them on load.
  function importBundle(v){
    if (!isBundle(v)) return 'That is not a Risk Studio scenario file';
    const docs = {}, ok = {bowtie:d => Array.isArray(d.threats) && Array.isArray(d.consequences), trees:d => Array.isArray(d.trees) && Array.isArray(d.actions), tabletop:d => d.format === 'tabletop' || Array.isArray(d.modules)};
    for (const k of KINDS) { const d = v[k]; if (d == null) continue; if (typeof d !== 'object' || Array.isArray(d) || !ok[k](d)) return 'The scenario file has a damaged ' + NAMES[k].toLowerCase() + ' part'; docs[k] = d; }
    if (!docs.bowtie) return 'The scenario file has no bowtie';
    const name = txt(v.name, 120) || (typeof docs.bowtie.title === 'string' ? docs.bowtie.title : '') || 'Imported scenario';
    return create(name, docs, typeof v.seed === 'string' ? v.seed : '') ? '' : 'Could not store the scenario';
  }
  function openFile(){
    const inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.json,application/json';
    inp.onchange = () => { const f = inp.files && inp.files[0]; if (!f) return; if (f.size > MAX_FILE) { cfg.toast && cfg.toast('That file is too large'); return; }
      f.text().then(t => { let v = null; try { v = JSON.parse(t); } catch(err) {} const msg = importBundle(v); if (msg) { cfg.toast && cfg.toast(msg); return; } leave(); reload(); }); };
    inp.click();
  }

  /* ----- the bar under the header ----- */
  function summary(kind, id){
    let d = null; try { d = JSON.parse(get(wsKey(id, kind))); } catch(err) {}
    if (!d || typeof d !== 'object') return {ok:false, text:kind === 'bowtie' ? 'not started' : 'builds from the bowtie when you open it'};
    if (kind === 'bowtie') { const n = Array.isArray(d.threats) ? d.threats.length : 0, c = Array.isArray(d.consequences) ? d.consequences.length : 0; return {ok:true, text:n + ' threats, ' + c + ' consequences'}; }
    if (kind === 'trees') { const n = Array.isArray(d.trees) ? d.trees.length : 0; return {ok:n > 0, text:n + ' tree' + (n === 1 ? '' : 's')}; }
    let n = 0; for (const m of Array.isArray(d.modules) ? d.modules : []) n += m && Array.isArray(m.items) ? m.items.length : 0;
    return {ok:n > 0, text:n + ' timeline item' + (n === 1 ? '' : 's')};
  }
  function barHTML(){
    const l = readList(), w = l.list.find(x => x.id === l.active);
    if (!w) return '';
    const steps = KINDS.map((k, i) => { const s = summary(k, w.id); return `<a class="wsstep${k === cfg.page ? ' on' : ''}${s.ok ? ' ok' : ''}" href="${PAGES[k]}" title="${e(NAMES[k] + ': ' + s.text)}"><b>${i + 1}</b> ${e(NAMES[k])}<small>${e(s.text)}</small></a>` + (i < 2 ? '<span class="wsarrow" aria-hidden="true">→</span>' : ''); }).join('');
    return `<span class="wstag" title="End-to-end mode: the bowtie, its decision trees and the tabletop share one scenario">End-to-end</span>` +
      `<label class="wsname">Scenario <select id="wsSel" title="Switch scenario (all three pages follow)">${l.list.map(x => `<option value="${e(x.id)}"${x.id === w.id ? ' selected' : ''}>${e(x.name)}</option>`).join('')}</select></label>` +
      `<nav class="wssteps" aria-label="Scenario pages">${steps}</nav>` +
      `<span class="wsgrow"></span><div class="wsmenu"><button id="wsMore" aria-haspopup="menu" title="Scenario actions">Scenario ▾</button><div class="fpop wspop" role="menu" hidden>` +
      `<button data-ws="new" role="menuitem">New scenario…</button><button data-ws="rename" role="menuitem">Rename…</button><div class="fsep"></div>` +
      `<button data-ws="save" role="menuitem">Save scenario file…</button><button data-ws="open" role="menuitem">Open scenario file…</button><div class="fsep"></div>` +
      `<button data-ws="delete" role="menuitem">Delete this scenario…</button><button data-ws="off" role="menuitem">Switch to standalone mode</button></div></div>`;
  }
  function modeBtnHTML(){
    return isOn() ? `<span class="wsdot" aria-hidden="true"></span><span class="w-md">End-to-end</span>`
      : `<span class="wsdot off" aria-hidden="true"></span><span class="w-md">Standalone</span>`;
  }
  function renderBar(){
    const bar = document.getElementById('wsbar'), mb = document.getElementById('bWsMode');
    const on = isOn();
    document.body.classList.toggle('ws-on', on);
    if (mb) { mb.innerHTML = modeBtnHTML(); mb.title = on ? 'End-to-end mode: all pages share one scenario. Click to choose a mode.' : 'Standalone mode: each page has its own document. Click to choose a mode.'; mb.classList.toggle('on', on); }
    if (bar) { bar.hidden = !on; bar.innerHTML = on ? barHTML() : ''; }
  }
  function ask(title, body, buttons){
    if (!cfg.openModal) return;
    cfg.openModal(title, body, buttons.map((b, i) => `<button data-wsb="${i}"${b.primary ? ' class="primary"' : ''}>${e(b.label)}</button>`).join(''));
    const foot = document.getElementById('mFoot');
    if (foot) foot.querySelectorAll('[data-wsb]').forEach(el => { el.onclick = () => { const b = buttons[+el.dataset.wsb]; if (cfg.closeModal) cfg.closeModal(); if (b.go) b.go(); }; });
  }
  function chooseMode(){
    const on = isOn(), w = active();
    ask('End-to-end or standalone?',
      `<p><b>End-to-end</b>: the Bowtie page is where a scenario starts. Its decision trees and its tabletop exercise belong to the same scenario, and every page shows that scenario${w ? ` (now <b>${e(w.name)}</b>)` : ''}. A bar under the header names the scenario and links the three pages in order.</p>` +
      `<p><b>Standalone</b>: each page keeps its own document, as before. Pages link to each other only when you link them by hand.</p>` +
      `<p class="hint">Switching never deletes anything: standalone documents and scenarios are kept separately.${!on && !readList().list.length ? ' The first time, the bowtie open now becomes your first scenario, with its trees and tabletop when they are about the same bowtie.' : ''}</p>`,
      [{label:'Cancel'}, {label:on ? 'Keep end-to-end' : 'Keep standalone'}, {label:on ? 'Switch to standalone' : 'Turn on end-to-end', primary:true, go:on ? turnOff : turnOn}]);
  }
  function onMenu(act){
    const w = active(); if (!w) return;
    if (act === 'new') { if (cfg.page === 'bowtie' && cfg.newScenario) cfg.newScenario(); else { leave(); location.href = PAGES.bowtie + '#scenario=new'; } return; }
    if (act === 'rename') { ask('Rename scenario', `<label class="wslbl">Name<input type="text" id="wsNewName" maxlength="120" value="${e(w.name)}"></label>`, [{label:'Cancel'}, {label:'Rename', primary:true, go:() => {}}]);
      const inp = document.getElementById('wsNewName'), btn = document.querySelector('#mFoot [data-wsb="1"]');
      if (inp && btn) { inp.focus(); inp.select(); const go = () => { rename(w.id, inp.value); if (cfg.closeModal) cfg.closeModal(); renderBar(); }; btn.onclick = go; inp.onkeydown = ev => { if (ev.key === 'Enter') go(); }; }
      return; }
    if (act === 'save') { saveFile(); return; }
    if (act === 'open') { openFile(); return; }
    if (act === 'off') { turnOff(); return; }
    if (act === 'delete') ask('Delete this scenario?', `<p>This deletes <b>${e(w.name)}</b> from this browser: its bowtie, decision trees and tabletop exercise.</p><p class="hint">Files you saved are not touched. Save a scenario file first if you may want it back.</p>`,
      [{label:'Cancel'}, {label:'Save scenario file first', go:saveFile}, {label:'Delete', primary:true, go:() => { remove(w.id); reload(); }}]);
  }
  function init(c){
    cfg = Object.assign(cfg, c);
    renderBar(); announce();
    const rb = document.getElementById('bRestoreLast'); if (rb) rb.style.display = hasLast() ? '' : 'none';
    const bar = document.getElementById('wsbar'), mb = document.getElementById('bWsMode');
    if (mb) mb.onclick = chooseMode;
    if (bar) {
      bar.addEventListener('change', ev => { if (ev.target.id === 'wsSel') switchTo(ev.target.value); });
      bar.addEventListener('click', ev => {
        const more = ev.target.closest('#wsMore'), item = ev.target.closest('[data-ws]'), pop = bar.querySelector('.wspop');
        if (more && pop) { const r = more.getBoundingClientRect(); pop.hidden = !pop.hidden; pop.style.top = (r.bottom + 4) + 'px'; pop.style.left = Math.max(8, r.right - 230) + 'px'; return; }
        if (item) { if (pop) pop.hidden = true; onMenu(item.dataset.ws); return; }
        if (ev.target.closest('.wsstep')) leave();
      });
      document.addEventListener('click', ev => { const pop = bar.querySelector('.wspop'); if (pop && !pop.hidden && !ev.target.closest('.wsmenu')) pop.hidden = true; });
    }
    // Another tab changed the mode or the open scenario: follow it. Another page saved a document of this scenario: tell the page.
    window.addEventListener('storage', ev => {
      if (ev.key === MODE_KEY || (ev.key === LIST_KEY && (() => { try { return JSON.parse(ev.oldValue || '{}').active !== JSON.parse(ev.newValue || '{}').active; } catch(err) { return true; } })())) { location.reload(); return; }
      if (ev.key === LIST_KEY) { renderBar(); return; }
      const w = isOn() ? active() : null; if (!w || !ev.key) return;
      for (const k of KINDS) if (k !== cfg.page && ev.key === wsKey(w.id, k)) { renderBar(); if (cfg.onExternal) cfg.onExternal(k); }
    });
    // Coming back with the browser's Back button can show a cached page: bring it up to date.
    window.addEventListener('pageshow', ev => { if (ev.persisted) { renderBar(); if (isOn() && cfg.onExternal) KINDS.filter(k => k !== cfg.page).forEach(k => cfg.onExternal(k)); } });
  }
  // Built-in end-to-end sets: a bowtie template with its decision trees and a tabletop exercise.
  // Keep in step with the bowtie TEMPLATES, the tree TEMPLATES and the tabletop EXERCISES (tests/test_e2e_sets.py checks).
  const SETS = {
    ransomware:{top:'Ransomware executes in the corporate network', area:'Cybersecurity', trees:['ransomware', 'priv']},
    bec:{top:'Fraudulent payment instruction accepted', area:'Cybersecurity', trees:['bec']},
    priv:{top:'Privileged account compromised', area:'Cybersecurity', trees:['priv', 'cloud']},
    supply:{top:'Malicious code or access via a trusted supplier', area:'Cybersecurity', trees:['supply']},
    ot:{top:'Compromise of ICS data historian server', area:'Cybersecurity', trees:['ot', 'scada_comms']},
    ami_mdms_disconnect:{top:'Unauthorized remote disconnect commands sent from the MDMS', area:'AMI', trees:['ami_disconnect', 'mdms_contain', 'mdms_reconnect']},
    ami_hes:{top:'Head-end system unavailable', area:'AMI', trees:['ami_hes', 'hes_ransom']},
    ami_firmware:{top:'Defective firmware deployed to the meter population', area:'AMI', trees:['ami_firmware', 'fw_supply']},
    ami_backhaul:{top:'Loss of backhaul between collectors and head-end', area:'AMI', trees:['ami_backhaul']},
    ami_data:{top:'Inaccurate meter data reaches billing', area:'AMI', trees:['meter_data_integrity']},
    di_app:{top:'Untrusted or faulty code executes on meters', area:'AMI 2.0', trees:['di_app']},
    field_local:{top:'Unauthorized or erroneous local meter change', area:'AMI 2.0', trees:['field_tool']},
    gm_derms:{top:'Unsafe or failed DER dispatch', area:'Grid modernization', trees:['derms_dispatch']},
    grid_scada:{top:'Loss of SCADA communications', area:'Grid modernization', trees:['scada_comms', 'ot']},
    grid_substation:{top:'Physical intrusion at a substation', area:'Grid modernization', trees:['grid_substation']},
    gm_dr:{top:'DR event fails to deliver the load reduction', area:'Grid modernization', trees:['dr_event']},
    dp_exfil:{top:'Sensitive data exfiltrated or exposed from the data platform', area:'Data platform', trees:['dp_exfil', 'pii']},
    dp_misconfig:{top:'Misconfigured storage or access exposes lake data', area:'Data platform', trees:['dp_misconfig']},
    dp_classification:{top:'Sensitive data held without classification or handling controls', area:'Data platform', trees:['dp_classification']},
    dp_insider:{top:'Insider or compromised account misuses platform access', area:'Data platform', trees:['dp_insider', 'priv']},
    dp_integrity:{top:'Corrupted or poisoned data drives wrong decisions', area:'Data platform', trees:['dp_integrity']},
    dp_ransomware:{top:'Ransomware or destruction takes the data platform offline', area:'Data platform', trees:['dp_ransomware', 'ransomware']},
    dp_privacy:{top:'Privacy or CEII regulatory violation from the data platform', area:'Data platform', trees:['dp_privacy']}
  };
  // Help tab text, shown on all three pages.
  const HELP = `
<h4>Standalone or end-to-end</h4>
<ul><li>The round button next to the page switch shows the mode. <b>Standalone</b> (gray): each page keeps its own document, as before, and links to the other pages only when you link them by hand. <b>End-to-end</b> (purple): the bowtie, its decision trees and the tabletop exercise belong to one <b>scenario</b>, and every page shows that scenario.</li>
<li>Each page shows one document at a time. In a fresh browser every page opens blank; after that it reopens what you were working on. <b>New</b>, a template or starter, and <b>Open…</b> replace that page's document, and ask first (Cancel, Save first or Replace) when it has changes that are not saved to a file.</li>
<li>Switching modes never deletes anything. Standalone documents and scenarios are stored separately. The first time you turn end-to-end on, the bowtie open on the Bowtie page becomes your first scenario, with its trees and tabletop when they are about the same bowtie.</li></ul>
<h4>Working end to end</h4>
<ul><li><b>The bowtie is the entry point.</b> Start a scenario on the Bowtie page: <b>Scenario ▾ ▸ New scenario…</b>, <b>File ▸ New blank scenario</b> (a blank bowtie with empty trees and tabletop), a template, the guided builder, or opening a bowtie file. A bowtie about another top event asks whether to start a new scenario or replace this scenario's bowtie.</li>
<li>The purple bar under the header names the scenario and links the three pages in order: <b>1 Bowtie → 2 Decision trees → 3 Tabletop</b>, each with a short summary. A filled number means that page has content.</li>
<li><b>Decision trees</b> always link the scenario's bowtie. The first time you open them, they are built for you: the set's trees for an end-to-end set, otherwise the starter trees whose root is a threat or consequence in the bowtie.</li>
<li><b>Tabletop</b> always uses the scenario's bowtie and trees. The first time you open it, the exercise is built for you: the set's ready-made exercise, otherwise a draft with objectives, roles, modules, draft injects along the threat path, decision points from the trees and return-to-operations gates. Change the bowtie or trees and the exercise follows; the threat path, barrier play states and decision point links are kept by key.</li>
<li>Where the bowtie says systems are hosted (from the guided builder) shapes the exercise: a vendor-hosted system adds a vendor inject, a decision on the vendor connection and a vendor assurance gate; a cloud-hosted one adds a cloud tenant inject.</li>
<li><b>End-to-end sets</b> are marked in the Bowtie page's templates: cybersecurity, AMI, AMI 2.0, grid modernization and data platform scenarios, each with its bowtie, decision trees and a ready-made exercise.</li></ul>
<h4>Scenarios</h4>
<ul><li>Switch scenarios with the list in the bar; all pages follow, including other open tabs.</li>
<li><b>Scenario ▾</b> also has Rename, <b>Save scenario file…</b> (one <code>.scenario.json</code> file with all three documents), <b>Open scenario file…</b>, Delete and Switch to standalone. Each page's own File menu still saves just that page's document.</li>
<li>Scenarios live in this browser's storage. Save scenario files to keep or share them.</li></ul>`;
  // A page opens blank when nothing is saved in this browser. localStorage riskstudio.start = 'sample' opens the samples
  // instead (the ransomware bowtie and tree, the MDMS exercise): the tests use it, and so can a demo browser.
  const sample = () => get('riskstudio.start') === 'sample';
  // Before New, a template, a starter or Open replaces the document on screen: if it has changes that are not saved to a
  // file, ask Cancel / Save first / Replace (the choice Ben made for the planner's Open in Bowtie). o: {what, name,
  // unsaved, save: async () => true when saved, go}. Nothing to lose (blank, just opened, just saved): go straight on.
  function guard(o){
    if (!o.unsaved || !cfg.openModal) { o.go(); return; }
    ask('Replace the open ' + o.what + '?',
      `<p>The ${e(o.what)} open now${o.name ? `, <b>${e(o.name)}</b>,` : ''} has changes that are not saved to a file.</p>` +
      `<p class="hint"><b>Replace</b> keeps it in Undo until you close the page, but nowhere else. <b>Save first</b> saves it to a file, then replaces it.</p>`,
      [{label:'Cancel'}, {label:'Save first', go:async () => { let ok = false; try { ok = await o.save(); } catch(err) {} if (ok) o.go(); else if (cfg.toast) cfg.toast('Not saved, so the open ' + o.what + ' was kept'); }},
       {label:'Replace', primary:true, go:o.go}]);
  }
  // Standalone pages open BLANK in every new browser tab. What an earlier session left in browser storage is not loaded:
  // the first page opened in a tab moves each page's draft to riskstudio.last.<kind> (a tab keeps reloading and moving
  // between pages normally; sessionStorage marks the tab). File ▸ Restore last session brings a draft back on request.
  // Opening a copy of the app from another folder or a fresh download therefore never shows old work (Chrome and Edge
  // share one storage for all file:// pages). End-to-end scenarios are chosen work and are left alone.
  const LAST = 'riskstudio.last.', TAB_KEY = 'riskstudio.tab';
  (function stashDrafts(){
    try { if (sessionStorage.getItem(TAB_KEY)) return; sessionStorage.setItem(TAB_KEY, '1'); } catch(err) { return; }
    if (isOn() || sample()) return;
    for (const kind of Object.keys(LEGACY)) { const v = get(LEGACY[kind]); if (v && v !== '{}') put(LAST + kind, v); del(LEGACY[kind]); del(LEGACY[kind] + '.unsaved'); }
  })();
  const hasLast = () => !isOn() && !!get(LAST + cfg.page);
  function restoreLast(){
    const v = get(LAST + cfg.page); if (!v) return;
    if (put(LEGACY[cfg.page], v)) { del(LAST + cfg.page); location.reload(); } else if (cfg.toast) cfg.toast('Browser storage is full, so the last session could not be restored');
  }
  // File ▸ Clear data from this browser…: removes everything Risk Studio keeps in this browser (all three pages share it):
  // the open documents and their unsaved marks, scenarios, settings, custom apps and owners, imported templates and the
  // remembered templates folder. Keys are matched by Risk Studio's own prefixes, so other sites' data and other apps on the
  // same address are not touched. Files you saved are not touched. o: {what, name, unsaved, save: async () => true when saved}.
  const OWN_PREFIXES = ['bowtie-studio.', 'decision-trees.', 'tabletop.', 'riskstudio.', 'risk-studio.'];
  const OWN_DBS = ['bowtie-studio-templates', 'decision-trees-templates', 'tabletop-templates', 'risk-studio-templates'];
  function clearAll(){
    let keys = [];
    try { for (let i = 0; i < localStorage.length; i++) keys.push(localStorage.key(i)); } catch(err) {}
    keys.filter(k => k && OWN_PREFIXES.some(p => k.startsWith(p))).forEach(del);
    try { sessionStorage.clear(); } catch(err) {}
    OWN_DBS.forEach(n => { try { indexedDB.deleteDatabase(n); } catch(err) {} });
  }
  function clearData(o){
    o = o || {};
    const done = () => { clearAll(); location.href = location.pathname + location.search; };
    if (!cfg.openModal) { done(); return; }
    const btns = [{label:'Cancel'}];
    if (o.unsaved) btns.push({label:'Save first', go:async () => { let ok = false; try { ok = await o.save(); } catch(err) {} if (ok) done(); else if (cfg.toast) cfg.toast('Not saved, so nothing was cleared'); }});
    btns.push({label:'Clear data', primary:true, go:done});
    ask('Clear Risk Studio data from this browser?',
      '<p>This removes everything Risk Studio keeps in this browser, on every page (Bowtie, Decision trees and Tabletop):</p>' +
      '<ul><li>the diagram, trees and exercise you have open, and your scenarios</li><li>settings, custom applications, owners, and imported templates</li></ul>' +
      (o.unsaved ? `<p><b>${o.name ? e(o.name) : 'The open ' + e(o.what || 'document')} has changes that are not saved to a file</b>, and they will be lost.</p>` : '') +
      '<p class="hint">Files you saved or downloaded are not touched. Other sites and apps in this browser are not touched. The page reloads blank afterward.</p>', btns);
  }
  // The set a scenario's bowtie belongs to: the set with the same top event (this also covers scenarios adopted from
  // standalone mode, a bowtie replaced by another set's, and scenario files), else the set it was started from.
  function setOf(bowtie){
    const top = String((bowtie && bowtie.topEvent && (bowtie.topEvent.label || bowtie.topEvent)) || '').trim().toLowerCase();
    for (const [id, s] of Object.entries(SETS)) if (top && s.top.toLowerCase() === top) return id;
    const w = active(); return w && own(SETS, w.seed) ? w.seed : '';
  }
  return {HELP, setOf, sample, guard, clearData, hasLast, restoreLast, markOn, init, adoptCurrent, edited, isOn, active, key, read, save, create, switchTo, turnOn, turnOff, bundle, isBundle, importBundle, saveFile, openFile, renderBar, chooseMode, list:() => readList().list, remove, rename, SETS, LEGACY, PAGES};
})();
