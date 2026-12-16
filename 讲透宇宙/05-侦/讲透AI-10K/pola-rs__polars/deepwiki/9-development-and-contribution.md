<!-- source: DeepWiki mcp.deepwiki.com · repo pola-rs/polars · page 9 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AI_POLICY.md](AI_POLICY.md)
- [crates/polars-arrow/src/ffi/mmap.rs](crates/polars-arrow/src/ffi/mmap.rs)
- [crates/polars-arrow/src/mmap/array.rs](crates/polars-arrow/src/mmap/array.rs)
- [crates/polars-arrow/src/mmap/mod.rs](crates/polars-arrow/src/mmap/mod.rs)
- [docs/mlc-config.json](docs/mlc-config.json)
- [docs/source/development/contributing/index.md](docs/source/development/contributing/index.md)
- [docs/source/development/contributing/test.md](docs/source/development/contributing/test.md)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [docs/source/src/python/user-guide/misc/visualization.py](docs/source/src/python/user-guide/misc/visualization.py)
- [docs/source/user-guide/ecosystem.md](docs/source/user-guide/ecosystem.md)
- [docs/source/user-guide/io/parquet.md](docs/source/user-guide/io/parquet.md)
- [docs/source/user-guide/misc/visualization.md](docs/source/user-guide/misc/visualization.md)
- [docs/source/user-guide/sql/intro.md](docs/source/user-guide/sql/intro.md)
- [py-polars/tests/unit/operations/namespaces/test_plot.py](py-polars/tests/unit/operations/namespaces/test_plot.py)

</details>



## Overview and Purpose

Polars welcomes community contributions ranging from bug fixes and documentation updates to new features and performance enhancements [docs/source/development/contributing/index.md:7-10](). Because Polars bridges a high-performance Rust core with a Python API layer via PyO3, development requires coordinating multiple toolchains and adhering to strict contribution standards, testing protocols, and AI usage policies [AI_POLICY.md:1-10](), [.github/pull_request_template.md:1-22]().

This page serves as a high-level parent overview of the development, testing, CI/CD, error handling, and documentation workflows. 

Sources: `docs/source/development/contributing/index.md:5-10]`, `AI_POLICY.md:1-10]`, `.github/pull_request_template.md:1-22]()

---

## Contributing Guidelines and Local Environment Setup

Contributing to Polars requires forking the repository, configuring Git, and installing prerequisites including Rust (with nightly and Miri toolchains), Python (via pyenv), and `dprint` [docs/source/development/contributing/index.md:71-111](). Development is managed via a hierarchical Makefile system that handles virtual environment creation, dependency installation through `uv`, and linting tasks [docs/source/development/contributing/index.md:115-152](). 

Additionally, the project enforces an explicit AI usage policy which requires full disclosure of AI tools, mandates human-in-the-loop verification, and prohibits AI-generated code on "good first issues" to preserve learning opportunities for new contributors [AI_POLICY.md:1-24]().

```mermaid
graph TD
    Fork["Fork and Clone Polars"] --> Toolchains["Install Rust, Python, & dprint"]
    Toolchains --> VEnv["Create .venv & Install Dependencies"]
    VEnv --> Test["Run py-polars make test & make pre-commit"]
```
*(Diagram 1: Local Development Onboarding Workflow)*

Sources: `docs/source/development/contributing/index.md:57-152]`, `AI_POLICY.md:1-24]()`

---

## Building and Testing

Local development builds compile the Rust core libraries and link them into the Python virtual environment using `maturin` [Makefile:103-107](). Developers execute tests across both ecosystems, running `pytest` for the Python API and `cargo test` / `nextest` for the Rust core crates.

For detailed information on local environment setup, Makefile targets, test suites, assertion utilities, and benchmarks, see [Building and Testing](#9.1).

Sources: `docs/source/development/contributing/index.md:115-131]`, `Makefile:103-107]()`

---

## CI/CD and Release Process

Continuous integration workflows automatically enforce code formatting and linting (`ruff`, `mypy`, `clippy`, `rustfmt`) and validate compilation matrices across platforms and CPU feature flags. Releases involve building wheels for various platform targets and runtime variants, followed by automated publishing to PyPI.

For detailed information on GitHub Actions workflows, wheel building matrices, PyPI publishing, and release drafting, see [CI/CD and Release Process](#9.2).

Sources: `docs/source/development/contributing/index.md:144-152]()`

---

## Error Handling

Polars uses a structured error handling architecture built around `PolarsResult` and the `PolarsError` enum in Rust. Errors are propagated across the FFI boundary and mapped to appropriate Python exceptions to provide clear diagnostic messages for compute, I/O, and schema validation failures.

For detailed information on error types, exception hierarchies, warnings, propagation rules, and validation, see [Error Handling](#9.3).

Sources: `crates/polars-arrow/src/mmap/array.rs:16-30]()`

---

## Documentation Site and User Guide

The documentation ecosystem consists of an MkDocs-based user guide [docs/source/requirements.txt:15-19](), a Sphinx Python API reference, and executable code examples embedded directly from `docs/source/src/` [docs/source/user-guide/misc/visualization.md:10-12]() to ensure code snippets remain synchronized with functionality.

For detailed information on building docs, configuring MkDocs and Sphinx, and contributing documentation, see [Documentation Site and User Guide](#9.4).

Sources: `docs/source/requirements.txt:15-19]`, `docs/source/user-guide/misc/visualization.md:1-12]()`

---

