<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_health.yaml](.github/workflows/code_health.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/golang.yaml](.github/workflows/golang.yaml)
- [.github/workflows/pr_title.yaml](.github/workflows/pr_title.yaml)
- [.github/workflows/publish_vscode_extension.yaml](.github/workflows/publish_vscode_extension.yaml)
- [.github/workflows/python.yaml](.github/workflows/python.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/site.yaml](.github/workflows/site.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wasm.yaml](.github/workflows/wasm.yaml)
- [.gitignore](.gitignore)
- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [py/pyproject.toml](py/pyproject.toml)

</details>



This page documents the development infrastructure, build system, testing framework, and CI/CD processes for YARA-X. It covers how to set up a development environment, understand the testing approach, and work with the continuous integration pipelines. For information about the core architecture, see [Architecture](#1.1), and for details about the workspace structure, see [Workspace and Crates](#1.2).

## Build System Overview

YARA-X uses Cargo, Rust's package manager and build system, to manage dependencies, compile the codebase, and run tests. The project is organized as a Cargo workspace with multiple crates, each serving a specific purpose in the overall architecture.

Title: Development Infrastructure Overview
```mermaid
flowchart TD
    subgraph "Development Environment"
        A["Cargo Workspace"]
        B["Build System"]
        C["Testing Framework"]
        D["CI/CD Pipelines"]
    end

    A --> B
    A --> C
    A --> D

    subgraph "Build Components"
        E["Cargo.toml"]
        F["build.rs"]
        G["Feature Flags"]
        H["Dependencies"]
    end

    B --> E
    B --> F
    B --> G
    B --> H

    subgraph "Testing Components"
        I["Unit Tests"]
        J["Integration Tests"]
        K["Test Macros"]
        L["Test Data"]
    end

    C --> I
    C --> J
    C --> K
    C --> L

    subgraph "CI/CD Components"
        M["GitHub Actions"]
        N["Multi-Platform Testing"]
        O["Release Automation"]
        P["Code Health Checks"]
    end

    D --> M
    D --> N
    D --> O
    D --> P
```

Sources:
- [.github/workflows/tests.yaml:1-146]()
- [.github/workflows/release.yaml:1-270]()
- [.github/workflows/code_health.yaml:1-24]()

## Development Environment Setup

To set up a development environment for YARA-X, you'll need:

1.  **Rust Toolchain**: YARA-X requires Rust 1.85.1 or newer (MSRV) [.github/workflows/tests.yaml:32-32]().
2.  **Dependencies**: Some modules require additional system dependencies:
    *   `libmagic-dev` for the magic module [.github/workflows/tests.yaml:162-162]().
    *   `protobuf-compiler` for Protocol Buffer code generation [.github/workflows/tests.yaml:169-169]().
    *   For cross-compilation: appropriate toolchains (e.g., `gcc-multilib` for 32-bit builds) [.github/workflows/tests.yaml:162-162]().

### System Dependencies

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y libmagic-dev gcc-multilib protobuf-compiler

# For Protocol Buffer code generation
cargo install protobuf-codegen
```

Sources:
- [.github/workflows/tests.yaml:116-126]()
- [.github/workflows/tests.yaml:162-170]()

## Testing Framework

YARA-X has a comprehensive testing framework that includes unit tests, integration tests, and end-to-end tests. For detailed information on testing macros and data management, see [Testing Framework](#6.2).

### Test Organization

The testing framework is organized into several components:

1.  **Unit Tests**: Tests for individual functions and methods.
2.  **Integration Tests**: Tests that verify the interaction between components.
3.  **End-to-End Tests**: Tests that verify the entire system from rule compilation to scanning [lib/src/tests/mod.rs:1-1]().

Title: Test Infrastructure Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Condition["Condition Evaluation"]
        Pattern["Pattern Matching"]
        Rules["Rule Matching"]
        Fuzz["Fuzz Testing"]
    end

    subgraph "Code Entity Space"
        TC["test_condition! macro"]
        PM["pattern_match! macro"]
        TR["test_rule! macro"]
        JD["testdata/jumps.bin"]
    end

    Condition -- "verified by" --> TC
    Pattern -- "verified by" --> PM
    Rules -- "verified by" --> TR
    JD -- "input for" --> Rules
```

Sources:
- [lib/src/tests/mod.rs:1-162]()
- [lib/src/tests/mod.rs:5-5]()

### Test Macros

YARA-X defines several test macros in `lib/src/tests/mod.rs` to simplify writing tests for rules and patterns:

| Macro | Purpose |
| :--- | :--- |
| `test_condition!` | Tests if a condition evaluates to the expected result [lib/src/tests/mod.rs:7-37]() |
| `condition_true!` | Tests if a condition evaluates to true [lib/src/tests/mod.rs:39-46]() |
| `condition_false!` | Tests if a condition evaluates to false [lib/src/tests/mod.rs:48-55]() |
| `test_rule!` | Tests if a rule matches as expected [lib/src/tests/mod.rs:57-95]() |
| `pattern_match!` | Tests if a pattern matches specific data [lib/src/tests/mod.rs:135-162]() |

Sources:
- [lib/src/tests/mod.rs:7-162]()

## Continuous Integration and Deployment

YARA-X uses GitHub Actions for continuous integration and deployment. For details on Cargo workspace configuration and multi-platform builds, see [Build System and CI/CD](#6.1).

Title: CI/CD Pipeline Flow
```mermaid
flowchart TD
    subgraph "Workflows (.github/workflows/)"
        CH["code_health.yaml"]
        TS["tests.yaml"]
        RL["release.yaml"]
        CV["coverage.yaml"]
    end

    subgraph "Code Entities / Actions"
        CL["cargo clippy"]
        RF["cargo fmt"]
        CT["cargo test"]
        CB["cargo build --bin yr"]
        CC["cargo cbuild"]
        LC["cargo llvm-cov"]
    end

    CH --> CL
    CH --> RF
    TS --> CT
    TS --> CB
    RL --> CC
    CV --> LC
```

Sources:
- [.github/workflows/tests.yaml:1-146]()
- [.github/workflows/release.yaml:1-270]()
- [.github/workflows/code_health.yaml:1-24]()
- [.github/workflows/coverage.yaml:1-45]()

### Test Matrix

The `tests.yaml` workflow runs on multiple platforms and Rust versions using a matrix strategy [.github/workflows/tests.yaml:13-27]():

*   **MSRV**: Minimum Supported Rust Version (1.91.0) [.github/workflows/tests.yaml:32-32]().
*   **Architectures**: x86_64 and i686 (32-bit) [.github/workflows/tests.yaml:69-100]().
*   **OS**: Ubuntu, macOS, Windows (MSVC and GNU) [.github/workflows/tests.yaml:40-89]().
*   **Features**: `no-default-features`, `protoc`, `pulley`, `magic-module` [.github/workflows/tests.yaml:108-133]().

### Release Lifecycle

The release workflow [.github/workflows/release.yaml]() is triggered on tag creation [.github/workflows/release.yaml:6-8](). It validates the version number against the crate version [.github/workflows/release.yaml:60-63]() and performs LTO builds for maximum performance [.github/workflows/release.yaml:68-68]().

## Regular Expression Engine Development

YARA-X includes two regular expression engines: a Thompson NFA-based engine (`PikeVM`) and a faster but more limited engine (`FastVM`).

### Thompson NFA Engine (PikeVM)

The `PikeVM` executes bytecode produced by the Thompson compiler [lib/src/re/thompson/pikevm.rs:10-14](). It supports features like look-around assertions and non-greedy repetitions.

*   **Compiler**: Converts HIR to VM instructions [lib/src/re/thompson/compiler.rs:89-142]().
*   **VM**: Manages active threads and epsilon closures [lib/src/re/thompson/pikevm.rs:15-27]().

Sources:
- [lib/src/re/thompson/compiler.rs:1-142]()
- [lib/src/re/thompson/pikevm.rs:1-40]()

### Fast Engine (FastVM)

The `FastVM` is a faster alternative that supports a subset of regular expressions [lib/src/re/fast/fastvm.rs:12-17](). It uses a `BitmapSet` to track matching positions [lib/src/re/fast/fastvm.rs:26-33]().

Sources:
- [lib/src/re/fast/fastvm.rs:20-48]()

## Atom Extraction

The compiler extracts "atoms" (short literals) from regular expressions to use with the Aho-Corasick algorithm [lib/src/re/thompson/compiler.rs:79-87](). The `lit_extractor` manages this process, limiting the number and length of extracted atoms to prevent performance degradation [lib/src/re/thompson/compiler.rs:147-167]().

Sources:
- [lib/src/re/thompson/compiler.rs:74-167]()
- [lib/src/compiler/atoms/mod.rs:1-10]()

## Language Bindings Development

### Python Bindings
The Python extension is tested across multiple versions (3.9 to 3.14) on Linux, macOS, and Windows [.github/workflows/python.yaml:17-18](). It uses `maturin` for development and testing [.github/workflows/python.yaml:35-35]().

### Go Bindings
Go bindings are tested against a matrix of Go versions (1.19 to 1.26.x) [.github/workflows/golang.yaml:17-17](). They depend on the C API (`yara-x-capi`), which is installed via `cargo-c` during CI [.github/workflows/golang.yaml:35-38]().

Sources:
- [.github/workflows/python.yaml:1-49]()
- [.github/workflows/golang.yaml:1-46]()

---

