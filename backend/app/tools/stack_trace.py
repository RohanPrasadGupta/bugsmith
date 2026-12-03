import re

from app.schemas.trace import ParsedTrace, StackFrame

TRACEBACK_HEADER = "Traceback (most recent call last):"
FRAME_RE = re.compile(
    r'^File "(?P<file>.+)", line (?P<line>\d+), in (?P<function>.+)$'
)


def _is_caret_line(line: str) -> bool:
    return set(line.strip()) <= {"~", "^"}


def parse_stack_trace(text: str) -> ParsedTrace:
    start = text.rfind(TRACEBACK_HEADER)
    if start == -1:
        raise ValueError("no traceback found")

    lines = text[start:].splitlines()

    # The error line is the last non-empty line.
    error_idx = max(i for i, line in enumerate(lines) if line.strip())
    if error_idx == 0:
        raise ValueError("no error line found")

    frames: list[StackFrame] = []
    i = 1
    while i < error_idx:
        match = FRAME_RE.match(lines[i].strip())
        if not match:
            i += 1
            continue

        code = None
        if i + 1 < error_idx:
            candidate = lines[i + 1].strip()
            if (
                candidate
                and not FRAME_RE.match(candidate)
                and not _is_caret_line(candidate)
            ):
                code = candidate

        frames.append(
            StackFrame(
                file=match["file"],
                line=int(match["line"]),
                function=match["function"],
                code=code,
            )
        )
        i += 1

    error_type, _, message = lines[error_idx].strip().partition(": ")
    return ParsedTrace(error_type=error_type, message=message, frames=frames)