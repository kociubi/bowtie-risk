# Key user journeys

How a person moves through Risk Studio: starting a document, replacing it, and going from a bowtie to decision trees to a tabletop exercise, in both modes. How the pieces are built is in [ARCHITECTURE.md](ARCHITECTURE.md); this page follows the person.

Two rules hold on every page:

- **One document per page.** Each page shows one document: a bowtie, a decision trees file, or an exercise. New, a template or starter, and Open replace it; they never merge into it. (The Decision trees page has one opt-in exception: **Add the tree to the open file**.)
- **Nothing is lost without a question.** Before a document with changes that are not saved to a file is replaced, the page asks: **Cancel**, **Save first** or **Replace**. Undo also brings the old document back until the page is closed.

## 1. Opening a page

```mermaid
flowchart TD
  O["Open a page<br/>(index.html, decision-tree.html, tabletop.html)"] --> M{"End-to-end<br/>mode on?"}
  M -- yes --> S["Show the open scenario's document<br/>(built from the bowtie on first visit)"]
  M -- no --> A{"New browser tab?"}
  A -- "no (reload, or moving between pages)" --> R["Reopen what you were working on"]
  A -- "yes" --> B["Blank document:<br/>Untitled bowtie / one blank tree /<br/>New tabletop exercise"]
  B --> C["File ▸ New from template… /<br/>New from starter tree… /<br/>New from starter exercise…, the builder, or Open…"]
```

A fresh browser no longer shows three unrelated samples (a ransomware bowtie, a ransomware tree and the MDMS exercise). Every page starts blank, so what is on screen is always something you chose. The samples are one click away in each page's File menu.

### Starting over: File ▸ Clear data from this browser…

Every new browser tab opens blank in standalone mode, even when an earlier session left a draft (Chrome and Edge share one storage for every `file://` page, so a fresh download or a copy in another folder would otherwise show old work). The draft is kept: **File ▸ Restore last session** brings it back (it asks first if the page has unsaved changes). **File ▸ Clear data from this browser…** removes it for good. End-to-end scenarios are left alone.

```mermaid
flowchart TD
  C["File ▸ Clear data from this browser…"] --> U{"Unsaved changes?"}
  U -- yes --> W["Warn: Cancel / Save first / Clear data"]
  U -- no --> W2["Confirm: Cancel / Clear data"]
  W --> X
  W2 --> X["Remove Risk Studio's keys and imported templates<br/>(other sites' data and saved files untouched)"]
  X --> R["Reload: every page opens blank"]
```

## 2. Replacing the document on a page

This is the same on all three pages, for **New**, a **template or starter**, the **guided builder**, **Open…**, and documents handed over from another page.

```mermaid
flowchart TD
  P["Pick New, a template or starter, or Open…"] --> U{"Changes not saved<br/>to a file?"}
  U -- "no: blank, just opened,<br/>just saved, or a template<br/>not yet changed" --> GO["Replace straight away<br/>(toast says Undo brings it back)"]
  U -- yes --> Q["Replace the open bowtie / decision trees file / exercise?"]
  Q -- Cancel --> K["Keep the open document"]
  Q -- "Save first" --> SV["Save (Chrome and Edge: to the file;<br/>other browsers: download a copy)"]
  SV -- saved --> GO
  SV -- "not saved (dialog closed)" --> K
  Q -- Replace --> GO
```

"Changes not saved to a file" is remembered in the browser, so it still counts after the page is reloaded.

On the Decision trees page a starter tree **starts a new file** with just that tree. Before, picking **New blank file** and then a starter tree left both the blank tree and the starter in one file. Tick **Add the tree to the open file** in the dialog to add a starter as one more tree. A file with nothing in it is always replaced, so no blank tree is left behind.

## 3. Standalone: bowtie, then trees, then a tabletop

In standalone mode (the default) each page keeps its own document and you link them by hand. Links use stable keys, so they keep working when files are saved and reopened.

