<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/BIOSUtilities · page 5 Project Configuration · fetched 2026-11-16 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [biosutilities/__init__.py](biosutilities/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



This page covers the project's packaging metadata, versioning scheme, dependency management, external executable conventions, development tooling, and license. For information about how external executables are located and invoked at runtime, see [External Dependencies](#3.3). For installation instructions, see [Installation](#2.1).

---

## Package Metadata

The project is packaged using **setuptools** and defined entirely in `pyproject.toml`. The package name is `biosutilities`.

### Build System

[pyproject.toml:1-3]()

```
build-backend = "setuptools.build_meta"
requires = ["setuptools >= 61.0"]
```

Package discovery is restricted to the `biosutilities` namespace and its sub-packages:

[pyproject.toml:47-48]()

```
[tool.setuptools.packages.find]
include = ["biosutilities*"]
```

### Project Metadata Summary

| Field | Value |
|---|---|
| `name` | `biosutilities` |
| `license` | `BSD-2-Clause-Patent` |
| `requires-python` | `>= 3.10` |
| `version` (source) | `biosutilities.__version__` (dynamic) |
| `description` | Various BIOS Utilities for Modding/Research |

Sources: [pyproject.toml:1-55]()

---

## Versioning

The project uses **CalVer** (Calendar Versioning). The version string is defined in a single location:

[biosutilities/__init__.py:1-8]()

```
__version__ = '25.07.01'
```

The format is `YY.MM.DD`. `pyproject.toml` reads this value dynamically rather than duplicating it:

[pyproject.toml:50-51]()

```
[tool.setuptools.dynamic]
version = {attr = "biosutilities.__version__"}
```

This means bumping the version requires only editing `biosutilities/__init__.py`.

**Version flow diagram:**

```mermaid
flowchart LR
    A["biosutilities/__init__.py\n__version__ = '25.07.01'"]
    B["pyproject.toml\nversion = {attr = 'biosutilities.__version__'}"]
    C["installed package metadata\nbiosutilities-25.07.01"]

    A -->|"read at build time"| B
    B -->|"produces"| C
```

Sources: [biosutilities/__init__.py:1-8](), [pyproject.toml:50-51]()

---

## CLI Entrypoint

The installed `biosutilities` command maps directly to `biosutilities.__main__:main`:

[pyproject.toml:53-54]()

```
[project.scripts]
biosutilities = "biosutilities.__main__:main"
```

This is one of the two user-facing entry points. For full CLI documentation, see [CLI Usage](#2.2).

Sources: [pyproject.toml:53-54]()

---

## Python Dependencies

Dependencies are declared in two ways: via `pyproject.toml` (canonical, for packaging) and `requirements.txt` (convenience, for direct installs).

### Runtime Dependencies

All runtime Python dependencies are **optional extras**. There are no mandatory third-party packages.

| Extra name | Package | Version | Used by |
|---|---|---|---|
| `pefile` | `pefile` | `== 2023.2.7` | `AmiUcpExtract`, `PanasonicBiosExtract`, `PortwellEfiExtract` |
| `lznt1` | `dissect.util` | `== 3.20` | `PanasonicBiosExtract` |

Install with extras:

```
pip install biosutilities[pefile,lznt1]
```

[pyproject.toml:36-38]()

### requirements.txt

[requirements.txt:1-2]()

The `requirements.txt` file pins both optional packages for environments that install dependencies directly rather than through `pip install` with extras. Its contents are equivalent to `biosutilities[pefile,lznt1]`.

Sources: [pyproject.toml:36-38](), [requirements.txt:1-2]()

---

## External Executables

Several utility classes depend on external binary executables (7-Zip, TianoCompress, UEFIFind, UEFIExtract, ToshibaComExtractor). These are **not Python packages** and are not managed by pip.

### Placement Convention

Executables can be placed in one of two locations, searched in order at runtime:

1. **System `PATH`** — any directory on the operating system's executable search path.
2. **`/external/` directory** — a directory named `external` at the project root.

The `/external/` directory is explicitly excluded from version control:

[.gitignore:3-4]()

```
/biosutilities/external/
/external/
```

Both paths are gitignored, so executables placed there are never accidentally committed.

**External executable resolution diagram:**

```mermaid
flowchart TD
    U["utility subclass\n(e.g. AwardBiosExtract)"]
    F["biosutilities/common/externals.py\nget_external_path()"]
    P["system PATH"]
    E["/external/ directory\n(project root, gitignored)"]
    R["resolved executable path\n(str or None)"]

    U -->|"calls e.g. szip_path()"| F
    F -->|"search 1"| P
    F -->|"search 2"| E
    P -->|"found"| R
    E -->|"found"| R
    F -->|"not found → None"| R
```

For the full list of which utilities require which executables and how `get_external_path()` works, see [External Dependencies](#3.3).

Sources: [.gitignore:3-4]()

---

## Development Tooling

Development dependencies are listed separately from runtime dependencies.

### requirements-dev.txt

[requirements-dev.txt:1-2]()

| Tool | Version | Purpose |
|---|---|---|
| `mypy` | `1.16.1` | Static type checking |
| `pylint` | `3.3.7` | Linting and code quality |

Neither tool is referenced in `pyproject.toml`; they are development-only utilities and are not part of the installed package or its extras.

To install development tools:

```
pip install -r requirements-dev.txt
```

A `.mypy_cache/` directory is produced by mypy runs and is gitignored:

[.gitignore:2]()

Sources: [requirements-dev.txt:1-2](), [.gitignore:1-6]()

---

## Dependency Relationship Overview

```mermaid
flowchart TD
    subgraph "pyproject.toml"
        OPT1["optional: pefile\npefile == 2023.2.7"]
        OPT2["optional: lznt1\ndissect.util == 3.20"]
        ENTRY["project.scripts\nbiosutilities = biosutilities.__main__:main"]
        VER["version\n{attr = biosutilities.__version__}"]
    end

    subgraph "requirements.txt"
        REQ1["pefile==2023.2.7"]
        REQ2["dissect.util==3.20"]
    end

    subgraph "requirements-dev.txt"
        DEV1["mypy==1.16.1"]
        DEV2["pylint==3.3.7"]
    end

    subgraph "biosutilities/__init__.py"
        VSTR["__version__ = '25.07.01'"]
    end

    VSTR -->|"read by"| VER
    OPT1 -.->|"mirrors"| REQ1
    OPT2 -.->|"mirrors"| REQ2
```

Sources: [pyproject.toml:1-55](), [requirements.txt:1-2](), [requirements-dev.txt:1-2](), [biosutilities/__init__.py:8]()

---

## License

The project is released under **BSD-2-Clause-Patent**.

[LICENSE:1-19]()

This license combines the two-clause BSD license with a patent grant. The key terms are:

- **BSD-2-Clause**: Redistribution (source or binary) is permitted with attribution. No warranty is provided.
- **Patent grant**: Each copyright holder grants a perpetual, worldwide, royalty-free, irrevocable patent license to anyone receiving rights under this license, covering patent claims necessarily infringed by their contribution.

The license file is referenced explicitly in `pyproject.toml`:

[pyproject.toml:7-8]()

```
license = "BSD-2-Clause-Patent"
license-files = ["LICENSE"]
```

Copyright years: 2018–2025 (code); 2019–2025 (license file).

Sources: [LICENSE:1-19](), [pyproject.toml:7-8](), [biosutilities/__init__.py:4-6]()

---

## Python Version Support

[pyproject.toml:23-34]()

| Python Version | Supported |
|---|---|
| 3.10 | ✓ |
| 3.11 | ✓ |
| 3.12 | ✓ |
| 3.13 | ✓ |

Supported operating systems: Windows, Linux, macOS.

Sources: [pyproject.toml:23-34]()