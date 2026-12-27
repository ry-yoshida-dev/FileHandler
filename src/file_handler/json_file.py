import json
from pathlib import Path

from .atomic import AtomicFile
from .json_field_reader import JsonFieldReader
from .json_value import JsonObject, JsonValue


class JsonFile:
    """
    JSON object stored in one file.

    A missing file reads as absent, while a damaged one raises an error, so that it is not mistaken for a missing one
    and overwritten. It is written atomically with two-space indentation and non-ASCII characters kept.
    """

    def __init__(self, path: str | Path) -> None:
        """
        Name the file; it is not read yet.

        Parameters
        ----------
        path : str | Path
            Location of the file.
        """
        self._path: Path = Path(path)

    def read_object(self, description: str) -> JsonObject | None:
        """
        Read the stored object.

        Parameters
        ----------
        description : str
            What the object holds, used in the error message.

        Returns
        -------
        JsonObject | None
            The object; ``None`` when the file is missing.

        Raises
        ------
        OSError
            If the file cannot be read.
        ValueError
            If the file is not UTF-8 or not valid JSON.
        TypeError
            If the document is not an object.
        RecursionError
            If the document is nested too deeply.
        """
        if not self._path.exists():
            return None
        # Some editors on Windows start UTF-8 files with a byte order mark.
        text: str = self._path.read_text(encoding="utf-8-sig")
        return JsonFieldReader.object_of(JsonFieldReader.parse(text), description)

    def write(self, content: JsonValue) -> None:
        """
        Replace the file with a JSON document, creating its directory when missing.

        Parameters
        ----------
        content : JsonValue
            Document to store.

        Raises
        ------
        ValueError
            If a number is NaN or infinite, which JSON cannot express.
        OSError
            If the directory or the file cannot be written.
        """
        AtomicFile(self._path).write_text(
            json.dumps(content, ensure_ascii=False, indent=2, allow_nan=False)
        )
