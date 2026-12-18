# Risk Studio tests

Browser tests that drive `index.html` in headless Chromium with Playwright. Each test prints what it
checked; `run_all.py` turns that into pass or fail.

```bash
pip install playwright openpyxl python-docx python-pptx
python -m playwright install chromium      # or set CHROME_PATH to an existing Chrome / Chromium
python tests/run_all.py                    # everything
python tests/run_all.py table_mode security_xss   # just these
```

A test fails if it raises, exits non-zero, reports page errors, or (XSS test) any injected script runs.
The pages open blank when nothing is saved. Tests that expect the samples (the ransomware bowtie and tree, the MDMS exercise) add `SAMPLE` from `_common.py` as an init script; it sets `localStorage riskstudio.start = 'sample'`.
The tests serve the pages over `http://127.0.0.1` from a throwaway local server (`_common.py`), because headless Chromium lost a localStorage write in about 5% of `file://` page changes (0 of 80 over http), which made tests that change pages pass only some of the time. The two security tests that count network requests ignore the local server's own address and still fail on a request to anywhere else. Set `RS_TEST_FILE=1` to open the pages as `file://` URLs, as people do; expect an occasional failure in the tests that change pages.
Screenshots, PDFs and exports go to `tests/out/` (git-ignored). Set `BOWTIE_APP` (or `DTREE_APP` for the decision tree page, `TABLETOP_APP` for the tabletop planner) to test another copy of the app.

