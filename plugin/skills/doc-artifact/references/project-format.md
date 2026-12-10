# Project folder format

`build_artifact.py <project>` reads these files and writes `<project>/artifact/` (the files to publish) and `<project>/dist/<zip>`.

```
<project>/
  page.json           page settings and every UI string, per language
  cards.json          the catalog: one entry per component
  hero.webp           the banner (any name; page.json hero.src)
  <GUIDE>.md, bundle/ the kit files listed in page.json kit.files
  styles/<name>/      optional project-local style; overrides a built-in one of the same name
  .work/              facts, briefs, reviews: never published, never in the kit
```

## page.json

```json
{
  "langs": ["uk", "en"],
  "langLabels": {"uk": "УКР", "en": "EN"},
  "storageKey": "demo-lang",
  "style": "field-manual",
  "searchMeta": "One paragraph describing the page for search.",
  "hero": {"src": "hero.webp", "width": 1600, "height": 806},
  "groups": ["software", "settings"],
  "kinds": ["app", "setting"],
  "featured": "card-id",
  "topicChips": [{"id": "project-management", "topic": "pm", "after": "card-group"}],
  "steps": [{"code": "python setup.py --dry-run"}],
  "stats": [{"kind": "app", "key": "apps"}, {"key": "items"}, {"value": "7", "key": "sources"}],
  "links": [{"href": "https://…", "key": "companion"}],
  "kit": {"zip": "demo-kit.zip", "root": "demo-kit", "guide": "DEMO-SETUP.md", "files": ["DEMO-SETUP.md", "bundle/**/*"]},
  "text": {"uk": {…}, "en": {…}}
}
```

- `langs[0]` is the default language. A reader's choice is kept in `localStorage[storageKey]`.
- `groups` and `kinds` set the filter order. Kind colours follow this order (`k-1` … `k-8` in the style).
- `featured` (optional) puts one card first with the `first` label. `topicChips` (optional) adds a group chip that filters by a card's `topics` list instead of its group.
- `stats`: `kind` counts the cards of that kind, no `kind` counts all cards, `value` shows a fixed number.
- `kit` (optional): without it there are no download buttons and no JSZip script. `files` are globs relative to the project; `__pycache__`, `*.pyc`, `*.bak-*` are skipped; files must be UTF-8 text.

Each `text.<lang>` needs: `title`, `lede`, `heroAlt`, `list`, `foot`, `search`, `all`, `shown` (with `{n}` and `{t}`), `none`, `copy`, `copied`, `kinds` (label per kind, plural), `one` (label per kind, singular, shown on the card badge), `groups` (label per group), `steps` (one `{label, text}` per step), `stats` (label per stats key). With `kit`: `dlzip`, `dlmd`, `cpmd`, `building`, `saved`, `declined`, `nodl`, `fail`. With `featured`: `first`. With `links`: `links` (label per key). With `topicChips`: `topics` (label per chip id). Optional: `kindLabel`, `groupLabel` (aria labels).

## cards.json

```json
[{"id": "vscode", "title": "VS Code", "group": "software", "kind": "app", "topics": ["pm"],
  "how": "winget install --id Microsoft.VisualStudioCode -e",
  "uk": {"desc": "…", "uses": ["…", "…"]},
  "en": {"desc": "…", "uses": ["…"]}}]
```

- `id` unique; `title` optional (defaults to `id`); `group` and `kind` must be listed in page.json; `topics` optional.
- `how` ≤ 120 characters, shown with a Copy button. Leave it out when there is nothing to type.
- Per language: `desc` ≤ 260 characters, `uses` 1–3 items of ≤ 120 characters. Plain text only: the page escapes everything.

## What the check rejects

Missing strings or labels in any language, unknown groups or kinds, duplicate ids, over-long text, Ukrainian text with letters that do not exist in Ukrainian (ы, э, ъ, ё), email addresses and home-folder paths with a real user name in page.json, cards.json or any kit file (placeholders such as `%USERPROFILE%`, `C:\Users\<you>`, `$HOME` pass), binary kit files, a missing hero or style.
