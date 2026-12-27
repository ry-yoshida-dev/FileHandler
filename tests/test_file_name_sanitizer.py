"""Tests for FileNameSanitizer."""

from __future__ import annotations

import pytest

from file_handler import FileNameSanitizer


class TestFileNameSanitizer:
    """Names stay usable on every operating system."""

    @pytest.mark.parametrize(
        "name", ["cat", "車", "a b", "車　両", "👨\u200d👩", "console", "COM10"]
    )
    def test_plain_names(self, name: str) -> None:
        assert FileNameSanitizer.is_plain(name)

    @pytest.mark.parametrize(
        "name",
        [
            "",
            " ",
            "\u3000",
            "\u200d",
            ".hidden",
            "a.",
            "a ",
            "a/b",
            "a?b",
            "tab\there",
            "a\x85b",
            "a\u202eb",
            "\ud800",
            "CON",
            "nul",
            "NUL.txt",
            "com1",
            "x" * 201,
        ],
    )
    def test_names_that_are_not_plain(self, name: str) -> None:
        assert not FileNameSanitizer.is_plain(name)

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("cat", "cat"),
            ("a/b?", "a_b_"),
            ("..", "_"),
            (" .name. ", "name"),
            ("車　両", "車　両"),
            ("\u3000", "_"),
            ("\ud800", "_"),
            ("nul", "_nul"),
            ("NUL.txt", "_NUL.txt"),
            ("CON" + " " * 300 + "x", "_CON"),
            ("NUL." + "x" * 300, "_NUL." + "x" * 195),
        ],
    )
    def test_cleaned(self, text: str, expected: str) -> None:
        assert FileNameSanitizer.cleaned(text) == expected
        assert FileNameSanitizer.is_plain(FileNameSanitizer.cleaned(text))

    def test_shortened_cuts_between_characters(self) -> None:
        shortened: str = FileNameSanitizer.shortened("長" * 100)

        assert len(shortened.encode()) <= FileNameSanitizer.MAXIMUM_BYTE_COUNT
        assert shortened == "長" * len(shortened)
