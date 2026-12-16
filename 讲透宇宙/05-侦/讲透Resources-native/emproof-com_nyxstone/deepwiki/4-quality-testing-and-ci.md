<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · page 4 Quality, Testing and CI · fetched 2026-11-16 -->

# Quality, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp.yml](.github/workflows/cpp.yml)
- [bindings/rust/tests/validation.rs](bindings/rust/tests/validation.rs)
- [tool/format.sh](tool/format.sh)
- [tool/static-analysis-cppcheck.sh](tool/static-analysis-cppcheck.sh)
- [tool/static-analysis-tidy.sh](tool/static-analysis-tidy.sh)

</details>



This section provides an overview of developer tooling, automated test suites, and continuous integration (CI) workflows implemented in Nyxstone to maintain code quality, verify cross-platform correctness, and prevent regressions across C++, Rust, and Python interfaces.

For deeper technical details, consult the child pages:
- Test Suites: [Test Suites](#4.1)
- CI Workflows: [CI Workflows](#4.2)
- Developer Tooling and Vendored Dependencies: [Developer Tooling and Vendored Dependencies](#4.3)

---

## Overview of Quality and CI Architecture

Nyxstone employs a multi-layered quality assurance setup. Developer tooling (`tool/`) standardizes source formatting via `clang-format` [tool/format.sh:1-26]() and performs static analysis using `cppcheck` [tool/static-analysis-cppcheck.sh:1-30]() and `clang-tidy` [tool/static-analysis-tidy.sh:1-47](). These checks are enforced automatically within GitHub Actions pipelines defined in `.github/workflows/` (such as `cpp.yml` [.github/workflows/cpp.yml:1-126]()) across a matrix of operating systems and LLVM versions.

```mermaid
graph TD
    sub5["Developer & CI Ecosystem"]
        sub5_fmt["format.sh"] --> |"Checks formatting"| sub5_tidy["static-analysis-tidy.sh"]
        sub5_cppcheck["static-analysis-cppcheck.sh"] --> |"Static checks"| sub5_yml["cpp.yml"]
        sub5_yml --> |"Runs build & test"| sub5_val["validation.rs"]

    style sub5 fill:none,stroke:#000000,stroke-width:1px
```
*Figure 4.1: High-level overview of static analysis scripts and CI pipeline integration.*

Sources: [.github/workflows/cpp.yml:1-126](), [tool/format.sh:1-26](), [tool/static-analysis-cppcheck.sh:1-30](), [tool/static-analysis-tidy.sh:1-47]()

---

## Test Suites

Nyxstone validates assembler and disassembler behavior using comprehensive test suites spanning multiple programming languages and environments. These include C++ unit tests integrated via CMake, Rust integration tests under `bindings/rust/tests/` (covering instruction validation, relocations, threading, and `ITSTATE` leakage guards) [bindings/rust/tests/validation.rs:1-193](), Python tests, and command-line interface smoke tests.

For detailed breakdown of individual test categories and regression tests (such as ARM LDR alignments and AArch64 page fixups), see [Test Suites](#4.1).

Sources: [bindings/rust/tests/validation.rs:1-193](), [.github/workflows/cpp.yml:35-43]()

---

## CI Workflows

Continuous integration is managed through GitHub Actions workflows (`cpp.yml` [.github/workflows/cpp.yml:1-126](), `rust.yml`, `python.yml`, and `doxygen.yml`). The `cpp.yml` workflow tests building and executing tests on `ubuntu-latest` (using LLVM 15) and `macos-latest` across multiple LLVM versions (LLVM 15 through 18) [.github/workflows/cpp.yml:13-126](). Code quality gates (formatting and static analysis) must pass before building and running target tests and CLI smoke checks [.github/workflows/cpp.yml:23-43]().

For platform matrices, job specifications, and documentation publishing pipelines, see [CI Workflows](#4.2).

Sources: [.github/workflows/cpp.yml:1-126]()

---

## Developer Tooling and Vendored Dependencies

Local developer tooling resides in the `tool/` directory, containing scripts for code formatting [tool/format.sh:1-26](), static analysis with `cppcheck` [tool/static-analysis-cppcheck.sh:1-30]() and `clang-tidy` [tool/static-analysis-tidy.sh:1-47](), and LLVM installation helpers. Additionally, external lightweight header-only dependencies are vendored under `vendor/` (such as command-line parsing via `argh.h` and expected monads via `expected.hpp`).

For script usage instructions, configuration details for `clang-format`/`clang-tidy`, and vendored dependency management, see [Developer Tooling and Vendored Dependencies](#4.3).

Sources: [tool/format.sh:1-26](), [tool/static-analysis-cppcheck.sh:1-30](), [tool/static-analysis-tidy.sh:1-47]()

---

