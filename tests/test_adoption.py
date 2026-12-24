"""Acceptance tests for FR-003: what a traced Python repository contains."""

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from tests.helpers import cases, trace_of
from tests.test_quire_quoin import (
    ROOT,
    TAGGED,
    make_repo,
    needs_quire,
    needs_quoin,
    record,
)

CONFIG = '[tool.pytest.ini_options]\njunit_family = "xunit1"\n'


def adopter(tmp_path: Path, config: str = CONFIG) -> Path:
    """A repository holding a marked test and its pytest configuration."""
    repo = make_repo(tmp_path, TAGGED.format(outcome="True"))
    (repo / "pyproject.toml").write_text(config)
    return repo


def test_step(repo: Path) -> subprocess.CompletedProcess:
    """The test step FR-003 states, over the installed plugin: no -p, no -o."""
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD")
    }
    env["QUIRE_TRACE_EMIT"] = "1"
    return subprocess.run(
        [sys.executable, "-m", "pytest", "--junit-xml=junit.xml"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
    )


test_step.__test__ = False


@pytest.mark.trace("FR-003-AC-1")
def test_tc031_one_setting_traces_a_marked_test(tmp_path):
    repo = adopter(tmp_path)
    out = test_step(repo)
    assert out.returncode == 0, out.stdout + out.stderr
    (case,) = cases(ET.parse(repo / "junit.xml").getroot())
    assert trace_of(case) == "FR-001-AC-1"
    assert case.get("file") == "tests/test_sample.py"


@pytest.mark.trace("FR-003-AC-2")
@needs_quoin
def test_tc032_the_result_file_is_recorded_and_bound(tmp_path):
    repo = adopter(tmp_path)
    assert test_step(repo).returncode == 0
    assert record(repo, "junit.xml")["bound"] == ["FR-001-AC-1"]


@pytest.mark.trace("FR-003-AC-3")
def test_tc033_without_the_setting_the_run_fails_naming_it(tmp_path):
    repo = adopter(tmp_path, "[tool.pytest.ini_options]\n")
    out = test_step(repo)
    assert out.returncode != 0
    assert "junit_family=xunit1" in out.stderr
    assert not (repo / "junit.xml").exists()


def job(repo: Path) -> subprocess.CompletedProcess:
    """This repository's test-and-record job, run over `repo`."""
    shutil.copy(ROOT / "Makefile", repo / "Makefile")
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "MAKEFLAGS", "MAKELEVEL")
    }
    return subprocess.run(
        ["make", "test-evidence", f"PYTEST={sys.executable} -m pytest"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
    )


@pytest.mark.trace("FR-003-AC-6")
@needs_quoin
@pytest.mark.parametrize("passes", [True, False])
def test_tc037_a_failed_run_is_recorded_and_still_fails(tmp_path, passes):
    repo = make_repo(tmp_path, TAGGED.format(outcome=passes))
    (repo / "pyproject.toml").write_text(CONFIG)
    out = job(repo)
    assert (out.returncode == 0) is passes, out.stdout + out.stderr
    (run,) = (repo / "spec" / "evidence" / "runs" / "SUITE-001").glob("*.json")
    (entry,) = json.loads(run.read_text())["entries"]
    assert entry["outcome"] == ("pass" if passes else "fail")
    bindings = (repo / "spec" / "evidence" / "bindings.json").read_text()
    assert ("FR-001-AC-1" in bindings) is passes


def repo_also_naming(tmp_path: Path, trace_id: str) -> Path:
    """A repository whose one test passes and names FR-001-AC-1 and `trace_id`."""
    source = TAGGED.format(outcome=True).replace(
        '"FR-001-AC-1"', f'"FR-001-AC-1", "{trace_id}"'
    )
    repo = make_repo(tmp_path, source)
    (repo / "pyproject.toml").write_text(CONFIG)
    return repo


@pytest.mark.trace("FR-003-AC-7")
@needs_quoin
def test_tc039_an_undeclared_id_fails_the_record(tmp_path):
    out = job(repo_also_naming(tmp_path, "TC-999"))
    assert out.returncode != 0
    assert "unmatched trace ids: TC-999" in out.stderr


@pytest.mark.trace("FR-003-AC-7")
@needs_quoin
def test_tc041_a_declared_test_case_id_passes_the_record(tmp_path):
    repo = repo_also_naming(tmp_path, "TC-001")
    out = job(repo)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "unmatched" not in out.stderr
    store = json.loads((repo / "spec/evidence/bindings.json").read_text())
    assert [b["obligation"] for b in store["bindings"]] == ["FR-001-AC-1"]


def marked_ids() -> set[str]:
    """Every id a `trace` marker on a test of this repository names."""
    ids: set[str] = set()
    for module in (ROOT / "tests").glob("test_*.py"):
        for node in ast.walk(ast.parse(module.read_text())):
            for decorator in getattr(node, "decorator_list", []):
                if ast.unparse(decorator).startswith("pytest.mark.trace("):
                    ids |= {arg.value for arg in decorator.args}
    return ids


def coverage() -> dict:
    return json.loads(
        subprocess.run(
            ["quire", "coverage", "--json", "--scope", str(ROOT)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )


@pytest.mark.trace("FR-003-AC-7")
@needs_quire
def test_tc040_every_id_this_repository_emits_is_declared():
    ids = marked_ids()
    assert ids
    report = coverage()
    declared = {row["id"] for row in report["obligations"] + report["minted_targets"]}
    assert ids <= declared


def listed_unbacked() -> set[str]:
    """The ids of the Test Matrix's `Unbacked Criteria` table."""
    text = (ROOT / "spec" / "tests.md").read_text()
    section = text.split("## Unbacked Criteria", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| ([A-Za-z]+-\d+(?:-[A-Z]+-\d+)?) \|", section, re.M))


@pytest.mark.trace("FR-003-AC-4")
@needs_quire
def test_tc034_only_the_listed_criteria_are_unbacked():
    report = coverage()
    # Suite registry and test case rows are not criteria.
    unbacked = {
        t["id"]
        for t in report["minted_targets"]
        if not t["backed"] and t["target"] not in ("suite", "test-case")
    }
    assert unbacked == listed_unbacked()
