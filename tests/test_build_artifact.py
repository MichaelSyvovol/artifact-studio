import json, os, re, shutil, subprocess, zipfile
from pathlib import Path

import pytest

import build_artifact as ba

PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")


def text(lang):
    uk = lang == "uk"
    return {
        "title": "Набір для демо" if uk else "Demo kit", "lede": "Короткий опис." if uk else "Short summary.",
        "heroAlt": "Банер" if uk else "Banner", "list": "Компоненти" if uk else "Components",
        "foot": "Примітка." if uk else "Note.", "search": "Пошук" if uk else "Search", "all": "Усі" if uk else "All",
        "shown": "{n} з {t}" if uk else "{n} of {t}", "none": "Нічого" if uk else "Nothing",
        "copy": "Копіювати" if uk else "Copy", "copied": "Скопійовано" if uk else "Copied",
        "kinds": {"app": "Програми" if uk else "Apps", "setting": "Налаштування" if uk else "Settings"},
        "one": {"app": "програма" if uk else "app", "setting": "налаштування" if uk else "setting"},
        "groups": {"tools": "інструменти" if uk else "tools", "config": "конфігурація" if uk else "config"},
        "steps": [{"label": "Крок" if uk else "Step", "text": "Запустіть скрипт." if uk else "Run the script."}],
        "stats": {"items": "компонентів" if uk else "components"},
        "dlzip": "zip", "dlmd": "md", "cpmd": "copy", "building": "…", "saved": "ok", "declined": "no",
        "nodl": "no downloads", "fail": "fail",
    }


def card(cid, group="tools", kind="app"):
    return {"id": cid, "group": group, "kind": kind, "how": f"install {cid}",
            "en": {"desc": f"{cid} does a thing.", "uses": ["Use it"]},
            "uk": {"desc": f"{cid} робить справу.", "uses": ["Використати"]}}


@pytest.fixture
def project(tmp_path):
    (tmp_path / "bundle" / "__pycache__").mkdir(parents=True)
    (tmp_path / "GUIDE.md").write_text("# Demo guide\n", encoding="utf-8")
    (tmp_path / "bundle" / "setup.py").write_text("print('hi')\n", encoding="utf-8")
    (tmp_path / "bundle" / "__pycache__" / "setup.cpython-313.pyc").write_bytes(b"\x00\x01")
    (tmp_path / "hero.png").write_bytes(PNG)
    page = {"langs": ["uk", "en"], "langLabels": {"uk": "УКР", "en": "EN"}, "storageKey": "demo-lang",
            "style": "field-manual", "hero": {"src": "hero.png", "width": 1, "height": 1},
            "groups": ["tools", "config"], "kinds": ["app", "setting"],
            "steps": [{"code": "python setup.py"}], "stats": [{"key": "items"}],
            "kit": {"zip": "demo-kit.zip", "root": "demo-kit", "guide": "GUIDE.md", "files": ["GUIDE.md", "bundle/**/*"]},
            "text": {"uk": text("uk"), "en": text("en")}}
    save(tmp_path, page, [card("alpha"), card("beta", "config", "setting")])
    return tmp_path


def save(p, page=None, cards=None):
    if page is not None:
        (p / "page.json").write_text(json.dumps(page, ensure_ascii=False), encoding="utf-8")
    if cards is not None:
        (p / "cards.json").write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")


def load(p):
    return json.loads((p / "page.json").read_text(encoding="utf-8")), json.loads((p / "cards.json").read_text(encoding="utf-8"))


def problems(p):
    return ba.check(p)[0]


def test_build_writes_page_kit_and_zip(project):
    assert ba.main([str(project)]) == 0
    out = project / "artifact"
    assert sorted(x.name for x in out.iterdir()) == ["cards.json", "hero.png", "index.html", "kit.json", "page.json"]
    page = (out / "index.html").read_text(encoding="utf-8")
    assert "{{" not in page and "Press+Start+2P" in page and 'integrity="sha384-' in page
    assert "<title>Набір для демо</title>" in page and '<html lang="uk">' in page
    assert sorted(json.loads((out / "kit.json").read_text(encoding="utf-8"))) == ["GUIDE.md", "bundle/setup.py"]
    with zipfile.ZipFile(project / "dist" / "demo-kit.zip") as z:
        assert sorted(z.namelist()) == ["demo-kit/GUIDE.md", "demo-kit/bundle/setup.py"]


