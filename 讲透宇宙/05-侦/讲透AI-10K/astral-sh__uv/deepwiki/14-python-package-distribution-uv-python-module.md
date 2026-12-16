<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 14 Python Package Distribution (uv Python module) · fetched 2026-11-19 -->

# Python Package Distribution (uv Python module)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-build/ruff.toml](crates/uv-build/ruff.toml)
- [docs/guides/migration/index.md](docs/guides/migration/index.md)
- [docs/guides/migration/pip-to-project.md](docs/guides/migration/pip-to-project.md)
- [python/ruff.toml](python/ruff.toml)
- [python/uv/_find_uv.py](python/uv/_find_uv.py)
- [ruff.toml](ruff.toml)

</details>



This page documents the distribution of `uv` as a Python package on PyPI and its internal Python-side logic. Although `uv` is primarily a Rust-based CLI tool, it is also packaged as a Python module to facilitate seamless integration into Python workflows, continuous integration pipelines, and other tooling that depends on Python packages.

## Overview

The `uv` Python package is designed to distribute platform-specific Rust binaries while providing Python-native utilities to locate and interact with those binaries. This design enables users to install `uv` via standard Python tools such as `pip` or `pipx`, allowing easy installation, upgrading, and integration with Python projects.

A critical Python utility provided is `find_uv_bin()`, which implements a robust cross-platform search strategy for locating the `uv` executable binary across multiple typical installation layouts and Python environment configurations [python/uv/_find_uv.py:11-52](). Additionally, `uv` distributes a companion package called `uv-build` that acts as a native PEP 517 build backend for Python projects, enabling `uv`-based build isolation and metadata generation.

### Key Components

- **`uv` PyPI Package**  
  Distributes precompiled Rust binaries for various platforms, packaged for Python consumers.  
- **`find_uv_bin()` Function**  
  Python method defined in `python/uv/_find_uv.py` to locate the `uv` CLI binary reliably in a variety of installation and environment schemes [python/uv/_find_uv.py:11-52]().  
- **`uv-build`**  
  A specialized Python package implementing the PEP 517 build backend functionality for `uv` [crates/uv-build/ruff.toml:1-2]().  
- **Cross-Platform Support**  
  Supports Windows, macOS, and Unix-like systems with appropriate path search logic and naming conventions [python/uv/_find_uv.py:14-36]().

### Distribution Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PY_UV["uv Python Package"] --> FIND_FN["find_uv_bin()"]
        PY_UV_BUILD["uv-build Package"] --> PEP517["PEP 517 Backend"]
    end

    subgraph "Code_Entity_Space"
        RUST_BIN["uv binary"]
        PY_FIND_UV["python/uv/_find_uv.py"]
        UV_BUILD_BACKEND["crates/uv-build"]
    end

    PY_UV --> PY_FIND_UV
    PY_FIND_UV --> RUST_BIN
    PY_UV_BUILD --> UV_BUILD_BACKEND
    UV_BUILD_BACKEND --> RUST_BIN
```

Sources: [python/uv/_find_uv.py:11-52](), [crates/uv-build/ruff.toml:1-2]().

---

## 14.1. uv Python Package

The `uv` Python package primarily acts as a distribution wrapper around the Rust `uv` executable binary. It allows users to install `uv` directly through Python ecosystems (`pip install uv`) and run `uv` commands as expected from a CLI tool.

A centerpiece of the package is the `find_uv_bin()` Python function defined in `python/uv/_find_uv.py` that attempts to locate the `uv` executable binary for the current platform and environment configuration [python/uv/_find_uv.py:11-52](). This function implements a multi-path search, covering:

- The default `scripts` directory for the active Python environment [python/uv/_find_uv.py:18]().
- The `scripts` directory of the base Python prefix [python/uv/_find_uv.py:20]().
- Installation-adjacent paths relative to the `uv` Python package location (to support flexible package installation layouts like `pip install --target` or `--prefix`) [python/uv/_find_uv.py:21-33]().
- The user scheme `scripts` directory [python/uv/_find_uv.py:35]().

It also correctly differentiates platform conventions, searching under `Scripts` on Windows and `bin` on Unix-like OSes [python/uv/_find_uv.py:23-29]().

For full implementation details, see [uv Python Package](#14.1).

### Binary Discovery Sequence

```mermaid
graph TD
    START["find_uv_bin()"] --> S1["sysconfig.get_path('scripts')"]
    S1 -- "Not found" --> S2["sysconfig.get_path('scripts', base_prefix)"]
    S2 -- "Not found" --> S3["site-packages/uv/bin or Lib/site-packages/uv/Scripts"]
    S3 -- "Not found" --> S4["User scheme (e.g. ~/.local/bin)"]
    S4 -- "Not found" --> ERR["raise UvNotFound"]
    
    S1 -- "Found" --> RET["Return Path"]
    S2 -- "Found" --> RET
    S3 -- "Found" --> RET
    S4 -- "Found" --> RET
```

Sources: [python/uv/_find_uv.py:11-52](), [python/ruff.toml:1-2]().

---

## 14.2. Git Integration

`uv` also integrates comprehensive Git support primarily to handle dependencies sourced from Git repositories seamlessly. This includes:

- Fetching packages directly from Git repositories.
- Resolving Git SHAs, branches, and tags to fixed commits.
- Caching repository revisions locally to avoid repeated cloning.
- Managing URL redaction for security and logging hygiene.
- Employing the `uv-git` crate for Rust-side Git operations.

This integration allows project lockfiles (`uv.lock`) to contain precise references to Git commits, ensuring reproducible builds even with dependencies coming from evolving Git repositories.

For full details, see [Git Integration](#14.2).

### Git Integration Concepts

| Concept           | Role                             | Related Logic                      |
|-------------------|---------------------------------|----------------------------------|
| `find_uv_bin`     | Locates binary for external calls | `python/uv/_find_uv.py`           |
| `requirements.in` | Inputs for repository dependencies | `docs/guides/migration/pip-to-project.md` |
| `uv.lock`         | Locks Git commit SHAs             | `docs/guides/migration/pip-to-project.md` |
| `sysconfig`       | Path discovery on host system      | `python/uv/_find_uv.py`           |

Sources: [python/uv/_find_uv.py:11-16](), [docs/guides/migration/pip-to-project.md:1-5]().

---

## Consumption as a Dependency

When used as a dependency by other projects and tools, `uv` provides:

- Reliable binary discovery via `find_uv_bin()` ensuring that Python tooling can locate executables without brittle assumptions [python/uv/_find_uv.py:11-12]().
- A native PEP 517 build backend through the `uv-build` package, enabling seamless build isolation and metadata generation [crates/uv-build/ruff.toml:1-2]().
- Compatibility with multi-platform builds because Rust binaries are cross-compiled and packed into Python wheels.
- Foundation for higher-level integration such as CI/CD automation, environment management, and advanced dependency resolution features.

Sources: [python/uv/_find_uv.py:11-12](), [crates/uv-build/ruff.toml:1-2](), [docs/guides/migration/pip-to-project.md:1-5]().

---

This completes the high-level overview of the Python package distribution of the `uv` project and its auxiliary support for Git integration and build backends. For implementation and usage details, please refer to the respective child pages:

- [uv Python Package](#14.1)  
- [Git Integration](#14.2)

---

