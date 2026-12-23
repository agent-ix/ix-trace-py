---
id: TM-001
title: "ix-trace-py Test Matrix"
type: TestMatrix
---

# Test Matrix

## Overview

This matrix says where each acceptance criterion in `ix-trace-py/spec/` is
verified. The link from a criterion to its tests is the `trace` marker on the
test, and `quire matrix` computes it.

## Matrix Rules

1. **Coverage Rule** — every acceptance criterion has at least one trace, or an
   explicit row saying why it has none.
2. **A test carries what it asserts** — a marker names the acceptance criteria
   and constraints the test asserts, and no other id.
3. **Real runs** — emission is observed by running pytest in a subprocess over a
   fixture suite and reading the JUnit file it wrote, not by calling plugin
   internals.

## Functional Requirement Coverage

| Functional Req | Acceptance Criteria | Status |
|----|----|----|
| FR-001 pytest trace-marker plugin | AC-1..11; CON-1 | ✅ Implemented — passing |
| FR-002 implements decorator | AC-1..11; CON-1..4 | ✅ Implemented — passing |
| FR-003 repository traces end to end | AC-1..7 | ✅ Implemented — passing; AC-5 unbacked, see below |
| FR-004 public distribution | AC-1..5 | ⚠️ Not published; AC-2, AC-4 unbacked, see below |

## Test Case Summary

A marker may not name a test case id
([FR-003](./functional/FR-003-python-repository-traces-end-to-end.md)), so
`quire coverage` reports every row of this table as unbacked. The test function
of row `TC-NNN` is named `test_tcNNN_*`.

| Test ID | Title | Type | Priority | Traces To |
|----|----|----|----|----|
| TC-001 | Plugin registers `trace`: a marked test collects warning-free and passes `--strict-markers`, emission on and off | Integration | P1 | FR-001-AC-1 |
| TC-002 | Emission off: JUnit equals the no-plugin run apart from timing, no `trace` property, no non-stdlib import | Integration | P1 | FR-001-AC-2 |
| TC-003 | Emission on: a function's markers give one `trace` property with each id once; class and module markers add nothing | Integration | P1 | FR-001-AC-3 |
| TC-004 | Emission on: ids are only marker arguments, none inferred from names; a non-`str` argument fails the run naming the test | Integration | P1 | FR-001-AC-4 |
| TC-005 | Symbols: module-level bare name, `Class.method`, nested-class `Outer.Inner.method`, parametrized `[case]` stripped to two cases; `name`==`classname`, `file` set, equal to `quire coverage --json` | Integration | P1 | FR-001-AC-5 |
| TC-006 | Outcomes: fail, setup error, skip and xfail keep pytest's own outcome and their ids | Integration | P1 | FR-001-AC-6 |
| TC-007 | xdist with two workers: each marked test once with its own ids | Integration | P1 | FR-001-AC-7 |
| TC-008 | Result file written by pytest's own writer, no sidecar or post-run step | Integration | P1 | FR-001-AC-8 |
| TC-009 | Any family other than `xunit1`/`legacy` (`xunit2`, the default) fails the enabled run naming the family and `-o junit_family=xunit1`; `xunit1` and `legacy` carry `trace`, `name`, `classname`, `file` | Integration | P1 | FR-001-AC-9 |
| TC-010 | Cost: 500-test marked suite under 5% median overhead with emission on | Integration | P1 | FR-001-AC-10 |
| TC-011 | End to end: real pytest suite -> `quoin evidence record` binds; failing variant binds nothing | E2E | P1 | FR-001-AC-11 |
| TC-012 | Installed plugin autoloads: no `-p`, no conftest; `trace` registered under `--strict-markers` and ids emitted | Integration | P1 | FR-001-AC-1 |
| TC-013 | Inherited method is emitted as the defining class's symbol (`TestBase.test_x`), equal to `quire coverage --json` | Integration | P1 | FR-001-AC-5 |
| TC-014 | Marks from `pytest.param(..., marks=...)` are not function markers and emit no id | Integration | P1 | FR-001-AC-3 |
| TC-015 | A `trace` marker with keyword arguments fails the enabled run naming the test | Integration | P1 | FR-001-AC-4 |
| TC-016 | Identity: `@implements` on a function, `async def`, method, staticmethod-wrapped method and class returns the identical object with unchanged behaviour and signature | Unit | P1 | FR-002-AC-1 |
| TC-017 | No retained reference: `sys.getrefcount` and `gc.get_referrers` of the decorated object unchanged across decoration, with `vars()` and the package namespace equal; a fixture registry in a module, a closure and an in-place list each fail it | Unit | P1 | FR-002-AC-2 |
| TC-018 | Several ids and a repeated id are accepted | Unit | P1 | FR-002-AC-3 |
| TC-019 | `implements()` raises `ValueError` showing a well-formed call; a non-`str` argument raises `TypeError` naming its type and position; each at decoration | Unit | P1 | FR-002-AC-4 |
| TC-020 | `import ix_trace_py` with `pytest` unimportable succeeds, `implements` works, and `pytest` is absent from `sys.modules` | Integration | P1 | FR-002-AC-5 |
| TC-021 | Stacking above and below another decorator `D` and above `@pytest.mark.trace(...)` yields `D` alone's result and gives `D` the unchanged object | Unit | P1 | FR-002-AC-6 |
| TC-022 | Valid on module-level, method, nested function, nested class and test function; a test keeps its collection and `trace` property | Integration | P1 | FR-002-AC-7 |
| TC-023 | Decorated function `is` the undecorated function | Unit | P1 | FR-002-AC-8 |
| TC-024 | A fixture package decorated with `@implements(...)` and `@ix_trace_py.implements(...)` yields one `implements` per id and no `verifies` through `quire coverage --json`; a renamed import and single-quoted, raw and triple-quoted literals run and bind nothing | E2E | P1 | FR-002-AC-9 |
| TC-025 | Shape rule: `""`, `"FR 2"`, `"A-1, A-2"`, `"FR-XXX"` and `"1-A"` raise `ValueError` naming the argument; `ZZ-001`, `MADEUP-042-AC-9` and `interface_004-AC-1` are accepted; no kind list exists in the package | Unit | P1 | FR-002-AC-10 |
| TC-026 | A nested decorated definition checks its ids on each call of the enclosing function, a module-level one once at import, and both return the unchanged object | Unit | P1 | FR-002-AC-11 |
| TC-027 | Result file is opened for writing once, by pytest's JUnit writer, and never renamed or replaced | Integration | P1 | FR-001-CON-1 |
| TC-028 | `implements` passed to the `trace` marker fails the enabled run naming the keyword | Integration | P1 | FR-002-CON-1 |
| TC-029 | No module of the package imports a source parser, a file reader or the extractor | Static | P1 | FR-002-CON-2 |
| TC-030 | The package exports no `trace` name | Unit | P1 | FR-002-CON-3 |
| TC-031 | A repository whose only setting is `junit_family` traces a marked test with no `-p` and no `-o` | E2E | P1 | FR-003-AC-1 |
| TC-032 | That repository's `junit.xml` is recorded by `quoin evidence record` and the id is bound | E2E | P1 | FR-003-AC-2 |
| TC-033 | Without the `junit_family` setting the run fails naming the remedy and writes no file | E2E | P1 | FR-003-AC-3 |
| TC-034 | `quire coverage` on this repository leaves unbacked exactly the rows listed under Unbacked Criteria | E2E | P1 | FR-003-AC-4 |
| TC-035 | Metadata is complete for a public release and registers no command whose module is not shipped | Static | P1 | FR-004-AC-1 |
| TC-036 | The release workflow is manual, tag-gated, uses Trusted Publishing and holds no secret | Static | P1 | FR-004-AC-3 |
| TC-037 | The test-and-record job records a failed run and still fails, and binds a passing one | E2E | P1 | FR-003-AC-6 |
| TC-038 | The built wheel and source distribution contain the licence text | Integration | P1 | FR-004-AC-5 |
| TC-039 | A passing run whose marker also names a test case id fails the record, naming it | E2E | P1 | FR-003-AC-7 |
| TC-040 | Every id a marker of this repository names is an obligation | Static | P1 | FR-003-AC-7 |

