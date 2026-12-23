"""Acceptance tests for FR-004: the distribution metadata and release workflow."""

import re
import subprocess
import tarfile
import tomllib
import zipfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.trace("FR-004-AC-1")
def test_tc035_metadata_is_complete_for_a_public_release():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    poetry = project["tool"]["poetry"]
    assert poetry["name"].replace("_", "-") == "ix-trace-py"
    assert poetry["description"]
    assert poetry["license"] == "AGPL-3.0-or-later"
    assert (ROOT / "LICENSE").is_file()
    assert poetry["readme"] == "README.md"
    assert poetry["repository"] == "https://github.com/agent-ix/ix-trace-py"
    assert poetry["dependencies"] == {"python": ">=3.13,<3.14", "pytest": ">=7.0"}
    assert poetry["plugins"]["pytest11"] == {"ix_trace_py.plugin": "ix_trace_py.plugin"}
    packaged = {p["include"] for p in poetry["packages"]}
    targets = [
        *poetry.get("scripts", {}).values(),
        *(t for group in poetry["plugins"].values() for t in group.values()),
    ]
    for target in targets:
        module = target.split(":")[0].split(".")
        assert module[0] in packaged, target
        path = ROOT.joinpath(*module)
        assert path.with_suffix(".py").is_file() or (path / "__init__.py").is_file()
    assert not project["project"].keys() & {"scripts", "gui-scripts", "entry-points"}


@pytest.mark.trace("FR-004-AC-3")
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
    assert not re.search(r"\bsecrets\b", body)
    for forbidden in ("password", "token:", "api-token", "gcp_"):
        assert forbidden not in body.replace("id-token: write", "")


@pytest.mark.trace("FR-004-AC-5")
def test_tc038_wheel_and_sdist_carry_the_licence_text(tmp_path):
    subprocess.run(
        ["poetry", "build", "--output", str(tmp_path)],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    licence = (ROOT / "LICENSE").read_bytes()
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        (name,) = [n for n in archive.namelist() if n.endswith("/LICENSE")]
        assert archive.read(name) == licence
    (sdist,) = tmp_path.glob("*.tar.gz")
    with tarfile.open(sdist) as archive:
        root = sdist.name.removesuffix(".tar.gz")
        assert archive.extractfile(f"{root}/LICENSE").read() == licence
