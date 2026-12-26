# typings

## Overview

Local stubs that fill gaps in third-party type information. basedpyright searches this directory before the installed packages, so only the modules placed here are replaced. mypy keeps using the installed stubs.

## Components

| Component | Description |
|------|------|
| [yaml/\_\_init\_\_.pyi](yaml/__init__.pyi) | `safe_load` and `safe_dump` of PyYAML as this repository calls them. Newer `types-PyYAML` releases use `_typeshed.FloatInt`, which the typeshed bundled with basedpyright 1.40 lacks. Delete it once the bundled one has it. |
