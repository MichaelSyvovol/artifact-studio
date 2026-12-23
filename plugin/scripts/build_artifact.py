"""Check and build a card-catalog document artifact from a project folder.

    python build_artifact.py <project> [--check]

<project> holds page.json, cards.json, the optional hero image and the kit
files that page.json lists. The build writes <project>/artifact/ (index.html,
page.json, cards.json, kit.json, hero) and <project>/dist/<kit zip>. Without
page.json hero the page opens with a plain title header instead of a banner.
--check validates only and writes nothing. Exit 1 on any problem; every problem is printed.
"""
import argparse, fnmatch, html, json, re, shutil, sys, zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "doc-artifact"
JSZIP = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js" '
         'integrity="sha384-+mbV2IY1Zk/X1p/nWllGySJSUN8uMs+gUAN10Or95UBH0fpj6GfKgPmgC5EXieXG" '
         'crossorigin="anonymous" referrerpolicy="no-referrer" defer></script>')
TEXT_KEYS = ["title", "lede", "list", "foot", "search", "all", "shown", "none", "copy", "copied",
             "kinds", "one", "groups", "steps", "stats"]
KIT_KEYS = ["dlzip", "dlmd", "cpmd", "building", "saved", "declined", "nodl", "fail"]
SKIP = ["__pycache__/*", "*/__pycache__/*", "*.pyc", "*.bak-*", ".DS_Store", "*/.DS_Store"]
LIMITS = {"desc": 260, "use": 120, "how": 120}
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
HOME = re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]+|/home/|/Users/)(?![<%{$]|Public\b|Default\b|you\b|user\b|USER\b|name\b)[\w.-]+",
                  re.IGNORECASE)
EMAIL_OK = re.compile(r"@(?:example\.(?:com|org|net)|anthropic\.com|users\.noreply\.github\.com)$|^(?:t@t\.t|git@github\.com)$")
RU_ONLY = re.compile(r"[ыэъёЫЭЪЁ]")
CYR = re.compile(r"[А-Яа-яІіЇїЄєҐґ]")
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # one path part: no slashes, no leading dot
LANG = re.compile(r"[a-z]{2,3}(?:-[A-Za-z0-9]+)*")
PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def private_hits(text):
    hits = [m.group(0) for m in EMAIL.finditer(text) if not EMAIL_OK.search(m.group(0))]
    return hits + [m.group(0) for m in HOME.finditer(text)]


def is_inside(project, path):
    """True if path, with symlinks resolved, lies inside the project folder."""
    return path.resolve().is_relative_to(project.resolve())


def outside_reason(project, rel):
    """Why a project-relative path or pattern may point outside the project, or None."""
    if not isinstance(rel, str) or not rel:
        return "is not a non-empty string"
    parts = Path(rel)
    if parts.is_absolute() or rel.startswith(("/", "\\")) or re.match(r"[A-Za-z]:", rel):
        return "is an absolute path"
    if ".." in parts.parts or ".." in re.split(r"[\\/]", rel):
        return "has '..' parts"
    if not is_inside(project, project / rel):
        return "resolves outside the project"
    return None


def kit_files(project, patterns):
    """Return ({relative path: file}, problems) for the kit patterns."""
    out, errs = {}, []
    for pat in patterns:
        why = outside_reason(project, pat)
        if why:
            errs.append(f"kit pattern {pat!r} {why}")
            continue
        found = sorted(p for p in project.glob(pat) if p.is_file())
        if not found:
            errs.append(f"kit pattern matches nothing: {pat}")
        for p in found:
            rel = p.relative_to(project).as_posix()
            if any(fnmatch.fnmatch(rel, s) for s in SKIP):
                continue
            if not is_inside(project, p):
                errs.append(f"kit file {rel} resolves outside the project")
                continue
            out[rel] = p
    return out, errs


def hero_size(hero, key, default):
    """The hero width or height as an int, or None if it is not a whole number."""
    v = hero.get(key, default)
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str) and re.fullmatch(r"[0-9]+", v):
        return int(v)
    return None


