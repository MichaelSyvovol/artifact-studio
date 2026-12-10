# Brief for the card-writing subagent

Fill in the angle-bracket parts and send it as the subagent prompt. Use the strongest model tier available for the first pass; a second agent reviews each non-English language.

---

Write the card content for a web page that catalogs <WHAT THE DOCUMENT COVERS>.

Sources, read-only: <GUIDE PATH>, <BUNDLE OR FACTS PATHS>. Every fact on a card must come from them; do not invent features. If a source does not say why a component is there, write only what it is and list the gap in your reply.

Write one JSON list (UTF-8, real characters, no `\u` escapes) to <PROJECT>/cards.json. Entry:

```json
{"id": "…", "title": "…", "group": "…", "kind": "…", "how": "…",
 "<lang1>": {"desc": "…", "uses": ["…"]}, "<lang2>": {"desc": "…", "uses": ["…"]}}
```

- Groups, in order: <GROUPS>. Kinds: <KINDS>.
- Cards to write: <LIST OF CARD IDS PER GROUP>.
- `how`: the exact thing a reader types or sets, max 120 characters.
- `desc`: 1–2 sentences, max 260 characters: what it is and why it is in this setup.
- `uses`: 1–3 concrete everyday scenarios, each starting with a verb, max 120 characters.
- <LANGUAGE RULES, for example: Ukrainian: natural, neutral register, no russisms or calques; product names, setting keys, commands and ids stay in English.>
- Plain text only: no Markdown, HTML, backticks or emoji.
- Never copy personal names, user names, emails or home-folder paths into the cards.

Validate with `python <BUILDER> <PROJECT> --check` and fix every card problem it reports (page.json problems are not yours). Reply with the card count per group and every gap you could not ground in the sources.

---

## Review brief (second language)

Review only the <LANG> text in <PROJECT>/cards.json and page.json: grammar, natural phrasing, terminology consistency, no calques, the same facts as the English text. Edit in place, keep ids, `how` and English untouched, then rerun the check. Reply with the number of fixes and three typical examples.
