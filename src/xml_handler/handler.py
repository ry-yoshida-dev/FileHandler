from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class XMLHandler:
    """
    A class for handling XML files and elements.

    Attributes
    ----------
    xml : ET.ElementTree[ET.Element[str]]
        The parsed XML element tree.
    source : str, optional
        The source description of the XML (e.g., file path or identifier).
    xml_root : ET.Element
        The root element of the XML tree (initialized automatically).
    """

    xml: ET.ElementTree[ET.Element[str]]
    source: str = "<unknown>"
    xml_root: ET.Element = field(init=False)

    def __post_init__(self) -> None:
        """
        Initialize fields after the object is constructed.
        """
        self.xml_root = self.xml.getroot()

    def find(self, tag: str) -> str:
        """
        Find a tag under the root element.

        Parameters
        ----------
        tag : str
            The tag to find.

        Returns
        -------
        str
            The text content of the tag.

        Raises
        ------
        ValueError
            If the tag is not found.
        """
        return self.find_nested_tags([tag])

    def find_nested_tags(
        self, tags: list[str], xml_element: ET.Element | None = None
    ) -> str:
        """
        Find nested tags starting from the root or a specified element.

        Parameters
        ----------
        tags : list[str]
            The sequence of tags to traverse.
        xml_element : ET.Element | None, optional
            The XML element to start from. If None, the root element is used.

        Returns
        -------
        str
            The text content of the deepest nested tag.

        Raises
        ------
        ValueError
            If the tags list is empty or any tag in the sequence is not found.
        """
        if not tags:
            raise ValueError("The tags list is empty.")

        element: ET.Element = self.xml_root if xml_element is None else xml_element
        for tag in tags:
            child: ET.Element | None = element.find(tag)
            if child is None:
                raise ValueError(f"Tag '{tag}' not found in {self.source}")
            element = child
        return element.text or ""

    @classmethod
    def from_path(cls, xml_path: str | Path) -> XMLHandler:
        """
        Create an XMLHandler instance from a file path.

        Parameters
        ----------
        xml_path : str | Path
            The path to the XML file.

        Returns
        -------
        XMLHandler
            An instance of XMLHandler.

        Raises
        ------
        OSError
            If the file cannot be read.
        xml.etree.ElementTree.ParseError
            If the file is not well-formed XML.
        """
        return cls(xml=ET.parse(xml_path), source=str(xml_path))
