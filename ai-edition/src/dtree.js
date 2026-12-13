/* AI edition adapter for the decision tree page (decision-tree.html). Uses the page's own globals: D, tree(),
   uid, TYPES, VIA, PHASE, CATS, DISR, TIME, REV, EVID, TIP, EFFORT, APPR, EFFECT, COST, openText, FILELINK. */
const PAGE = (() => {
  const keys = o => Object.entries(o).filter(([k]) => k).map(([k, v]) => `${k} (${typeof v === 'string' ? v : v.label})`).join(', ');
  const actionsBrief = () => D.actions.slice(0, 400).map(a => ({id:a.id, name:a.name, phase:a.phase, disruption:a.disruption, time:a.time, reversible:a.reversible}));
  const stripTree = t => JSON.parse(JSON.stringify(t, (k, v) => k === 'desc' ? undefined : v));
  const bowtie = () => {
    const b = D.btLink; if (!b) return '';
    const row = r => ({id:r.id || undefined, key:r.key || undefined, label:r.label, barriers:(r.barriers || []).slice(0, 30).map(x => ({id:x.id || undefined, key:x.key || undefined, label:x.label}))});
    return `\nLINKED BOWTIE "${b.title}" (a tree starts from one of its threats or consequences; link actions to the barriers they support):\n${JSON.stringify({threats:b.threats.map(row), consequences:b.consequences.map(row)})}\n`;
  };
  const schema = () => `Reply with ONLY one JSON object (no prose, no code fence) in this shape:
{"tree": {"name": string, "side": "prevention" (starts from a bowtie threat) or "mitigation" (starts from a consequence), "domain": "cyber" or "outage",
   "root": string (the threat or consequence it starts from), "rootId"?: string (its id in the linked bowtie), "rootKey"?: string (its key in the linked bowtie),
   "mtd"?: string (maximum tolerable downtime, e.g. "24 h"), "rto"?: string, "owner"?: string, "desc"?: string,
   "node": NODE (type "trigger")},
 "actions": [ACTION]   (only NEW actions, and EXISTING actions you changed, by their id)}
NODE = {"type": one of [${Object.keys(TYPES).join(', ')}], "label": string, "desc"?: string, "via": one of [${Object.keys(VIA).join(', ')}], "answer"?: string, "actionId"?: string, "timebox"?: string, "children": [NODE]}
ACTION = {"id": string, "name": string, "desc": string, "phase": one of [${Object.keys(PHASE).join(', ')}], "cat": one of [${Object.keys(CATS).join(', ')}],
  "disruption": one of ["1","2","3","4","5"], "time": one of [${Object.keys(TIME).filter(Boolean).join(', ')}], "reversible": one of [${Object.keys(REV).filter(Boolean).join(', ')}],
  "evidence": one of [${Object.keys(EVID).filter(Boolean).join(', ')}], "tipoff": one of [${Object.keys(TIP).filter(Boolean).join(', ')}], "effort": one of [${Object.keys(EFFORT).filter(Boolean).join(', ')}],
  "approval": one of [${Object.keys(APPR).filter(Boolean).join(', ')}], "effect": one of [${Object.keys(EFFECT).filter(Boolean).join(', ')}], "cost": one of [${Object.keys(COST).filter(Boolean).join(', ')}],
  "owner"?: string, "ref"?: string (framework or guidance reference), "links"?: [{"id"?: string, "key"?: string, "label": string}] (bowtie barriers it supports)}
Value meanings. disruption: ${Object.entries(DISR).filter(([k]) => k).map(([k, v]) => k + ' = ' + v.desc).join('; ')}. time: ${keys(TIME)}. reversible: ${keys(REV)}. evidence: ${keys(EVID)}. tipoff (adversary tip-off risk): ${keys(TIP)}. effort: ${keys(EFFORT)}. approval: ${keys(APPR)}. effect: ${keys(EFFECT)}. cost: ${keys(COST)}. phase: ${keys(PHASE)}.`;
  const rules = `Incident response decision trees: one tree per bowtie threat or consequence. The root is a "trigger" node (what was detected). Children run left to right in order. A "decision" node asks a question; each child of a decision has via "answer" and a short "answer" (e.g. "Yes", "No", "Unknown"). An "action" node does one response measure and MUST set "actionId" to an action's id (reuse an EXISTING action when one fits, otherwise define a new one in "actions" with an id starting "new_"); its label may be left empty. "via": "fallback" marks a more drastic or slower option used only if the parent step cannot be done; "parallel" marks steps done at the same time; "then" is the default. End branches with an "outcome" node. Prefer less disruptive, reversible, evidence-preserving steps first, and put drastic steps (shutdowns, disconnecting sites, mass resets) behind decisions or fallbacks. Rate every new action honestly. Cite real guidance in "ref" where it fits (CISA playbooks, NIST SP 800-61r3, NIST SP 800-34, NERC CIP-008, NERC EOP-004, vendor guidance). Use American English. Keep the tree to about 8 to 25 nodes unless asked otherwise, and the whole answer under about 40 KB.`;
  const fixIds = (n, seen) => { if (!n || typeof n !== 'object') return; if (typeof n.id !== 'string' || seen.has(n.id)) n.id = uid(); seen.add(n.id); (Array.isArray(n.children) ? n.children : []).forEach(c => fixIds(c, seen)); };
  return {
    draftKey:'decision-trees.ai-draft',
    ask:'Describe the incident, or the change you want',
    placeholder:'For example: Our AMI head-end in the vendor\'s cloud is unreachable. Decide when to fail over to the secondary region, when to call the vendor, and when to suspend remote disconnects.',
    emptyMsg:'Describe the incident or the change first.',
    buttonTitle:'Describe an incident and Claude builds or extends a decision tree',
    iconLeft:'#3b6cf6', iconRight:'#2fb170',
    examples:[
      {short:'Ransomware on OT', mode:'new', text:'Ransomware detected on an engineering workstation that can reach the SCADA network. Decide whether to isolate the OT network, when to switch to manual operations, and who must approve each step.'},
      {short:'Cellular backhaul loss', mode:'new', text:'AMI collectors stop reporting because a cellular carrier has a regional outage. Walk through confirming the cause, switching carriers on dual-SIM collectors, and when to dispatch field crews.'},
      {short:'Add fallbacks', mode:'extend', text:'Add "if not possible" fallbacks to every action in this tree that could fail, and a decision before the most disruptive step.'}
    ],
    modes:() => [{id:'new', label:'New tree from my description'}, {id:'extend', label:'Change or extend the tree shown'}],
    defaultMode:() => { const t = tree(); return t && t.node && t.node.children && t.node.children.length ? 1 : 0; },
    prompt(mode, text){
      const head = `You build incident response decision trees for a risk diagram tool. ${rules}
${bowtie()}
EXISTING ACTIONS in the shared library (reuse them by id; brief):
${JSON.stringify(actionsBrief())}
`;
      if (mode === 'extend') {
        return {prompt:`${head}
CURRENT TREE (descriptions left out to save space):
${JSON.stringify(stripTree(tree()))}

THE USER ASKS:
"""${text}"""

Return the WHOLE updated tree. Keep every node the user did not ask to remove, with its "id" unchanged; give new nodes no "id". ${schema()}`};
      }
      return {prompt:`${head}
THE USER DESCRIBES THIS INCIDENT:
"""${text}"""

Build one new decision tree for it. ${schema()}`};
    },
    apply(mode, raw){
      if (!raw || typeof raw !== 'object') return false;
      const t = raw.tree && typeof raw.tree === 'object' && !Array.isArray(raw.tree) ? Object.assign({}, raw.tree) : null;
      if (!t || !t.node) return false;
      const cur = tree();
      t.id = mode === 'extend' && cur ? cur.id : uid();
      if (mode === 'extend' && cur) { t.bowtie = cur.bowtie; if (!t.rootId) t.rootId = cur.rootId; if (!t.rootKey) t.rootKey = cur.rootKey; }
      else if (D.btLink) t.bowtie = D.btLink.title;
      // node ids: keep the current tree's ids, never collide with another tree's
      const seen = new Set(); for (const o of D.trees) if (o.id !== t.id) walkNodes(o.node, n => seen.add(n.id));
      fixIds(t.node, seen);
      // actions: new ones are added, changed existing ones replace theirs (matched by id)
      const acts = D.actions.map(a => Object.assign({}, a)), byId = new Map(acts.map((a, i) => [a.id, i]));
      for (const a of (Array.isArray(raw.actions) ? raw.actions.slice(0, 200) : [])) {
        if (!a || typeof a !== 'object' || typeof a.id !== 'string') continue;
        if (byId.has(a.id)) acts[byId.get(a.id)] = Object.assign({}, acts[byId.get(a.id)], a, {id:a.id});
        else { acts.push(a); byId.set(a.id, acts.length - 1); }
      }
      const trees = mode === 'extend' && cur ? D.trees.map(o => o.id === t.id ? t : o) : D.trees.concat([t]);
      const file = Object.assign({}, D, {actions:acts, trees, cur:t.id});
      return openText(JSON.stringify(file), 'Claude');
    },
    doneMsg:mode => mode === 'new' ? 'Claude added a new tree. Undo (Ctrl+Z) to go back.' : 'Claude updated the tree. Undo (Ctrl+Z) to go back.',
    help:`<h4>What it does</h4>
<ul><li>This is the AI edition of Risk Studio's Decision trees page, running inside Claude. <b>Ask Claude</b> (the ✦ button in the toolbar, or the first item in the <b>File</b> menu, in Edit mode) adds a new tree from a description of an incident, or changes the tree shown: add decisions, fallbacks or steps, re-order by disruption, or tidy wording.</li>
<li>Claude reuses actions already in your action library where it can, rates new actions (disruption, time, reversibility and so on) and links them to the barriers of a linked bowtie. Check its ratings: they are a first draft.</li>
<li>The answer is checked the same way as opening a JSON file, then applied in one step. <b>Undo</b> (Ctrl+Z) brings back what you had.</li></ul>
<h4>Your data</h4>
<ul><li>When you press <b>Build with Claude</b>, your description, the tree shown (for a change), a short list of your actions and the linked bowtie's labels are sent to Claude on your own account. Nothing is sent before you press it.</li>
<li>Trees are kept in this browser, as in the offline version. Use <b>Save</b> to keep a JSON copy: exports and saves ask you to confirm the download.</li></ul>
<h4>Differences from the offline version</h4>
<ul><li>Open and Save use an upload and a download, not a linked file, so auto-save to a file is off.</li>
<li>The offline version (decision-tree.html in the risk-studio repository) has no network access and no AI.</li></ul>`
  };
})();
