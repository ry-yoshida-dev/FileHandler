# file_handler

## Overview

Save and load files safely: `FileHandler` saves and loads Python objects with the format detected from the file extension, JSON (`.json`), Pickle (`.pkl`), YAML (`.yml`, `.yaml`) and HDF5 (`.h5`, `.hdf5`). Every file is replaced in one step through `AtomicFile`, so a failed write leaves the previous content intact.

## Components

| Component | Description |
|------|------|
| [atomic.py](atomic.py) | `AtomicFile` replaces a file in one step through a hidden partial file next to it. |
| [handler.py](handler.py) | `FileHandler` saves and loads objects in the format of the file extension. |
| [type.py](type.py) | `FileType` enum and extension-to-type mapping. |
