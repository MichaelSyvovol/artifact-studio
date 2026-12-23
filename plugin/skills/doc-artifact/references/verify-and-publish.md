# Verify in a browser, then publish

## Local browser check

Serve the built folder and open it with any browser tool that performs real clicks (Playwright, Chrome DevTools or browser-use MCP):

```
python -m http.server 8765 --bind 127.0.0.1 --directory <project>/artifact
```

`fetch()` needs http; opening `index.html` from disk does not load the JSON files.

Check, at 1280×900 and at 390×844 (phone):

1. No console errors except a missing favicon.
2. Every card renders: the count line says `N of N`, where N is the number of cards in cards.json.
3. No horizontal overflow: `document.documentElement.scrollWidth <= innerWidth`.
4. **The language buttons switch the language with a real click** (a Playwright locator click, not `element.click()` in JavaScript). A JS click ignores overlays: a full-size hero overlay once covered the buttons, and the check passed while real users could not click them.
5. The default language loads first; a reload keeps the reader's choice.
6. A group chip, a kind chip and the search narrow the list, and clear again.
7. The style's fonts load: after `await document.fonts.ready`, the families from the style's `@import` show status `loaded`. A font `@import` placed after any other CSS rule is silently ignored.
8. Screenshot the header on both sizes: the title must not run under the language buttons or cover a banner's subject; shorten `max-width` of `h1` in the style or pick another crop if it does.
9. With a comparison table: on the phone it is stacked, and every answer shows its option's name.
10. Repeat the screenshots in the other colour scheme.

Downloads cannot be tested locally: without the host's downloads capability the page shows the `nodl` note and a Copy guide button. That is the expected local behaviour; say that downloads are unverified until checked in claude.ai.

## Publish (claude-artifacts tools)

1. Read the server's `guide` with topic `pages` once per session before the first publish.
2. `publish_files` with every file in `<project>/artifact/` (list the folder; a hero keeps its own file name): `index.html`, `page.json`, `cards.json`, the hero if there is one, and `kit.json` when there is a kit. Give a `title` and a one-word `icon`. Artifacts start private.
3. With a kit, call `declare_capabilities` with `{"downloads": {}}` on the version `publish_files` returned. The page calls `claude.use("downloads")`; without the declaration the buttons fall back to the Copy guide note.
4. Republishing later: `publish_files` with `slug` and the live `base_version`, then declare the capability again only if the publish result warns that it is missing.

Record slug, URL and version in the project's notes so the next session republishes instead of creating a duplicate.

## When there is no artifacts server

Give the reader the `artifact/` folder and the zip from `dist/`; the page works from any static http host. Say that the download buttons need the claude.ai downloads capability and fall back to Copy guide elsewhere.