def test_font_import_is_first_rule_of_the_page_style(project):
    assert ba.main([str(project)]) == 0
    page = (project / "artifact" / "index.html").read_text(encoding="utf-8")
    style = page.split("<style>", 1)[1].split("</style>", 1)[0]
    rules = re.sub(r"/\*.*?\*/", "", style, flags=re.S).strip()
    assert rules.startswith("@import"), rules[:80]  # browsers ignore @import after any other rule


def test_check_writes_nothing(project):
    assert ba.main([str(project), "--check"]) == 0
    assert not (project / "artifact").exists() and not (project / "dist").exists()


def test_page_without_kit_has_no_download_code(project):
    page, cards = load(project)
    del page["kit"]
    save(project, page)
    assert ba.main([str(project)]) == 0
    assert "jszip" not in (project / "artifact" / "index.html").read_text(encoding="utf-8")
    assert not (project / "artifact" / "kit.json").exists()


def test_page_without_hero_gets_a_plain_header(project):
    page, _ = load(project)
    del page["hero"]
    for lang in page["langs"]:
        del page["text"][lang]["heroAlt"]
    save(project, page)
    assert ba.main([str(project)]) == 0
    out = project / "artifact"
    html = (out / "index.html").read_text(encoding="utf-8")
    assert '<section class="hero plain">' in html and "<img" not in html and "{{" not in html
    assert "hero.png" not in {x.name for x in out.iterdir()}


def compare(lang, cells=("Fast", "Cheap")):
    return {"title": "Варіанти" if lang == "uk" else "Options", "head": ["", "A", "B"],
            "rows": [["Ціна" if lang == "uk" else "Cost", *cells]]}


def test_compare_table_is_optional_and_checked_as_text(project):
    page, _ = load(project)
    for lang in page["langs"]:
        page["text"][lang]["compare"] = compare(lang)
    save(project, page)
    assert problems(project) == []


@pytest.mark.parametrize("change, expected", [
    (lambda t: t["en"].pop("compare"), "compare is missing in: en"),
    (lambda t: t["uk"]["compare"].pop("title"), "text.uk.compare: missing title"),
    (lambda t: t["uk"]["compare"].update(head=["", "A"]), "text.uk.compare: head needs a criterion column and at least two options"),
    (lambda t: t["en"]["compare"]["rows"][0].pop(), "text.en.compare: row 1 has 2 cells, head has 3"),
    (lambda t: t["en"]["compare"]["rows"].append(["Risk", "x", "y"]), "compare tables differ in size between languages"),
    (lambda t: t["en"]["compare"].update(rows=[]), "text.en.compare: no rows"),
    (lambda t: t["en"].update(compare="table"), "text.en.compare: not an object"),
])
def test_compare_table_problems(project, change, expected):
    page, _ = load(project)
    for lang in page["langs"]:
        page["text"][lang]["compare"] = compare(lang)
    change(page["text"])
    save(project, page)
    refused(project, expected)


def test_page_with_hero_keeps_the_banner(project):
    assert ba.main([str(project)]) == 0
    html = (project / "artifact" / "index.html").read_text(encoding="utf-8")
    assert '<section class="hero">' in html and '<img id="hero-img" src="hero.png"' in html


