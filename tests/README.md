# tests

## Overview

Pytest suite for `file_handler`, `txt_writer`, and `xml_handler`.

## Components

| Component | Description |
|------|------|
| [test_atomic_file.py](test_atomic_file.py) | `AtomicFile` replacement, simultaneous writes, kept permissions and links, and cleanup of the partial file |
| [test_file_handler.py](test_file_handler.py) | `FileHandler` and `FileType` round-trip and error cases |
| [test_file_name_sanitizer.py](test_file_name_sanitizer.py) | `FileNameSanitizer` rules for usable names |
| [test_json_file.py](test_json_file.py) | `JsonFile` reading and writing and `JsonFieldReader` typed access |
| [test_txt_writer.py](test_txt_writer.py) | `TxtWriter` write modes and context manager |
| [test_xml_handler.py](test_xml_handler.py) | `XMLHandler` tag lookup and nested traversal |
| [test_package_init.py](test_package_init.py) | Public API exports for each package |
