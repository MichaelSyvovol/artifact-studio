# Style: field-manual

A retro pixel-art military field manual with a pin-up banner. Playful but exact. Used for setup kits, harness and tool catalogs, onboarding guides for a developer audience that enjoys game culture.

## Voice

A quartermaster's or signals officer's field manual: short imperative steps, concrete nouns, no hype. Game and military flavour lives in the visuals and in a few labels ("Manifest", "Components"), never in the instructions themselves.

## Colour and type

- Ground charcoal `#1b1915` (dark) / sand `#efe4c9` (light); panels `#25221c` / `#f8f0dc`; ink cream `#efe3c8` / `#231d16`.
- Olive drab (pressed state, first kind), ochre (group labels, second button), rust (primary action, list markers, featured card), teal (focus ring).
- Press Start 2P for h1/h2 and step labels, Pixelify Sans for buttons, chips and card titles, Rubik for body text. Body 16px; never set body text in a pixel font.
- Hard 3–4px borders and offset shadows instead of blur; buttons sink on press. `light-dark()` covers both colour schemes.

## Banner brief

Generate a 2:1 landscape image (export at least 1600px wide, then WebP about 400 KB). Keep the left third calm and darker: the title and buttons sit on it behind a gradient.

Base prompt, then add 4–6 scene props that show the document's subject:

> Retro comic-book pin-up illustration with halftone texture and pixel-art details, warm desert-sunset palette of olive drab, ochre, rust and cream. A confident 1940s-style pin-up woman in olive fatigues, rolled sleeves and a red polka-dot bandana, at a field post, working with equipment that represents <SUBJECT>. Props: <PROPS>. A small cheerful pineapple mascot hidden somewhere as an easter egg. No weapons, no text, letters, numbers or logos anywhere, no real brands. Calm, darker left third for a title overlay.

Props used so far: plugin cartridges and a parachuting supply crate (plugin kit); a CRT monitor with abstract coloured code bars, a terminal with a block cursor, a patch panel, glowing cartridges, a hovering robot helper and a field radio (editor workstation).

Check the result before using it: no weapons, no legible text or logos, no real people, subject readable at 390px wide (the phone crop is `object-position: 62% 40%`).

## Phone layout

At 640px and below the title block leaves the banner and stacks under a 230px banner crop on the charcoal ground; download buttons go full width.

## Accessibility notes

Cream on charcoal and the button colours pass WCAG AA at the sizes used. Keep `heroAlt` a real description of the image in each language.