@pytest.mark.parametrize("mutate, expected", [
    (lambda p, c: c.append(card("alpha")), "duplicate id"),
    (lambda p, c: c.append(card("gamma", group="nope")), "group 'nope'"),
    (lambda p, c: c.append(card("gamma", kind="nope")), "kind 'nope'"),
    (lambda p, c: c[0]["uk"].update(desc="Это ошибка."), "do not exist in Ukrainian"),
    (lambda p, c: c[0]["en"].update(uses=[]), "needs 1-3 uses"),
    (lambda p, c: c[0]["en"].update(desc="x" * 300), "desc longer"),
    (lambda p, c: c[0]["en"].update(title="Alpha"), "title is missing in: uk"),
    (lambda p, c: p["text"]["en"].pop("lede"), "text.en: missing lede"),
    (lambda p, c: p["text"]["uk"]["groups"].pop("config"), "no label for config"),
    (lambda p, c: p["text"]["en"]["steps"].clear(), "0 entries for 1 steps"),
    (lambda p, c: c[0].update(how=r"C:\Users\jdoe\tools\x"), "personal data"),
    (lambda p, c: c[0]["en"].update(desc="Mail jane.doe@corp.io for access."), "personal data"),
    (lambda p, c: p.update(style="no-such-style"), "style 'no-such-style' not found"),
    (lambda p, c: p["kit"]["files"].append("missing/*.md"), "matches nothing"),
    (lambda p, c: (p.update(links=[{"href": "javascript:alert(1)", "key": "x"}]), [p["text"][l].update(links={"x": "X"}) for l in ("uk", "en")]), "only https links"),
    (lambda p, c: p["kit"].update(zip="../../out/evil.zip"), "kit.zip: unsafe name"),
    (lambda p, c: p["kit"].update(zip=".hidden.zip"), "kit.zip: unsafe name"),
    (lambda p, c: p["kit"].update(root="../../../escape"), "kit.root: unsafe name"),
    (lambda p, c: p["kit"].update(root="a/b"), "kit.root: unsafe name"),
    (lambda p, c: p.update(style="/tmp/x"), "style: unsafe name"),
    (lambda p, c: p.update(style="../styles/x"), "style: unsafe name"),
    (lambda p, c: p["hero"].update(width='1" onerror="alert(1)'), "hero.width is not a whole number"),
    (lambda p, c: p["hero"].update(height=1.5), "hero.height is not a whole number"),
    (lambda p, c: p["text"]["en"].pop("heroAlt"), "text.en: missing heroAlt"),
    (lambda p, c: p.update(hero="hero.png"), "hero is not an object"),
    (lambda p, c: (p.update(langs=['uk" onload="x', "en"]), p["text"].update({'uk" onload="x': p["text"]["uk"]}),
                   [x.update({'uk" onload="x': x["uk"]}) for x in c]), "not a language code"),
])
def test_check_reports_problem(project, mutate, expected):
    page, cards = load(project)
    mutate(page, cards)
    save(project, page, cards)
    errs = problems(project)
    assert any(expected in e for e in errs), errs
    assert ba.main([str(project)]) == 1 and not (project / "artifact").exists()


@pytest.fixture
def outside(tmp_path_factory):
    d = tmp_path_factory.mktemp("outside")
    (d / "secret.txt").write_text("outside secret\n", encoding="utf-8")
    (d / "x.png").write_bytes(PNG)
    return d


def refused(project, expected):
    errs = problems(project)
    assert any(expected in e for e in errs), errs
    assert ba.main([str(project)]) == 1
    assert not (project / "artifact").exists() and not (project / "dist").exists()


@pytest.mark.parametrize("src, expected", [
    (lambda p, o: os.path.relpath(o / "x.png", p), "has '..' parts"),
    (lambda p, o: str(o / "x.png"), "is an absolute path"),
])
def test_hero_outside_project_is_refused(project, outside, src, expected):
    page, _ = load(project)
    page["hero"]["src"] = src(project, outside)
    save(project, page)
    refused(project, expected)


@pytest.mark.parametrize("pattern, expected", [
    (lambda o: f"../{o.name}/*.txt", "has '..' parts"),
    (lambda o: str(o / "*.txt"), "is an absolute path"),
])
def test_kit_pattern_outside_project_is_refused(project, outside, pattern, expected):
    page, _ = load(project)
    page["kit"]["files"].append(pattern(outside))
    save(project, page)
    refused(project, expected)


def symlink(link, target):
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not available")


def test_kit_glob_through_symlinked_dir_is_refused(project, outside):
    symlink(project / "linked", outside)
    page, _ = load(project)
    page["kit"]["files"].append("linked/*.txt")
    save(project, page)
    refused(project, "resolves outside the project")


def test_kit_file_symlinked_outside_is_refused(project, outside):
    symlink(project / "bundle" / "leak.txt", outside / "secret.txt")
    refused(project, "kit file bundle/leak.txt resolves outside the project")


def test_hero_symlinked_outside_is_refused(project, outside):
    (project / "hero.png").unlink()
    symlink(project / "hero.png", outside / "x.png")
    refused(project, "resolves outside the project")


def test_style_css_cannot_close_the_style_tag(project):
    (project / "styles" / "local").mkdir(parents=True)
    (project / "styles" / "local" / "style.css").write_text("body{}</STYLE><script>alert(1)</script>", encoding="utf-8")
    page, _ = load(project)
    page["style"] = "local"
    save(project, page)
    refused(project, "must not contain '</style'")


