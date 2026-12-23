"""Acceptance tests for FR-003: what a traced Python repository contains."""

import json
import os
import re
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


@pytest.mark.trace("FR-003-AC-1", "TC-031")
def test_tc031_one_setting_traces_a_marked_test(tmp_path):
    repo = adopter(tmp_path)
    out = test_step(repo)
    assert out.returncode == 0, out.stdout + out.stderr
    (case,) = cases(ET.parse(repo / "junit.xml").getroot())
    assert trace_of(case) == "FR-001-AC-1"
    assert case.get("file") == "tests/test_sample.py"


@pytest.mark.trace("FR-003-AC-2", "TC-032")
@needs_quoin
def test_tc032_the_result_file_is_recorded_and_bound(tmp_path):
    repo = adopter(tmp_path)
    assert test_step(repo).returncode == 0
    assert record(repo, "junit.xml")["bound"] == ["FR-001-AC-1"]


@pytest.mark.trace("FR-003-AC-3", "TC-033")
def test_tc033_without_the_setting_the_run_fails_naming_it(tmp_path):
    repo = adopter(tmp_path, "[tool.pytest.ini_options]\n")
    out = test_step(repo)
    assert out.returncode != 0
    assert "junit_family=xunit1" in out.stderr
    assert not (repo / "junit.xml").exists()


def listed_unbacked() -> set[str]:
    """The ids of the Test Matrix's `Unbacked Criteria` table."""
    text = (ROOT / "spec" / "tests.md").read_text()
    section = text.split("## Unbacked Criteria", 1)[1].split("\n## ", 1)[0]
    return set(re.findall(r"^\| ([A-Za-z]+-\d+(?:-[A-Z]+-\d+)?) \|", section, re.M))


@pytest.mark.trace("FR-003-AC-4", "TC-034")
@needs_quire
def test_tc034_only_the_listed_criteria_are_unbacked():
    report = json.loads(
        subprocess.run(
            ["quire", "coverage", "--json", "--scope", str(ROOT)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    unbacked = {t["id"] for t in report["minted_targets"] if not t["backed"]}
    unbacked |= {row["row_id"] for row in report["unbacked_rows"]}
    assert unbacked == listed_unbacked()
