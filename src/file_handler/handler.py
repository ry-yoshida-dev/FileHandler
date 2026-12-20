import json
import pickle
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from .atomic import AtomicFile
from .type import FileType

if TYPE_CHECKING:
    # h5py ships neither inline types nor a stub package.
    import h5py  # pyright: ignore[reportMissingTypeStubs]


class FileHandler:
    """
    Save and load Python objects with the format detected from the file extension.

    Every save replaces the file in one step through `AtomicFile`, so a failed write leaves the previous content
    intact. YAML needs the ``yaml`` extra and HDF5 the ``hdf5`` extra.
    """

    @staticmethod
    def save(obj: Any, path: str | Path) -> None:
        """
        Save an object, creating the directory of the file when missing.

        The format is determined from the file extension:
        - .json: JSON, UTF-8 with non-ASCII characters kept
        - .pkl: Pickle
        - .yml/.yaml: YAML
        - .h5/.hdf5: HDF5, one dataset per key of a dict, or a single ``data`` dataset otherwise

        Parameters
        ----------
        obj: Any
            The object to save: any object for Pickle, dicts and lists for JSON and YAML, a dict of arrays or an
            array for HDF5.
        path: str | Path
            The file to write.

        Raises
        ------
        ValueError
            If the file extension is not supported.
        ModuleNotFoundError
            If the extra the format needs is not installed.
        OSError
            If the directory or the file cannot be written.
        """
        type_ = FileType.from_path(str(path))
        with AtomicFile(Path(path)).replacing() as partial_path:
            FileHandler._write(obj, partial_path, type_)

    @staticmethod
    def load(path: str | Path) -> Any:
        """
        Load an object saved in the format of the file extension.

        Parameters
        ----------
        path: str | Path
            The file to read.

        Returns
        -------
        Any
            The loaded object. HDF5 files load as a dict of NumPy arrays, one per dataset, and are closed. Datasets in
            groups are keyed by their path, such as ``group/name``; attributes are not loaded.

        Raises
        ------
        ValueError
            If the file extension is not supported, or an HDF5 file holds an item that is neither a dataset nor a group,
            such as a broken link.
        FileNotFoundError
            If the file does not exist.
        ModuleNotFoundError
            If the extra the format needs is not installed.
        """
        type_ = FileType.from_path(str(path))
        if not Path(path).is_file():
            raise FileNotFoundError(f"File not found: {path}")

        match type_:
            case FileType.PICKLE:
                with open(path, mode="rb") as f:
                    return pickle.load(f)
            case FileType.JSON:
                with open(path, encoding="utf-8") as f:
                    return json.load(f)
            case FileType.YAML:
                import yaml

                with open(path, encoding="utf-8") as f:
                    return yaml.safe_load(f)
            case FileType.H5:
                import h5py  # pyright: ignore[reportMissingTypeStubs]

                with h5py.File(path, "r") as f:
                    return FileHandler._arrays_of(f)

    @staticmethod
    def _arrays_of(group: "h5py.Group", prefix: str = "") -> dict[str, object]:
        import h5py  # pyright: ignore[reportMissingTypeStubs]
        import numpy as np

        arrays: dict[str, object] = {}
        # Groups and datasets are untyped because h5py has no stubs.
        for key, item in group.items():  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
            item_path: str = f"{prefix}{key}"
            if isinstance(item, h5py.Dataset):
                arrays[item_path] = np.asarray(item[()])  # pyright: ignore[reportUnknownArgumentType]
            elif isinstance(item, h5py.Group):
                arrays |= FileHandler._arrays_of(item, f"{item_path}/")
            else:
                raise ValueError(f"{item_path} is neither a dataset nor a group.")
        return arrays

    @staticmethod
    def _write(obj: Any, path: Path, type_: FileType) -> None:
        match type_:
            case FileType.PICKLE:
                with open(path, mode="wb") as f:
                    pickle.dump(obj, f)
            case FileType.JSON:
                with open(path, mode="w", encoding="utf-8") as f:
                    json.dump(obj, f, ensure_ascii=False, allow_nan=False)
            case FileType.YAML:
                import yaml

                with open(path, mode="w", encoding="utf-8") as f:
                    yaml.safe_dump(obj, f, allow_unicode=True)
            case FileType.H5:
                import h5py  # pyright: ignore[reportMissingTypeStubs]
                import numpy as np

                with h5py.File(path, "w") as f:
                    # create_dataset is untyped because h5py has no stubs.
                    if isinstance(obj, dict):
                        datasets = cast("dict[str, object]", obj)
                        for key, value in datasets.items():
                            f.create_dataset(key, data=np.array(value))  # pyright: ignore[reportUnknownMemberType]
                    else:
                        f.create_dataset("data", data=np.array(obj))  # pyright: ignore[reportUnknownMemberType]
