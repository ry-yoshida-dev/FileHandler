"""Tests for AtomicFile."""

from __future__ import annotations

import stat
import sys
from pathlib import Path

import pytest

from file_handler import AtomicFile


class TestAtomicFile:
    """Files are replaced in one step."""

    def test_write_text_creates_directory_and_file(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "nested" / "note.txt"

        AtomicFile(path).write_text("車")

        assert path.read_text(encoding="utf-8") == "車"
        assert list(path.parent.iterdir()) == [path]

    def test_failed_block_keeps_previous_content(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "note.txt"
        AtomicFile(path).write_text("old")

        with pytest.raises(RuntimeError), AtomicFile(path).replacing() as partial_path:
            partial_path.write_text("new", encoding="utf-8")
            raise RuntimeError("stopped")

        assert path.read_text(encoding="utf-8") == "old"
        assert list(tmp_path.iterdir()) == [path]

    def test_staged_file_is_removed_unless_moved(self, tmp_path: Path) -> None:
        atomic: AtomicFile = AtomicFile(tmp_path / "note.txt")
        moved_path: Path = tmp_path / "moved.txt"

        with atomic.staged() as partial_path:
            partial_path.write_text("draft", encoding="utf-8")
            assert partial_path.parent == tmp_path
        assert list(tmp_path.iterdir()) == []

        with atomic.staged() as partial_path:
            partial_path.write_text("kept", encoding="utf-8")
            partial_path.replace(moved_path)
        assert list(tmp_path.iterdir()) == [moved_path]

    def test_simultaneous_writes_do_not_interfere(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "note.txt"

        with AtomicFile(path).replacing() as outer_path:
            outer_path.write_text("outer", encoding="utf-8")
            AtomicFile(path).write_text("inner")
            assert path.read_text(encoding="utf-8") == "inner"

        assert path.read_text(encoding="utf-8") == "outer"
        assert list(tmp_path.iterdir()) == [path]

    @pytest.mark.skipif(
        sys.platform == "win32", reason="Windows has no permission bits"
    )
    def test_permissions_are_kept(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "secret.txt"
        path.write_text("old", encoding="utf-8")
        path.chmod(0o600)

        with AtomicFile(path).replacing() as partial_path:
            assert stat.S_IMODE(partial_path.stat().st_mode) == 0o600
            partial_path.write_text("new", encoding="utf-8")

        assert path.read_text(encoding="utf-8") == "new"
        assert stat.S_IMODE(path.stat().st_mode) == 0o600

    def test_new_file_has_default_permissions(self, tmp_path: Path) -> None:
        ordinary_path: Path = tmp_path / "ordinary.txt"
        ordinary_path.write_text("", encoding="utf-8")
        path: Path = tmp_path / "note.txt"

        AtomicFile(path).write_text("new")

        assert path.stat().st_mode == ordinary_path.stat().st_mode

    def test_symbolic_link_is_followed(self, tmp_path: Path) -> None:
        target_path: Path = tmp_path / "data" / "note.txt"
        target_path.parent.mkdir()
        target_path.write_text("old", encoding="utf-8")
        link_path: Path = tmp_path / "link.txt"
        link_path.symlink_to(target_path)

        AtomicFile(link_path).write_text("new")

        assert link_path.is_symlink()
        assert target_path.read_text(encoding="utf-8") == "new"
        assert list(target_path.parent.iterdir()) == [target_path]