def test_shell_values_are_escaped_and_filled_in_one_pass(project):
    page, _ = load(project)
    page["text"]["uk"]["title"] = 'Набір "{{HERO_IMG}}" <b>'
    page["searchMeta"] = '{{STYLE}}" onfocus="x'
    page["hero"].update(width="640", height=320)
    save(project, page)
    assert ba.main([str(project)]) == 0
    html = (project / "artifact" / "index.html").read_text(encoding="utf-8")
    assert "<title>Набір &quot;{{HERO_IMG}}&quot; &lt;b&gt;</title>" in html
    assert '<meta name="claude:search" content="{{STYLE}}&quot; onfocus=&quot;x">' in html
    assert 'width="640" height="320"' in html and '<html lang="uk">' in html


def test_placeholders_and_safe_addresses_pass(project):
    page, cards = load(project)
    cards[0]["how"] = r"%LOCALAPPDATA%\Programs\x; C:\Users\<you>\x; git@github.com"
    save(project, page, cards)
    assert problems(project) == []


def test_private_data_in_kit_file_is_caught(project):
    (project / "bundle" / "notes.txt").write_text("home: /home/alice/projects\n", encoding="utf-8")
    assert any("kit bundle/notes.txt: personal data" in e for e in problems(project))


def test_binary_kit_file_is_caught(project):
    (project / "bundle" / "logo.bin").write_bytes(b"\xff\xfe\x00\x81")
    assert any("not UTF-8" in e for e in problems(project))


def test_project_style_overrides_builtin(project):
    (project / "styles" / "field-manual").mkdir(parents=True)
    (project / "styles" / "field-manual" / "style.css").write_text("body{--local-marker:1}", encoding="utf-8")
    assert ba.main([str(project)]) == 0
    page = (project / "artifact" / "index.html").read_text(encoding="utf-8")
    assert "--local-marker" in page and "Press+Start+2P" not in page


def test_every_builtin_style_has_css_and_guide():
    styles = [d for d in (ba.SKILL / "styles").iterdir() if d.is_dir()]
    assert styles
    for d in styles:
        assert (d / "style.css").is_file() and (d / "style.md").is_file(), d.name
        css = (d / "style.css").read_text(encoding="utf-8")
        for cls in (".hero", ".plain", ".over", ".top", ".card", ".kind", ".k-1", ".chips", ".bar", ".step"):
            assert cls in css, f"{d.name} lacks {cls}"


def builtin_styles():
    return sorted(d.name for d in (ba.SKILL / "styles").iterdir() if d.is_dir())


@pytest.mark.parametrize("style", builtin_styles())
def test_shell_classes_have_rules_in_builtin_styles(style):
    shell = (ba.SKILL / "assets" / "shell.html").read_text(encoding="utf-8")
    classes = set(re.findall(r'class="([\w-]+)', shell)) - {"cta", "cta2"}
    css = (ba.SKILL / "styles" / style / "style.css").read_text(encoding="utf-8")
    assert {c for c in classes if f".{c}" not in css} == set()


def luminance(color):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return sum(w * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for w, c in zip((.2126, .7152, .0722), rgb))


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + .05) / (lo + .05)


@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_field_notes_tokens_meet_wcag_aa(scheme):
    css = (ba.SKILL / "styles" / "field-notes" / "style.css").read_text(encoding="utf-8")
    tokens = {n: pair[scheme == "dark"] for n, *pair in re.findall(r"--([\w-]+):light-dark\((#\w{6}),(#\w{6})\)", css)}
    text = [(fg, bg) for fg in ("ink", "mute", "accent") for bg in ("bg", "panel", "sunk")] + [("on-accent", "accent"), ("bg", "ink")]
    marks = [(fg, bg) for fg in ("edge", "focus", *(f"k{n}" for n in range(1, 9))) for bg in ("bg", "panel")]
    low = {f"{a}/{b}": round(contrast(tokens[a], tokens[b]), 2)
           for pairs, need in ((text, 4.5), (marks, 3)) for a, b in pairs if contrast(tokens[a], tokens[b]) < need}
    assert low == {}


def test_card_title_can_differ_per_language(project):
    _, cards = load(project)
    cards[0]["uk"]["title"], cards[0]["en"]["title"] = "Альфа", "Alpha"
    save(project, cards=cards)
    assert problems(project) == []
    shell = (ba.SKILL / "assets" / "shell.html").read_text(encoding="utf-8")
    assert "esc(b.title||i.title||i.id)" in shell


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_shell_script_parses(tmp_path):
    shell = (ba.SKILL / "assets" / "shell.html").read_text(encoding="utf-8")
    js = re.search(r"<script>\n(.*)</script>", shell, re.S).group(1)
    f = tmp_path / "shell.js"
    f.write_text(js, encoding="utf-8")
    r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
