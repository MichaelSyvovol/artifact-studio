import importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path

import pytest

import build_artifact as ba

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"
spec = importlib.util.spec_from_file_location("eval_run", EVALS / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)
CASES = sorted(p.parent for p in EVALS.glob("*/prompt.md"))


def test_every_case_is_complete():
    assert CASES
    for case in CASES:
        assert (case / "graders").is_dir() and list((case / "graders").glob("*.md")), case.name
        if (case / "case.yaml").exists():
            assert f"name: {case.name}" in (case / "case.yaml").read_text(encoding="utf-8")
        assert (case / "prompt.md").read_text(encoding="utf-8").startswith("---\n"), case.name


def test_stage_copies_plugin_and_cases_only(tmp_path):
    staged = run.stage(tmp_path / "staged")
    assert (staged / ".claude-plugin" / "plugin.json").is_file()
    assert (staged / "skills" / "doc-artifact" / "SKILL.md").is_file()
    assert sorted(p.name for p in (staged / "evals").iterdir()) == [c.name for c in CASES]
    assert not (staged / "evals" / "run.py").exists() and not (staged / "evals" / "results").exists()
    cmd = run.command(staged, tmp_path / "out", ["--case", "x"])
    assert cmd[:4] == ["claude", "plugin", "eval", str(staged)] and "--scaffold" in cmd and cmd[-2:] == ["--case", "x"]


def scaffold(case, tmp_path):
    bash = shutil.which("bash")
    if not bash:
        pytest.skip("bash not installed")
    subprocess.run([bash, str(EVALS / case / "scaffold.sh")], cwd=tmp_path, check=True)
    return tmp_path


def test_check_case_scaffold_has_exactly_the_planted_problems(tmp_path):
    errs = ba.check(scaffold("check-blocks-publish", tmp_path) / "demo")[0]
    assert len(errs) == 2 and all("personal data" in e for e in errs), errs
    assert any("jdoe" in e for e in errs) and any("jane.doe@corp.io" in e for e in errs)


def test_style_case_scaffold_is_a_clean_project(tmp_path):
    demo = scaffold("new-style-is-local", tmp_path) / "demo"
    assert ba.check(demo)[0] == []
    assert json.loads((demo / "page.json").read_text(encoding="utf-8"))["style"] == "field-manual"


@pytest.mark.parametrize("args, ok", [
    ([], False),
    (["--case", "x"], False),
    (["--max-cost-usd"], False),
    (["--max-cost-usd="], False),
    (["--max-cost-usd", "--case", "x"], False),
    (["--max-cost-usd", "5"], True),
    (["--case", "x", "--max-cost-usd=2.5"], True),
])
def test_cost_cap_is_detected(args, ok):
    assert run.has_cost_cap(args) is ok


def test_run_without_cost_cap_starts_nothing(monkeypatch, capsys):
    def boom(*a, **k):
        raise AssertionError("eval run started without --max-cost-usd")
    monkeypatch.setattr(run.subprocess, "call", boom)
    monkeypatch.setattr(run, "stage", boom)
    assert run.main([]) != 0
    assert "--max-cost-usd" in capsys.readouterr().err


def test_bare_script_refuses_before_claude(tmp_path):
    env = {"PATH": str(tmp_path)}  # no claude on PATH: the guard must exit before any lookup
    if "SYSTEMROOT" in os.environ:
        env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]  # Windows Python cannot start without it
    r = subprocess.run([sys.executable, "-I", str(EVALS / "run.py")], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert r.returncode != 0 and "--max-cost-usd" in r.stderr, r
    assert "Traceback" not in r.stderr and r.stdout == ""
