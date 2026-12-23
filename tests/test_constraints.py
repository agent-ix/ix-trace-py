"""Tests of the design constraints of FR-001 and FR-002."""

import ast
import pathlib
import xml.etree.ElementTree as ET

import pytest

import ix_trace_py
from tests.helpers import cases, run_suite, trace_of

PACKAGE = pathlib.Path(ix_trace_py.__file__).parent

# Records every write-open, rename and removal of the result file, with the file
# that asked for it, until the interpreter exits.
AUDIT = """
import os
import sys

log = os.open("writes.log", os.O_WRONLY | os.O_CREAT | os.O_APPEND)


def hook(event, args):
    if event == "open":
        path, mode = args[0], args[1]
        if not (isinstance(mode, str) and set(mode) & set("wax+")):
            return
        paths = [path]
    elif event in ("os.rename", "os.remove", "os.truncate"):
        paths = list(args[:2])
    else:
        return
    if any(os.path.basename(str(p)) == "out.xml" for p in paths):
        caller = sys._getframe(1).f_code.co_filename
        os.write(log, f"{event} {os.path.basename(caller)}\\n".encode())


sys.addaudithook(hook)
"""

MARKED = """
import pytest

@pytest.mark.trace("A-1")
def test_marked():
    pass
"""

IMPLEMENTS_FLAG = """
import pytest

@pytest.mark.trace("A-1", implements=True)
def test_flagged():
    pass
"""


@pytest.mark.trace("FR-001-CON-1", "TC-027")
def test_tc027_the_result_file_is_written_once_by_pytest(pytester, monkeypatch):
    monkeypatch.setenv("QUIRE_TRACE_EMIT", "1")
    pytester.makeconftest(AUDIT)
    pytester.makepyfile(test_sample=MARKED)
    result = pytester.runpytest_subprocess(
        "--junit-xml=out.xml", "-o", "junit_family=xunit1", "-p", "no:cacheprovider"
    )
    result.assert_outcomes(passed=1)
    (case,) = cases(ET.parse(pytester.path / "out.xml").getroot())
    assert trace_of(case) == "A-1"
    writes = (pytester.path / "writes.log").read_text().splitlines()
    assert writes == ["open junitxml.py"]


@pytest.mark.trace("FR-002-CON-1", "TC-028")
def test_tc028_implements_is_not_a_flag_of_trace(pytester, monkeypatch):
    result, root = run_suite(pytester, monkeypatch, IMPLEMENTS_FLAG)
    assert result.ret != 0
    result.stderr.fnmatch_lines(["*test_flagged*keyword*implements*"])
    assert cases(root) == []


@pytest.mark.trace("FR-002-CON-2", "TC-029")
def test_tc029_the_package_reads_and_parses_no_source():
    allowed = {"collections", "os", "re", "typing", "pytest", "_pytest"}
    readers = {"open", "exec", "eval", "compile", "__import__"}
    modules = sorted(PACKAGE.rglob("*.py"))
    assert modules
    for module in modules:
        for node in ast.walk(ast.parse(module.read_text())):
            if isinstance(node, ast.Import):
                assert {a.name.split(".")[0] for a in node.names} <= allowed, module
            elif isinstance(node, ast.ImportFrom):
                assert node.module.split(".")[0] in allowed, module
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in readers, module


@pytest.mark.trace("FR-002-CON-3", "TC-030")
def test_tc030_the_package_exports_no_trace():
    with pytest.raises(ImportError):
        from ix_trace_py import trace  # noqa: F401
