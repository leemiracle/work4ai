<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 7 Glossary · fetched 2026-11-16 -->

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