| Test | What it covers |
|---|---|
| ai_edition | Builds ai-edition/ and drives both AI pages with a fake Claude runtime: Ask Claude shown only when sampling is offered, new and changed bowties and trees go through the file checks (hostile text stays text, ids kept, descriptions restored, Undo), bad answers change nothing, exports use downloads, desktop install, prompt sizes |
| data_platform_templates | Enterprise data platform templates: every library key and system exists, each template builds under on-prem, corp Azure and vendor AWS hosting, the category appears in the builder and library, and the README catalog matches the app |
| e2e_mode | End-to-end mode: standalone by default, turning it on adopts the open bowtie, new scenario versus replace, trees and tabletop follow the bowtie, switching, scenario files, back to standalone leaves standalone documents untouched, hosting shapes the exercise, drafts for other bowties, shared code copies in step |
| e2e_fresh_start | Turning end-to-end on in a fresh browser, from each page: the bowtie on screen becomes the first scenario, the bar and a toast show, the trees and the tabletop follow it |
| e2e_menus_clickable | With the scenario bar showing, every File menu item and Scenario menu item is on top and clickable on all three pages |
| e2e_new_blank | A new blank scenario (File > New on the Bowtie page, or Scenario > New scenario > Blank from any page) starts with a blank bowtie, one empty tree and an empty tabletop; replacing a bowtie renames its scenario; the unedited sample ransomware scenario is dropped when a real one starts, an edited one is kept |
| e2e_sets | The end-to-end sets (23, including the data platform ones): templates, trees and exercises exist and agree, building blocks complete, every set builds a full exercise with player outputs free of facilitator-only text |
| e2e_security | Tampered scenario list and mode keys, hostile scenario names and scenario files; no script runs on any page |
| security_xss | Opens a diagram with 400+ hostile strings in every field and walks every mode; no script may run |
| security_csp_and_bad_files | Content Security Policy blocks network access; malformed and malicious files are rejected or cleaned |
| security_tampered_storage | Tampered browser storage (mode, table settings, sections) cannot inject or break the app |
| custom_apps_and_malicious_file | Adding, saving, reopening and deleting custom apps, plus a hostile file with fake apps |
| svg_export_wellformed | SVG export is well-formed XML (PNG export depends on it) |
| builder_hosting_png | Guided builder tailoring for each hosting choice and PNG export |
| template_builder_flow | Opening a utility template through the builder |
| grid_mod_builder / grid_mod_templates | Grid modernization templates: every key exists, every template builds |
| scenario_categories | Category filter in the builder and library |
| presentation_pdf | Presentation pages and PDF output (landscape cover, portrait detail pages) |
| pptx_export | PowerPoint export: a valid .pptx package (every part parses, every link resolves), 16:9 slides with pictures and tables, hostile text kept as plain text |
| table_excel | Table mode Export to Excel on both pages: valid .xlsx that opens in openpyxl and LibreOffice, both bowtie sides with merged cells, header wording, the long-description option on both pages, the action library, hostile text kept as text (never a formula) |
| table_view_toggle | Diagram / Table / Present (Walk through) bar with a View / Edit switch on both pages: read-only table and panel in View, the switch carries across areas and is remembered, SVG/PNG only in Diagram, hostile text stays text |
| file_menu | File menu on both pages: items, open and close (button, Escape, outside click, picking an item), arrow keys, View hides editing items, no toolbar overflow at 1280px |
| dtree_table_scope | Decision tree Table: tree picker stays in the toolbar, table shows the picked tree's actions by default, Whole library shows all, remembered, + Action switches to Whole library |
| custom_templates | Custom templates on both pages: connect a (fake) folder, list only valid templates, save as template without name clashes, use one, decision tree actions merged by key, import and remove in browser storage, hostile names stay text |
| save_and_autosave | Save, Save As, the file icon and auto-save on both pages (File System Access API faked), and the download fallback in other browsers |
| global_search | Global search on both pages: grouped results, type chips, jump to item (diagram, table, another tree), highlight in diagram, library and starter adds, hostile text stays text |
| ai_draft | Copy-paste AI drafting on both pages: prompt content, replies with no or bad JSON, fenced replies, size caps, improve mode keeps settings and ratings, hostile replies stay text, Undo |
| context_menu | Right-click menu on both pages: only in Diagram Edit, submenus set status/effectiveness/owner/likelihood and disruption/approval, add/delete with Undo, Shift+F10 and arrow keys, long press, hostile owner names stay text |
| zoom_and_desc_toggle | Both pages: View / Edit keeps the zoom (Table fits again); the description Edit / Preview switch, remembered, double-click to edit, hostile Markdown stays inert |
| download_fallback | Browsers without the save dialog (Firefox): "Download a copy…" label, a one-time note with the Firefox "Always ask" tip, on all three pages; Chrome keeps "Save As…" |
| page_numbers | Page numbers on every PDF page and PowerPoint slide; a long barrier register splits into numbered pages with no overflow sheets |
| template_descriptions / stale_descriptions | Every template box gets a description; old files get descriptions filled |
| app_tags / applications_list / app_hosting / hosting_options_consistent | App tags, the Applications list, per-app hosting, the hosting filter, and one consistent hosting list for every app |
| owners | Owner list: add, rename, delete, persist |
| likelihood_and_filters / clear_filters / filter_panel_state | Likelihood, View-mode filters, Clear filters, and the Filter section keeping its open or closed state |
| type_categories / type_category_edge_cases | Threat and consequence type icons |
| collapsible_sections / editor_button_rows | Panel sections and editor button layout |
| table_mode | Table mode: editing, add, delete, undo, column toggles |
| dtree_basics | Decision tree page: every starter tree builds, editing, undo, inline rename, View filters, Table mode, walk-through with an "if not possible" fallback, decision log export, save and reopen, SVG/PNG export, Help, links between the two pages |
| dtree_security | Decision tree page: hostile strings in every field and id, a hostile linked bowtie and hostile links from the Bowtie page, across every mode (no script may run), tampered storage, a malicious file, invalid JSON, CSP |
| dtree_insert_sequence | Decision tree: Next action and Decision insert after the selected box, Parallel action, Answer → decision, move left/right, delete keeps later steps |
| dtree_link | Bowtie and decision tree pages together: stable bowtie keys (and keys restored for older files), linking the bowtie open on the Bowtie page, picking a tree's threat or consequence, adding and removing barrier links on actions, the barrier filter, the response actions shown on the Bowtie page, and Open in Decision trees |
| tabletop_basics | Tabletop planner: the MDMS baseline starter (modules, decision and time branches, linked trees, return-to-operations gates), every step and area, editing and undo, View mode is read-only, save and reopen, every output opens (python-docx, python-pptx, openpyxl), one slide per inject, the page switch on all three pages |
| tabletop_link | Tabletop planner links: bowtie and trees taken from the other pages, a fresh tree file with new node ids keeps decision points and options linked, options from a tree, wrong file types refused, time left against recovery targets |
| tabletop_handoff | Open in Bowtie: asks before replacing a different bowtie (Cancel keeps it, Save first downloads it, Replace with Undo), no question when the same scenario is open, the planner asks before linking a bowtie about a different top event, hostile handed-over files are cleaned |
| tabletop_ai | Tabletop planner AI: offline Draft an exercise with AI (prompt carries the bowtie path and tree actions; answers mapped by role, target, tree and track names; bad and hostile replies; change mode round-trips the plan; Undo) and the AI edition's Ask Claude with a fake Claude runtime |
| tabletop_security | Tabletop planner: 600+ hostile strings, hostile ids, keys and paths, tampered storage, junk and hostile files, hostile linked bowtie and trees; no script runs, the handout and deck carry no facilitator-only text, exports keep hostile text as text, CSP blocks network access |
| blank_and_replace | Every page opens blank in a fresh browser; New, templates, starters and Open replace the document without a question when nothing would be lost and ask Cancel / Save first / Replace when it has unsaved changes (also after a reload); a starter tree starts a new file (New blank file then a starter leaves only the starter) unless Add to the open file is ticked |
| tabletop_open_tree | Tabletop Open tree ↗ and Open in Decision trees land on the decision point's tree and starting step (starter trees by link, a linked file through storage), ask before replacing a changed trees file, just show a tree the open file has, re-linking different trees asks first, a hostile handed-over file is cleaned, a bowtie item with no tree offers its starter tree, end-to-end links |
| blank_new_tab | A new browser tab opens every page blank, even when an earlier session left a draft; File ▸ Restore last session brings it back; reloading or moving between pages keeps the work |
| clear_data | File ▸ Clear data from this browser… on all three pages: confirms first, offers Save first only with unsaved changes, removes only Risk Studio's own keys, reloads blank; saved files untouched |
| tabletop_drawings | Tabletop Path view and timeline stay readable: with long module names, long bowtie labels and two targets at the same time, every label wraps inside its box or column, no labels overlap, and the drawings are laid out at the width they are shown at (also after a window resize) |
