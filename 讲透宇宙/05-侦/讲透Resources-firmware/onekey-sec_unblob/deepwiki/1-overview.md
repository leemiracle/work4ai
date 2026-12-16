<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 1 Overview · fetched 2026-11-16 -->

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

