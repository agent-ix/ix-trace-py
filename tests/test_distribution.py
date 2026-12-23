"""Acceptance tests for FR-004: the distribution metadata and release workflow."""

import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.trace("FR-004-AC-1", "TC-035")
def test_tc035_metadata_is_complete_for_a_public_release():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    poetry = project["tool"]["poetry"]
    assert poetry["name"].replace("_", "-") == "ix-trace-py"
    assert poetry["description"]
    assert poetry["license"] == "AGPL-3.0-or-later"
    assert (ROOT / "LICENSE").is_file()
    assert poetry["readme"] == "README.md"
    assert poetry["repository"] == "https://github.com/agent-ix/ix-trace-py"
    assert poetry["dependencies"].keys() == {"python", "pytest"}
    assert poetry["plugins"]["pytest11"] == {"ix_trace_py.plugin": "ix_trace_py.plugin"}
    packaged = {p["include"] for p in poetry["packages"]}
    targets = [
        *poetry.get("scripts", {}).values(),
        *(t for group in poetry["plugins"].values() for t in group.values()),
    ]
    assert {t.split(":")[0].split(".")[0] for t in targets} <= packaged
    assert "scripts" not in project["project"]


@pytest.mark.trace("FR-004-AC-3", "TC-036")
def test_tc036_release_is_manual_tagged_and_tokenless():
    text = (ROOT / ".github" / "workflows" / "release.yml").read_text()
    workflow = yaml.safe_load(text)
    # YAML 1.1 reads the key `on` as the boolean True.
    assert set(workflow[True]) == {"workflow_dispatch"}
    publish = workflow["jobs"]["publish"]
    assert publish["if"] == "startsWith(github.ref, 'refs/tags/v')"
    assert publish["environment"]["name"] == "pypi"
    assert publish["permissions"] == {"id-token": "write"}
    actions = [step.get("uses", "") for step in publish["steps"]]
    assert any(a.startswith("pypa/gh-action-pypi-publish@") for a in actions)
    body = "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")
    ).lower()
    for forbidden in ("secrets.", "password", "token:", "api-token", "gcp_"):
        assert forbidden not in body.replace("id-token: write", "")
