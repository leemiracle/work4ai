<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 13 Build Backend · fetched 2026-11-19 -->

# Build Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build-backend/Cargo.toml](crates/uv-build-backend/Cargo.toml)
- [crates/uv-build-backend/src/lib.rs](crates/uv-build-backend/src/lib.rs)
- [crates/uv-build-backend/src/metadata.rs](crates/uv-build-backend/src/metadata.rs)
- [crates/uv-build-backend/src/source_dist.rs](crates/uv-build-backend/src/source_dist.rs)
- [crates/uv-build-backend/src/wheel.rs](crates/uv-build-backend/src/wheel.rs)
- [crates/uv-globfilter/src/glob_dir_filter.rs](crates/uv-globfilter/src/glob_dir_filter.rs)
- [crates/uv-globfilter/src/lib.rs](crates/uv-globfilter/src/lib.rs)
- [crates/uv-globfilter/src/main.rs](crates/uv-globfilter/src/main.rs)
- [crates/uv-globfilter/src/portable_glob.rs](crates/uv-globfilter/src/portable_glob.rs)
- [crates/uv/src/commands/build_backend.rs](crates/uv/src/commands/build_backend.rs)
- [crates/uv/tests/build/build_backend.rs](crates/uv/tests/build/build_backend.rs)
- [docs/concepts/build-backend.md](docs/concepts/build-backend.md)

</details>



This page provides a high-level overview of uv's native PEP 517 compliant build backend (`uv-build-backend`) and its PEP 517 integration architecture. As a parent page, it outlines core concepts and links to child pages for detailed technical information.

Sources: [crates/uv-build-backend/src/lib.rs:1-13](), [docs/concepts/build-backend.md:1-20]()

## Overview of `uv-build-backend`

The `uv` build backend is a native PEP 517 compliant system designed to transform Python source trees into standard distribution formats (wheels and source distributions). While `uv` supports any PEP 517 backend (e.g., `hatchling`, `setuptools`), it provides its own optimized backend, `uv-build-backend`, which is specialized for pure-Python projects and is the default for new projects initialized via `uv init` [docs/concepts/build-backend.md:5-17]().

Key characteristics include:

- **Performance**: Implemented in Rust, it efficiently handles file system traversal, file filtering, metadata generation, and compression. For example, it uses an `async-zip` crate with buffering to speed up wheel creation, employing a 16 MiB limit (`WHOLE_FILE_ZIP_ENTRY_LIMIT`) for fast-path file writes [crates/uv-build-backend/src/wheel.rs:32-40]().

- **Zero-Configuration by Default**: It adopts sensible defaults like expecting the source modules under `src/` with the module name derived by normalizing the package name (lowercased, with dots and dashes replaced by underscores) [docs/concepts/build-backend.md:64-80]().

- **Safety and Validation**: Validates project metadata and layout according to PEP specs, prevents common errors like inadvertently including `__pycache__` or virtual environments, and supports both normal and namespace packages [crates/uv-build-backend/src/metadata.rs:52-116](), [docs/concepts/build-backend.md:150-180]().

- **Compatibility**: Supports stable versions that have no breaking changes, ensuring broad compatibility. Other build frontends invoking the `uv_build` package can use the latest compatible versions, while the bundled backend in the `uv` CLI is used preferentially if compatible with version requirements [docs/concepts/build-backend.md:55-61]().

- **Standard Glob Patterns**: Implements file inclusion/exclusion filtering using PEP 639 portable glob patterns for predictable cross-platform behavior [crates/uv-globfilter/src/portable_glob.rs:59-73]().

Important limitations:

- Currently supports **pure Python** projects only. Projects with binary extension modules must use alternative backends like `hatchling` [docs/concepts/build-backend.md:17-20]().

- Supports building type stub packages (ending with `-stubs`) and complex namespace packages but warns about disabling safety checks when using `namespace=true` [docs/concepts/build-backend.md:180-194]().

Sources: [crates/uv-build-backend/src/lib.rs:8-13](), [crates/uv-build-backend/src/wheel.rs:32-40](), [crates/uv-build-backend/src/metadata.rs:52-116](), [crates/uv-globfilter/src/portable_glob.rs:59-73](), [docs/concepts/build-backend.md:64-194]()

## System Architecture

The build backend logic is encapsulated within the `uv-build-backend` crate, which exposes a core Rust library. This crate is used by the `uv` CLI and can also be used independently via the standalone Python `uv_build` package that implements the Python build backend interface.

### Diagram: Backend Public API to Code Entities
```mermaid
graph TD
    subgraph "PublicAPI"
        BW["build_wheel"]
        BSD["build_source_dist"]
        BE["build_editable"]
        META["metadata"]
    end

    subgraph "CoreImplementation"
        BW --> W_Impl["wheel.rs:build_wheel"]
        BE --> W_Impl
        BSD --> S_Impl["source_dist.rs:build_source_dist"]
        META --> W_Impl
    end

    subgraph "SupportSystems"
        W_Impl --> PT["metadata.rs:PyProjectToml"]
        S_Impl --> PT
        W_Impl --> GF["uv_globfilter:GlobDirFilter"]
        S_Impl --> GF
        W_Impl --> DW["lib.rs:DirectoryWriter"]
    end

    PT --> Val["ValidationError"]
    DW --> ZipW["ZipDirectoryWriter"]
    DW --> TarW["TarCodecGzWriter"]
    DW --> LW["ListWriter"]
```

