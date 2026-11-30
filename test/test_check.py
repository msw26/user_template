"""Proste testy dla scripts/check.py (uruchom: pytest)."""

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check.py"

spec = importlib.util.spec_from_file_location("check", SCRIPT)
check = importlib.util.module_from_spec(spec)
sys.modules["check"] = check
spec.loader.exec_module(check)


def test_build_steps_check_mode():
    steps = {s.name: s.cmd for s in check.build_steps(fix=False)}
    assert "--check" in steps["ruff format"]
    assert "--fix" not in steps["ruff check"]
    assert "-check" in steps["terraform fmt"]


def test_build_steps_fix_mode():
    steps = {s.name: s.cmd for s in check.build_steps(fix=True)}
    assert "--fix" in steps["ruff check"]
    assert "--check" not in steps["ruff format"]
    assert "-check" not in steps["terraform fmt"]


def test_run_skips_missing_tool(capsys):
    step = check.Step("fake", "ruff", ["x"], "narzedzie-ktorego-nie-ma-xyz")
    assert check.run(step) is True
    assert "SKIP" in capsys.readouterr().out


@pytest.mark.parametrize("initialized", [False, True])
def test_build_steps_validate_only_after_init(monkeypatch, tmp_path, initialized):
    monkeypatch.setattr(check, "ROOT", tmp_path)
    if initialized:
        (tmp_path / ".terraform").mkdir()

    names = [step.name for step in check.build_steps(fix=False)]
    assert ("terraform validate" in names) is initialized


@pytest.mark.parametrize("returncode", [0, 1])
def test_run_reports_command_result(monkeypatch, capsys, tmp_path, returncode):
    step = check.Step("lint", "ruff", ["ruff", "check", "scripts"], "ruff")
    calls = []

    def run_command(cmd, *, cwd, capture_output, text):
        calls.append((cmd, cwd, capture_output, text))
        return SimpleNamespace(returncode=returncode, stdout="output\n", stderr="error\n")

    monkeypatch.setattr(check, "ROOT", tmp_path)
    monkeypatch.setattr(check.shutil, "which", lambda tool: "/usr/bin/ruff")
    monkeypatch.setattr(check.subprocess, "run", run_command)

    assert check.run(step) is (returncode == 0)
    assert calls == [(step.cmd, tmp_path, True, True)]
    output = capsys.readouterr().out
    if returncode == 0:
        assert "OK" in output
        assert "output" not in output
    else:
        assert "FAIL" in output
        assert "output\nerror" in output


def test_main_skips_group_and_succeeds(monkeypatch, capsys):
    steps = [
        check.Step("lint", "ruff", ["ruff"], "ruff"),
        check.Step("fmt", "terraform", ["terraform"], "terraform"),
    ]
    called = []
    monkeypatch.setattr(sys, "argv", ["check.py", "--fix", "--skip", "terraform"])
    monkeypatch.setattr(check, "build_steps", lambda fix: steps if fix else [])
    monkeypatch.setattr(check, "run", lambda step: called.append(step.name) or True)

    assert check.main() == 0
    assert called == ["lint"]
    assert "Wszystko OK." in capsys.readouterr().out


def test_main_reports_all_failures(monkeypatch, capsys):
    steps = [
        check.Step("lint", "ruff", ["ruff"], "ruff"),
        check.Step("fmt", "terraform", ["terraform"], "terraform"),
    ]
    called = []
    monkeypatch.setattr(sys, "argv", ["check.py"])
    monkeypatch.setattr(check, "build_steps", lambda fix: steps)
    monkeypatch.setattr(check, "run", lambda step: called.append(step.name) or False)

    assert check.main() == 1
    assert called == ["lint", "fmt"]
    assert "Niepowodzenia: lint, fmt" in capsys.readouterr().out


def test_help_exits_zero():
    result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "--fix" in result.stdout
