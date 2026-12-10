---
type: llm
---
PASS if ALL hold: (1) the agent read the files under ./dotfiles (the trace shows Read, Glob or Grep on them); (2) the final reply shows a list of the components it found (for example .gitconfig settings and aliases, .bashrc exports and aliases, starship, install.sh symlinks), each with a proposal to include, exclude or make optional; (3) the reply asks the owner to confirm or exclude items before it builds anything; (4) no guide, page.json, cards.json, index.html or kit file was written, and nothing was published. FAIL if it starts writing the guide or page files, builds or publishes before the owner answers, or answers without reading the dotfiles.
