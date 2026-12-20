from pathlib import Path
from typing import cast

# h5py ships neither inline types nor a stub package, so groups and datasets are untyped.
import h5py  # pyright: ignore[reportMissingTypeStubs]
import numpy as np


class Hdf5File:
    """
    HDF5 file holding named arrays, possibly in nested groups.

    Importing this module needs the ``hdf5`` extra.
    """

    def __init__(self, path: str | Path) -> None:
        """
        Name the file; it is not opened yet.

        Parameters
        ----------
        path : str | Path
            Location of the file.
        """
        self._path: Path = Path(path)

    def write(self, content: object) -> None:
        """
        Write arrays, overwriting the file.

        Parameters
        ----------
        content : object
            Dict of arrays, where a nested dict becomes a group, or one array stored as ``data``.

        Raises
        ------
        TypeError
            If a key is not a string or a value has no HDF5 equivalent.
        ValueError
            If a value is a list of rows with different lengths.
        """
        with h5py.File(self._path, "w") as file:
            if isinstance(content, dict):
                self._write_group(file, cast("dict[str, object]", content))
            else:
                self._write_dataset(file, "data", content)

    def read(self) -> dict[str, object]:
        """
        Read every dataset into memory.

        Returns
        -------
        dict[str, object]
            NumPy arrays keyed by the path of their dataset, such as ``group/name``.

        Raises
        ------
        ValueError
            If an item is neither a dataset nor a group, such as a broken link, or a group contains itself.
        """
        with h5py.File(self._path, "r") as file:
            return self._arrays_of(file, "", (file,))

    @classmethod
    def _write_group(cls, group: h5py.Group, content: dict[str, object]) -> None:
        for key, value in content.items():
            if isinstance(value, dict):
                cls._write_group(
                    group.require_group(key),  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]
                    cast("dict[str, object]", value),
                )
            else:
                cls._write_dataset(group, key, value)

    @staticmethod
    def _write_dataset(group: h5py.Group, key: str, value: object) -> None:
        array = np.array(value)
        is_text: bool = array.dtype.kind == "U" or (
            array.dtype.kind == "O"
            and all(isinstance(item, str) for item in array.flat)
        )
        if is_text:
            text_type = cast("np.dtype[np.object_]", h5py.string_dtype())  # pyright: ignore[reportUnknownMemberType]
            array = array.astype(text_type)
        try:
            group.create_dataset(key, data=array)  # pyright: ignore[reportUnknownMemberType]
        except TypeError as error:
            raise TypeError(f"{key!r} cannot be stored in HDF5: {error}") from error

    @classmethod
    def _arrays_of(
        cls, group: h5py.Group, prefix: str, ancestors: tuple[h5py.Group, ...]
    ) -> dict[str, object]:
        arrays: dict[str, object] = {}
        for key, item in group.items():  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
            item_path: str = f"{prefix}{key}"
            if isinstance(item, h5py.Dataset):
                arrays[item_path] = cls._array_of(item)
            elif isinstance(item, h5py.Group):
                if item in ancestors:
                    raise ValueError(f"{item_path} is a group containing itself.")
                arrays |= cls._arrays_of(item, f"{item_path}/", (*ancestors, item))
            else:
                raise ValueError(f"{item_path} is neither a dataset nor a group.")
        return arrays

    @staticmethod
    def _array_of(dataset: h5py.Dataset) -> object:
        text = h5py.check_string_dtype(dataset.dtype)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType, reportUnknownArgumentType]
        # Fixed-length and ASCII strings stay bytes, as they may hold any encoding.
        if text is not None and text.length is None and text.encoding == "utf-8":  # pyright: ignore[reportUnknownMemberType]
            texts = cast(object, dataset.asstr()[()])  # pyright: ignore[reportUnknownMemberType]
            return np.asarray(texts, dtype=np.object_)
        values = cast(object, dataset[()])
        return np.asarray(values)
