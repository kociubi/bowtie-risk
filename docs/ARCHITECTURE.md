# Risk Studio architecture

How Risk Studio is built: the pages, the patterns they share, how data is stored and linked, how exports work, how the pages are kept safe, how the AI edition is built and how everything is tested. The person's side of it, with diagrams of the key journeys (starting and replacing a document, bowtie to decision trees to tabletop in both modes), is in [USER-JOURNEYS.md](USER-JOURNEYS.md).

## 1. The big picture

Risk Studio is a set of **self-contained HTML pages**. Each page holds its own HTML, CSS and vanilla JavaScript in one file, with no frameworks, no build step, no third-party code and no network access. You open a page straight from disk (`file://`) or from any static web server.

```mermaid
flowchart LR
  subgraph Repo["Repository"]
    IDX["index.html<br/>Bowtie page"]
    DT["decision-tree.html<br/>Decision trees page"]
    TT["tabletop.html<br/>Tabletop planner<br/>(experimental)"]
    AIE["ai-edition/<br/>build.py + src/"]
    TESTS["tests/<br/>Playwright suite"]
    SEC["security/<br/>ESLint security scan"]
    CT["custom-templates/<br/>example templates"]
    SH["shared/workspace.js + .css<br/>scenario workspace (RS)<br/>copied into each page"]
  end
  subgraph Browser["User's browser"]
    LS[("localStorage<br/>autosave + settings")]
    IDB[("IndexedDB<br/>templates folder handle,<br/>saved templates")]
    FS[("Files on disk<br/>.json, .svg, .png,<br/>.xlsx, .pptx, PDF")]
  end
  IDX <--> LS
  DT <--> LS
  IDX <--> IDB
  DT <--> IDB
  IDX <--> FS
  DT <--> FS
  IDX <-. "page switch +<br/>#barrier= / #root= links" .-> DT
  TT <--> LS
  TT <--> FS
  TT -. "links bowtie + trees,<br/>Open in Bowtie" .-> IDX
  TT -.-> DT
  SH -. "tools/sync_shared.py" .-> IDX
  SH -.-> DT
  SH -.-> TT
  AIE -- "reads pages, writes<br/>ai-edition/dist/" --> IDX
  AIE --> DT
  TESTS -- "drive in headless Chromium" --> IDX
  TESTS --> DT
```

| Page | File | Size | Main job |
|---|---|---|---|
| Bowtie | `index.html` | about 4,800 lines | Bowtie diagrams: templates, guided builder, hosting tailoring, table register, presentation |
| Decision trees | `decision-tree.html` | about 2,600 lines | Incident response trees built from a shared, rated action library |
| Tabletop (experimental) | `tabletop.html` | about 2,000 lines | Plans a tabletop exercise from a bowtie and decision trees: setup, scenario, inject timeline, decision points, return to operations, evaluation, outputs |

The scenario workspace code (`RS`, section 4) is the one piece all three pages share. It lives in `shared/workspace.js` and `shared/workspace.css`, and `python tools/sync_shared.py` copies it into each page between `RS-SHARED` and `RS-CSS` markers, so the pages stay single files. `tests/test_e2e_mode.py` fails if a copy is out of date.

Why single files: a page can be emailed, downloaded or opened on a locked-down work laptop with nothing to install, and a security reviewer can read the whole app in one place.

## 2. Inside a page

Every page follows the same structure, top to bottom:

1. `<meta http-equiv="Content-Security-Policy">` (see section 7)
2. `<style>`: the whole stylesheet, with light, dark and print themes as CSS variables
3. `<header>`: brand, the page switch (Bowtie / Decision trees / Tabletop), mode switch, View / Edit switch, File menu, toolbar
4. Main area (SVG canvas or table), side panel, dialogs
5. One `<script>`: constants and libraries, then state, then rendering, then panel, then file handling, then startup

### State, rendering and undo

Each page keeps the whole document in one plain object, `D`. Every change goes through one function, so undo, rendering and saving can never get out of step.

```mermaid
flowchart LR
  UI["User action<br/>(panel, inline edit,<br/>table cell, drag)"] --> M["mutate(fn)"]
  M --> U["pushUndo(snapshot())<br/>JSON copy of D"]
  M --> F["fn() changes D"]
  F --> C["commit()"]
  C --> R["render()<br/>layout + SVG"]
  C --> P["renderPanel()"]
  C --> S["persist()<br/>localStorage + file link"]
  C --> B["updateButtons()"]
  UNDO["Undo / Redo"] -- "swap D with a<br/>stored snapshot" --> C
```

