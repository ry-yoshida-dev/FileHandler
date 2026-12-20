from __future__ import annotations

from pathlib import Path
from types import TracebackType
from typing import TextIO


class TxtWriter:
    """
    A class for writing UTF-8 text files.

    Attributes
    ----------
    output_path: Path
        The path to the output file.
    """

    def __init__(
        self,
        output_path: str | Path,
        is_reset_enabled: bool = False,
        flush_frequency: int = 1000,
    ) -> None:
        """
        Open the file, creating its directory when missing.

        Parameters
        ----------
        output_path: str | Path
            The path to the output file.
        is_reset_enabled: bool
            Whether to discard the previous content instead of appending to it.
        flush_frequency: int
            The number of writes after which the file is flushed.

        Raises
        ------
        ValueError
            If ``flush_frequency`` is not positive.
        OSError
            If the directory or the file cannot be opened for writing.
        """
        if flush_frequency <= 0:
            raise ValueError("flush_frequency must be greater than 0")
        self.output_path: Path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self._flush_counter: int = 0
        self._flush_frequency: int = flush_frequency
        self._file: TextIO = self.output_path.open(
            "w" if is_reset_enabled else "a", encoding="utf-8"
        )

    def write(self, txt: str, is_new_line: bool = False) -> None:
        """
        Write a string to the file.

        Parameters
        ----------
        txt: str
            The string to write.
        is_new_line: bool
            Whether to end the string with a new line when it does not have one.

        Raises
        ------
        ValueError
            If the writer is closed.
        """
        if is_new_line and not txt.endswith("\n"):
            txt += "\n"
        self._file.write(txt)
        self._flush_counter = (self._flush_counter + 1) % self._flush_frequency
        if self._flush_counter == 0:
            self._file.flush()

    def close(self) -> None:
        """
        Close the file if it is open.
        """
        # Missing when the constructor failed, as __del__ still runs then.
        file: TextIO | None = getattr(self, "_file", None)
        if file is not None and not file.closed:
            file.close()

    def __str__(self) -> str:
        return f"TxtWriter(output_path={self.output_path})"

    def __del__(self) -> None:
        self.close()

    def __enter__(self) -> TxtWriter:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()
