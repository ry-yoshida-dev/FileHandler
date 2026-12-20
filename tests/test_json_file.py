"""Tests for JsonFile and JsonFields."""

from __future__ import annotations

from pathlib import Path

import pytest

from file_handler import JsonFields, JsonFile


class TestJsonFile:
    """One JSON object per file, read leniently."""

    def test_write_and_read_object(self, tmp_path: Path) -> None:
        json_file = JsonFile(tmp_path / "settings.json")

        json_file.write({"name": "車", "values": [1, 2]})

        assert json_file.read_object("settings") == {"name": "車", "values": [1, 2]}
        assert "車" in (tmp_path / "settings.json").read_text(encoding="utf-8")

    @pytest.mark.parametrize("content", [None, "not json", "[1, 2]"])
    def test_missing_or_unreadable_file_reads_as_absent(
        self, tmp_path: Path, content: str | None
    ) -> None:
        path = tmp_path / "settings.json"
        if content is not None:
            path.write_text(content, encoding="utf-8")

        assert JsonFile(path).read_object("settings") is None


class TestJsonFields:
    """Typed access names the field on a mismatch."""

    def test_reads_values_of_the_expected_type(self) -> None:
        document = JsonFields.object_of(
            JsonFields.parse('{"a": "x", "b": 2, "c": true, "d": [1, 2.5]}'), "doc"
        )

        assert JsonFields.string_of(document["a"], "a") == "x"
        assert JsonFields.integer_of(document["b"], "b") == 2
        assert JsonFields.number_of(document["b"], "b") == 2.0
        assert JsonFields.boolean_of(document["c"], "c") is True
        assert JsonFields.numbers_of(document["d"], "d", 2) == (1.0, 2.5)

    def test_booleans_are_not_numbers(self) -> None:
        with pytest.raises(TypeError, match="flag must be a number"):
            JsonFields.number_of(True, "flag")
        with pytest.raises(TypeError, match="flag must be an integer"):
            JsonFields.integer_of(False, "flag")

    def test_mismatch_names_the_field(self) -> None:
        with pytest.raises(TypeError, match="name must be a string"):
            JsonFields.string_of(1, "name")
        with pytest.raises(TypeError, match="items must be a JSON array"):
            JsonFields.list_of({}, "items")

    def test_wrong_count_of_numbers_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="box needs 4 numbers"):
            JsonFields.numbers_of([1, 2], "box", 4)
