import pytest
from pathlib import Path

from app.tools.stack_trace import parse_stack_trace

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> str:
    return (FIXTURES / name).read_text()


def test_zero_division():
    trace = parse_stack_trace(load("zero_division.txt"))
    assert trace.error_type == "ZeroDivisionError"
    assert trace.message == "division by zero"
    assert len(trace.frames) == 3

    first = trace.frames[0]
    assert first.function == "<module>"
    assert first.code == "handler()"  # catches the caret trap

    last = trace.frames[-1]
    assert last.function == "compute"
    assert last.line == 2
    assert last.code == "return a / b"


def test_key_error():
    trace = parse_stack_trace(load("key_error.txt"))
    assert trace.error_type == "KeyError"
    assert trace.message == "'name'"
    assert len(trace.frames) == 4
    last = trace.frames[-1]
    assert last.function == "get_user"
    assert last.line == 2
    assert last.code == 'return data["user"]["name"]'


def test_chained_uses_last_traceback():
    trace = parse_stack_trace(load("chained.txt"))
    assert trace.error_type == "RuntimeError"
    assert len(trace.frames) == 2
    assert all(frame.line != 3 for frame in trace.frames)

    last = trace.frames[-1]
    assert last.function == "parse"
    assert last.line == 5


def test_garbage_raises():
    with pytest.raises(ValueError):
        parse_stack_trace("hello world")