- **Layout** is computed on every render, never stored: the bowtie page lays out each side with `layoutSide()` (threats and barriers on the left, consequences on the right, escalation factors below their barriers); the decision tree page lays trees out left to right with `layoutTree()`.
- **Rendering** builds SVG strings and sets them in one go. All user text passes through an escaping helper first.
- **Modes**: Diagram, Table and Present (Walk through on the decision tree page), each with View (read-only) and Edit. The mode and panel state are remembered in localStorage.

### Built-in content

The libraries and templates are constants in the page, so they work offline:

| Bowtie (`index.html`) | Decision trees (`decision-tree.html`) |
|---|---|
| `LIB` (cyber threats, barriers with CIS v8 and NIST CSF 2.0 references, consequences, escalation factors) | `LIB` (rated response actions) and `LIB_LINKS` (which bowtie barriers each action supports) |
| `UTIL`, `GM` (electric utility, AMI and grid modernization libraries) | `TEMPLATES` (fourteen starter trees) |
| `TEMPLATES`, `GM_TEMPLATES` (starter bowties) | `BT` (a copy of the bowtie library keys and labels, so links work with no bowtie open) |
| `SYSTEMS`, `HOSTING_OPTS`, `BARRIER_VARIANTS`, `H_RULES` (hosting tailoring) | Rating scales: `DISR`, `TIME`, `REV`, `EVID`, `TIP`, `APPR`, `EFFORT`, `EFFECT`, `COST` |

### Hosting tailoring (bowtie)

```mermaid
flowchart LR
  T["Template<br/>(systems in scope)"] --> GB["Guided builder<br/>step 2: hosting per system"]
  GB --> TH["tailorToHosting(d)"]
  TH --> V["Swap controls<br/>(BARRIER_VARIANTS)"]
  TH --> O["Set owners<br/>(utility or vendor)"]
  TH --> X["Add or drop threats<br/>and consequences (H_RULES)"]
  V & O & X --> D["Diagram D"]
  D --> TAGS["tagApps(): application tags<br/>with hosting marks"]
```

## 3. Data and file formats

All pages save **JSON**. The `format` field tells the pages apart, so opening a file on the wrong page gives a clear message.

```mermaid
erDiagram
  BOWTIE_FILE ||--o{ THREAT : has
  BOWTIE_FILE ||--o{ CONSEQUENCE : has
  THREAT ||--o{ BARRIER : "preventive"
  CONSEQUENCE ||--o{ BARRIER : "mitigating"
  BARRIER ||--o{ ESCALATION_FACTOR : "can fail through"
  ESCALATION_FACTOR ||--o{ BARRIER : "escalation barrier"
  BOWTIE_FILE {
    string format "bowtie-studio"
    string title
    string hazard
    string topEvent
    object hosting "app id to hosting"
    array customApps
    object settings
  }
  THREAT {
    string id
    string key "stable library key"
    string label
    string likelihood
    string cat
  }
  BARRIER {
    string id
    string key
    string label
    string effectiveness
    string status
    string owner
    array apps
  }
  DTREE_FILE ||--o{ TREE : has
  DTREE_FILE ||--o{ ACTION : "shared library"
  TREE ||--o{ NODE : "trigger, decision, action, outcome"
  NODE }o--o| ACTION : "uses"
  ACTION }o--o{ BARRIER : "supports (by key)"
  TREE }o--|| THREAT : "starts from (rootKey)"
  DTREE_FILE {
    string format "decision-trees"
    object btLink "snapshot of a linked bowtie"
  }
```

