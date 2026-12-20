"""Tests for FileName."""

from __future__ import annotations

import pytest

from file_handler import FileName


class TestFileName:
    """Names stay usable on every operating system."""

    @pytest.mark.parametrize("name", ["cat", "車", "a b"])
    def test_plain_names(self, name: str) -> None:
        assert FileName.is_plain(name)

    @pytest.mark.parametrize("name", ["", " ", ".hidden", "a/b", "a?b", "tab\there"])
    def test_names_that_are_not_plain(self, name: str) -> None:
        assert not FileName.is_plain(name)

    @pytest.mark.parametrize(
        ("text", "expected"),
        [("cat", "cat"), ("a/b?", "a_b_"), ("..", "_"), (" .name. ", "name")],
    )
    def test_cleaned(self, text: str, expected: str) -> None:
        assert FileName.cleaned(text) == expected
        assert FileName.is_plain(FileName.cleaned(text))

    def test_shortened_cuts_between_characters(self) -> None:
        shortened = FileName.shortened("長" * 100)

        assert len(shortened.encode()) <= FileName.MAXIMUM_BYTE_COUNT
        assert shortened == "長" * len(shortened)
