from typing import ClassVar


class FileNameSanitizer:
    """Checks, cleans and shortens names of files and directories to stay usable on macOS, Windows and Linux."""

    FORBIDDEN_CHARACTERS: ClassVar[frozenset[str]] = frozenset('/\\:*?"<>|')
    MAXIMUM_BYTE_COUNT: ClassVar[int] = 200
    FALLBACK: ClassVar[str] = "_"
    # Windows reserves these device names in any case and with any suffix.
    RESERVED_NAMES: ClassVar[frozenset[str]] = frozenset(
        {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
        | {f"{port}{number}" for port in ("COM", "LPT") for number in "123456789¹²³"}
    )
    # Zero-width non-joiner and joiner, part of words in some scripts and of emoji.
    _JOINERS: ClassVar[frozenset[str]] = frozenset("\u200c\u200d")

    @classmethod
    def is_plain(cls, name: str) -> bool:
        """
        Whether a name can be used as it is, naming a visible file.

        Parameters
        ----------
        name : str
            Name to check.

        Returns
        -------
        bool
            False for a blank name, a leading dot, a trailing dot or space, a path separator, a character Windows
            forbids, a control character, a name Windows reserves or one longer than ``MAXIMUM_BYTE_COUNT``.
        """
        return (
            not cls._is_blank(name)
            and not name.startswith(".")
            and not name.endswith((".", " "))
            and all(cls._is_allowed(character) for character in name)
            and not cls._is_reserved(name)
            and len(name.encode()) <= cls.MAXIMUM_BYTE_COUNT
        )

    @classmethod
    def cleaned(cls, text: str) -> str:
        """
        Usable name closest to a text, such as a label turned into a directory name.

        Parameters
        ----------
        text : str
            Any text.

        Returns
        -------
        str
            The text with ``_`` for every forbidden character, without dots and spaces at its ends, shortened to
            ``MAXIMUM_BYTE_COUNT`` and with ``_`` before a name Windows reserves; ``_`` when nothing is left.
        """
        allowed: str = "".join(
            character if cls._is_allowed(character) else "_" for character in text
        )
        name: str = cls.shortened(allowed.strip(". ")).rstrip(". ")
        if cls._is_blank(name):
            return cls.FALLBACK
        # Checked after shortening, which can leave only a reserved name.
        if cls._is_reserved(name):
            return cls.shortened(f"_{name}").rstrip(". ")
        return name

    @classmethod
    def shortened(cls, name: str) -> str:
        """
        Beginning of a name leaving room for a suffix, as file systems limit names to 255 bytes.

        Parameters
        ----------
        name : str
            Name without a suffix.

        Returns
        -------
        str
            The name cut to ``MAXIMUM_BYTE_COUNT`` bytes of UTF-8 between two characters.

        Raises
        ------
        UnicodeEncodeError
            If the name holds a lone surrogate.
        """
        return name.encode()[: cls.MAXIMUM_BYTE_COUNT].decode(errors="ignore")

    @classmethod
    def _is_allowed(cls, character: str) -> bool:
        if character in cls.FORBIDDEN_CHARACTERS:
            return False
        # Spaces other than the ASCII one, such as the full-width space, do not count as printable.
        is_space: bool = character.isspace() and character not in "\u2028\u2029"
        is_control: bool = character < " " or "\x7f" <= character <= "\x9f"
        return (
            character.isprintable()
            or (is_space and not is_control)
            or character in cls._JOINERS
        )

    @classmethod
    def _is_blank(cls, name: str) -> bool:
        return all(
            character.isspace() or character in cls._JOINERS for character in name
        )

    @classmethod
    def _is_reserved(cls, name: str) -> bool:
        return name.partition(".")[0].rstrip(" ").upper() in cls.RESERVED_NAMES
