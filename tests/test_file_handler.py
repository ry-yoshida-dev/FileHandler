"""Tests for file_handler."""

from __future__ import annotations

import sys
from pathlib import Path

import h5py  # pyright: ignore[reportMissingTypeStubs]
import numpy as np
import pytest

from file_handler import FileHandler, FileType


class TestFileType:
    """Extension-to-format mapping."""

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("data.json", FileType.JSON),
            ("data.pkl", FileType.PICKLE),
            ("data.yml", FileType.YAML),
            ("data.yaml", FileType.YAML),
            ("data.h5", FileType.H5),
            ("data.hdf5", FileType.H5),
        ],
    )
    def test_from_path_recognizes_supported_extensions(
        self,
        path: str,
        expected: FileType,
    ) -> None:
        assert FileType.from_path(path) == expected

    def test_from_path_rejects_unsupported_extension(self) -> None:
        with pytest.raises(ValueError, match="Unsupported file extension"):
            FileType.from_path("data.txt")


class TestFileHandler:
    """Save and load round-trips."""

    @pytest.mark.parametrize(
        "extension",
        ["json", "pkl", "yaml"],
    )
    def test_save_and_load_round_trip(
        self,
        tmp_path: Path,
        extension: str,
    ) -> None:
        data: object = {"name": "demo", "values": [1, 2, 3]}
        path: Path = tmp_path / f"sample.{extension}"

        FileHandler.save(data, str(path))
        loaded: object = FileHandler.load(str(path))

        assert loaded == data

    def test_save_creates_parent_directory(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "nested" / "dir" / "sample.json"
        data: object = {"ok": True}

        FileHandler.save(data, str(path))

        assert path.is_file()
        assert FileHandler.load(str(path)) == data

    def test_load_raises_when_file_missing(self, tmp_path: Path) -> None:
        missing: Path = tmp_path / "missing.json"

        with pytest.raises(FileNotFoundError, match="File not found"):
            FileHandler.load(str(missing))

    def test_save_and_load_h5_dict(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "arrays.h5"
        data: object = {"a": [1, 2], "b": [3.0, 4.0]}

        FileHandler.save(data, path)
        loaded: dict[str, object] = FileHandler.load(path)

        assert set(loaded) == {"a", "b"}
        assert np.array_equal(np.asarray(loaded["a"]), np.array([1, 2]))
        assert np.array_equal(np.asarray(loaded["b"]), np.array([3.0, 4.0]))

    def test_save_and_load_h5_array(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "vector.h5"
        data: object = [10, 20, 30]

        FileHandler.save(data, path)

        assert np.array_equal(FileHandler.load(path)["data"], np.array(data))

    def test_h5_datasets_in_groups_are_loaded(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "groups.h5"

        FileHandler.save({"outer/inner/x": [1], "y": [2]}, path)
        loaded: dict[str, object] = FileHandler.load(path)

        assert set(loaded) == {"outer/inner/x", "y"}
        assert np.array_equal(np.asarray(loaded["outer/inner/x"]), np.array([1]))

    def test_h5_broken_link_is_rejected(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "broken.h5"
        with h5py.File(path, "w") as file:
            file["link"] = h5py.SoftLink("/missing")

        with pytest.raises(ValueError, match="link is neither"):
            FileHandler.load(path)

    def test_json_keeps_non_ascii_text(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "sample.json"

        FileHandler.save({"name": "車"}, path)

        assert "車" in path.read_text(encoding="utf-8")
        assert FileHandler.load(path) == {"name": "車"}

    def test_failed_save_keeps_previous_content(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "sample.json"
        FileHandler.save({"version": 1}, path)

        with pytest.raises(TypeError):
            FileHandler.save({"version": object()}, path)

        assert FileHandler.load(path) == {"version": 1}
        assert list(tmp_path.iterdir()) == [path]

    @pytest.mark.parametrize("number", [float("nan"), float("inf")])
    def test_json_rejects_numbers_it_cannot_express(
        self, tmp_path: Path, number: float
    ) -> None:
        with pytest.raises(ValueError, match="JSON compliant"):
            FileHandler.save({"a": number}, tmp_path / "sample.json")

    def test_h5_text_round_trip(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "text.h5"

        FileHandler.save({"one": "車", "many": ["a", "車"]}, path)
        loaded: dict[str, object] = FileHandler.load(path)
        FileHandler.save(loaded, path)
        reloaded: dict[str, object] = FileHandler.load(path)

        for arrays in (loaded, reloaded):
            assert np.asarray(arrays["one"]).item() == "車"
            assert np.asarray(arrays["many"]).tolist() == ["a", "車"]

    def test_h5_bytes_stay_bytes(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "bytes.h5"

        FileHandler.save({"raw": [b"\xff", b"a"]}, path)

        assert FileHandler.load(path)["raw"].tolist() == [b"\xff", b"a"]

    def test_h5_nested_dict_is_saved_as_groups(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "nested.h5"

        FileHandler.save({"outer": {"inner": {"x": [1, 2]}}}, path)
        loaded: dict[str, object] = FileHandler.load(path)

        assert set(loaded) == {"outer/inner/x"}
        assert np.asarray(loaded["outer/inner/x"]).tolist() == [1, 2]

    def test_h5_value_without_equivalent_is_named(self, tmp_path: Path) -> None:
        with pytest.raises(TypeError, match="'empty' cannot be stored in HDF5"):
            FileHandler.save({"empty": None}, tmp_path / "none.h5")

    def test_h5_group_containing_itself_is_rejected(self, tmp_path: Path) -> None:
        path: Path = tmp_path / "cycle.h5"
        with h5py.File(path, "w") as file:
            group = file.create_group("group")  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
            group["itself"] = group

        with pytest.raises(ValueError, match="group/itself is a group containing"):
            FileHandler.load(path)

    @pytest.mark.parametrize(
        ("module", "extension"), [("yaml", "yaml"), ("h5py", "h5")]
    )
    def test_missing_extra_keeps_previous_content(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        module: str,
        extension: str,
    ) -> None:
        path: Path = tmp_path / f"sample.{extension}"
        path.write_text("old", encoding="utf-8")
        monkeypatch.delitem(sys.modules, "file_handler.hdf5", raising=False)
        monkeypatch.setitem(sys.modules, module, None)

        with pytest.raises(ModuleNotFoundError):
            FileHandler.save({"a": [1]}, path)
        with pytest.raises(ModuleNotFoundError):
            FileHandler.load(path)

        assert path.read_text(encoding="utf-8") == "old"
