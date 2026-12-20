import json
import pickle
from pathlib import Path
from typing import Any

from .atomic import AtomicFile
from .type import FileType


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
        - .h5/.hdf5: HDF5, one dataset per key of a dict, one group per nested dict, or a single ``data`` dataset otherwise

        Parameters
        ----------
        obj: Any
            The object to save: any object for Pickle, dicts and lists for JSON and YAML, a dict of arrays or
            an array for HDF5, where texts count as arrays.
        path: str | Path
            The file to write.

        Raises
        ------
        ValueError
            If the file extension is not supported, or a number for JSON is NaN or infinite.
        TypeError
            If the format cannot express the object.
        ModuleNotFoundError
            If the extra the format needs is not installed.
        OSError
            If the directory or the file cannot be written.
        """
        type_: FileType = FileType.from_path(path)
        with AtomicFile(Path(path)).replacing() as partial_path:
            FileHandler._write(obj, partial_path, type_)

    @staticmethod
    def load(path: str | Path) -> Any:
        """
        Load an object saved in the format of the file extension.

        Loading a Pickle file can run any code, so load ``.pkl`` files only from trusted sources.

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
            such as a broken link, or a group containing itself.
        FileNotFoundError
            If the file does not exist.
        ModuleNotFoundError
            If the extra the format needs is not installed.
        """
        type_: FileType = FileType.from_path(path)
        if not Path(path).is_file():
            raise FileNotFoundError(f"File not found: {path}")

        match type_:
            case FileType.PICKLE:
                with open(path, mode="rb") as file:
                    return pickle.load(file)
            case FileType.JSON:
                with open(path, encoding="utf-8") as file:
                    return json.load(file)
            case FileType.YAML:
                import yaml

                with open(path, encoding="utf-8") as file:
                    return yaml.safe_load(file)
            case FileType.H5:
                from .hdf5 import Hdf5File

                return Hdf5File(path).read()

    @staticmethod
    def _write(obj: Any, path: Path, type_: FileType) -> None:
        match type_:
            case FileType.PICKLE:
                with open(path, mode="wb") as file:
                    pickle.dump(obj, file)
            case FileType.JSON:
                with open(path, mode="w", encoding="utf-8") as file:
                    json.dump(obj, file, ensure_ascii=False, allow_nan=False)
            case FileType.YAML:
                import yaml

                with open(path, mode="w", encoding="utf-8") as file:
                    yaml.safe_dump(obj, file, allow_unicode=True)
            case FileType.H5:
                from .hdf5 import Hdf5File

                Hdf5File(path).write(obj)
