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
registration. The dependency resolves from PyPI once the package is published
([FR-004](./FR-004-public-distribution-by-trusted-publishing.md)).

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

The record step SHALL run after a failed test step, and the job SHALL still end as
failed. In GitHub Actions the record step carries `if: ${{ !cancelled() }}`; in
this repository `make test-evidence` is the job.

### Ids a marker names

A `trace` marker in the repository SHALL name only ids that the repository's
specification declares. It can be any id that the repository's specification declares,
for example that of an acceptance criterion, a constraint, a test case or a stakeholder
requirement's validation criterion. That is the one rule of
[Quoin FR-120](ix://agent-ix/quoin/FR-120), "Which ids a test may carry", and Quire
follows it too.

- A criterion or constraint is bound by its own id. A test names each one it asserts.
- A test case or validation criterion row is backed by its own id in `quire coverage`.
  `quoin evidence record` lists such an id as declared and exits 0. It binds a criterion
  only when the criterion's Verification cell names the test case.
- `quoin evidence record` exits 1 when a result carries an id that the specification does
  not declare, although it still records the run and binds the ids that match
  ([Quoin FR-030-AC-32](ix://agent-ix/quoin/FR-030)).

Quoin before v0.54.0 exits 1 on every id that binds no criterion.

### The repository's own matrix

The repository's own matrix SHALL back its acceptance criteria with tagged tests:
each criterion verified by test has at least one test that asserts it and carries
its id in a `trace` marker. A test carries an id only where it asserts that
criterion. A criterion that no test asserts stays unbacked and is listed with the
reason in the repository's Test Matrix; it is never tagged onto a test to make the
matrix full. A validation criterion that a test demonstrates is backed the same way, by
a marker that names it.

## Acceptance Criteria

| ID | Criteria | Verification |
| --- | --- | --- |
| FR-003-AC-1 | In a repository with `ix-trace-py` installed whose only tracing configuration is `junit_family = "xunit1"` in `[tool.pytest.ini_options]`, `QUIRE_TRACE_EMIT=1 pytest --junit-xml=junit.xml`, with no `-p` and no `-o`, passes and writes a `junit.xml` whose marked test case carries `trace` and `file`. | Test |
| FR-003-AC-2 | For that repository with its suite declared, `quoin evidence record` with `--adapter junit --results junit.xml` binds the marked id. | Test |
| FR-003-AC-3 | The same repository without the `junit_family` setting fails the test step with an error naming `junit_family=xunit1` and writes no `junit.xml`. | Test |
| FR-003-AC-4 | In this repository, `quire coverage` reports as unbacked, among acceptance criteria, constraints and validation criteria, exactly those the Test Matrix lists as unbacked. | Test |
| FR-003-AC-5 | A repository freshly generated from the Agent IX Python template, with its CI steps run locally, records its sample test's id as bound and `quire coverage` reports that criterion backed. | Demonstration |
| FR-003-AC-6 | The job that tests and records, run with its marked test made to fail, still records the run, whose entry is a failure that binds nothing, and ends as failed; with the test passing it records, binds and ends as passed. | Test |
| FR-003-AC-7 | The job of a passing run whose marker names a criterion and a test case of the specification that no Verification cell names binds the criterion and ends as passed. The same job with an id that the specification does not declare ends as failed, naming the id. Every id a marker of this repository names is declared in its specification. | Test |

## Dependencies

- **Upstream**: [FR-001](./FR-001-pytest-trace-marker-plugin.md), [US-001](../usecase/US-001-run-a-marked-suite-and-record-its-evidence.md), [Quoin FR-120](ix://agent-ix/quoin/FR-120).
- **Downstream**: the Agent IX Python project template and `python-service-actions`, which will carry this contract into generated repositories when PLAT-1662 is done.
