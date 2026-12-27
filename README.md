# FileHandler

## Overview

Lightweight Python utilities for common file I/O tasks:

| Package | Purpose |
|---------|---------|
| [`file_handler`](src/file_handler/README.md) | Save and load JSON, Pickle, YAML, and HDF5 with automatic format detection, replacing files atomically; typed JSON files and portable file names |
| [`txt_writer`](src/txt_writer/README.md) | Append or overwrite text files with buffered flushing |
| [`xml_handler`](src/xml_handler/README.md) | Parse XML and read tag values from nested paths |

## Installation

Requires Python 3.12+.

```bash
pip install .
```

YAML and HDF5 need extras; JSON and Pickle need none:

```bash
pip install ".[yaml,hdf5]"
```

## Usage

```python
from file_handler import FileHandler

data = {
    "name": "demo",
    "values": [1, 2, 3],
}

FileHandler.save(data, "output/sample.json")
loaded = FileHandler.load("output/sample.json")
```

Loading a Pickle file can run any code, so load `.pkl` files only from trusted sources.

```python
from file_handler import FileNameSanitizer, JsonFieldReader, JsonFile

settings = JsonFile("output/settings.json")
settings.write({"theme": "dark", "size": 12})
stored = settings.read_object("settings")  # None when missing; raises when damaged
if stored is not None:
    size = JsonFieldReader.integer_of(
        stored["size"], "size"
    )  # TypeError naming the field when not an integer

folder = FileNameSanitizer.cleaned("cars/trucks?")  # "cars_trucks_"
```

```python
from txt_writer import TxtWriter

with TxtWriter(output_path="output/log.txt", is_reset_enabled=True) as writer:
    writer.write("line one", is_new_line=True)
    writer.write("line two", is_new_line=True)
```

```python
from xml_handler import XMLHandler

handler = XMLHandler.from_path("config/settings.xml")
version = handler.find("version")
fps = handler.find_nested_tags(["camera", "fps"])
```
