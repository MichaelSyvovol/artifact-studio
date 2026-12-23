# artifact-studio

![artifact-studio banner](assets/github-social-preview.jpg)

[![ci](https://github.com/MichaelSyvovol/artifact-studio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MichaelSyvovol/artifact-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)

**Turn a setup into a bilingual guide page that anyone can browse and download, built and checked by Claude.** artifact-studio is a Claude Code plugin whose `doc-artifact` skill writes a styled document page and publishes it as a Claude artifact: a header with the title and downloads, a short steps strip, an optional comparison table, a filter bar and one card per component, each saying what it is and why it is there.

<!-- Screenshot: docs/assets/artifact-studio.png (a published field-manual page). -->

- **Bilingual by design:** every string exists per language (Ukrainian and English out of the box), and the reader's choice is remembered.
- **Data, shell, style:** content lives in JSON, one shared page shell renders every document, and a visual style is one CSS file plus a style guide. The built-in `field-manual` style is a retro pixel-art military field manual with a pin-up banner; `field-notes` is its calm sibling for internal work.
- **Gates before anything ships:** the agent stops for the owner's confirmation after the inventory, a security review covers anything executable, and the build check refuses a page with missing translations or personal data such as email addresses and real home-folder paths.
- **Downloadable kit:** the guide and its files are zipped in the browser (JSZip, pinned with an SRI hash).

## Quick start

```
claude plugin marketplace add MichaelSyvovol/artifact-studio
claude plugin install artifact-studio@artifact-studio-local
```

Then ask for a page, for example: "Make a bilingual page that explains how to set up my dotfiles, with the files downloadable." The skill is `/artifact-studio:doc-artifact`.

## How it is built and tested

- Python 3.10+, standard library only. The builder (`plugin/scripts/build_artifact.py`) checks a project folder and writes the page and the kit zip.
- pytest tests cover the builder, its checks, the shell and style contract, the contrast of the `field-notes` colours and the eval scaffolds, in CI on Windows, macOS and Linux with Python 3.10 and 3.13.
- 3 behavioural evals run real Claude sessions with graders: the skill fires and stops at the confirmation gate, personal data blocks publishing, and a new look becomes a local style without touching `field-manual`.
- Developed agent-first: spec, plan, a pull request with a Conventional Commit title, review, then the owner merges. [`AGENTS.md`](AGENTS.md) holds the rules the coding agents follow.

## What ships

- **Document type `setup-guide`:** a user guide plus an agent guide for reproducing a setup (a tool harness, an editor workstation, a plugin loadout). It covers the inventory and confirmation gate, guide and installer rules, a security review gate and the card mapping. The guide and kit download from the top of the page.
- **Document type `brainstorm`:** an internal working page that lays out what exists, compares options with their cost and marks what is checked, proposed or still open. No kit and no banner.
- **Style `field-manual`:** a retro pixel-art military field manual with a pin-up banner. Comes with a banner prompt and a checklist for an image model.
- **Style `field-notes`:** the same earth palette without the banner and pixel fonts: a filter rail, flat cards and a comparison table that stacks on a phone. Light and dark colours are tested against WCAG AA.

New styles and document types are files: see the skill's "New style" and "New document type" sections.

New styles and document types are files: see the skill's "New style" and "New document type" sections.

## Contents

| Path | What |
|---|---|
| `plugin/skills/doc-artifact/SKILL.md` | workflow: inventory and gate, banner, content, review, cards, build, browser check, publish |
| `plugin/skills/doc-artifact/doc-types/` | document types (`setup-guide.md`, `brainstorm.md`) |
| `plugin/skills/doc-artifact/styles/` | styles: `<name>/style.css` + `style.md` (`field-manual`, `field-notes`) |
| `plugin/skills/doc-artifact/references/` | project format, card-writing brief, browser check and publishing |
| `plugin/skills/doc-artifact/assets/shell.html` | the shared page shell |
| `plugin/scripts/build_artifact.py` | checks a project folder and builds `artifact/` and the kit zip |
| `tests/` | pytest: builder, checks, shell/style contract, eval scaffolds |
| `evals/` | `claude plugin eval` cases and `run.py` |

## Requirements

- Python 3.10 or newer, standard library only.
- To publish: the claude-artifacts tools (claude.ai). To check pages: a browser tool such as Playwright MCP.
- Optional: an image-capable model or tool for banners (for example Codex).

A published page loads two third-party resources: JSZip 3.10.1 from cdnjs (pinned, with an SRI hash) when it has a kit, and the style's web fonts (Google Fonts for both built-in styles, no SRI is possible for its CSS). A style can drop the `@import` and use system fonts instead.

## Requirements

- Python 3.10 or newer, standard library only.
- To publish: the claude-artifacts tools (claude.ai). To check pages: a browser tool such as Playwright MCP.
- Optional: an image-capable model or tool for banners (for example Codex).

A published page loads two third-party resources: JSZip 3.10.1 from cdnjs (pinned, with an SRI hash) when it has a kit, and the style's web fonts (Google Fonts for both built-in styles, no SRI is possible for its CSS). A style can drop the `@import` and use system fonts instead.

## Tests

```
pip install -r requirements-dev.txt
python -m pytest tests -q
```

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

## License

MIT, see [LICENSE](LICENSE).
