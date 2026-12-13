# AI edition (Claude app)

An edition of Risk Studio (the Bowtie, Decision trees and Tabletop pages) that runs as a Claude artifact and can ask Claude to build or
change a bowtie, a decision tree or a tabletop exercise plan. The offline pages at the repo root (`index.html`, `decision-tree.html`, `tabletop.html`) stay
the main, network-free build; this folder adds the AI parts to them at build time, so every fix to the offline
pages reaches the AI edition the next time it is built.

Private link (owner only until shared): https://claude.ai/artifact/RYH5MUiAuRJ9yCWiF7Hw6d

## What it adds

| Feature | Claude capability | Notes |
|---|---|---|
| **Ask Claude** (toolbar, Edit mode): describe a scenario for a new bowtie, or ask for a change to the one open; on the decision tree page, a new tree or a change to the tree shown; on the tabletop planner, a new exercise plan from the linked bowtie and trees, or a change to the plan | `sample` | Uses the viewer's own Claude account; nothing is sent until they press Build with Claude. Claude's JSON goes through the page's own `openText()`, the same `normalize()` checks as opening a file, and one Undo step. |
| SVG, PNG, JSON, Excel and PowerPoint exports | `downloads` | The page's `download()` is routed to `downloads.save`, which asks the viewer to confirm. |
| **File ▸ Install as desktop app** | `desktop` | Shown only in the Claude desktop app. In the installed app, Present ▸ PDF prints through the app; elsewhere PDF printing says it needs the desktop app. |

Open and Save use an upload and a download (the File System Access pickers do not work in Claude's frame), and
diagrams autosave in the browser as in the offline version.

## Files

- `src/prelude.js` runs before the app: hides the File System Access pickers so the app uses its fallbacks.
- `src/core.js` the Ask Claude dialog, exports, printing and desktop install, shared by both pages.
- `src/bowtie.js`, `src/dtree.js`, `src/tabletop.js` page adapters: the prompt (built at run time from the page's own library and value lists, so it stays in step with the app) and how Claude's answer is merged.
- `src/ai.css` styles for the button and dialog.
- `build.py` writes `dist/index.html`, `dist/decision-tree.html` and `dist/tabletop.html` (git-ignored).

## Build, test, publish

```bash
python ai-edition/build.py
python tests/run_all.py ai_edition        # fake Claude runtime; also builds
```

Publish `dist/index.html`, `dist/decision-tree.html` and `dist/tabletop.html` as one artifact (all three files, same names, so the
Bowtie / Decision trees / Tabletop switch works), declaring `sample`, `downloads: true` and `desktop`.

## Security notes

- The build removes the offline pages' Content-Security-Policy meta tag. Inside Claude the artifact host applies
  its own policy (no requests to other hosts); the page needs Claude's runtime to reach its capabilities.
- Claude's answer is untrusted data: shown while it streams with `textContent` only, then applied only through
  `normalize()` (whitelisted values, ids, apps and settings; text stays text). Ids Claude invents are replaced,
  and the user's settings, hosting choices and custom applications are never taken from the answer.
- The page sends the user's description plus the open diagram without its descriptions (bowtie), the tree
  shown and a short action list (decision tree), or the linked bowtie's threat path, the linked trees' actions and,
  for a change, the current plan (tabletop). The Help tab "Claude" tells users this.
