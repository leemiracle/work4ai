<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 6 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.github/workflows/pypi_upload.yml](.github/workflows/pypi_upload.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [include/common/RabbitizerVersion.h](include/common/RabbitizerVersion.h)
- [include/common/Utils.h](include/common/Utils.h)
- [include/instructions/RabbitizerInstructionRsp.h](include/instructions/RabbitizerInstructionRsp.h)
- [pyproject.toml](pyproject.toml)
- [src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c](src/instructions/RabbitizerInstructionRsp/RabbitizerInstructionRsp.c)

</details>



Rabbitizer employs a multi-tiered build infrastructure to support its core C library and its high-level bindings for Python and Rust. The system is designed to ensure consistent versioning across all languages while providing specialized tooling for each ecosystem.

## Build System Architecture

The build process is orchestrated through three primary entry points: a top-level **Makefile** for the C/C++ core, **setuptools** for the Python extension, and **Cargo** for the Rust crate. All three systems share the same versioning source of truth defined in the C headers.

Instruction tables and architecture-specific logic are generated via a specialized table generation system before the main compilation begins.

### Build Orchestration Flow

```mermaid
graph TD
    subgraph "Source Space"
        INC[".inc Table Files"]
        C_SRC["C/C++ Source"]
        PY_SRC["Python Wrapper"]
        RS_SRC["Rust Wrapper"]
    end

    subgraph "Build Entity Space"
        GEN["Table Generation System"]
        MAKE["Makefile (C/C++)"]
        SETUP["setup.py (Python)"]
        CARGO["Cargo (Rust)"]
    end

    subgraph "Output Space"
        LIB["librabbitizer.a / .so"]
        WHEEL["Python Wheels"]
        CRATE["Rust Crate"]
    end

    INC --> GEN
    GEN --> C_SRC
    C_SRC --> MAKE
    MAKE --> LIB
    
    C_SRC --> SETUP
    PY_SRC --> SETUP
    SETUP --> WHEEL

    C_SRC --> CARGO
    RS_SRC --> CARGO
    CARGO --> CRATE
```

**Sources:**
- `Makefile:101-110` (Main targets and table generation)
- `pyproject.toml:20-22` (Python build system definition)
- `Cargo.toml:16-17` (Rust build script and source inclusion)

---

## C Library Build (Makefile)
The core library is built using a GNU Makefile that supports both `clang` and `gcc`. It manages the compilation of the base instruction decoding logic, architecture-specific extensions (RSP, R5900, etc.), and the C++ wrapper classes.

Key features include:
- **Directory Mirroring:** Object files are stored in a `build/` directory that mirrors the `src/` structure.
- **Sanitization:** Built-in support for AddressSanitizer (`ASAN`) and custom `SANITY_CHECKS`.
- **Dependency Tracking:** Uses `-MMD` flags to generate `.d` files for header dependency management.

For details, see [C Library Build (Makefile)](#6.1).

**Sources:**
- `Makefile:12-32` (Compiler flags and toolchain setup)
- `Makefile:49-62` (ASAN and Sanity Check toggles)
- `Makefile:151-158` (Object file recipes with dependency generation)

---

## Python Package Build and PyPI Distribution
The Python binding is a C extension built using `setuptools`. It targets `Py_LIMITED_API` to provide ABI3 compatibility, allowing a single wheel to work across multiple Python versions.

The distribution pipeline uses `cibuildwheel` to generate binaries for:
- **Operating Systems:** Linux (Intel/ARM), Windows (Intel/ARM), macOS (Intel/ARM), Android, and iOS.
- **Interpreters:** CPython and PyPy.

For details, see [Python Package Build and PyPI Distribution](#6.2).

**Sources:**
- `pyproject.toml:4-11` (Project metadata)
- `pyproject.toml:31-36` (cibuildwheel configuration)
- `.github/workflows/pypi_upload.yml:21-125` (Platform matrix for wheel builds)

---

## Rust Crate Build and crates.io Publication
The Rust binding utilizes a `build.rs` script to compile the underlying C library using the `cc` crate. This ensures that `cargo build` seamlessly handles the multi-language dependency.

The pipeline enforces:
- **MSRV:** Minimum Supported Rust Version (currently 1.66.0).
- **Quality Gates:** Mandatory `clippy` and `fmt` checks in CI.
- **Automated Publishing:** Gated release workflow that dry-runs on PRs and publishes to crates.io on tag pushes.

For details, see [Rust Crate Build and crates.io Publication](#6.3).

**Sources:**
- `Cargo.toml:14-16` (MSRV and build script definition)
- `Cargo.toml:27-30` (Build dependencies for C compilation)
- `.github/workflows/publish_crate.yml:67-89` (Publication workflow logic)

---

## CI/CD Infrastructure

The project uses GitHub Actions to maintain code quality and automate releases. The workflows are divided into verification (formatting/logic) and distribution (PyPI/Crates).

### CI Verification Workflow

```mermaid
graph LR
    subgraph "Verification Pipelines"
        FMT["check_format.yml"]
        TIDY["check_tidy"]
        MAKE_CI["make.yml (C Tests)"]
        RS_CI["publish_crate.yml (Rust Tests)"]
        TAB_CI["check_tables.yml"]
    end

    subgraph "Code Quality Checks"
        CLANG_FMT["clang-format-11"]
        CLANG_TIDY["clang-tidy-11"]
        C_TESTS["tests/*.elf"]
        RS_TESTS["cargo test"]
    end

    FMT --> CLANG_FMT
    TIDY --> CLANG_TIDY
    MAKE_CI --> C_TESTS
    RS_CI --> RS_TESTS
    TAB_CI --> |"Verify"| GEN_OUTPUT["Generated Headers"]
```

### Version Synchronization
Versions are synchronized across all platforms using `include/common/RabbitizerVersion.h` as the source of truth.
- **C/C++:** Uses `RAB_VERSION_MAJOR`, `MINOR`, and `PATCH` macros.
- **Python:** `pyproject.toml` version must match the header.
- **Rust:** `Cargo.toml` version must match the header.

**Sources:**
- `include/common/RabbitizerVersion.h:14-21` (Version macro definitions)
- `.github/workflows/make.yml:1-17` (C API build and test workflow)
- `.github/workflows/check_format.yml:7-31` (Formatting enforcement)
- `.github/workflows/check_tables.yml:7-31` (Table consistency check)

---

