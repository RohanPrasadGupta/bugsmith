import sys

import pytest

from app.tools.read_file import read_repo_file


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    return root


def write(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def test_reads_normal_file(repo):
    write(repo, "src/app.py", "a\nb\nc\n")
    assert read_repo_file(repo, "src/app.py") == "1: a\n2: b\n3: c"


def test_line_window(repo):
    write(repo, "notes.txt", "\n".join(f"line{i}" for i in range(1, 11)))
    result = read_repo_file(repo, "notes.txt", start_line=3, end_line=5)
    assert result == "3: line3\n4: line4\n5: line5"


def test_parent_traversal_blocked(repo, tmp_path):
    (tmp_path / "secret.txt").write_text("top secret")
    with pytest.raises(ValueError, match="escapes"):
        read_repo_file(repo, "../secret.txt")


@pytest.mark.parametrize(
    "path",
    ["/etc/passwd", "C:\\Windows\\win.ini", "C:/Windows/win.ini", "\\\\server\\share"],
)
def test_absolute_path_blocked(repo, path):
    with pytest.raises(ValueError, match="absolute"):
        read_repo_file(repo, path)


@pytest.mark.skipif(
    sys.platform == "win32", reason="symlinks need privileges on Windows"
)
def test_symlink_escape_blocked(repo, tmp_path):
    outside = tmp_path / "secret.txt"
    outside.write_text("top secret")
    (repo / "link.txt").symlink_to(outside)
    with pytest.raises(ValueError, match="escapes"):
        read_repo_file(repo, "link.txt")


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        ".env.local",
        "config/.env.production",
        ".git/config",
        "keys/server.pem",
        "id_rsa",
        "ssh/id_rsa.pub",
    ],
)
def test_protected_files_blocked(repo, path):
    write(repo, path, "secret")
    with pytest.raises(ValueError, match="protected"):
        read_repo_file(repo, path)


def test_deny_list_applies_after_resolving(repo):
    write(repo, ".env", "SECRET=1")
    (repo / "src").mkdir()
    with pytest.raises(ValueError, match="protected"):
        read_repo_file(repo, "src/../.env")


def test_missing_file(repo):
    with pytest.raises(FileNotFoundError, match="not found"):
        read_repo_file(repo, "src/nope.py")


def test_binary_file_rejected(repo):
    (repo / "image.bin").write_bytes(b"\x00\x01\x02binary")
    with pytest.raises(ValueError, match="binary"):
        read_repo_file(repo, "image.bin")


def test_oversize_file_rejected(repo):
    write(repo, "big.txt", "x" * 200)
    with pytest.raises(ValueError, match="too large"):
        read_repo_file(repo, "big.txt", max_bytes=100)


def test_line_cap_truncates_with_marker(repo):
    write(repo, "long.txt", "\n".join(f"line{i}" for i in range(1, 11)))
    lines = read_repo_file(repo, "long.txt", max_lines=3).splitlines()
    assert lines[:3] == ["1: line1", "2: line2", "3: line3"]
    assert "truncated" in lines[3]