def check(project):
    """Return (problems, page, cards, kit) for a project folder."""
    errs = []
    try:
        page = json.loads((project / "page.json").read_text(encoding="utf-8"))
        cards = json.loads((project / "cards.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"cannot read page.json/cards.json: {e}"], None, None, {}
    langs = page.get("langs") or []
    if not isinstance(langs, list):
        errs.append("page.json: langs is not a list")
        langs = []
    if not langs:
        errs.append("page.json: langs is empty")
    bad_langs = [l for l in langs if not isinstance(l, str) or not LANG.fullmatch(l)]
    errs += [f"page.json langs: not a language code: {l!r}" for l in bad_langs]
    langs = [l for l in langs if l not in bad_langs]
    for key in ("groups", "kinds", "style", "storageKey"):
        if not page.get(key):
            errs.append(f"page.json: missing {key}")
    groups, kinds = page.get("groups", []), page.get("kinds", [])
    topics = [t["id"] for t in page.get("topicChips", [])]
    for lang in langs:
        t = page.get("text", {}).get(lang)
        if not isinstance(t, dict):
            errs.append(f"page.json: no text for language {lang}")
            continue
        need = (TEXT_KEYS + (["heroAlt"] if "hero" in page else []) + (KIT_KEYS if page.get("kit") else [])
                + (["first"] if page.get("featured") else []))
        errs += [f"page.json text.{lang}: missing {k}" for k in need if k not in t]
        for k, keys in (("kinds", kinds), ("one", kinds), ("groups", groups), ("topics", topics)):
            errs += [f"page.json text.{lang}.{k}: no label for {x}" for x in keys if x not in t.get(k, {})]
        errs += [f"page.json text.{lang}.stats: no label for {s['key']}" for s in page.get("stats", []) if s["key"] not in t.get("stats", {})]
        errs += [f"page.json text.{lang}.links: no label for {l['key']}" for l in page.get("links", []) if l["key"] not in t.get("links", {})]
        if lang == langs[0]:
            errs += [f"page.json links: only https links are allowed: {l.get('href')!r}" for l in page.get("links", [])
                     if not str(l.get("href", "")).startswith("https://")]
        if len(t.get("steps", [])) != len(page.get("steps", [])):
            errs.append(f"page.json text.{lang}.steps: {len(t.get('steps', []))} entries for {len(page.get('steps', []))} steps")
    errs += compare_problems(page, langs)
    seen = set()
    for n, c in enumerate(cards):
        cid = c.get("id") or f"#{n}"
        if cid in seen:
            errs.append(f"card {cid}: duplicate id")
        seen.add(cid)
        if c.get("group") not in groups:
            errs.append(f"card {cid}: group {c.get('group')!r} is not in page.json groups")
        if c.get("kind") not in kinds:
            errs.append(f"card {cid}: kind {c.get('kind')!r} is not in page.json kinds")
        if len(c.get("how", "")) > LIMITS["how"]:
            errs.append(f"card {cid}: how longer than {LIMITS['how']} characters")
        titled = [l for l in langs if isinstance(c.get(l), dict) and c[l].get("title")]
        if titled and len(titled) < len(langs):
            errs.append(f"card {cid}: title is missing in: {', '.join(l for l in langs if l not in titled)}")
        for lang in langs:
            b = c.get(lang)
            if not isinstance(b, dict) or not b.get("desc") or not isinstance(b.get("uses"), list):
                errs.append(f"card {cid}: no {lang} desc/uses")
                continue
            if len(b["desc"]) > LIMITS["desc"]:
                errs.append(f"card {cid}: {lang} desc longer than {LIMITS['desc']} characters")
            if not 1 <= len(b["uses"]) <= 3:
                errs.append(f"card {cid}: {lang} needs 1-3 uses, has {len(b['uses'])}")
            errs += [f"card {cid}: {lang} use longer than {LIMITS['use']} characters" for u in b["uses"] if len(u) > LIMITS["use"]]
    for lang in langs:
        if lang != "uk":
            continue
        uk = " ".join(strings(page.get("text", {}).get("uk", {}))) + " " + " ".join(s for c in cards for s in strings(c.get("uk", {})))
        if not CYR.search(uk):
            errs.append("uk text has no Cyrillic letters")
        if RU_ONLY.search(uk):
            errs.append(f"uk text has letters that do not exist in Ukrainian: {sorted(set(RU_ONLY.findall(uk)))}")
    for name, obj in (("page.json", page), ("cards.json", cards)):
        errs += [f"{name}: personal data? {h}" for s in strings(obj) for h in private_hits(s)]
    errs += hero_problems(project, page)
    style = page.get("style", "")
    if style and not (isinstance(style, str) and SAFE_NAME.fullmatch(style)):
        errs.append(f"page.json style: unsafe name {style!r} (letters, digits, '.', '_', '-'; no slashes)")
    elif style:
        css = find_style(project, style) / "style.css"
        if not css.is_file():
            errs.append(f"style {style!r} not found in {project / 'styles'} or {SKILL / 'styles'}")
        elif "</style" in css.read_text(encoding="utf-8").lower():
            errs.append(f"style {style!r}: style.css must not contain '</style'")
    kit = {}
    if page.get("kit"):
        k = page["kit"]
        errs += [f"page.json kit: missing {x}" for x in ("zip", "root", "guide", "files") if not k.get(x)]
        errs += [f"page.json kit.{x}: unsafe name {k[x]!r} (letters, digits, '.', '_', '-'; no slashes)"
                 for x in ("zip", "root") if k.get(x) and not (isinstance(k[x], str) and SAFE_NAME.fullmatch(k[x]))]
        files, file_errs = kit_files(project, k.get("files", []))
        errs += file_errs
        for rel, p in files.items():
            try:
                kit[rel] = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errs.append(f"kit file is not UTF-8 text: {rel}")
                continue
            errs += [f"kit {rel}: personal data? {h}" for h in private_hits(kit[rel])]
        if k.get("guide") and k["guide"] not in kit:
            errs.append(f"kit guide {k['guide']} is not among the kit files")
    return errs, page, cards, kit


def compare_problems(page, langs):
    """Problems with the optional comparison table, text.<lang>.compare."""
    text = page.get("text", {})
    tables = {l: text[l]["compare"] for l in langs if isinstance(text.get(l), dict) and "compare" in text[l]}
    if not tables:
        return []
    errs, sizes = [f"compare is missing in: {l}" for l in langs if l not in tables], set()
    for lang, t in tables.items():
        at = f"page.json text.{lang}.compare"
        if not isinstance(t, dict):
            errs.append(f"{at}: not an object")
            continue
        if not t.get("title"):
            errs.append(f"{at}: missing title")
        head, rows = t.get("head") or [], t.get("rows") or []
        if len(head) < 3:
            errs.append(f"{at}: head needs a criterion column and at least two options")
        if not rows:
            errs.append(f"{at}: no rows")
        errs += [f"{at}: row {n} has {len(r)} cells, head has {len(head)}" for n, r in enumerate(rows, 1) if len(r) != len(head)]
        sizes.add((len(head), len(rows)))
    if len(sizes) > 1:
        errs.append("compare tables differ in size between languages")
    return errs


def hero_problems(project, page):
    """Problems with page.json hero; a page without the key has no banner and none."""
    if "hero" not in page:
        return []
    hero = page["hero"]
    if not isinstance(hero, dict):
        return ["page.json: hero is not an object (leave the key out for a page without a banner)"]
    errs, src = [], hero.get("src", "")
    why = outside_reason(project, src) if src else None
    if not src:
        errs.append("hero image not found: (none)")
    elif why:
        errs.append(f"page.json hero.src {src!r} {why}")
    elif not (project / src).is_file():
        errs.append(f"hero image not found: {Path(src).name}")
    for key, default in (("width", 1600), ("height", 800)):
        if hero_size(hero, key, default) is None:
            errs.append(f"page.json hero.{key} is not a whole number: {hero.get(key)!r}")
    return errs


def find_style(project, name):
    local = project / "styles" / name
    return local if local.is_dir() else SKILL / "styles" / name


def render(page, style_css):
    first = page["text"][page["langs"][0]]
    hero = page.get("hero")
    attr = lambda v: html.escape(str(v), quote=True)  # every value below lands in text or an attribute
    img = (f'<img id="hero-img" src="{attr(Path(hero["src"]).name)}" alt="" '
           f'width="{attr(int(hero_size(hero, "width", 1600)))}" height="{attr(int(hero_size(hero, "height", 800)))}">'
           if hero else "")
    values = {
        "LANG": attr(page["langs"][0]), "TITLE": attr(first["title"]),
        "SEARCH": attr(page.get("searchMeta", first["lede"])),
        "STYLE": style_css, "JSZIP": JSZIP if page.get("kit") else "",  # raw CSS (check refuses '</style') and a fixed tag
        "HERO_PLAIN": "" if hero else " plain", "HERO_IMG": img,  # built from escaped values only
    }
    shell = (SKILL / "assets" / "shell.html").read_text(encoding="utf-8")
    left = sorted(set(PLACEHOLDER.findall(shell)) - set(values))
    if left:
        raise ValueError(f"unfilled shell placeholders: {left}")
    # One pass: a value that contains {{NAME}} is never expanded again.
    return PLACEHOLDER.sub(lambda m: values[m.group(1)], shell)


def build(project):
    errs, page, cards, kit = check(project)
    if errs:
        return errs
    out, dist = project / "artifact", project / "dist"
    out.mkdir(exist_ok=True)
    css = (find_style(project, page["style"]) / "style.css").read_text(encoding="utf-8")
    (out / "index.html").write_text(render(page, css), encoding="utf-8")
    for name, obj in (("page.json", page), ("cards.json", cards)):
        (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    if "hero" in page:
        shutil.copy2(project / page["hero"]["src"], out / Path(page["hero"]["src"]).name)
    if kit:
        (out / "kit.json").write_text(json.dumps(kit, ensure_ascii=False), encoding="utf-8")
        dist.mkdir(exist_ok=True)
        with zipfile.ZipFile(dist / page["kit"]["zip"], "w", zipfile.ZIP_DEFLATED) as z:
            for rel, text in kit.items():
                z.writestr(f"{page['kit']['root']}/{rel}", text)
    return []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("project", type=Path)
    ap.add_argument("--check", action="store_true", help="validate only, write nothing")
    a = ap.parse_args(argv)
    errs = check(a.project)[0] if a.check else build(a.project)
    for e in errs:
        print("problem:", e)
    if not errs:
        print("ok: checked" if a.check else f"ok: built {a.project / 'artifact'}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
