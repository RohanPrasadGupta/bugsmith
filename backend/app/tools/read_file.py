import fnmatch
from pathlib import Path
import re


MAX_BYTES = 1_000_000
MAX_LINES = 500
BINARY_SNIFF_BYTES = 8192

DENY_DIRS = {".git"}
DENY_NAME_PATTERNS = (
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "id_rsa*",
    "id_ed25519*",
    "id_ecdsa*",
)
_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def _is_protected(relative: Path) -> bool:
    for part in relative.parts:
        lowered = part.lower()
        if lowered in DENY_DIRS:
            return True
        if any(fnmatch.fnmatchcase(lowered, p) for p in DENY_NAME_PATTERNS):
            return True
    return False


def read_repo_file(
    repo_root,
    relative_path,
    start_line=1,
    end_line=None,
    *,
    max_bytes: int = MAX_BYTES,
    max_lines: int = MAX_LINES,
) -> str:
    """REad a text file inside repo_root, returning numbered lines"""
    rel = str(relative_path)

    if not rel.strip():
        raise ValueError("path is empty")

    if "\x00" in rel:
        raise ValueError("path contains null byte")

    if rel.startswith(("/", "\\")) or _DRIVE_RE.match(rel):
        raise ValueError(f"absolute path are not allowed: {rel}")

    if start_line < 1:
        raise ValueError(f"start_line must be at least 1: {start_line}")

    if end_line is not None and end_line < start_line:
        raise ValueError("end line must be greater than start line")

    root = Path(repo_root).resolve()
    target = (root / rel).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"path escapes the repository root : {rel}")

    if _is_protected(Path(rel)) or _is_protected(target.relative_to(root)):
        raise ValueError(f"access denied: {rel} is a protected file")

    if not target.exists():
        raise FileNotFoundError(f"file not found: {rel}")
    if not target.is_file():
        raise ValueError(f"not a regular file: {rel}")

    size = target.stat().st_size
    if size > max_bytes:
        raise ValueError(f"file is too large: {rel} ({size} bytes > {max_bytes} bytes)")

    data = target.read_bytes()
    if b"\x00" in data[:BINARY_SNIFF_BYTES]:
        raise ValueError(f"binary files are not supported: {rel}")

    lines = data.decode("utf-8", errors="replace").splitlines()
    total = len(lines)
    if total == 0:
        return ""

    if start_line > total:
        raise ValueError(
            f"start_line is greater than the number of lines in the file: {rel} (start_line: {start_line}, total: {total})"
        )

    last = min(end_line if end_line is not None else total, total)
    capped_last = min(last, start_line + max_lines - 1)

    out = [f"{n}: {lines[n - 1]}" for n in range(start_line, capped_last + 1)]
    if capped_last < last:
        out.append(
            f"[truncated: output capped at {max_lines} lines; file has {total} lines]"
        )

    return "\n".join(out)
