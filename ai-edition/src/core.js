/* AI edition core, shared by both pages. Lights up only inside Claude: the "Ask Claude" button
   (sample capability), saving exports through the downloads capability, and installing as a desktop app.
   Everything Claude returns is applied with the page's own openText(), the same validation as opening a
   JSON file, so it can be undone with Undo. PAGE (defined by the page adapter before this file) supplies
   the page-specific prompt and merge rules. */
const AIC = {sample:null, downloads:null, desktop:null, busy:null};
const aiEsc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const aiUse = name => (window.claude && typeof window.claude.use === 'function') ? window.claude.use(name).catch(() => null) : Promise.resolve(null);

// Exports: route the page's download() through the downloads capability (frames cannot download directly).
window.download = function(blob, name){
  if (!AIC.downloads) { toast('Saving files is not available in this view'); return; }
  AIC.downloads.save({filename:name, data:blob}).catch(e => {
    if (e && e.code === 'declined') return;
    toast(e && e.code === 'rejected_extension' ? 'This file type cannot be saved here' : 'Could not save ' + name);
  });
};
// Printing (PDF presentation) only works in the installed desktop app.
window.print = function(){
  if (AIC.desktop && AIC.desktop.window && AIC.desktop.window.print) { AIC.desktop.window.print().catch(() => toast('Printing failed. Click in the page and try again.')); return; }
  toast('PDF printing needs the desktop app (File ▸ Install as desktop app) or the offline version. PowerPoint export works here.');
};

const AI_ICON = '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M12 2.5l1.9 5.6 5.6 1.9-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.9z" fill="currentColor"/><path d="M19 15l.8 2.2 2.2.8-2.2.8L19 21l-.8-2.2-2.2-.8 2.2-.8z" fill="currentColor"/></svg>';

function aiErrText(e){
  const c = e && e.code;
  if (c === 'not_granted' || c === 'sampling_disabled' || c === 'not_declared' || c === 'capability_disabled' || c === 'capability_removed') return 'Claude is not available for this page or account.';
  if (c === 'rate_limited') return e.reason === 'usage_limit' ? 'You have reached your Claude usage limit. Try again later.' : 'Too many requests right now. Wait a moment, then try again.';
  if (c === 'session_expired') return 'Your Claude session expired. Sign in again, then retry.';
  if (c === 'refused') return 'Claude declined this request. Try rewording it.';
  if (c === 'prompt_too_large') return 'The diagram is too large to send. Try "New" instead of "Extend", or a smaller file.';
  if (c === 'invalid_json' || c === 'empty_completion') return 'Claude\'s answer could not be read as a diagram. Try again, or ask for less.';
  if (c === 'bad_output') return e.message;
  return 'Something went wrong talking to Claude. Try again.';
}
// Pull the JSON object out of Claude's answer (whole text, a fenced block, or first { to last }).
function aiParse(text){
  const t = String(text || '').trim();
  const tries = [t];
  const f = t.match(/```(?:json)?\s*([\s\S]*?)```/); if (f) tries.push(f[1]);
  const a = t.indexOf('{'), b = t.lastIndexOf('}'); if (a >= 0 && b > a) tries.push(t.slice(a, b + 1));
  for (const s of tries) { try { const v = JSON.parse(s); if (v && typeof v === 'object' && !Array.isArray(v)) return v; } catch (e) {} }
  throw {code:'bad_output', message:'Claude\'s answer could not be read as a diagram (it may have been cut short). Try again, or ask for less.'};
}

