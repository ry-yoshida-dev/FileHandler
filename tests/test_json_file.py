"""Tests for JsonFile and JsonFieldReader."""

from __future__ import annotations

from pathlib import Path

import pytest

from file_handler import JsonFieldReader, JsonFile, JsonObject


class TestJsonFile:
    """One JSON object per file."""

    def test_write_and_read_object(self, tmp_path: Path) -> None:
        json_file: JsonFile = JsonFile(tmp_path / "settings.json")

        json_file.write({"name": "車", "values": [1, 2]})

        assert json_file.read_object("settings") == {"name": "車", "values": [1, 2]}
        assert "車" in (tmp_path / "settings.json").read_text(encoding="utf-8")

    def test_missing_file_reads_as_absent(self, tmp_path: Path) -> None:
        assert JsonFile(tmp_path / "settings.json").read_object("settings") is None

    @pytest.mark.parametrize(
        ("content", "error"),
        [
            (b"not json", ValueError),
            (b"\xff", ValueError),
            (b'{"a": ' + b"1" * 5000 + b"}", ValueError),
            (b"[1, 2]", TypeError),
        ],
    )
    def test_damaged_file_is_not_absent(
        self, tmp_path: Path, content: bytes, error: type[Exception]
    ) -> None:
        path: Path = tmp_path / "settings.json"
        path.write_bytes(content)

        with pytest.raises(error):
            JsonFile(path).read_object("settings")

    def test_byte_order_mark_is_ignored(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "settings.json"
        path.write_text('{"a": 1}', encoding="utf-8-sig")

        assert JsonFile(str(path)).read_object("settings") == {"a": 1}

    def test_number_json_cannot_express_keeps_previous_content(
        self, tmp_path: Path
    ) -> None:
        json_file: JsonFile = JsonFile(tmp_path / "settings.json")
        json_file.write({"a": 1})

        with pytest.raises(ValueError, match="JSON compliant"):
            json_file.write({"a": float("nan")})

        assert json_file.read_object("settings") == {"a": 1}


class TestJsonFieldReader:
    """Typed access names the field on a mismatch."""

    def test_reads_values_of_the_expected_type(self) -> None:
        document: JsonObject = JsonFieldReader.object_of(
            JsonFieldReader.parse('{"a": "x", "b": 2, "c": true, "d": [1, 2.5]}'), "doc"
        )

        assert JsonFieldReader.string_of(document["a"], "a") == "x"
        assert JsonFieldReader.integer_of(document["b"], "b") == 2
        assert JsonFieldReader.number_of(document["b"], "b") == 2.0
        assert JsonFieldReader.boolean_of(document["c"], "c") is True
        assert JsonFieldReader.numbers_of(document["d"], "d", 2) == (1.0, 2.5)

    def test_booleans_are_not_numbers(self) -> None:
        with pytest.raises(TypeError, match="flag must be a number"):
            JsonFieldReader.number_of(True, "flag")
        with pytest.raises(TypeError, match="flag must be an integer"):
            JsonFieldReader.integer_of(False, "flag")

    def test_mismatch_names_the_field(self) -> None:
        with pytest.raises(TypeError, match="name must be a string"):
            JsonFieldReader.string_of(1, "name")
        with pytest.raises(TypeError, match="items must be a JSON array"):
            JsonFieldReader.list_of({}, "items")

    def test_wrong_count_of_numbers_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="box needs 4 numbers"):
            JsonFieldReader.numbers_of([1, 2], "box", 4)

    @pytest.mark.parametrize("number", [float("nan"), float("-inf"), 10**400])
    def test_numbers_outside_float_range_are_rejected(self, number: float) -> None:
        with pytest.raises(ValueError, match="size must be a finite number"):
            JsonFieldReader.number_of(number, "size")
