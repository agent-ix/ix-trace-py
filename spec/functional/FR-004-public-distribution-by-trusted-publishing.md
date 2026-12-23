---
id: FR-004
title: "The package is distributed from public PyPI by Trusted Publishing"
type: FR
relationships:
  - target: "ix://agent-ix/ix-trace-py/StR-001"
    type: "implements"
    cardinality: "1:1"
---

# FR-004: The package is distributed from public PyPI by Trusted Publishing

## Description

The release workflow SHALL distribute the package as `ix-trace-py` from the
public Python Package Index, so that a repository outside Agent IX installs it with `pip install
ix-trace-py` and no registry configuration.

## Behavior

- The release workflow of this repository SHALL publish to PyPI by Trusted
  Publishing, in which PyPI accepts the short-lived identity token GitHub issues
  to that workflow run.
- The release workflow SHALL NOT hold or read an index token or password.
- The release workflow SHALL start only by hand, on a version tag.
- The built wheel and source distribution SHALL carry the licence text, the
  README as long description, the `pytest11` entry point and the `pytest`
  dependency.

## Acceptance Criteria

| ID | Criteria | Verification |
| --- | --- | --- |
| FR-004-AC-1 | `pyproject.toml` declares the name `ix-trace-py` (normalised), a description, the licence `AGPL-3.0-or-later`, `README.md` as readme, the repository URL, the supported Python range and the `pytest` dependency, and registers the `pytest11` entry point; it registers no command or entry point whose module the distribution does not carry. | Test |
| FR-004-AC-2 | A wheel built from the repository and installed into a clean virtualenv runs a traced test, and the ids appear in the JUnit output. | Demonstration |
| FR-004-AC-3 | The release workflow has `workflow_dispatch` as its only trigger; its publishing job runs only for a `v*` tag, has `id-token: write` in the `pypi` environment and publishes with `pypa/gh-action-pypi-publish`; no job of it names a password, a token or a `secrets` value. | Test |
| FR-004-AC-4 | `pip install ix-trace-py` from public PyPI installs the release the workflow published, and the plugin loads. | Demonstration |
| FR-004-AC-5 | The wheel and the source distribution built from the repository each contain the licence text of `LICENSE`. | Test |

## Dependencies

- **Upstream**: [StR-001](../stakeholder/StR-001-python-tests-bind-ids-at-run-time.md).
- **Downstream**: [FR-003](./FR-003-python-repository-traces-end-to-end.md), whose dependency declaration will resolve against this distribution once it is published.
