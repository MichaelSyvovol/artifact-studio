# Document type: setup guide (user guide + agent guide)

A page that lets another person, or their agent, reproduce a working setup: a tool harness, an editor workstation, a plugin loadout. It ships three things together:

1. **The guide** (`<NAME>-SETUP.md`, English): what you get, requirements, install steps, configuration, how updates work, trust and security notes, check, rollback. Written so an agent can follow it step by step: exact commands in code blocks, one action per step, the expected result after each check.
2. **The kit**: the guide plus a `bundle/` of the files the setup needs (config fragments, an installer script, its tests, templates). Downloadable from the top of the page as a zip and the guide as `.md`.
3. **The catalog**: one card per component (app, plugin, skill, setting, key binding, extension, step), each saying what it is and why it is in this setup, with 1–3 everyday uses.

## Inventory and the confirmation gate

Collect facts read-only first: installed versions, config files, settings that differ from defaults, extensions, environment variables, paths. Record every source in `.work/facts.md`.

Show the owner (in the skill's step-1 message) the full numbered list grouped by section (A1, A2, B1 …) with what you propose to include, exclude or make optional, and why. Wait for their exclusions before writing anything. Their answers are the scope; items they exclude never appear in the guide, kit or cards.

## Writing the guide

- Copy-paste blocks for the platform's own shell (PowerShell on Windows, bash or zsh elsewhere) for installs and environment changes. Use a script (Python by default) only where logic is needed: merging JSON settings, installing a list of extensions.
- A block that downloads a binary pins a version and verifies its SHA-256, and stops (`throw`, `exit 1`) on a mismatch instead of printing True/False.
- Never edit PATH with `setx`. Read the raw user value, print it first so the reader can undo, append only missing entries, keep `%VARS%` unexpanded.
- Install tools into folders only the user can write to (on Windows `%LOCALAPPDATA%\Programs\<tool>`; a folder under the root of `C:\` inherits write access for every signed-in account).
- Settings that hand data to another tool, third-party extensions with a single author, auto-updating sources and `curl | sh` style installers are either opt-in or disclosed in one line each, with the reason.
- End with: check commands with expected output, and rollback.

## Installer script rules

- `--dry-run` that writes nothing, run first in the guide.
- Add-only merges: keep every value the user already set and report it; never delete keys.
- Back up every file before changing it (`<file>.bak-<timestamp>`); skip files that would not change.
- Parse the config format the app really uses (VS Code and Windows Terminal accept comments and trailing commas).
- Opt-in extras behind a named flag, not on by default.
- A self-check test file ships next to the script and runs with the standard library.

## Security review gate

Before building the page, review the guide and bundle for: download integrity, PATH and install-folder permissions, command injection in scripts, settings that weaken security, supply chain (unpinned third-party code), and personal data in any shipped file (names, emails, user paths, machine names, history, window positions). Use a subagent on the strongest model when available. Fix or disclose every finding, then rerun the scripts' tests.

## Cards for this type

- Groups follow the guide's sections, in the same order.
- Kinds describe what the item is: `app`, `config`, `setting`, `keybinding`, `extension`, `plugin`, `skill`, `command`, `agent`, `mcp`, `hook`, `connector`, `step`. Use only the ones you need.
- `how` is the exact thing to type or set: a winget id, `setting.key = value`, a key combo, an extension id, a slash command.
- The "why" comes from the guide. If the guide does not say why a component is there, add the reason to the guide first, then to the card.
- Mark opt-in items as opt-in in their description.
- A component the reader must run first (a profile skill, an init step) can be featured: set page.json `featured` to its card id and give every language a `first` label; the card goes first with that flag.

## Steps strip

Three steps on the page, each with a short label and the commands from the guide: usually install → configure → apply or verify.
