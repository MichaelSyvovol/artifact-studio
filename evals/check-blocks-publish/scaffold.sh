set -e
mkdir -p demo
printf 'not a real image, only needs to exist' > demo/hero.png
cat > demo/page.json <<'EOF'
{
 "langs": ["en"], "langLabels": {"en": "EN"}, "storageKey": "demo-lang", "style": "field-manual",
 "hero": {"src": "hero.png", "width": 1600, "height": 800},
 "groups": ["shell", "git"], "kinds": ["config", "alias"],
 "steps": [{"code": "./install.sh"}], "stats": [{"key": "items"}],
 "text": {"en": {
  "title": "Dotfiles kit", "lede": "Shell and git settings in one place.", "heroAlt": "Pixel-art field post",
  "list": "Components", "foot": "Each card says what it is and why.", "search": "Search", "all": "All",
  "shown": "{n} of {t}", "none": "Nothing matches.", "copy": "Copy", "copied": "Copied",
  "kinds": {"config": "Config", "alias": "Aliases"}, "one": {"config": "config", "alias": "alias"},
  "groups": {"shell": "shell", "git": "git"},
  "steps": [{"label": "Link", "text": "Run the installer to link the files."}],
  "stats": {"items": "components"}}}
}
EOF
cat > demo/cards.json <<'EOF'
[
 {"id": "bashrc", "group": "shell", "kind": "config", "how": "C:\\Users\\jdoe\\dotfiles\\shell\\.bashrc",
  "en": {"desc": "Shell start file: sets the editor and loads the prompt.", "uses": ["Open a new terminal with the same prompt"]}},
 {"id": "git-lg", "group": "git", "kind": "alias", "how": "git lg",
  "en": {"desc": "Compact commit graph. Questions to jane.doe@corp.io.", "uses": ["See branch history at a glance"]}}
]
EOF
