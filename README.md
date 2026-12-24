# ix-trace-py

A pytest plugin that emits requirement trace ids into JUnit results, so a
requirement can be traced to the tests that verify it.

Emission is enabled by setting `QUIRE_TRACE_EMIT=1`.

Status: private, pre-release. The package is not published anywhere.

## Use in a repository

Declare `ix-trace-py` as a dependency: a development dependency, or a runtime
dependency if production code imports `implements`.

State the JUnit family once. pytest's default, `xunit2`, drops the `file`
attribute, so an enabled run fails under it.

```toml
[tool.pytest.ini_options]
junit_family = "xunit1"
```

Mark tests with the acceptance criterion and constraint ids they assert. A marker
may also name a test case or validation criterion that `spec/` declares; that backs
its row in `quire coverage` and binds nothing in Quoin. `quoin evidence record`
exits 1 on an id that `spec/` does not declare.

```python
@pytest.mark.trace("FR-001-AC-1")
def test_lookup_returns_first_heading(): ...
```

Run the suite from the repository root and record the result. The suite is
declared in `spec/evidence/suites.md`.

```bash
QUIRE_TRACE_EMIT=1 pytest --junit-xml=junit.xml
quoin evidence record --suite SUITE-001 --tool "pytest <version>" \
  --adapter junit --results junit.xml
```

Record failed runs too. In a GitHub Actions job, put
`if: ${{ !cancelled() }}` on the record step; the job still ends as failed. In
this repository `make test-evidence` does both.

## Specification

- Emitter contract: quoin FR-120.
- This package: quire-rs FR-079.

## Development

Requires Python 3.13 and Poetry 2.x.

```bash
make install
make test
make lint
```

Tests enforce 100% coverage.

## Contributing

See `CONTRIBUTING.md`, `CLA.md` and `CONTENT_RIGHTS.md`.

## Licence

AGPL-3.0-or-later. See `LICENSE`.