## Stakeholder Validation

| ID | Traces To | Validation | Status |
|----|----|----|----|
| StR-001-VC-1 | US-001; FR-001 | Demonstration — `test_tc011_passing_suite_binds_its_obligation` | ✅ |
| StR-001-VC-2 | FR-001 | Demonstration — `test_tc011_failing_suite_binds_nothing` | ✅ |
| StR-001-VC-3 | FR-001 | Demonstration — `test_tc009_xunit2_fails_loudly` | ✅ |
| StR-002-VC-1 | US-002; FR-002 | Demonstration — `test_tc024_quire_binds_the_two_spellings_only` | ✅ |
| StR-002-VC-2 | FR-002 | Demonstration — `test_tc020_import_works_with_pytest_unimportable` | ✅ |

## Unbacked Criteria

| Criterion | Reason |
|----|----|
| FR-003-AC-5 | Needs a repository generated from the Python template, which is not part of this repository |
| FR-004-AC-2 | Demonstration: a build and a clean virtualenv install, run by hand before a release |
| FR-004-AC-4 | The package is not published to PyPI yet |
| StR-001-VC-1 | Shown by the test named above; a marker may not name it (FR-003) |
| StR-001-VC-2 | Shown by the test named above; a marker may not name it (FR-003) |
| StR-001-VC-3 | Shown by the test named above; a marker may not name it (FR-003) |
| StR-002-VC-1 | Shown by the test named above; a marker may not name it (FR-003) |
| StR-002-VC-2 | Shown by the test named above; a marker may not name it (FR-003) |

## Verification Status

`test_tc024_quire_binds_the_two_spellings_only` runs against the
modules named by `IX_FILAMENT_MODULES_PATH`, else the installed set. Tests that
need `quire` or `quoin` skip where those are absent, as in this repository's CI,
so their rows rest on a local run. The extractor-side equality of the plugin's
symbols is cross-checked by quire-rs FR-051-AC-47 and FR-051-AC-48.
