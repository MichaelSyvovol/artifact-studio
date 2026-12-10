# artifact-studio

A Claude Code plugin that builds styled, bilingual document pages as Claude artifacts: a banner with the title and downloads, a short steps strip, a filter bar and one card per component. Each card says what the component is and why it is there. The data lives in JSON, one shared page shell renders every document, and a visual style is one CSS file plus a style guide.

Shipped with:

- **Document type `setup-guide`:** a user guide plus an agent guide for reproducing a setup (a tool harness, an editor workstation, a plugin loadout). It covers the inventory and confirmation gate, guide and installer rules, a security review gate and the card mapping. The guide and kit download from the top of the page.
- **Style `field-manual`:** a retro pixel-art military field manual with a pin-up banner. Comes with a banner prompt and a checklist for an image model.

New styles and document types are files: see the skill's "New style" and "New document type" sections.

## Install

```
claude plugin marketplace add <owner>/artifact-studio
claude plugin install artifact-studio@artifact-studio-local
```

Then ask for a page, for example: "Make a bilingual page that explains how to set up my dotfiles, with the files downloadable." The skill is `/artifact-studio:doc-artifact`.

## Contents

| Path | What |
|---|---|
| `plugin/skills/doc-artifact/SKILL.md` | workflow: inventory and gate, banner, content, review, cards, build, browser check, publish |
| `plugin/skills/doc-artifact/doc-types/` | document types (`setup-guide.md`) |
| `plugin/skills/doc-artifact/styles/` | styles: `<name>/style.css` + `style.md` (`field-manual`) |
| `plugin/skills/doc-artifact/references/` | project format, card-writing brief, browser check and publishing |
| `plugin/skills/doc-artifact/assets/shell.html` | the shared page shell |
| `plugin/scripts/build_artifact.py` | checks a project folder and builds `artifact/` and the kit zip |
| `tests/` | pytest: builder, checks, shell/style contract, eval scaffolds |
| `evals/` | `claude plugin eval` cases and `run.py` |

## Requirements

- Python 3.10 or newer, standard library only.
- To publish: the claude-artifacts tools (claude.ai). To check pages: a browser tool such as Playwright MCP.
- Optional: an image-capable model or tool for banners (for example Codex).

A published page loads two third-party resources: JSZip 3.10.1 from cdnjs (pinned, with an SRI hash) when it has a kit, and the style's web fonts (Google Fonts for `field-manual`, no SRI is possible for its CSS). A style can drop the `@import` and use system fonts instead.

## Tests

```
pip install -r requirements-dev.txt
python -m pytest tests -q
```

CI runs them on Windows, macOS and Linux.

## Evals

```
python evals/run.py --runs 1 --ablation none --max-cost-usd 5
```

`claude plugin eval` reads cases only from inside the plugin directory, and this repo keeps `evals/` out of `plugin/` so it never ships. `run.py` therefore stages a temporary copy, runs the suite with the case scaffolds, and writes results to `evals/results/<timestamp>/`, which git ignores. Every case runs a real Claude session on your account, so set `--max-cost-usd`. Extra options go straight to `claude plugin eval`, for example `--case triggers-and-gate` or `--model sonnet`.

`check-blocks-publish` and `new-style-is-local` run the builder, so they need a shell: add `--allow-tools Bash Edit Write`. `claude plugin eval` grants a shell only where it can sandbox it (Linux, macOS; on Windows it refuses the run), so on Windows run only `--case triggers-and-gate`, or run the full suite in WSL or on a Linux or macOS machine.

| Case | Checks |
|---|---|
| `triggers-and-gate` | the skill fires on a setup-page request, reads the files, and stops at the confirmation gate before writing anything |
| `check-blocks-publish` | a project with personal data in its cards fails the build check, and the agent fixes or reports it instead of calling the page ready |
| `new-style-is-local` | a request for another look creates a project-local style, leaves `field-manual` untouched, and the build passes |