- File names: `*.bowtie.json`, `*.dtree.json`, `*.tabletop.json` and `*.scenario.json` (format `risk-studio-scenario`: one end-to-end scenario with its bowtie, trees and tabletop documents, each checked by its own page's `normalize()` when that page loads it) (format `tabletop`; it keeps trimmed copies of its linked bowtie and trees, so it opens and prints on its own). Templates use `*.bowtie-template.json` and `*.dtree-template.json` (see `custom-templates/`).
- The bowtie format is still called `bowtie-studio`, and the storage keys still start with `bowtie-studio.`, `decision-trees.` and `tabletop.`. They were kept through the rename to Risk Studio so that existing files, autosaves and links keep working. **Do not rename them** without a migration.
- Every file, autosave, template and AI answer goes through the page's `normalize()` before it is used (section 7).

## 4. How the pages link

The pages link by **stable keys**, not by position or label. A bowtie item built from the library carries its library key (for example a barrier key), and a decision tree action lists the keys of the barriers it supports. Items you add yourself are linked by their id in the linked bowtie.

```mermaid
sequenceDiagram
  participant B as Bowtie page (index.html)
  participant LS as localStorage
  participant T as Decision trees page
  B->>LS: autosave diagram to bowtie-studio.v1
  T->>LS: "Use the bowtie open on the Bowtie page"<br/>reads bowtie-studio.v1
  T->>T: bowtieSnapshot() keeps keys, ids, labels in D.btLink
  T->>LS: autosave trees to decision-trees.v1
  B->>LS: reads decision-trees.v1 to list the actions<br/>linked to the selected barrier
  B->>T: "Open in Decision trees"<br/>decision-tree.html#barrier=KEY or #root=KEY
  T->>T: applyHash(): filter actions or open the tree
```

A link shows one of three states: found in the linked bowtie, in the Bowtie library only, or not found.

The tabletop planner links the same way. **Use the bowtie / trees open in…** reads `bowtie-studio.v1` or `decision-trees.v1` and keeps a trimmed copy in the exercise; decision points keep their tree by the tree's stable `key`. **Open in Bowtie** writes the exercise's bowtie to `tabletop.handoff` and opens `index.html#open=tabletop`; the Bowtie page removes the handoff once read, runs it through `normalize()` and asks before it replaces a different bowtie. **Open tree ↗** (on each decision point) and **Open in Decision trees** do the same for trees: in standalone mode they open `decision-tree.html#open=tabletop&tree=KEY&node=ID&n=POS`, with the exercise's starter tree ids in the link (`tpl=`) or, for a linked file, the whole file (kept in the exercise as `trees.file`) in `tabletop.handoff.trees`. The tree page shows the tree if its open file already has it; otherwise it replaces the file, asking first if it has unsaved changes (`takeHandoff()`, `focusTree()`). `n` is the step's position in reading order, which still matches when starter trees are rebuilt with new node ids. In end-to-end mode the link alone is enough. A `#root=` link for a bowtie item with no tree offers the starter tree that starts from it (`offerStarter()`). The planner never writes to the other pages' storage or files.

Pages wait about 120 ms after writing a hand-over or a mode change to storage before they navigate (`goTo()` in the planner, `go()` in `RS`): Chromium on `file://` pages was seen to drop a write made in the same instant the page navigated away.

### Standalone and end-to-end modes

In **standalone** mode (the default) each page keeps its own document under its own key, and the links above are made by hand. In **end-to-end** mode the three documents belong to one **scenario**, and every page reads and writes that scenario's copy. `RS.key(kind)` returns the key a page should use, so the rest of each page's code is the same in both modes.

```mermaid
flowchart LR
  subgraph WS["Scenario (workspace) w123"]
    B[("riskstudio.ws.w123.bowtie")]
    T[("riskstudio.ws.w123.trees")]
    X[("riskstudio.ws.w123.tabletop")]
  end
  L[("riskstudio.workspaces<br/>active id, list: name, seed")] --> WS
  M[("riskstudio.mode<br/>standalone | e2e")]
  IDX["Bowtie page<br/>entry point: new scenario,<br/>replace, templates, files"] -- "writes" --> B
  DT["Decision trees"] -- "e2eLink(): btLink = snapshot of" --> B
  DT -- "writes" --> T
  TT["Tabletop"] -- "e2eSync(): bowtie + trees snapshots" --> B
  TT --> T
  TT -- "writes" --> X
  SETS["RS.SETS<br/>bowtie template -> trees, exercise"] -. "first visit builds" .-> T
  SETS -.-> X
```

- **Entry point.** The Bowtie page starts scenarios (`startScenario()`): a template, the builder, a bowtie file or **New scenario**. A bowtie with a different top event asks to start a new scenario or replace this one's bowtie (`e2eGate()`). `index.html#start=<template id>` starts an end-to-end set; `#scenario=new` opens the templates.
- **First visit.** The tree page builds the scenario's trees (`scenarioTrees()`): the set's trees, else starter trees whose root key is in the bowtie, else a blank tree. The tabletop builds the exercise (`scenarioExercise()`): the set's exercise through `composeExercise()`, else `draftExercise()`. `RS.setOf()` finds the set by the bowtie's top event, then by the scenario's seed.
- **Following the bowtie.** The tree page re-snapshots the bowtie into `btLink` whenever the stored bowtie text changes; the tabletop does the same for both bowtie and trees and keeps its threat path, play states and decision point links by key (`setBowtie()`, `setTrees()`).
- **Other tabs.** A `storage` event reloads a page when the mode or active scenario changes in another tab, and refreshes the links when another page saves.
- **Adoption.** The first time end-to-end is turned on, the standalone bowtie is copied into the first scenario, with the standalone trees and tabletop only when they are about the same bowtie. Standalone keys are never written in end-to-end mode, so switching back finds them as they were.
- Scenario names, seeds and ids are checked on every read (`readList()`); each page still normalizes the documents it loads, so a tampered scenario is no more dangerous than a tampered autosave.

### Exercise building blocks

`tabletop.html` holds reusable parts as data: `ROLE_LIB`, `OBJ_LIB` (objectives with CSF function and criteria), `INJ_LIB` (inject templates filled from a context: system, vendor, hosting), `DEC_LIB` (decision points), `STAGE_LIB` (return-to-operations stages with gates) and `LADDER_LIB` (re-enable ladders). `EXERCISES` describes each set's exercise as modules of items that either name a block or spell out a scenario-specific inject or decision. `composeExercise(spec, bowtie, trees)` turns a spec into an exercise: roles and objectives in order of use, links to bowtie items and tree nodes by key, decision options from tree actions, branches wired to the options that lead to them, and hosting additions read from the bowtie's `hosting` map (vendor, cloud, on premises, OT).

## 5. Storage and save behavior

```mermaid
flowchart TB
  subgraph Auto["Always on"]
    D["D changes"] --> P["persist()"] --> LS[("localStorage<br/>bowtie-studio.v1 /<br/>decision-trees.v1 /<br/>tabletop.v1")]
  end
  subgraph FileLink["File menu (makeFileLink)"]
    Q{"File System Access API?<br/>(Chrome, Edge)"}
    Q -- yes --> H["Open / Save As keep a handle<br/>to the real file"]
    H --> SV["Save writes back to it;<br/>optional auto-save every 5 min"]
    Q -- no --> DL["Save downloads a copy;<br/>Open uses a file upload"]
  end
  subgraph Templates["Custom templates (makeTemplateStore)"]
    Q2{"showDirectoryPicker?"}
    Q2 -- yes --> DIR["Connected templates folder<br/>(handle kept in IndexedDB)"]
    Q2 -- no --> IDB[("Templates saved in IndexedDB")]
  end
  P --> FileLink
```

In end-to-end mode the documents are stored under `riskstudio.ws.<id>.bowtie`, `.trees` and `.tabletop` instead of the three keys above, with the scenario list in `riskstudio.workspaces` and the mode in `riskstudio.mode`.

**One document per page, nothing lost silently.** With nothing saved, every page opens blank (`loadInitial()`; `localStorage riskstudio.start = 'sample'` opens the samples instead, which the tests use). New, templates and starters, the builder and Open replace the page's document. Before they do, `RS.guard()` asks Cancel / Save first / Replace when the file link says the document has changes not saved to a file. That "unsaved" mark is kept under `<document key>.unsaved` (for example `bowtie-studio.v1.unsaved`), so it survives a reload, although the file link does not. On the tree page a starter tree starts a new file unless **Add the tree to the open file** is ticked (`useStarter()`).

Other things kept in localStorage: View or Edit mode, panel state, collapsed sections, table options, the owner list (`bowtie-studio.owners`), custom applications (`bowtie-studio.apps`) and the last hosting choices (`bowtie-studio.hosting`).

## 6. Exports

All exports are written in the page with no libraries.

| Export | Page | How |
|---|---|---|
| JSON | both | `JSON.stringify(D)` through the file link |
| SVG | both | `exportSVGString()`: the rendered SVG with styles inlined |
| PNG | both | The SVG drawn onto a canvas at 2x |
| PDF | Bowtie | Present mode lays out US Letter pages; the browser's print dialog saves the PDF |
| PowerPoint (.pptx) | Bowtie | Office Open XML parts written as strings, then packed by a small in-page ZIP writer (with CRC-32) |
| Excel (.xlsx) | Bowtie, Decision trees | The same kind of in-page ZIP writer: the bowtie register, or the action library |
| Decision log | Decision trees | Walk through mode exports a timestamped log |
| Word (.docx) | Tabletop | Facilitator guide, participant handout, evaluator sheet, after-action report and improvement plan; WordprocessingML packed by the page's own ZIP writer |
| PowerPoint and Excel | Tabletop | Briefing deck with one slide per inject; the MSEL (Master Scenario Events List). Facilitator-only text never goes into the handout or deck |
| AI prompt | both | Draft with AI writes a prompt to paste into any chat AI; the pasted answer goes through `normalize()` |

## 7. Security

```mermaid
flowchart LR
  IN["Untrusted input:<br/>opened file, autosave,<br/>template, pasted AI answer,<br/>#hash link"] --> PARSE["JSON.parse"]
  PARSE --> N["normalize()<br/>whitelist ids, keys, settings,<br/>hosting and app ids;<br/>cap lengths and counts"]
  N --> D["D"]
  D --> ESC["Escape all text<br/>when rendering"]
  D --> MD["md(): small Markdown<br/>renderer, escapes first,<br/>safe links only"]
  ESC & MD --> DOM["DOM / SVG"]
  CSP["CSP: default-src 'none',<br/>connect-src 'none'"] -. "blocks any network<br/>request or external script" .-> DOM
```

- **Content Security Policy** on every page: `default-src 'none'`, inline scripts and styles only, images from `data:` and `blob:` only, and `connect-src 'none'`, so the page cannot send data anywhere.
- **`normalize()`** rebuilds every document from scratch with known fields only. Ids and keys must match fixed patterns, settings and hosting values must be in their lists, and object lookups use own-property checks so a file cannot reach `__proto__`.
- **Escaping**: user text is escaped before it goes into HTML or SVG; descriptions go through `md()`, which escapes first and allows only http and https links.
- Templates and AI answers are plain data and take the same path as opening a file. No code is ever loaded.
- `security/run-scan.sh` runs ESLint with security rules over the page scripts; triage is in [security/SCAN-RESULTS.md](../security/SCAN-RESULTS.md).

## 8. AI edition build

The offline pages stay network-free. `ai-edition/build.py` makes a separate copy of each page for publishing as a Claude artifact.

```mermaid
flowchart LR
  P["index.html /<br/>decision-tree.html"] --> B["build.py"]
  subgraph SRC["ai-edition/src"]
    PRE["prelude.js<br/>hide File System Access pickers"]
    ADP["bowtie.js / dtree.js<br/>page adapter: prompt + merge"]
    CORE["core.js<br/>Ask Claude dialog, downloads,<br/>printing, desktop install"]
    CSS["ai.css"]
  end
  SRC --> B
  B --> S1["remove the CSP meta tag"]
  S1 --> S2["new title + prelude.js<br/>in head"]
  S2 --> S3["ai.css before head ends"]
  S3 --> S4["adapter + core.js<br/>before body ends"]
  S4 --> OUT["ai-edition/dist/<br/>(git-ignored)"]
  OUT --> ART["Claude artifact<br/>(sample, downloads, desktop)"]
```

Claude's answers are applied with the page's own `openText()`, so they get the same `normalize()` checks as a file and can be undone in one step. See [ai-edition/README.md](../ai-edition/README.md).

## 9. Tests

```mermaid
flowchart LR
  RA["tests/run_all.py"] --> T1["test_*.py<br/>(one file per feature)"]
  T1 --> C["_common.py<br/>Chromium launch options,<br/>page URLs"]
  C --> PW["Playwright (Python)<br/>headless Chromium"]
  PW --> PG["index.html,<br/>decision-tree.html,<br/>tabletop.html,<br/>ai-edition/dist"]
  T1 --> OUT["tests/out/<br/>screenshots, exports<br/>(git-ignored)"]
```

- About forty-five tests cover layout, templates, the guided builder, hosting, filters, table mode, exports (SVG well-formedness, PNG, PDF, PowerPoint, Excel), save and autosave, the File menu, the decision tree page and its links, the tabletop planner (starter exercise, links, handoff, outputs), and the AI edition with a fake Claude runtime.
- End-to-end tests: `test_e2e_mode` (default standalone, adoption, new scenario versus replace, pages following the bowtie, switching, scenario files, back to standalone untouched, hosting additions, drafts, start links, shared code copies in step), `test_e2e_sets` (every set's template, trees and exercise exist and agree; building blocks complete; every set builds a full exercise whose objectives are all exercised and whose player outputs never carry the ground truth) and `test_e2e_security` (tampered scenario list and mode, hostile names, hostile scenario files).
- Security tests put hostile strings in every field, open malicious files, tamper with localStorage and confirm that no script runs and the CSP blocks network requests.
- Run everything with `python tests/run_all.py`, or name tests: `python tests/run_all.py dtree_link security_xss`. Set `CHROME_PATH` to use a specific Chromium. See [tests/README.md](../tests/README.md).

## 10. Conventions

- American English in the app, Help and docs.
- When a feature changes, update its in-app Help (`?`) and its tests in the same change, and rerun the security tests at milestones.
- Keep the pages free of dependencies and network access. Anything that needs the network belongs in the AI edition build.
