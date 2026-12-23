# Style: field-notes

The working-paper sibling of `field-manual`: the same earth palette and Rubik body text, without the banner, the pixel fonts and the hard shadows. Used for internal work: brainstorms, option comparisons, research briefs, tool surveys. It should read fast and look calm for an hour.

Structure and restraint follow ui-ux-pro-max's match for internal documentation ("Minimalism & Swiss Style" with the "App Shell" pattern: filter rail, status strip, no marketing hero). Colour and body type come from `field-manual`, so both styles look like one family.

## Voice

A colleague's notes: plain sentences, the conclusion first, exact names for commands and files. No slogans, no jokes in labels, no emoji.

## Tokens

All colours are `light-dark()` tokens in `:root`; use a token, never a raw value.

| Token | Light / dark | For |
|---|---|---|
| `--bg` `--panel` `--sunk` | `#f3ecda` `#fbf7ec` `#e8dec5` / `#1b1915` `#25221c` `#302c24` | page, cards and table, code and hover |
| `--ink` `--mute` | `#231d16` `#5c5246` / `#efe3c8` `#b9ab90` | text, secondary text |
| `--line` `--edge` | `#cfc2a3` `#85775a` / `#443d31` `#8d806a` | quiet dividers, control borders (3:1) |
| `--accent` | `#96400f` / `#ec8a5a` | links, primary button, list markers |
| `--focus` | `#2f6f6a` / `#6fb8b0` | focus ring only |
| `--k1` … `--k8` | the `field-manual` kind colours, tuned per theme | the square beside a kind label |

- Rubik for everything that is read, JetBrains Mono for what is typed or counted (commands, kind labels, numbers). Both have Ukrainian letters.
- Sizes: 28–46 title, 22 section, 18 card title, 16 body, 15 lists, 12–13 mono. Nothing below 12px.
- 1px borders, 3px corners, no shadows. One 2px ink rule under the header and under the table head.
- Pressed filters invert to ink; the accent is not a state colour.

## Banner brief

None. Leave `hero` out of page.json and do not generate an image. If the owner supplies one that carries information, it shows as a plain strip above the title.

## Layout

- From 1000px: a sticky filter rail on the left (search, kinds, sections with counts), cards on the right.
- Below 1000px: one column, filters above the cards, chips wrap instead of scrolling sideways.
- At 640px and below: the comparison table stacks into one block per criterion, each answer labelled with its option.

## Accessibility notes

- `tests/test_build_artifact.py` checks the tokens in both themes: text 4.5:1, control borders, focus ring and kind squares 3:1. Change a colour and rerun it.
- A kind is always a word plus a square, never colour alone.
- Targets are 44px high; the Copy button shrinks to 32px only for a mouse.
- The only motion is a 150ms colour change, off under `prefers-reduced-motion`.