This diagram shows the primary public functions exposed by the backend, linked to their implementations in the wheel-building and source distribution modules. Metadata parsing and validation are centralized in `metadata.rs`, while file filtering is handled by the `GlobDirFilter` from `uv_globfilter`. Directory writing abstracts over ZIP (for wheels), tar gzip (for source distributions), and list outputs.

Sources: [crates/uv-build-backend/src/lib.rs:8-13](), [crates/uv-build-backend/src/wheel.rs:43-91](), [crates/uv-build-backend/src/source_dist.rs:32-63](), [crates/uv-build-backend/src/metadata.rs:52-116](), [crates/uv-build-backend/src/lib.rs:114-128](), [crates/uv-build-backend/src/lib.rs:165-174]()

## Build Process Flow

The build backend follows a defined pipeline when building distributions:

| Stage          | Responsibility                               | Primary Code Entity                                         |
|----------------|----------------------------------------------|-------------------------------------------------------------|
| **Parsing**    | Reads and validates `pyproject.toml`.         | `PyProjectToml::parse` [crates/uv-build-backend/src/wheel.rs:50-51]()  |
| **Discovery**  | Finds Python modules and included data files. | `find_roots` [crates/uv-build-backend/src/wheel.rs:144-152]()          |
| **Filtering**  | Applies PEP 639-based glob patterns for include/exclude filtering. | `GlobDirFilter` [crates/uv-globfilter/src/glob_dir_filter.rs:15-18]()  |
| **Archiving**  | Packages files into ZIP archives for wheels or tar.gz for source distributions. | `DirectoryWriter` [crates/uv-build-backend/src/lib.rs:114-128]()       |

The backend ensures that exclusions override inclusions during file selection and filters out unwanted artifacts like `__pycache__`, `.pyc`, and `.pyo` files by default [docs/concepts/build-backend.md:200-205]().

Sources: [crates/uv-build-backend/src/wheel.rs:50-152](), [crates/uv-build-backend/src/lib.rs:114-128](), [crates/uv-globfilter/src/glob_dir_filter.rs:15-18](), [docs/concepts/build-backend.md:200-205]()

## PEP 517 Integration

The backend implements the standard PEP 517 and PEP 660 hooks allowing it to be used as a build backend for Python packaging tools. The `uv` tool invokes these hooks via a command dispatch system implemented in `crates/uv/src/commands/build_backend.rs`. This command module translates CLI or PEP 517 hook calls into backend library function calls.

### Diagram: PEP 517 Hooks to Command Dispatch
```mermaid
graph LR
    subgraph "PEP517Hooks"
        H1["build_wheel"]
        H2["build_sdist"]
        H3["build_editable"]
        H4["prepare_metadata_for_build_wheel"]
    end

    subgraph "CommandDispatch"
        H1 --> C1["build_wheel"]
        H2 --> C2["build_sdist"]
        H3 --> C3["build_editable"]
        H4 --> C4["prepare_metadata_for_build_wheel"]
    end

    subgraph "BackendLibrary"
        C1 --> R1["uv_build_backend::build_wheel"]
        C2 --> R2["uv_build_backend::build_source_dist"]
        C3 --> R3["uv_build_backend::build_editable"]
        C4 --> R4["uv_build_backend::metadata"]
    end
```

This diagram maps standard PEP 517 build hooks onto internal command functions defined in `crates/uv/src/commands/build_backend.rs` that interact with the core backend library.

Sources: [crates/uv/src/commands/build_backend.rs:8-91](), [crates/uv-build-backend/src/lib.rs:8-13]()

## Detailed Sub-Topics

For deeper technical implementation details, refer to the following child pages:

- **[Build Backend Implementation](#13.1)** — Documents the `uv-build-backend` crate in depth, covering wheel building, source distribution creation, metadata parsing and validation, configuration options, and file inclusion/exclusion using globs.  
  Sources: [crates/uv-build-backend/src/lib.rs:1-128](), [crates/uv-build-backend/src/metadata.rs:52-116](), [crates/uv-build-backend/src/wheel.rs:32-135](), [crates/uv-build-backend/src/source_dist.rs:32-74]()

- **[Build Frontend and PEP 517 Integration](#13.2)** — Explains the `uv-build-frontend` crate and how the `uv build` CLI command orchestrates the build process. Details include build isolation strategies, the `BuildDispatch` abstraction, and how `uv` invokes either its native backend or other external build backends.  
  Sources: [crates/uv/src/commands/build_backend.rs:1-91]()

---

This page focuses on the overarching architecture and major components of the build backend and its integration with `uv`. For building Python projects with `uv`, the native backend provides a fast, zero-config experience for most pure Python workflows, while still supporting flexible configuration and extensibility.

Sources:  
[crates/uv-build-backend/src/lib.rs:1-13](), [docs/concepts/build-backend.md:1-194](), [crates/uv-build-backend/src/wheel.rs:32-152](), [crates/uv-build-backend/src/source_dist.rs:32-74](), [crates/uv-build-backend/src/metadata.rs:36-116](), [crates/uv-globfilter/src/portable_glob.rs:59-73](), [crates/uv/src/commands/build_backend.rs:1-91]()

---

