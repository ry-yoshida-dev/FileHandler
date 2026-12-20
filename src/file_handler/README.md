# file_handler

## Overview

Save and load files safely: `FileHandler` saves and loads Python objects with the format detected from the file extension, JSON (`.json`), Pickle (`.pkl`), YAML (`.yml`, `.yaml`) and HDF5 (`.h5`, `.hdf5`); `JsonFile` keeps one JSON object in a file and `JsonFields` checks the types of its fields. Every file is replaced in one step through `AtomicFile`, so a failed write leaves the previous content intact.

## Components

| Component | Description |
|------|------|
| [atomic.py](atomic.py) | `AtomicFile` replaces a file in one step through a hidden partial file next to it. |
| [handler.py](handler.py) | `FileHandler` saves and loads objects in the format of the file extension. |
| [hdf5.py](hdf5.py) | `Hdf5File` reads and writes named arrays for `FileHandler`. |
| [json_fields.py](json_fields.py) | `JsonFields` gives typed access to parsed JSON values, raising `TypeError` naming the field on a type mismatch. |
| [json_file.py](json_file.py) | `JsonFile` reads a JSON object, as absent when the file is missing, and writes it atomically. |
| [json_value.py](json_value.py) | Type aliases of parsed JSON (`JsonValue`, `JsonObject`). |
| [name.py](name.py) | `FileName` holds the rules for names of files and directories usable on every operating system. |
| [type.py](type.py) | `FileType` enum and extension-to-type mapping. |
