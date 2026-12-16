# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/ArtegraSans-Regular.ttf](docs/ArtegraSans-Regular.ttf)
- [docs/api.md](docs/api.md)
- [docs/demo.gif](docs/demo.gif)
- [docs/development.md](docs/development.md)
- [docs/extra.css](docs/extra.css)
- [docs/extractors.md](docs/extractors.md)
- [docs/favicon.png](docs/favicon.png)
- [docs/formats.md](docs/formats.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/guide.md](docs/guide.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/logo.svg](docs/logo.svg)
- [docs/privacy.md](docs/privacy.md)
- [docs/publications.md](docs/publications.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [mkdocs.yml](mkdocs.yml)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/files/suffixes/__input__/chunks](tests/files/suffixes/__input__/chunks)
- [tests/files/suffixes/__input__/collisions.zip](tests/files/suffixes/__input__/collisions.zip)
- [tests/files/suffixes/__outputs__/chunks/_c_e/chunks_c/375-512.padding](tests/files/suffixes/__outputs__/chunks/_c_e/chunks_c/375-512.padding)
- [tests/files/suffixes/__outputs__/chunks/_carve_extract/chunks_carve/375-512.padding](tests/files/suffixes/__outputs__/chunks/_carve_extract/chunks_carve/375-512.padding)
- [tests/test_finder.py](tests/test_finder.py)
- [tests/test_parser.py](tests/test_parser.py)
- [uv.lock](uv.lock)

</details>



Unblob is an accurate, fast, and easy-to-use extraction suite designed to parse binary blobs for more than 78 different archive, compression, and file-system formats [README.md:1-5](). It identifies both start and end offsets of chunks according to format standards, extracts content recursively, and carves out unknown chunks [docs/index.md:8-13]().

