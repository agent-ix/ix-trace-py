---
id: FR-003
title: "A Python repository traces from a marked test to bound evidence"
type: FR
relationships:
  - target: "ix://agent-ix/ix-trace-py/StR-001"
    type: "implements"
    cardinality: "1:1"
  - target: "ix://agent-ix/ix-trace-py/US-001"
    type: "implements"
    cardinality: "1:1"
  - target: "ix://agent-ix/quoin/FR-120"
    type: "implements"
    cardinality: "1:1"
---

# FR-003: A Python repository traces from a marked test to bound evidence

## Description

The traced Python repository SHALL carry everything needed to take a marked test
to bound evidence with no step added by hand, when it is generated from a project
template as when it is set up by its authors. [FR-001](./FR-001-pytest-trace-marker-plugin.md) states what
the plugin does in one run; this requirement states what the repository around it
contains.

## Behavior

### Dependency

The repository SHALL declare `ix-trace-py` as a dependency. It is a development
dependency where only tests use it, and a runtime dependency where production code
imports `implements` ([FR-002](./FR-002-implements-decorator.md)). Installing it
is enough to load the plugin: the repository adds no `-p` option and no `conftest`
registration.

### JUnit family, stated once

The repository SHALL state `junit_family = "xunit1"` once, in its pytest
configuration (`[tool.pytest.ini_options]` in `pyproject.toml`), and no command
line or CI step repeats it. The reason is that pytest's default family, `xunit2`,
drops the `file` attribute, without which a result cannot be joined to its test,
so the plugin fails an enabled run under it (FR-001-AC-9).

### Test run

The repository's test step SHALL run from the repository root as
`QUIRE_TRACE_EMIT=1 pytest --junit-xml=junit.xml`. The result file is `junit.xml`
at the repository root.

### Evidence record

The repository SHALL declare the suite in `spec/evidence/suites.md`. After the
test step, whether the run passed or failed, it SHALL run
`quoin evidence record --suite <SUITE-N> --tool "pytest <version>" --adapter junit --results junit.xml`,
where `<version>` is the exact version of the pytest that ran.

### The repository's own matrix

The repository's own matrix SHALL back its acceptance criteria with tagged tests:
each criterion verified by test has at least one test that asserts it and carries
its id in a `trace` marker. A test carries an id only where it asserts that
criterion. A criterion that no test asserts stays unbacked and is listed with the
reason in the repository's Test Matrix; it is never tagged onto a test to make the
matrix full.

## Acceptance Criteria

| ID | Criteria | Verification |
| --- | --- | --- |
| FR-003-AC-1 | In a repository with `ix-trace-py` installed whose only tracing configuration is `junit_family = "xunit1"` in `[tool.pytest.ini_options]`, `QUIRE_TRACE_EMIT=1 pytest --junit-xml=junit.xml`, with no `-p` and no `-o`, passes and writes a `junit.xml` whose marked test case carries `trace` and `file`. | Test |
| FR-003-AC-2 | For that repository with its suite declared, `quoin evidence record` with `--adapter junit --results junit.xml` binds the marked id. | Test |
| FR-003-AC-3 | The same repository without the `junit_family` setting fails the test step with an error naming `junit_family=xunit1` and writes no `junit.xml`. | Test |
| FR-003-AC-4 | In this repository, `quire coverage` reports as unbacked exactly the criteria the Test Matrix lists as unbacked, and no other row. | Test |
| FR-003-AC-5 | A repository freshly generated from the Agent IX Python template, with its CI steps run locally, records its sample test's id as bound and `quire coverage` reports that criterion backed. | Demonstration |

## Dependencies

- **Upstream**: [FR-001](./FR-001-pytest-trace-marker-plugin.md), [US-001](../usecase/US-001-run-a-marked-suite-and-record-its-evidence.md), [Quoin FR-120](ix://agent-ix/quoin/FR-120).
- **Downstream**: the Agent IX Python project template and `python-service-actions`, which carry this contract into generated repositories.
