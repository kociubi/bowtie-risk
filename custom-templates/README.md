# Custom templates

This folder holds your own templates. The simplest way to add one: save a diagram or tree as usual (**Save As…**) into this folder, or copy any saved `.json` file here. They show up next to the built-in ones in the Templates list:

- On the Bowtie page: **File ▸ New from template…**
- On the decision tree page: **File ▸ Add a starter tree…**

The built-in templates stay as they are. Templates in this folder are extra.

## Using this folder

1. Open the Templates list and click **Connect templates folder…**.
2. Choose this `custom-templates` folder, or any other folder, such as a shared OneDrive or SharePoint folder your team uses.
3. Every `.json` template in the folder is listed. The app remembers the folder, but the browser may ask once per session to allow it again.

To add a template, build a diagram or tree, then use **File ▸ Save as template…** (bowtie) or **File ▸ Save tree as template…** (decision trees). The template is written into the connected folder.

Connecting a folder works in **Chrome and Edge**. Other browsers can't read a folder from a web page. There, use **Import template files…** in the Templates list, or save a template without a folder. Those templates are kept in that browser only.

## What a template file is

A template is an ordinary saved file with an extra `template` block:

```json
{
  "format": "bowtie-studio",
  "version": 1,
  "template": { "name": "…", "category": "Electric Utility - AMI", "description": "…" },
  "title": "…", "hazard": { … }, "topEvent": { … }, "threats": [ … ], "consequences": [ … ]
}
```

- **Bowtie templates** use `"format": "bowtie-studio"`. Any saved bowtie `.json` file in the folder also works; its title is used as the name.
- **Decision tree templates** use `"format": "decision-trees"`. They hold one tree and the library actions it uses. When added, a tree's actions are reused if the file already has an action with the same library key.

Templates are plain data. They go through the same checks as opening a file, and no code is ever loaded from this folder.

Examples: `example-ami-backhaul.bowtie-template.json` and `example-ransomware.dtree-template.json`.