function aiOpen(){
  if (AIC.busy) return;
  const modes = PAGE.modes().map((m, i) => `<label><input type="radio" name="aiMode" value="${aiEsc(m.id)}"${m.disabled ? ' disabled' : ''}${i === PAGE.defaultMode() ? ' checked' : ''}> ${aiEsc(m.label)}</label>`).join('');
  const ex = PAGE.examples.map((x, i) => `<button type="button" data-ex="${i}">${aiEsc(x.short)}</button>`).join('');
  openModal('Ask Claude', `<form class="ai-form" id="aiForm">
    <div class="ai-modes" role="radiogroup" aria-label="What Claude should do">${modes}</div>
    <label class="ai-l" for="aiText">${aiEsc(PAGE.ask)}</label>
    <textarea id="aiText" maxlength="6000" placeholder="${aiEsc(PAGE.placeholder)}"></textarea>
    <div class="ai-ex" aria-label="Examples">${ex}</div>
    <div class="ai-status" id="aiStatus" role="status" aria-live="polite"></div>
    <pre class="ai-out" id="aiOut" hidden></pre>
    <p class="ai-note">Claude's answer is checked like an opened file before it replaces or changes your work. Undo (Ctrl+Z) brings back what you had. Uses your own Claude account.</p>
  </form>`, `<button id="aiStop" hidden>Stop</button><button id="aiCancel">Close</button><button class="primary" id="aiGo">${AI_ICON} Build with Claude</button>`);
  const box = $('#aiText');
  try { box.value = sessionStorage.getItem(PAGE.draftKey) || ''; } catch (e) {}
  box.addEventListener('input', () => { try { sessionStorage.setItem(PAGE.draftKey, box.value); } catch (e) {} });
  $('#mBody').onclick = e => { const b = e.target.closest('[data-ex]'); if (b) { const x = PAGE.examples[+b.dataset.ex]; box.value = x.text; const r = document.querySelector(`input[name="aiMode"][value="${x.mode}"]`); if (r && !r.disabled) r.checked = true; box.dispatchEvent(new Event('input')); box.focus(); } };
  $('#aiForm').onsubmit = e => { e.preventDefault(); aiRun(); };
  $('#aiGo').onclick = aiRun;
  $('#aiCancel').onclick = () => { if (AIC.busy) AIC.busy.abort(); closeModal(); };
  $('#aiStop').onclick = () => { if (AIC.busy) AIC.busy.abort(); };
  setTimeout(() => box.focus(), 0);
}

async function aiRun(){
  const box = $('#aiText'), st = $('#aiStatus'), out = $('#aiOut');
  const text = box.value.trim();
  const modeEl = document.querySelector('input[name="aiMode"]:checked');
  const mode = modeEl ? modeEl.value : PAGE.modes()[0].id;
  if (!text) { st.className = 'ai-status err'; st.textContent = PAGE.emptyMsg; box.focus(); return; }
  if (!AIC.sample) { st.className = 'ai-status err'; st.textContent = 'Claude is not available in this view.'; return; }
  const ctl = new AbortController(); AIC.busy = ctl;
  const go = $('#aiGo'), stop = $('#aiStop');
  go.disabled = true; stop.hidden = false; box.disabled = true;
  st.className = 'ai-status'; st.textContent = 'Claude is thinking… (a full diagram usually takes 30 to 90 seconds)';
  out.hidden = true; out.textContent = '';
  let ctx;
  try {
    ctx = PAGE.prompt(mode, text);
    const res = await AIC.sample(ctx.prompt, {signal:ctl.signal, modelTier:'default', cache:false,
      onText: ({text}) => { out.hidden = false; out.textContent = text; out.scrollTop = out.scrollHeight; st.textContent = `Claude is writing… ${Math.round(text.length / 100) / 10} KB`; }});
    if (res.truncated) throw {code:'bad_output', message:'Claude\'s answer was cut short. Ask for a smaller diagram, or fewer changes at a time.'};
    const raw = aiParse(res.text);
    const ok = PAGE.apply(mode, raw, ctx);
    if (!ok) throw {code:'bad_output', message:'The result did not pass the file checks, so nothing was changed.'};
    AIC.busy = null; closeModal();
    try { sessionStorage.removeItem(PAGE.draftKey); } catch (e) {}
    toast(PAGE.doneMsg(mode));
    return;
  } catch (e) {
    if (e && e.code === 'cancelled') { st.className = 'ai-status'; st.textContent = 'Stopped. Nothing was changed.'; }
    else { st.className = 'ai-status err'; st.textContent = aiErrText(e); }
    if (e && (e.code === 'not_granted' || e.code === 'sampling_disabled' || e.code === 'not_declared')) { const b = $('#bAsk'); if (b) b.hidden = true; }
  } finally {
    if (AIC.busy === ctl) AIC.busy = null;
    if ($('#aiGo')) { $('#aiGo').disabled = false; $('#aiStop').hidden = true; $('#aiText').disabled = false; }
  }
}