For specific information about installation methods, see [Installation](#1.2). For detailed architectural information, see [Architecture](#1.1).

## Core Architecture

Unblob is built with a modular architecture that enables accurate and secure extraction. It leverages [Hyperscan](https://github.com/intel/hyperscan) for high-performance pattern matching and uses a recursive processing loop to handle nested containers [docs/index.md:75-80]().

### System-to-Code Mapping

The following diagram maps high-level system concepts to their respective code entities.

```mermaid
graph TD
    subgraph "User Interface"
        CLI["unblob.cli:main"]
    end

    subgraph "Core Processing"
        ProcessFile["unblob.processing:process_file"]
        ExtractionConfig["unblob.processing:ExtractionConfig"]
        ChunkFinder["unblob.finder:search_chunks"]
    end

    subgraph "Content Identification"
        Handlers["unblob.models:Handler"]
        DirHandlers["unblob.models:DirectoryHandler"]
        HyperscanDB["unblob.finder:build_hyperscan_database"]
    end

    subgraph "Content Extraction"
        Extractors["unblob.models:Extractor"]
        CommandExt["unblob.extractors:Command"]
        DirectoryExt["unblob.models:DirectoryExtractor"]
    end

    subgraph "Security & Utilities"
        Sandbox["unblob._rust:Sandbox"]
        FileUtils["unblob.file_utils"]
    end

    CLI -->|calls| ProcessFile
    CLI -->|configures| ExtractionConfig
    ProcessFile -->|uses| ChunkFinder
    ChunkFinder -->|uses| HyperscanDB
    HyperscanDB -->|built from| Handlers
    ProcessFile -->|uses| Extractors
    Extractors -->|executes via| Sandbox
```

Sources: [unblob/cli.py:40-40](), [python/unblob/processing.py:169-185](), [python/unblob/finder.py:6-6](), [python/unblob/models.py:129-173](), [python/unblob/models.py:220-225](), [pyproject.toml:209-214]()

## Extraction Workflow

The unblob extraction process follows a precise lifecycle to turn "unknown unknowns" into "known unknowns" by identifying accounted and unaccounted data [docs/index.md:39-43]().

```mermaid
sequenceDiagram
    participant CLI as "unblob.cli"
    participant Engine as "unblob.processing"
    participant Finder as "unblob.finder"
    participant Handler as "unblob.models:Handler"
    participant Extractor as "unblob.models:Extractor"

    CLI->>Engine: process_file(path, config)
    Engine->>Finder: search_chunks(file, handlers)
    Finder->>Handler: calculate_chunk(file, offset)
    Handler-->>Finder: ValidChunk(start, end)
    Finder-->>Engine: List[ValidChunk]
    Engine->>Engine: calculate_unknown_chunks()
    Engine->>Extractor: extract(inpath, outdir)
    Extractor-->>Engine: ExtractResult
    Note over Engine: Recurse if depth < max_depth
    Engine-->>CLI: TaskResult
```

Sources: [python/unblob/processing.py:169-185](), [python/unblob/finder.py:15-145](), [python/unblob/models.py:145-147](), [docs/index.md:84-98]()

## Key Features

*   **78+ Supported Formats**: Includes SquashFS, JFFS2, UBI, ext, ZIP, 7-Zip, and various vendor-specific formats [README.md:22-22]().
*   **Recursive Extraction**: Extracts containers within containers up to a configurable depth (default: 10) [README.md:23-23]().
*   **Entropy Analysis**: Calculates Shannon entropy and chi-square probability for unknown chunks using a Rust-based backend for performance [README.md:26-26](), [docs/index.md:118-119]().
*   **Security**: Runs without elevated privileges and utilizes a sandbox for external extractors [README.md:30-31]().
*   **JSON Reporting**: Generates structured reports containing chunk offsets, sizes, and file metadata [README.md:27-27]().

## Installation Summary

Unblob provides several distribution methods to accommodate different environments:

| Method | Description |
| :--- | :--- |
| **PyPI** | Install via `pip install unblob`. Requires manual installation of external dependencies [docs/installation.md:19-24](). |
| **Docker** | "Batteries included" image `ghcr.io/onekey-sec/unblob:latest` containing all extractors [docs/installation.md:50-51](). |
| **Nix** | Reproducible package available in `nixpkgs` or via the provided `flake.nix` [docs/installation.md:90-92](). |
| **Kali Linux** | Available via `apt install unblob` in official repositories [docs/installation.md:39-45](). |

For details, see [Installation](#1.2).

## Project Structure

*   **`python/unblob/`**: Core logic including the processing engine, handlers, and extractors [pyproject.toml:214-214]().
*   **`rust/`**: Performance-critical components like math tools and the Landlock-based sandbox [pyproject.toml:211-212]().
*   **`tests/`**: Comprehensive suite including unit, integration, and end-to-end tests [pyproject.toml:191-191]().

For details on the system components, see [Architecture](#1.1).

Sources: [pyproject.toml:209-214](), [docs/installation.md:8-15](), [README.md:22-31]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/api.md](docs/api.md)
- [docs/development.md](docs/development.md)
- [docs/extractors.md](docs/extractors.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/extractors/command.py](python/unblob/extractors/command.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/finder.py](python/unblob/finder.py)
- [python/unblob/handlers/archive/netgear/trx.py](python/unblob/handlers/archive/netgear/trx.py)
- [python/unblob/handlers/compression/uzip.py](python/unblob/handlers/compression/uzip.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/iter_utils.py](python/unblob/iter_utils.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/processing.py](python/unblob/processing.py)
- [python/unblob/report.py](python/unblob/report.py)
- [python/unblob/testing.py](python/unblob/testing.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_finder.py](tests/test_finder.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)
- [uv.lock](uv.lock)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



This document describes the high-level architecture of `unblob`, a framework for extracting files from binary blobs. It details the interaction between the core subsystems, the data flow, and the recursive extraction lifecycle.

## High-Level Architecture

The architecture is built on a processing loop that combines pattern matching, format validation, and sandboxed extraction.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User"]
        Format["File Format"]
    end

    subgraph "Code Entity Space"
        CLI["unblob.cli:main"]
        Engine["unblob.processing:process_file"]
        Finder["unblob.finder:search_chunks"]
        Models["unblob.models:Handler"]
        Extractors["unblob.models:Extractor"]
        Sandbox["unblob._rust:Sandbox"]
    end

    User -->|"invokes"| CLI
    CLI -->|"orchestrates"| Engine
    Engine -->|"scans with"| Finder
    Finder -->|"validates with"| Models
    Models -->|"defines"| Extractors
    Engine -->|"executes"| Extractors
    Extractors -->|"runs in"| Sandbox
```

Sources:
- [python/unblob/cli.py:40-40]()
- [python/unblob/processing.py:33-33]()
- [python/unblob/finder.py:6-6]()
- [python/unblob/models.py:46-46]()

## Core Subsystems

### 1. Processing Engine
The `process_file` function is the central orchestrator. It manages the `Task` queue and ensures that files are processed recursively until the maximum `depth` is reached.

- **Recursive Lifecycle**: When a chunk is extracted into a directory, the engine identifies new files within that directory and creates sub-tasks for them.
- **Task Management**: Uses the `Task` and `TaskResult` models to track progress and collect reports.

Sources:
- [python/unblob/processing.py:33-35]()
- [python/unblob/models.py:109-114]()
- [python/unblob/models.py:286-310]()

### 2. Finder and Handlers
The `search_chunks` function utilizes the `pyperscan` library (Python bindings for Hyperscan) to perform high-speed pattern matching.

- **Hyperscan Database**: Built from the `PATTERNS` attribute of all registered `Handler` classes.
- **Validation**: When a pattern matches, the `Finder` calls `Handler.calculate_chunk`. This method is responsible for parsing the header and determining the `end_offset` of the chunk.
- **Handler Types**: Handlers are categorized into `ARCHIVE`, `COMPRESSION`, `FILESYSTEM`, etc., via the `HandlerType` enum.

```mermaid
sequenceDiagram
    participant F as search_chunks()
    participant H as Handler (e.g., StructHandler)
    participant P as StructParser
    
    F->>H: calculate_chunk(file, start_offset)
    H->>P: parse(HEADER_STRUCT, file, endian)
    P-->>H: header_object
    H-->>F: ValidChunk(start_offset, end_offset)
```

Sources:
- [python/unblob/finder.py:6-6]()
- [python/unblob/models.py:133-152]()
- [python/unblob/models.py:173-190]()
- [python/unblob/file_utils.py:14-14]()

### 3. Extractors
Extractors are responsible for transforming a `ValidChunk` into extracted files.

- **Command Extractor**: The most common type, it invokes external tools (like `7z`, `sasquatch`, or `ubireader_extract_files`).
- **Directory Extractor**: Used by `DirectoryHandler` to process multiple related files (e.g., multi-part archives).
- **Dependency Management**: Each extractor defines its external requirements via `get_dependencies`.

Sources:
- [python/unblob/extractors/command.py:13-13]()
- [python/unblob/models.py:35-36]()
- [python/unblob/models.py:185-194]()

### 4. Reporting System
Every action in `unblob` generates a `Report`. These are collected into a `ProcessResult`.

- **ChunkReport**: Details about found chunks.
- **UnknownChunkReport**: Details about gaps between known chunks, including entropy/randomness measurements calculated in Rust.
- **ExtractCommandFailedReport**: Captures stdout/stderr when an external tool fails.

Sources:
- [python/unblob/report.py:18-26]()
- [python/unblob/report.py:196-205]()
- [python/unblob/report.py:219-226]()

## Data Flow and Chunk Calculation

The transition from a raw byte stream to structured reports follows a strict hierarchy of models.

| Entity | Class | Description |
| :--- | :--- | :--- |
| **Input** | `File` | Memory-mapped access to the binary blob. |
| **Match** | `Pattern` | Regex or HexString defined in a Handler. |
| **Boundary** | `ValidChunk` | A verified segment of the file with a start and end offset. |
| **Unknown** | `UnknownChunk` | Gaps between valid chunks, analyzed for randomness. |
| **Output** | `TaskResult` | A collection of reports for a single file/task. |

Sources:
- [python/unblob/models.py:124-140]()
- [python/unblob/models.py:179-183]()
- [python/unblob/models.py:209-217]()
- [python/unblob/file_utils.py:11-11]()

## Security and Sandboxing

Extraction is a risky operation. `unblob` mitigates this through:

1.  **Rust Sandbox**: A Landlock-based sandbox (on Linux) that restricts the extraction process's filesystem access to specific input and output directories.
2.  **Path Validation**: The `is_safe_path` utility prevents path traversal attacks by ensuring extracted files stay within the designated output directory.
3.  **AccessFS**: Rules defined in the Rust layer to control read/write/create permissions.

Sources:
- [python/unblob/file_utils.py:23-23]()
- [pyproject.toml:212-212]()
- [rust/Cargo.toml:1-10]() (Referenced via context of `_rust` module)

## Recursive Extraction Lifecycle

1.  **Initialization**: `unblob.cli` parses arguments and calls `process_file`.
2.  **Identification**: `search_chunks` identifies all `ValidChunk`s.
3.  **Carving**: The engine carves the `ValidChunk` from the original blob.
4.  **Extraction**: The handler's `EXTRACTOR` is executed within the `Sandbox`.
5.  **Recursion**: Any new files found in the output directory are added to the `Task` queue with an incremented `depth`.
6.  **Completion**: Once the queue is empty or max depth is reached, the `ProcessResult` is serialized to JSON.

Sources:
- [python/unblob/processing.py:33-100]()
- [python/unblob/models.py:109-114]()
- [python/unblob/cli.py:40-40]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [default.nix](default.nix)
- [deny.toml](deny.toml)
- [docs/ArtegraSans-Regular.ttf](docs/ArtegraSans-Regular.ttf)
- [docs/api.md](docs/api.md)
- [docs/development.md](docs/development.md)
- [docs/extra.css](docs/extra.css)
- [docs/extractors.md](docs/extractors.md)
- [docs/favicon.png](docs/favicon.png)
- [docs/formats.md](docs/formats.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/guide.md](docs/guide.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/logo.svg](docs/logo.svg)
- [docs/privacy.md](docs/privacy.md)
- [docs/publications.md](docs/publications.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [install-deps.sh](install-deps.sh)
- [mkdocs.yml](mkdocs.yml)
- [overlay.nix](overlay.nix)
- [python/unblob/handlers/archive/partclone.py](python/unblob/handlers/archive/partclone.py)
- [shell.nix](shell.nix)
- [tests/integration/archive/partclone/__input__/floppy-144m.img](tests/integration/archive/partclone/__input__/floppy-144m.img)
- [tests/integration/archive/partclone/__input__/fs_dev0.partclone.img](tests/integration/archive/partclone/__input__/fs_dev0.partclone.img)
- [tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored](tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored)
- [tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored_extract/lost+found/.gitkeep](tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored_extract/lost+found/.gitkeep)
- [tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored](tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored)
- [tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored_extract/lost+found/.gitkeep](tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored_extract/lost+found/.gitkeep)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page provides technical details for installing unblob, a high-performance extraction suite for binary blobs. unblob is composed of a Python package, performance-critical Rust extensions, and a suite of external extractor command-line tools.

## Installation Overview

The following diagram maps the installation methods to the underlying code entities and external dependencies.

**Installation Mapping: Methods to Code Entities**

```mermaid
graph TD
    subgraph "External_Space"
        PyPI["PyPI (unblob package)"]
        DockerHub["GHCR (Docker Image)"]
        NixRegistry["Nixpkgs / Flake"]
    end

    subgraph "Code_Entity_Space"
        PyProject["pyproject.toml"]
        Maturin["Maturin (Rust Binder)"]
        RustExt["unblob_rs (Rust Extension)"]
        CLI["unblob.cli:main"]
        DepScript["install-deps.sh"]
        Flake["flake.nix"]
        Overlay["overlay.nix"]
        PkgNix["package.nix"]
    end

    PyPI --> PyProject
    DockerHub --> DockerFile["Dockerfile"]
    NixRegistry --> Flake

    PyProject --> Maturin
    Maturin --> RustExt
    PyProject --> CLI
    
    Flake --> Overlay
    Overlay --> PkgNix
    PkgNix --> DepScript
    
    DockerFile --> DepScript
    DockerFile --> CLI
```

Sources: [pyproject.toml:1-28](), [flake.nix:20-85](), [Dockerfile:13-22](), [docs/installation.md:8-15]()

## Python Package Installation

unblob can be installed as a Python package. It requires Python 3.9 or above [docs/development.md:29-30]().

### Standard Installation (PyPI)
The package is available on PyPI and can be installed via `pip`:

```bash
python3 -m pip install --user unblob
```

This method installs the `unblob` entry point defined in `pyproject.toml` [pyproject.toml:36-37](). Note that this method does not automatically install external system dependencies like `7z` or `sasquatch`.

### Source Installation
Installing from source requires `uv` as the package manager [docs/development.md:35-37]().

1. Clone the repository [docs/installation.md:198-198]().
2. Sync dependencies:
   ```bash
   uv sync --no-dev
   ```
3. The Rust components are built during this process using `maturin` as the build backend [pyproject.toml:2-5]().

Sources: [docs/installation.md:18-33](), [docs/development.md:29-37](), [pyproject.toml:2-5]()

## Docker Image

The Docker image provides a "batteries-included" environment. It is based on `python:3.14-slim-bookworm` [Dockerfile:1]() and includes all external extractors.

**Docker Image Construction Flow**

```mermaid
graph TD
    Base["python:3.14-slim-bookworm"] --> Deps["install-deps.sh (System Extractors)"]
    Deps --> Wheel["pip install unblob-*.whl"]
    Wheel --> User["User: unblob (UID 1000)"]
    User --> Entry["ENTRYPOINT ['unblob']"]
```

The image uses a non-root user `unblob` for security [Dockerfile:4-5](). When running the container, it is recommended to mount volumes for input and output:

```bash
docker run --rm -u $UID:$GID \
  -v /path/to/output:/data/output \
  -v /path/to/input:/data/input \
  ghcr.io/onekey-sec/unblob:latest /data/input/firmware.bin
```

Sources: [Dockerfile:1-23](), [docs/installation.md:48-88]()

## Nix Installation

The Nix implementation provides the most reproducible environment by pinning all external dependencies in `flake.lock` [flake.lock:1-76]().

### Flake and Overlay Structure
The Nix build is orchestrated through `flake.nix`, which utilizes an `overlay.nix` to manage specific tool versions, such as a custom `erofs-utils` (v1.8.10) and a fortified `e2fsprogs` [overlay.nix:5-35]().

*   **`flake.nix`**: Defines supported systems (`x86_64-linux`, `aarch64-linux`, etc.) and outputs the `unblob` package [flake.nix:30-85]().
*   **`package.nix`**: Contains the actual derivation for the Python package and its runtime dependencies [flake.nix:79-82]().
*   **`devShells`**: Provides a development environment including `rustc`, `cargo`, and all runtime extractors [flake.nix:95-119]().

Sources: [flake.nix:30-147](), [overlay.nix:1-38](), [flake.lock:1-76]()

## External Extractors

Unblob relies on external tools for the final extraction phase. These are managed via the `Extractor` class and checked during runtime.

### The `install-deps.sh` Script
For Debian-based systems, `install-deps.sh` automates the installation of:
*   **Archives**: `p7zip-full`, `unar`
*   **Filesystems**: `e2fsprogs` (debugfs), `sasquatch` (SquashFS)
*   **Compression**: `lz4`, `zstd`, `lziprecover`, `lzop`

### Dependency Verification
The installation can be verified using the `--show-external-dependencies` flag, which triggers the dependency check logic in the CLI [docs/installation.md:37-38]().

| Extractor | System Package | Purpose |
| :--- | :--- | :--- |
| `7z` | `p7zip-full` | General purpose archive extraction |
| `debugfs` | `e2fsprogs` | Ext2/3/4 filesystem carving |
| `sasquatch` | `sasquatch` | Vendor-specific SquashFS variants |
| `jefferson` | `jefferson` | JFFS2 filesystem extraction |
| `simg2img` | `libsparse-utils` | Android Sparse Image conversion |

Sources: [docs/installation.md:213-241](), [install-deps.sh](), [docs/extractors.md:45-67]()

## Development Environment

To set up a full development environment:

1.  **Rust Toolchain**: Required to build performance-critical math tools (entropy, chi-squared) [docs/development.md:44-46]().
2.  **Pre-commit**: The project uses `pre-commit` for linting (Ruff), formatting (Taplo, Nixfmt), and security scans (Semgrep) [.pre-commit-config.yaml:19-82]().
3.  **Git LFS**: Essential for retrieving integration test blobs located in `tests/integration/` [docs/development.md:41-43]().

```bash
uv sync --all-extras --dev
pre-commit install
git lfs install
```

Sources: [docs/development.md:25-125](), [.pre-commit-config.yaml:1-104]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/extractors/command.py](python/unblob/extractors/command.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/finder.py](python/unblob/finder.py)
- [python/unblob/handlers/archive/netgear/trx.py](python/unblob/handlers/archive/netgear/trx.py)
- [python/unblob/handlers/compression/uzip.py](python/unblob/handlers/compression/uzip.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/iter_utils.py](python/unblob/iter_utils.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/processing.py](python/unblob/processing.py)
- [python/unblob/report.py](python/unblob/report.py)
- [python/unblob/testing.py](python/unblob/testing.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



This page provides an overview of the main components that make up unblob's architecture. Unblob is a tool designed to extract files from binary blobs, and its core components work together to identify, analyze, and extract content from various file formats. This document serves as a foundational reference for understanding how unblob is structured internally.

For detailed information about specific components, refer to the dedicated child pages:
- [Processing Engine](#2.1)
- [File Utilities](#2.2)
- [Handlers](#2.3) 
- [Extractors](#2.4)
- [Sandboxing](#2.5)

## System Architecture Overview

The diagram below illustrates the high-level architecture of unblob, mapping natural language concepts to the primary code entities:

```mermaid
graph TD
    User["User"] -->|"invokes"| CLI["cli.py"]
    CLI -->|"parses arguments"| ExtractionConfig["ExtractionConfig"]
    CLI -->|"calls"| ProcessFile["process_file"]
    
    ProcessFile -->|"uses"| Finder["finder.py: search_chunks"]
    ProcessFile -->|"uses"| Processor["Processor"]
    ProcessFile -->|"generates"| Reports["ProcessResult"]
    
    Finder -->|"searches with"| HyperscanDB["Hyperscan Database"]
    Finder -->|"identifies"| ValidChunks["ValidChunk"]
    Finder -->|"identifies"| UnknownChunks["UnknownChunk"]
    
    HyperscanDB -->|"built from"| Handlers["Handler.PATTERNS"]
    
    Processor -->|"manages"| Pool["pool.py: make_pool"]
    Processor -->|"orchestrates"| Task["Task"]
    
    Task -->|"carves"| extractor["extractor.py: carve_valid_chunk"]
    Task -->|"uses"| Extractors["Extractor classes"]
    
    Extractors -->|"operates within"| Sandbox["sandbox.py: Sandbox"]
    Extractors -->|"uses"| FileUtils["file_utils.py"]
```

Sources: [python/unblob/cli.py:212-333](), [python/unblob/processing.py:132-165](), [python/unblob/processing.py:168-191](), [python/unblob/finder.py:1-50]()

## ExtractionConfig

The `ExtractionConfig` class serves as the central configuration for the extraction process. It contains all parameters that control unblob's behavior, such as recursion depth, parallel processing counts, and filter rules.

```mermaid
classDiagram
    class ExtractionConfig {
        +Path extract_root
        +bool force_extract
        +int randomness_depth
        +bool randomness_plot
        +int max_depth
        +Iterable skip_magic
        +Iterable skip_extension
        +bool skip_extraction
        +int process_num
        +bool keep_extracted_chunks
        +str extract_suffix
        +str carve_suffix
        +Handlers handlers
        +DirectoryHandlers dir_handlers
        +int verbose
        +type progress_reporter
        +get_extract_dir_for(path) Path
        +get_carve_dir_for(path) Path
    }
```

The `ExtractionConfig` class provides methods to determine output paths for extraction:
- `get_extract_dir_for(path)`: Returns the directory where extracted content will be placed, typically appending `_extract` [python/unblob/processing.py:125-126]().
- `get_carve_dir_for(path)`: Returns the directory where carved chunks will be placed [python/unblob/processing.py:128-129]().

Sources: [python/unblob/processing.py:92-130](), [python/unblob/processing.py:55-83]()

## Processing Engine

The Processing Engine orchestrates the extraction workflow. It uses a multiprocessing pool to handle recursive extraction of discovered files.

### Orchestration Logic

```mermaid
classDiagram
    class Processor {
        +ExtractionConfig config
        +process_task(task) TaskResult
    }
    
    class Task {
        +Path path
        +int depth
        +str blob_id
        +bool is_multi_file
    }
    
    class TaskResult {
        +Task task
        +list reports
        +list subtasks
        +add_report(report)
        +add_subtask(task)
    }
    
    Processor --> TaskResult : produces
    TaskResult --> Task : generates subtasks
```

The processing flow works as follows:
1. `process_file` is the entry point that initiates processing [python/unblob/processing.py:132-134]().
2. It creates an initial `Task` and calls `_process_task` [python/unblob/processing.py:160-165]().
3. `_process_task` initializes a `Processor` and a process pool via `make_pool` [python/unblob/processing.py:168-191]().
4. The `Processor.process_task` method identifies chunks in a file and triggers extraction [python/unblob/processing.py:169-170]().
5. If extraction results in new files, new `Task` objects are created and submitted back to the pool [python/unblob/processing.py:177-178]().

For details, see [Processing Engine](#2.1).

Sources: [python/unblob/processing.py:132-191](), [python/unblob/models.py:109-114]()

## File Utilities

File Utilities provide safe and efficient ways to interact with the file system, specifically focusing on memory-mapped access and path security.

- **`File` Class**: Inherits from `mmap.mmap` to provide efficient random access to large binary blobs [python/unblob/file_utils.py:46-58]().
- **`StructParser`**: A wrapper around `dissect.cstruct` for parsing binary headers using C-like structure definitions [python/unblob/file_utils.py:17-18](), [python/unblob/models.py:15]().
- **Path Security**: The `is_safe_path` function prevents path traversal attacks by ensuring resolved paths remain within the intended base directory [python/unblob/file_utils.py:34-39]().

For details, see [File Utilities](#2.2).

Sources: [python/unblob/file_utils.py:34-101](), [tests/test_file_utils.py:117-136]()

## Handlers and Extractors

Handlers and Extractors are the functional units that understand specific file formats.

### Handlers
Handlers define how to identify a format and calculate its boundaries.
- **`ValidChunk`**: Represents a specific range of bytes identified by a handler [python/unblob/models.py:178-206]().
- **`calculate_chunk`**: The core logic implemented by handlers to determine the exact size of a file format once a pattern match is found [python/unblob/models.py:182]().

### Extractors
Extractors handle the actual unpacking of the data.
- **`Command` Extractor**: Executes external tools (like `7z` or `tar`) to perform extraction [python/unblob/extractors/command.py:25-50]().
- **`DirectoryExtractor`**: Handles formats that span multiple files or require directory-level processing [python/unblob/models.py:36]().

For details, see [Handlers](#2.3) and [Extractors](#2.4).

Sources: [python/unblob/models.py:178-206](), [python/unblob/extractors/command.py:25-113]()

## Sandboxing

The Sandboxing system provides security by restricting file system access during the execution of external extraction tools.

- **`Sandbox`**: Orchestrates the execution environment, using `Landlock` on Linux to enforce access rules [python/unblob/sandbox.py:41]().
- **Access Control**: Rules define which directories are readable or writable, preventing malicious blobs from writing outside the extraction root [python/unblob/report.py:133-139]().

For details, see [Sandboxing](#2.5).

Sources: [python/unblob/sandbox.py:32-122](), [python/unblob/cli.py:41]()

## Data Models and Reporting

Unblob uses Pydantic models to represent the state and results of the extraction process.

| Model | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Blob** | Base identifier for any data chunk | `python/unblob/models.py:Blob` |
| **ValidChunk** | A chunk identified by a handler | `python/unblob/models.py:ValidChunk` |
| **UnknownChunk** | Gaps between identified chunks | `python/unblob/models.py:UnknownChunk` |
| **TaskResult** | Result of processing a single task | `python/unblob/models.py:TaskResult` |
| **ProcessResult** | Final collection of all results | `python/unblob/models.py:ProcessResult` |

Reports are structured as a hierarchy of `Report` classes, including `StatReport` for file metadata, `HashReport` for integrity, and `ChunkReport` for extraction details [python/unblob/report.py:34-261]().

Sources: [python/unblob/models.py:117-261](), [python/unblob/report.py:34-261]()

---

# Page: Processing Engine

# Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/extractors/command.py](python/unblob/extractors/command.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/finder.py](python/unblob/finder.py)
- [python/unblob/handlers/archive/netgear/trx.py](python/unblob/handlers/archive/netgear/trx.py)
- [python/unblob/handlers/compression/uzip.py](python/unblob/handlers/compression/uzip.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/iter_utils.py](python/unblob/iter_utils.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/processing.py](python/unblob/processing.py)
- [python/unblob/report.py](python/unblob/report.py)
- [python/unblob/testing.py](python/unblob/testing.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/test_cleanup.py](tests/test_cleanup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_finder.py](tests/test_finder.py)
- [tests/test_handlers.py](tests/test_handlers.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)
- [uv.lock](uv.lock)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



The Processing Engine is the core component of unblob that orchestrates the extraction of files from binary blobs. It manages the entire process from identifying chunks in binary data to extracting their contents and generating reports. This page details the architecture and workflow of this central subsystem.

For information about specific file format handlers, see [Handlers](#2.3). For details on extraction mechanisms, see [Extractors](#2.4).

## Architecture Overview

The Processing Engine integrates multiple components to form a complete extraction pipeline:

```mermaid
graph TD
    subgraph "User Interface"
        CLI["unblob.cli:main"]
    end
    
    subgraph "Processing Engine"
        ProcessFile["unblob.processing:process_file"]
        ProcessTask["unblob.processing:_process_task"]
        Processor["unblob.processing:Processor"]
    end
    
    subgraph "Task Processing"
        FileTask["unblob.processing:_FileTask"]
        DirTask["unblob.processing:_DirectoryTask"]
    end
    
    subgraph "External Components"
        Finder["unblob.finder:search_chunks"]
        Handlers["unblob.handlers:BUILTIN_HANDLERS"]
        Extractors["unblob.models:Extractor"]
    end
    
    CLI -->|"invokes"| ProcessFile [python/unblob/cli.py:40]()
    ProcessFile -->|"creates"| ProcessTask [python/unblob/processing.py:120-153]()
    ProcessTask -->|"uses"| Processor [python/unblob/processing.py:156-179]()
    Processor -->|"dispatches to"| FileTask [python/unblob/processing.py:498-600]()
    Processor -->|"dispatches to"| DirTask [python/unblob/processing.py:314-372]()
    
    FileTask -->|"identifies chunks with"| Finder [python/unblob/finder.py:130-186]()
    FileTask -->|"determines format with"| Handlers [python/unblob/handlers/__init__.py:1-50]()
    FileTask -->|"extracts content with"| Extractors [python/unblob/models.py:185-194]()
```

Sources: [python/unblob/processing.py:120-153](), [python/unblob/processing.py:156-179](), [python/unblob/cli.py:40](), [python/unblob/processing.py:498-600](), [python/unblob/processing.py:314-372]()

## Configuration System

The `ExtractionConfig` class controls all aspects of the extraction process:

```mermaid
classDiagram
    class ExtractionConfig {
        +Path extract_root
        +bool force_extract
        +int randomness_depth
        +bool randomness_plot
        +int max_depth
        +Iterable[str] skip_magic
        +Iterable[str] skip_extension
        +bool skip_extraction
        +int process_num
        +bool keep_extracted_chunks
        +str extract_suffix
        +str carve_suffix
        +Handlers handlers
        +DirectoryHandlers dir_handlers
        +int verbose
        +type[ProgressReporter] progress_reporter
        +get_extract_dir_for(Path) Path
        +get_carve_dir_for(Path) Path
    }
```

Key configuration parameters:
- `extract_root`: Base directory where all extracted content will be stored.
- `max_depth`: Maximum recursion depth for nested extractions (default: 10) [python/unblob/processing.py:23]().
- `skip_magic` and `skip_extension`: Lists of file types to skip based on magic or extension [python/unblob/processing.py:26-27]().
- `process_num`: Number of worker processes for parallel processing (default: CPU count) [python/unblob/processing.py:24]().
- `handlers` and `dir_handlers`: Registered format handlers [python/unblob/processing.py:102-103]().
- `keep_extracted_chunks`: Controls whether to retain extracted chunks after processing [python/unblob/processing.py:100]().

Sources: [python/unblob/processing.py:85-117](), [tests/test_processing.py:27-35](), [python/unblob/processing.py:23-27]()

## Main Processing Flow

The main entry point for the Processing Engine is the `process_file` function:

```mermaid
flowchart TD
    Start["process_file called"] --> ValidateInput["Validate input file"]
    ValidateInput --> PrepDirs["Prepare extraction directories"]
    PrepDirs --> CreateTask["Create initial task"]
    CreateTask --> ProcessTask["_process_task"]
    ProcessTask --> Pool["Create worker pool"]
    Pool --> ProcessFiles["Process files recursively"]
    ProcessFiles --> Generate["Generate extraction reports"]
    Generate --> WriteReport["Write JSON report (optional)"]
    WriteReport --> End["Return ProcessResult"]
```

Sources: [python/unblob/processing.py:120-153](), [tests/test_processing.py:33-35]()

## Task Processing

Tasks are processed through a multi-step pipeline. The `Processor` class orchestrates the metadata extraction and dispatches to specific task handlers.

```mermaid
flowchart TD
    Task["unblob.models:Task"] --> Processor["unblob.processing:Processor.process_task"]
    Processor --> Analysis["Basic analysis (stat, magic, hash)"]
    Analysis --> Decision{"File type?"}
    
    Decision -->|"File"| FileProcess["unblob.processing:_FileTask.process"]
    Decision -->|"Directory"| DirProcess["unblob.processing:_DirectoryTask.process"]
    Decision -->|"Special/Skip"| End
    
    FileProcess --> SearchChunks["unblob.finder:search_chunks"]
    SearchChunks --> ProcessChunks["Process chunks"]
    ProcessChunks --> CarveExtract["Carve and extract chunks"]
    
    DirProcess --> MultiFileCheck["Check for multi-file scenarios"]
    MultiFileCheck --> ExtractMulti["Extract multi-files"]
    ExtractMulti --> ProcessChildren["Process child files/directories"]
    
    CarveExtract --> End
    ProcessChildren --> End
    
    End["unblob.models:TaskResult"]
```

Sources: [python/unblob/processing.py:230-311](), [python/unblob/processing.py:314-372](), [python/unblob/processing.py:498-600]()

## File Task Processing

The `_FileTask` class handles individual files through the following workflow:

1.  **Memory Mapping**: Opens the file using `unblob.file_utils:File` which utilizes `mmap` for efficient access [python/unblob/file_utils.py:46-72]().
2.  **Chunk Identification**: Uses `search_chunks` to find valid file format headers [python/unblob/finder.py:130-186]().
3.  **Filtering**: Executes `remove_inner_chunks` to eliminate nested matches [python/unblob/processing.py:123-155]().
4.  **Gap Analysis**: Calls `calculate_unknown_chunks` to identify regions between valid formats [python/unblob/processing.py:158-182]().
5.  **Extraction**: If not skipped, it carves chunks into separate files and invokes the associated `Handler.extract` method [python/unblob/models.py:185-194]().

Sources: [python/unblob/processing.py:498-600](), [python/unblob/file_utils.py:46-72](), [python/unblob/finder.py:130-186]()

## Directory Task Processing

The `_DirectoryTask` class handles directory processing, primarily focusing on `MultiFile` scenarios where a single archive or filesystem is spread across multiple files (e.g., split ZIPs or multi-part images).

```mermaid
flowchart TD
    Start["_DirectoryTask.process"] --> ScanHandlers["Scan with DirectoryHandlers"]
    ScanHandlers --> MultiFiles["Identify multi-file scenarios"]
    MultiFiles --> CheckConflicts["Check for conflicting matches"]
    CheckConflicts --> ExtractMulti["Extract multi-files"]
    ExtractMulti --> FixPermissions["Fix permissions/symlinks"]
    FixPermissions --> ProcessExtracted["Process extracted directories"]
    ProcessExtracted --> ProcessRegular["Process regular files"]
    ProcessRegular --> End["Return results"]
```

Sources: [python/unblob/processing.py:314-462](), [python/unblob/models.py:253-264]()

## Chunk Management

The Processing Engine implements several algorithms for managing chunks:

| Algorithm | Purpose | File Pointer |
|-----------|---------|--------------|
| `remove_inner_chunks` | Eliminates chunks that are fully contained within other chunks. | [python/unblob/processing.py:123-155]() |
| `calculate_unknown_chunks` | Identifies regions of data not matched by any handler. | [python/unblob/processing.py:158-182]() |
| `process_patterns` | Identifies padding regions (areas filled with a repeating byte). | [python/unblob/processing.py:464-495]() |
| `calculate_randomness` | Computes Shannon entropy and Chi-squared probability for unknown chunks. | [python/unblob/processing.py:602-615]() |

Sources: [python/unblob/processing.py:123-182](), [python/unblob/processing.py:464-495](), [python/unblob/processing.py:602-615]()

## Parallel Processing

The Processing Engine uses a worker pool model for parallel processing. It distinguishes between a `SinglePool` (sequential) and a `MultiPool` (parallel using `multiprocessing`).

- **SinglePool**: Used when `process_num` is 1.
- **MultiPool**: Used when `process_num` > 1. It utilizes a process pool to distribute tasks across CPU cores.

Sources: [python/unblob/processing.py:156-179](), [tests/test_processing.py:192-196]()

## Sandboxing

The Processing Engine runs within a security sandbox to control file system access. This is particularly important when running external extraction commands.

- **Sandbox**: Orchestrates the environment.
- **AccessFS**: Defines the rules for what paths the process can read or write [python/unblob/sandbox.py:20]().
- **Landlock**: (Linux only) Uses the Landlock LSM to enforce these rules at the kernel level.

Sources: [python/unblob/sandbox.py:20-77](), [tests/test_cli.py:7-8]()

## Randomness Analysis

For unknown chunks, the Processing Engine can calculate entropy to identify potentially encrypted or compressed data. This is handled by the `calculate_randomness` function, which leverages Rust-implemented math tools for performance.

- **Shannon Entropy**: Measures the predictability of the data.
- **Chi-Square**: Statistical test for randomness.
- **Plotting**: Uses `plotext` to generate a visual entropy chart if `randomness_plot` is enabled.

Sources: [python/unblob/processing.py:602-615](), [python/unblob/report.py:206-226](), [pyproject.toml:18]()

## Error Handling and Reporting

The Processing Engine has a comprehensive reporting system built on Pydantic models.

- `ProcessResult`: The top-level container for all results [python/unblob/models.py:55]()
- `TaskResult`: Contains reports for a specific file or directory [python/unblob/models.py:65]()
- `Report`: Base class for all report types (Stat, Magic, Hash, Chunk, etc.) [python/unblob/report.py:24]()

Sources: [python/unblob/models.py:55-68](), [python/unblob/report.py:18-24](), [tests/test_models.py:129-215]()

## Summary

The Processing Engine serves as the central orchestrator for unblob, managing the entire extraction workflow from initial file analysis to recursive processing of extracted content. It leverages multiple specialized components like the Finder for chunk identification, Handlers for format recognition, and Extractors for content extraction, all while maintaining security through sandboxing and providing comprehensive reporting.

---

# Page: File Utilities

# File Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/report.py](python/unblob/report.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/integration/archive/rar/encrypted/__output__/cherry_encrypted.rar_extract/46-686.unknown](tests/integration/archive/rar/encrypted/__output__/cherry_encrypted.rar_extract/46-686.unknown)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_extractor.py](tests/test_extractor.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_iter_utils.py](tests/test_iter_utils.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



The File Utilities module provides essential tools for safe and efficient file operations within the `unblob` system. This module focuses on handling binary data safely, providing mechanisms to prevent path traversal attacks, efficiently read and manipulate binary data via memory-mapped files, and structured parsing of binary headers.

## Overview

The File Utilities module serves as the foundation for all file operations in `unblob`, offering:

- **Memory-mapped file access**: Efficient binary data handling via the `File` class.
- **Structured Parsing**: C-like struct parsing with endianness awareness via `StructParser`.
- **Path Traversal Protection**: Security mechanisms to prevent malicious files from writing outside the extraction directory.
- **FileSystem Abstraction**: A high-level interface for sandboxed filesystem operations.
- **Endianness Utilities**: Tools for detecting and converting integers across different byte orders.

```mermaid
graph TD
    subgraph "unblob System"
        ProcessingEngine["processing.py"]
        Models["models.py"]
        Extractors["extractor.py"]
    end

    subgraph "File Utilities (file_utils.py)"
        FileClass["class File"]
        StructParserClass["class StructParser"]
        FileSystemClass["class FileSystem"]
        IntConversion["convert_int* functions"]
        PathSafety["is_safe_path()"]
    end

    ProcessingEngine -->|creates| FileClass
    Models -->|uses| StructParserClass
    Extractors -->|uses| FileSystemClass
    PathSafety -->|secures| FileSystemClass
```

Sources: [python/unblob/file_utils.py:1-31](), [python/unblob/models.py:32-68]()

## Core Components

### File Class

The `File` class extends `mmap.mmap` to provide a memory-mapped file interface. This allows `unblob` to handle large binary blobs efficiently by mapping them into the process's virtual memory space rather than reading them entirely into RAM.

| Method | Description |
| :--- | :--- |
| `from_bytes(content)` | Creates a `File` object from a `bytes` or `bytearray` object [python/unblob/file_utils.py:50-58](). |
| `from_path(path, access)` | Maps a file from disk into memory. Raises `ValueError` if the file is empty [python/unblob/file_utils.py:60-72](). |
| `seek(pos, whence)` | Navigates the file pointer. Raises `SeekError` on invalid offsets [python/unblob/file_utils.py:74-79](). |
| `readable() / writable()` | Checks access permissions of the mapping [python/unblob/file_utils.py:90-94](). |

Sources: [python/unblob/file_utils.py:46-101](), [tests/test_file_utils.py:105-116]()

### StructParser

`StructParser` uses the `dissect.cstruct` library to parse binary data into Python objects based on C struct definitions. This is heavily used by Handlers to interpret file headers.

```mermaid
sequenceDiagram
    participant H as Handler
    participant SP as StructParser
    participant F as File
    H->>SP: parse("header_name", file, Endian.BIG)
    SP->>F: seek(current_pos)
    SP->>F: read(struct_size)
    F-->>SP: raw_bytes
    SP-->>H: Parsed Object (attributes = struct fields)
```

Sources: [python/unblob/file_utils.py:17-18](), [tests/test_file_utils.py:117-136]()

### FileSystem Class

The `FileSystem` class provides a high-level API for file operations during extraction. It acts as a security layer, ensuring that all operations (mkdir, symlink, write) stay within the designated `root` directory.

- **Carving**: The `carve` method extracts a specific range of bytes from a `File` object into a new file on disk [python/unblob/file_utils.py:441-458]().
- **Link Safety**: It provides `create_symlink` and `create_hardlink` which validate targets against path traversal [python/unblob/file_utils.py:521-574]().
- **Lost+Found**: If a path is determined to be unsafe (traversal attempt), the `FileSystem` can redirect the file to a `lost+found` directory using `make_lost_and_found_path` to prevent extraction failure while maintaining security [python/unblob/file_utils.py:635-646]().

Sources: [python/unblob/file_utils.py:394-670](), [tests/test_file_utils.py:394-670]()

## Safety and Path Handling

### Path Traversal Prevention

The `is_safe_path` function is the core of `unblob`'s path security. it resolves the requested path and checks if it remains a child of the base directory.

```python
def is_safe_path(basedir: Path, path: Path) -> bool:
    try:
        basedir.joinpath(path).resolve().relative_to(basedir.resolve())
    except ValueError:
        return False
    return True
```

Sources: [python/unblob/file_utils.py:34-39](), [tests/test_file_utils.py:52-70]()

### Symlink Fixups

During extraction, `unblob` often encounters malicious or broken symlinks. The `fix_symlink` function (used in `extractor.py`) attempts to normalize these links:
1. It resolves absolute links relative to the extraction root [python/unblob/extractor.py:102-126]().
2. It removes links that attempt to traverse above the extraction root [python/unblob/extractor.py:168-180]().
3. It logs `PathTraversalProblem` or `LinkExtractionProblem` when issues are found [python/unblob/report.py:24-30]().

Sources: [python/unblob/extractor.py:102-180](), [tests/test_extractor.py:71-201]()

## Integer and Data Utilities

### Endianness and Conversion

The `Endian` enum defines `LITTLE` (`<`) and `BIG` (`>`) byte orders [python/unblob/file_utils.py:125-128](). The module provides several conversion functions:

- **Fixed-width**: `convert_int8`, `convert_int16`, `convert_int32`, `convert_int64` [python/unblob/file_utils.py:153-183]().
- **Variable-length**: `decode_multibyte_integer` handles integers where the 8th bit of each byte indicates if more bytes follow (common in formats like SquashFS) [python/unblob/file_utils.py:192-209]().

### Iteration Tools

- **`iterate_patterns`**: Efficiently searches for byte patterns in a `File` using a sliding window to handle patterns that straddle chunk boundaries [python/unblob/file_utils.py:211-255]().
- **`iterbits`**: Provides bit-wise iteration over a file in little-endian mode [python/unblob/file_utils.py:130-136]().
- **`round_up` / `round_down`**: Aligns sizes to specified boundaries (e.g., block size alignment) [python/unblob/file_utils.py:143-150]().

Sources: [python/unblob/file_utils.py:125-255](), [tests/test_file_utils.py:72-98]()

---

# Page: Handlers

# Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/handlers.md](docs/handlers.md)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [python/unblob/handlers/__init__.py](python/unblob/handlers/__init__.py)
- [python/unblob/handlers/archive/moxa/frm.py](python/unblob/handlers/archive/moxa/frm.py)
- [python/unblob/handlers/archive/tesla/sbfh.py](python/unblob/handlers/archive/tesla/sbfh.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/handlers/archive/test_frm.py](tests/handlers/archive/test_frm.py)
- [tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm](tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt)
- [tests/integration/archive/tesla/sbfh/__input__/.gitkeep](tests/integration/archive/tesla/sbfh/__input__/.gitkeep)
- [tests/integration/archive/tesla/sbfh/__output__/.gitkeep](tests/integration/archive/tesla/sbfh/__output__/.gitkeep)
- [tests/test_cleanup.py](tests/test_cleanup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_finder.py](tests/test_finder.py)
- [tests/test_handlers.py](tests/test_handlers.py)
- [uv.lock](uv.lock)

</details>



Handlers are the core component of the unblob system responsible for detecting and identifying specific file format signatures within binary blobs. Each handler specializes in recognizing a particular file format and determining its exact boundaries within a larger file.

## Handler Architecture

The handler system uses an inheritance-based architecture with base classes defining common interfaces. The primary registry of active handlers is defined in `BUILTIN_HANDLERS` [python/unblob/handlers/__init__.py:70-158]().

### Base Classes

*   **`Handler`**: The base class for all handlers. It defines the core interface, including the `calculate_chunk` method [tests/test_cli.py:37-44]().
*   **`StructHandler`**: A specialized handler for formats with well-defined binary structures, often utilizing `dissect-cstruct` for parsing [pyproject.toml:12-12]().
*   **`DirectoryHandler`**: Used for formats that represent collections of files, such as multi-volume archives [tests/test_cli.py:50-56]().

### Relationship Diagram

The following diagram bridges the high-level categories to the specific code entities found in the registry.

```mermaid
graph TD
    subgraph "Registry: BUILTIN_HANDLERS"
        direction LR
        Archive["Archive Handlers"]
        Compression["Compression Handlers"]
        Filesystem["Filesystem Handlers"]
    end

    subgraph "Code Entity Space"
        Archive --> TarUstarHandler["tar.TarUstarHandler"]
        Archive --> ZIPHandler["ziparchive.ZIPHandler"]
        Archive --> SevenZipHandler["sevenzip.SevenZipHandler"]
        
        Compression --> BZip2Handler["bzip2.BZip2Handler"]
        Compression --> GZIPHandler["gzip.GZIPHandler"]
        Compression --> XZHandler["xz.XZHandler"]
        
        Filesystem --> EXTHandler["extfs.EXTHandler"]
        Filesystem --> SquashFSv4LEHandler["squashfs.SquashFSv4LEHandler"]
        Filesystem --> UBIHandler["ubi.UBIHandler"]
    end

    subgraph "Multi-File Logic"
        DirHandlers["BUILTIN_DIR_HANDLERS"]
        DirHandlers --> MultiVolumeSevenZipHandler["sevenzip.MultiVolumeSevenZipHandler"]
    end
```

Sources: [python/unblob/handlers/__init__.py:70-164](), [tests/test_cli.py:37-62]()

## Pattern Matching and Detection

Handlers define detection patterns using `HexString`, `Regex`, or `Glob` objects [tests/test_cli.py:39-52](). These patterns are compiled into a high-performance **Hyperscan** database for rapid scanning [tests/test_finder.py:77-91]().

1.  **Scanning**: The `search_chunks` function uses the Hyperscan database to find potential matches [tests/test_finder.py:6-7]().
2.  **Validation**: When a pattern matches, the corresponding handler's `calculate_chunk` method is called to verify the structure and determine the `ValidChunk` boundaries [tests/test_finder.py:15-17]().
3.  **Refinement**: Handlers can adjust for offsets where the signature might not be at the very start of the structure using `PATTERN_MATCH_OFFSET` [tests/test_finder.py:24-24]().

```mermaid
sequenceDiagram
    participant Finder as "finder.search_chunks"
    participant DB as "Hyperscan DB"
    participant H as "Handler Implementation"
    participant F as "File (Memory Mapped)"

    Finder->>DB: Scan for PATTERNS
    DB-->>Finder: Match at offset X
    Finder->>H: calculate_chunk(file, X)
    H->>F: Read headers/structures
    alt Valid Format
        H-->>Finder: Return ValidChunk(start, end)
    else Invalid/Corrupted
        H-->>Finder: Raise InvalidInputFormat / EOFError
    end
```

Sources: [tests/test_finder.py:6-54](), [tests/test_finder.py:112-218]()

## Handler Categories

The handlers are organized into three primary categories, each detailed in their respective child pages:

### Archive Handlers
Process formats that bundle multiple files together, including standard archives (TAR, ZIP, 7z) and vendor-specific firmware containers (D-Link, HP, Netgear, etc.).
For details, see [Archive Handlers](#2.3.1).

### Compression Handlers
Handle single-stream compression formats such as GZIP, BZIP2, XZ, and ZSTD. These handlers often manage concatenated streams and multi-volume sets.
For details, see [Compression Handlers](#2.3.2).

### Filesystem Handlers
Identify and enable the extraction of disk and flash filesystem images like SquashFS, JFFS2, UBIFS, and EXT4. These often rely on external utilities for full extraction.
For details, see [Filesystem Handlers](#2.3.3).

## External Dependencies

Many handlers require external command-line tools to perform the actual extraction. The `unblob` CLI can verify these dependencies using the `--show-external-dependencies` flag [tests/test_cli.py:86-105]().

Common runtime dependencies include:
*   `sevenzip`, `sasquatch`, `jefferson`, `ubi_reader` [package.nix:29-44]().
*   `arpy`, `pyfatfs`, `pyzstd`, `rarfile` (Python-based dependencies) [pyproject.toml:7-31]().

Sources: [pyproject.toml:7-31](), [package.nix:29-44](), [tests/test_cli.py:86-124]()

---

# Page: Archive Handlers

# Archive Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.semgrep/disallow-cstruct-size-shadowing.yml](.semgrep/disallow-cstruct-size-shadowing.yml)
- [docs/handlers.md](docs/handlers.md)
- [python/unblob/handlers/__init__.py](python/unblob/handlers/__init__.py)
- [python/unblob/handlers/archive/_safe_tarfile.py](python/unblob/handlers/archive/_safe_tarfile.py)
- [python/unblob/handlers/archive/ar.py](python/unblob/handlers/archive/ar.py)
- [python/unblob/handlers/archive/arc.py](python/unblob/handlers/archive/arc.py)
- [python/unblob/handlers/archive/arj.py](python/unblob/handlers/archive/arj.py)
- [python/unblob/handlers/archive/cab.py](python/unblob/handlers/archive/cab.py)
- [python/unblob/handlers/archive/cpio.py](python/unblob/handlers/archive/cpio.py)
- [python/unblob/handlers/archive/dlink/encrpted_img.py](python/unblob/handlers/archive/dlink/encrpted_img.py)
- [python/unblob/handlers/archive/dmg.py](python/unblob/handlers/archive/dmg.py)
- [python/unblob/handlers/archive/engeniustech/engenius.py](python/unblob/handlers/archive/engeniustech/engenius.py)
- [python/unblob/handlers/archive/hp/bdl.py](python/unblob/handlers/archive/hp/bdl.py)
- [python/unblob/handlers/archive/hp/ipkg.py](python/unblob/handlers/archive/hp/ipkg.py)
- [python/unblob/handlers/archive/moxa/frm.py](python/unblob/handlers/archive/moxa/frm.py)
- [python/unblob/handlers/archive/par2.py](python/unblob/handlers/archive/par2.py)
- [python/unblob/handlers/archive/rar.py](python/unblob/handlers/archive/rar.py)
- [python/unblob/handlers/archive/sevenzip.py](python/unblob/handlers/archive/sevenzip.py)
- [python/unblob/handlers/archive/stuffit.py](python/unblob/handlers/archive/stuffit.py)
- [python/unblob/handlers/archive/tar.py](python/unblob/handlers/archive/tar.py)
- [python/unblob/handlers/archive/tesla/sbfh.py](python/unblob/handlers/archive/tesla/sbfh.py)
- [python/unblob/handlers/archive/xiaomi/hdr.py](python/unblob/handlers/archive/xiaomi/hdr.py)
- [python/unblob/handlers/filesystem/cramfs.py](python/unblob/handlers/filesystem/cramfs.py)
- [python/unblob/handlers/filesystem/iso9660.py](python/unblob/handlers/filesystem/iso9660.py)
- [tests/handlers/archive/test_arj.py](tests/handlers/archive/test_arj.py)
- [tests/handlers/archive/test_frm.py](tests/handlers/archive/test_frm.py)
- [tests/handlers/archive/test_tar.py](tests/handlers/archive/test_tar.py)
- [tests/handlers/compression/test_xz.py](tests/handlers/compression/test_xz.py)
- [tests/handlers/filesystem/test_jffs2.py](tests/handlers/filesystem/test_jffs2.py)
- [tests/handlers/filesystem/test_squashfs.py](tests/handlers/filesystem/test_squashfs.py)
- [tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm](tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt)
- [tests/integration/archive/par2/__input__/foo.erofs.img.par2](tests/integration/archive/par2/__input__/foo.erofs.img.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol00+01.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol00+01.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol01+02.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol01+02.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol03+04.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol03+04.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol07+08.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol07+08.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol15+16.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol15+16.par2)
- [tests/integration/archive/par2/__input__/foo.erofs.img.vol31+20.par2](tests/integration/archive/par2/__input__/foo.erofs.img.vol31+20.par2)
- [tests/integration/archive/par2/__output__/.gitkeep](tests/integration/archive/par2/__output__/.gitkeep)
- [tests/integration/archive/tesla/sbfh/__input__/.gitkeep](tests/integration/archive/tesla/sbfh/__input__/.gitkeep)
- [tests/integration/archive/tesla/sbfh/__output__/.gitkeep](tests/integration/archive/tesla/sbfh/__output__/.gitkeep)
- [tests/test_unhex.py](tests/test_unhex.py)

</details>



Archive handlers are specialized components within the unblob system responsible for identifying and extracting content from archive file formats embedded in binary blobs. These handlers focus specifically on container formats that bundle multiple files together, as opposed to compression formats ([Compression Handlers](#2.3.2)) or filesystem images ([Filesystem Handlers](#2.3.3)).

## Purpose and Role

Archive handlers serve three primary functions:

1.  **Identifying archive formats** within binary data using signatures and pattern matching.
2.  **Validating the structure** of identified archive chunks through checksums and header verification.
3.  **Extracting contents** safely, handling path traversal protections and metadata reconstruction.

Sources: [python/unblob/handlers/archive/tar.py:103-132](), [python/unblob/handlers/archive/_safe_tarfile.py:146-180]()

## Architecture and Implementation

Archive handlers inherit from `StructHandler` (for fixed-structure formats) or `Handler`. They are registered in the `BUILTIN_HANDLERS` list [python/unblob/handlers/__init__.py:70-158](). Multi-volume archives are handled by `DirectoryHandlers` [python/unblob/handlers/__init__.py:160-165]().

### Code Entity Mapping

The following diagram bridges the archive format names to their specific implementation classes and extractor logic.

```mermaid
graph TD
    subgraph "Archive Handler Space"
        TH["TarUstarHandler"]
        ZH["ZIPHandler"]
        AH["ARJHandler"]
        HH["HDR1Handler"]
        SH["SevenZipHandler"]
    end

    subgraph "Logic Entities"
        TE["TarExtractor"]
        SE["SafeTarFile"]
        GE["HDRExtractor"]
        CE["Command (7z/unzip)"]
    end

    TH -->|"uses"| TE
    TE -->|"wraps"| SE
    HH -->|"uses"| GE
    ZH -->|"uses"| CE
    SH -->|"uses"| CE
    AH -->|"implements"| AH_VAL["_read_arj_main_header"]
```
Sources: [python/unblob/handlers/archive/tar.py:132-178](), [python/unblob/handlers/archive/arj.py:113-113](), [python/unblob/handlers/archive/xiaomi/hdr.py:175-175](), [python/unblob/handlers/__init__.py:113-130]()

## Standard Archive Formats

### TAR (Tape Archive)
The TAR handler supports Unix and USTAR variants. It uses a custom `SafeTarFile` wrapper to mitigate security risks associated with the standard library's `tarfile` module.

*   **Validation**: Calculates both signed and unsigned checksums of the 512-byte header [python/unblob/handlers/archive/tar.py:140-170]().
*   **Safety**: `SafeTarFile` explicitly checks for path traversal attempts [python/unblob/handlers/archive/_safe_tarfile.py:156-162]() and converts absolute paths to relative ones [python/unblob/handlers/archive/_safe_tarfile.py:147-153]().
*   **Padding**: Correctly identifies the end of the archive by looking for the end-of-archive marker (two zero blocks) and subsequent padding [python/unblob/handlers/archive/tar.py:75-93]().

### ARJ
The ARJ handler performs deep validation of the header size and internal checksums.
*   **Validation**: It reads the main header and verifies the CRC [tests/handlers/archive/test_arj.py:71-80]().
*   **Constraints**: Validates that header sizes are within expected bounds (e.g., not exceeding 2600 bytes) [tests/handlers/archive/test_arj.py:51-69]().

## Vendor-Specific Formats

Unblob includes specialized handlers for firmware archives from various vendors.

| Handler | Vendor | Description |
| :--- | :--- | :--- |
| `HDR1Handler` / `HDR2Handler` | Xiaomi | Firmware files with custom headers, CRC32, and blob offsets [python/unblob/handlers/archive/xiaomi/hdr.py:177-209](). |
| `MoxaFRMHandler` | Moxa | FRM firmware archives [python/unblob/handlers/archive/moxa/frm.py:18-18](). |
| `HPBDLHandler` | HP | BDL bundle format [python/unblob/handlers/__init__.py:109-109](). |
| `NetgearCHKHandler` | Netgear | CHK firmware format [python/unblob/handlers/__init__.py:96-96](). |
| `SBFHHandler` | Tesla | Wall Connector SBFH archive format [python/unblob/handlers/__init__.py:157-157](). |

### Example: Xiaomi HDR Implementation
The Xiaomi HDR handler uses a `HDRExtractor` that parses a list of blob offsets [python/unblob/handlers/archive/xiaomi/hdr.py:113-115](). It then iterates through each blob, validates its specific `blob_header_t` [python/unblob/handlers/archive/xiaomi/hdr.py:118-123](), and carves the data into the output directory [python/unblob/handlers/archive/xiaomi/hdr.py:108-108]().

## Data Flow: Archive Extraction

```mermaid
sequenceDiagram
    participant P as Processing Engine
    participant H as Archive Handler
    participant SP as StructParser
    participant E as Extractor
    participant FS as FileSystem/SafeWrapper

    P->>H: calculate_chunk(file, offset)
    H->>SP: parse(HEADER_STRUCT)
    SP-->>H: header_data
    H->>H: validate_checksums()
    H-->>P: ValidChunk(start, end)
    P->>E: extract(inpath, outdir)
    E->>FS: extractall()
    FS->>FS: check_path_safety()
    FS-->>P: ExtractResult(reports)
```
Sources: [python/unblob/handlers/archive/tar.py:134-175](), [python/unblob/handlers/archive/xiaomi/hdr.py:104-109](), [python/unblob/handlers/archive/_safe_tarfile.py:113-120]()

## Multi-Volume Archives
Some archive formats span multiple files. These are handled by `DirectoryHandlers` which operate on a directory level rather than a single blob chunk.
*   **7-Zip**: `MultiVolumeSevenZipHandler` [python/unblob/handlers/__init__.py:161-161]().
*   **Gzip**: `MultiVolumeGzipHandler` [python/unblob/handlers/__init__.py:162-162]().
*   **PAR2**: `MultiVolumePAR2Handler` [python/unblob/handlers/__init__.py:163-163]().

Sources: [python/unblob/handlers/__init__.py:160-165]()

---

# Page: Compression Handlers

# Compression Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/handlers/compression/_ucl.py](python/unblob/handlers/compression/_ucl.py)
- [python/unblob/handlers/compression/gzip.py](python/unblob/handlers/compression/gzip.py)
- [python/unblob/handlers/compression/qnx_deflate.py](python/unblob/handlers/compression/qnx_deflate.py)
- [tests/handlers/compression/test_bzip2.py](tests/handlers/compression/test_bzip2.py)
- [tests/handlers/compression/test_compress.py](tests/handlers/compression/test_compress.py)
- [tests/handlers/compression/test_ucl.py](tests/handlers/compression/test_ucl.py)
- [tests/integration/compression/bzip2/__input__/multiblock.bzip2](tests/integration/compression/bzip2/__input__/multiblock.bzip2)
- [tests/integration/compression/qnx_deflate/lzo_compression/__input__/lorem_ipsum.deflated](tests/integration/compression/qnx_deflate/lzo_compression/__input__/lorem_ipsum.deflated)
- [tests/integration/compression/qnx_deflate/lzo_compression/__output__/lorem_ipsum.deflated_extract/lorem_ipsum.uncompressed](tests/integration/compression/qnx_deflate/lzo_compression/__output__/lorem_ipsum.deflated_extract/lorem_ipsum.uncompressed)
- [tests/integration/compression/qnx_deflate/ucl_compression/__input__/lorem_ipsum_ulc.deflated](tests/integration/compression/qnx_deflate/ucl_compression/__input__/lorem_ipsum_ulc.deflated)
- [tests/integration/compression/qnx_deflate/ucl_compression/__output__/lorem_ipsum_ulc.deflated_extract/lorem_ipsum_ulc.uncompressed](tests/integration/compression/qnx_deflate/ucl_compression/__output__/lorem_ipsum_ulc.deflated_extract/lorem_ipsum_ulc.uncompressed)

</details>



This page documents the compression handler subsystem of unblob, which is responsible for identifying and extracting compressed data from binary blobs. Compression handlers are a specific type of format handler that deal with compression-only formats (as opposed to archive formats covered in [Archive Handlers](2.3.1) or filesystem formats covered in [Filesystem Handlers](2.3.3)).

## Overview

Compression handlers identify and extract data compressed with various compression algorithms. They are a critical component of unblob's ability to analyze firmware images, which often contain compressed sections to reduce storage requirements. 

Unlike archive formats that may contain multiple files, compression formats typically represent a single compressed data stream. The primary challenge for compression handlers is accurately determining the boundaries of compressed data, especially for formats that don't have explicit end markers.

```mermaid
graph TD
    subgraph "Handler Hierarchy"
        BaseHandler["Handler (Base Class)"]
        StructHandler["StructHandler"]
        DirectoryHandler["DirectoryHandler"]
        
        BaseHandler -->|extends| StructHandler
        BaseHandler -->|extends| DirectoryHandler
    end
    
    subgraph "Compression Handlers"
        BZip2Handler["BZip2Handler"]
        GZipHandler["GZipHandler"]
        UnixCompressHandler["UnixCompressHandler"]
        QNXDeflateHandler["QNXDeflateHandler"]
        MultiVolumeGzipHandler["MultiVolumeGzipHandler"]
    end
    
    StructHandler -->|implemented by| QNXDeflateHandler
    BaseHandler -->|implemented by| BZip2Handler
    BaseHandler -->|implemented by| GZipHandler
    BaseHandler -->|implemented by| UnixCompressHandler
    DirectoryHandler -->|implemented by| MultiVolumeGzipHandler
```

Sources: [python/unblob/handlers/compression/qnx_deflate.py:67-67](), [python/unblob/handlers/compression/gzip.py:106-106](), [python/unblob/handlers/compression/gzip.py:192-192](), [tests/handlers/compression/test_bzip2.py:4-4](), [tests/handlers/compression/test_compress.py:4-4]()

## Compression Handler Workflow

Compression handlers follow a standard workflow for identifying and extracting compressed data. Most utilize the `calculate_chunk` method to determine the exact end of a stream by either parsing headers or performing a dry-run decompression.

```mermaid
sequenceDiagram
    participant Finder as "ChunkFinder"
    participant Handler as "CompressionHandler"
    participant File as "File"
    participant Extractor as "Extractor"
    
    Finder->>Handler: calculate_chunk(file, offset)
    Handler->>File: read/seek to find boundaries
    Note over Handler, File: Some handlers (GZIP) use SingleMemberGzipReader
    Note over Handler, File: Some handlers (QNX) parse filehdr_t
    Handler-->>Finder: ValidChunk(start, end)
    Finder->>Extractor: extract(inpath, outdir)
    Extractor->>File: Write decompressed content
```

Sources: [python/unblob/handlers/compression/qnx_deflate.py:89-101](), [python/unblob/handlers/compression/gzip.py:169-189](), [tests/handlers/compression/test_bzip2.py:179-185]()

## Supported Compression Formats

The following compression formats are supported by unblob:

| Handler Class | Magic / Pattern | Algorithm | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `BZip2Handler` | `BZ` | BZip2 | Handles bit-shifted end markers [tests/handlers/compression/test_bzip2.py:6-12]() |
| `GZIPHandler` | `1F 8B 08` | DEFLATE | Uses `SingleMemberGzipReader` [python/unblob/handlers/compression/gzip.py:112-156]() |
| `UnixCompressHandler` | `1F 9D` | LZW | Custom `unlzw` implementation [tests/handlers/compression/test_compress.py:4-33]() |
| `QNXDeflateHandler` | `iwlyfmbp` | LZO / UCL | Block-based compression [python/unblob/handlers/compression/qnx_deflate.py:67-84]() |
| `XZHandler` | `FD 37 7A 58 5A 00` | LZMA2 | Container format |

Sources: [python/unblob/handlers/compression/qnx_deflate.py:71-72](), [python/unblob/handlers/compression/gzip.py:112-119](), [tests/handlers/compression/test_bzip2.py:6-7](), [tests/handlers/compression/test_compress.py:11-11]()

## BZip2 Handler

The BZip2 handler is designed to handle the complexity of block-based compression where markers might not be byte-aligned.

### Key Implementation Details
- **Magic**: Starts with `BZ` followed by `h` and a digit (1-9) representing block size [tests/handlers/compression/test_bzip2.py:6-7]().
- **Stream Recovery**: The handler can identify the end of a stream even if followed by garbage or multiple concatenated streams [tests/handlers/compression/test_bzip2.py:78-106]().
- **Bit-Alignment**: It accounts for the `STREAM_END_MAGIC` being bit-shifted (up to 7 bits) within the final byte [tests/handlers/compression/test_bzip2.py:50-65]().

Sources: [tests/handlers/compression/test_bzip2.py:1-211]()

## QNX Deflate Handler

The `QNXDeflateHandler` handles compressed files from Blackberry QNX systems. These files use a block-based format with either LZO or UCL algorithms.

### Data Structures
The handler uses `StructParser` with C-style definitions to navigate the compressed blocks:
- `filehdr_t`: Main file header containing signature, uncompressed size (`usize`), and compression type (`cmptype`) [python/unblob/handlers/compression/qnx_deflate.py:26-32]().
- `cmphdr_t`: Header for each compressed block containing offsets to the `next` block and sizes [python/unblob/handlers/compression/qnx_deflate.py:34-39]().

### Extraction Flow
The `QNXDeflateExtractor` determines the algorithm based on the `cmptype` field:
- `cmptype == 0`: Uses `LZOCompressor` [python/unblob/handlers/compression/qnx_deflate.py:57-57]().
- `cmptype != 0`: Uses `UCLDecompressor` [python/unblob/handlers/compression/qnx_deflate.py:57-57]().

```mermaid
flowchart TD
    A["QNXDeflateExtractor.extract"] --> B["Read filehdr_t"]
    B --> C{"cmptype == 0?"}
    C -- Yes --> D["LZOCompressor"]
    C -- No --> E["UCLDecompressor"]
    D --> F["Loop: Read cmphdr_t"]
    E --> F
    F --> G["Read compressed_part"]
    G --> H["Write decompressed to FileSystem"]
    H --> I{"cmphdr.next == 0?"}
    I -- No --> F
    I -- Yes --> J["Return ExtractResult"]
```

Sources: [python/unblob/handlers/compression/qnx_deflate.py:49-64](), [python/unblob/handlers/compression/qnx_deflate.py:25-45]()

## UCL Decompressor

Unblob includes a pure-Python implementation of the UCL decompression algorithm (NRV2B mode), as it is often used in embedded systems and QNX environments.

### Implementation Details
- **BitReader**: A helper class that manages bit-level access to the compressed byte stream [python/unblob/handlers/compression/_ucl.py:4-30]().
- **Literal Runs**: Processes raw bytes when the control bit is 1 [python/unblob/handlers/compression/_ucl.py:39-42]().
- **Match Decoding**: Decodes match offsets and lengths using variable-length bit sequences [python/unblob/handlers/compression/_ucl.py:44-71]().
- **End Marker**: The stream terminates when the decoded `match_offset` equals `0xFFFFFFFF` [python/unblob/handlers/compression/_ucl.py:105-106]().

Sources: [python/unblob/handlers/compression/_ucl.py:1-114](), [tests/handlers/compression/test_ucl.py:1-98]()

## GZip Handler

The GZip handler provides robust extraction for single and multi-volume GZip streams.

### Single Member Handling
The handler uses `SingleMemberGzipReader` to ensure it stops reading immediately at the end of a single GZip member. This prevents `BadGzipFile` errors when GZip streams are followed by trailing garbage or other non-GZip data [python/unblob/handlers/compression/gzip.py:10-16]().

### Multi-Volume Support
The `MultiVolumeGzipHandler` identifies volumes based on a glob pattern `*.gz.*` [python/unblob/handlers/compression/gzip.py:196-196](). It uses `MultiGZIPExtractor` which leverages `7z` to concatenate and extract the multi-part archive [python/unblob/handlers/compression/gzip.py:94-103]().

### Metadata Extraction
The handler can extract the original filename embedded in the GZip header if the `FLAG_NAME` bit is set [python/unblob/handlers/compression/gzip.py:57-82]().

Sources: [python/unblob/handlers/compression/gzip.py:1-214]()

## Unix Compress Handler

The `UnixCompressHandler` identifies the legacy LZW-based `.Z` format.

### Validation and Chunking
- **Header**: Validates the 3-byte header (`1F 9D`) and the modes/flags byte [tests/handlers/compression/test_compress.py:11-27]().
- **unlzw**: A dry-run decompression function used to calculate the exact size of the compressed stream. It validates code sizes (9-16 bits) and detects corruption [tests/handlers/compression/test_compress.py:30-64]().

Sources: [tests/handlers/compression/test_compress.py:1-65]()

---

# Page: Filesystem Handlers

# Filesystem Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/unblob/handlers/archive/qnap/_qnap.py](python/unblob/handlers/archive/qnap/_qnap.py)
- [python/unblob/handlers/archive/qnap/qnap_nas.py](python/unblob/handlers/archive/qnap/qnap_nas.py)
- [python/unblob/handlers/archive/qnap/qnap_networking.py](python/unblob/handlers/archive/qnap/qnap_networking.py)
- [python/unblob/handlers/filesystem/android/erofs.py](python/unblob/handlers/filesystem/android/erofs.py)
- [python/unblob/handlers/filesystem/extfs.py](python/unblob/handlers/filesystem/extfs.py)
- [python/unblob/handlers/filesystem/squashfs.py](python/unblob/handlers/filesystem/squashfs.py)
- [python/unblob/handlers/filesystem/ufs.py](python/unblob/handlers/filesystem/ufs.py)
- [python/unblob/handlers/filesystem/yaffs.py](python/unblob/handlers/filesystem/yaffs.py)
- [tests/handlers/filesystem/test_extfs.py](tests/handlers/filesystem/test_extfs.py)
- [tests/handlers/filesystem/test_romfs.py](tests/handlers/filesystem/test_romfs.py)
- [tests/integration/archive/qnap/qnap_networking/__input__/sample.img](tests/integration/archive/qnap/qnap_networking/__input__/sample.img)
- [tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted](tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted)
- [tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed](tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed)
- [tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed_extract/testfile.txt](tests/integration/archive/qnap/qnap_networking/__output__/sample.img_extract/sample.img.decrypted_extract/gzip.uncompressed_extract/testfile.txt)
- [tests/integration/filesystem/android/erofs/__input__/foo_zero_build_time_nsec.erofs.img](tests/integration/filesystem/android/erofs/__input__/foo_zero_build_time_nsec.erofs.img)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/bar.txt](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/bar.txt)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/notes/apple.pdf](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/1024-5120.erofs_extract/notes/apple.pdf)
- [tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/5120-6144.padding](tests/integration/filesystem/android/erofs/__output__/foo_padding.erofs.img_extract/5120-6144.padding)
- [tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/bar.txt](tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/bar.txt)
- [tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/notes/apple.pdf](tests/integration/filesystem/android/erofs/__output__/foo_zero_build_time_nsec.erofs.img_extract/notes/apple.pdf)
- [tests/integration/filesystem/extfs/__input__/clusterfuzz-testcase-minimized-search_chunks_fuzzer-5641994765664256](tests/integration/filesystem/extfs/__input__/clusterfuzz-testcase-minimized-search_chunks_fuzzer-5641994765664256)
- [tests/integration/filesystem/ufs/solaris_ufs1/__input__/solaris_ufs1_min.img](tests/integration/filesystem/ufs/solaris_ufs1/__input__/solaris_ufs1_min.img)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/empty_file](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/empty_file)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/foo.txt](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/foo.txt)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/apple/apple1](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/apple/apple1)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/orange/orange1](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/fruits/orange/orange1)
- [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/symlink_foo](tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/symlink_foo)

</details>



## Purpose and Overview

Filesystem handlers in unblob are specialized components responsible for identifying and extracting data from filesystem formats encountered within binary blobs. These handlers implement the detection logic for various filesystem formats like SquashFS, JFFS2, ExtFS, and others. They form part of the larger handler system that identifies different types of embedded data structures in firmware images and other binary files.

For information about other types of handlers such as archive formats or compression formats, see 2.3.1 Archive Handlers and 2.3.2 Compression Handlers.

## Architecture

Filesystem handlers fit into the unblob architecture as a specific category of format handlers used by the core processing engine to identify and extract filesystem data.

### Component Relationship Diagram
Title: Filesystem Handler Architecture and Data Flow
```mermaid
graph TD
    subgraph "Core Processing Flow"
        ProcessFile["process_file"]
        Finder["Chunk Finder"]
        ExtractionEngine["Extraction Engine"]
        
        ProcessFile -->|uses| Finder
        ProcessFile -->|uses| ExtractionEngine
    end
    
    subgraph "Handler System"
        Handlers["Handlers"]
        FilesystemHandlers["Filesystem Handlers"]
        
        Handlers -->|includes| FilesystemHandlers
    end
    
    subgraph "Filesystem Handler Entities"
        SquashFS["_SquashFSBase"]
        EXTFS["EXTHandler"]
        YAFFS["YAFFSHandler"]
        EROFS["EROFSHandler"]
        UFS["UFSHandler"]
        
        FilesystemHandlers --> SquashFS
        FilesystemHandlers --> EXTFS
        FilesystemHandlers --> YAFFS
        FilesystemHandlers --> EROFS
        FilesystemHandlers --> UFS
    end
    
    Finder -->|invokes| Handlers
    ExtractionEngine -->|executes| Extractor["Extractor.extract()"]
```
Sources: [python/unblob/handlers/filesystem/squashfs.py:72-75](), [python/unblob/handlers/filesystem/extfs.py:34-35](), [python/unblob/handlers/filesystem/yaffs.py:23-32](), [python/unblob/handlers/filesystem/android/erofs.py:43-44]()

## Handler Implementation Structure

Filesystem handlers typically inherit from the `StructHandler` class, which provides functionality for handling binary structures. Each handler implements specific methods to identify, validate, and extract data from a particular filesystem format.

### Class Hierarchy and Structure
Title: Filesystem Handler Class Structure
```mermaid
classDiagram
    class Handler {
        +NAME: str
        +PATTERNS: List
        +calculate_chunk(file, start_offset)
    }
    
    class StructHandler {
        +HEADER_STRUCT: str
        +C_DEFINITIONS: str
        +parse_header(file, endian)
        +is_valid_header(header)
    }
    
    Handler <|-- StructHandler
    StructHandler <|-- EROFSHandler
    StructHandler <|-- EXTHandler
    StructHandler <|-- UFSHandler
    StructHandler <|-- SquashFSv1Handler
    Handler <|-- YAFFSHandler
    Handler <|-- QnapHandler
```
Sources: [python/unblob/handlers/filesystem/android/erofs.py:43-44](), [python/unblob/handlers/filesystem/extfs.py:34-35](), [python/unblob/handlers/filesystem/ufs.py:341-342](), [python/unblob/handlers/filesystem/yaffs.py:2415-2416](), [python/unblob/handlers/archive/qnap/qnap_nas.py:79-80]()

## Supported Filesystem Formats

Unblob supports a wide range of filesystem formats commonly found in embedded systems.

| Format | Handler Class | Extractor / Implementation | Key Logic |
|--------|--------------|-----------|-----------|
| EROFS | `EROFSHandler` | `fsck.erofs` | Magic at offset 0x400 [python/unblob/handlers/filesystem/android/erofs.py:40-45]() |
| ExtFS | `EXTHandler` | `debugfs` | Validates OS type and block sizes [python/unblob/handlers/filesystem/extfs.py:93-117]() |
| UFS | `UFSHandler` | `UFSFileSystem` | Supports UFS1, UFS2, and Solaris variants [python/unblob/handlers/filesystem/ufs.py:341-350]() |
| YAFFS | `YAFFSHandler` | `YAFFSFileSystem` | Reconstructs tree from OOB/Spare data [python/unblob/handlers/filesystem/yaffs.py:2415-2430]() |
| SquashFS | `SquashFSv1-4` | `sasquatch` | Handles multiple versions and padding [python/unblob/handlers/filesystem/squashfs.py:72-100]() |
| QNAP NAS | `QnapHandler` | `QnapNasExtractor` | Uses Hyperscan to find footer patterns [python/unblob/handlers/archive/qnap/qnap_nas.py:79-109]() |

## Key Implementation Details

### 1. Header Validation and Pattern Matching
Handlers use `PATTERNS` to locate the filesystem start. Some filesystems have the magic bytes at an offset (e.g., EROFS at 0x400). Unblob uses `PATTERN_MATCH_OFFSET` to adjust the chunk start relative to the found pattern.

Example: `EROFSHandler` uses `-0x400` to ensure the chunk starts at the beginning of the image, not at the superblock [python/unblob/handlers/filesystem/android/erofs.py:40-54]().

### 2. Chunk Calculation
Calculating the end of a filesystem is critical for recursive extraction.
- **ExtFS**: Calculates size as `s_blocks_count_lo * (1024 << s_log_block_size)` [python/unblob/handlers/filesystem/extfs.py:125-127]().
- **SquashFS**: Attempts to detect padding (4096 or 1024 bytes) after the `bytes_used` field to include trailing zeros in the chunk [python/unblob/handlers/filesystem/squashfs.py:84-94]().
- **YAFFS**: Iterates through the file to find the last valid object header or data chunk [python/unblob/handlers/filesystem/yaffs.py:2436-2450]().

### 3. Custom FileSystem Abstractions
For formats where external tools are insufficient, unblob implements internal `FileSystem` classes.
- **YAFFS**: Implements `YAFFSFileSystem` which parses `yaffs1_obj_hdr` and `yaffs2_obj_hdr` to reconstruct the directory tree [python/unblob/handlers/filesystem/yaffs.py:51-132]().
- **UFS**: Uses `UFSFileSystem` to handle different superblock locations (e.g., 0x0, 0x2000, 0x4000) across BSD and Solaris variants [python/unblob/handlers/filesystem/ufs.py:25-154]().

## Example: YAFFS Handler Complexity
YAFFS is unique because metadata is often stored in "spare" (Out-of-Band) areas of NAND flash. The `YAFFSHandler` must:
1. Detect page and spare sizes (e.g., 2048/64) [python/unblob/handlers/filesystem/yaffs.py:45-46]().
2. Identify endianness and ECC presence [python/unblob/handlers/filesystem/yaffs.py:36-39]().
3. Parse packed tags (`yaffs2_packed_tags`) to associate data chunks with file IDs [python/unblob/handlers/filesystem/yaffs.py:134-140]().

Sources: [python/unblob/handlers/filesystem/yaffs.py:45-140](), [python/unblob/handlers/filesystem/yaffs.py:2415-2450]()

## Testing
Filesystem handlers are verified using integration tests with known images.
- **RomFS**: Tests validate checksum logic and string extraction [tests/handlers/filesystem/test_romfs.py:7-43]().
- **ExtFS**: Fuzzing tests ensure the handler doesn't crash on malformed superblocks [tests/integration/extfs/__input__/clusterfuzz-testcase-minimized-search_chunks_fuzzer-5641994765664256]().
- **UFS**: Integration tests verify file content and symlink extraction for Solaris UFS1 [tests/integration/filesystem/ufs/solaris_ufs1/__output__/solaris_ufs1_min.img_extract/symlink_foo:1-4]().

Sources: [tests/handlers/filesystem/test_romfs.py:1-43](), [python/unblob/handlers/filesystem/romfs.py:1-10](), [tests/integration/filesystem/ufs/solaris_ufs1/__input__/solaris_ufs1_min.img:1-4]()

---

# Page: Extractors

# Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [python/unblob/__init__.py](python/unblob/__init__.py)
- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/cli_options.py](python/unblob/cli_options.py)
- [python/unblob/dependencies.py](python/unblob/dependencies.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/extractors/README.md](python/unblob/extractors/README.md)
- [python/unblob/extractors/__init__.py](python/unblob/extractors/__init__.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/report.py](python/unblob/report.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/integration/archive/rar/encrypted/__output__/cherry_encrypted.rar_extract/46-686.unknown](tests/integration/archive/rar/encrypted/__output__/cherry_encrypted.rar_extract/46-686.unknown)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_extractor.py](tests/test_extractor.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



## Purpose and Scope

Extractors are a core component of the unblob system responsible for interpreting and extracting content from identified file chunks. While [Handlers](2.3) identify and validate file formats, extractors perform the actual extraction of content from these formats. This document explains the extractor hierarchy, their types, implementation details, and post-processing steps like permission fixing and path traversal prevention.

## Overview

Extractors in unblob are designed to handle the actual content extraction process after a handler has identified a valid file chunk. They operate within a sandboxed environment to ensure security during the extraction process (for more details on sandboxing, see [Sandboxing](2.5)).

### Extraction Pipeline Data Flow

The following diagram bridges the natural language concept of the pipeline to the code entities that execute it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Binary Input"]
        Discovery["Chunk Discovery"]
        Extraction["Content Extraction"]
        Cleanup["Post-Processing"]
    end

    subgraph "Code Entity Space"
        PF["process_file()"]
        VC["ValidChunk"]
        H["Handler.extract()"]
        E["Extractor.extract()"]
        FED["fix_extracted_directory()"]
    end

    Input --> PF
    PF --> VC
    VC --> H
    H --> E
    E --> FED
    FED --> Cleanup

    style Discovery fill:none
    style Extraction fill:none
```

Sources: [python/unblob/processing.py:32-40](), [python/unblob/models.py:185-194](), [python/unblob/extractor.py:100-112]()

## Extractor Hierarchy

The extractor system consists of a base `Extractor` class with specialized implementations to handle different extraction scenarios.

```mermaid
classDiagram
    class Extractor {
        <<abstract>>
        +extract(inpath: Path, outdir: Path) ExtractResult
    }

    class Command {
        -command_template: List[str]
        -stdout_file: Optional[str]
        +extract(inpath: Path, outdir: Path)
        -_make_extract_command()
    }

    class DirectoryExtractor {
        +extract(paths: List[Path], outdir: Path)
    }

    Extractor <|-- Command
    Extractor <|-- DirectoryExtractor
```

Sources: [python/unblob/models.py:330-345](), [python/unblob/extractors/command.py:28-40](), [python/unblob/models.py:348-356]()

## Command Extractor

The `Command` extractor runs external command-line tools. It uses a templating system to dynamically format command arguments based on the runtime input and output paths.

### Template System

The `Command` class accepts a variable number of arguments which form the command template.

| Variable | Description | Implementation |
|----------|-------------|----------------|
| `{inpath}` | Full path to the input file chunk | `[python/unblob/extractors/command.py:61-65]()` |
| `{outdir}` | Path to the output directory | `[python/unblob/extractors/command.py:61-65]()` |

### Command Execution Logic

1. **Templating**: The `_make_extract_command` method performs string substitution using Python's `.format()` method.
2. **Execution**: The command is executed via the `Sandbox`.
3. **Redirection**: If a `stdout` filename is provided to the constructor, the process output is captured to a file in the `outdir`.

Sources: [python/unblob/extractors/command.py:59-71](), [python/unblob/extractors/command.py:100-110](), [tests/extractors/test_command.py:12-18]()

### Error Handling and Reporting

The Command extractor maps execution failures to specific report types:

*   **`ExtractCommandFailedReport`**: Raised when a command returns a non-zero exit code. It captures `stdout`, `stderr`, and the `exit_code`.
*   **`ExtractorDependencyNotFoundReport`**: Raised if the external binary is not found in the system PATH.
*   **`ExtractorTimedOut`**: Raised if the command exceeds the configured timeout.

Sources: [python/unblob/report.py:91-111](), [python/unblob/report.py:118-123](), [python/unblob/report.py:125-131](), [tests/extractors/test_command.py:51-86]()

## Directory Extractor

`DirectoryExtractor` is used by `DirectoryHandler` (Multi-file handlers). Unlike standard extractors that take a single `inpath`, it operates on a list of paths.

Sources: [python/unblob/models.py:348-356]()

## External Dependency Management

unblob tracks external dependencies required by extractors to provide clear feedback when the system environment is missing tools.

*   **`get_dependencies`**: Aggregates all unique command-line tools required by the registered handlers.
*   **`Dependency` Class**: Tracks the command name and its installation status.

Sources: [python/unblob/dependencies.py:10-25](), [python/unblob/cli.py:180-190]()

## Post-Processing: `fix_extracted_directory`

After an extractor finishes, unblob performs several critical post-processing steps to ensure the extracted content is safe to browse and recursive extraction can continue.

### 1. Path Traversal Prevention (`fix_symlink`)
Extractors often encounter symbolic links. To prevent path traversal attacks, `fix_symlink` checks if a link points outside the extraction root. If it does, the link is removed, and a `PathTraversalProblem` is reported.

### 2. Permission Correction (`fix_permission`)
Filesystems inside blobs may have restrictive permissions (e.g., no read or execute bits). unblob applies a mask to ensure files are readable and directories are traversable by the user running unblob.
*   **Directories**: `0o775` (rwxrwxr-x)
*   **Files**: `0o644` (rw-r--r--)

### 3. Special File Handling
Devices, sockets, and pipes are typically removed or ignored during extraction to prevent interaction with the host system's hardware or processes.

```mermaid
graph TD
    subgraph "fix_extracted_directory()"
        Walk["os.walk(extract_root)"]
        Symlink{"Is Symlink?"}
        Perms["Apply fix_permission()"]
        Traversal{"Outside Root?"}
        Remove["os.unlink()"]
    end

    Walk --> Symlink
    Symlink -- Yes --> Traversal
    Traversal -- Yes --> Remove
    Traversal -- No --> Perms
    Symlink -- No --> Perms
```

Sources: [python/unblob/extractor.py:100-112](), [python/unblob/extractor.py:75-97](), [python/unblob/extractor.py:46-55](), [tests/test_extractor.py:54-70]()

## Security and Sandboxing

All extractors that execute external code do so through the `Sandbox` abstraction. This integration ensures that even if a format-specific tool (like `unsquashfs` or `7z`) has a vulnerability, the impact on the host system is mitigated via Landlock or similar mechanisms.

Sources: [python/unblob/processing.py:41-42](), [python/unblob/extractors/command.py:100-110]()

---

# Page: Sandboxing

# Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/unblob/_rust/__init__.pyi](python/unblob/_rust/__init__.pyi)
- [python/unblob/_rust/math_tools.pyi](python/unblob/_rust/math_tools.pyi)
- [python/unblob/_rust/sandbox.pyi](python/unblob/_rust/sandbox.pyi)
- [python/unblob/pool.py](python/unblob/pool.py)
- [python/unblob/sandbox.py](python/unblob/sandbox.py)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/benches/benches_main.rs](rust/benches/benches_main.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/math_tools.rs](rust/src/math_tools.rs)
- [rust/src/sandbox/mod.rs](rust/src/sandbox/mod.rs)
- [tests/e2e/test_process_termination.py](tests/e2e/test_process_termination.py)
- [tests/rust/__init__.py](tests/rust/__init__.py)
- [tests/rust/test_math.py](tests/rust/test_math.py)
- [tests/rust/test_sandbox.py](tests/rust/test_sandbox.py)
- [tests/test_pool.py](tests/test_pool.py)

</details>



## Overview

The unblob sandboxing system provides a secure execution environment for extraction operations by restricting file system access to authorized paths only. This critical security component prevents potential vulnerabilities that could arise when extracting content from untrusted binary blobs. Since unblob often executes external commands for extraction, the sandbox ensures these commands cannot access or modify sensitive files on the host system [python/unblob/sandbox.py:25-31]().

The sandboxing mechanism is implemented in Rust and leverages the Linux Landlock Security Module (LSM) to provide fine-grained file system access control [rust/Cargo.toml:26-27](). On unsupported systems, the sandbox gracefully degrades and issues a warning [python/unblob/sandbox.py:86-93]().

Sources: [python/unblob/sandbox.py:25-31](), [rust/Cargo.toml:26-27](), [python/unblob/sandbox.py:86-93]()

## Architecture

The sandboxing system consists of a Python wrapper that manages thread-level isolation and a Rust implementation that interfaces with the Linux kernel.

### Sandbox Component Architecture

```mermaid
graph TD
    subgraph "Python Space (unblob.sandbox)"
        SandboxClass["Sandbox"]
        RunMethod["Sandbox.run()"]
        TryEnter["Sandbox._try_enter_sandbox()"]
    end
    
    subgraph "Rust Space (unblob._rust.sandbox)"
        PyRestrict["py_restrict_access()"]
        SandboxImpl["sandbox_impl::restrict_access()"]
        PyAccessFS["PyAccessFS"]
    end
    
    subgraph "Linux Kernel"
        Landlock["Landlock LSM"]
    end
    
    RunMethod -->|"spawns"| Thread["threading.Thread"]
    Thread --> TryEnter
    TryEnter -->|"calls"| PyRestrict
    PyRestrict --> SandboxImpl
    SandboxImpl -->|"enforces"| Landlock
    SandboxClass -->|"defines rules via"| PyAccessFS
```

Sources: [python/unblob/sandbox.py:25-85](), [rust/src/sandbox/mod.rs:32-41](), [rust/src/sandbox/mod.rs:64-68]()

## Access Control Mechanism

The sandbox provides fine-grained control over file system operations through the `AccessFS` class [rust/src/sandbox/mod.rs:9-17](). This class defines different types of access permissions that can be granted to specific paths.

### Access Permissions Mapping

| Code Entity | FS Operation Restricted |
|:---|:---|
| `AccessFS.read(path)` | Read-only access to files and directories [rust/src/sandbox/mod.rs:79-81]() |
| `AccessFS.read_write(path)` | Full read and write access [rust/src/sandbox/mod.rs:84-86]() |
| `AccessFS.make_reg(path)` | Creation of regular files [rust/src/sandbox/mod.rs:89-91]() |
| `AccessFS.make_dir(path)` | Creation of directories [rust/src/sandbox/mod.rs:94-96]() |
| `AccessFS.remove_dir(path)` | Removal of directories [rust/src/sandbox/mod.rs:99-101]() |
| `AccessFS.remove_file(path)` | Removal of files [rust/src/sandbox/mod.rs:104-106]() |

Sources: [rust/src/sandbox/mod.rs:9-17](), [rust/src/sandbox/mod.rs:77-107]()

## Integration with Extraction Process

The `Sandbox` class in `python/unblob/sandbox.py` configures the default ruleset required for unblob to function while restricted.

### Default Passthrough Rules

When initialized, the `Sandbox` automatically includes the following paths in its `passthrough` list [python/unblob/sandbox.py:40-52]():
- **Root (`/`)**: Read access for Python binaries, shared libraries, and extractor tools [python/unblob/sandbox.py:42]().
- **Shared Memory (`/dev/shm`)**: Read/Write access for Python's `multiprocessing` communication [python/unblob/sandbox.py:44]().
- **Extraction Root**: Full access (Read, Write, Make, Remove) for the directory where files are being extracted [python/unblob/sandbox.py:46-49]().
- **Logs & Reports**: Write access to the specific log path and report directory [python/unblob/sandbox.py:50-57]().

### Thread-Based Enforcement

Landlock restrictions apply to the calling thread and all its future children (including subprocesses). To avoid locking the main unblob process out of the filesystem, the `Sandbox.run()` method spawns a dedicated daemon thread [python/unblob/sandbox.py:64-78]().

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant T as Sandbox Thread
    participant Rust as Rust Extension
    participant Kernel as Landlock (Kernel)

    Main->>T: threading.Thread(target=_run_in_thread)
    T->>Rust: restrict_access(*rules)
    Rust->>Kernel: Apply Ruleset
    Kernel-->>T: Enforcement Active
    T->>T: callback(*args, **kwargs)
    Note over T: Any subprocesses spawned<br/>here are also sandboxed.
    T-->>Main: Return Result / Raise Exception
```

Sources: [python/unblob/sandbox.py:40-85](), [python/unblob/sandbox.py:64-78]()

## Multi-Process Pool and Sandboxing

Unblob uses a custom `MultiPool` for parallel extraction [python/unblob/pool.py:104-111](). While the `Sandbox` class manages filesystem restrictions, the `MultiPool` ensures that worker processes are managed safely:

1. **Lifeline Pipe**: A "death-pipe" is established between the host and workers using `os.pipe()`. If the host process dies, the workers detect the closed pipe and exit immediately [python/unblob/pool.py:121-137](), [python/unblob/pool.py:86-95]().
2. **Signal Isolation**: Workers call `os.setpgrp()` to prevent signals (like `SIGINT`) sent to the main process from automatically killing workers before they can clean up [python/unblob/pool.py:74]().
3. **Worker Death Detection**: The pool monitors worker exit codes. If a worker dies unexpectedly, the pool raises a `WorkerDiedError` and terminates the remaining workers [python/unblob/pool.py:223-238]().

Sources: [python/unblob/pool.py:71-102](), [python/unblob/pool.py:121-137](), [python/unblob/pool.py:223-238]()

## Platform Support

The sandboxing implementation is platform-specific.

| Platform | Implementation File | Status |
|:---|:---|:---|
| **Linux** | `rust/src/sandbox/linux.rs` | Supported via Landlock [rust/src/sandbox/mod.rs:1]() |
| **Other** | `rust/src/sandbox/unsupported.rs` | Returns `SandboxError::NotImplemented` [rust/src/sandbox/mod.rs:2](), [rust/src/sandbox/mod.rs:22]() |

If `restrict_access` throws a `SandboxError` during initialization, the Python layer logs a warning and continues execution without filesystem restrictions [python/unblob/sandbox.py:86-93]().

Sources: [rust/src/sandbox/mod.rs:1-7](), [python/unblob/sandbox.py:86-93](), [rust/src/sandbox/mod.rs:21-29]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [default.nix](default.nix)
- [deny.toml](deny.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [overlay.nix](overlay.nix)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [shell.nix](shell.nix)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/test_finder.py](tests/test_finder.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the build and packaging systems used by unblob. It explains how unblob is built, packaged, and distributed across different platforms. For setting up a development environment, see [Setting Up Development Environment](#4.1), and for CI/CD details, see [CI/CD](#4.3).

## Overview

The unblob build system combines Python, Rust, and Nix components to create a hybrid application with performance-critical parts implemented in Rust while maintaining a Python-friendly interface. The build system supports multiple platforms and architectures, ensuring consistent behavior across environments.

```mermaid
graph TD
    subgraph "Build System Components"
        PythonBuild["Python Build"]
        RustBuild["Rust Build"]
        NixBuild["Nix Build"]
        DockerBuild["Docker Build"]
    end
    
    PythonBuild -->|uses| Maturin["Maturin"]
    Maturin -->|builds| RustExtensions["Rust Extensions"]
    RustBuild -->|produces| NativeLibraries["Native Libraries"]
    
    PythonBuild -->|configured by| PyProject["pyproject.toml"]
    PyProject -->|defines| Dependencies["Python Dependencies"]
    PyProject -->|configures| BuildSettings["Build Settings"]
    
    NixBuild -->|defined in| FlakeNix["flake.nix"]
    NixBuild -->|packages in| PackageNix["package.nix"]
    NixBuild -->|customized by| OverlayNix["overlay.nix"]
    
    FlakeNix -->|pins| NixDependencies["Nix Dependencies"]
    PackageNix -->|defines| RuntimeDependencies["Runtime Dependencies"]
    
    DockerBuild -->|includes| PythonBuild
    DockerBuild -->|includes| ExternalTools["External Tools"]
    
    RustExtensions -->|imported by| PythonModules["Python Modules"]
```

Sources: [pyproject.toml:224-227](), [flake.nix:20-27](), [package.nix:49-53](), [overlay.nix:37-38]()

## Python Build System

The primary Python build configuration is defined in `pyproject.toml`. The project uses `uv` for dependency management and `maturin` as the build backend to integrate Rust components with Python.

### Python Project Configuration

```mermaid
graph TD
    PyProject["pyproject.toml"] -->|defines| ProjectMetadata["Project Metadata"]
    PyProject -->|lists| Dependencies["Dependencies"]
    PyProject -->|configures| Scripts["Entry Points"]
    PyProject -->|sets up| DevTools["Development Tools"]
    
    ProjectMetadata -->|includes| Version["Version: 26.3.30"]
    ProjectMetadata -->|includes| Name["Name: unblob"]
    ProjectMetadata -->|includes| License["License: MIT"]
    
    Dependencies -->|core| CoreDeps["Core Dependencies"]
    Dependencies -->|groups| DevDeps["Dependency Groups (dev, test, etc)"]
    
    Scripts -->|defines| CLI["unblob = unblob.cli:main"]
    
    DevTools -->|configures| Ruff["Ruff Linter"]
    DevTools -->|configures| Pytest["Pytest"]
    DevTools -->|configures| Vulture["Vulture"]
    DevTools -->|configures| Pyright["Pyright"]
```

Sources: [pyproject.toml:3-37](), [pyproject.toml:39-40](), [pyproject.toml:42-80](), [pyproject.toml:81-172](), [pyproject.toml:173-187]()

### Maturin Integration

Unblob uses Maturin to build Rust extension modules and integrate them with Python. This configuration is defined in the `tool.maturin` section of `pyproject.toml`. For details, see [Python Build](#3.1).

```mermaid
graph LR
    MaturinConfig["Maturin Config"] -->|specifies| ModuleName["Module: unblob._rust"]
    MaturinConfig -->|points to| RustCode["Rust Source: rust/Cargo.toml"]
    MaturinConfig -->|defines| PythonSource["Python Source: python/"]
    MaturinConfig -->|enables| ABI3["ABI3 Compatibility (py39)"]
    
    PythonSource -->|contains| Modules["Python Modules"]
    RustCode -->|compiled to| Extension["Rust Extension"]
    
    Extension -->|imported by| Modules
    ABI3 -->|supports| MultiPython["Multiple Python Versions (3.10+)"]
```

Sources: [pyproject.toml:209-220](), [pyproject.toml:36-36]()

## Nix Build System

The Nix build system provides reproducible builds across different platforms and architectures. It's defined through several files including `flake.nix`, `package.nix`, and `overlay.nix`. For details, see [Nix Build](#3.2).

### Flake Architecture

```mermaid
graph TD
    FlakeNix["flake.nix"] -->|defines| Outputs["Build Outputs"]
    FlakeNix -->|imports| Filter["nix-filter"]
    FlakeNix -->|imports| ShellHooks["shell-hooks"]
    FlakeNix -->|defines| NixConfig["Nix Configuration"]
    
    NixConfig -->|configures| Substituters["unblob.cachix.org"]
    
    Outputs -->|produces| Packages["Packages"]
    Outputs -->|produces| DevShells["Development Shells"]
    Outputs -->|produces| Checks["Build Checks"]
    
    Packages -->|for| SupportedSystems["Supported Systems"]
    
    SupportedSystems -->|includes| X86Linux["x86_64-linux"]
    SupportedSystems -->|includes| ArmLinux["aarch64-linux"]
    SupportedSystems -->|includes| X86Darwin["x86_64-darwin"]
    SupportedSystems -->|includes| ArmDarwin["aarch64-darwin"]
    
    FlakeNix -->|composes| Overlays["Overlays"]
```

Sources: [flake.nix:1-148](), [flake.lock:1-76]()

### Package Definition

The Nix package for unblob is defined in `package.nix`, which configures the build process and runtime dependencies.

```mermaid
graph TD
    PackageNix["package.nix"] -->|defines| UnblobPackage["unblob Package"]
    
    UnblobPackage -->|includes| RuntimeDeps["Runtime Dependencies"]
    UnblobPackage -->|builds with| PythonDeps["Python Dependencies"]
    UnblobPackage -->|integrates| RustComponents["Rust Components"]
    
    RuntimeDeps -->|includes| Extractors["External Extractors"]
    Extractors -->|includes| E2fsprogs["e2fsprogs-nofortify"]
    Extractors -->|includes| Erofs["erofs-utils"]
    Extractors -->|includes| Sevenzip["sevenzip"]
    Extractors -->|includes| Sasquatch["sasquatch"]
    
    UnblobPackage -->|configures| BuildSystem["Python Build System"]
    BuildSystem -->|uses| Maturin["maturinBuildHook"]
    
    UnblobPackage -->|sets| WrapperArgs["PATH environment"]
    WrapperArgs -->|includes| ToolPaths["Tool Paths"]
```

Sources: [package.nix:29-45](), [package.nix:102-106](), [package.nix:122-124]()

### Overlay System

Unblob uses overlays to customize package dependencies that require specific patches or versions.

```mermaid
graph LR
    OverlayNix["overlay.nix"] -->|customizes| E2fsprogs["e2fsprogs-nofortify"]
    OverlayNix -->|customizes| Sevenzip["sevenzip (7zz link)"]
    OverlayNix -->|customizes| ErofsUtils["erofs-utils (v1.8.10)"]
    OverlayNix -->|defines| UnblobPackage["unblob package"]
    
    E2fsprogs -->|disables| Fortify["fortify3 hardening"]
    Sevenzip -->|creates| Link["7z symlink to 7zz"]
```

Sources: [overlay.nix:1-38]()

## Build Process Architecture

The full build process combines all these components to create the final unblob package.

```mermaid
flowchart TB
    subgraph "Source Code"
        PythonSrc["Python Source"]
        RustSrc["Rust Source"]
        BuildConfig["Build Configurations"]
    end
    
    subgraph "Build Tools"
        Maturin["Maturin"]
        CargoSetup["Cargo Setup"]
        NixBuild["Nix Build"]
    end
    
    subgraph "Build Process"
        PythonSrc --> Maturin
        RustSrc --> CargoSetup
        CargoSetup --> Maturin
        BuildConfig --> NixBuild
        
        Maturin -->|builds| Extension["Rust Extension (_rust)"]
        Extension -->|imported by| PythonPackage["Python Package"]
        
        NixBuild -->|packages| FinalPackage["Final Package"]
        PythonPackage --> FinalPackage
    end
```

Sources: [pyproject.toml:209-227](), [package.nix:49-53](), [package.nix:102-106]()

## Development Environment

The build system provides development environment configurations through Nix flakes and pre-commit hooks.

```mermaid
graph TD
    DevShell["Development Shell"] -->|defined in| FlakeDevShell["flake.nix devShells"]
    DevShell -->|uses| ShellHooks["shell-hooks"]
    
    FlakeDevShell -->|includes| DevTools["Development Tools"]
    DevTools -->|includes| RustTools["cargo, clippy, rustc"]
    DevTools -->|includes| PythonHooks["uvVenvShellHook"]
    
    PreCommit["pre-commit"] -->|runs| Ruff["ruff"]
    PreCommit -->|runs| Taplo["taplo"]
    PreCommit -->|runs| CargoFmt["cargo fmt"]
    PreCommit -->|runs| Semgrep["semgrep"]
```

Sources: [flake.nix:95-142](), [.pre-commit-config.yaml:17-83]()

## Dependency Management

Unblob manages dependencies through a combination of systems:

| Dependency System | Configuration Files | Purpose |
|-------------------|---------------------|---------|
| Python Dependencies | `pyproject.toml`, `uv.lock` | Core Python dependencies and lockfile |
| Nix Dependencies | `flake.lock`, `flake.nix` | System tools and libraries |
| Rust Dependencies | `Cargo.lock`, `Cargo.toml` | Rust component dependencies |
| External Tools | `package.nix` | File format extractors (CLI tools) |

Sources: [pyproject.toml:7-31](), [uv.lock:1-76](), [flake.lock:1-76](), [package.nix:29-45]()

## Legacy Build Support

Unblob maintains compatibility with legacy Nix systems through `default.nix` and `shell.nix`.

```mermaid
graph TD
    LegacyEntryPoints["Legacy Entry Points"] -->|includes| DefaultNix["default.nix"]
    LegacyEntryPoints["Legacy Entry Points"] -->|includes| ShellNix["shell.nix"]
    
    DefaultNix -->|imports| FlakeCompat["flake-compat"]
    ShellNix -->|imports| FlakeCompat
    
    FlakeCompat -->|enables| LegacyCommands["Legacy nix-* Commands"]
    LegacyCommands -->|includes| NixBuild["nix-build"]
    LegacyCommands -->|includes| NixShell["nix-shell"]
```

Sources: [default.nix:1-10](), [shell.nix:1-27]()

---

# Page: Python Build

# Python Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [renovate.json](renovate.json)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/test_finder.py](tests/test_finder.py)
- [uv.lock](uv.lock)

</details>



This document describes the Python build system used in unblob, including its configuration, dependencies, and how it integrates with Rust components. For information on the Nix build system, see [Nix Build](3.2).

## Overview

The unblob project uses a modern Python build system based on **Maturin** and **uv**. Maturin serves as the PEP 517 build backend, facilitating the compilation of Rust extensions and their integration into the Python package. The project uses `pyproject.toml` for metadata and dependency definitions, while `uv.lock` ensures reproducible environments.

### Build Architecture

The following diagram illustrates the relationship between the build configuration files and the resulting artifacts.

**Figure 1: Build System Data Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        PYP["pyproject.toml"]
        UVL["uv.lock"]
        CARGO["rust/Cargo.toml"]
    end

    subgraph "Build Engine (Code Entities)"
        MATURIN["maturin build backend"]
        UV["uv package manager"]
        PYO3["PyO3 bindings"]
    end

    subgraph "Output Artifacts"
        WHEEL["Python Wheel (.whl)"]
        RUST_MOD["unblob._rust extension"]
        CLI["unblob CLI"]
    end

    PYP -->|specifies backend| MATURIN
    UVL -->|pins versions| UV
    CARGO -->|defines rust crate| MATURIN
    MATURIN -->|compiles via| PYO3
    PYO3 -->|generates| RUST_MOD
    RUST_MOD -->|packaged in| WHEEL
    PYP -->|defines entry point| CLI
```
Sources: [pyproject.toml:209-219](), [pyproject.toml:224-227](), [uv.lock:1-4]()

## Project Configuration

The project configuration is defined in `pyproject.toml`, following the PEP 621 standard.

### Core Project Metadata
The project defines its identity and execution entry point:
*   **Name:** `unblob` [pyproject.toml:34]()
*   **Version:** `26.3.30` [pyproject.toml:37]()
*   **Python Requirement:** `>=3.10` [pyproject.toml:36]()
*   **CLI Entry Point:** The `unblob` command maps to the `main` function in `unblob.cli` [pyproject.toml:39-40]().

### Dependency Management
Dependencies are managed using `uv` and categorized into functional groups.

| Group | Purpose | Key Packages |
| :--- | :--- | :--- |
| **Main** | Core extraction logic | `pyperscan`, `lief`, `dissect-cstruct`, `pyzstd`, `lz4` |
| **check** | Linting & Formatting | `ruff`, `vulture`, `taplo` |
| **test** | Test execution | `pytest`, `pytest-cov`, `pexpect`, `psutil` |
| **type** | Static Analysis | `pyright` |
| **docs** | Documentation | `mkdocs-material`, `mkdocstrings`, `cairosvg` |

Sources: [pyproject.toml:7-31](), [pyproject.toml:42-79]()

## Rust Integration via Maturin

Unblob utilizes Rust for performance-critical tasks (like entropy calculation and sandboxing). The integration is configured in the `[tool.maturin]` section of `pyproject.toml`.

### Maturin Settings
*   **Manifest Path:** Points to `rust/Cargo.toml` [pyproject.toml:211]().
*   **Module Name:** The compiled extension is named `unblob._rust` [pyproject.toml:212]().
*   **Source Layout:** Python code is located in the `python` directory [pyproject.toml:214]().
*   **PyO3 Features:** Uses `abi3-py39` to produce wheels compatible with multiple Python versions (3.9+) without recompilation [pyproject.toml:217-219]().

**Figure 2: Python to Rust Binding Map**
```mermaid
graph LR
    subgraph "Python Space (python/unblob/)"
        CLI["cli.py"]
        FINDER["finder.py"]
    end

    subgraph "Rust Extension (rust/src/)"
        R_MOD["unblob._rust (Extension Module)"]
        MATH["math.rs (Entropy/Chi-Squared)"]
        SB["sandbox/ (Landlock)"]
    end

    FINDER -->|imports| R_MOD
    R_MOD -->|exposes| MATH
    R_MOD -->|exposes| SB
```
Sources: [pyproject.toml:212-214](), [tests/test_finder.py:3-6]()

## Development Tools Configuration

### Linting: Ruff
The project uses `ruff` with a strict selection of rules, including `S` (flake8-bandit) for security and `TC` (flake8-type-checking) [pyproject.toml:85-116](). Specific ignores are documented, such as `S101` to allow `assert` statements [pyproject.toml:130]().

### Testing: Pytest
The test suite is configured to:
1.  Enforce a 90% coverage threshold [pyproject.toml:174]().
2.  Ignore specific directories like `target` (Rust build artifacts) and `dist` [pyproject.toml:178-186]().
3.  Register a custom `e2e` marker for slow end-to-end tests [pyproject.toml:175-177]().

### Nix Integration
While primarily a Python project, `package.nix` provides a bridge for Nix users, mapping `pyproject.toml` dependencies to Nix packages and handling the Rust build via `maturinBuildHook` [package.nix:49-106]().

Sources: [pyproject.toml:81-135](), [pyproject.toml:173-186](), [package.nix:102-106]()

## Build Lifecycle

To build the project into a distributable wheel:

1.  **Environment Sync:** `uv` reads `pyproject.toml` and `uv.lock` to synchronize the virtual environment [uv.lock:1-3]().
2.  **Rust Compilation:** The build backend (`maturin`) invokes the Rust compiler (`rustc`) using the version specified in `rust-toolchain.toml` (currently `1.92.0`) [rust-toolchain.toml:1-2]().
3.  **Binding Generation:** `PyO3` creates the Python-compatible interface for the Rust code [pyproject.toml:217-219]().
4.  **Packaging:** `maturin` bundles the compiled `.so` (Linux) or `.pyd` (Windows) file along with the Python source from the `python/` directory into a `.whl` file [pyproject.toml:212-214]().

Sources: [pyproject.toml:224-227](), [rust-toolchain.toml:1-2](), [uv.lock:1-4]()

---

# Page: Nix Build

# Nix Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [default.nix](default.nix)
- [deny.toml](deny.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [overlay.nix](overlay.nix)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [shell.nix](shell.nix)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/test_finder.py](tests/test_finder.py)
- [uv.lock](uv.lock)

</details>



This document details the Nix packaging system and configuration for unblob. It explains how unblob is packaged using Nix Flakes, the structure of the Nix configuration files, and how the build system integrates with CI/CD pipelines. For information about the Python build system, see [Python Build](3.1).

## Overview

Unblob provides a comprehensive Nix packaging configuration that enables reproducible builds across multiple platforms. The Nix build system enables users to install unblob with all its dependencies in a consistent manner and provides developers with a standardized development environment.

### Build System Architecture

The following diagram maps the high-level build components to their respective files in the codebase.

```mermaid
graph TD
    subgraph "Nix_Build_System" [Nix Build System]
        flakeNix["flake.nix"]
        overlayNix["overlay.nix"]
        packageNix["package.nix"]
        flakeLock["flake.lock"]
        defaultNix["default.nix"]
        shellNix["shell.nix"]
    end

    flakeNix -->|"defines"| Outputs["Flake Outputs"]
    flakeNix -->|"imports"| overlayNix
    overlayNix -->|"calls"| packageNix
    flakeNix -->|"locked by"| flakeLock
    
    defaultNix -->|"flake-compat"| flakeNix
    shellNix -->|"flake-compat"| flakeNix
    
    subgraph "Flake_Inputs" [Flake Inputs]
        nixpkgs["nixpkgs"]
        filter["nix-filter"]
        flakeCompat["flake-compat"]
        shellHooks["shell-hooks"]
    end
    
    subgraph "Flake_Outputs" [Flake Outputs]
        packages["packages"]
        devShells["devShells"]
        checks["checks"]
        overlays["overlays"]
    end
    
    flakeNix -->|"inputs"| nixpkgs
    flakeNix -->|"inputs"| filter
    flakeNix -->|"inputs"| flakeCompat
    flakeNix -->|"inputs"| shellHooks
```
Sources: [flake.nix:1-27](), [overlay.nix:1-38](), [package.nix:1-25](), [default.nix:1-11](), [shell.nix:1-26]()

## Flake Configuration

Unblob uses a Nix Flake for package definition, which provides a declarative way to manage dependencies and build configurations. The flake is defined in `flake.nix` [flake.nix:1-148]().

### Inputs and Nix Configuration
The flake specifies several inputs to ensure a reproducible environment:
* `nixpkgs`: Points to the `nixpkgs-unstable` branch [flake.nix:4-4]().
* `filter`: Utilizes `nix-filter` for granular source control [flake.nix:5-5]().
* `shell-hooks`: Provides development shell enhancements [flake.nix:11-11]().

The `nixConfig` block defines the project's binary cache on Cachix to speed up builds:
* **Substituter**: `https://unblob.cachix.org` [flake.nix:14-14]().
* **Trusted Public Key**: `unblob.cachix.org-1:5kWA6DwOg176rSqU8TOTBXWxsDB4LoCMfGfTgL5qCAE=` [flake.nix:15-17]().

### Supported Systems
The flake supports the following architectures and operating systems [flake.nix:30-35]():
* `x86_64-linux`
* `aarch64-linux`
* `x86_64-darwin`
* `aarch64-darwin`

Sources: [flake.nix:1-35]()

## Package Definition

The unblob package is defined in `package.nix` and is built using `python3.pkgs.buildPythonApplication` [package.nix:49-49](). This definition bridges the Python source code, the Rust extension, and the necessary system-level extraction tools.

### Code Entity Mapping: Package Components

The following diagram associates specific Nix variables and functions with the dependencies they manage.

```mermaid
graph TD
    subgraph "Unblob_Package_Entity" [Unblob Package Entity]
        buildPythonApp["python3.pkgs.buildPythonApplication"]
        runtimeDeps["runtimeDeps"]
        pythonDeps["dependencies"]
        rustBuild["rustPlatform"]
    end
    
    buildPythonApp -->|"uses"| runtimeDeps
    buildPythonApp -->|"uses"| pythonDeps
    buildPythonApp -->|"uses"| rustBuild
    
    subgraph "Runtime_Tooling" [Runtime Tooling]
        e2fsprogs["e2fsprogs-nofortify"]
        erofsUtils["erofs-utils"]
        sevenzip["sevenzip"]
        sasquatch["sasquatch"]
        ubiReader["ubi_reader"]
    end
    
    subgraph "Build_Hooks" [Build Hooks]
        maturin["maturinBuildHook"]
        cargo["cargoSetupHook"]
        makeWrapper["makeWrapper"]
    end
    
    runtimeDeps --> e2fsprogs
    runtimeDeps --> erofsUtils
    runtimeDeps --> sevenzip
    
    buildPythonApp -->|"nativeBuildInputs"| maturin
    buildPythonApp -->|"nativeBuildInputs"| cargo
    buildPythonApp -->|"nativeBuildInputs"| makeWrapper
    
    makeWrapper -->|"wraps PATH with"| runtimeDeps
```
Sources: [package.nix:29-45](), [package.nix:78-100](), [package.nix:102-106](), [package.nix:122-124]()

### Key Package Features

1.  **Runtime Dependencies**: Tools required for extraction are listed in `runtimeDeps` [package.nix:29-45](). These are added to the application's `PATH` via `makeWrapperArgs` [package.nix:122-124]().
2.  **Rust Integration**: The package uses `maturinBuildHook` and `cargoSetupHook` to compile the Rust components defined in the `rust/` directory [package.nix:102-106](). It imports the cargo lock file to ensure reproducible Rust builds [package.nix:68-70]().
3.  **Source Filtering**: To prevent unnecessary rebuilds, `nix-filter` is used to include only relevant files like `Cargo.toml`, `pyproject.toml`, and the `python/` and `rust/` directories [package.nix:55-66]().
4.  **Dependency Adjustment**: Some dependencies are removed or relaxed during the Nix build to match available nixpkgs versions or because they are provided as CLI tools rather than Python libraries (e.g., `jefferson`, `ubi-reader`) [package.nix:110-118]().

Sources: [package.nix:29-150]()

## Overlays and Patches

The `overlay.nix` file provides custom versions of packages where the standard Nixpkgs version is insufficient for unblob's requirements.

| Overridden Package | Modification | Reason |
| :--- | :--- | :--- |
| `e2fsprogs-nofortify` | Disables `fortify3` hardening [overlay.nix:7-7]() | Compatibility with specific filesystem extraction [overlay.nix:4-4]() |
| `sevenzip` | Links `7zz` to `7z` [overlay.nix:16-16]() | Provides the command name expected by extractors [overlay.nix:11-25]() |
| `erofs-utils` | Overrides version to `1.8.10` [overlay.nix:28-28]() | Specific version requirement for EROFS handling [overlay.nix:27-35]() |

The `flake.nix` also includes a `devShells` definition that utilizes `uvVenvShellHook` and `patchVenvShellHook` to manage the development environment [flake.nix:103-105]().

Sources: [overlay.nix:1-38](), [flake.nix:101-140]()

## Development Shell

The development shell (accessible via `nix develop`) provides a hermetic environment for contributors.

*   **Tools**: Includes `cargo`, `rustc`, `just`, `deadnix`, and `statix` [flake.nix:107-115]().
*   **Venv Patches**: Automatically patches shared libraries for `python-magic` and `cairocffi` to ensure they can find `libmagic` and `libcairo` within the Nix store [flake.nix:126-139]().
*   **Pre-commit Hooks**: The `.pre-commit-config.yaml` is configured to use these tools, including `ruff`, `nixfmt`, and `cargo-clippy` [ .pre-commit-config.yaml:19-83]().

Sources: [flake.nix:95-142](), [.pre-commit-config.yaml:1-104]()

## Legacy Compatibility

For environments not yet using Nix Flakes, unblob provides:
*   `default.nix`: Uses `flake-compat` to expose the flake's default package [default.nix:1-11]().
*   `shell.nix`: Uses `flake-compat` to expose the flake's development shell [shell.nix:1-26]().

These files read the `flake.lock` to fetch the exact same dependency versions as the flake-based build [shell.nix:11-15]().

Sources: [default.nix:1-11](), [shell.nix:1-26]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-dependencies/action.yml](.github/actions/setup-dependencies/action.yml)
- [.github/actions/setup-git-lfs/action.yml](.github/actions/setup-git-lfs/action.yml)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/build-nix.yml](.github/workflows/build-nix.yml)
- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [Dockerfile](Dockerfile)
- [docs/api.md](docs/api.md)
- [docs/development.md](docs/development.md)
- [docs/extractors.md](docs/extractors.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This page provides guidance for contributors to the unblob project, detailing how to set up a development environment, run tests, understand the continuous integration pipeline, and contribute new format handlers. For information about using unblob as a tool, see [Overview](#1) and [Installation](#1.2).

## Setting Up a Development Environment

Before you can contribute to unblob, you need to set up your development environment with the necessary tools and dependencies.

### Required Tools

To develop unblob, you'll need the following tools:

- **Python**: Version 3.10 or above (3.9 is the minimum, but 3.10+ is used in CI) [[docs/development.md:29-30](), [.github/workflows/CI.yml:96-96]()]
- **Git**: For version control [[docs/development.md:32-33]()]
- **Git LFS**: For handling large integration test files [[docs/development.md:41-42]()]
- **pre-commit**: For running checks like linters and formatters [[docs/development.md:38-40]()]
- **Rust**: For building performance-critical components via `maturin` [[docs/development.md:44-46]()]
- **uv**: The primary package manager for Python dependencies [[docs/development.md:35-36]()]

### Environment Setup Process

The diagram below shows the process for setting up a development environment:

```mermaid
flowchart TB
    start["Start Development Setup"] --> prereqs["Install Prerequisites"]
    prereqs --> clone["Clone Repository"]
    
    subgraph prereq["Prerequisites"]
        python["Python 3.10+"]
        git["Git"]
        gitlfs["Git LFS"]
        precommit["pre-commit"]
        rust["Rust Toolchain"]
        uv["uv Package Manager"]
    end
    
    subgraph setup["Setup Process"]
        clone --> lfs["Set up Git LFS: git lfs install"]
        lfs --> lfscheck["Git LFS checkout"]
        lfscheck --> deps["Install Dependencies: uv sync --all-extras --dev"]
        deps --> hooks["Set up pre-commit: pre-commit install"]
        hooks --> ready["Ready for Development"]
    end
    
    python -.-> prereqs
    git -.-> prereqs
    gitlfs -.-> prereqs
    precommit -.-> prereqs
    rust -.-> prereqs
    uv -.-> prereqs
```

Sources: [docs/development.md:25-106](), [.github/actions/setup-dependencies/action.yml:1-51]()

For detailed instructions, see [Setting Up Development Environment](#4.1).

## Testing

The testing framework consists of unit tests, integration tests, and Rust-specific tests. Integration tests are especially important for verifying the functionality of format handlers and require Git LFS to be initialized.

```mermaid
flowchart TB
    subgraph teststruct["Test Structure"]
        unit["Unit Tests"]
        integration["Integration Tests"]
        rust["Rust Math/Sandbox Tests"]
    end
    
    subgraph testcmds["Testing Commands"]
        pytest["uv run pytest --with-e2e"]
        cargotest["cargo test"]
    end
    
    subgraph integprocess["Integration Test Process"]
        input["tests/integration/.../__input__"]
        rununblob["unblob Engine"]
        compare["Verification"]
        expected["tests/integration/.../__output__"]
    end
    
    unit --> pytest
    integration --> pytest
    rust --> cargotest
    
    input --> rununblob
    rununblob --> compare
    expected --> compare
```

Sources: [docs/development.md:119-126](), [.github/workflows/CI.yml:113-113](), [.github/workflows/CI.yml:137-137]()

For details on test fixtures and running the full suite, see [Testing](#4.2).

## CI/CD Pipeline

The unblob project uses GitHub Actions for continuous integration and deployment. The pipeline automates building, testing, and multi-platform distribution.

```mermaid
flowchart TB
    trigger["Push / PR / Tag"] --> ci[".github/workflows/CI.yml"]
    
    subgraph checks["Static Analysis"]
        precommit["check_pre_commit"]
        pyright["check_pyright"]
        codeql["CodeQL Scan"]
    end
    
    subgraph tests["Execution"]
        pytests["run_python_tests (3.10-3.14)"]
        rusttests["run_rust_tests (Linux/macOS)"]
    end
    
    subgraph artifacts["Build & Release"]
        linuxwheels["build_linux_wheels (x86_64/aarch64)"]
        macoswheels["build_macos_wheels"]
        docker["build-image (GHCR)"]
        pypi["release (PyPI)"]
    end
    
    ci --> checks
    checks --> tests
    tests --> artifacts
```

Sources: [.github/workflows/CI.yml:1-153](), [.github/workflows/codeql-analysis.yml:1-53](), [.github/workflows/scorecard.yml:1-48]()

For details on workflow triggers and release management, see [CI/CD](#4.3).

## Writing Handlers for New Formats

Contributing to unblob often involves adding support for new file formats by creating a handler class.

### Handler Types

- **Handler**: Base abstract class for searching and validating chunks [[docs/development.md:133-152]()].
- **StructHandler**: Specialization for formats defined by C structures [[docs/development.md:173-192]()].
- **DirectoryHandler**: Used for multi-file formats where data is split across volumes [[docs/index.md:105-109]()].

### Example Implementation

Every handler must define `PATTERNS` for `Hyperscan` and implement `calculate_chunk` to determine the `end_offset` [[docs/development.md:133-166]()].

```python
class MyFormatHandler(StructHandler):
    NAME = "myformat"
    PATTERNS = [HexString("4D 59 46 4D 54")] # "MYFMT"
    C_DEFINITIONS = "typedef struct { uint32 size; } header_t;"
    HEADER_STRUCT = "header_t"

    def calculate_chunk(self, file, start_offset):
        header = self.parse_header(file)
        return ValidChunk(start_offset=start_offset, end_offset=start_offset + header.size)
```

Sources: [docs/development.md:133-192](), [docs/index.md:84-110]()

## Documentation

Documentation is built using `mkdocs` with the `material` theme. The `Documentation` workflow automatically deploys changes from the `main` or `docs` branches to GitHub Pages [[.github/workflows/documentation.yml:1-33]()].

To build locally:
```bash
uv sync --only-group docs
uv run mkdocs serve
```

Sources: [.github/workflows/documentation.yml:21-32](), [docs/development.md:114-118]()

For the style guide and deployment details, see [Documentation](#4.4).

---

# Page: Setting Up Development Environment

# Setting Up Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [default.nix](default.nix)
- [deny.toml](deny.toml)
- [docs/api.md](docs/api.md)
- [docs/development.md](docs/development.md)
- [docs/extractors.md](docs/extractors.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [install-deps.sh](install-deps.sh)
- [overlay.nix](overlay.nix)
- [python/unblob/handlers/archive/partclone.py](python/unblob/handlers/archive/partclone.py)
- [shell.nix](shell.nix)
- [tests/integration/archive/partclone/__input__/floppy-144m.img](tests/integration/archive/partclone/__input__/floppy-144m.img)
- [tests/integration/archive/partclone/__input__/fs_dev0.partclone.img](tests/integration/archive/partclone/__input__/fs_dev0.partclone.img)
- [tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored](tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored)
- [tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored_extract/lost+found/.gitkeep](tests/integration/archive/partclone/__output__/floppy-144m.img_extract/partclone.restored_extract/lost+found/.gitkeep)
- [tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored](tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored)
- [tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored_extract/lost+found/.gitkeep](tests/integration/archive/partclone/__output__/fs_dev0.partclone.img_extract/partclone.restored_extract/lost+found/.gitkeep)
- [tests/test_parser.py](tests/test_parser.py)

</details>



This guide provides instructions for setting up a development environment for contributing to the unblob project. It covers prerequisites, installation options, and configuration of development tools.

## Prerequisites

Before you begin developing for unblob, ensure you have these required tools installed:

| Tool | Minimum Version | Purpose |
|------|-----------------|---------|
| Python | 3.9+ | Primary development language [docs/development.md:29-30]() |
| git | Any recent | Version control system [docs/development.md:32-33]() |
| uv | Latest | Python dependency management [docs/development.md:35-36]() |
| Rust | Latest via rustup | Required for building Rust components [docs/development.md:44-46]() |
| pre-commit | Latest | Run code quality checks automatically [docs/development.md:38-39]() |
| Git LFS | Latest | Handle large test files [docs/development.md:41-42]() |
| pyenv (optional) | Latest | Manage multiple Python versions [docs/development.md:48-52]() |

Sources: [docs/development.md:25-52]()

## Development Environment Architecture

### Development Tools and Dependencies

The following diagram maps the high-level development requirements to the specific tools and configurations used in the codebase.

```mermaid
graph TD
    subgraph "Developer Environment"
        Git["Git + Git LFS"]
        Python["Python 3.9+"]
        Rust["Rust Toolchain"]
        PreCommit["pre-commit"]
    end
    
    subgraph "Package Management"
        UV["uv"]
        UV --> PyDeps["Python Dependencies"]
        Cargo["Cargo"]
        Cargo --> RustDeps["Rust Dependencies"]
    end
    
    subgraph "Code Quality Tools"
        Ruff["ruff (Linting & Formatting)"]
        PreCommit --> Ruff
        PreCommit --> CargoFmt["cargo fmt"]
        PreCommit --> CargoClippy["cargo clippy"]
        PreCommit --> Taplo["taplo (TOML)"]
        PreCommit --> NixFmt["nixfmt"]
        PreCommit --> Statix["statix (Nix Lint)"]
    end
    
    subgraph "Reproducible Environment"
        Nix["Nix Flake"]
        Nix --> DevShell["devShells.default"]
        DevShell --> ShellHooks["uvVenvShellHook"]
    end
    
    Git --> Repo[".git/"]
    Python --> UV
    Rust --> Cargo
    UV --> Venv[".venv/"]
```

Sources: [.pre-commit-config.yaml:17-83](), [flake.nix:95-125](), [docs/development.md:27-52]()

### Development Workflow

The development workflow is designed to ensure code quality through local hooks and CI validation.

```mermaid
flowchart TD
    Clone["git clone"] --> LFS["git lfs install"]
    LFS --> Setup["Environment Setup"]
    
    subgraph "Setup Methods"
        UVSync["uv sync --all-extras --dev"]
        NixDev["nix develop"]
    end
    
    Setup --> UVSync
    Setup --> NixDev
    
    UVSync --> PCInstall["pre-commit install"]
    NixDev --> PCInstall
    
    PCInstall --> Edit["Edit Code"]
    Edit --> PCRun["pre-commit hooks"]
    PCRun --> Pytest["uv run pytest"]
    Pytest --> Commit["git commit"]
```

Sources: [docs/development.md:53-125](), [.pre-commit-config.yaml:1-83]()

## Setting Up the Development Environment

### Cloning the Repository

1. Clone the repository:
   ```bash
   git clone https://github.com/onekey-sec/unblob.git
   cd unblob
   ```

2. Set up Git LFS to handle large test files. This is mandatory for the integration test suite:
   ```bash
   git lfs install
   ```

   If you cloned the repository before installing Git LFS, run:
   ```bash
   git lfs pull
   git lfs checkout
   ```

Sources: [docs/development.md:53-70]()

### Installing Dependencies

There are two primary ways to set up your development environment:

#### Option 1: Using UV (Recommended)

`uv` is the package manager used for Python dependencies [docs/development.md:35-36]().

1. Install all dependencies, including development tools and all optional extras:
   ```bash
   uv sync --all-extras --dev
   ```

2. Run `unblob` or tests through `uv run` to ensure the virtual environment is used:
   ```bash
   uv run unblob
   uv run pytest tests -v
   ```

Sources: [docs/development.md:85-112]()

#### Option 2: Using Nix

For a fully reproducible environment that includes system-level dependencies (like `libmagic` and `hyperscan`), use the provided Nix flake [flake.nix:1-20]().

1. Enter the development shell:
   ```bash
   nix develop
   ```

The `devShells.default` in `flake.nix` provides:
- **Shell Hooks**: `uvVenvShellHook` and `patchVenvShellHook` to manage the Python environment [flake.nix:103-104]().
- **System Dependencies**: `libz`, `cargo`, `rustc`, and `nodejs` (for pyright) [flake.nix:109-117]().
- **Runtime Dependencies**: All external extractors required by `unblob` [flake.nix:119]().
- **Venv Patches**: Fixes for libraries like `python-magic` and `cairocffi` to find Nix-store paths for shared libraries [flake.nix:126-139]().

Sources: [flake.nix:95-142](), [docs/installation.md:166-177]()

## Development Tools

### Pre-commit Hooks

unblob uses `pre-commit` to automate code quality checks [.pre-commit-config.yaml:1-4]().

1. Install the hooks:
   ```bash
   pre-commit install
   ```

2. The following checks are performed:
   - **Python**: `ruff` for linting and formatting [ .pre-commit-config.yaml:19-32]().
   - **Nix**: `nixfmt` for formatting, `statix` and `deadnix` for linting [.pre-commit-config.yaml:33-54]().
   - **Rust**: `cargo fmt` and `cargo clippy` [.pre-commit-config.yaml:66-77]().
   - **Security**: `semgrep` to check for `StructParser` size shadowing [.pre-commit-config.yaml:60-65]().

Sources: [.pre-commit-config.yaml:1-104](), [docs/development.md:114-118]()

### Building Rust Extensions

Some performance-critical parts of `unblob` are implemented in Rust. During development, these are built using `maturin` (managed via `uv`).

1. Build the Rust extension and install it in the current virtual environment:
   ```bash
   uv run maturin develop
   ```

Sources: [docs/development.md:44-46](), [flake.nix:110-114]()

## Running Tests

unblob uses `pytest` for its test suite [docs/development.md:121]().

```bash
uv run pytest tests/
```

**Note**: Integration tests located in `tests/integration` rely on Git LFS files. If these files are not pulled, the tests will fail [docs/development.md:122-125]().

Sources: [docs/development.md:119-126]()

## Troubleshooting

- **Permissions in Docker**: When developing using the Docker container, ensure the host `uid:gid` matches the container's `unblob` user to avoid permission issues with bind mounts [Dockerfile:4-5](), [docs/installation.md:73-88]().
- **Nix Substituters**: To speed up the Nix environment setup, add the `unblob` Cachix substituter [flake.nix:13-18]().
- **e2fsprogs issues**: If encountering issues with `e2fsprogs`, the project provides a patched version `e2fsprogs-nofortify` via the Nix overlay [overlay.nix:4-9]().

Sources: [Dockerfile:1-23](), [flake.nix:13-18](), [overlay.nix:4-9]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fuzzing/search_chunks_fuzzer.py](fuzzing/search_chunks_fuzzer.py)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [python/unblob/extractors/command.py](python/unblob/extractors/command.py)
- [python/unblob/finder.py](python/unblob/finder.py)
- [python/unblob/handlers/archive/netgear/trx.py](python/unblob/handlers/archive/netgear/trx.py)
- [python/unblob/handlers/compression/uzip.py](python/unblob/handlers/compression/uzip.py)
- [python/unblob/iter_utils.py](python/unblob/iter_utils.py)
- [python/unblob/processing.py](python/unblob/processing.py)
- [python/unblob/testing.py](python/unblob/testing.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/plugins/__assets__/directory_of_plugin_files/first.py](tests/plugins/__assets__/directory_of_plugin_files/first.py)
- [tests/plugins/__assets__/directory_of_plugin_files/second.py](tests/plugins/__assets__/directory_of_plugin_files/second.py)
- [tests/plugins/__assets__/directory_of_plugin_packages/first/__init.py](tests/plugins/__assets__/directory_of_plugin_packages/first/__init.py)
- [tests/plugins/__assets__/directory_of_plugin_packages/first/__init__.py](tests/plugins/__assets__/directory_of_plugin_packages/first/__init__.py)
- [tests/plugins/__assets__/directory_of_plugin_packages/first/module.py](tests/plugins/__assets__/directory_of_plugin_packages/first/module.py)
- [tests/plugins/__assets__/directory_of_plugin_packages/second/__init__.py](tests/plugins/__assets__/directory_of_plugin_packages/second/__init__.py)
- [tests/plugins/__assets__/single_file_plugin.py](tests/plugins/__assets__/single_file_plugin.py)
- [tests/plugins/test_plugins.py](tests/plugins/test_plugins.py)
- [tests/test_cleanup.py](tests/test_cleanup.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_finder.py](tests/test_finder.py)
- [tests/test_handlers.py](tests/test_handlers.py)
- [tests/test_sandbox.py](tests/test_sandbox.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document details the testing framework for the unblob project. It covers the implementation of unit tests, integration tests, end-to-end (E2E) tests, handler tests, and fuzzing. It also explains the test fixture structure and how to run tests locally and in CI.

## Testing Overview

Unblob uses a multi-layered testing strategy to ensure the reliability of its extraction engine. The project relies on `pytest` for the Python test suite and `cargo test` for Rust components.

```mermaid
graph TD
    subgraph "Test Suite Architecture"
        PYTEST["pytest Runner"]
        HANDLER_TESTS["Handler Integration Tests\n(test_handlers.py)"]
        CLI_TESTS["CLI & Integration Tests\n(test_cli.py)"]
        UNIT_TESTS["Unit Tests\n(test_finder.py, etc.)"]
        FUZZING["Atheris Fuzzing\n(search_chunks_fuzzer.py)"]
        RUST_TESTS["Rust Unit Tests\n(cargo test)"]
    end

    subgraph "Data Flow"
        INTEGRATION_DATA["tests/integration/"]
        EXTRACT_ROOT["Temporary Extraction Root"]
        REPORTS["ProcessResult / TaskResult"]
    end

    PYTEST --> HANDLER_TESTS
    PYTEST --> CLI_TESTS
    PYTEST --> UNIT_TESTS
    HANDLER_TESTS --> INTEGRATION_DATA
    HANDLER_TESTS --> EXTRACT_ROOT
    EXTRACT_ROOT --> REPORTS
    FUZZING --> PYTEST
```

Sources: [tests/test_handlers.py:1-25](), [tests/test_cli.py:1-34](), [pyproject.toml:173-186]()

## Running Tests Locally

### Environment Setup
Tests should be run using `uv` to ensure all dependencies, including development and test groups, are present.

```bash
uv run pytest
```

### Test Configuration
The project defines strict coverage requirements and test exclusions in `pyproject.toml`:
*   **Coverage**: Minimum 90% coverage is enforced via `pytest-cov` [pyproject.toml:174-174]().
*   **Exclusions**: Directories like `*_extract` and `tests/integration` are excluded from standard recursion to prevent infinite loops during extraction tests [pyproject.toml:178-186]().

Sources: [pyproject.toml:42-56](), [pyproject.toml:173-196]()

## Handler Integration Tests

Handler tests are dynamically generated from the `tests/integration` directory. This ensures that every supported format has a corresponding real-world sample.

### Test Structure
The `test_handlers.py` script uses `gather_integration_tests` to find test cases [tests/test_handlers.py:48-50](). Each test case must follow this structure:
*   `__input__/`: Contains the original binary file [tests/test_handlers.py:4-6]().
*   `__output__/`: Contains the expected extracted files [tests/test_handlers.py:7-8]().

### Execution Logic
For each input file, unblob:
1.  Runs `process_file` within a `Sandbox` [tests/test_handlers.py:77-79]().
2.  Validates the `ProcessResult` using `check_result` [tests/test_handlers.py:80-80]().
3.  Compares the resulting directory against the `__output__` reference using a recursive `diff` command [python/unblob/testing.py:67-99]().

```mermaid
sequenceDiagram
    participant T as test_all_handlers
    participant S as Sandbox
    participant P as process_file
    participant U as check_output_is_the_same
    
    T->>S: Initialize (AccessFS rules)
    T->>S: run(process_file, config, input_file)
    S->>P: Execute Extraction
    P-->>T: Return ProcessResult
    T->>U: Compare extract_dir vs reference_dir
    U->>U: subprocess.run(["diff", "-r", ...])
```

Sources: [tests/test_handlers.py:51-83](), [python/unblob/testing.py:27-49](), [python/unblob/testing.py:67-99]()

## Unit and Functional Tests

### Finder and Search Logic
`tests/test_finder.py` validates the chunk detection engine. It uses mock handlers (e.g., `TestHandlerA`, `TestHandlerB`) to verify:
*   Hyperscan database building and caching [tests/test_finder.py:77-98]().
*   Overlap handling and "inner-chunk" ignoring [tests/test_finder.py:131-143]().
*   Large chunk processing exceeding `DEFAULT_BUFSIZE` [tests/test_finder.py:189-216]().

### CLI and Configuration
`tests/test_cli.py` uses `click.testing.CliRunner` to verify command-line arguments and external dependency detection [tests/test_cli.py:86-115](). It tests the `ExtractionConfig` mapping, ensuring flags like `--depth` or `--process-num` correctly populate the internal model [tests/test_cli.py:239-260]().

Sources: [tests/test_finder.py:11-75](), [tests/test_cli.py:86-124]()

## Sandboxing and Security Tests

Sandboxing tests ensure that extractors cannot access files outside the designated extraction root.
*   **Platform Constraint**: These tests are skipped on non-Linux platforms as they require Landlock LSM [tests/test_sandbox.py:9-11]().
*   **Access Control**: `test_access_outside_sandbox_is_not_possible` verifies that a `PermissionError` is raised when trying to `mkdir` or `touch` files outside the sandbox [tests/test_sandbox.py:49-58]().

Sources: [tests/test_sandbox.py:1-58](), [python/unblob/sandbox.py:20-20]()

## Fuzzing

Unblob utilizes `atheris` for coverage-guided fuzzing of the core search engine.
*   **Target**: The primary fuzzer targets `search_chunks` in `fuzzing/search_chunks_fuzzer.py` [fuzzing/search_chunks_fuzzer.py:39-64]().
*   **Optimization**: The `Command.extract` method is monkey-patched during fuzzing to avoid the overhead of spawning subprocesses [fuzzing/search_chunks_fuzzer.py:34-35]().

Sources: [fuzzing/search_chunks_fuzzer.py:1-70](), [pyproject.toml:65-67]()

## Test Fixtures and Utilities

The `python/unblob/testing.py` module provides essential utilities for test authors:

| Utility | Description |
| :--- | :--- |
| `unhex` | Converts a hexdump string (with comments and squeezing support) back to bytes [python/unblob/testing.py:115-133](). |
| `extraction_config` | A pytest fixture that provides a pre-configured `ExtractionConfig` with a temporary root [python/unblob/testing.py:52-64](). |
| `check_result` | Validates that a `ProcessResult` contains no unexpected error reports [python/unblob/testing.py:101-113](). |

Sources: [python/unblob/testing.py:1-216](), [tests/conftest.py:27-31]()

---

# Page: CI/CD

# CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-dependencies/action.yml](.github/actions/setup-dependencies/action.yml)
- [.github/actions/setup-git-lfs/action.yml](.github/actions/setup-git-lfs/action.yml)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/build-nix.yml](.github/workflows/build-nix.yml)
- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) system used in the unblob project. It covers the various GitHub Actions workflows that automate testing, building, and deployment processes, including multi-platform wheel generation and security scanning.

## Overview

The unblob project uses GitHub Actions for its CI/CD pipelines. These pipelines automate checking code quality, running tests, building packages, and deploying releases. The system ensures that code meets quality standards before merging and that releases are properly built, tested, and published.

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        Push["Push to main"]
        Tag["Tag creation"]
        PR["Pull Request"]
        MG["Merge Group"]
        Manual["Manual trigger"]
    end

    subgraph "Main CI Pipeline (CI.yml)"
        QualityChecks["Quality Checks"]
        Tests["Tests"]
        Builds["Builds"]
        DockerImage["Docker Images"]
        Release["Release"]
    end
    
    subgraph "Auxiliary Pipelines"
        Docs["Documentation Pipeline (documentation.yml)"]
        PRChecks["PR Validation (check-mergeable.yml)"]
        Security["Security Scanning (codeql-analysis.yml)"]
        NixBuild["Nix Build (build-nix.yml)"]
    end
    
    Push --> MainCI["Main CI Workflow"]
    Tag --> MainCI
    PR --> MainCI
    MG --> MainCI
    Manual --> MainCI
    
    MainCI --> QualityChecks
    QualityChecks --> Tests
    Tests --> Builds
    Builds --> DockerImage
    Builds --> Release
    
    Push --> Docs
    PR --> PRChecks
    Push --> Security
    PR --> Security
    Push --> NixBuild
```

Sources: [.github/workflows/CI.yml:3-11](), [.github/workflows/documentation.yml:3-7](), [.github/workflows/check-mergeable.yml:3-5](), [.github/workflows/codeql-analysis.yml:3-10](), [.github/workflows/build-nix.yml:2-7]()

## Main CI Workflow

The main CI workflow (`CI.yml`) is the primary pipeline that handles the core CI/CD processes.

### Workflow Triggers

The main CI workflow runs on:
- Push to the `main` branch [.github/workflows/CI.yml:4-6]()
- Tag creation (any tag) [.github/workflows/CI.yml:7-8]()
- Pull requests [.github/workflows/CI.yml:9]()
- Merge groups [.github/workflows/CI.yml:10]()
- Manual trigger with a `test_release` input to publish to Test PyPI [.github/workflows/CI.yml:11-17]()

### Job Structure and Dependencies

The workflow consists of several jobs with dependencies that determine the execution order.

```mermaid
flowchart TD
    subgraph "Quality Checks"
        PreCommit["check_pre_commit"]
        Pyright["check_pyright"]
        CheckDocs["check_documentation"]
    end
    
    subgraph "Tests"
        PythonTests["run_python_tests"]
        RustTests["run_rust_tests"]
    end
    
    subgraph "Build Artifacts"
        LinuxWheels["build_linux_wheels"]
        MacOSWheels["build_macos_wheels"]
        SDist["build_sdist"]
    end
    
    subgraph "Docker"
        BuildImage["build-image"]
        MergeImage["merge-and-push-image"]
    end
    
    subgraph "Publishing"
        ReleaseJob["release"]
    end
    
    PreCommit --> PythonTests
    Pyright --> PythonTests
    PreCommit --> RustTests
    
    PreCommit --> LinuxWheels
    PreCommit --> MacOSWheels
    PreCommit --> SDist
    
    LinuxWheels --> BuildImage
    BuildImage --> MergeImage
    
    PythonTests --> ReleaseJob
    RustTests --> ReleaseJob
    LinuxWheels --> ReleaseJob
    MacOSWheels --> ReleaseJob
    SDist --> ReleaseJob
```

Sources: [.github/workflows/CI.yml:92-92](), [.github/workflows/CI.yml:117-117](), [.github/workflows/CI.yml:157-157](), [.github/workflows/CI.yml:224-224](), [.github/workflows/CI.yml:292-293](), [.github/workflows/CI.yml:444-450]()

### Job Descriptions

#### Quality Checks

1. **Pre-commit Checks** (`check_pre_commit`): Runs pre-commit hooks, including `cargo-deny` for Rust dependency auditing [.github/workflows/CI.yml:30-55]().
2. **Type Checking** (`check_pyright`): Runs `pyright` using `uv` to ensure static type correctness [.github/workflows/CI.yml:56-71]().
3. **Documentation Check** (`check_documentation`): Verifies that the handlers documentation (`docs/handlers.md`) is up-to-date by running `unblob --build-handlers-doc` and checking for git diffs [.github/workflows/CI.yml:73-88]().

#### Tests

1. **Python Tests** (`run_python_tests`): Executes `pytest --with-e2e` across Python versions 3.10 through 3.14 [.github/workflows/CI.yml:90-113]().
2. **Rust Tests** (`run_rust_tests`): Runs `cargo test` and `cargo bench` on Ubuntu and macOS, using `sccache` to speed up compilation [.github/workflows/CI.yml:115-143]().

#### Build Artifacts

1. **Linux Wheels** (`build_linux_wheels`): Uses `maturin-action` to build `manylinux2014` and `musllinux_1_1` wheels for `x86_64` and `aarch64` [.github/workflows/CI.yml:154-190]().
2. **macOS Wheels** (`build_macos_wheels`): Builds wheels for Apple Silicon and Intel macOS [.github/workflows/CI.yml:222-254]().
3. **Source Distribution** (`build_sdist`): Generates the Python source distribution [.github/workflows/CI.yml:282-288]().

#### Docker and Release

Docker images are built for multiple architectures, scanned with Anchore, and pushed to `ghcr.io/onekey-sec/unblob` [.github/workflows/CI.yml:23-23](), [.github/workflows/CI.yml:290-394](). The `release` job publishes to PyPI or Test PyPI and generates artifact attestations [.github/workflows/CI.yml:441-479]().

## Nix Build Workflow

The `build-nix.yml` workflow ensures that the Nix flake and package definitions remain valid across different operating systems and architectures.

| Architecture | OS | Job Name |
|--------------|----|----------|
| x86_64-linux | ubuntu-latest | Build Nix - x86_64-linux.ubuntu-latest |
| aarch64-linux | ubuntu-24.04-arm | Build Nix - aarch64-linux.ubuntu-24.04-arm |
| x86_64-darwin | macos-15-intel | Build Nix - x86_64-darwin.macos-15-intel |
| aarch64-darwin | macos-15 | Build Nix - aarch64-darwin.macos-15 |

The workflow uses `cachix/install-nix-action` to set up Nix and `cachix/cachix-action` to interact with the `unblob` binary cache [.github/workflows/build-nix.yml:32-41](). It executes `nix flake check -L` to validate the entire flake configuration [.github/workflows/build-nix.yml:43]().

Sources: [.github/workflows/build-nix.yml:12-44]()

## Dependency Management Actions

The project uses composite actions to standardize environment setup across workflows.

### setup-dependencies

This action (`.github/actions/setup-dependencies/action.yml`) encapsulates the complex setup required for unblob:
- **System Dependencies**: Optionally runs `install-deps.sh` to install 3rd party extractors [.github/actions/setup-dependencies/action.yml:20-23]().
- **Rust Caching**: Configures `sccache` for Rust compilation [.github/actions/setup-dependencies/action.yml:25-33]().
- **Python/uv**: Installs `uv`, syncs the project with specific dependency groups (e.g., `test`, `type`, `check`), and ensures `pip` is available [.github/actions/setup-dependencies/action.yml:35-56]().

### setup-git-lfs

This action (`.github/actions/setup-git-lfs/action.yml`) manages large test fixtures:
- Creates a hash list of LFS files [.github/actions/setup-git-lfs/action.yml:7]().
- Uses `actions/cache` to cache the `.git/lfs` directory, keyed by the asset IDs [.github/actions/setup-git-lfs/action.yml:10-14]().
- Performs a `git lfs pull` to retrieve the actual binary data [.github/actions/setup-git-lfs/action.yml:16-17]().

Sources: [.github/actions/setup-dependencies/action.yml:1-57](), [.github/actions/setup-git-lfs/action.yml:1-19]()

## Security and Compliance

The CI/CD pipeline includes several layers of security analysis:

1. **CodeQL Scan**: Performs static analysis for Python vulnerabilities on pushes to main and a weekly schedule [.github/workflows/codeql-analysis.yml:1-53]().
2. **OpenSSF Scorecard**: Evaluates the project against OpenSSF security best practices, uploading results to the GitHub Security tab [.github/workflows/scorecard.yml:1-48]().
3. **Linear History Check**: The `check-mergeable.yml` workflow enforces a linear git history by verifying that PR heads are rebased on the base branch and do not contain merge commits [.github/workflows/check-mergeable.yml:11-41]().
4. **Dependency Auditing**: `cargo-deny` is executed during the pre-commit check to identify vulnerable Rust crates or licensing issues [.github/workflows/CI.yml:50-51]().

Sources: [.github/workflows/codeql-analysis.yml:1-53](), [.github/workflows/scorecard.yml:1-48](), [.github/workflows/check-mergeable.yml:1-41](), [.github/workflows/CI.yml:50-51]()

## Documentation Deployment

The `documentation.yml` workflow automates the publishing of the project website:
- **Trigger**: Push to `main` or `docs` branches [.github/workflows/documentation.yml:3-7]().
- **Process**: Syncs only the `docs` dependency group using `uv` and runs `mkdocs gh-deploy --force` [.github/workflows/documentation.yml:28-32]().

Sources: [.github/workflows/documentation.yml:1-33]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-dependencies/action.yml](.github/actions/setup-dependencies/action.yml)
- [.github/actions/setup-git-lfs/action.yml](.github/actions/setup-git-lfs/action.yml)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/build-nix.yml](.github/workflows/build-nix.yml)
- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [docs/ArtegraSans-Regular.ttf](docs/ArtegraSans-Regular.ttf)
- [docs/extra.css](docs/extra.css)
- [docs/favicon.png](docs/favicon.png)
- [docs/formats.md](docs/formats.md)
- [docs/guide.md](docs/guide.md)
- [docs/logo.svg](docs/logo.svg)
- [docs/privacy.md](docs/privacy.md)
- [docs/publications.md](docs/publications.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page describes how documentation is structured, built, and maintained for the unblob project. It covers the documentation system's organization, the automated build process via GitHub Actions, and the integration of codebase metadata into the documentation.

## Documentation System Overview

unblob uses **MkDocs** with the **Material theme** to generate its documentation website. The documentation is hosted on GitHub Pages at [https://unblob.org/](https://unblob.org/). This setup provides a responsive, searchable, and visually appealing documentation site that's easy to update and maintain.

```mermaid
graph TD
    root["Repository Root"]
    mkdocs["mkdocs.yml (Configuration)"]
    docs["docs/ (Documentation Source)"]
    
    contentFiles["Content Files:
    - index.md (About)
    - guide.md (User Guide)
    - installation.md
    - formats.md (Supported Formats)
    - extractors.md
    - development.md
    - api.md (API Reference)
    - glossary.md
    - publications.md
    - support.md"]
    
    assets["Assets:
    - logo.svg
    - favicon.png
    - ArtegraSans-Regular.ttf
    - extra.css"]
    
    root --> mkdocs
    root --> docs
    docs --> contentFiles
    docs --> assets
```

Sources: [mkdocs.yml:1-20](), [docs/extra.css:1-4](), [docs/logo.svg:1-1](), [docs/formats.md:1-24]()

## MkDocs Configuration

The documentation system is configured through the `mkdocs.yml` file, which defines the site structure, appearance, plugins, and various other settings.

```mermaid
graph TD
    mkdocsYml["mkdocs.yml"]
    
    siteInfo["Site Information:
    - site_name: unblob - extract everything!
    - site_author: ONEKEY developers
    - site_url: https://unblob.org/"]
    
    nav["Navigation Structure:
    - About: index.md
    - User Guide: guide.md
    - Formats: formats.md
    - Extractors: extractors.md
    - API: api.md"]
    
    markdownExt["Markdown Extensions:
    - toc (permalinks: true)
    - pymdownx.magiclink
    - pymdownx.snippets (base_path: docs)
    - pymdownx.highlight
    - admonition"]
    
    theme["Theme Configuration:
    - name: material
    - palette: Light/Dark toggle
    - features: navigation.instant, navigation.top, navigation.tabs"]
    
    plugins["Plugins:
    - search
    - mkdocstrings (API generation)
    - social (Social cards)"]
    
    mkdocsYml --> siteInfo
    mkdocsYml --> nav
    mkdocsYml --> markdownExt
    mkdocsYml --> theme
    mkdocsYml --> plugins
```

Sources: [mkdocs.yml:1-75]()

## Automated Documentation Generation

A key feature of unblob's documentation is the automated generation of supported format details. The `unblob` CLI includes a command `--build-handlers-doc` which inspects the registered handlers and generates a Markdown summary.

### Handler Documentation Workflow
The CI pipeline ensures that `docs/handlers.md` is always up-to-date with the actual handlers defined in the code. If a developer adds a new handler but forgets to update the documentation, the CI check will fail.

```mermaid
sequenceDiagram
    participant CI as CI Workflow (Check - Documentation)
    participant CLI as unblob CLI
    participant FS as docs/handlers.md
    
    CI->>CLI: run unblob --build-handlers-doc docs/handlers.md
    CLI->>CLI: Inspect BUILTIN_HANDLERS
    CLI->>FS: Write handler capabilities & patterns
    CI->>FS: git diff --exit-code
    Note over CI,FS: Fails if generated file differs from checked-in file
```

Sources: [.github/workflows/CI.yml:73-89](), [docs/formats.md:21-23]()

## Build and Deployment Workflow

The documentation is built using `uv` to manage the environment and dependencies. Deployment is fully automated via GitHub Actions.

### Deployment Process
When changes are pushed to the `main` or `docs` branches, the `Documentation` workflow triggers:

1.  **Environment Setup**: Installs `uv` and Python 3.10 [.github/workflows/documentation.yml:21-26]().
2.  **Dependency Installation**: Syncs only the `docs` dependency group using `uv sync --only-group docs` [.github/workflows/documentation.yml:28-29]().
3.  **Site Generation & Deployment**: Executes `mkdocs gh-deploy --force` which builds the static site and pushes it to the `gh-pages` branch [.github/workflows/documentation.yml:31-32]().

Sources: [.github/workflows/documentation.yml:1-33]()

## Local Development and Preview

To maintain the documentation locally, developers should use the `uv` tool to ensure a consistent environment.

1.  **Install Documentation Dependencies**:
    ```bash
    uv sync --group docs
    ```
2.  **Generate Dynamic Content**:
    ```bash
    uv run unblob --build-handlers-doc docs/handlers.md
    ```
3.  **Run Preview Server**:
    ```bash
    uv run mkdocs serve
    ```
    This starts a local server (usually at `http://127.0.0.1:8000`) with live-reloading capabilities.

Sources: [.github/actions/setup-dependencies/action.yml:42-51](), [.github/workflows/CI.yml:87-88]()

## Theme and Styling

The documentation uses the **Material for MkDocs** theme with specific branding:
-   **Typography**: Custom "Artegra Sans" font defined in `docs/extra.css` [docs/extra.css:1-8]().
-   **Color Palette**: 
    -   Light Mode: Primary color `#002060` [docs/extra.css:10-13]().
    -   Dark Mode (Slate): Primary color `#002060` with accent `#00FFC8` [docs/extra.css:15-19]().
-   **Branding**: Custom logo (`logo.svg`) and favicon (`favicon.png`) [mkdocs.yml:45-46]().

Sources: [mkdocs.yml:43-58](), [docs/extra.css:1-33]()

## Social and Privacy Features

The site is configured with modern web features:
-   **Social Cards**: Automatically generated for pages using the `social` plugin [mkdocs.yml:70-74]().
-   **Analytics**: Integrated with Google Analytics (Property `G-RQC2V8NDHT`) [mkdocs.yml:87-89]().
-   **Consent Management**: A cookie consent banner is configured to manage user privacy preferences [mkdocs.yml:90-96]().

Sources: [mkdocs.yml:67-101]()

---

# Page: Rust Components

# Rust Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/unblob/_rust/__init__.pyi](python/unblob/_rust/__init__.pyi)
- [python/unblob/_rust/math_tools.pyi](python/unblob/_rust/math_tools.pyi)
- [python/unblob/_rust/sandbox.pyi](python/unblob/_rust/sandbox.pyi)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/benches/benches_main.rs](rust/benches/benches_main.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/math_tools.rs](rust/src/math_tools.rs)
- [rust/src/sandbox/mod.rs](rust/src/sandbox/mod.rs)

</details>



This document describes the performance-critical components implemented in Rust within the unblob project. Unblob utilizes Rust for operations where computational efficiency and memory safety are essential, particularly in statistical calculations and filesystem security. For information on the main processing engine, see [Processing Engine](#2.1).

## Overview

Unblob integrates Rust components through PyO3 bindings to enhance performance in two critical areas:

1.  **Mathematical Tools**: Statistical functions for analyzing binary data, including entropy and chi-square calculations. For details, see [Math Tools](#5.1).
2.  **Sandboxing**: Secure filesystem access restrictions for safe extraction operations. For details, see [Sandbox Implementation](#5.2).

### Architecture Mapping

The following diagram maps high-level system responsibilities to the specific Rust code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Entropy["Entropy Analysis"]
        Randomness["Randomness Testing"]
        Security["Extraction Security"]
    end

    subgraph "Code Entity Space (Rust)"
        MathTools["rust/src/math_tools.rs"]
        Sandbox["rust/src/sandbox/mod.rs"]
        
        Entropy -->|implemented by| shannon_entropy["shannon_entropy()"]
        Randomness -->|implemented by| chi_square_probability["chi_square_probability()"]
        Security -->|implemented by| py_restrict_access["py_restrict_access()"]
        
        shannon_entropy --- MathTools
        chi_square_probability --- MathTools
        py_restrict_access --- Sandbox
    end

    subgraph "Python Bindings"
        PyMath["unblob._rust.math"]
        PySandbox["unblob._rust.sandbox"]
    end

    MathTools -->|PyO3| PyMath
    Sandbox -->|PyO3| PySandbox
```

Sources: [rust/src/lib.rs:1-15](), [rust/src/math_tools.rs:1-80](), [rust/src/sandbox/mod.rs:1-127]()

## Integration with Python

The Rust code is compiled into a native extension module named `_rust`, which exposes functionality to the Python side through PyO3 bindings. The entry point for this integration is the `_rust` PyModule which initializes the submodules.

```mermaid
graph TD
    subgraph "Python Import"
        PyImport["import unblob._rust"]
    end

    subgraph "Rust Extension (unblob-rust)"
        ModuleInit["_rust function (#[pymodule])"]
        ModuleInit -->|calls| MathInit["math_tools::init_module"]
        ModuleInit -->|calls| SandboxInit["sandbox::init_module"]
        
        MathInit -->|registers| MathFuncs["shannon_entropy<br/>chi_square_probability"]
        SandboxInit -->|registers| SandboxFuncs["restrict_access<br/>AccessFS Class"]
    end

    PyImport -->|loads| ModuleInit
```

Sources: [rust/src/lib.rs:4-15](), [rust/src/math_tools.rs:66-80](), [rust/src/sandbox/mod.rs:109-126]()

## Math Tools

The `math_tools` module provides statistical functions used to analyze binary data, particularly for identifying unknown data chunks and assessing data randomness.

*   **Shannon Entropy**: Calculates the information content or randomness of data (0.0 to 8.0 bits per byte). High entropy typically indicates compressed or encrypted data. [rust/src/math_tools.rs:4-22]()
*   **Chi-Square Probability**: Measures how well a byte distribution fits a uniform distribution, producing a probability value between 0.0 and 1.0. [rust/src/math_tools.rs:29-59]()

Both functions are exposed to Python and release the GIL during execution to allow parallel processing of multiple chunks. [rust/src/math_tools.rs:25-27](), [rust/src/math_tools.rs:62-64]()

For more details on implementation and benchmarking, see [Math Tools](#5.1).

Sources: [rust/src/math_tools.rs:1-80](), [python/unblob/_rust/math_tools.pyi:1-3]()

## Sandbox Implementation

The `sandbox` module provides secure file system isolation to prevent potential security issues (like path traversal or unauthorized writes) during extraction.

### AccessFS Rules

The sandbox defines several permission types through the `AccessFS` enum, which are mapped to Python static methods:

| Access Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Read** | `AccessFS::Read` | Read-only access to a path |
| **ReadWrite** | `AccessFS::ReadWrite` | Read and write access |
| **MakeReg** | `AccessFS::MakeReg` | Permission to create regular files |
| **MakeDir** | `AccessFS::MakeDir` | Permission to create directories |
| **RemoveDir** | `AccessFS::RemoveDir` | Permission to remove directories |
| **RemoveFile** | `AccessFS::RemoveFile` | Permission to remove files |

Sources: [rust/src/sandbox/mod.rs:10-17](), [rust/src/sandbox/mod.rs:77-107]()

### Platform Support

The sandbox implementation is currently available only on Linux systems that support the Landlock security mechanism. On other platforms, the sandbox will return a `NotImplemented` error. [rust/src/sandbox/mod.rs:1-3](), [rust/src/sandbox/mod.rs:21-29]()

For more details on the Landlock integration and usage, see [Sandbox Implementation](#5.2).

Sources: [rust/src/sandbox/mod.rs:19-62](), [python/unblob/_rust/sandbox.pyi:1-24]()

## Build System

The Rust components are built using **Maturin** as part of the unblob build process. The `Cargo.toml` configuration specifies a `cdylib` for the Python extension and an `rlib` for internal testing and benchmarking. [rust/Cargo.toml:9-14]()

### Dependencies

Key dependencies used in the Rust layer:
*   **pyo3**: Facilitates the Python-Rust bridge. [rust/Cargo.toml:21]()
*   **statrs**: Provides the statistical distributions used in math tools. [rust/Cargo.toml:23]()
*   **landlock**: Linux-specific crate for filesystem sandboxing. [rust/Cargo.toml:27]()
*   **criterion**: Used for performance benchmarking. [rust/Cargo.toml:31]()

Sources: [rust/Cargo.toml:19-32](), [Cargo.lock:1-192]()

---

# Page: Math Tools

# Math Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/unblob/_rust/__init__.pyi](python/unblob/_rust/__init__.pyi)
- [python/unblob/_rust/math_tools.pyi](python/unblob/_rust/math_tools.pyi)
- [python/unblob/_rust/sandbox.pyi](python/unblob/_rust/sandbox.pyi)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/benches/benches_main.rs](rust/benches/benches_main.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/math_tools.rs](rust/src/math_tools.rs)
- [rust/src/sandbox/mod.rs](rust/src/sandbox/mod.rs)
- [tests/rust/__init__.py](tests/rust/__init__.py)
- [tests/rust/test_math.py](tests/rust/test_math.py)
- [tests/rust/test_sandbox.py](tests/rust/test_sandbox.py)

</details>



This document describes the statistical analysis tools implemented in Rust for performance-critical mathematical operations in unblob. These functions are essential for analyzing binary data characteristics when processing unknown chunks in binary blobs.

## Overview

The Math Tools module provides two core statistical functions:

1.  **Shannon Entropy**: Measures the randomness or information density in data.
2.  **Chi-Squared Probability**: Evaluates how likely a dataset follows a uniform distribution.

These computationally intensive functions are implemented in Rust for optimal performance while being seamlessly accessible from Python via PyO3 bindings.

Sources: [rust/src/math_tools.rs:1-80](), [rust/Cargo.toml:19-25]()

## Module Architecture

### Math Tools Integration

The following diagram shows how the Rust implementation connects to the Python space via the `unblob._rust` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Analysis["Statistical Analysis"]
        Randomness["Randomness Detection"]
    end

    subgraph "Code Entity Space (Rust)"
        MT_RS["rust/src/math_tools.rs"]
        SE["shannon_entropy()"]
        CSP["chi_square_probability()"]
        PY_SE["py_shannon_entropy()"]
        PY_CSP["py_chi_square_probability()"]
        INIT["init_module()"]
    end

    subgraph "Code Entity Space (Python)"
        PY_MOD["unblob._rust.math"]
        PY_STUB["python/unblob/_rust/math_tools.pyi"]
    end

    MT_RS --> SE
    MT_RS --> CSP
    SE --> PY_SE
    CSP --> PY_CSP
    PY_SE --> INIT
    PY_CSP --> INIT
    INIT -- "binds to" --> PY_MOD
    PY_MOD -- "typed by" --> PY_STUB
    Analysis -- "implemented by" --> SE
    Randomness -- "evaluated by" --> CSP
```

Sources: [rust/src/math_tools.rs:4-80](), [rust/src/lib.rs:1-15](), [python/unblob/_rust/math_tools.pyi:1-3]()

## Shannon Entropy

Shannon entropy quantifies the average information content in a set of data. The function returns a value between 0.0 and 8.0 (for byte data), where:

*   **High values (near 8.0)**: Indicate high randomness, typical of compressed, encrypted, or random data.
*   **Low values**: Suggest structured data with patterns or repetition.

### Implementation Details

The implementation creates a frequency table of all 256 possible byte values, calculates their probabilities, and then applies the standard entropy formula: $H(X) = -\sum(p \cdot \log_2(p))$.

```mermaid
graph TD
    InputData["Input Byte Array"] -->|"processed by"| ShannonFunction["shannon_entropy()"]
    ShannonFunction -->|"step 1"| ByteFrequency["counts: [usize; 256]"]
    ByteFrequency -->|"step 2"| ProbabilityCalc["p = count / data.len()"]
    ProbabilityCalc -->|"step 3"| EntropyFormula["entropy -= p * p.log2()"]
    EntropyFormula -->|"returns"| EntropyScore["f64 (0.0-8.0)"]
```

Sources: [rust/src/math_tools.rs:4-22](), [rust/src/math_tools.rs:24-27]()

## Chi-Squared Probability

Chi-squared probability determines how likely a sample follows a uniform distribution. This test helps distinguish between truly random data and data with underlying patterns.

*   **Values near 1.0**: Indicate the data closely resembles a uniform distribution.
*   **Values near 0.0**: Suggest the data deviates significantly from uniformity.

### Implementation Details

The function utilizes the `statrs` crate for the Chi-squared distribution logic.

1.  Calculates the expected count for each byte value (file length ÷ 256).
2.  Computes the chi-square statistic: $\sum \frac{(observed - expected)^2}{expected}$.
3.  Determines the probability using the Chi-squared Cumulative Distribution Function (CDF) with 255 degrees of freedom.

```mermaid
graph TD
    InputBytes["data: &[u8]"] -->|"processed by"| ChiSquareFunction["chi_square_probability()"]
    ChiSquareFunction -->|"step 1"| ExpectedFreq["expected_count = len / 256"]
    ExpectedFreq -->|"step 2"| Frequencies["frequencies: [u32; 256]"]
    Frequencies -->|"step 3"| ChiStatistic["chi_square: f64"]
    ChiStatistic -->|"step 4"| StatrsDist["statrs::distribution::ChiSquared"]
    StatrsDist -->|"step 5"| CDFProbability["1.0 - chi_squared.cdf(chi_square)"]
    CDFProbability -->|"returns"| PValue["f64 (0.0-1.0)"]
```

Sources: [rust/src/math_tools.rs:29-59](), [rust/Cargo.toml:23-23]()

## Python Integration

The Math Tools module is exposed to Python through PyO3. A key performance feature is the use of `py.detach`, which allows the computation to run without holding the Python Global Interpreter Lock (GIL), enabling better multi-threaded performance during extraction.

The module is registered under the `unblob._rust.math` namespace by manually manipulating `sys.modules` during initialization.

Sources: [rust/src/math_tools.rs:24-27](), [rust/src/math_tools.rs:61-64](), [rust/src/math_tools.rs:66-80]()

## Benchmarking

Performance is tracked using the `criterion` benchmarking framework. Benchmarks are defined in `rust/benches/benches_main.rs` and measure throughput across various sample sizes (256B to 1MB).

| Function | Sample Sizes | Measurement |
| :--- | :--- | :--- |
| `shannon_entropy` | 256, 1KB, 64KB, 256KB, 1MB | Bytes per second |
| `chi_square_probability` | 256, 1KB, 64KB, 256KB, 1MB | Bytes per second |

Sources: [rust/Cargo.toml:14-17](), [rust/Cargo.toml:29-36](), [rust/benches/benches_main.rs:10-46]()

## Test Coverage

The Math Tools module includes unit tests in Rust and corresponding integration tests in Python.

| Test Case | Description | Expected Result |
| :--- | :--- | :--- |
| `test_shannon_entropy` | Tests 50/50 distribution (e.g., `000111`) | 1.0 bits |
| `test_non_uniform_distribution` | Tests data containing only null bytes | 0.0 probability |
| `test_uniform_distribution` | Tests sequence 0..255 | 1.0 probability |
| `test_random_distribution` | Tests PRNG-generated data | $0.0 < x < 1.0$ |
| `test_empty_data` | Tests empty slice handling | 0.0 probability |

Sources: [rust/src/math_tools.rs:82-149](), [tests/rust/test_math.py]()

## Usage in Unblob

The Math Tools are primarily used to analyze unknown chunks of binary data that cannot be identified by signature-based detection. The statistical profiles help:

1.  **Entropy Analysis**: Determine if unknown data is likely compressed or encrypted (high entropy) vs structured/plain text (low entropy).
2.  **Uniformity Checks**: Use Chi-squared probability to detect if data is truly random or just high-entropy structured data.
3.  **Heuristics**: Provide insights for heuristic-based format detection when magic bytes are missing.

Sources: [rust/src/lib.rs:6-15](), [rust/src/math_tools.rs:4-59]()

---

# Page: Sandbox Implementation

# Sandbox Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/unblob/_rust/__init__.pyi](python/unblob/_rust/__init__.pyi)
- [python/unblob/_rust/math_tools.pyi](python/unblob/_rust/math_tools.pyi)
- [python/unblob/_rust/sandbox.pyi](python/unblob/_rust/sandbox.pyi)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/benches/benches_main.rs](rust/benches/benches_main.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/math_tools.rs](rust/src/math_tools.rs)
- [rust/src/sandbox/mod.rs](rust/src/sandbox/mod.rs)
- [tests/rust/__init__.py](tests/rust/__init__.py)
- [tests/rust/test_math.py](tests/rust/test_math.py)
- [tests/rust/test_sandbox.py](tests/rust/test_sandbox.py)

</details>



This document details the sandbox mechanism implemented in Rust for unblob. The sandbox provides security during extraction operations by restricting file system access, preventing potentially malicious extracted content from accessing unauthorized system resources.

## Overview

The sandbox implementation is a critical security component in unblob that enforces access restrictions on file system operations during the extraction process. It is implemented in Rust for performance and security reasons, leveraging the Linux Landlock Security Module (LSM).

```mermaid
graph TD
    subgraph "Python Layer"
        PyAPI["unblob._rust.sandbox API"]
        PyExtraction["Extraction Engine"]
    end
    
    subgraph "Rust Layer"
        RustSandbox["sandbox module"]
        LinuxImpl["linux.rs implementation"]
        FallbackImpl["unsupported.rs implementation"]
    end
    
    PyAPI -->|"calls"| RustSandbox
    PyExtraction -->|"uses"| PyAPI
    RustSandbox -->|"platform dependent"| LinuxImpl
    RustSandbox -->|"platform dependent"| FallbackImpl
```

Sources: [rust/src/sandbox/mod.rs:1-3](), [rust/src/lib.rs:1-15]()

## Architecture and Components

The sandbox implementation follows a modular design with clear separation between the Python API and the Rust implementation. The core logic resides in `rust/src/sandbox/mod.rs`, which delegates to platform-specific backends.

1.  **Python API**: Exposed via `pyo3` bindings in `unblob._rust.sandbox`.
2.  **Rust Core**: Defines the `AccessFS` enum and error types, orchestrating the binding logic.
3.  **Landlock Backend**: The `linux.rs` implementation (active when `target_os = "linux"`) utilizes the `landlock` crate to interface with the kernel.
4.  **Fallback Backend**: The `unsupported.rs` implementation (active on non-Linux systems) which raises `SandboxError::NotImplemented`.

```mermaid
graph TD
    PyInterface["Python Interface<br>(unblob._rust.sandbox)"]
    SandboxMod["sandbox/mod.rs<br>(API & Type Definitions)"]
    LinuxImpl["sandbox/linux.rs<br>(Landlock Implementation)"]
    UnsupportedImpl["sandbox/unsupported.rs<br>(Fallback Implementation)"]
    
    PyInterface -->|"invokes py_restrict_access"| SandboxMod
    SandboxMod -->|"if target_os = linux"| LinuxImpl
    SandboxMod -->|"if not target_os = linux"| UnsupportedImpl
    LinuxImpl -->|"enforces rules via"| Landlock["Linux Landlock LSM"]
```

Sources: [rust/src/sandbox/mod.rs:1-3](), [rust/Cargo.toml:26-27](), [python/unblob/_rust/sandbox.pyi:1-24]()

## File System Access Control Model

The sandbox implements a permission-based model through the `AccessFS` enum. These rules are passed from Python to Rust to define the allowed sandbox perimeter.

| AccessFS Type | Purpose | Code Entity |
|---------------|---------|-------------|
| `Read` | Read-only access to directory/files | `AccessFS::Read(PathBuf)` |
| `ReadWrite` | Read-write access to directory/files | `AccessFS::ReadWrite(PathBuf)` |
| `MakeReg` | Permission to create regular files | `AccessFS::MakeReg(PathBuf)` |
| `MakeDir` | Permission to create directories | `AccessFS::MakeDir(PathBuf)` |
| `RemoveDir` | Permission to remove directories | `AccessFS::RemoveDir(PathBuf)` |
| `RemoveFile` | Permission to remove files | `AccessFS::RemoveFile(PathBuf)` |

```mermaid
classDiagram
    class AccessFS {
        <<enum>>
        Read(PathBuf)
        ReadWrite(PathBuf)
        MakeReg(PathBuf)
        MakeDir(PathBuf)
        RemoveDir(PathBuf)
        RemoveFile(PathBuf)
    }

    class PyAccessFS {
        +access: AccessFS
        +read(dir: PathBuf) static$ PyAccessFS
        +read_write(dir: PathBuf) static$ PyAccessFS 
        +make_reg(dir: PathBuf) static$ PyAccessFS
        +make_dir(dir: PathBuf) static$ PyAccessFS
        +remove_dir(dir: PathBuf) static$ PyAccessFS
        +remove_file(dir: PathBuf) static$ PyAccessFS
    }

    AccessFS <-- PyAccessFS: wraps
```

Sources: [rust/src/sandbox/mod.rs:9-17](), [rust/src/sandbox/mod.rs:64-107](), [python/unblob/_rust/sandbox.pyi:7-19]()

## Python API and Bindings

The Rust implementation is exposed to Python via `pyo3`. The main entry point is `py_restrict_access`, which accepts a variable number of `AccessFS` rule objects.

*   **Function**: `restrict_access(*rules: AccessFS)` [rust/src/sandbox/mod.rs:32-41]()
*   **Class**: `AccessFS` provides static factory methods for rule creation [rust/src/sandbox/mod.rs:77-107]()
*   **Module Initialization**: `init_module` registers the classes and functions into the `unblob._rust.sandbox` namespace [rust/src/sandbox/mod.rs:109-126]()

## Error Handling

The sandbox utilizes a custom error hierarchy to communicate enforcement failures or platform limitations.

| Rust Error (`SandboxError`) | Python Kind (`PySandboxErrorKind`) | Meaning |
|-----------------------------|------------------------------------|---------|
| `NotImplemented` | `NotImplemented` | OS does not support Landlock or sandboxing. |
| `NotEnforced` | `NotEnforced` | Kernel supports sandboxing but enforcement failed. |
| `LandlockError` | `Unknown` | Internal error from the `landlock` crate (Linux only). |

Sources: [rust/src/sandbox/mod.rs:19-29](), [rust/src/sandbox/mod.rs:45-62]()

## Linux Implementation Details (Landlock)

On Linux, the sandbox leverages the **Landlock Security Module**. Landlock allows a process to restrict itself (and its future children) by creating a ruleset of allowed file system actions.

1.  **Ruleset Creation**: A Landlock ruleset is initialized.
2.  **Rule Translation**: `AccessFS` variants are mapped to Landlock `AccessFs` bitmasks (e.g., `READ_FILE`, `WRITE_FILE`, `REMOVE_DIR`).
3.  **Enforcement**: The ruleset is "restricting", meaning once applied via `restrict_access`, the process cannot regain the dropped privileges.

In tests, the availability of Landlock is verified by checking the `landlock_create_ruleset` syscall version [tests/rust/test_sandbox.py:46-70]().

## Usage and Integration

The sandbox is designed to be applied to the worker threads or processes performing the actual extraction. Once `restrict_access` is called, any attempt to access paths outside the specified rules results in a `PermissionError` (in Python) or `EACCES` (at the syscall level).

```python
from unblob._rust.sandbox import AccessFS, restrict_access

# Example: Lockdown to specific directories
restrict_access(
    AccessFS.read("/etc/magic"),
    AccessFS.read_write("/tmp/unblob_out")
)
```

### Integration Flow

```mermaid
graph TD
    subgraph "Process Lifecycle"
        Start["Process Start"]
        Init["Initialize Handlers"]
        SandboxCall["py_restrict_access(rules)"]
        Extract["Execute Extraction"]
        Violation["Unauthorized FS Access"]
    end
    
    Start --> Init
    Init --> SandboxCall
    SandboxCall --> Extract
    Extract --> Violation
    Violation -->|"Kernel blocks"| Err["PermissionError"]
```

Sources: [rust/src/sandbox/mod.rs:32-41](), [tests/rust/test_sandbox.py:97-125]()

## Platform Support and Limitations

*   **Linux**: Fully supported via Landlock. Requires a kernel with Landlock enabled (standard in modern distributions).
*   **macOS/Windows**: Not supported. Calling `restrict_access` will raise a `SandboxError` with `NotImplemented` [rust/src/sandbox/mod.rs:2-3](), [tests/rust/test_sandbox.py:15-19]().
*   **Threading**: Landlock restrictions apply to the calling thread and are inherited by child threads/processes [tests/rust/test_sandbox.py:89-94]().

Sources: [rust/src/sandbox/mod.rs:1-3](), [rust/Cargo.toml:26-27]()

---

# Page: Legal and Security

# Legal and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [SECURITY.md](SECURITY.md)

</details>



This page outlines the legal and security frameworks governing the unblob project. It covers licensing terms, security reporting protocols, and the contributor code of conduct.

## License Information

Unblob is released under the MIT License, providing a permissive framework for use, modification, and distribution.

### Main Project License
The core of unblob is licensed under the MIT License, which requires only that the copyright notice and permission notice be included in all copies or substantial portions of the software [LICENSE:1-21]().

### Third-Party Attribution
Specific components within the codebase are derived from third-party projects and carry additional attribution requirements:

| Component | File Path | Origin | License/Notice |
| :--- | :--- | :--- | :--- |
| **Unix Compress Logic** | `unblob/handlers/compression/compress.py` | [unlzw](https://github.com/umeat/unlzw/) | Ported from Brandon Owen's work (based on Mark Adler's work). Requires preservation of original copyright notice [NOTICE:5-17](). |

```mermaid
graph TD
    subgraph "unblob_Legal_Structure"
        LICENSE["LICENSE (MIT)"]
        NOTICE["NOTICE (Third-party)"]
    end

    subgraph "Code_Entities"
        UNBLOB_CORE["Core Logic"]
        COMPRESS_PY["unblob/handlers/compression/compress.py"]
    end

    LICENSE -->|"Governs"| UNBLOB_CORE
    NOTICE -->|"Applies to"| COMPRESS_PY
    COMPRESS_PY -.->|"Ported from"| UNLZW["unlzw project"]
```
Sources: [LICENSE:1-21](), [NOTICE:1-17]()

## Security Policy

ONEKEY commits to sound and secure implementations. This section details how vulnerabilities are handled and disclosed.

### Reporting Vulnerabilities
Security bugs must **not** be reported through public GitHub issues [SECURITY.md:7-7](). Reports should be sent via email to `security@onekey.com`, ideally encrypted with the project's PGP public key [SECURITY.md:4-6]().

### Disclosure Process
The project follows a 5-step disclosure process in accordance with RFPolicy v2.0 [SECURITY.md:8-11]():

1.  **Assignment**: A primary handler is assigned to coordinate the fix [SECURITY.md:13-13]().
2.  **Confirmation**: Verification of the problem and affected versions [SECURITY.md:15-15]().
3.  **Audit**: Searching for similar patterns across the codebase [SECURITY.md:17-17]().
4.  **Preparation**: Fixes are developed locally and kept out of the public repository until the embargo date [SECURITY.md:19-19]().
5.  **Release**: On the embargo date, the advisory is published, code is pushed, and new builds are deployed [SECURITY.md:21-21]().

ONEKEY guarantees that security fixes will never be "silent"; commit messages will explicitly describe the issue and reference a CVE if applicable [SECURITY.md:25-25]().

### Security Reporting Data Flow
```mermaid
sequenceDiagram
    participant R as Researcher
    participant H as Primary Handler (ONEKEY)
    participant Repo as GitHub Public Repository

    R->>H: Email report to security@onekey.com (PGP Encrypted)
    Note over H: Step 1-3: Assign, Confirm, Audit
    H-->>R: Acknowledgment (within 5 days)
    Note over H: Step 4: Local Fix (Embargo)
    H->>Repo: Step 5: Push explicit commit + CVE reference
    H->>Repo: Publish Advisory to Wiki / Release Notes
    Note over R,Repo: Full Disclosure
```
Sources: [SECURITY.md:1-26](), [CONTRIBUTING.md:58-61]()

## Code of Conduct

To foster an open and welcoming community, unblob adopts the Contributor Covenant (v1.3.0) [CODE_OF_CONDUCT.md:47-49]().

### Standards of Behavior
Contributors and maintainers pledge to make participation a harassment-free experience regardless of identity or experience level [CODE_OF_CONDUCT.md:8-11]().

**Unacceptable behaviors include:**
*   Sexualized language or imagery [CODE_OF_CONDUCT.md:15-15]().
*   Personal attacks or derogatory comments [CODE_OF_CONDUCT.md:16-17]().
*   Public or private harassment [CODE_OF_CONDUCT.md:18-18]().
*   Publishing private information (doxing) [CODE_OF_CONDUCT.md:19-20]().

### Enforcement and Reporting
Project maintainers have the authority to remove or reject contributions not aligned with this code [CODE_OF_CONDUCT.md:23-27](). 

*   **Standard Reports**: Contact `research@onekey.com` [CODE_OF_CONDUCT.md:37-38]().
*   **Committer Issues**: Contact `florian.lukavsky@onekey.com` directly [CODE_OF_CONDUCT.md:39-40]().

Sources: [CODE_OF_CONDUCT.md:1-53]()

## Contributing Guidelines

The project encourages various forms of contribution, from bug reports to new format handlers [CONTRIBUTING.md:19-25]().

### Submission Requirements
*   **Bugs**: Use the GitHub bug report template and include environment details from `unblob --show-external-dependencies` [CONTRIBUTING.md:29-39]().
*   **New Formats**: Provide sample files, hex dumps, or specifications [CONTRIBUTING.md:47-50]().
*   **Pull Requests**: Must pass all `pre-commit` checks (including `ruff` and `pyright`) and include integration tests for new handlers [CONTRIBUTING.md:144-160](), [CONTRIBUTING.md:182-202]().

Sources: [CONTRIBUTING.md:1-202]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [docs/ArtegraSans-Regular.ttf](docs/ArtegraSans-Regular.ttf)
- [docs/api.md](docs/api.md)
- [docs/development.md](docs/development.md)
- [docs/extra.css](docs/extra.css)
- [docs/extractors.md](docs/extractors.md)
- [docs/favicon.png](docs/favicon.png)
- [docs/formats.md](docs/formats.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/guide.md](docs/guide.md)
- [docs/handlers.md](docs/handlers.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/logo.svg](docs/logo.svg)
- [docs/privacy.md](docs/privacy.md)
- [docs/publications.md](docs/publications.md)
- [docs/support.md](docs/support.md)
- [docs/unblob_architecture.webp](docs/unblob_architecture.webp)
- [mkdocs.yml](mkdocs.yml)
- [package.nix](package.nix)
- [pyproject.toml](pyproject.toml)
- [python/unblob/cli.py](python/unblob/cli.py)
- [python/unblob/doc.py](python/unblob/doc.py)
- [python/unblob/extractor.py](python/unblob/extractor.py)
- [python/unblob/file_utils.py](python/unblob/file_utils.py)
- [python/unblob/handlers/__init__.py](python/unblob/handlers/__init__.py)
- [python/unblob/handlers/archive/moxa/frm.py](python/unblob/handlers/archive/moxa/frm.py)
- [python/unblob/handlers/archive/tesla/sbfh.py](python/unblob/handlers/archive/tesla/sbfh.py)
- [python/unblob/handlers/filesystem/romfs.py](python/unblob/handlers/filesystem/romfs.py)
- [python/unblob/hookspecs.py](python/unblob/hookspecs.py)
- [python/unblob/logging.py](python/unblob/logging.py)
- [python/unblob/models.py](python/unblob/models.py)
- [python/unblob/plugins.py](python/unblob/plugins.py)
- [python/unblob/report.py](python/unblob/report.py)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/benches/benches_main.rs](rust/benches/benches_main.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/math_tools.rs](rust/src/math_tools.rs)
- [rust/src/sandbox/mod.rs](rust/src/sandbox/mod.rs)
- [tests/conftest.py](tests/conftest.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/e2e/conftest.py](tests/e2e/conftest.py)
- [tests/e2e/mock_handler.py](tests/e2e/mock_handler.py)
- [tests/extractors/test_command.py](tests/extractors/test_command.py)
- [tests/handlers/archive/test_frm.py](tests/handlers/archive/test_frm.py)
- [tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm](tests/integration/archive/moxa/frm/moxa_frm/__input__/test.frm)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/apple.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/cherry.txt)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/firmware.bin)
- [tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt](tests/integration/archive/moxa/frm/moxa_frm/__output__/test.frm_extract/fruit/banana.txt)
- [tests/integration/archive/tesla/sbfh/__input__/.gitkeep](tests/integration/archive/tesla/sbfh/__input__/.gitkeep)
- [tests/integration/archive/tesla/sbfh/__output__/.gitkeep](tests/integration/archive/tesla/sbfh/__output__/.gitkeep)
- [tests/test_extracted_file_cleanup.py](tests/test_extracted_file_cleanup.py)
- [tests/test_file_utils.py](tests/test_file_utils.py)
- [tests/test_finder.py](tests/test_finder.py)
- [tests/test_logging.py](tests/test_logging.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_processing.py](tests/test_processing.py)
- [tests/test_report.py](tests/test_report.py)
- [uv.lock](uv.lock)
- [vulture_whitelist.py](vulture_whitelist.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural jargon used within the `unblob` project. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the extraction engine.

## Core Concepts

### Chunk
A **Chunk** represents a contiguous range of bytes within a file that has been identified by a [Handler](#handler). Chunks are the fundamental units of work for the extraction engine.

*   **ValidChunk**: A region of a file identified as a known format (e.g., a ZIP archive or a SquashFS filesystem) [python/unblob/models.py:25-26]().
*   **UnknownChunk**: A region of a file that has not been accounted for by any handler. `unblob` calculates these by finding the gaps between `ValidChunk` objects [python/unblob/processing.py:31-31](), [tests/test_processing.py:178-181]().

### Handler
A **Handler** is a class responsible for identifying a specific file format and determining its extent (start and end offsets). Handlers are categorized by `HandlerType` (e.g., `ARCHIVE`, `FILESYSTEM`, `COMPRESSION`) [python/unblob/models.py:17-19](), [vulture_whitelist.py:75-81]().

*   **StructHandler**: A specialized handler that uses C-like structure definitions to parse headers and calculate chunk sizes [python/unblob/file_utils.py:14-14]().
*   **DirectoryHandler**: A handler that identifies a directory structure rather than a single file [python/unblob/models.py:17-17]().

### Extractor
An **Extractor** is the component that takes a `ValidChunk` and produces its contents in an output directory. 
*   **Command Extractor**: Most extractors in `unblob` wrap external CLI tools (like `7z`, `sasquatch`, or `unar`) [python/unblob/extractors/command.py:13-13]().
*   **DirectoryExtractor**: Used for handlers that produce a directory structure [python/unblob/models.py:16-16]().

### Sources:
[python/unblob/models.py:1-26](), [python/unblob/processing.py:31-31](), [python/unblob/extractors/command.py:13-13](), [vulture_whitelist.py:75-81]()

---

## Domain Terminology

### Entropy / Randomness
`unblob` uses statistical analysis to identify encrypted or compressed data in `UnknownChunk` regions. It implements **Shannon Entropy** and **Chi-squared** probability calculations in Rust for performance [rust/src/math_tools.rs:1-10]().

### Magic / MIME Type
Refers to the file identification based on standard "magic bytes." `unblob` uses `python-magic` to generate `FileMagicReport` objects, providing context for what a blob might contain before deep parsing [python/unblob/report.py:28-28](), [pyproject.toml:24-24]().

### Carving
The process of extracting data from a larger binary blob when the data is not referenced by a filesystem metadata structure. `unblob` "carves" out unknown chunks to ensure no data is left unexamined [docs/index.md:3-3]().

### Recursive Extraction
The process where `unblob` extracts a file, then automatically scans the *extracted* files for further containers, continuing until no more known formats are found [docs/index.md:3-3]().

### Sources:
[rust/src/math_tools.rs:1-10](), [python/unblob/report.py:28-28](), [pyproject.toml:24-24](), [docs/index.md:1-5]()

---

## Code Entity Mapping

The following diagrams bridge natural language concepts to specific code entities within the `unblob` repository.

### Extraction Lifecycle Data Flow
This diagram shows how a raw file is transformed into a set of reports and extracted files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Binary Blob"]
        Ident["Identification"]
        Out["Extracted Files"]
    end

    subgraph "Code Entity Space"
        FileObj["unblob.file_utils.File"]
        Finder["unblob.processing.process_file"]
        HandlerObj["unblob.models.Handler"]
        ValidChunk["unblob.models.ValidChunk"]
        ExtractorObj["unblob.models.Extractor"]
        Report["unblob.report.Report"]
    end

    Input --> FileObj
    FileObj --> Finder
    Finder --> HandlerObj
    HandlerObj --> ValidChunk
    ValidChunk --> ExtractorObj
    ExtractorObj --> Out
    ExtractorObj -.-> Report
    Finder -.-> Report
```
**Sources:** [python/unblob/processing.py:33-33](), [python/unblob/models.py:15-26](), [python/unblob/file_utils.py:11-12]()

### System Components Architecture
Mapping high-level system responsibilities to the classes and modules that implement them.

```mermaid
graph LR
    subgraph "Core Engine"
        CLI["unblob.cli:main"]
        Engine["unblob.processing:process_file"]
    end

    subgraph "Parsing & Logic"
        StructParser["unblob.file_utils:StructParser"]
        PatternMatcher["pyperscan (External)"]
    end

    subgraph "Security"
        Sandbox["unblob._rust.Landlock (Linux)"]
    end

    subgraph "Reporting"
        RepMgr["unblob.report:Report"]
        TaskRes["unblob.models:TaskResult"]
    end

    CLI --> Engine
    Engine --> StructParser
    Engine --> Sandbox
    Engine --> TaskRes
    TaskRes --> RepMgr
```
**Sources:** [python/unblob/cli.py:40-40](), [python/unblob/processing.py:33-33](), [python/unblob/file_utils.py:14-14](), [python/unblob/report.py:30-30](), [rust/src/sandbox/mod.rs:1-10]()

---

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **LSM** | Linux Security Module. Used via **Landlock** for sandboxing. | [rust/Cargo.toml:27-27]() |
| **sdist** | Source Distribution (Python packaging). | [uv.lock:9-9]() |
| **wheel** | Built Distribution (Python packaging). | [pyproject.toml:209-215]() |
| **hyperscan** | High-performance multiple regex matching library used by the finder. | [pyproject.toml:23-23]() |
| **mmap** | Memory-mapped file. Used by the `File` class for efficient random access. | [python/unblob/file_utils.py:113-114]() |
| **FPKG** | D-Link Alpha firmware package format. | [python/unblob/handlers/archive/dlink/fpkg.py:10-10]() |
| **SBFH** | Tesla Wall Connector firmware header format. | [python/unblob/handlers/archive/tesla/sbfh.py:1-5]() |

### Sources:
[rust/Cargo.toml:26-27](), [pyproject.toml:23-23](), [python/unblob/file_utils.py:113-114](), [uv.lock:1-20]()