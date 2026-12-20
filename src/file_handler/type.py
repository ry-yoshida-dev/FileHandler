from __future__ import annotations

from enum import Enum
from pathlib import Path


class FileType(Enum):
    """
    File formats that FileHandler can save and load.
    """

    PICKLE = "pickle"
    JSON = "json"
    YAML = "yaml"
    H5 = "h5"

    @classmethod
    def from_path(cls, path: str | Path) -> FileType:
        """
        Determine the file format from the extension of a path.

        Parameters
        ----------
        path: str | Path
            The file path whose extension is inspected, case-insensitively.

        Returns
        -------
        FileType
            The format that matches the extension.

        Raises
        ------
        ValueError
            If the extension is not supported.
        """
        match Path(path).suffix.lower():
            case ".json":
                return cls.JSON
            case ".pkl":
                return cls.PICKLE
            case ".yml" | ".yaml":
                return cls.YAML
            case ".h5" | ".hdf5":
                return cls.H5
            case _:
                raise ValueError(f"Unsupported file extension in path: {path}")
