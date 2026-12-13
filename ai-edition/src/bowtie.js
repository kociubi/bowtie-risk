/* AI edition adapter for the bowtie page (index.html). Uses the page's own globals: D, LIB, TY, EFF, LIKE,
   SEV, STATUS, THREAT_CATS, CONS_CATS, openText, FILELINK. */
const PAGE = (() => {
  const keys = o => Object.entries(o).filter(([k]) => k).map(([k, v]) => `${k} (${v.label || v})`).join(', ');
  const libList = g => Object.values(LIB[g] || {}).map(v => v[0]).join(' | ');
  const strip = d => JSON.parse(JSON.stringify(d, (k, v) => (k === 'desc' || k === 'apps' || k === 'gen' || k === 'customApps' || k === 'settings' || k === 'hosting' || k === 'scope') ? undefined : v));
  const descMap = d => { const m = new Map(); JSON.stringify(d, (k, v) => { if (v && typeof v === 'object' && typeof v.id === 'string' && typeof v.desc === 'string' && v.desc) m.set(v.id, v.desc); return v; }); return m; };
  const restore = (d, m) => JSON.stringify(d, (k, v) => { if (v && typeof v === 'object' && !Array.isArray(v) && typeof v.id === 'string' && !v.desc && m.has(v.id)) return Object.assign({}, v, {desc:m.get(v.id)}); return v; });
  const schema = () => `Reply with ONLY one JSON object (no prose, no code fence) in this shape:
{"title": string,
 "hazard": {"label": string},
 "topEvent": {"label": string},
 "threats": [{"id"?: string, "label": string, "desc"?: string, "likelihood": one of [${Object.keys(LIKE).filter(Boolean).join(', ')}], "cat": one of [${Object.keys(THREAT_CATS).join(', ')}],
   "barriers": [BARRIER]}],
 "consequences": [{"id"?: string, "label": string, "desc"?: string, "severity": one of [${Object.keys(SEV).filter(Boolean).join(', ')}], "cat": one of [${Object.keys(CONS_CATS).join(', ')}],
   "barriers": [BARRIER]}]}
BARRIER = {"id"?: string, "label": string, "desc"?: string, "type": one of [${Object.values(TY).map(t => JSON.stringify(t)).join(', ')}],
  "eff": one of [${Object.keys(EFF).join(', ')}], "status": "" or one of [${Object.keys(STATUS).join(', ')}], "owner"?: string, "ref"?: string,
  "escalations"?: [{"label": string, "barriers": [BARRIER without escalations]}]}
Value meanings. likelihood: ${keys(LIKE)}. severity: ${keys(SEV)}. eff: ${keys(EFF)}. status: ${keys(STATUS)}.
Threat cat: ${Object.entries(THREAT_CATS).map(([k, v]) => k + ' = ' + v.desc).join('; ')}.
Consequence cat: ${Object.entries(CONS_CATS).map(([k, v]) => k + ' = ' + v.desc).join('; ')}.`;
  const rules = `Bowtie method: the hazard is the source of risk kept under control, the top event is the moment control is lost (one event, not a cause or an effect). Threats (left) cause the top event; preventive barriers sit on each threat. Consequences (right) follow it; mitigating barriers sit on each consequence. A barrier is a specific control that on its own can stop the sequence (not a vague goal). Escalation factors are conditions that weaken a barrier; give them their own barriers only where it matters.
Guidance: aim for 4 to 7 threats and 3 to 6 consequences, each with 2 to 5 barriers, unless asked otherwise. Order barriers from the threat toward the top event (left side) and from the top event toward the consequence (right side). Give realistic likelihood, severity, type and a framework reference in "ref" where one fits (CIS v8, NIST CSF 2.0, NERC CIP, NISTIR 7628, IEC 62351, ANSI C12, ISO 27001). Set "eff" to unknown and "status" to "" unless the user says how well a control works or whether it is in place. Put owners only where the user names roles or teams.
Reuse the EXACT label of a library item below whenever it fits (the app then adds its standard description and references); leave "desc" out for those. For items you invent, write a short "desc" (one or two sentences, plain text or simple Markdown). Use American English. Keep the whole answer under about 40 KB.`;
  const library = () => `LIBRARY (labels, separated by " | ")
Threats: ${libList('threats')}
Preventive barriers: ${libList('prev')}
Mitigating barriers: ${libList('mit')}
Consequences: ${libList('cons')}
Escalation factors: ${libList('esc')}`;
  return {
    draftKey:'bowtie-studio.ai-draft',
    ask:'Describe the scenario, or the change you want',
    placeholder:'For example: Cellular backhaul outage for our AMI network. The head-end runs in the vendor\'s AWS. We have dual-carrier modems on about half the collectors. Add the field crew and customer-call consequences.',
    emptyMsg:'Describe the scenario or the change first.',
    buttonTitle:'Describe a scenario and Claude builds or extends the bowtie',
    iconLeft:'#3b6cf6', iconRight:'#e5484d',
    examples:[
      {short:'Ransomware at a utility', mode:'new', text:'Ransomware reaching the corporate network of a mid-size electric utility, with risk of spreading to the OT network. We have EDR and offline backups; MFA is in progress for VPN.'},
      {short:'AMI head-end outage', mode:'new', text:'Head-end system (HES) for our AMI meters is hosted by the vendor in AWS and becomes unavailable for more than 24 hours. Focus on billing, remote connect/disconnect and outage detection impacts.'},
      {short:'Add escalation factors', mode:'extend', text:'Add escalation factors (and barriers for them) to the three most important barriers in this diagram.'},
      {short:'Mark status', mode:'extend', text:'Mark every awareness and training barrier as implemented, and every MFA barrier as in progress.'}
    ],
    modes:() => [{id:'new', label:'New bowtie from my description'}, {id:'extend', label:'Change or extend this bowtie'}],
    defaultMode:() => ((D.threats || []).length + (D.consequences || []).length) > 0 ? 1 : 0,
    prompt(mode, text){
      if (mode === 'extend') {
        const cur = strip(D);
        return {descs:descMap(D), prompt:`You edit bowtie risk diagrams for a risk diagram tool. ${rules}

CURRENT DIAGRAM (descriptions left out to save space):
${JSON.stringify(cur)}

THE USER ASKS:
"""${text}"""

Return the WHOLE updated diagram. Keep every existing item the user did not ask to remove, with its "id" and fields unchanged; give new items no "id". ${schema()}

${library()}`};
      }
      return {prompt:`You build bowtie risk diagrams for a risk diagram tool. ${rules}

THE USER DESCRIBES THIS SCENARIO:
"""${text}"""

Build a complete bowtie for it. ${schema()}

${library()}`};
    },
    apply(mode, raw, ctx){
      let d = raw && typeof raw.diagram === 'object' ? raw.diagram : raw;
      d = Object.assign({}, d);
      // keep the user's own settings, hosting and custom apps; Claude only changes content
      d.settings = D.settings;
      if (mode === 'extend') { d.hosting = D.hosting; d.scope = D.scope; d = JSON.parse(restore(d, ctx.descs || new Map())); }
      delete d.customApps;
      // ids: only the current diagram's ids are kept, each once; everything else gets a fresh id from the app
      const known = new Set(); JSON.stringify(D, (k, v) => { if (k === 'id' && typeof v === 'string') known.add(v); return v; });
      const seen = new Set();
      d = JSON.parse(JSON.stringify(d, function(k, v){
        if (k === 'id' && this && typeof this === 'object' && !Array.isArray(this)) { if (mode === 'extend' && typeof v === 'string' && known.has(v) && !seen.has(v)) { seen.add(v); return v; } return undefined; }
        return v;
      }));
      const ok = openText(JSON.stringify(d), 'Claude');
      if (ok && mode === 'new' && window.FILELINK) FILELINK.detach();
      return ok;
    },
    doneMsg:mode => mode === 'new' ? 'Claude built a new bowtie. Undo (Ctrl+Z) to go back.' : 'Claude updated the bowtie. Undo (Ctrl+Z) to go back.',
    help:`<h4>What it does</h4>
<ul><li>This is the AI edition of Risk Studio's Bowtie page, running inside Claude. <b>Ask Claude</b> (the ✦ button in the toolbar, or the first item in the <b>File</b> menu, in Edit mode) builds a new bowtie from a description of your scenario, or changes the bowtie you have open: add threats, escalation factors or barriers, set status, owners or likelihood, or tidy wording.</li>
<li>Claude reuses the built-in threat and barrier library where it fits, so those boxes get the standard descriptions and framework references. Check everything it writes: it is a first draft, not an assessment.</li>
<li>The answer is checked the same way as opening a JSON file, then replaces the diagram in one step. <b>Undo</b> (Ctrl+Z) brings back what you had.</li></ul>
<h4>Your data</h4>
<ul><li>When you press <b>Build with Claude</b>, your description and (for a change) the diagram without its descriptions are sent to Claude on your own account. Nothing is sent before you press it. Your hosting choices, settings and custom applications are kept as they are.</li>
<li>Diagrams are kept in this browser, as in the offline version. Use <b>Save</b> to keep a JSON copy: exports and saves ask you to confirm the download.</li></ul>
<h4>Differences from the offline version</h4>
<ul><li>Open and Save use an upload and a download, not a linked file, so auto-save to a file is off.</li>
<li>PDF presentation printing works in the desktop app (<b>File ▸ Install as desktop app</b>, from the Claude desktop app). PowerPoint, Excel, SVG and PNG exports work everywhere.</li>
<li>The offline version (index.html in the risk-studio repository) has no network access and no AI.</li></ul>`
  };
})();
