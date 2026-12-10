"""Check and build a card-catalog document artifact from a project folder.

    python build_artifact.py <project> [--check]

<project> holds page.json, cards.json, the hero image and the kit files that
page.json lists. The build writes <project>/artifact/ (index.html, page.json,
cards.json, kit.json, hero) and <project>/dist/<kit zip>. --check validates
only and writes nothing. Exit 1 on any problem; every problem is printed.
"""
import argparse, fnmatch, html, json, re, shutil, sys, zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "doc-artifact"
JSZIP = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js" '
         'integrity="sha384-+mbV2IY1Zk/X1p/nWllGySJSUN8uMs+gUAN10Or95UBH0fpj6GfKgPmgC5EXieXG" '
         'crossorigin="anonymous" referrerpolicy="no-referrer" defer></script>')
TEXT_KEYS = ["title", "lede", "heroAlt", "list", "foot", "search", "all", "shown", "none", "copy", "copied",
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


def kit_files(project, patterns):
    out = {}
    for pat in patterns:
        found = sorted(p for p in project.glob(pat) if p.is_file())
        if not found:
            raise FileNotFoundError(f"kit pattern matches nothing: {pat}")
        for p in found:
            rel = p.relative_to(project).as_posix()
            if not any(fnmatch.fnmatch(rel, s) for s in SKIP):
                out[rel] = p
    return out


def check(project):
    """Return (problems, page, cards, kit) for a project folder."""
    errs = []
    try:
        page = json.loads((project / "page.json").read_text(encoding="utf-8"))
        cards = json.loads((project / "cards.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"cannot read page.json/cards.json: {e}"], None, None, {}
    langs = page.get("langs") or []
    if not langs:
        errs.append("page.json: langs is empty")
    for key in ("groups", "kinds", "style", "hero", "storageKey"):
        if not page.get(key):
            errs.append(f"page.json: missing {key}")
    groups, kinds = page.get("groups", []), page.get("kinds", [])
    topics = [t["id"] for t in page.get("topicChips", [])]
    for lang in langs:
        t = page.get("text", {}).get(lang)
        if not isinstance(t, dict):
            errs.append(f"page.json: no text for language {lang}")
            continue
        need = TEXT_KEYS + (KIT_KEYS if page.get("kit") else []) + (["first"] if page.get("featured") else [])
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
    hero = project / page.get("hero", {}).get("src", "")
    if not hero.is_file():
        errs.append(f"hero image not found: {hero.name or '(none)'}")
    style = page.get("style", "")
    if style and not (find_style(project, style) / "style.css").is_file():
        errs.append(f"style {style!r} not found in {project / 'styles'} or {SKILL / 'styles'}")
    kit = {}
    if page.get("kit"):
        k = page["kit"]
        errs += [f"page.json kit: missing {x}" for x in ("zip", "root", "guide", "files") if not k.get(x)]
        try:
            for rel, p in kit_files(project, k.get("files", [])).items():
                try:
                    kit[rel] = p.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    errs.append(f"kit file is not UTF-8 text: {rel}")
                    continue
                errs += [f"kit {rel}: personal data? {h}" for h in private_hits(kit[rel])]
        except FileNotFoundError as e:
            errs.append(str(e))
        if k.get("guide") and k["guide"] not in kit:
            errs.append(f"kit guide {k['guide']} is not among the kit files")
    return errs, page, cards, kit


def find_style(project, name):
    local = project / "styles" / name
    return local if local.is_dir() else SKILL / "styles" / name


def render(page, style_css):
    first = page["text"][page["langs"][0]]
    hero = page["hero"]
    values = {
        "LANG": page["langs"][0], "TITLE": html.escape(first["title"]),
        "SEARCH": html.escape(page.get("searchMeta", first["lede"])),
        "STYLE": style_css, "JSZIP": JSZIP if page.get("kit") else "",
        "HERO_SRC": html.escape(Path(hero["src"]).name), "HERO_W": str(hero.get("width", 1600)), "HERO_H": str(hero.get("height", 800)),
    }
    out = (SKILL / "assets" / "shell.html").read_text(encoding="utf-8")
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if left:
        raise ValueError(f"unfilled shell placeholders: {left}")
    return out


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
