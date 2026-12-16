<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.editorconfig](.editorconfig)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [Dockerfile](Dockerfile)
- [docs/REVIEWER_RULES.md](docs/REVIEWER_RULES.md)
- [scripts/review/format_comment.py](scripts/review/format_comment.py)
- [scripts/review/invariant_guard.py](scripts/review/invariant_guard.py)
- [scripts/review/review_buckets.py](scripts/review/review_buckets.py)
- [scripts/review/risk_map.py](scripts/review/risk_map.py)
- [scripts/review/shard_pr.py](scripts/review/shard_pr.py)

</details>



This document provides information for developers working on Mergen, covering the build system, development workflows, output formats, and the PR review process. For instructions on building Mergen for end users, see the build documentation at [docs/BUILDING.md]().

## Build Variants

Mergen supports two primary disassembler backend variants: **iced** (requiring Rust) and **zydis** (C-only). The build system uses conditional compilation to select the backend at compile time.

*   **Iced Variant**: Uses the `iced-x86` disassembler. This requires a Rust toolchain to build the `icpped_rust` FFI wrapper.
*   **Zydis Variant**: Uses the `Zydis` disassembler (v4.1.0). This is a C-only dependency and does not require Rust.

### Build Configuration Workflow

```mermaid
graph TB
    subgraph "Configuration Scripts"
        CI["configure_iced.cmd"]
        CZ["configure_zydis.cmd"]
    end

    subgraph "Build System"
        CMAKE["CMakeLists.txt"]
        FIND_ICED["FindIced-Wrapper.cmake"]
    end

    subgraph "Backend Selection"
        ICED_LANE["ICED_FOUND=TRUE<br/>Links: icpped_rust"]
        ZYDIS_LANE["ICED_NOT_FOUND=TRUE<br/>Links: Zydis"]
    end

    CI -->|"Sets ICED_*"| CMAKE
    CZ -->|"-UICED_* -DBUILD_WITH_ZYDIS=ON"| CMAKE
    CMAKE --> FIND_ICED
    FIND_ICED -->|"If BUILD_WITH_ZYDIS"| ZYDIS_LANE
    FIND_ICED -->|"Else"| ICED_LANE
```

For details on configuration scripts and GitHub Actions matrix builds, see [Build Variants](#7.1).

**Sources:** [scripts/review/invariant_guard.py:77-132](), [.github/workflows/docker-image.yml:12-32]()

## Output Examples

Mergen generates LLVM IR output that represents the lifted binary code. Developers should familiarize themselves with the patterns found in `output.ll` and `output_no_opts.ll`.

### Common IR Patterns
*   **Stack Allocation**: Large `alloca` instructions represent the virtualized stack.
*   **GEP Memory Access**: Memory operations are transformed into `getelementptr` instructions against a base `%memory` pointer.
*   **Lazy Flag Evaluation**: The lifter often produces verbose flag computations that are simplified by custom optimization passes.

For annotated examples and a deep dive into the generated IR for protectors like Themida and VMP, see [Output Examples](#7.2).

**Sources:** [docs/themida_output.ll:1-20](), [docs/themida_output_lazy_fix.ll:1-20]()

## PR Review Process

Mergen maintains strict review rules to prevent semantic regressions and ensure the correctness of the lifting logic. The process is partially automated using scripts in `scripts/review/`.

### Review Severity Rubric
*   **P0**: Silent miscompiles, memory corruption, or security bugs.
*   **P1**: Incorrect semantics, broken build lanes, or false-green test gates.
*   **P2**: Reliability regressions or brittle tooling contracts.
*   **P3**: Documentation drift or non-blocking maintainability concerns.

### Review Automation
The following scripts help automate the review workflow:
*   `risk_map.py`: Generates a risk profile for the PR diff.
*   `shard_pr.py`: Splits large PRs into logical review buckets (e.g., core, disasm, semantics).
*   `invariant_guard.py`: Checks for violations of repo-specific invariants (e.g., backend selection hygiene).

For the full review contract and verification matrix, see [PR Review Process](#7.3).

**Sources:** [docs/REVIEWER_RULES.md:28-35](), [scripts/review/risk_map.py:49-100](), [scripts/review/invariant_guard.py:31-50]()

## Profiling and Benchmarking

Performance is critical for lifting large obfuscated functions. Mergen includes several PowerShell scripts for profiling and performance analysis.

### Profiling Tools
*   `bench_both.ps1`: Compares performance between iced and zydis backends.
*   `profile_samples.ps1`: Runs the lifter under a profiler for specific samples.
*   `compare_signature_perf.ps1`: Analyzes the efficiency of the Aho-Corasick function signature matching.

For details on how to run these benchmarks and interpret the results, see [Profiling and Benchmarking](#7.4).

## Docker Development Environment

The `Dockerfile` provides a standardized environment for both development and CI.

```mermaid
graph TB
    BASE["ubuntu:22.04"]
    DEPS["LLVM 18 + CMake + Git"]
    
    subgraph "Conditional Setup"
        RUST["Rust Toolchain<br/>(if INSTALL_RUST=true)"]
    end
    
    BUILD["cmake .. && cmake --build ."]
    
    BASE --> DEPS
    DEPS --> RUST
    RUST --> BUILD
```

**Sources:** [Dockerfile:1-42]()

### Compiler and Language Standards
Mergen requires a C++20 compliant compiler. Clang 18 is the primary supported compiler used in the Docker environment and CI.

| Entity | Requirement | File Reference |
|---|---|---|
| Language | C++20 | [.clang-format:8]() |
| Compiler | Clang 18 | [Dockerfile:28-33]() |
| Formatting | LLVM Style | [.clang-format:1]() |
| Indentation | 2 Spaces | [.editorconfig:5]() |

**Sources:** [Dockerfile:28-33](), [.clang-format:1-9](), [.editorconfig:1-10]()

---