function aiIcon(){
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect ? g.roundRect(8, 8, 240, 240, 52) : g.rect(8, 8, 240, 240); g.fill();
  g.fillStyle = PAGE.iconLeft; g.beginPath(); g.moveTo(34, 64); g.lineTo(118, 128); g.lineTo(34, 192); g.closePath(); g.fill();
  g.fillStyle = PAGE.iconRight; g.beginPath(); g.moveTo(222, 64); g.lineTo(138, 128); g.lineTo(222, 192); g.closePath(); g.fill();
  g.fillStyle = '#ff8a3c'; g.beginPath(); g.arc(128, 128, 30, 0, Math.PI * 2); g.fill();
  return c.toDataURL('image/png');
}

function aiBoot(){
  // Help tab
  if (typeof HELP === 'object' && HELP) HELP.claude = {title:'Ask Claude (AI edition)', body:PAGE.help};
  // Toolbar button, shown once Claude answers that sampling can work here
  const ask = document.createElement('button');
  ask.id = 'bAsk'; ask.hidden = true; ask.className = 'edit-only';
  ask.title = PAGE.buttonTitle; ask.innerHTML = AI_ICON + '<span class="w-md"> Ask Claude</span>';
  ask.onclick = aiOpen;
  const anchor = $('#bSearch') || $('#bHelp'); anchor.parentNode.insertBefore(ask, anchor);
  // File menu item too (always listed in Edit, so it is easy to find; explains itself when Claude is not available)
  const pop0 = document.querySelector('#fileMenu .fpop');
  const fi = document.createElement('button'); fi.id = 'bAskMenu'; fi.className = 'edit-only'; fi.setAttribute('role', 'menuitem');
  fi.title = PAGE.buttonTitle; fi.textContent = 'Ask Claude to build or change…';
  fi.onclick = () => { if (AIC.sample) aiOpen(); else toast(AIC.ready ? 'Ask Claude is not available in this window. Open the artifact in Claude, or check that Claude is allowed for it.' : 'Ask Claude is still starting. Try again in a moment.'); };
  if (pop0) { const sep0 = document.createElement('div'); sep0.className = 'fsep edit-only'; pop0.prepend(fi, sep0); }
  aiUse('sample').then(s => { AIC.sample = s; AIC.ready = true; if (s) ask.hidden = false; });
  aiUse('downloads').then(d => { AIC.downloads = d; });
  aiUse('desktop').then(async d => {
    AIC.desktop = d;
    if (!d) return;
    if (d.app && d.app.dock) { d.app.dock.setIcon(aiIcon()).catch(() => {}); return; }
    let state = 'unavailable'; try { state = await d.install.state(); } catch (e) {}
    if (state !== 'available' && !(state === 'installed' && d.install.open)) return;
    const pop = document.querySelector('#fileMenu .fpop'); if (!pop) return;
    const sep = document.createElement('div'); sep.className = 'fsep';
    const b = document.createElement('button'); b.setAttribute('role', 'menuitem'); b.id = 'bInstall';
    const label = s => { b.textContent = s === 'installed' ? 'Open desktop app' : 'Install as desktop app…'; b.dataset.state = s; };
    label(state);
    b.onclick = async () => {
      try { const r = b.dataset.state === 'installed' ? await d.install.open() : await d.install.request(); if (r === 'installed') label('installed'); }
      catch (e) { toast('Could not install the app'); }
    };
    pop.append(sep, b);
  });
}
aiBoot();
