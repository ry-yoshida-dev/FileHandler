import os
import stat
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4


class AtomicFile:
    """
    File replaced in one step.

    New content is written to a hidden partial file next to it, ``.<unique id>.partial``, which is flushed to disk and
    then replaces the file, so a failed write or a power loss leaves the previous content intact. Every write has its
    own partial file, so of several writes at the same time the last one to finish wins.
    """

    def __init__(self, path: str | Path) -> None:
        """
        Name the file; nothing is written yet.

        Parameters
        ----------
        path : str | Path
            File to replace.
        """
        self._path: Path = Path(path)

    @contextmanager
    def staged(self) -> Generator[Path, None, None]:
        """
        Empty partial file to write, removed when the block ends unless the block moved it away.

        Yields
        ------
        Path
            Partial file of this block alone, in the directory of the file, created when missing.

        Raises
        ------
        OSError
            If the directory or the partial file cannot be created.
        """
        self._path.parent.mkdir(parents=True, exist_ok=True)
        partial_path: Path = self._path.with_name(f".{uuid4().hex}.partial")
        partial_path.touch(exist_ok=False)
        try:
            yield partial_path
        finally:
            partial_path.unlink(missing_ok=True)

    @contextmanager
    def replacing(self) -> Generator[Path, None, None]:
        """
        Empty partial file to write, replacing the file when the block ends without an error.

        The permissions of a replaced file are kept, and a symbolic link stays while the file it points to is replaced.

        Yields
        ------
        Path
            Partial file of this block alone, in the directory of the replaced file, created when missing.

        Raises
        ------
        OSError
            If the directory cannot be created or the file cannot be replaced.
        """
        target_path: Path = Path(os.path.realpath(self._path))
        with AtomicFile(target_path).staged() as partial_path:
            if target_path.exists():
                # Applied before any content is written, so that private content is never readable by others.
                partial_path.chmod(stat.S_IMODE(target_path.stat().st_mode))
            yield partial_path
            # Windows flushes only through a handle opened for writing.
            with partial_path.open("r+b") as written:
                os.fsync(written.fileno())
            partial_path.replace(target_path)

    def write_text(self, text: str) -> None:
        """
        Replace the file with UTF-8 text.

        Parameters
        ----------
        text : str
            New content.

        Raises
        ------
        OSError
            If the file cannot be written.
        """
        with self.replacing() as partial_path:
            partial_path.write_text(text, encoding="utf-8")