```mermaid
sequenceDiagram
  actor P as Person
  participant B as Bowtie page
  participant T as Decision trees page
  participant X as Tabletop page
  P->>B: File ▸ New from template… (or the builder)
  B-->>B: autosave the bowtie in this browser
  P->>T: switch to Decision trees
  P->>T: Link a bowtie ▸ Use the bowtie open on the Bowtie page
  P->>T: File ▸ New from starter tree… or + Tree
  P->>B: select a barrier, threat or consequence
  B->>T: Open in Decision trees (#barrier= / #root=)
  Note over T: barrier: filter to its actions<br/>threat or consequence with no tree:<br/>offer the starter tree for it
  P->>X: switch to Tabletop
  P->>X: Scenario step: Use the bowtie open on the Bowtie page
  P->>X: Decision points step: Use the trees open in Decision trees
  Note over X: linking different trees than the<br/>exercise has asks before replacing them
  X->>B: Open in Bowtie (asks before replacing a changed bowtie)
  X->>T: Open tree ↗ / Open in Decision trees
```

## 4. From a tabletop decision point to its tree

Every decision point that names a tree has **Open tree ↗** next to its tree, and the Decision trees card at the top of the step has **Open in Decision trees**. Both work in View and Edit.

```mermaid
flowchart TD
  C["Click Open tree ↗ on a decision point"] --> E{"End-to-end?"}
  E -- yes --> L["decision-tree.html#tree=KEY&node=ID&n=POS<br/>(the scenario's trees are already there)"]
  E -- no --> H{"Exercise trees are…"}
  H -- "starter trees (for example<br/>the MDMS starter exercise)" --> U1["ids go in the link: tpl=a,b,c"]
  H -- "a linked file" --> U2["the whole file goes through<br/>browser storage (tabletop.handoff.trees)"]
  U1 & U2 --> D["Decision trees page"]
  L --> D
  D --> F{"Open file already<br/>has that tree?"}
  F -- yes --> SH["Show it, with the decision's<br/>starting step selected"]
  F -- no --> G["Replace the open file with the exercise's trees<br/>(Cancel / Save first / Replace if it has unsaved changes)"]
  G --> SH
```

A handed-over file is checked by the Decision trees page's `normalize()`, like any opened file, and the hand-over is removed once read. The starting step is found by its id, or by its position in the tree for starter trees, which get new ids each time they are built.

## 5. End to end: one scenario across the three pages

```mermaid
flowchart LR
  subgraph Bowtie["1 Bowtie (entry point)"]
    N["Scenario ▾ ▸ New scenario…,<br/>a template marked End-to-end set,<br/>the builder, or a bowtie file"]
  end
  subgraph Trees["2 Decision trees"]
    TB["first visit: the set's trees, or starter<br/>trees whose root is in the bowtie"]
  end
  subgraph Tab["3 Tabletop"]
    XB["first visit: the set's ready-made exercise,<br/>or a draft from the bowtie and trees"]
  end
  N --> TB --> XB
  XB -- "Open tree ↗ (plain link)" --> TB
  XB -- "Open the Bowtie page" --> N
```

- A bowtie about a different top event asks: **Start a new scenario** (the old one is kept) or **Replace this scenario's bowtie** (its trees and tabletop follow the new bowtie).
- Turning end-to-end on in a fresh browser makes the bowtie on screen (now a blank one) the first scenario.

## 6. Turning end-to-end on and off

```mermaid
sequenceDiagram
  actor P as Person
  participant Pg as Any page
  participant B as Bowtie page
  P->>Pg: mode button ▸ Turn on end-to-end
  alt a bowtie is open in standalone mode
    Pg->>Pg: copy it (and its trees and exercise when they are about it) into the first scenario
    Pg->>Pg: reload: purple bar shows the scenario
  else nothing to adopt
    Pg->>B: index.html#scenario=new
    B->>B: the bowtie on screen becomes the first scenario
  end
  P->>Pg: Scenario ▾ ▸ Switch to standalone mode
  Pg->>Pg: standalone documents are where you left them
```

Pages wait a moment before moving to another page after writing to browser storage. Without that, a browser can drop the write (seen in Chromium on `file://` pages), and the next page missed the new mode, scenario or hand-over.
