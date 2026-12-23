---
name: doc-artifact
description: Use when the owner asks for a card-per-component web page or Claude artifact, usually bilingual with a language switcher, that documents a setup, harness, workstation, toolkit, plugin or skill loadout, onboarding kit or user/agent guide, often with a downloadable .md guide and zip kit and a named visual style. Also for an internal brainstorm, option comparison or tool survey as a page of cards. Also when adding a visual style or document type to this skill. Not for slide decks, dashboards, charts-first reports, READMEs or single-language prose documents.
---

# Document artifacts

Builds a card-catalog document page: a header (a banner or a plain title block) with downloads, a short steps strip, an optional comparison table, a filter bar and one card per component, in two or more languages with a switcher, in a chosen visual style. Data lives in JSON; one shared page shell renders every document; a style is one CSS file plus a style guide.

Paths below are relative to this skill's base directory (shown when the skill loads). The builder is `<base dir>/../../scripts/build_artifact.py`; run it with that absolute path from any folder.

## Pick the document type and style

| Document types (`doc-types/`) | For |
|---|---|
| `setup-guide.md` | user guide + agent guide: reproduce a setup, ship a guide and a kit, catalog its components |
| `brainstorm.md` | internal working page: ideas, options with their cost, tool surveys; no kit, no banner |

| Styles (`styles/<name>/`) | Look |
|---|---|
| `field-manual` | retro pixel-art military field manual with a pin-up banner |
| `field-notes` | calm working paper in the same palette, no banner; the default for `brainstorm` |

Read the type's file and the style's `style.md` before writing anything. A style is looked up in `<project>/styles/<name>/` first, then in `styles/<name>/` here. If the owner wants another look, see "New style" below; never restyle `field-manual` in place for one document.

## Workflow

1. **Inventory, then the gate.** Gather facts read-only as the document type describes; write nothing yet. Then send the owner one message with: the full numbered component list with your include/exclude/optional proposal, the project folder you suggest, the languages (first one is the default), the style, and, for a style with a banner, whether an image tool is available (if not, ask them for an image). Wait for the answer; do not start step 2 before it. Then create `<project>/` and save the facts and their sources to `<project>/.work/facts.md`.
2. **Banner** (only for a style with a banner; otherwise leave `hero` out of page.json and skip this step). Start it now so it renders while you work. Fill the style's banner brief with the document's subject and send it to an image-capable model or tool (for example delegate to Codex with the brief and a style reference image). Inspect the result against the style's checklist, convert it to WebP about 1600px wide and save it as `<project>/hero.webp`. Step 6 fails if page.json names a banner that is missing.
3. **Content the type needs** (for a setup guide: guide, bundle, installer with tests; for a brainstorm nothing besides the page). Run its tests.
4. **Security review gate** (setup guides and anything with a kit): review, fix or disclose every finding, rerun the tests. See the type file.
5. **page.json, then cards.** Write `page.json` first, because the card brief needs its groups and kinds: strings for every language, groups, kinds, steps (`text.<lang>.steps` has one entry per `steps` item), comparison table, stats, kit. Then delegate `cards.json` with `references/cards-brief.md` to the strongest model tier available, and have a second agent review each non-English language. Gaps the writer reports mean the source lacks a reason: add the reason to the source first, then to the card.
6. **Build:** `python <base dir>/../../scripts/build_artifact.py <project>`. Fix every problem it prints and rebuild. `--check` validates without writing.
7. **Verify in a browser** on desktop and phone with real clicks: `references/verify-and-publish.md`.
8. **Publish:** read the artifacts server's `guide` (topic `pages`) once per session, then publish every file in `<project>/artifact/` and declare the downloads capability when there is a kit (same reference).
9. **Report:** the link, what was excluded or made opt-in and why, and what stayed unverified (downloads inside claude.ai, scripts not run on a clean machine, text no native speaker reviewed).

The project folder format, every page.json key and the checks: `references/project-format.md`.

## Rules

- Facts come from what you read or ran, never from memory. A card without a source-backed reason gets a shorter card, not an invented one.
- Agent-facing text (guide, bundle docs) is English unless the owner asks otherwise; reader-facing UI and cards come in every page language, written separately, not machine-literal.
- No personal data in anything published: the builder rejects emails and home-folder paths with real user names; also remove names, machine names, histories and window positions from shipped config files.
- The page never embeds archives or binaries: the kit is text in `kit.json`, zipped in the browser with JSZip (pinned, with SRI) and saved through the host's downloads capability.
- Publish only after the build check and the browser check pass. Keep `.work/` out of the kit.

## New style

Copy `styles/field-manual/` to `styles/<name>/` (or `<project>/styles/<name>/` for a one-off), then rewrite:

- `style.css`: must style every class in `assets/shell.html` (the source of truth; the card script also emits `.card.first`, `.kind.k-1`…`.k-8`, `.inv`, `.flag`, `.empty`; a page without a banner gets `.hero.plain`), plus `h1 h2 button input footer a`. If it loads fonts with `@import`, that must be the first rule. Keep phone rules at 640px: the hero text block must not overlap the banner on a phone.
- `style.md`: voice, colour and type, banner brief with a base prompt and a checklist (or "none"), phone layout, accessibility notes.

Set `"style": "<name>"` in page.json, build, and run the browser check on both sizes, including the font check.

## New document type

Add `doc-types/<type>.md` with: what the page is for and who reads it, how to inventory facts and the confirmation gate, what content to write besides the cards and its quality rules, the review gate if anything is executable, how groups, kinds and `how` map to this type, and what the steps strip shows. Add a row to the table above.
