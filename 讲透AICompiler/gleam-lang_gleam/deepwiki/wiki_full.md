# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENCE](LICENCE)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/Cargo.toml](compiler-cli/Cargo.toml)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/Cargo.toml](compiler-core/Cargo.toml)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-wasm/Cargo.toml](compiler-wasm/Cargo.toml)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [gleam-bin/Cargo.toml](gleam-bin/Cargo.toml)
- [hexpm/Cargo.toml](hexpm/Cargo.toml)
- [images/lucy.png](images/lucy.png)
- [language-server/Cargo.toml](language-server/Cargo.toml)
- [licences/Apache-2.0.txt](licences/Apache-2.0.txt)
- [licences/BSD-3-Clause.txt](licences/BSD-3-Clause.txt)
- [licences/BSL-1.0.txt](licences/BSL-1.0.txt)
- [licences/CC0-1.0.txt](licences/CC0-1.0.txt)
- [licences/CDLA-Permissive-2.0.txt](licences/CDLA-Permissive-2.0.txt)
- [licences/ISC.txt](licences/ISC.txt)
- [licences/MIT.txt](licences/MIT.txt)
- [licences/MPL-2.0.txt](licences/MPL-2.0.txt)
- [test-output/Cargo.toml](test-output/Cargo.toml)
- [test-package-compiler/Cargo.toml](test-package-compiler/Cargo.toml)
- [test-project-compiler/Cargo.toml](test-project-compiler/Cargo.toml)

</details>



## Purpose and Scope

This document provides a high-level overview of the Gleam compiler repository, which implements a complete toolchain for the Gleam programming language. Gleam is a friendly, type-safe functional language designed for building scalable systems. It compiles to both Erlang (targeting the BEAM VM) and JavaScript (targeting Node.js, Deno, and Bun runtimes). [README.md:18-19](), [CHANGELOG.md:20-22](), [CHANGELOG.md:67-69]()

This repository is a Rust workspace containing:
- The core compiler engine (`compiler-core`) for lexing, parsing, type checking, and code generation. [compiler-core/Cargo.toml:5-13]()
- Command-line tools (`compiler-cli`, `gleam-bin`) for project orchestration, building, and testing. [compiler-cli/Cargo.toml:5-17](), [gleam-bin/Cargo.toml:5-12]()
- A Language Server Protocol implementation (`language-server`) for IDE integration. [language-server/Cargo.toml:1-5]()
- A WebAssembly interface (`compiler-wasm`) for browser-based compilation. [compiler-wasm/Cargo.toml:11-13]()
- Package management and Hex.pm integration (`hexpm`). [Cargo.toml:17-17]()
- Supporting crates for formatting (`format`), Erlang generation (`erlang-generation`), and pretty printing (`pretty-arena`). [Cargo.toml:18-21]()

For details on specific subsystems, see:
- [Repository Structure](#1.1) for workspace organization and crate roles.
- [Contributing Guide](#1.2) for development workflows, local environment setup, and CI expectations.

Sources: [README.md:1-28](), [Cargo.toml:4-22](), [compiler-core/Cargo.toml:1-13](), [compiler-cli/Cargo.toml:1-17](), [gleam-bin/Cargo.toml:1-12](), [compiler-wasm/Cargo.toml:11-13](), [CONTRIBUTING.md:6-103]()

## System Architecture

The Gleam repository is organized as a modular Rust workspace where `compiler-core` serves as the platform-agnostic engine used by all frontends. [Cargo.toml:4-22](), [compiler-cli/Cargo.toml:13-13](), [compiler-wasm/Cargo.toml:16-16]()

### High-Level System Organization

```mermaid
graph TB
    subgraph "Frontends & UIs"
        GleamBin["gleam (gleam-bin)<br/>Binary Entrypoint"]
        CLI["gleam-cli<br/>Command Implementations"]
        LSP["gleam-language-server<br/>IDE Integration"]
        WASM["gleam-wasm<br/>Browser Interface"]
    end
    
    subgraph "Core Logic"
        Core["gleam-core (compiler-core)<br/>Parsing, Typing, Codegen"]
        Format["gleam-format (format)<br/>Code Formatter"]
        ErlGen["erlang-generation<br/>Erlang AST Rendering"]
        Hexpm["hexpm<br/>Hex.pm Client"]
    end
    
    subgraph "Testing & Helpers"
        TestPkg["test-package-compiler"]
        TestProj["test-project-compiler"]
        TestOut["test-output"]
        Helpers["test-helpers-rs"]
    end
    
    GleamBin --> CLI
    CLI --> Core
    CLI --> Format
    CLI --> LSP
    LSP --> Core
    WASM --> Core
    
    TestPkg --> Core
    TestProj --> Core
    TestOut --> CLI
    TestPkg --> Helpers
    TestProj --> Helpers
    
    Core --> ErlGen
    Core --> Hexpm
```

**Diagram: Workspace Crate Dependencies**

The architecture promotes reusability; for instance, the `language-server` and `compiler-cli` both depend on `compiler-core` to ensure that IDE diagnostics and CLI build errors are identical. [compiler-cli/Cargo.toml:13-17](), [compiler-wasm/Cargo.toml:16-16]()

Sources: [Cargo.toml:4-22](), [compiler-core/Cargo.toml:61-63](), [compiler-cli/Cargo.toml:12-17](), [gleam-bin/Cargo.toml:12-12](), [compiler-wasm/Cargo.toml:16-22]()

### Cargo Workspace Crates

| Crate | Purpose | Key Dependencies |
|-------|---------|------------------|
| `gleam` | The main CLI binary (in `gleam-bin`). [gleam-bin/Cargo.toml:5-6]() | `compiler-cli` |
| `compiler-cli` | Implementation of CLI commands like `build`, `run`, and `new`. [compiler-cli/Cargo.toml:5-6]() | `compiler-core`, `language-server`, `hexpm`, `tokio` |
| `compiler-core` | The compilation pipeline (Lexer, Parser, Typer, Codegen). [compiler-core/Cargo.toml:5-6]() | `codespan-reporting`, `petgraph`, `askama`, `erlang-generation` |
| `language-server` | LSP implementation for editors. [language-server/Cargo.toml:1-5]() | `compiler-core`, `lsp-server`, `lsp-types` |
| `compiler-wasm` | Wasm bindings for the compiler. [compiler-wasm/Cargo.toml:11-13]() | `compiler-core`, `wasm-bindgen` |
| `format` | The Gleam code formatter. [Cargo.toml:19-19]() | `compiler-core`, `pretty-arena` |
| `erlang-generation` | Specialized logic for rendering Erlang code. [Cargo.toml:21-21]() | N/A |
| `test-package-compiler` | Snapshot tests for individual package compilation. [test-package-compiler/Cargo.toml:5-6]() | `compiler-core`, `insta` |

Sources: [Cargo.toml:4-22](), [compiler-core/Cargo.toml:11-80](), [compiler-cli/Cargo.toml:11-73](), [compiler-wasm/Cargo.toml:15-28](), [test-package-compiler/Cargo.toml:11-21]()

## Core Compilation Flow

The compiler transforms Gleam source code into target-specific assets through a multi-stage pipeline.

```mermaid
flowchart LR
    subgraph "Input"
        Source[".gleam files"]
        Config["gleam.toml"]
    end
    
    subgraph "compiler-core Pipeline"
        Lexer["Lexer<br/>(Tokens)"]
        Parser["Parser<br/>(Untyped AST)"]
        Typer["Type Inference<br/>(Typed AST)"]
        Check["Exhaustiveness<br/>Check"]
        Gen["Code Generation<br/>(Erlang / JS)"]
    end
    
    subgraph "Output"
        Erl[".erl / .hrl / .app"]
        JS[".mjs / .d.mts"]
        Cache[".cache files"]
    end
    
    Source --> Lexer
    Lexer --> Parser
    Parser --> Typer
    Config --> Typer
    Typer --> Check
    Check --> Gen
    Gen --> Erl
    Gen --> JS
    Typer --> Cache
    
    Cache -.->|"Incremental Build"| Typer
```

**Diagram: Compilation Pipeline**

The compiler uses `codespan-reporting` to provide high-quality error diagnostics and `bincode` for serializing module interfaces into `.cache` files to support incremental compilation. [compiler-core/Cargo.toml:13-13](), [compiler-core/Cargo.toml:27-27]()

Sources: [compiler-core/Cargo.toml:11-50](), [CHANGELOG.md:43-84]()

## Multi-Target Strategy

Gleam maintains a single semantic model while generating code for two distinct ecosystems:

1.  **Erlang/OTP**: Compiles to `.erl` files and `.hrl` headers, integrating with the BEAM VM. It uses `erlang-generation` for final rendering. [compiler-core/Cargo.toml:63-63](), [CHANGELOG.md:37-39]()
2.  **JavaScript**: Generates modern ES modules (`.mjs`) and TypeScript definition files (`.d.mts`). It includes a runtime prelude for features like `BitArray`. [compiler-core/Cargo.toml:48-48](), [CHANGELOG.md:16-22](), [CHANGELOG.md:67-69]()

Sources: [compiler-core/Cargo.toml:47-50](), [CHANGELOG.md:16-22](), [CHANGELOG.md:37-39](), [CHANGELOG.md:67-69]()

## Build System and Tooling

The build system is managed by `compiler-cli`, which handles:
- **Dependency Resolution**: Uses the `pubgrub` algorithm to resolve version constraints from `gleam.toml`. [Cargo.toml:79-79](), [compiler-core/Cargo.toml:33-33]()
- **Package Management**: Integrates with Hex.pm via the `hexpm` crate for publishing and fetching packages. [Cargo.toml:17-17](), [compiler-cli/Cargo.toml:54-54]()
- **Orchestration**: Manages the build order of packages and handles file-system locking to prevent concurrent build interference. [compiler-cli/Cargo.toml:38-38]()

Sources: [Cargo.toml:78-85](), [compiler-cli/Cargo.toml:35-44](), [compiler-core/Cargo.toml:31-35]()

## Project Metadata

- **Version**: 1.18.0-rc2 [gleam-bin/Cargo.toml:6-6]()
- **License**: Apache-2.0 [Cargo.toml:1-2]()
- **Rust Edition**: 2024 [compiler-core/Cargo.toml:8-8]()
- **Repository**: [https://github.com/gleam-lang/gleam](https://github.com/gleam-lang/gleam) [README.md:19-19]()

Sources: [gleam-bin/Cargo.toml:1-9](), [compiler-core/Cargo.toml:1-9](), [Cargo.toml:1-3]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/Cargo.toml](compiler-cli/Cargo.toml)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/Cargo.toml](compiler-core/Cargo.toml)
- [compiler-core/src/erlang/tests/binops.rs](compiler-core/src/erlang/tests/binops.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised_2.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised_2.snap)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-wasm/Cargo.toml](compiler-wasm/Cargo.toml)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [erlang-generation/Cargo.toml](erlang-generation/Cargo.toml)
- [erlang-generation/src/lib.rs](erlang-generation/src/lib.rs)
- [erlang-term-format/Cargo.toml](erlang-term-format/Cargo.toml)
- [erlang-term-format/src/lib.rs](erlang-term-format/src/lib.rs)
- [erlang-term-format/src/tests.rs](erlang-term-format/src/tests.rs)
- [gleam-bin/Cargo.toml](gleam-bin/Cargo.toml)
- [hexpm/Cargo.toml](hexpm/Cargo.toml)
- [images/lucy.png](images/lucy.png)
- [language-server/Cargo.toml](language-server/Cargo.toml)
- [test-output/Cargo.toml](test-output/Cargo.toml)
- [test-package-compiler/Cargo.toml](test-package-compiler/Cargo.toml)
- [test-project-compiler/Cargo.toml](test-project-compiler/Cargo.toml)
- [test/language/test/language/alternative_pattern.gleam](test/language/test/language/alternative_pattern.gleam)
- [test/language/test/language/anonymous_function_test.gleam](test/language/test/language/anonymous_function_test.gleam)
- [test/language/test/language/assertion_test.gleam](test/language/test/language/assertion_test.gleam)
- [test/language/test/language/bit_array_dynamic_size_test.gleam](test/language/test/language/bit_array_dynamic_size_test.gleam)
- [test/language/test/language/block_test.gleam](test/language/test/language/block_test.gleam)
- [test/language/test/language/bool_negation_test.gleam](test/language/test/language/bool_negation_test.gleam)
- [test/language/test/language/build_files_test.gleam](test/language/test/language/build_files_test.gleam)

</details>



This page documents the physical organization of the Gleam compiler repository as a Cargo workspace, detailing each crate's purpose, dependencies, and role in the overall system architecture.

## Cargo Workspace Organization

The Gleam compiler repository is organized as a Rust Cargo workspace containing several primary member crates. The workspace configuration defines shared dependencies and ensures consistent versioning across the toolchain.

```mermaid
graph TB
    subgraph "Cargo Workspace"
        Root["Cargo.toml<br/>(workspace root)"]
        
        subgraph "User-Facing Crates"
            GleamBin["gleam-bin<br/>(binary entrypoint)"]
            CompilerCli["compiler-cli<br/>(CLI implementation)"]
            CompilerWasm["compiler-wasm<br/>(WASM compiler)"]
            LangServer["language-server<br/>(LSP server)"]
        end
        
        subgraph "Core Libraries"
            CompilerCore["compiler-core<br/>(pure compiler)"]
            ErlGen["erlang-generation<br/>(Erlang Abstract Format)"]
            ErlTerm["erlang-term-format<br/>(ETF encoding)"]
            Format["format<br/>(code formatter)"]
            PrettyArena["pretty-arena<br/>(PPrint engine)"]
        end
        
        subgraph "Package Management"
            Hexpm["hexpm<br/>(Hex.pm client)"]
        end
        
        subgraph "Testing Infrastructure"
            TestHelpers["test-helpers-rs<br/>(test utilities)"]
            TestOutput["test-output<br/>(codegen tests)"]
            TestPackage["test-package-compiler<br/>(package tests)"]
            TestProject["test-project-compiler<br/>(project tests)"]
        end
    end
    
    Root --> GleamBin
    Root --> CompilerCli
    Root --> CompilerCore
    Root --> CompilerWasm
    Root --> LangServer
    Root --> Hexpm
    Root --> TestHelpers
    Root --> TestOutput
    Root --> TestPackage
    Root --> TestProject
    Root --> Format
    Root --> ErlGen
```

**Sources:** [Cargo.toml:4-22]()

## Dependency Architecture

The crates form a layered architecture where higher-level crates depend on lower-level ones. The `compiler-core` crate (named `gleam-core` in its manifest) serves as the foundation, providing pure compilation logic reused by all frontends.

```mermaid
graph LR
    subgraph "Entry Points"
        GleamBin["gleam-bin"]
    end
    
    subgraph "Frontend Layer"
        CompilerCli["compiler-cli"]
        CompilerWasm["compiler-wasm"]
        LangServer["language-server"]
    end
    
    subgraph "Logic & Generation"
        CompilerCore["compiler-core (gleam-core)"]
        Format["format"]
        ErlGen["erlang-generation"]
        ErlTerm["erlang-term-format"]
        Hexpm["hexpm"]
    end
    
    subgraph "Foundational"
        PrettyArena["pretty-arena"]
    end
    
    GleamBin --> CompilerCli
    
    CompilerCli --> CompilerCore
    CompilerCli --> LangServer
    CompilerCli --> Hexpm
    CompilerCli --> Format
    
    CompilerWasm --> CompilerCore
    CompilerWasm --> Hexpm
    
    LangServer --> CompilerCore
    
    CompilerCore --> ErlGen
    CompilerCore --> PrettyArena
    CompilerCore --> Hexpm
    
    Format --> PrettyArena
    
    ErlGen --> ErlTerm
```

**Sources:** [gleam-bin/Cargo.toml:12](), [compiler-cli/Cargo.toml:13-17](), [compiler-wasm/Cargo.toml:16](), [compiler-core/Cargo.toml:61-63](), [format/Cargo.toml:12]() (assumed based on project structure)

## Core and Logic Crates

### compiler-core (gleam-core)
The `compiler-core` crate is the heart of the Gleam compiler, containing all pure compilation logic including parsing, type checking, and code generation. It is target-agnostic regarding the execution environment.

| Component | Purpose | Key Dependencies |
|-----------|---------|------------------|
| Parser & AST | Source code parsing and syntax tree representation | `ecow`, `regex` |
| Type System | Type inference and checking | `id-arena`, `bimap`, `stacker` |
| Code Generation | Erlang and JavaScript output | `askama`, `erlang-generation` |
| Diagnostics | Error and warning formatting | `codespan-reporting` |
| Package Support | Hex.pm integration logic | `hexpm`, `pubgrub` |
| Serialization | Binary format for module interfaces | `bincode` |

**Sources:** [compiler-core/Cargo.toml:11-80]()

### erlang-generation
A specialized crate providing the `ErlangBuilder` trait [erlang-generation/src/lib.rs:89](). It abstracts the creation of the Erlang Abstract Format, mapping methods 1:1 to Erlang constructs [erlang-generation/src/lib.rs:81-87](). It uses `ErlangModuleName` to safely handle module name conversions (replacing `/` with `@`) [erlang-generation/src/lib.rs:30-37]().

**Sources:** [erlang-generation/src/lib.rs:19-180]()

### erlang-term-format
Handles the encoding of data into the Erlang External Term Format (ETF). This is essential for interop and generating BEAM-compatible artifacts.

**Sources:** [Cargo.toml:20]()

### format and pretty-arena
The `format` crate implements the Gleam code formatter. It relies on `pretty-arena`, which provides a Wadler-style pretty-printing engine based on a document-based layout system.

**Sources:** [Cargo.toml:18-19](), [compiler-cli/Cargo.toml:15]()

## Frontend Crates

### compiler-cli
Implements the command-line interface and build tool orchestration. It manages the file system, network requests for dependency resolution via `reqwest` [compiler-cli/Cargo.toml:28](), and coordinate concurrent builds using `fslock` [compiler-cli/Cargo.toml:38]().

**Sources:** [compiler-cli/Cargo.toml:11-45]()

### gleam-bin
The minimal entrypoint crate that compiles to the `gleam` binary. On Windows, it includes `static_vcruntime` to ensure the MSVC toolchain links the runtime statically [gleam-bin/Cargo.toml:14-17]().

**Sources:** [gleam-bin/Cargo.toml:1-12]()

### compiler-wasm
Enables the compiler to run in WebAssembly environments. It provides bindings for JavaScript and initializes a panic hook for better browser debugging [compiler-wasm/Cargo.toml:16-20]().

**Sources:** [compiler-wasm/Cargo.toml:11-28]()

### language-server
Implements the Language Server Protocol (LSP). It allows editors to provide features like "Go to Definition" and "Rename" for record fields [CHANGELOG.md:137-145](). It leverages `compiler-core` to perform incremental analysis of the project.

**Sources:** [Cargo.toml:11](), [compiler-cli/Cargo.toml:17]()

## Testing Infrastructure

The repository employs specialized crates for different testing tiers:

- **test-helpers-rs**: Shared utilities for setting up compiler state and virtual file systems.
- **test-package-compiler**: Focuses on testing the compilation of single packages using snapshot testing via `insta` [test-package-compiler/Cargo.toml:21]().
- **test-project-compiler**: Focuses on multi-package project builds and dependency resolution [test-project-compiler/Cargo.toml:1-13]().
- **test-output**: Validates the behavior of generated code (e.g., `echo` output) [Cargo.toml:14]().

**Sources:** [test-package-compiler/Cargo.toml:11-22](), [test-project-compiler/Cargo.toml:11-22]()

## Shared Dependencies and Tooling

The workspace uses a centralized `[workspace.dependencies]` section in the root `Cargo.toml` to ensure version consistency.

| Category | Key Libraries |
|----------|---------------|
| **Data Structures** | `im` (immutable), `ecow` (compact COW strings), `vec1` (non-empty) |
| **Serialization** | `serde`, `serde_json`, `toml` |
| **Path Handling** | `camino` (UTF-8 paths) |
| **Resolution** | `pubgrub` (dependency resolution algorithm) |

**Sources:** [Cargo.toml:25-91]()

## Versioning

All core compiler crates share a synchronized version number (currently `1.18.0-rc2`). This ensures compatibility across the CLI, Core, and WASM components.

**Sources:** [gleam-bin/Cargo.toml:6](), [compiler-cli/Cargo.toml:6](), [compiler-core/Cargo.toml:6](), [compiler-wasm/Cargo.toml:6]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [images/lucy.png](images/lucy.png)
- [test/typescript_declarations/.gitignore](test/typescript_declarations/.gitignore)
- [test/typescript_declarations/Makefile](test/typescript_declarations/Makefile)
- [test/typescript_declarations/README.md](test/typescript_declarations/README.md)
- [test/typescript_declarations/gleam.toml](test/typescript_declarations/gleam.toml)
- [test/typescript_declarations/main.ts](test/typescript_declarations/main.ts)
- [test/typescript_declarations/manifest.toml](test/typescript_declarations/manifest.toml)
- [test/typescript_declarations/src/typescript_declarations.gleam](test/typescript_declarations/src/typescript_declarations.gleam)

</details>



This guide provides instructions for contributing to the Gleam compiler project. It covers governance, licensing, development setup, workflow, and the process for submitting changes.

## Governance

Gleam is not owned by a corporation. The project is maintained by the core team and kindly supported by its sponsors. Development decisions are made through the GitHub issue tracker and pull request review process.

If you would like to support the project financially, please consider [sponsoring the project or members of the core team](https://gleam.run/sponsor).

Sources: [README.md:21-25](), [CONTRIBUTING.md:1-13]()

## License

The Gleam compiler is licensed under the **Apache License 2.0**. By contributing to this project, you agree that your contributions will be licensed under the same license.

Copyright © 2016 - present Louis Pilfold

The Apache 2.0 license allows you to:
- Use the software for any purpose
- Distribute the software
- Modify the software
- Distribute modified versions

Under the following conditions:
- Include a copy of the license with the software
- State significant changes made to the software
- Include a copy of the NOTICE file if one exists

Sources: [CONTRIBUTING.md:1-4](), [README.md:1-4]()

## Code of Conduct

All contributors are expected to adhere to the [code of conduct](https://github.com/gleam-lang/gleam/blob/main/CODE_OF_CONDUCT.md). Please be respectful and inclusive in all interactions.

Sources: [CONTRIBUTING.md:10-13]()

## Project Structure

Gleam is a friendly language for building type-safe systems that scale. The compiler itself is written in Rust and organized into several crates within a Cargo workspace.

### Repository Organization

The diagram below maps the repository structure to the primary functional units of the compiler system.

Title: Gleam Repository Crate Architecture
```mermaid
graph TD
    subgraph "Workspace Root"
        GleamBin["gleam-bin"]
        CompilerCli["compiler-cli"]
        CompilerCore["compiler-core"]
        CompilerWasm["compiler-wasm"]
    end

    subgraph "Infrastructure & Testing"
        Tests["test/"]
        Containers["containers/"]
        CI[".github/workflows/"]
        Makefile["Makefile"]
    end
    
    GleamBin --> CompilerCli
    CompilerCli --> CompilerCore
    CompilerWasm --> CompilerCore
    
    Makefile -.-> GleamBin
    Makefile -.-> Tests
    CI -.-> GleamBin
    CI -.-> CompilerWasm
```

Sources: [Makefile:15-28](), [.github/workflows/ci.yaml:127-132](), [.github/workflows/release.yaml:58-59]()

## Setting Up Development Environment

### Prerequisites

To develop the Gleam compiler, you need:

- **Rust**: Recent stable version [CONTRIBUTING.md:68-69]()
- **Erlang**: OTP 29 [[.github/workflows/ci.yaml:103-103]()]
- **Elixir**: 1.19 [[.github/workflows/ci.yaml:104-104]()]
- **NodeJS**: Version 25 [[.github/workflows/ci.yaml:110-110]()]
- **Deno**: Version 2.2 [[.github/workflows/ci.yaml:115-115]()]
- **Bun**: Version 1.2 [[.github/workflows/ci.yaml:120-120]()]

For Nix package manager users, there's a [gleam-nix flake](https://github.com/vic/gleam-nix) that can help set up a development environment. [CONTRIBUTING.md:71-73]()

### Environment Variables

The following environment variable can be useful during development:

| Variable | Purpose | Example |
|----------|---------|---------|
| `GLEAM_LOG` | Control compiler logging verbosity | `GLEAM_LOG=trace` |

Sources: [CONTRIBUTING.md:101-103]()

## Development Workflow

The contribution workflow involves several steps, from finding or creating an issue to getting your code merged.

### Contribution Process Diagram

This diagram bridges the natural language contribution steps to the actual code entities and files involved in the process.

Title: Contribution Lifecycle
```mermaid
flowchart TD
    Issue["Find/Open GitHub Issue"] --> Fork["Fork & Branch"]
    Fork --> Code["Modify Rust Code in compiler-core/ or compiler-cli/"]
    Code --> Changelog["Update CHANGELOG.md"]
    Changelog --> TestSuite["Run 'cargo test' or 'make test'"]
    TestSuite --> Format["Run 'cargo clippy' & 'gleam format'"]
    Format --> PR["Open Pull Request"]
    PR --> CI_Check["CI Pipeline (.github/workflows/ci.yaml)"]
    CI_Check --> Review["Core Team Review"]
    Review --> Merge["Rebase into main branch"]
```

Sources: [CONTRIBUTING.md:38-49](), [.github/workflows/ci.yaml:1-25]()

### Step-by-Step Contribution Guide

1. **Find or Create an Issue**: Look for an issue to work on or open a new one to discuss your proposed changes. [CONTRIBUTING.md:38-42]()
2. **Update CHANGELOG.md**: Document your changes in the changelog file. [CONTRIBUTING.md:43-43]()
3. **Open a Pull Request**: Submit your changes via PR and ensure CI passes. [CONTRIBUTING.md:44-45]()
4. **Address Review Feedback**: A Gleam team member will review the changes and may provide feedback. [CONTRIBUTING.md:46-47]()
5. **Rebase and Merge**: Once approved, code is rebased into `main`. [CONTRIBUTING.md:48-49]()

**Note:** Gleam does not accept contributions from AI agents. [CONTRIBUTING.md:51-51]()

## Running Tests

The project includes comprehensive test suites covering unit tests, integration tests, and cross-platform validation.

### Test Commands

| Command | Purpose |
|---------|---------|
| `cargo test` | Run all Rust unit and integration tests. [CONTRIBUTING.md:76-76]() |
| `make test` | Run unit tests, clippy, and all major integration suites. [Makefile:17-30]() |
| `make language-test` | Run language integration tests for all targets. [Makefile:39-41]() |
| `make test-watch` | Run compiler tests automatically when files change. [Makefile:55-57]() |

### Integration Test Projects

The CI validates the compiler against several real-world scenarios using the `gleam` binary itself:

- **Erlang Project**: `test/project_erlang` (or `project_erlang_windows` on Windows). Tests `gleam run`, `gleam check`, `gleam test`, and `gleam docs build`. [.github/workflows/ci.yaml:169-185]()
- **Erlang Shipment**: Validates `gleam export erlang-shipment` and the generated entrypoint scripts (`.sh` or `.ps1`). [.github/workflows/ci.yaml:187-199]()
- **Package Interface**: Validates `gleam export package-interface`. [.github/workflows/ci.yaml:201-203]()
- **TypeScript Declarations**: Validates generated `.d.mts` files using `tsc`. [test/typescript_declarations/Makefile:6-8]()

### Snapshot Testing

The compiler uses snapshot testing via `insta` for validating compiler output and project generation.

```bash
# Check for unused snapshots
make snapshots-check-unused

# Remove unused snapshots
make snapshots-fix-unused
```

Sources: [Makefile:31-37](), [compiler-cli/src/new/tests.rs:57-66]()

## Code Quality Standards

### Formatting

All Rust code must be formatted with `rustfmt`. CI enforces this by checking formatting. Gleam code within the project is formatted using the compiler itself. The `gleam format` command is also tested in generated CI workflows for new projects.

Sources: [compiler-cli/src/new.rs:173-173](), [Makefile:20-20]()

### Linting

Clippy is used to catch common mistakes. The CI treats warnings as errors using `RUSTFLAGS: "-D warnings"`.

```bash
# Run clippy locally
cargo clippy
```

Sources: [.github/workflows/ci.yaml:14-14](), [Makefile:20-20](), [CONTRIBUTING.md:107-112]()

## Continuous Integration and Release

### CI Matrix

The CI runs on a wide matrix of operating systems and architectures to ensure portability.

| OS | Target | Architecture |
|----|--------|--------------|
| Ubuntu | `x86_64-unknown-linux-gnu` | x86-64 |
| Ubuntu | `x86_64-unknown-linux-musl` | x86-64 |
| Ubuntu | `aarch64-unknown-linux-gnu` | aarch64 |
| macOS | `x86_64-apple-darwin` | x86_64 |
| macOS | `aarch64-apple-darwin` | arm64 |
| Windows | `x86_64-pc-windows-msvc` | x86-64 |

Sources: [.github/workflows/ci.yaml:34-79]()

### Release Pipeline

When a tag (e.g., `v*`) is pushed, the release pipeline triggers:

1. **Build Release**: Compiles the binary for all supported targets, including `wasm32-unknown-unknown` via `wasm-pack`. [.github/workflows/release.yaml:24-59]()
2. **Code Signing**: Windows binaries are signed using Azure Trusted Signing. [.github/workflows/release.yaml:78-80]()
3. **GitHub Release**: Creates a draft release with all binaries and checksums. [.github/workflows/release.yaml:101-117]()

### Nightly Builds

A nightly build runs every day at 00:45 UTC if there were changes in the last 24 hours. It publishes assets to a `nightly` tag and updates container images. [.github/workflows/release-nightly.yaml:1-134]()

## Container Images

Gleam provides a variety of container images based on different runtimes. These are built for multiple base images.

| Base Image Group | Variants |
|------------------|----------|
| **Minimal** | `scratch` |
| **Erlang** | `erlang`, `erlang-slim`, `erlang-alpine` |
| **Elixir** | `elixir`, `elixir-slim`, `elixir-alpine` |
| **NodeJS** | `node`, `node-slim`, `node-alpine` |

Sources: [.github/workflows/release-nightly.yaml:146-156](), [.github/workflows/release-containers.yaml:20-30]()

## Operating System Specific Code

The project supports FreeBSD, Linux, MacOS, OpenBSD, and Windows. Most OS-specific logic is handled by dependencies, but contributors should be mindful of:
- File path handling in tests (using `camino` for Utf8 paths). [compiler-cli/src/new.rs:4-4]()
- File permissions and executable extensions (`.exe` on Windows). [.github/workflows/ci.yaml:139-141]()
- CI targets for both GNU and MUSL. [.github/workflows/ci.yaml:37-40]()

Sources: [CONTRIBUTING.md:121-131](), [.github/workflows/ci.yaml:37-40]()

---

# Page: Core Compiler

# Core Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [images/lucy.png](images/lucy.png)

</details>



The `compiler-core` crate (`gleam-core`) is the pure compilation engine at the heart of the Gleam compiler. It is intentionally designed as a library without any I/O operations, making it reusable across different frontends: the CLI tool, the Language Server Protocol (LSP) implementation, and the WebAssembly compiler for browser-based environments.

Sources:
- [compiler-core/src/parse.rs:163-191]()
- [compiler-core/src/analyse.rs:151-161]()

## Design Principles

The core compiler follows these key principles:

1.  **Pure Functional Design**: No I/O operations - all file reading, network requests, and system interactions are handled by the frontend.
2.  **Reusability**: Shared by `gleam-bin` (CLI), `language-server`, and `compiler-wasm`.
3.  **Target Independence**: Can generate code for both Erlang (via BEAM) and JavaScript (Node.js/Deno/Bun).
4.  **Single-Pass Type Inference**: Implements a robust type system that flows through the AST.

Sources:
- [compiler-core/src/parse.rs:163-191]()
- [compiler-core/src/analyse.rs:167-194]()

## Frontend Integration

The frontends provide I/O capabilities while `compiler-core` provides the compilation logic.

#### Frontend to Code Entity Mapping

```mermaid
graph TB
    subgraph "Frontends (I/O Layer)"
        CLI["compiler-cli"]
        LSP["language-server"]
        WASM["compiler-wasm"]
    end
    
    subgraph "compiler-core (Pure Engine)"
        parse_mod["parse::parse_module()"]
        infer_mod["analyse::ModuleAnalyzerConstructor::infer_module()"]
        erl_gen["erlang::module()"]
        js_gen["javascript::Generator::compile()"]
        pretty_fmt["format::pretty()"]
    end
    
    CLI --> parse_mod
    CLI --> infer_mod
    CLI --> erl_gen
    CLI --> js_gen
    
    LSP --> parse_mod
    LSP --> infer_mod
    LSP --> pretty_fmt
    
    WASM --> parse_mod
    WASM --> js_gen
```

Sources:
- [compiler-core/src/parse.rs:163-167]()
- [compiler-core/src/analyse.rs:167-172]()
- [compiler-core/src/ast.rs:71-74]()

## Compilation Phase Data Flow

The compiler transforms source code through several distinct representations, starting with a raw string and ending with target-specific code.

```mermaid
graph LR
    subgraph "Phase 1: Lexing & Parsing"
        lexer["lexer::make_tokenizer()"]
        parser["Parser::parse_module()"]
    end
    
    subgraph "Phase 2: Semantic Analysis"
        typer["type_::expression::ExprTyper"]
        analyser["analyse::ModuleAnalyzer"]
    end
    
    subgraph "Phase 3: Code Generation"
        erl["erlang::module()"]
        js["javascript::Generator"]
    end

    Source["Source Code"] --> lexer
    lexer --> parser
    parser --> UntypedModule["ast::UntypedModule"]
    UntypedModule --> analyser
    analyser --> TypedModule["ast::TypedModule"]
    TypedModule --> erl
    TypedModule --> js
```

Sources:
- [compiler-core/src/parse.rs:168-171]()
- [compiler-core/src/analyse.rs:173-193]()
- [compiler-core/src/ast.rs:55-56]()

### Key Data Structures

The compiler operates on several core types throughout the compilation pipeline:

| Type | File Reference | Purpose |
| :--- | :--- | :--- |
| `UntypedModule` | [compiler-core/src/ast.rs:55]() | AST after parsing but before type checking. |
| `TypedModule` | [compiler-core/src/ast.rs:56]() | AST annotated with full type information and module interfaces. |
| `Type` | [compiler-core/src/type_.rs:56]() | Recursive enum representing Gleam types (Named, Fn, Var, Tuple). |
| `UntypedExpr` | [compiler-core/src/ast.rs:13]() | Expressions before type assignment. |
| `TypedExpr` | [compiler-core/src/ast.rs:12]() | Expressions with an `Arc<Type>` attached. |

Sources:
- [compiler-core/src/ast.rs:55-57]()
- [compiler-core/src/type_.rs:56-117]()

### Major Subsystems

#### 1. Parser and Lexer
The parser converts Gleam source into an `UntypedModule`. It uses a Simple Precedence Parser algorithm for expressions and operators.
- **Entry Point**: `parse::parse_module` [compiler-core/src/parse.rs:163-191]()
- **Lexer**: `lexer::make_tokenizer` [compiler-core/src/parse.rs:168]()
- For details, see [Compilation Pipeline](#2.1).

#### 2. Type System and Inference
Gleam uses a Hindley-Milner based type system. The `ExprTyper` traverses the AST, performing unification and managing the `Environment`.
- **Key Types**: `ExprTyper` [compiler-core/src/type_.rs:21]() and `Type` [compiler-core/src/type_.rs:56]()
- For details, see [Type Inference System](#2.3).

#### 3. AST and Analysis
The AST is split into `Untyped` and `Typed` variants. Analysis involves resolving imports, checking name casing, and building call graphs via the `ModuleAnalyzer`.
- **Analysis Entry**: `ModuleAnalyzerConstructor::infer_module` [compiler-core/src/analyse.rs:167-172]()
- For details, see [AST Structure](#2.2).

#### 4. Exhaustiveness Checking
Ensures that `case` expressions cover all possible patterns. It transforms patterns into decision trees for efficient code generation.
- **Location**: `exhaustiveness` module referenced in [compiler-core/src/type_/expression.rs:21]()
- For details, see [Pattern Matching and Exhaustiveness](#2.4).

#### 5. Code Generation
Target-specific generators for Erlang and JavaScript.
- **Erlang**: Generates `.erl` and `.hrl` files.
- **JavaScript**: Generates `.mjs` and `.d.mts` files.

#### 6. Formatting and Fixes
A pretty-printing system that handles indentation and comment preservation using a `Document` tree representation.
- **Formatter**: Logic utilized by `gleam format`.
- For details, see [Code Formatting](#2.6) and [Code Fixes and Transformations](#2.7).

#### 7. Error Handling
The compiler collects `Problems` during analysis rather than bailing on the first error, enabling better IDE feedback.
- **Location**: `error::Error` [compiler-core/src/error.rs:128]() and `type_::error::Problems` [compiler-core/src/type_/error.rs:25-29]()
- For details, see [Error Handling and Diagnostics](#2.5).

Sources:
- [compiler-core/src/parse.rs:34-53]()
- [compiler-core/src/analyse.rs:173-193]()
- [compiler-core/src/error.rs:128-144]()
- [compiler-core/src/type_/error.rs:25-66]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap](compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/erlang/tests/inlining.rs](compiler-core/src/erlang/tests/inlining.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/inline.rs](compiler-core/src/inline.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/inlining.rs](compiler-core/src/javascript/tests/inlining.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)

</details>



## Purpose and Scope

This document describes the compilation pipeline in the Gleam compiler core, covering the transformation of source code through lexing, parsing, type checking, and code generation. The pipeline is shared by all frontends (CLI, LSP, WASM) and produces either Erlang or JavaScript output.

For information about how the build system orchestrates multi-package compilation, see [Build System](#4). For details on the LSP's incremental compilation strategy, see [Language Server Protocol](#6).

## Overview

The Gleam compilation pipeline follows a classic multi-phase architecture where each phase transforms the representation and accumulates information for later stages. The `compiler-core` crate serves as the pure compilation engine.

### High-Level Data Flow

Title: Gleam Compiler Architecture
```mermaid
graph LR
    Source["Source Code<br/>(.gleam files)"]
    Lexer["Lexer<br/>make_tokenizer"]
    Parser["Parser<br/>parse_module"]
    UntypedAST["UntypedModule<br/>(parse tree)"]
    Analyser["ModuleAnalyzer<br/>infer_module"]
    TypedAST["TypedModule<br/>(typed AST)"]
    ErlangGen["Erlang Generator<br/>module_document"]
    JSGen["JavaScript Generator<br/>Generator::compile"]
    ErlangOut[".erl files"]
    JSOut[".mjs files"]
    
    Source --> Lexer
    Lexer --> Parser
    Parser --> UntypedAST
    UntypedAST --> Analyser
    Analyser --> TypedAST
    TypedAST --> ErlangGen
    TypedAST --> JSGen
    ErlangGen --> ErlangOut
    JSGen --> JSOut
```

**Sources:** [compiler-core/src/parse.rs:163-191](), [compiler-core/src/analyse.rs:167-194](), [compiler-core/src/erlang.rs:216-220](), [compiler-core/src/javascript.rs:205-207]()

## Phase 1: Lexing and Parsing

### Lexer
The lexer converts source text into a token stream. It is implemented as an iterator that yields `Result<Spanned, LexicalError>` where `Spanned` is a tuple of `(start, Token, end)` byte positions.

Title: Lexer Tokenization
```mermaid
graph TB
    subgraph "Lexer (parse/lexer.rs)"
        SourceText["Source Text<br/>(String)"]
        Tokenizer["make_tokenizer"]
        TokenStream["Iterator&lt;LexResult&gt;"]
    end
    
    subgraph "Token Types (token.rs)"
        Keywords["Keywords<br/>(fn, let, case, etc.)"]
        Identifiers["Names<br/>(Name, UpName)"]
        Literals["Literals<br/>(Int, Float, String)"]
        Operators["Operators<br/>(Plus, Minus, Pipe, etc.)"]
    end
    
    SourceText --> Tokenizer
    Tokenizer --> TokenStream
    TokenStream --> Keywords
    TokenStream --> Identifiers
    TokenStream --> Literals
    TokenStream --> Operators
```
**Sources:** [compiler-core/src/parse.rs:168-169](), [compiler-core/src/parse/lexer.rs:1-50](), [compiler-core/src/parse/token.rs:1-100]()

### Parser
The `Parser` struct maintains lookahead state (`tok0`, `tok1`) and uses recursive descent parsing with operator precedence for expressions. It produces an `UntypedModule`.

Title: Parser Logic Space
```mermaid
graph TB
    subgraph "Parser Structure (parse.rs)"
        ParserState["Parser&lt;T&gt;<br/>tokens: Iterator<br/>tok0, tok1: lookahead<br/>lex_errors: Vec<br/>doc_comments: VecDeque"]
        ParseModule["parse_module"]
        ParseDefinition["parse_definition"]
        ParseExpression["parse_expression"]
        ParsePattern["parse_pattern"]
    end
    
    subgraph "AST Entities (ast.rs)"
        UntypedModule["UntypedModule"]
        Definitions["TargetedDefinition<br/>(Import, Function, CustomType, etc.)"]
        Expressions["UntypedExpr<br/>(Var, Call, Case, etc.)"]
        Patterns["UntypedPattern<br/>(Constructor, Int, etc.)"]
    end
    
    ParserState --> ParseModule
    ParseModule --> ParseDefinition
    ParseDefinition --> ParseExpression
    ParseDefinition --> ParsePattern
    
    ParseModule --> UntypedModule
    ParseDefinition --> Definitions
    ParseExpression --> Expressions
    ParsePattern --> Patterns
```

The parser uses the **Simple Precedence Parser** algorithm for expressions and clause guards to handle operator precedence correctly [compiler-core/src/parse.rs:34-53]().

**Sources:** [compiler-core/src/parse.rs:163-191](), [compiler-core/src/parse.rs:197-200](), [compiler-core/src/ast.rs:55-56]()

## Phase 2: Type Checking and Semantic Analysis

Type checking is performed by `ModuleAnalyzer`, which transforms an `UntypedModule` into a `TypedModule`.

Title: Module Analysis and Type Inference
```mermaid
graph TB
    subgraph "Module Analysis Flow (analyse.rs)"
        UntypedMod["UntypedModule"]
        ModuleAnalyzer["ModuleAnalyzer::infer_module"]
        
        DepOrder["Dependency Ordering<br/>into_dependency_order"]
        
        InferConsts["Infer Constants<br/>ExprTyper"]
        InferFuncs["Infer Functions<br/>ExprTyper"]
        
        TypedMod["TypedModule"]
    end
    
    subgraph "Type System (type_/expression.rs)"
        ExprTyper["ExprTyper"]
        Env["Environment<br/>(scope, types)"]
        Hydrator["Hydrator<br/>(type variables)"]
        Problems["Problems collector"]
    end
    
    UntypedMod --> ModuleAnalyzer
    ModuleAnalyzer --> DepOrder
    DepOrder --> InferConsts
    DepOrder --> InferFuncs
    
    InferConsts --> ExprTyper
    InferFuncs --> ExprTyper
    ExprTyper --> Env
    ExprTyper --> Hydrator
    
    InferFuncs --> TypedMod
```

### Expression Type Inference
The `ExprTyper` struct walks expressions and performs bidirectional type inference. It tracks:
- **Purity**: Tracks whether a function is `Pure`, `Impure`, `TrustedPure`, or `Unknown` [compiler-core/src/type_/expression.rs:92-122]().
- **Implementations**: Tracks which targets (Erlang/JavaScript) a function supports based on its body and `@external` attributes [compiler-core/src/type_/expression.rs:32-60]().

**Sources:** [compiler-core/src/analyse.rs:167-194](), [compiler-core/src/type_/expression.rs:1-152]()

## Phase 3: Code Generation

### Erlang Backend
The Erlang generator produces idiomatic Erlang code, mapping Gleam's functional constructs to BEAM equivalents.

- **Module Document**: The `module_document` function coordinates the generation of the `-module`, `-export`, and `-export_type` attributes [compiler-core/src/erlang.rs:216-220]().
- **Variable Renaming**: `FunctionGenerator` handles Erlang's lack of variable shadowing by tracking `variable_names` and `taken_names` to generate unique identifiers like `A@1` [compiler-core/src/erlang.rs:123-191]().

**Sources:** [compiler-core/src/erlang.rs:106-118](), [compiler-core/src/erlang.rs:123-191]()

### JavaScript Backend
The JavaScript generator handles the lack of expression-based blocks and native tail recursion in JS.

- **Position Tracking**: The `Position` enum tracks if an expression is in `Tail` (needs `return`), `Statement` (value discarded), or `Expression` (value used) position [compiler-core/src/javascript/expression.rs:20-37]().
- **Block Lifting**: Blocks are lifted into statement scope using the `Assign` position to avoid unnecessary Immediately Invoked Function Expressions (IIFEs) [compiler-core/src/javascript/expression.rs:30-36]().
- **Scope Management**: `Scope` tracks user variables and synthesised variables (like `_pipe`, `_block`, `_capture`) to ensure unique identifiers in JS [compiler-core/src/javascript/expression.rs:144-159]().

Title: JavaScript Generator Context
```mermaid
graph TB
    subgraph "JS Generator (javascript/expression.rs)"
        Generator["Generator struct"]
        PositionEnum["Position<br/>Tail | Statement | Expression | Assign"]
        OrderingEnum["Ordering<br/>Strict | Loose"]
        Scope["Scope<br/>user_variables | high_water"]
    end
    
    subgraph "Output Transformation"
        TailRec["Tail Recursion<br/>can_recurse"]
        BlockLift["Block Lifting<br/>Position::Assign"]
        JSOutput["ES Modules (.mjs)"]
    end
    
    Generator --> PositionEnum
    Generator --> OrderingEnum
    Generator --> Scope
    Generator --> TailRec
    Generator --> BlockLift
    BlockLift --> JSOutput
```

**Sources:** [compiler-core/src/javascript/expression.rs:20-55](), [compiler-core/src/javascript/expression.rs:144-182](), [compiler-core/src/javascript.rs:100-156]()

## Error Handling and Diagnostics

Errors are represented by the `Error` enum, which includes variants for `Parse`, `Type`, `UnknownImport`, and cyclical dependencies [compiler-core/src/error.rs:128-183](). The `Problems` collector in the type checker accumulates errors and warnings without halting compilation immediately [compiler-core/src/type_/error.rs:25-66]().

**Sources:** [compiler-core/src/error.rs:128-183](), [compiler-core/src/type_/error.rs:25-66](), [compiler-core/src/analyse.rs:185]()

---

# Page: AST Structure

# AST Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/constant.rs](compiler-core/src/ast/constant.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)

</details>



This document describes the Abstract Syntax Tree (AST) representation used throughout the Gleam compiler, including the distinction between untyped and typed AST nodes, the structure of modules and definitions, and how AST nodes are organized and transformed during compilation.

For information about parsing source code into AST, see [Compilation Pipeline](#2.1). For information about type inference that transforms untyped to typed AST, see [Type Inference System](#2.3). For information about code formatting that preserves and pretty-prints AST, see [Code Formatting](#2.6).

---

## Two-Phase AST Design

The Gleam compiler uses a **two-phase AST representation**: `UntypedModule` and `TypedModule`. This design cleanly separates parsing from type checking, allowing each phase to operate on an appropriate representation.

### AST Transformation Flow

The flow begins with raw source code and ends with target-specific code generation, passing through two distinct AST states.

```mermaid
graph LR
    Source["Source Code<br/>.gleam files"]
    Lexer["lexer::make_tokenizer"]
    Parser["parse::parse_module"]
    UntypedAST["ast::UntypedModule"]
    TypeChecker["analyse::ModuleAnalyzer"]
    TypedAST["ast::TypedModule"]
    CodeGenErl["erlang::module"]
    CodeGenJS["javascript::Generator"]
    
    Source --> Lexer
    Lexer --> Parser
    Parser --> UntypedAST
    UntypedAST --> TypeChecker
    TypeChecker --> TypedAST
    TypedAST --> CodeGenErl
    TypedAST --> CodeGenJS
```

**Sources:** [compiler-core/src/parse.rs:163-191](), [compiler-core/src/analyse.rs:167-194](), [compiler-core/src/ast.rs:55-56]()

The two module types are defined as type aliases of a generic `Module<Info, Definitions>` struct:

| AST Phase | Type Alias | Info Type | Definitions Type |
|-----------|-----------|-----------|-----------------|
| **Untyped** | `UntypedModule` | `()` | `Vec<TargetedDefinition>` |
| **Typed** | `TypedModule` | `type_::ModuleInterface` | `TypedDefinitions` |

**Sources:** [compiler-core/src/ast.rs:55-56]()

---

## Module Structure

A `Module<Info, Definitions>` represents a complete Gleam source file and contains all top-level definitions and metadata.

### Module Fields

```mermaid
graph TB
    Module["Module&lt;Info, Definitions&gt;"]
    
    Module --> name["name: EcoString<br/>e.g. 'gleam/list'"]
    Module --> documentation["documentation: Vec&lt;EcoString&gt;<br/>Module doc comments"]
    Module --> type_info["type_info: Info<br/>() or ModuleInterface"]
    Module --> definitions["definitions: Definitions<br/>Functions, types, etc."]
    Module --> names["names: Names<br/>Type variable tracking"]
    Module --> unused["unused_definition_positions: HashSet&lt;u32&gt;<br/>Dead code tracking"]
```

**Sources:** [compiler-core/src/ast.rs:58-68]()

### TypedDefinitions Structure

Once type-checked, definitions are grouped into specialized vectors within the `TypedDefinitions` struct for easier access by code generators.

```mermaid
graph TB
    TypedDefs["TypedDefinitions"]
    
    TypedDefs --> imports["imports: Vec&lt;TypedImport&gt;"]
    TypedDefs --> constants["constants: Vec&lt;TypedModuleConstant&gt;"]
    TypedDefs --> custom_types["custom_types: Vec&lt;TypedCustomType&gt;"]
    TypedDefs --> type_aliases["type_aliases: Vec&lt;TypedTypeAlias&gt;"]
    TypedDefs --> functions["functions: Vec&lt;TypedFunction&gt;"]
```

**Sources:** [compiler-core/src/ast.rs:117-124]()

### TargetedDefinition

Untyped modules use `TargetedDefinition` to support conditional compilation via `@target(erlang)` or `@target(javascript)` attributes.

```rust
pub struct TargetedDefinition {
    pub definition: UntypedDefinition,
    pub target: Option<Target>,
}
```

**Sources:** [compiler-core/src/ast.rs:137-140]()

---

## Definition Types

Definitions are top-level items in a module. The `Definition` enum represents all possible types of top-level constructs.

### Definition Variants

```mermaid
graph LR
    Definition["Definition enum"]
    
    Definition --> Function["Function<br/>fn name() { }"]
    Definition --> TypeAlias["TypeAlias<br/>type Alias = Type"]
    Definition --> CustomType["CustomType<br/>type Name { }"]
    Definition --> ModuleConstant["ModuleConstant<br/>const name = value"]
    Definition --> Import["Import<br/>import module"]
```

**Sources:** [compiler-core/src/ast/untyped.rs:15-30]()

### Function Definition

Functions are represented by the `Function<T, Expr>` struct, parameterized by type `T` (for the return type) and `Expr` (for the body expressions).

| Field | Type | Description |
|-------|------|-------------|
| `location` | `SrcSpan` | Location of function head |
| `name` | `Option<SpannedString>` | Function name (None for anonymous) |
| `arguments` | `Vec<Arg<T>>` | Function parameters |
| `body` | `Vec<Statement<T, Expr>>` | Function body statements |
| `publicity` | `Publicity` | Public/Private/Internal |
| `return_annotation` | `Option<TypeAst>` | Optional explicit return type |
| `implementations` | `Implementations` | Target availability info |

**Sources:** [compiler-core/src/ast.rs:726-758](), [compiler-core/src/type_/expression.rs:35-60]()

### CustomType Definition

Custom types define Algebraic Data Types (ADTs) with one or more constructors.

```mermaid
graph TB
    CustomType["CustomType&lt;T&gt;"]
    
    CustomType --> name["name: EcoString"]
    CustomType --> publicity["publicity: Publicity"]
    CustomType --> opaque["opaque: bool"]
    CustomType --> parameters["parameters: Vec&lt;EcoString&gt;"]
    CustomType --> constructors["constructors: Vec&lt;RecordConstructor&lt;T&gt;&gt;"]
    
    constructors --> Constructor1["RecordConstructor"]
    Constructor1 --> con_name["name: EcoString"]
    Constructor1 --> con_args["arguments: Vec&lt;RecordConstructorArg&lt;T&gt;&gt;"]
```

**Sources:** [compiler-core/src/ast.rs:295-309](), [compiler-core/src/ast.rs:311-326]()

---

## Expression Nodes

Expressions are the core computational units. The AST uses two parallel expression enums: `UntypedExpr` and `TypedExpr`.

### Expression Variant Comparison

The primary difference between untyped and typed expressions is the presence of a `type_` field and resolved metadata like `ValueConstructor`.

```mermaid
graph TB
    subgraph Untyped["UntypedExpr (ast/untyped.rs)"]
        U_Var["Var { name: EcoString }"]
        U_Call["Call { fun: Box&lt;Self&gt;, arguments: Vec&lt;CallArg&lt;Self&gt;&gt; }"]
        U_BinOp["BinOp { name: BinOp, left: Box&lt;Self&gt;, right: Box&lt;Self&gt; }"]
    end
    
    subgraph Typed["TypedExpr (ast/typed.rs)"]
        T_Var["Var { name: EcoString, constructor: ValueConstructor, type_: Arc&lt;Type&gt; }"]
        T_Call["Call { fun: Box&lt;Self&gt;, arguments: Vec&lt;CallArg&lt;Self&gt;&gt;, type_: Arc&lt;Type&gt; }"]
        T_BinOp["BinOp { operator: BinOp, left: Box&lt;Self&gt;, right: Box&lt;Self&gt;, type_: Arc&lt;Type&gt; }"]
    end
```

**Sources:** [compiler-core/src/ast/untyped.rs:13-126](), [compiler-core/src/ast/typed.rs:15-235]()

### Key Expression Variants

- **Int / Float / String**: Literals with both the original source string and parsed values. [compiler-core/src/ast/typed.rs:16-34]()
- **List**: Contains elements and an optional tail for the `[first, ..rest]` syntax. [compiler-core/src/ast/typed.rs:70-75]()
- **Case**: Pattern matching construct. In typed form, it includes a `compiled_case` field which stores the optimized decision tree. [compiler-core/src/ast/typed.rs:96-102]()
- **Pipeline**: Represents the `|>` operator. During type checking, this is expanded into a series of assignments and function calls. [compiler-core/src/ast/typed.rs:46-52]()
- **BitArray**: Binary data segments with options like `size`, `unit`, and `endianness`. [compiler-core/src/ast/typed.rs:166-170]()
- **RecordUpdate**: Desugared to a block but kept as a distinct node for location tracking. [compiler-core/src/ast/typed.rs:181-213]()

---

## Pattern Nodes

Patterns appear in `case` expressions, `let` bindings, and function arguments.

### Pattern Variant Hierarchy

```mermaid
graph TB
    Pattern["Pattern&lt;Constructor, Type&gt;"]
    
    Pattern --> Variable["Variable<br/>name"]
    Pattern --> Discard["Discard<br/>_"]
    Pattern --> Constant["Int, Float, String"]
    Pattern --> List["List<br/>[a, b, ..tail]"]
    Pattern --> Constructor["Constructor<br/>Some(x)"]
    Pattern --> Tuple["Tuple<br/>#(a, b)"]
    Pattern --> BitArray["BitArray<br/>&lt;&lt;bits&gt;&gt;"]
    Pattern --> StringPrefix["StringPrefix<br/>'prefix' &lt;&gt; rest"]
```

**Sources:** [compiler-core/src/ast.rs:408-490]()

---

## Type Annotations (TypeAst)

`TypeAst` represents types as written in source code (e.g., in function signatures).

### TypeAst Variants

- **Constructor**: A named type like `List(Int)`.
- **Fn**: A function type like `fn(Int) -> String`.
- **Var**: A type variable like `a`.
- **Tuple**: A tuple type like `#(Int, Bool)`.
- **Hole**: A type hole `_` to be inferred.

**Sources:** [compiler-core/src/ast.rs:328-370]()

---

## Traversal and Inspection

### Finding Nodes

The `TypedModule` provides utilities to locate specific AST nodes or statements based on byte offsets.

- `find_node(byte_index: u32)`: Returns a `Located` wrapper around the node at that position. [compiler-core/src/ast.rs:77-93]()
- `find_statement(byte_index: u32)`: Specifically finds the statement containing the index. [compiler-core/src/ast.rs:95-102]()

### Visit and Folder Patterns

- **Visit**: A trait for read-only traversal of the AST. [compiler-core/src/ast/visit.rs:13-40]()
- **AstFolder**: A trait for mapping over the AST to produce a new tree. [compiler-core/src/ast_folder.rs:12-100]()

---

## Source Location Tracking

Every significant AST node implements `HasLocation`, returning a `SrcSpan`.

```rust
pub struct SrcSpan {
    pub start: u32,
    pub end: u32,
}
```

This ensures that even after multiple transformation stages, the compiler can accurately report errors or format the code by mapping AST nodes back to the original source.

**Sources:** [compiler-core/src/ast.rs:51-53](), [compiler-core/src/ast.rs:1044-1047]()

---

# Page: Type Inference System

# Type Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/fields.rs](compiler-core/src/type_/fields.rs)
- [compiler-core/src/type_/hydrator.rs](compiler-core/src/type_/hydrator.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/pipe.rs](compiler-core/src/type_/pipe.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/pretty.rs](compiler-core/src/type_/pretty.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)

</details>



The Type Inference system is the heart of the Gleam compiler's static analysis phase. It transforms an `UntypedModule` into a `TypedModule` by calculating and verifying types for every expression, statement, and definition. The system implements a Hindley-Milner style algorithm with extensions for row polymorphism (in records), variant inference, and target-specific implementation tracking.

## System Architecture

The inference process is orchestrated by the `ModuleAnalyzer`, which manages the high-level flow of analyzing a module's definitions in dependency order.

Title: Module Analysis Data Flow
```mermaid
graph TD
    subgraph "Module Level [analyse.rs]"
        MA["ModuleAnalyzer"]
        GC["call_graph::into_dependency_order"]
    end

    subgraph "Type Inference Core [type_/expression.rs]"
        ET["ExprTyper"]
        PT["PatternTyper"]
        ENV["Environment"]
        HYD["Hydrator"]
    end

    subgraph "Type Logic [type_.rs]"
        UNI["unify()"]
        INST["instantiate()"]
        GEN["generalize()"]
    end

    MA --> GC
    MA --> ET
    ET --> PT
    ET --> ENV
    PT --> ENV
    ET --> UNI
    UNI --> INST
    ENV --> HYD
```

Sources: [compiler-core/src/analyse.rs:196-206](), [compiler-core/src/type_/expression.rs:188-246](), [compiler-core/src/type_/pattern.rs:26-56]()

## Key Components

### ExprTyper
The `ExprTyper` is the primary recursive visitor for expressions. It maintains the state of the current function being checked, including its purity and target support.

| Field | Role |
| :--- | :--- |
| `environment` | Tracks variables, types, and modules in scope. |
| `problems` | A collector for `Error` and `Warning` diagnostics. |
| `hydrator` | Maps type names in AST to actual `Type` objects, managing type variables. |
| `implementations` | Tracks if the current code can run on Erlang, JS, or both. |

Sources: [compiler-core/src/type_/expression.rs:188-246](), [compiler-core/src/type_/hydrator.rs:1-20]()

### Environment Management
The `Environment` struct handles the symbol table and scoping. It distinguishes between the global module scope and the local function scope.

- **`scope`**: An `im::HashMap` of values (functions/constants) currently accessible. [compiler-core/src/type_/environment.rs:58-58]()
- **`module_types`**: Types defined in the current module or prelude. [compiler-core/src/type_/environment.rs:65-65]()
- **`local_variable_usages`**: A stack of maps used to track variable hits and detect unused variables. [compiler-core/src/type_/environment.rs:81-81]()

Sources: [compiler-core/src/type_/environment.rs:35-102]()

### PatternTyper
The `PatternTyper` handles type inference for `case` clauses and `let` assignments. It ensures that patterns are compatible with the subject type and registers new variables into the environment. It supports `PatternMode::Initial` for first-time assignments and `PatternMode::Alternative` for checking variables in OR-patterns.

Sources: [compiler-core/src/type_/pattern.rs:26-56](), [compiler-core/src/type_/pattern.rs:95-98]()

## Type Representation

Gleam types are represented by the `Type` enum. A critical feature is the `TypeVar`, which allows types to remain "unbound" until unified with a concrete type.

Title: Type Entity Relationship
```mermaid
classDiagram
    class Type {
        <<enum>>
        Named(package, module, name, arguments)
        Fn(arguments, return_)
        Tuple(elements)
        Var(Arc~RefCell~TypeVar~~)
    }

    class TypeVar {
        <<enum>>
        Unbound(id)
        Generic(id)
        Link(Arc~Type~)
    }

    Type "1" *-- "1" TypeVar : "is a Var"
    TypeVar "1" *-- "1" Type : "links to concrete"
```

- **`Link`**: When two types are unified (e.g., an unbound variable `a` is determined to be an `Int`), the `TypeVar` is updated to a `Link(Type)`. This implements efficient union-find for type equality. [compiler-core/src/type_.rs:1161-1171]()

Sources: [compiler-core/src/type_.rs:56-117](), [compiler-core/src/type_.rs:1161-1171]()

## The Unification Algorithm

Unification is the process of making two types identical by assigning values to their type variables.

1. **Structural Comparison**: If both are `Named`, `Fn`, or `Tuple`, their components are recursively unified. [compiler-core/src/type_.rs:1742-1892]()
2. **Variable Binding**: If one type is an `Unbound` variable, it is "linked" to the other type.
3. **Recursive Checks**: The "occurs check" prevents infinite types (e.g., `a = List(a)`).

### Variant Inference
Gleam performs "variant inference" for custom types. If a value is matched against a specific constructor, its type is updated with an `inferred_variant` index. This allows accessing fields that only exist on that specific variant.

Sources: [compiler-core/src/type_.rs:72-98](), [compiler-core/src/type_/pattern.rs:196-210]()

## Data Flow: From Untyped to Typed

The following diagram traces the lifecycle of a function call expression through the `ExprTyper`.

Title: Expression Typing Sequence
```mermaid
sequenceDiagram
    participant ET as ExprTyper
    participant ENV as Environment
    participant UNI as Unification Logic

    ET->>ET: infer(UntypedExpr::Call)
    ET->>ET: infer(callee) -> callee_type
    ET->>ET: infer(args) -> arg_types
    ET->>ENV: instantiate(callee_type)
    ENV-->>ET: fresh_fn_type
    Note over ET, UNI: Ensure callee is actually a function
    ET->>UNI: unify(fresh_fn_type.args, arg_types)
    UNI-->>ET: Success / UnifyError
    ET->>ET: Return TypedExpr::Call { type: fresh_fn_type.return }
```

Sources: [compiler-core/src/type_/expression.rs:847-887](), [compiler-core/src/type_/environment.rs:1092-1168]()

## Implementation Tracking

The system tracks `Implementations` to ensure that code using FFI or target-specific features is only called from compatible contexts.

- **`gleam`**: True if pure Gleam (works on all targets). [compiler-core/src/type_/expression.rs:51-51]()
- **`can_run_on_erlang` / `can_run_on_javascript`**: Indicates target compatibility. [compiler-core/src/type_/expression.rs:52-53]()

If a function is marked as supporting only JavaScript but is called in a module targeting Erlang, the `ExprTyper` emits a `FeatureNotSupported` error.

Sources: [compiler-core/src/type_/expression.rs:32-60](), [compiler-core/src/type_/expression.rs:2440-2460]()

## Purity Tracking

Gleam approximates function purity to provide warnings for unused pure functions.

- **`Pure`**: No side effects (panic, echo, etc). [compiler-core/src/type_/expression.rs:97-97]()
- **`Impure`**: Uses FFI, panics, or calls impure functions. [compiler-core/src/type_/expression.rs:104-104]()
- **`Unknown`**: Purity cannot be determined (e.g., higher-order functions). [compiler-core/src/type_/expression.rs:121-121]()

Sources: [compiler-core/src/type_/expression.rs:92-122]()

## Error and Warning Collection

Instead of halting on the first error, the system uses a `Problems` struct to collect multiple diagnostics.

- **Errors**: Result in `Outcome::PartialFailure` or `TotalFailure`. [compiler-core/src/type_/error.rs:145-249]()
- **Warnings**: Include unused variables, discarded `Result` values, and deprecated syntax. [compiler-core/src/warning.rs:161-188]()

Sources: [compiler-core/src/type_/error.rs:26-66](), [compiler-core/src/warning.rs:115-158]()

---

# Page: Pattern Matching and Exhaustiveness

# Pattern Matching and Exhaustiveness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/exhaustiveness.rs](compiler-core/src/exhaustiveness.rs)
- [compiler-core/src/exhaustiveness/missing_patterns.rs](compiler-core/src/exhaustiveness/missing_patterns.rs)
- [compiler-core/src/exhaustiveness/printer.rs](compiler-core/src/exhaustiveness/printer.rs)
- [compiler-core/src/javascript/decision.rs](compiler-core/src/javascript/decision.rs)
- [compiler-core/src/javascript/import.rs](compiler-core/src/javascript/import.rs)
- [compiler-core/src/javascript/tests/case.rs](compiler-core/src/javascript/tests/case.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/printer.rs](compiler-core/src/type_/printer.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/exhaustiveness.rs](compiler-core/src/type_/tests/exhaustiveness.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)
- [pretty-arena/src/lib.rs](pretty-arena/src/lib.rs)
- [test/language/test/language/directly_matching_case_subject_test.gleam](test/language/test/language/directly_matching_case_subject_test.gleam)

</details>



## Purpose and Scope

This document explains the pattern matching compilation and exhaustiveness checking system in the Gleam compiler. It covers how `case` expressions and `let assert` statements are transformed from high-level patterns into efficient decision trees, how the compiler verifies that all possible values are handled (exhaustiveness), and how these decision trees are translated into target code for Erlang and JavaScript.

The core logic resides in `compiler-core/src/exhaustiveness.rs`, which handles the transformation of typed AST patterns into a decision tree structure used for both code generation and safety analysis.

## Algorithm Foundation

The implementation is based on three academic papers:
- "How to compile pattern matching" by Jules Jacobs [compiler-core/src/exhaustiveness.rs:3-5]()
- "Efficient manipulation of binary data using pattern matching" by Per Gustafsson and Konstantinos Sagonas [compiler-core/src/exhaustiveness.rs:6-8]()
- "Compiling Pattern Matching to good Decision Trees" by Luc Maranget [compiler-core/src/exhaustiveness.rs:10-12]()

The initial decision tree implementation was adapted from Yorick Peterse's Rust implementation [compiler-core/src/exhaustiveness.rs:13-16]().

## Pattern Representation

### Simplified Pattern Types

Pattern matching uses a simplified `Pattern` enum rather than the full `TypedPattern` used during type checking. This representation is stored in an arena for cheap cloning via `Id<Pattern>` handles [compiler-core/src/exhaustiveness.rs:443-446]().

Decision Tree Pattern Mapping:
```mermaid
graph TB
    TypedPattern["TypedPattern (ast/typed.rs)"]
    Pattern["Pattern enum (exhaustiveness.rs)"]
    Arena["Arena&lt;Pattern&gt; (id_arena)"]
    
    TypedPattern -->|"converted during compilation"| Pattern
    Pattern -->|"stored in"| Arena
    Arena -->|"returns"| IdPattern["Id&lt;Pattern&gt;"]
    
    Pattern -->|variants| Discard["Discard"]
    Pattern -->|variants| Variable["Variable { name }"]
    Pattern -->|variants| Int["Int { int_value }"]
    Pattern -->|variants| Float["Float { float_value }"]
    Pattern -->|variants| String["String { value }"]
    Pattern -->|variants| StringPrefix["StringPrefix { prefix, rest }"]
    Pattern -->|variants| Variant["Variant { index, name, fields }"]
    Pattern -->|variants| Tuple["Tuple { elements }"]
    Pattern -->|variants| List["NonEmptyList { first, rest } | EmptyList"]
    Pattern -->|variants| BitArray["BitArray { tests }"]
```

**Sources:** [compiler-core/src/exhaustiveness.rs:443-494](), [compiler-core/src/ast/typed.rs:1-10]()

### Pattern and Runtime Checks

Two key types represent the matching process:

| Type | Purpose | Example |
|------|---------|---------|
| `PatternCheck` | Associates a variable with a pattern to check [compiler-core/src/exhaustiveness.rs:584-587]() | `a is Some(_)` |
| `RuntimeCheck` | A concrete check performed at runtime, including discovered variables [compiler-core/src/exhaustiveness.rs:602-605]() | `a instanceof Some` with fields `[a$0]` |

**Sources:** [compiler-core/src/exhaustiveness.rs:584-651]()

## Internal Case Representation

Case expressions are transformed into an internal representation where each branch can have multiple checks on different variables. This transformation allows easier decision tree compilation because branches can add checks on multiple variables simultaneously [compiler-core/src/exhaustiveness.rs:57-63]().

```mermaid
graph LR
    Branch["Branch (exhaustiveness.rs)"]
    Branch --> ClauseIndex["clause_index: usize"]
    Branch --> AltIndex["alternative_index: usize"]
    Branch --> Checks["checks: Vec&lt;PatternCheck&gt;"]
    Branch --> Guard["guard: Option&lt;usize&gt;"]
    Branch --> Body["body: Body"]
    
    Body --> Bindings["bindings: Vec&lt;(EcoString, BoundValue)&gt;"]
    Body --> BodyClause["clause_index: usize"]
```

**Sources:** [compiler-core/src/exhaustiveness.rs:122-154]()

### Unconditional Pattern Movement

Before tree construction, patterns that always match (Variables, Discards, etc.) are moved from the `checks` list into the `Body` as variable assignments [compiler-core/src/exhaustiveness.rs:168-172](). This optimization ensures the decision tree only contains nodes for actual branching logic [compiler-core/src/exhaustiveness.rs:192-205]().

**Sources:** [compiler-core/src/exhaustiveness.rs:168-341]()

## Decision Tree Structure

The compilation process produces a `Decision` tree. The `Switch` node is the primary branching mechanism, testing a variable and branching based on the result [compiler-core/src/exhaustiveness.rs:1385-1390]().

Decision Tree Entity Space:
```mermaid
graph TB
    Decision["Decision (enum)"]
    
    Decision --> Run["Run { body }"]
    Decision --> Fail["Fail"]
    Decision --> Switch["Switch { var, choices, fallback }"]
    Decision --> GuardNode["Guard { guard, if_true, if_false }"]
    
    Switch --> Choices["choices: Vec&lt;(RuntimeCheck, Decision)&gt;"]
    Switch --> Fallback["fallback: Decision"]
```

**Sources:** [compiler-core/src/exhaustiveness.rs:1385-1437]()

### Compilation Strategies

The compiler uses different strategies based on the type being matched, categorized by `BranchMode` [compiler-core/src/exhaustiveness.rs:794-797]().

| Branch Mode | Types | Matching Strategy |
|-------------|-------|-------------------|
| `Infinite` | Int, Float, String, BitArray | Requires a fallback/catch-all [compiler-core/src/exhaustiveness.rs:799-802]() |
| `Tuple` | Tuple types | Destructure elements [compiler-core/src/exhaustiveness.rs:804-807]() |
| `List` | List | Check empty vs non-empty [compiler-core/src/exhaustiveness.rs:809-812]() |
| `NamedType` | Custom types | Match variants based on constructor index [compiler-core/src/exhaustiveness.rs:814-817]() |

**Sources:** [compiler-core/src/exhaustiveness.rs:794-845]()

## Exhaustiveness and Safety Analysis

### Missing Pattern Detection

The `missing_patterns` function traverses the generated decision tree. If it reaches a `Decision::Fail` node, it means a combination of values is not covered [compiler-core/src/exhaustiveness/missing_patterns.rs:36-40]().

The algorithm maintains a stack of `Term` values representing successful checks. When a failure is reached, these terms are converted back into a human-readable pattern string using the `Printer` utility [compiler-core/src/exhaustiveness/printer.rs:10-15]().

**Sources:** [compiler-core/src/exhaustiveness/missing_patterns.rs:1-100](), [compiler-core/src/exhaustiveness/printer.rs:1-189]()

### Redundant Pattern Detection

Patterns are flagged as redundant if they are unreachable. This occurs if:
1. A previous branch already covered the same values [compiler-core/src/exhaustiveness.rs:1576-1580]().
2. The type system has inferred a specific variant for a variable, making patterns for other variants impossible [compiler-core/src/type_.rs:95-96](), [compiler-core/src/exhaustiveness.rs:1630-1640]().

**Sources:** [compiler-core/src/exhaustiveness.rs:1576-1665](), [compiler-core/src/type_.rs:69-96]()

## Code Generation

### JavaScript Backend

The JavaScript backend transforms the `Decision` tree into ES modules logic in `compiler-core/src/javascript/decision.rs`.

**Switch Node Generation:**
The generator produces `if-else` chains. It performs optimizations like merging nested `if` statements (e.g., `if (a) { if (b) ... }` becomes `if (a && b) ...`) and deduplicating fallback branches [compiler-core/src/javascript/decision.rs:378-400]().

**Guard Handling:**
Guards are compiled by evaluating the guard expression. If the guard fails, the logic falls back to the `if_false` decision node [compiler-core/src/javascript/decision.rs:602-610]().

**Sources:** [compiler-core/src/javascript/decision.rs:1-100](), [compiler-core/src/javascript/decision.rs:378-567]()

### Bit Array Pattern Matching

Bit array matching is handled via a sequence of tests including size checks, value matching, and alignment verification [compiler-core/src/exhaustiveness.rs:899-910]().

| Test | Purpose |
|------|---------|
| `Size(>=, offset)` | Ensure the bit array has enough remaining bits [compiler-core/src/exhaustiveness.rs:901]() |
| `Match(value, action)` | Compare a segment's value against a literal [compiler-core/src/exhaustiveness.rs:903]() |
| `CatchAllIsBytes` | Verify the remaining bits are byte-aligned [compiler-core/src/exhaustiveness.rs:905]() |

**Sources:** [compiler-core/src/exhaustiveness.rs:899-1007]()

## Implementation Details and Key Functions

| Function | Location | Role |
|----------|----------|------|
| `compile_case` | `exhaustiveness.rs` | Entry point for compiling a list of clauses into a `Decision` tree [compiler-core/src/exhaustiveness.rs:1439](). |
| `missing_patterns` | `missing_patterns.rs` | Analyzes a tree to find uncovered value combinations [compiler-core/src/exhaustiveness/missing_patterns.rs:36](). |
| `branch_mode` | `exhaustiveness.rs` | Determines the branching strategy for a specific type [compiler-core/src/exhaustiveness.rs:794](). |
| `generate` | `javascript/decision.rs` | Recursively converts a `Decision` tree into JavaScript AST/code [compiler-core/src/javascript/decision.rs:105](). |

**Sources:** [compiler-core/src/exhaustiveness.rs:1439-1445](), [compiler-core/src/exhaustiveness/missing_patterns.rs:36-40](), [compiler-core/src/javascript/decision.rs:105-110]()

---

# Page: Error Handling and Diagnostics

# Error Handling and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/beam_compiler.rs](compiler-cli/src/beam_compiler.rs)
- [compiler-cli/templates/gleam@@compile.erl](compiler-cli/templates/gleam@@compile.erl)
- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/diagnostic.rs](compiler-core/src/diagnostic.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/error/snapshots/gleam_core__error__tests__hex_session_revoked.snap](compiler-core/src/error/snapshots/gleam_core__error__tests__hex_session_revoked.snap)
- [compiler-core/src/error/snapshots/gleam_core__error__tests__io_copy_directory_error.snap](compiler-core/src/error/snapshots/gleam_core__error__tests__io_copy_directory_error.snap)
- [compiler-core/src/error/snapshots/gleam_core__error__tests__io_delete_file_error.snap](compiler-core/src/error/snapshots/gleam_core__error__tests__io_delete_file_error.snap)
- [compiler-core/src/error/snapshots/gleam_core__error__tests__io_link_file_error_not_windows.snap](compiler-core/src/error/snapshots/gleam_core__error__tests__io_link_file_error_not_windows.snap)
- [compiler-core/src/error/snapshots/gleam_core__error__tests__io_link_file_error_windows.snap](compiler-core/src/error/snapshots/gleam_core__error__tests__io_link_file_error_windows.snap)
- [compiler-core/src/error/tests.rs](compiler-core/src/error/tests.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)
- [hexpm/src/version/lexer.rs](hexpm/src/version/lexer.rs)
- [hexpm/src/version/parser.rs](hexpm/src/version/parser.rs)
- [hexpm/src/version/tests.rs](hexpm/src/version/tests.rs)

</details>



This document describes the error handling and diagnostic reporting system in the Gleam compiler. This includes the collection, categorization, and formatting of compilation errors and warnings from all compilation phases.

---

## Overview

The Gleam compiler uses a sophisticated error handling system that:

1.  **Accumulates errors and warnings** rather than failing fast, allowing multiple issues to be reported in a single compilation pass [compiler-core/src/type_/error.rs:23-27]().
2.  **Categorizes errors** by compilation phase (parsing, type checking, code generation, etc.) [compiler-core/src/error.rs:128-250]().
3.  **Provides rich diagnostics** with source location information, helpful error messages, and suggestions using the `codespan` style [compiler-core/src/warning.rs:255-265]().
4.  **Supports both errors and warnings** with separate collection and emission mechanisms [compiler-core/src/warning.rs:37-39]().
5.  **Enables fault tolerance** in the Language Server Protocol (LSP) implementation by continuing analysis even after errors via the `Problems` collector [compiler-core/src/analyse.rs:185-185]().

The system is designed to be informative and helpful to developers, with error messages that include context, suggestions, and precise source locations.

---

## Error Type Hierarchy

The error system uses nested enum types to categorize errors by compilation phase. The top-level `Error` enum encompasses all possible error conditions, with variants delegating to phase-specific error types.

### Error Structure Diagram

Title: Error Type Hierarchy
```mermaid
graph TB
    Error["Error enum<br/>(compiler-core/src/error.rs)"]
    
    Parse["Parse variant<br/>ParseError"]
    Type["Type variant<br/>Vec1&lt;type_::Error&gt;"]
    UnknownImport["UnknownImport variant"]
    DuplicateModule["DuplicateModule variant"]
    ImportCycle["ImportCycle variant"]
    FileIo["FileIo variant"]
    Others["+ 30 other variants"]
    
    Error --> Parse
    Error --> Type
    Error --> UnknownImport
    Error --> DuplicateModule
    Error --> ImportCycle
    Error --> FileIo
    Error --> Others
    
    TypeErrors["type_::Error enum<br/>(type_/error.rs)"]
    TypeVariants["UnknownVariable<br/>UnknownType<br/>UnknownModule<br/>IncorrectArity<br/>CouldNotUnify<br/>RecursiveType<br/>+ 80 more variants"]
    
    Type --> TypeErrors
    TypeErrors --> TypeVariants
    
    ParseError["ParseError<br/>(parse/error.rs)"]
    ParseVariants["UnexpectedToken<br/>ExpectedExpr<br/>LexError<br/>+ 20 more variants"]
    
    Parse --> ParseError
    ParseError --> ParseVariants
```

The top-level `Error` enum in [compiler-core/src/error.rs:128-340]() wraps errors from various subsystems, such as `Parse` [compiler-core/src/error.rs:130-134]() and `Type` [compiler-core/src/error.rs:137-144](). The `type_::Error` enum in [compiler-core/src/type_/error.rs:145-500]() contains the specific details for type-checking failures like `IncorrectArity` [compiler-core/src/type_/error.rs:232-238]() or `UnknownVariable` [compiler-core/src/type_/error.rs:164-175]().

**Sources:** [compiler-core/src/error.rs:128-340](), [compiler-core/src/type_/error.rs:145-500]()

---

## Problems Collection Mechanism

The `Problems` struct serves as the central accumulator for errors and warnings during type checking and analysis.

Title: Problems Collection During Type Checking
```mermaid
graph LR
    subgraph "Type Checking Phase"
        ExprTyper["ExprTyper<br/>(expression.rs)"]
        PatternTyper["PatternTyper<br/>(pattern.rs)"]
        ModuleAnalyzer["ModuleAnalyzer<br/>(analyse.rs)"]
    end
    
    Problems["Problems struct<br/>{errors: Vec&lt;Error&gt;<br/>warnings: Vec&lt;Warning&gt;}"]
    
    ExprTyper -->|"self.problems.error()"| Problems
    ExprTyper -->|"self.problems.warning()"| Problems
    PatternTyper -->|"self.problems.error()"| Problems
    PatternTyper -->|"self.problems.warning()"| Problems
    ModuleAnalyzer -->|"self.problems.error()"| Problems
    
    Problems -->|"sort()"| Sorted["Sorted by location"]
    Sorted -->|"take_errors()"| ErrorsVec["Vec&lt;Error&gt;"]
    Sorted -->|"take_warnings()"| WarningsVec["Vec&lt;Warning&gt;"]
```

The `Problems` struct [compiler-core/src/type_/error.rs:26-66]() provides methods to:
*   **`error(error: Error)`**: Register a type error [compiler-core/src/type_/error.rs:45-47]().
*   **`warning(warning: Warning)`**: Register a warning [compiler-core/src/type_/error.rs:51-53]().
*   **`sort()`**: Sort errors and warnings by source location [compiler-core/src/type_/error.rs:38-41]().
*   **`take_errors()`**: Extract all accumulated errors [compiler-core/src/type_/error.rs:57-59]().
*   **`take_warnings()`**: Extract all accumulated warnings [compiler-core/src/type_/error.rs:63-65]().

**Sources:** [compiler-core/src/type_/error.rs:26-66](), [compiler-core/src/analyse.rs:185-185](), [compiler-core/src/analyse.rs:206-206]()

---

## Error Generation Flow

Compilation results are wrapped in the `Outcome` enum, which represents the success or failure state of a phase.

Title: Error Generation Flow
```mermaid
flowchart TB
    Source["Source Code<br/>.gleam file"]
    
    subgraph "Parsing Stage"
        Parser["Parser::parse_module()"]
        ParseResult["Result&lt;Parsed, ParseError&gt;"]
    end
    
    subgraph "Type Checking Stage"
        ModuleAnalyzer["ModuleAnalyzer::infer_module()"]
        ExprTyper["ExprTyper"]
        PatternTyper["PatternTyper"]
        Problems["Problems instance"]
    end
    
    subgraph "Result Construction"
        Sort["problems.sort()"]
        Outcome["Outcome enum:<br/>Ok / PartialFailure / TotalFailure"]
    end
    
    Source --> Parser
    Parser --> ParseResult
    
    ParseResult -->|"Ok(parsed)"| ModuleAnalyzer
    ModuleAnalyzer --> ExprTyper
    ModuleAnalyzer --> PatternTyper
    ExprTyper -->|"accumulate"| Problems
    PatternTyper -->|"accumulate"| Problems
    
    Problems --> Sort
    Sort --> Outcome
```

1.  **Parse Errors**: Returned as a `Result` from the parser. If parsing fails completely, it results in a `TotalFailure` [compiler-core/src/analyse.rs:140-144]().
2.  **Type Errors**: Accumulated in `Problems` during `ModuleAnalyzer::infer_module()` [compiler-core/src/analyse.rs:167-194]().
3.  **Outcome**: The `Outcome` type captures whether the process was a total success, a total failure, or a partial failure where some output was generated despite errors [compiler-core/src/analyse.rs:21-21]().

**Sources:** [compiler-core/src/analyse.rs:140-194](), [compiler-core/src/type_/expression.rs:1-21]()

---

## Warning System Architecture

Warnings are emitted through a decoupled IO system, allowing different frontends (CLI, LSP) to handle them appropriately.

Title: Warning System Architecture
```mermaid
graph TB
    subgraph "Warning Emission Infrastructure"
        WarningEmitterIO["trait WarningEmitterIO<br/>emit_warning(Warning)"]
        NullEmitter["NullWarningEmitterIO"]
        VectorEmitter["VectorWarningEmitterIO<br/>warnings: RwLock&lt;Vec&lt;Warning&gt;&gt;"]
        
        WarningEmitterIO --> NullEmitter
        WarningEmitterIO --> VectorEmitter
    end
    
    subgraph "Warning Emitters"
        WarningEmitter["WarningEmitter<br/>count: AtomicUsize<br/>emitter: Rc&lt;dyn WarningEmitterIO&gt;"]
        TypeWarningEmitter["TypeWarningEmitter<br/>module_path: Utf8PathBuf<br/>module_src: EcoString<br/>emitter: WarningEmitter"]
    end
    
    subgraph "Warning Types"
        Warning["Warning enum<br/>(warning.rs)"]
        TypeWarning["Warning::Type"]
        Deprecated["Warning::DeprecatedSyntax"]
        Unused["UnusedVariable / UnusedValue"]
    end
    
    WarningEmitter -->|"uses"| WarningEmitterIO
    TypeWarningEmitter -->|"wraps"| WarningEmitter
    
    TypeWarningEmitter -->|"emitter.emit()"| WarningEmitter
    WarningEmitter -->|"emitter.emit_warning()"| WarningEmitterIO
```

The warning system architecture consists of:
*   **`WarningEmitterIO`**: A trait for emitting warnings [compiler-core/src/warning.rs:37-39]().
*   **`VectorWarningEmitterIO`**: A thread-safe implementation that collects warnings in a `Vec` [compiler-core/src/warning.rs:49-51]().
*   **`WarningEmitter`**: Manages a counter of warnings and an underlying IO emitter [compiler-core/src/warning.rs:86-93]().
*   **`TypeWarningEmitter`**: A specialized emitter for type-checking warnings that associates them with a specific module path and source [compiler-core/src/warning.rs:128-132]().

**Sources:** [compiler-core/src/warning.rs:37-158]()

---

## Diagnostic Formatting and Location Tracking

Gleam uses the `codespan` style for formatting diagnostics, which relies on `SrcSpan` for byte-offset tracking and `LineNumbers` for mapping to human-readable lines and columns.

### Location Tracking
*   **`SrcSpan`**: Represents a range in the source code using byte offsets `start` and `end` [compiler-core/src/ast.rs:51-53]().
*   **`LineNumbers`**: A utility used to convert these byte offsets into line and column numbers for display [compiler-core/src/analyse.rs:26-26]().

### Diagnostic Structure
The `Diagnostic` struct [compiler-core/src/diagnostic.rs:1-1]() (referenced in [compiler-core/src/error.rs:9-9]()) contains:
*   **`title`**: A short description of the error.
*   **`text`**: Detailed explanation.
*   **`level`**: Error or Warning [compiler-core/src/diagnostic.rs:23-23]().
*   **`location`**: The primary `Location` and path.
*   **`labels`**: Specific `Label` highlights within the source code [compiler-core/src/diagnostic.rs:9-9]().

### Purity and Target Diagnostics
The compiler also tracks metadata that informs diagnostics:
*   **`Purity`**: Tracks if a function is `Pure`, `TrustedPure`, `Impure`, or `Unknown` [compiler-core/src/type_/expression.rs:92-122](). Calling an impure function from a pure context can trigger a diagnostic.
*   **`Implementations`**: Tracks which targets (Erlang, JS) a function supports [compiler-core/src/type_/expression.rs:32-60](). If a function is called on a target it doesn't support, a diagnostic is emitted.

**Sources:** [compiler-core/src/type_/expression.rs:32-122](), [compiler-core/src/type_/error.rs:1-40](), [compiler-core/src/error.rs:1-30](), [compiler-core/src/diagnostic.rs:1-23]()

---

## Warning Categories

Warnings are defined in the `Warning` enum [compiler-core/src/warning.rs:161-188]() and `DeprecatedSyntaxWarning` enum [compiler-core/src/warning.rs:191-252]().

| Category | Variant | Description |
| :--- | :--- | :--- |
| **Type** | `Warning::Type` | Wraps type-specific warnings like unused variables or `todo` [compiler-core/src/warning.rs:162-166](). |
| **Syntax** | `Warning::DeprecatedSyntax` | Covers old syntax like `[a..rest]` without commas [compiler-core/src/warning.rs:172-176](). |
| **Documentation** | `Warning::DetachedDocComment` | Doc comments not attached to a definition [compiler-core/src/warning.rs:183-187](). |
| **Module** | `Warning::EmptyModule` | Emitted when a module contains no definitions [compiler-core/src/warning.rs:178-181](). |

**Sources:** [compiler-core/src/warning.rs:161-252]()

---

## Error Recovery and Diagnostics in Type Checking

The `ExprTyper` and `PatternTyper` are the primary generators of diagnostics during compilation.

### ExprTyper Diagnostics
The `ExprTyper` [compiler-core/src/type_.rs:21-21]() emits diagnostics for:
*   **Arity Mismatches**: Calling a function with the wrong number of arguments [compiler-core/src/type_/error.rs:232-238]().
*   **Unknown Variables**: Referencing a name not in the current `Environment` [compiler-core/src/type_/error.rs:164-175]().
*   **Unknown Records Fields**: Accessing a field that does not exist on a type [compiler-core/src/type_/error.rs:223-230]().

### PatternTyper Diagnostics
The `PatternTyper` [compiler-core/src/type_/pattern.rs:26-56]() handles:
*   **Duplicate Variables**: Using the same name twice in a single pattern [compiler-core/src/type_/pattern.rs:135-141]().
*   **Extra Variables**: Variables in alternative patterns (`|`) that aren't in the main pattern [compiler-core/src/type_/pattern.rs:187-191]().

**Sources:** [compiler-core/src/type_/expression.rs:1-30](), [compiler-core/src/type_/pattern.rs:26-194](), [compiler-core/src/type_/error.rs:145-300]()

---

# Page: Code Formatting

# Code Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/exhaustiveness.rs](compiler-core/src/exhaustiveness.rs)
- [compiler-core/src/exhaustiveness/missing_patterns.rs](compiler-core/src/exhaustiveness/missing_patterns.rs)
- [compiler-core/src/exhaustiveness/printer.rs](compiler-core/src/exhaustiveness/printer.rs)
- [compiler-core/src/javascript/decision.rs](compiler-core/src/javascript/decision.rs)
- [compiler-core/src/javascript/import.rs](compiler-core/src/javascript/import.rs)
- [compiler-core/src/javascript/tests/case.rs](compiler-core/src/javascript/tests/case.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap)
- [compiler-core/src/type_/printer.rs](compiler-core/src/type_/printer.rs)
- [compiler-core/src/type_/tests/exhaustiveness.rs](compiler-core/src/type_/tests/exhaustiveness.rs)
- [format/src/lib.rs](format/src/lib.rs)
- [format/src/tests.rs](format/src/tests.rs)
- [format/src/tests/asignments.rs](format/src/tests/asignments.rs)
- [format/src/tests/binary_operators.rs](format/src/tests/binary_operators.rs)
- [format/src/tests/bit_array.rs](format/src/tests/bit_array.rs)
- [format/src/tests/guards.rs](format/src/tests/guards.rs)
- [format/src/tests/imports.rs](format/src/tests/imports.rs)
- [format/src/tests/lists.rs](format/src/tests/lists.rs)
- [format/src/tests/tuple.rs](format/src/tests/tuple.rs)
- [pretty-arena/src/lib.rs](pretty-arena/src/lib.rs)
- [test/language/test/language/directly_matching_case_subject_test.gleam](test/language/test/language/directly_matching_case_subject_test.gleam)

</details>



This page documents the Gleam code formatting system, which automatically formats Gleam source code according to a standard style. The formatter parses source code, preserves comments and specific whitespace information, and regenerates properly formatted code using a pretty-printing algorithm.

For information about parsing source code before formatting, see [Compilation Pipeline](2.1). For error handling during formatting, see [Error Handling and Diagnostics](2.5).

## Overview

The Gleam formatter is implemented as a single-pass system that:
1. Parses source code into an AST using the same parser as the compiler [format/src/lib.rs:28-34]().
2. Extracts comment and whitespace metadata during parsing [format/src/lib.rs:35]().
3. Traverses the AST and generates a `Document` tree representation [format/src/lib.rs:38-39]().
4. Pretty-prints the `Document` tree to produce formatted output [format/src/lib.rs:40-42]().

The formatter is invoked through the `pretty` function in [format/src/lib.rs:28-42](), which serves as the public API. The system uses a "Strictly Pretty" algorithm for line-breaking decisions with a default width of 80 characters [format/src/lib.rs:40]().

Sources: [format/src/lib.rs:28-42](), [pretty-arena/src/lib.rs:4-11]()

## Formatting Pipeline

Title: Formatting Pipeline Architecture
```mermaid
flowchart TD
    Input["Source Code\n(EcoString)"]
    Parse["parse_module()\ncompiler-core/src/parse.rs"]
    Extract["Intermediate::from_extra()\nExtract Comments & Whitespace"]
    Format["Formatter::module()\nTraverse AST"]
    Pretty["Document::pretty_print()\nGenerate Output"]
    Output["Formatted Code\n(String)"]
    
    Input --> Parse
    Parse --> Extract
    Parse --> AST["UntypedModule"]
    Parse --> Extra["ModuleExtra\n(comments, empty_lines, new_lines)"]
    Extra --> Extract
    Extract --> Intermediate["Intermediate<'a>"]
    AST --> Format
    Intermediate --> Format
    Format --> DocTree["Document Tree"]
    DocTree --> Pretty
    Pretty --> Output
    
    subgraph "Parsing Phase"
        Parse
        AST
        Extra
    end
    
    subgraph "Formatting Phase"
        Extract
        Format
        DocTree
    end
```

The pipeline processes Gleam source code through distinct phases. The parsing phase produces both the AST and a `ModuleExtra` struct containing metadata about comments and whitespace [format/src/lib.rs:29-35](). The formatting phase consumes these to produce a `Document` tree, which is then rendered to a string.

Sources: [format/src/lib.rs:28-42](), [format/src/lib.rs:53-76]()

## Formatter Structure

The `Formatter` struct maintains state during the formatting traversal [format/src/lib.rs:106-113]():

| Field | Type | Purpose |
|-------|------|---------|
| `comments` | `&'a [Comment<'a>]` | Regular `//` comments to be placed [format/src/lib.rs:107]() |
| `doc_comments` | `&'a [Comment<'a>]` | Documentation `///` comments [format/src/lib.rs:108]() |
| `module_comments` | `&'a [Comment<'a>]` | Module-level `////` comments [format/src/lib.rs:109]() |
| `empty_lines` | `&'a [u32]` | Byte positions of empty lines [format/src/lib.rs:110]() |
| `new_lines` | `&'a [u32]` | Byte positions of newlines [format/src/lib.rs:111]() |
| `trailing_commas` | `&'a [u32]` | Byte positions where trailing commas existed [format/src/lib.rs:112]() |

The `Formatter` provides methods for each major AST node type, such as `module`, `targeted_definition`, and `type_ast`. Each method consumes relevant comments and whitespace metadata while generating `Document` nodes.

Sources: [format/src/lib.rs:106-125](), [format/src/lib.rs:205-212]()

## Comment Preservation System

Title: Comment Preservation Architecture
```mermaid
flowchart LR
    subgraph "Comment Types"
        Regular["Regular Comments\n// comment"]
        Doc["Doc Comments\n/// comment"]
        Module["Module Comments\n//// comment"]
    end
    
    subgraph "Storage in Intermediate"
        CommentsVec["comments: Vec<Comment>"]
        DocVec["doc_comments: Vec<Comment>"]
        ModVec["module_comments: Vec<Comment>"]
    end
    
    subgraph "Placement Strategy"
        Pop["pop_comments(limit)\nGet comments before position"]
        PopDoc["pop_doc_comments(limit)\nGet doc comments"]
        Print["printed_documented_comments()\nConvert to Document"]
    end
    
    Regular --> CommentsVec
    Doc --> DocVec
    Module --> ModVec
    
    CommentsVec --> Pop
    DocVec --> PopDoc
    Pop --> Print
    PopDoc --> Print
    
    Print --> Output["Attached to\nDocument Tree"]
```

Comments are extracted during parsing and stored in `Intermediate` vectors by their byte position [format/src/lib.rs:53-76](). The formatter consumes comments in order as it traverses the AST, associating them with the appropriate AST nodes using byte-index limits.

Key methods for comment handling:

- **`pop_comments_with_position(limit: u32)`**: Removes and returns all comments before the given byte position, retaining empty lines [format/src/lib.rs:159-168]().
- **`pop_doc_comments(limit: u32)`**: Similar to `pop_comments`, but for documentation comments [format/src/lib.rs:179-185]().
- **`any_comment_between(start, end)`**: Checks if any comment exists within a specific span using binary search [format/src/lib.rs:138-150]().

Sources: [format/src/lib.rs:127-185](), [format/src/lib.rs:53-76]()

## Document Tree Representation

The formatter generates a `Document` tree using the `pretty-arena` crate. The tree consists of several primitives representing text, line breaks, and grouping.

The `Document` tree is built using helper methods and macros:
- **`docvec![...]`**: Macro to create a sequence of documents [pretty-arena/src/lib.rs:54-72]().
- **`arena.break_(if_broken, if_not)`**: Creates a flexible break point [pretty-arena/src/lib.rs:239-246]().
- **`arena.join(docs, separator)`**: Joins multiple documents with a separator [pretty-arena/src/lib.rs:288-298]().
- **`doc.group(arena)`**: Groups documents for atomic line-break decisions [pretty-arena/src/lib.rs:185-192]().
- **`doc.nest(arena, indent)`**: Increases the indentation level for broken lines [pretty-arena/src/lib.rs:201-207]().

Sources: [pretty-arena/src/lib.rs:84-212](), [pretty-arena/src/lib.rs:239-298]()

## Module-Level Formatting

Title: Module Formatting Flow
```mermaid
flowchart TD
    Module["Formatter::module()"]
    Imports["Sort and Group Imports"]
    Defs["Format Definitions"]
    Comments["Place Freestanding Comments"]
    
    Module --> ImportGroups["Group consecutive imports"]
    ImportGroups --> SortGroups["Sort each group alphabetically"]
    
    Module --> Defs
    Defs --> Target["targeted_definition()\nHandle @target attributes"]
    
    Module --> Comments
    Comments --> FreeComments["pop_comments(u32::MAX)\nRemaining comments at end"]
    Comments --> DocComments["doc_comments\nUnattached /// comments"]
    Comments --> ModComments["module_comments\n//// at top of module"]
    
    subgraph "Import Sorting"
        ImportGroups
        SortGroups
    end
    
    subgraph "Definition Handling"
        Target
    end
```

The `module` method coordinates formatting of all top-level definitions. Imports are grouped and sorted, and definitions are formatted while preserving target-specific attributes and documentation.

### Import Grouping and Sorting
The formatter groups imports that are not separated by empty lines or comments. Each group is sorted alphabetically [format/src/tests/imports.rs:37-48]().
- **`pop_empty_lines(limit)`**: Used to detect boundaries between import groups [format/src/lib.rs:189-203]().
- Groups are separated by a double newline to distinguish them visually [format/src/tests/imports.rs:51-76]().

Sources: [format/src/lib.rs:189-203](), [format/src/tests/imports.rs:37-76]()

## Decision Tree and Case Formatting

While the general formatter handles source layout, specific sub-systems like the JavaScript generator use similar `pretty-arena` logic to format complex structures like `case` expressions into decision trees.

Title: Case Statement Document Generation
```mermaid
flowchart LR
    Case["case() function\ncompiler-core/src/javascript/decision.rs"]
    CompCase["CompiledCase"]
    Arena["DocumentArena"]
    
    Case --> Assign["assign_case_subjects()"]
    Case --> Decision["CasePrinter::decision()"]
    
    Decision --> IfDoc["CaseBody::If"]
    Decision --> IfElseDoc["CaseBody::IfElse"]
    
    IfDoc --> FinalDoc["Document Tree"]
    IfElseDoc --> FinalDoc
```

The `CasePrinter` translates a `CompiledCase` into a `CaseBody` enum, which is then converted into a `Document` tree for the target language [compiler-core/src/javascript/decision.rs:30-44](). This includes handling `if`, `else if`, and `else` chains while maintaining proper indentation [compiler-core/src/javascript/decision.rs:100-128]().

Sources: [compiler-core/src/javascript/decision.rs:30-128]()

## Implementation Details

### Indentation and Layout
The formatter uses a constant `INDENT` of 2 spaces [format/src/lib.rs:26](). The layout engine decides whether to "break" a group based on a line width limit (typically 80) [format/src/lib.rs:40]().

### Metadata Preservation
The `Intermediate` struct acts as a bridge between the parser's raw output (`ModuleExtra`) and the `Formatter` [format/src/lib.rs:44-51](). It converts raw `SrcSpan` locations into `Comment` objects containing the actual source text [format/src/lib.rs:54-75]().

Sources: [format/src/lib.rs:26-75](), [format/src/lib.rs:106-113]()

## Formatting Entry Points

| Function | File | Purpose |
|----------|------|---------|
| `pretty()` | [format/src/lib.rs:28-42]() | Main entry point - parses and formats a module string |
| `Formatter::with_comments()` | [format/src/lib.rs:116-125]() | Initializes a formatter with extracted metadata |
| `Intermediate::from_extra()` | [format/src/lib.rs:54-75]() | Prepares metadata from parser output |
| `Document::pretty_print()` | [pretty-arena/src/lib.rs:214-221]() | Renders the Document tree to a writer with a column limit |

Sources: [format/src/lib.rs:28-125](), [pretty-arena/src/lib.rs:214-221]()

---

# Page: Code Fixes and Transformations

# Code Fixes and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/fix.rs](compiler-cli/src/fix.rs)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__constant_list_prepending_in_guard_requires_v1_16_warning.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__constant_list_prepending_in_guard_requires_v1_16_warning.snap)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__constant_list_prepending_requires_v1_16_warning.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__constant_list_prepending_requires_v1_16_warning.snap)
- [compiler-core/src/type_/tests/version_inference.rs](compiler-core/src/type_/tests/version_inference.rs)

</details>



This document describes the automated code fixing and transformation system in the Gleam compiler. This system enables the compiler to automatically repair or upgrade code based on compiler warnings and language evolution. The primary implementation is the `gleam fix` command, which currently focuses on updating minimum required Gleam versions when newer language features are used.

For information about the general formatting system, see [Code Formatting (2.6)](). For information about the CLI commands, see [CLI Commands (5)]().

## Purpose and Scope

The code fix system provides a framework for automated code transformations that:

- Parse source code into the AST.
- Apply transformations based on compiler analysis.
- Reformat the code while preserving comments and structure.
- Update project configuration files based on compilation warnings.

The system is designed to be extensible, allowing future additions of automated refactorings and code modernizations.

## Architecture Overview

The fix system is split across two crates:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `parse_fix_and_format` | `compiler-core/src/fix.rs` | Core transformation pipeline |
| `run` | `compiler-cli/src/fix.rs` | CLI command implementation and orchestration |
| `fix_minimum_required_version` | `compiler-cli/src/fix.rs` | Specific fix for version requirements |

The following diagram bridges the Natural Language concepts to the Code Entity Space by mapping system responsibilities to specific functions and types.

Title: Code Fix System Architecture
```mermaid
graph TB
    subgraph "compiler-cli [crate]"
        FixCmd["run [fn]"]
        BuildWithWarnings["build::main_with_warnings [fn]"]
        WarningCollector["VectorWarningEmitterIO [struct]"]
        VersionFixer["fix_minimum_required_version [fn]"]
        TomlUpdater["toml_edit::DocumentMut [struct]"]
    end
    
    subgraph "compiler-core [crate]"
        ParseFixFormat["parse_fix_and_format [fn]"]
        Parser["parse_module [fn]"]
        IntermediateComments["Intermediate::from_extra [fn]"]
        Formatter["Formatter::with_comments [fn]"]
    end
    
    subgraph "File_System"
        GleamSrc[".gleam source files"]
        GleamToml["gleam.toml"]
    end
    
    FixCmd --> WarningCollector
    FixCmd --> BuildWithWarnings
    BuildWithWarnings --> WarningCollector
    WarningCollector --> VersionFixer
    
    VersionFixer --> GleamToml
    
    ParseFixFormat --> Parser
    ParseFixFormat --> IntermediateComments
    ParseFixFormat --> Formatter
    
    Parser --> GleamSrc
    Formatter --> GleamSrc
    
    FixCmd -.future.-> ParseFixFormat
```

Sources: [compiler-core/src/fix.rs:1-30](), [compiler-cli/src/fix.rs:1-92]()

## Parse-Fix-Format Pipeline

The core transformation pipeline is implemented in `parse_fix_and_format`, which provides a three-stage process for code transformations.

### Pipeline Stages

The pipeline transitions from raw source to a structured AST, allows for transformations, and then uses the formatter to produce the final output.

Title: Parse-Fix-Format Transformation Pipeline
```mermaid
flowchart LR
    Input["Source Code<br/>(EcoString)"]
    Parse["Parse Stage<br/>parse_module [fn]"]
    AST["UntypedModule [struct]"]
    Comments["Comment Extraction<br/>Intermediate::from_extra [fn]"]
    Fix["Fix Stage<br/>(extensibility point)"]
    Format["Format Stage<br/>Formatter::with_comments [fn]"]
    Output["Formatted Code<br/>(String)"]
    
    Input --> Parse
    Parse --> AST
    Parse --> Comments
    AST --> Fix
    Fix --> Format
    Comments --> Format
    Format --> Output
```

### Implementation Details

The `parse_fix_and_format` function signature:
`pub fn parse_fix_and_format(src: &EcoString, path: &Utf8Path) -> Result<String>`

1.  **Parse Stage**:
    *   Invokes `crate::parse::parse_module` to parse the source.
    *   Extracts the `UntypedModule` and parsing metadata (`extra`).
    *   Uses `WarningEmitter::null()` to suppress warnings during parsing.
    *   Extracts comments via `Intermediate::from_extra` for preservation.
2.  **Fix Stage**:
    *   Currently contains a commented placeholder for a future `Fixer`.
    *   Designed to operate on the `UntypedModule` AST before formatting.
3.  **Format Stage**:
    *   Creates a `Formatter` with comment preservation via the `Intermediate` data.
    *   Formats the module with a standard 80-column width.
    *   Returns the formatted source code as a `String`.

Sources: [compiler-core/src/fix.rs:9-30]()

## Automatic Version Requirement Updates

The primary implemented fix is automatic updating of the minimum required Gleam version in `gleam.toml` when the code uses features that require a newer compiler version.

### Version Inference

The compiler infers the minimum version by detecting specific language features during type checking and analysis. Examples include:
*   **v1.1.0**: `@internal` annotations [compiler-core/src/type_/tests/version_inference.rs:16-46](), nested tuple access [compiler-core/src/type_/tests/version_inference.rs:49-59]().
*   **v1.3.0**: Arithmetic operators in guards [compiler-core/src/type_/tests/version_inference.rs:73-190]().
*   **v1.4.0**: Label shorthands [compiler-core/src/type_/tests/version_inference.rs:208-264](), constant string concatenation [compiler-core/src/type_/tests/version_inference.rs:267-270]().
*   **v1.16.0**: Prepending to a constant list [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__constant_list_prepending_requires_v1_16_warning.snap:27-37]().

### Warning-Based Fix Mechanism

The system identifies required versions by inspecting compiler warnings emitted during a full project analysis.

Title: Version Requirement Fix Process
```mermaid
flowchart TD
    Build["Project Build<br/>build::main_with_warnings [fn]"]
    Warnings["Collected Warnings<br/>VectorWarningEmitterIO [struct]"]
    Filter["Filter for<br/>FeatureRequiresHigherGleamVersion [enum variant]"]
    MaxVersion["Find Maximum<br/>Required Version"]
    ReadToml["Read gleam.toml<br/>toml_edit::DocumentMut [struct]"]
    UpdateToml["Update gleam field<br/>''>= VERSION''"]
    WriteToml["Write gleam.toml"]
    
    Build --> Warnings
    Warnings --> Filter
    Filter --> MaxVersion
    MaxVersion -->|Some version| ReadToml
    MaxVersion -->|None| Done["No fix needed"]
    ReadToml --> UpdateToml
    UpdateToml --> WriteToml
```

### Implementation

The `fix_minimum_required_version` function [compiler-cli/src/fix.rs:46-72]() performs the following steps:

1.  **Warning Extraction** [compiler-cli/src/fix.rs:77-92]():
    *   Filters the collected `Vec<Warning>` for `Warning::Type` variants containing `type_::Warning::FeatureRequiresHigherGleamVersion` [compiler-cli/src/fix.rs:80-82]().
    *   Extracts the `minimum_required_version` from each warning.
    *   Computes the highest version requirement using `reduce(std::cmp::max)` [compiler-cli/src/fix.rs:90-90]().
2.  **TOML Parsing** [compiler-cli/src/fix.rs:52-60]():
    *   Reads `gleam.toml` from the project root using `paths.root_config()`.
    *   Parses it into a `toml_edit::DocumentMut` [compiler-cli/src/fix.rs:54-54]() to ensure that existing formatting and comments in the configuration file are preserved.
3.  **Version Update** [compiler-cli/src/fix.rs:62-65]():
    *   Updates the `gleam` key in the TOML document with the new version constraint string (e.g., `">= 1.16.0"`) [compiler-cli/src/fix.rs:64-64]().
4.  **File Write** [compiler-cli/src/fix.rs:67-71]():
    *   Writes the updated TOML back to disk and notifies the user via stdout [compiler-cli/src/fix.rs:68-70]().

Sources: [compiler-cli/src/fix.rs:19-92](), [compiler-core/src/type_/tests/version_inference.rs:1-344]()

## CLI Integration

The `gleam fix` command orchestrates the fix process through the `run` function in `compiler-cli/src/fix.rs`.

### Build Configuration

The fix command uses specific build options to analyze the project without generating final code for the root package [compiler-cli/src/fix.rs:24-37]():

| Option | Value | Rationale |
|--------|-------|-----------|
| `root_target_support` | `TargetSupport::Enforced` | Ensure target compatibility is checked. |
| `warnings_as_errors` | `false` | Allow warnings so they can be collected and fixed. |
| `codegen` | `Codegen::DepsOnly` | Skip root package codegen as only analysis is needed. |
| `compile` | `Compile::All` | Compile all code to ensure all warnings are triggered. |
| `mode` | `Mode::Dev` | Standard development mode. |

The `VectorWarningEmitterIO` [compiler-cli/src/fix.rs:23-23]() is a thread-safe wrapper (using `Rc`) that accumulates warnings into a vector instead of printing them to the console during the build process [compiler-cli/src/fix.rs:20-22]().

Sources: [compiler-cli/src/fix.rs:19-44]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap](compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/erlang/tests/inlining.rs](compiler-core/src/erlang/tests/inlining.rs)
- [compiler-core/src/inline.rs](compiler-core/src/inline.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/inlining.rs](compiler-core/src/javascript/tests/inlining.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)

</details>



## Purpose and Scope

This document describes the code generation phase of the Gleam compiler, which transforms a `TypedModule` into executable Erlang or JavaScript code. Code generation occurs after parsing ([Compilation Pipeline](#2.1)), type inference ([Type Inference System](#2.3)), and pattern compilation ([Pattern Matching and Exhaustiveness](#2.4)).

## Architecture Overview

The Gleam compiler supports two primary code generation targets: Erlang and JavaScript. Both backends share a common typed AST representation defined in `compiler-core/src/ast.rs` but generate target-specific code with distinct strategies and runtime semantics. A significant shared optimization is the **Function Inlining** pass, which occurs before target-specific generation to remove higher-order function overhead and enable tail-call optimization [compiler-core/src/inline.rs:4-28]().

### Code Generation Flow

```mermaid
flowchart TB
    TypedAST["TypedModule<br/>(ast.rs:2010)"]
    
    subgraph "Optimization Pass"
        Inline["inline::module()<br/>(inline.rs:148)"]
    end
    
    subgraph "Target Selection"
        TargetCheck["Target::Erlang or<br/>Target::JavaScript<br/>(build.rs:12)"]
    end
    
    subgraph "Erlang Backend"
        ErlGen["erlang::module()<br/>(erlang.rs:215)"]
        ErlGenerator["Generator struct<br/>(erlang.rs:106)"]
        ErlPatterns["PatternGenerator<br/>(erlang/pattern.rs:14)"]
        ErlOutput[".erl Source<br/>.hrl Headers<br/>.app Files"]
    end
    
    subgraph "JavaScript Backend"
        JSGen["Generator::compile()<br/>(javascript.rs:205)"]
        JSExpr["expression::Generator<br/>(javascript/expression.rs)"]
        JSDecision["decision::case()<br/>(javascript/decision.rs)"]
        JSOutput[".mjs ES Modules<br/>.d.mts Type Defs"]
    end
    
    TypedAST --> Inline
    Inline --> TargetCheck
    TargetCheck -->|Erlang| ErlGen
    TargetCheck -->|JavaScript| JSGen
    
    ErlGen --> ErlGenerator
    ErlGenerator --> ErlPatterns
    ErlPatterns --> ErlOutput
    
    JSGen --> JSExpr
    JSGen --> JSDecision
    JSExpr --> JSOutput
    JSDecision --> JSOutput
```

**Sources:** [compiler-core/src/inline.rs:148-165](), [compiler-core/src/erlang.rs:106-118](), [compiler-core/src/javascript.rs:205-210](), [compiler-core/src/erlang/pattern.rs:14-36]()

### Target-Specific Compilation Contexts

| Aspect | Erlang Backend | JavaScript Backend |
|--------|----------------|-------------------|
| Entry Point | `module()` function [erlang.rs:215]() | `Generator::compile()` method [javascript.rs:205]() |
| Output Format | `.erl` source, `.hrl` records, `.app` applications | `.mjs` ES modules, `.d.mts` TypeScript declarations |
| Pattern Matching | Native Erlang patterns | Compiled decision trees [javascript/decision.rs]() |
| Tail Call Optimization | Native BEAM support | `while(true)` loop generation [javascript/expression.rs:149]() |
| Type Annotations | `-spec` directives | `.d.mts` TypeScript files [javascript.rs:45]() |

**Sources:** [compiler-core/src/erlang.rs:215-220](), [compiler-core/src/javascript.rs:205-220](), [compiler-core/src/javascript/expression.rs:149-150]()

## Erlang Backend

The Erlang code generator produces idiomatic Erlang code that leverages BEAM VM features like native pattern matching and proper tail calls. It uses the `Generator` struct to maintain module-level state, such as whether `echo` has been used [erlang.rs:117](). For details, see [Erlang Backend](#3.1).

### Variable Name Management

Erlang does not allow shadowing, so the `FunctionGenerator` tracks `variable_names` and `taken_names` [erlang.rs:155-191](). It maps Gleam source spans to unique Erlang identifiers (e.g., `A`, `A@1`) to maintain semantic equivalence [erlang.rs:143-150]().

**Sources:** [compiler-core/src/erlang.rs:123-191]()

## JavaScript Backend

The JavaScript backend generates ES modules, handling Gleam's expression-oriented nature within JavaScript's statement-oriented framework. For details, see [JavaScript Backend](#3.2).

### Position and Ordering

The `Position` enum [javascript/expression.rs:19-37]() determines if an expression is in a `Tail` position (requiring `return`), a `Statement` position (discarded), or an `Expression` position. The `Ordering` enum [javascript/expression.rs:85-88]() determines if blocks can be "lifted" into the statement level or must remain in Immediately Invoked Function Expressions (IIFEs) to preserve left-to-right evaluation order [javascript/expression.rs:58-83]().

```mermaid
flowchart LR
    subgraph "expression.rs Entities"
        Pos["Position Enum<br/>(line 19)"]
        Ord["Ordering Enum<br/>(line 85)"]
        Scope["Scope struct<br/>(line 145)"]
    end
    
    Pos -->|Expression| Ord
    Scope -->|Tracks| UserVars["user_variables<br/>(im::HashMap)"]
```

**Sources:** [compiler-core/src/javascript/expression.rs:19-88](), [compiler-core/src/javascript/expression.rs:145-160]()

## JavaScript Runtime (Prelude)

Gleam provides a runtime for JavaScript via `prelude.mjs`, which is included as a template [javascript.rs:39](). It provides the necessary runtime semantics for BitArrays and type helpers. For details, see [JavaScript Runtime (Prelude)](#3.3).

**Sources:** [compiler-core/src/javascript.rs:39-40]()

## TypeScript Declarations

Gleam generates `.d.mts` files to enable type-safe interop. The `TypeScriptGenerator` [javascript/typescript.rs:187]() translates Gleam's `Type` variants (e.g., `Type::Var`, `Type::Named`) into TypeScript types, handling generic usage counts to determine if a type should be `any` or a named generic [javascript/typescript.rs:88-124](). For details, see [TypeScript Declarations](#3.4).

**Sources:** [compiler-core/src/javascript/typescript.rs:187-203](), [compiler-core/src/javascript/typescript.rs:88-124]()

## Function Inlining

Function inlining is a critical optimization pass implemented in `compiler-core/src/inline.rs`. It replaces function calls with the function body, which is especially useful for `use` sugar and higher-order functions like `result.map` [inline.rs:18-54](). The `Inliner` struct uses an AST folder to traverse the module and apply replacements [inline.rs:152-167]().

**Sources:** [compiler-core/src/inline.rs:4-113](), [compiler-core/src/inline.rs:148-165]()

---

# Page: Erlang Backend

# Erlang Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/erlang/tests/binops.rs](compiler-core/src/erlang/tests/binops.rs)
- [compiler-core/src/erlang/tests/external_fn.rs](compiler-core/src/erlang/tests/external_fn.rs)
- [compiler-core/src/erlang/tests/records.rs](compiler-core/src/erlang/tests/records.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised_2.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__binops__negated_binop_is_parenthesised_2.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__discarded_arg_in_external_are_passed_correctly.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__discarded_arg_in_external_are_passed_correctly.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__discarded_argument_called_value_does_not_have_the_same_name_as_discarded_one.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__discarded_argument_called_value_does_not_have_the_same_name_as_discarded_one.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__multiple_discarded_args_in_external_are_passed_correctly.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__multiple_discarded_args_in_external_are_passed_correctly.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__multiple_discarded_args_in_external_are_passed_correctly_2.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__external_fn__multiple_discarded_args_in_external_are_passed_correctly_2.snap)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__records__const_record_update_generic_respecialization.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__records__const_record_update_generic_respecialization.snap)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/externals.rs](compiler-core/src/javascript/tests/externals.rs)
- [compiler-core/src/javascript/tests/prelude.rs](compiler-core/src/javascript/tests/prelude.rs)
- [compiler-core/src/javascript/tests/records.rs](compiler-core/src/javascript/tests/records.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bools__constants_typescript.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bools__constants_typescript.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__discarded_names_in_external_are_passed_correctly.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__discarded_names_in_external_are_passed_correctly.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__pub_module_fn_typescript.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__pub_module_fn_typescript.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__same_name_external.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__same_name_external.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__tf_type_name_usage.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__externals__tf_type_name_usage.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__records__const_record_update_generic_respecialization.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__records__const_record_update_generic_respecialization.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)
- [erlang-generation/Cargo.toml](erlang-generation/Cargo.toml)
- [erlang-generation/src/lib.rs](erlang-generation/src/lib.rs)
- [erlang-term-format/Cargo.toml](erlang-term-format/Cargo.toml)
- [erlang-term-format/src/lib.rs](erlang-term-format/src/lib.rs)
- [erlang-term-format/src/tests.rs](erlang-term-format/src/tests.rs)
- [test/language/test/language/alternative_pattern.gleam](test/language/test/language/alternative_pattern.gleam)
- [test/language/test/language/anonymous_function_test.gleam](test/language/test/language/anonymous_function_test.gleam)
- [test/language/test/language/assertion_test.gleam](test/language/test/language/assertion_test.gleam)
- [test/language/test/language/bit_array_dynamic_size_test.gleam](test/language/test/language/bit_array_dynamic_size_test.gleam)
- [test/language/test/language/block_test.gleam](test/language/test/language/block_test.gleam)
- [test/language/test/language/bool_negation_test.gleam](test/language/test/language/bool_negation_test.gleam)
- [test/language/test/language/build_files_test.gleam](test/language/test/language/build_files_test.gleam)

</details>



The Erlang backend is responsible for translating Gleam's typed AST into high-performance, idiomatic Erlang source code. This process involves mapping Gleam's functional constructs to BEAM VM primitives, generating Erlang record headers (`.hrl`), creating application files (`.app`), and ensuring seamless integration with the Erlang ecosystem through the `erlang-generation` and `erlang-term-format` crates.

## Architecture Overview

The Erlang code generator utilizes the `Generator` struct to maintain state during the translation of a `TypedModule`. Unlike the JavaScript backend which uses a `pretty_arena` document-based approach directly, the Erlang backend leverages the `erlang-generation` crate and its `ErlangBuilder` trait to abstract the construction of Erlang source code.

### Code Generation Pipeline

```mermaid
graph TD
    subgraph "Core Generation"
        M["erlang::module"] --> G["Generator::new"]
        G --> MD["Generator::module_document"]
    end

    subgraph "erlang-generation Crate"
        MD --> EB["ErlangSourceBuilder"]
        EB --> AM["-module(...)"]
        EB --> AT["Attributes & Specs"]
        EB --> FN["Function Definitions"]
    end

    subgraph "Pattern Matching"
        FN --> PG["pattern::PatternGenerator"]
        PG --> PV["variables_to_add_later"]
    end

    subgraph "Output Artifacts"
        EB --> ERL[".erl Source"]
        M --> HRL[".hrl Headers"]
        M --> APP[".app Application File"]
    end

    style M stroke-width:2px
    style ERL stroke-width:2px
    style HRL stroke-width:2px
```

Sources: [compiler-core/src/erlang.rs:193-214](), [compiler-core/src/erlang.rs:216-218](), [erlang-generation/src/lib.rs:89-180]()

## Core Components

### The Generator Structs
Code generation is split between module-level state and function-level state.

*   **`Generator`**: Holds module-wide metadata, including the `TypedModule`, `LineNumbers`, and whether the `echo` feature was used. [compiler-core/src/erlang.rs:105-118]()
*   **`FunctionGenerator`**: Manages scope within a single function. It tracks `variable_names` (mapping `SrcSpan` to `EcoString`) to handle Gleam shadowing in Erlang's single-assignment environment, and `taken_names` to prevent collisions. [compiler-core/src/erlang.rs:123-191]()

### Pattern Compilation (`PatternGenerator`)
Gleam patterns are translated to Erlang patterns via `PatternGenerator`. Some Gleam patterns (like aliased string prefixes `"a" as letter <> _`) cannot be represented directly in Erlang patterns. In these cases, the generator produces a simple pattern and stores the alias in `variables_to_add_later` to be assigned at the start of the clause body. [compiler-core/src/erlang/pattern.rs:14-36](), [compiler-core/src/erlang/pattern.rs:38-65]()

### Helper Crates

| Crate | Purpose |
| :--- | :--- |
| `erlang-generation` | Provides the `ErlangBuilder` trait and `ErlangSourceBuilder` implementation for generating Erlang source code or Abstract Format. [erlang-generation/src/lib.rs:89-180]() |
| `erlang-term-format` | Implements the `TermBuilder` for encoding values into the binary Erlang Term Format (ETF) for external tool integration. [erlang-term-format/src/lib.rs:64-70]() |

## Implementation Details

### Record Headers (.hrl)
Gleam custom types with labeled fields are translated into Erlang records. These are written to `.hrl` files in the `include` directory. The backend handles escaping reserved Erlang words in record names and field names.

Sources: [compiler-core/src/codegen.rs:67-79](), [compiler-core/src/erlang/tests/records.rs:20-30]()

### External Functions
Functions marked with `@external(erlang, ...)` are handled by generating a wrapper that delegates to the specified Erlang module and function. If an external function has no Gleam body, only the delegation is generated.

Sources: [compiler-core/src/erlang/tests/external_fn.rs:8-14](), [compiler-core/src/erlang/tests/external_fn.rs:258-265]()

### Application File Generation
The `ErlangApp` struct generates the `.app` file required for OTP. It calculates the list of modules (including cached and native modules), dependencies, and the application start module.

Sources: [compiler-core/src/codegen.rs:84-104](), [compiler-core/src/codegen.rs:152-170]()

## System Data Flow

The following diagram maps the transition from Gleam source concepts to the Erlang Backend implementation entities.

```mermaid
sequenceDiagram
    participant PC as ProjectCompiler
    participant CG as codegen::Erlang
    participant EG as erlang::Generator
    participant EB as erlang_generation::ErlangBuilder

    PC->>CG: render(modules, root)
    activate CG
    loop for each Module
        CG->>EG: module(ast, line_numbers, root)
        activate EG
        EG->>EB: new(module_name)
        EG->>EG: module_document(builder)
        note right of EG: Translates TypedModule to builder calls
        EG->>EB: into_output()
        EB-->>EG: Erlang String
        EG-->>CG: Erlang String
        deactivate EG
        CG->>CG: erlang_record_headers(module)
    end
    CG-->>PC: Result::Ok
    deactivate CG
```

Sources: [compiler-core/src/codegen.rs:38-50](), [compiler-core/src/erlang.rs:193-214](), [erlang-generation/src/lib.rs:180-187]()

## BEAM VM Integration

| Gleam Concept | Erlang/BEAM Mapping | Implementation Detail |
| :--- | :--- | :--- |
| **Module Name** | Atom | Slashes replaced with `@` via `ErlangModuleName`. [erlang-generation/src/lib.rs:30-37]() |
| **Panic / Todo** | `erlang:error` | Mapped to `RuntimeErrorKind` with specific error maps. [compiler-core/src/erlang.rs:44-62]() |
| **Custom Types** | Tuples / Atoms | Tagged tuples where the first element is the snake_case constructor name. [compiler-core/src/erlang/pattern.rs:174-192]() |
| **BitArrays** | Binaries | Translated using `BitArraySegmentSpecifier` into `<<...>>` syntax. [erlang-generation/src/lib.rs:51-65]() |

Sources: [compiler-core/src/erlang.rs:33-41](), [compiler-core/src/erlang/pattern.rs:135-142]()

---

# Page: JavaScript Backend

# JavaScript Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap](compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__integration_test3.snap)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/erlang/tests/inlining.rs](compiler-core/src/erlang/tests/inlining.rs)
- [compiler-core/src/exhaustiveness.rs](compiler-core/src/exhaustiveness.rs)
- [compiler-core/src/exhaustiveness/missing_patterns.rs](compiler-core/src/exhaustiveness/missing_patterns.rs)
- [compiler-core/src/exhaustiveness/printer.rs](compiler-core/src/exhaustiveness/printer.rs)
- [compiler-core/src/inline.rs](compiler-core/src/inline.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/decision.rs](compiler-core/src/javascript/decision.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/import.rs](compiler-core/src/javascript/import.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/case.rs](compiler-core/src/javascript/tests/case.rs)
- [compiler-core/src/javascript/tests/inlining.rs](compiler-core/src/javascript/tests/inlining.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_that_have_side_effects.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__do_not_inline_parameters_used_more_than_once.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_which_calls_other_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_function_with_use_and_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_anonymous.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__inlining__inline_higher_order_function_with_capture.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)
- [compiler-core/src/type_/printer.rs](compiler-core/src/type_/printer.rs)
- [compiler-core/src/type_/tests/exhaustiveness.rs](compiler-core/src/type_/tests/exhaustiveness.rs)
- [pretty-arena/src/lib.rs](pretty-arena/src/lib.rs)
- [test/language/test/language/directly_matching_case_subject_test.gleam](test/language/test/language/directly_matching_case_subject_test.gleam)

</details>



This page documents the JavaScript code generation backend of the Gleam compiler. It explains the transformation of Gleam's typed AST into modern ECMAScript modules, including expression lifting, tail-call optimization, function inlining, and pattern matching.

## Overview

The JavaScript backend targets modern JavaScript (ES2020+) using ES modules (`.mjs`). It is designed to run in browsers, Node.js, Deno, and Bun. The generator ensures Gleam's strict evaluation order and functional semantics are preserved in JavaScript's imperative environment.

```mermaid
flowchart TD
    subgraph "compiler-core/src/javascript.rs"
        Generator["Generator::new()"]
        Compile["Generator::compile()"]
        Tracker["UsageTracker"]
    end

    subgraph "compiler-core/src/javascript/expression.rs"
        ExprGen["expression::Generator"]
        Position["Position Enum"]
    end

    subgraph "compiler-core/src/javascript/decision.rs"
        Decision["CasePrinter::decision()"]
    end

    TypedAST["TypedModule AST"] --> Generator
    Generator --> ExprGen
    ExprGen --> Decision
    ExprGen --> Tracker
    Tracker -- "Injects" --> ESM["ES Module (.mjs)"]
    Compile --> TS[".d.mts Declarations"]
```

Sources: [compiler-core/src/javascript.rs:42-46](), [compiler-core/src/javascript.rs:115-156](), [compiler-core/src/javascript/expression.rs:19-37]()

## Module Structure and Scope

The `Generator` in `compiler-core/src/javascript.rs` manages the high-level module structure. It registers all top-level definitions in a `module_scope` to handle name shadowing correctly during expression generation.

### Scope Management
The `Scope` struct in `compiler-core/src/javascript/expression.rs` tracks variables in scope during function generation. It distinguishes between user variables and compiler-synthesized variables like `$`, `_pipe`, or `_block`.

- **User Variables**: Tracked in a map with a counter to handle shadowing by generating unique JavaScript identifiers (e.g., `name`, `name$1`).
- **High Water Mark**: The `high_water` map tracks the highest suffix handed out in the current JS scope to prevent redeclaring leaked variables in subsequent `let` statements.

Sources: [compiler-core/src/javascript.rs:99-113](), [compiler-core/src/javascript/expression.rs:144-159](), [compiler-core/src/javascript/expression.rs:170-182]()

## Expression vs. Statement Handling

Gleam is an expression-oriented language, while JavaScript distinguishes between expressions and statements. The compiler uses a `Position` enum to track how an expression should be rendered based on its context.

### Position Tracking
The `Position` enum determines the code generation strategy:
- `Tail`: The last expression in a function; rendered with a `return` statement.
- `Statement`: The value is unused; rendered as a standalone statement.
- `Expression(Ordering)`: The value is needed inside another expression.
- `Assign(EcoString)`: The value must be assigned to a specific variable, typically for block lifting.

Sources: [compiler-core/src/javascript/expression.rs:19-37]()

### Block Lifting and IIFEs
Gleam blocks can appear where JavaScript expects expressions. The compiler prefers "lifting" block statements to the outer scope to avoid the overhead of Immediately Invoked Function Expressions (IIFEs).

- **Loose Ordering**: The block can be safely lifted without changing evaluation order.
- **Strict Ordering**: Indicates the block cannot be lifted because it would break Gleam's left-to-right, top-to-bottom evaluation (e.g., if previous arguments in a call have side effects).

Sources: [compiler-core/src/javascript/expression.rs:57-88](), [compiler-core/src/javascript/expression.rs:150-172]()

## Function Inlining Optimization

The compiler performs function inlining in `compiler-core/src/inline.rs` to reduce call overhead and enable further optimizations like tail recursion.

- **Criteria**: Functions are inlined if they are standard library functions in a hardcoded list or anonymous functions.
- **Higher-Order Functions**: Inlining a higher-order function (like `result.map`) and then inlining the passed anonymous function can transform complex logic into simple case expressions.
- **Variable Renaming**: To avoid name collisions during inlining, the `Inliner` renames variables using a `variable_number` suffix.

Sources: [compiler-core/src/inline.rs:4-55](), [compiler-core/src/inline.rs:60-66](), [compiler-core/src/inline.rs:195-202]()

## Pattern Matching and Decision Trees

Pattern matching is compiled into efficient decision trees in `compiler-core/src/javascript/decision.rs`.

- **Case Subjects**: Subjects are assigned to variables (often using the `$` prefix defined in `ASSIGNMENT_VAR`) before the decision tree runs.
- **Guard Handling**: If a `Decision::Guard` is at the root of a tree and not in a tail position, the compiler wraps the logic in a block to prevent variable leakage into the outer scope.
- **Optimization**: The `CaseBody` enum allows flattening `if-else` chains. If an `if` body is empty (common in `let assert`), it is inverted to `if (!condition)`.

```mermaid
flowchart TD
    subgraph "compiler-core/src/javascript/decision.rs"
        Case["case()"]
        Printer["CasePrinter"]
        Body["CaseBody Enum"]
    end

    subgraph "Decision Tree Logic"
        Tree["Decision Tree (from exhaustiveness.rs)"]
        Guard["Decision::Guard"]
        Switch["Decision::Switch"]
    end

    Case --> Printer
    Printer -- "Walks" --> Tree
    Tree --> Body
    Body -- "Inverts if empty" --> JS["Generated JS If/Else"]
```

Sources: [compiler-core/src/javascript/decision.rs:28-36](), [compiler-core/src/javascript/decision.rs:46-85](), [compiler-core/src/javascript/decision.rs:100-128](), [compiler-core/src/javascript/decision.rs:162-177]()

## TypeScript Declarations

The backend generates `.d.mts` files via the `TypeScriptGenerator` in `compiler-core/src/javascript/typescript.rs`.

- **Type Mapping**: Translates Gleam types to TypeScript equivalents (e.g., Gleam `Int` to TS `number` or `bigint`).
- **Generics**: Uses `id_to_type_var` to convert internal type IDs into base-26 names (A, B, C...).
- **Usage Heuristic**: If a generic type is used only once, it is rendered as `any`. If used more than once, it is rendered as a proper TypeScript generic.
- **Safety**: Appends an underscore to reserved TypeScript keywords (e.g., `string` becomes `string_`) using `ts_safe_type_name`.

Sources: [compiler-core/src/javascript/typescript.rs:4-11](), [compiler-core/src/javascript/typescript.rs:37-54](), [compiler-core/src/javascript/typescript.rs:88-91](), [compiler-core/src/javascript/typescript.rs:158-181]()

## Summary of Mappings

| Gleam Construct | JavaScript Representation | Implementation Detail |
| :--- | :--- | :--- |
| **Tail Recursion** | `while (true) { ... }` | [compiler-core/src/javascript/expression.rs:88-130]() |
| **Subject Var** | `$` | [compiler-core/src/javascript/decision.rs:28]() |
| **Tuple** | `[...]` (Array) | [compiler-core/src/javascript/typescript.rs:128-138]() |
| **BitArray** | `BitArray` class | [compiler-core/src/javascript/expression.rs:155-157]() |
| **Inlining** | AST substitution | [compiler-core/src/inline.rs:172-185]() |

Sources: [compiler-core/src/javascript/expression.rs:1-180](), [compiler-core/src/javascript/decision.rs:1-30](), [compiler-core/src/inline.rs:1-190]()

---

# Page: JavaScript Runtime (Prelude)

# JavaScript Runtime (Prelude)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [compiler-cli/templates/erlang-shipment-entrypoint.sh](compiler-cli/templates/erlang-shipment-entrypoint.sh)
- [compiler-core/src/erlang/tests/bit_arrays.rs](compiler-core/src/erlang/tests/bit_arrays.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap)
- [compiler-core/src/javascript/tests/bit_arrays.rs](compiler-core/src/javascript/tests/bit_arrays.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_in_a_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_in_a_pipeline.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_block.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_block.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_case_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_case_expression.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_function_call.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_function_call.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_panic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_panic.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_simple_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_simple_expression.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__module_named_inspect.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__module_named_inspect.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_in_a_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_in_a_pipeline.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_inside_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_inside_expression.snap)
- [compiler-core/src/tests.rs](compiler-core/src/tests.rs)
- [compiler-core/templates/echo.mjs](compiler-core/templates/echo.mjs)
- [compiler-core/templates/gleam@@main.erl](compiler-core/templates/gleam@@main.erl)
- [compiler-core/templates/prelude.d.mts](compiler-core/templates/prelude.d.mts)
- [compiler-core/templates/prelude.mjs](compiler-core/templates/prelude.mjs)
- [deny.toml](deny.toml)
- [pretty-arena/Cargo.toml](pretty-arena/Cargo.toml)
- [test/javascript_prelude/main.mjs](test/javascript_prelude/main.mjs)
- [test/language/test/language_test.gleam](test/language/test/language_test.gleam)

</details>



## Purpose and Scope

The JavaScript runtime prelude (`prelude.mjs`) provides the foundational runtime support needed to execute compiled Gleam code on JavaScript platforms (Node.js, Deno, Bun, browsers). It bridges the semantic gap between Gleam's type system and data model and JavaScript's runtime capabilities.

**Core Responsibilities:**
- **Data Structure Implementation**: `BitArray`, `List`, `CustomType`, `UtfCodepoint` classes that implement Gleam's fundamental types [compiler-core/templates/prelude.mjs:1-179]().
- **Type Coercion Helpers**: Functions like `isEqual`, `divideInt`, and `divideFloat` that provide Gleam-specific semantics [compiler-core/templates/prelude.mjs:425-455]().
- **Binary Data Operations**: Bit-precise operations for working with binary data at the bit level [compiler-core/templates/prelude.mjs:261-423]().
- **UTF Encoding**: String-to-bytes conversion functions (`stringBits`, `codepointBits`) for proper text encoding [compiler-core/templates/prelude.mjs:1162-1188]().
- **Debugging Support**: The `echo` function for inspecting values across different JS runtimes [compiler-core/templates/echo.mjs:1-25]().

Sources: [compiler-core/templates/prelude.mjs:1-1188](), [compiler-core/templates/echo.mjs:1-25]()

## Core Runtime Components

**Diagram: Runtime Component Organization**

```mermaid
graph TB
    subgraph "Classes"
        CustomType["CustomType<br/>withFields()"]
        List["List<br/>fromArray(), toArray()"]
        Empty["Empty extends List"]
        NonEmpty["NonEmpty extends List<br/>head, tail"]
        BitArray["BitArray<br/>rawBuffer, bitSize, bitOffset"]
        UtfCodepoint["UtfCodepoint<br/>value"]
    end
    
    subgraph "Factory Functions"
        toList["toList(elements, tail)"]
        prepend["prepend(element, tail)"]
        toBitArray["toBitArray(segments)"]
        List_fromArray["List.fromArray(array, tail)"]
    end
    
    subgraph "Type Coercion Helpers"
        isEqual["isEqual(a, b)"]
        divideInt["divideInt(a, b)"]
        divideFloat["divideFloat(a, b)"]
    end
    
    subgraph "Bit Array Operations"
        sizedInt["sizedInt(value, size, isBigEndian)"]
        sizedFloat["sizedFloat(value, size, isBigEndian)"]
        bitArraySlice["bitArraySlice(bitArray, start, end)"]
        bitArraySliceToInt["bitArraySliceToInt(bitArray, start, end, ...)"]
        bitArraySliceToFloat["bitArraySliceToFloat(bitArray, start, end, ...)"]
    end
    
    subgraph "Inspection"
        echo["echo(value, message, file, line)"]
        EchoInspector["Echo$Inspector"]
    end
    
    List --> Empty
    List --> NonEmpty
    NonEmpty --> NonEmpty
    NonEmpty --> Empty
    
    List_fromArray --> NonEmpty
    toList --> List_fromArray
    prepend --> NonEmpty
    toBitArray --> BitArray
    
    sizedInt --> BitArray
    sizedFloat --> BitArray
    bitArraySlice --> BitArray
    
    echo --> EchoInspector
```

Sources: [compiler-core/templates/prelude.mjs:1-423](), [compiler-core/templates/echo.mjs:1-103]()

## CustomType Class

The `CustomType` class serves as the base class for all Gleam custom types (records) compiled to JavaScript. It provides record update functionality through the `withFields` method.

**Implementation:** [compiler-core/templates/prelude.mjs:1-8]()

**Key Method:**
- `withFields(fields)`: Creates a new instance with specified fields updated, preserving the constructor and other fields by mapping over existing property keys [compiler-core/templates/prelude.mjs:2-7]().

Sources: [compiler-core/templates/prelude.mjs:1-8]()

## List Implementation

The `List` class hierarchy implements Gleam's immutable, singly-linked lists. It uses a discriminated union pattern with `Empty` and `NonEmpty` subclasses.

```mermaid
graph TB
    List["List (abstract base)<br/>Symbol.iterator<br/>toArray()<br/>atLeastLength()<br/>hasLength()<br/>countLength()"]
    Empty["Empty<br/>represents []"]
    NonEmpty["NonEmpty<br/>head: T<br/>tail: List&lt;T&gt;"]
    ListIterator["ListIterator<br/>Implements iterator protocol"]
    
    List --> Empty
    List --> NonEmpty
    NonEmpty --> NonEmpty
    NonEmpty --> Empty
    List -.iterates via.-> ListIterator
    
    fromArray["List.fromArray(array, tail)<br/>Builds list from array"]
    prepend["prepend(element, tail)<br/>Cons operation"]
    toList["toList(elements, tail)<br/>Factory function"]
    
    fromArray --> NonEmpty
    prepend --> NonEmpty
    toList --> fromArray
```

Sources: [compiler-core/templates/prelude.mjs:10-92]()

### List Class Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| `fromArray(array, tail)` | Constructs list from array, optionally with tail. Iterates backwards to build the linked structure. | [compiler-core/templates/prelude.mjs:11-13]() |
| `[Symbol.iterator]()` | Returns a `ListIterator` for compatibility with `for...of` loops and spreading. | [compiler-core/templates/prelude.mjs:15-17]() |
| `toArray()` | Converts list to JavaScript array using the spread operator. | [compiler-core/templates/prelude.mjs:19-21]() |
| `atLeastLength(desired)` | Checks if list has at least N elements without counting the whole list. | [compiler-core/templates/prelude.mjs:23-27]() |
| `hasLength(desired)` | Checks if list has exactly N elements by traversing to the expected end. | [compiler-core/templates/prelude.mjs:29-33]() |
| `countLength()` | Counts total list length by iterating until `Empty`. | [compiler-core/templates/prelude.mjs:35-43]() |

Sources: [compiler-core/templates/prelude.mjs:10-43]()

### ListIterator

The `ListIterator` class implements the JavaScript iterator protocol for traversing lists:
- [compiler-core/templates/prelude.mjs:58-74]()
- Uses a private field `#current` to track the current node [compiler-core/templates/prelude.mjs:59]().
- Returns `{ value, done: false }` for `NonEmpty` nodes and `{ done: true }` for `Empty` [compiler-core/templates/prelude.mjs:66-72]().

## BitArray Class

The `BitArray` class represents binary data with bit-level precision, analogous to Erlang's binaries. It supports unaligned bit arrays (non-byte-aligned data).

### BitArray Structure

```mermaid
graph LR
    BitArray["BitArray"]
    
    subgraph "Properties"
        bitSize["bitSize: number<br/>Total bits"]
        byteSize["byteSize: number<br/>Ceil(bitSize/8)"]
        bitOffset["bitOffset: number<br/>0-7: unused high bits in first byte"]
        rawBuffer["rawBuffer: Uint8Array<br/>Underlying byte storage"]
    end
    
    BitArray --> bitSize
    BitArray --> byteSize
    BitArray --> bitOffset
    BitArray --> rawBuffer
    
    subgraph "Key Methods"
        constructor["constructor(buffer, bitSize?, bitOffset?)"]
        byteAt["byteAt(index)"]
        equals["equals(other)"]
    end
    
    BitArray --> constructor
    BitArray --> byteAt
    BitArray --> equals
```

Sources: [compiler-core/templates/prelude.mjs:97-260]()

### BitArray Constructor

The constructor validates and initializes bit array instances:
- [compiler-core/templates/prelude.mjs:151-180]()
- **Validation:**
  - Buffer must be a `Uint8Array` [compiler-core/templates/prelude.mjs:152-156]().
  - `bitSize` must be non-negative [compiler-core/templates/prelude.mjs:163-165]().
  - `bitOffset` must be in the range 0-7 [compiler-core/templates/prelude.mjs:168-172]().
  - Buffer length must exactly match the required bytes for the given size and offset [compiler-core/templates/prelude.mjs:175-177]().

### Equality Semantics

The `equals` method handles both aligned and unaligned bit arrays efficiently:
- **Fast Path**: If both bit offsets are zero, it performs a byte-aligned equality check [compiler-core/templates/prelude.mjs:209-227]().
- **General Path**: Compares whole bytes by normalizing bit offsets using `bitArrayByteAt` [compiler-core/templates/prelude.mjs:229-257]().
- **Trailing Bits**: Both paths explicitly mask or shift out unused low bits in the final byte [compiler-core/templates/prelude.mjs:220-225](), [compiler-core/templates/prelude.mjs:253-255]().

Sources: [compiler-core/templates/prelude.mjs:200-260]()

## Debugging and Inspection (Echo)

Gleam provides an `echo` keyword that utilizes the runtime `echo` function for printing values with source metadata.

### echo Function

The `echo` function detects the environment (Node.js, Deno, or Browser) to output to the appropriate stream (usually `stderr`).

- [compiler-core/templates/echo.mjs:1-25]()
- **Node.js**: Writes to `globalThis.process.stderr.write` [compiler-core/templates/echo.mjs:9-12]().
- **Deno**: Writes to `globalThis.Deno.stderr.writeSync` [compiler-core/templates/echo.mjs:13-16]().
- **Browser**: Falls back to `globalThis.console.log` [compiler-core/templates/echo.mjs:17-22]().

### Echo$Inspector Class

This class handles the stringification of Gleam values into their Gleam-syntax representation.

- **Circular Reference Protection**: Uses a `Set` to track visited objects [compiler-core/templates/echo.mjs:28](), [compiler-core/templates/echo.mjs:83-85]().
- **Gleam Type Formatting**:
  - `List`: Formats as `[]` or attempts to format as a `charlist` if all elements are printable ASCII [compiler-core/templates/echo.mjs:147-183]().
  - `CustomType`: Formats as `ConstructorName(label: value, ...)` [compiler-core/templates/echo.mjs:135-145]().
  - `BitArray`: Formats as `<<...>>` [compiler-core/templates/echo.mjs:227-233]().
  - `Dict`: Detects standard library `Dict` and formats as `dict.from_list([...])` [compiler-core/templates/echo.mjs:117-133]().

Sources: [compiler-core/templates/echo.mjs:27-233]()

## Integration and Testing

The prelude is tested using a dedicated test runner that verifies Gleam semantics across JS environments.

### Prelude Test Suite
The tests in `test/javascript_prelude/main.mjs` verify:
- **Equality**: Correct structural equality for all Gleam types [test/javascript_prelude/main.mjs:97-156]().
- **BitArray Construction**: Validates that `toBitArray` correctly packs integers, floats, and strings into the underlying `Uint8Array` [test/javascript_prelude/main.mjs:199-288]().
- **BitArray Validation**: Ensures the constructor throws on invalid bit sizes or offsets [test/javascript_prelude/main.mjs:158-197]().

### Build Integration
The prelude is essential for generating code. For example, when using `echo` in a block or pipeline, the compiler emits calls to the `echo` function defined in the prelude templates:
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_case_expression.snap:27-32]()
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_simple_expression.snap:1-20]()

Sources: [test/javascript_prelude/main.mjs:1-288](), [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_case_expression.snap:14-32]()

---

# Page: TypeScript Declarations

# TypeScript Declarations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/assignments.rs](compiler-core/src/javascript/tests/assignments.rs)
- [compiler-core/src/javascript/tests/custom_types.rs](compiler-core/src/javascript/tests/custom_types.rs)
- [compiler-core/src/javascript/tests/functions.rs](compiler-core/src/javascript/tests/functions.rs)
- [compiler-core/src/javascript/tests/modules.rs](compiler-core/src/javascript/tests/modules.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__assignments__keyword_assignment.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__assignments__keyword_assignment.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__assignments__let_assert_string_prefix.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__assignments__let_assert_string_prefix.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__custom_types__variant_defined_in_another_module_aliased_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__custom_types__variant_defined_in_another_module_aliased_expression.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__custom_types__zero_arity_type_with_import_alias.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__custom_types__zero_arity_type_with_import_alias.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__custom_types__zero_arity_type_with_import_alias_and_same_named_local_type.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__custom_types__zero_arity_type_with_import_alias_and_same_named_local_type.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__functions__pipe_shadow_import.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__functions__pipe_shadow_import.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__unused_imported_module_warnings_test.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__unused_imported_module_warnings_test.snap)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__unused_imported_module_with_alias_warnings_test.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__unused_imported_module_with_alias_warnings_test.snap)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__unused_module_wuth_alias_warning_test.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__unused_module_wuth_alias_warning_test.snap)
- [test/typescript_declarations/.gitignore](test/typescript_declarations/.gitignore)
- [test/typescript_declarations/Makefile](test/typescript_declarations/Makefile)
- [test/typescript_declarations/README.md](test/typescript_declarations/README.md)
- [test/typescript_declarations/gleam.toml](test/typescript_declarations/gleam.toml)
- [test/typescript_declarations/main.ts](test/typescript_declarations/main.ts)
- [test/typescript_declarations/manifest.toml](test/typescript_declarations/manifest.toml)
- [test/typescript_declarations/src/typescript_declarations.gleam](test/typescript_declarations/src/typescript_declarations.gleam)

</details>



## Purpose and Scope

Gleam generates TypeScript declaration files (`.d.mts`) alongside JavaScript output to provide type safety for TypeScript projects consuming Gleam code. These declarations map Gleam's static types to their corresponding JavaScript runtime representations, including Custom Types, Lists, and Results.

The generation logic is integrated into the JavaScript backend, specifically within the `Generator` struct [compiler-core/src/javascript.rs:100-113](), which can be configured for either standard JavaScript or TypeScript declaration output via the `JavaScriptCodegenTarget` enum [compiler-core/src/javascript.rs:42-46]().

## Overview

The declaration generation process transforms a `TypedModule` into a set of TypeScript `export` statements. Unlike JavaScript code generation, which must handle expression-level logic, TypeScript generation primarily focuses on module-level statements (functions, types, constants) to define the public API [compiler-core/src/javascript/typescript.rs:4-11]().

The `TypeScriptGenerator` class manages this transformation, tracking imports and mapping Gleam types to TypeScript syntax [compiler-core/src/javascript/typescript.rs:186-203]().

```mermaid
graph TD
    TypedAST["TypedModule<br/>(compiler-core/src/ast.rs)"]
    
    subgraph "Type Mapping Engine"
        Generator["Generator::compile()<br/>(compiler-core/src/javascript.rs)"]
        TSGen["TypeScriptGenerator::compile()<br/>(compiler-core/src/javascript/typescript.rs)"]
    end
    
    subgraph "Declaration Components"
        PreludeRef["Prelude References<br/>gleam.d.mts"]
        ClassDefs["Class Definitions<br/>(Variants)"]
        TypeAliases["Type Aliases<br/>(Unions)"]
        ValueExports["Value Exports<br/>(Functions/Constants)"]
    end
    
    TypedAST --> Generator
    Generator --> TSGen
    TSGen --> PreludeRef
    TSGen --> ClassDefs
    TSGen --> TypeAliases
    TSGen --> ValueExports
    
    ClassDefs --> Output[".d.mts File"]
    TypeAliases --> Output
    ValueExports --> Output
    PreludeRef --> Output
```

**TypeScript Declaration Generation Flow**

Sources: [compiler-core/src/javascript.rs:205-217](), [compiler-core/src/javascript/typescript.rs:4-11](), [compiler-core/src/javascript/typescript.rs:205-210]()

## Type Mapping

Gleam types are mapped to TypeScript equivalents. The compiler uses the `Type` enum [compiler-core/src/javascript/typescript.rs:25-25]() to determine the correct TypeScript representation.

| Gleam Type | TypeScript Type | Implementation / Source |
| :--- | :--- | :--- |
| `Int` | `number` | [compiler-core/templates/prelude.d.mts:165-165]() |
| `Float` | `number` | [compiler-core/templates/prelude.d.mts:168-168]() |
| `String` | `string` | [compiler-core/templates/prelude.d.mts:162-162]() |
| `Bool` | `boolean` | [compiler-core/templates/prelude.d.mts:159-159]() |
| `Nil` | `undefined` | [compiler-core/templates/prelude.d.mts:156-156]() |
| `List(a)` | `_.List<a>` | [compiler-core/templates/prelude.d.mts:7-24]() |
| `Result(a, e)` | `_.Result<a, e>` | [compiler-core/templates/prelude.d.mts:89-93]() |
| `BitArray` | `_.BitArray` | [compiler-core/templates/prelude.d.mts:43-64]() |

### The Prelude Reference
Most generated files begin by importing the Gleam prelude types as an alias `_`. This provides access to core interfaces like `CustomType`, `List`, and `Result`. The `Generator` identifies the relative path to the prelude based on the module's position in the project [compiler-core/src/javascript.rs:158-179]().

```typescript
import type * as _ from "../gleam.d.mts";
```
Sources: [compiler-core/src/javascript.rs:158-179](), [compiler-core/templates/prelude.d.mts:1-170]()

## Custom Types and Variants

Gleam Custom Types are represented in TypeScript using a combination of classes and type aliases.

### Class Representation
Each variant of a Custom Type is generated as a TypeScript `class` that extends `_.CustomType` [compiler-core/templates/prelude.d.mts:2-5]().

- **Fields**: Mapped to class properties.
- **Labels**: Named fields use their Gleam labels as property names. Unnamed fields use the index as the property name (e.g., `0`, `1`).
- **Safety**: The generator ensures type names are safe for TypeScript, appending underscores to reserved keywords like `any`, `boolean`, or `number` [compiler-core/src/javascript/typescript.rs:158-181]().

### Type Aliases (Unions)
To represent the Custom Type itself (which may have multiple variants), the generator creates a type alias that is a union of all variant classes. 

```mermaid
graph BT
    VariantA["class VariantA extends _.CustomType"]
    VariantB["class VariantB extends _.CustomType"]
    TypeAlias["type MyType = VariantA | VariantB"]
    
    VariantA -.-> TypeAlias
    VariantB -.-> TypeAlias
```

**Custom Type Union Structure**

Sources: [compiler-core/src/javascript/typescript.rs:98-124](), [compiler-core/src/javascript/typescript.rs:158-181]()

## External Functions

External functions defined in Gleam using the `@external(javascript, ...)` attribute are reflected in the `.d.mts` files. The Gleam compiler ensures that the TypeScript signature matches the Gleam type definition, even when the implementation is an external JavaScript module. These are handled during the `compile` phase in the `TypeScriptGenerator` [compiler-core/src/javascript/typescript.rs:205-210]().

Sources: [compiler-core/src/javascript/typescript.rs:4-11](), [compiler-core/src/javascript.rs:205-217]()

## Generics

Gleam's parametric polymorphism is mapped directly to TypeScript generics. The compiler converts Gleam type variables into TypeScript type parameters (e.g., `A`, `B`).

### Generic Usage Optimization
A generic is rendered as an actual type variable (e.g., `A`) if it has more than one usage. If it has only one usage, it is rendered as `any` [compiler-core/src/javascript/typescript.rs:79-87](). The function `id_to_type_var` converts internal numeric IDs to base-26 A-Z names [compiler-core/src/javascript/typescript.rs:37-54]().

Sources: [compiler-core/src/javascript/typescript.rs:37-54](), [compiler-core/src/javascript/typescript.rs:79-96]()

## Implementation Details

The generation logic resides within `compiler-core/src/javascript/typescript.rs`.

### Key Data Structures in Prelude
The `prelude.d.mts` file defines the base interfaces that all generated Gleam modules rely on:

- `CustomType`: Base class for all user-defined types [compiler-core/templates/prelude.d.mts:2-5]().
- `List<T>`: Interface for the immutable linked list, including `head` and `tail` [compiler-core/templates/prelude.d.mts:7-24]().
- `Result<T, E>`: Interface for the Result type with `Ok` and `Error` variants [compiler-core/templates/prelude.d.mts:89-125]().
- `BitArray`: Interface for Gleam's bitstring type, wrapping `Uint8Array` [compiler-core/templates/prelude.d.mts:43-64]().

### Integration with Build System
The `JavaScript` codegen struct in `codegen.rs` triggers declaration emission if the `TypeScriptDeclarations` mode is set to `Emit` [compiler-core/src/codegen.rs:213-215]().

Sources: [compiler-core/src/codegen.rs:180-216](), [compiler-core/templates/prelude.d.mts:1-170]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)

</details>



## Purpose and Scope

The build system orchestrates the compilation of multi-package Gleam projects, including dependency resolution, incremental compilation, and code generation for both Erlang and JavaScript targets. This document covers the architecture from project-level orchestration down to module loading and caching.

For information about the CLI commands that invoke the build system, see [CLI Commands](#5). For details on code generation specifics, see [Code Generation](#3).

---

## Build System Architecture

The build system uses a two-tier compilation model: `ProjectCompiler` orchestrates the compilation of all packages in dependency order, while `PackageCompiler` handles the compilation of individual packages.

### Compiler Hierarchy

```mermaid
graph TB
    CLI["CLI Commands<br/>gleam build, gleam run"]
    ProjectCompiler["ProjectCompiler<br/>compiler-core/src/build/project_compiler.rs"]
    PackageCompiler["PackageCompiler<br/>compiler-core/src/build/package_compiler.rs"]
    PackageLoader["PackageLoader<br/>compiler-core/src/build/package_loader.rs"]
    ModuleLoader["ModuleLoader<br/>compiler-core/src/build/module_loader.rs"]
    
    CLI --> ProjectCompiler
    ProjectCompiler --> PackageCompiler
    PackageCompiler --> PackageLoader
    PackageLoader --> ModuleLoader
    
    ProjectCompiler --> |"toposort_deps()"| DepGraph["Dependency Graph<br/>Topological Sort"]
    PackageCompiler --> |"compile()"| Analysis["Type Analysis<br/>analyse()"]
    PackageLoader --> |"run()"| Cache["Cache Management<br/>.cache files"]
    
    Analysis --> Codegen["Code Generation<br/>Erlang/JavaScript"]
    Cache --> StaleTracker["StaleTracker<br/>Invalidation"]
```

**Sources:** [compiler-core/src/build/project_compiler.rs:105-124](), [compiler-core/src/build/package_compiler.rs:54-79](), [compiler-core/src/build/package_loader.rs:62-76](), [compiler-core/src/build/module_loader.rs:1-10]()

### ProjectCompiler Responsibilities

The `ProjectCompiler` struct manages the entire compilation process:

| Field | Type | Purpose |
|-------|------|---------|
| `config` | `PackageConfig` | Root package configuration from `gleam.toml` [compiler-core/src/build/project_compiler.rs:107]() |
| `packages` | `HashMap<String, ManifestPackage>` | All packages including dependencies [compiler-core/src/build/project_compiler.rs:108]() |
| `importable_modules` | `im::HashMap<EcoString, ModuleInterface>` | Type information from compiled modules [compiler-core/src/build/project_compiler.rs:109]() |
| `defined_modules` | `im::HashMap<EcoString, DefinedModuleOrigin>` | Mapping of module names to their source origin [compiler-core/src/build/project_compiler.rs:110]() |
| `stale_modules` | `StaleTracker` | Tracks which modules need recompilation [compiler-core/src/build/project_compiler.rs:111]() |
| `options` | `Options` | Build configuration (mode, target, codegen) [compiler-core/src/build/project_compiler.rs:117]() |

**Sources:** [compiler-core/src/build/project_compiler.rs:105-124]()

### Compilation Flow

```mermaid
sequenceDiagram
    participant PC as ProjectCompiler
    participant PackC as PackageCompiler
    participant PL as PackageLoader
    
    PC->>PC: compile()
    PC->>PC: check_gleam_version()
    
    loop For each dependency package
        PC->>PackC: new()
        PC->>PackC: compile()
        PackC->>PL: run()
        PL-->>PackC: Loaded{to_compile, cached}
        PackC->>PackC: analyse()
        PackC->>PackC: perform_codegen()
        PackC-->>PC: Compiled{modules, cached_module_names}
    end
    
    PC->>PC: compile_root_package()
```

**Sources:** [compiler-core/src/build/project_compiler.rs:202-220](), [compiler-core/src/build/package_compiler.rs:121-210]()

---

## Build Modes and Targets

### Build Modes

The system supports three compilation modes defined in the `Mode` enum:

| Mode | Development Code | Dev Dependencies | Use Case |
|------|------------------|------------------|----------|
| `Dev` | ✓ | ✓ | Local development, testing [compiler-core/src/build.rs:222]() |
| `Prod` | ✗ | ✗ | Production builds, publishing [compiler-core/src/build.rs:223]() |
| `Lsp` | ✓ | ✓ | IDE support, real-time feedback [compiler-core/src/build.rs:224]() |

**Sources:** [compiler-core/src/build.rs:221-225]()

### Build Targets

The system generates code for two primary targets:

```mermaid
graph TB
    Target["Target enum<br/>compiler-core/src/build.rs"]
    Erlang["Erlang<br/>.erl files<br/>.app files"]
    JavaScript["JavaScript<br/>.mjs files<br/>.d.mts TypeScript"]
    
    Target --> Erlang["Target::Erlang"]
    Target --> JavaScript["Target::JavaScript"]
    
    Erlang --> Rebar3["REBAR_EXECUTABLE<br/>rebar3"]
    JavaScript --> Runtimes["Runtime enum<br/>NodeJs, Deno, Bun"]
```

**Sources:** [compiler-core/src/build.rs:67-76](), [compiler-core/src/build.rs:153-160](), [compiler-core/src/build/project_compiler.rs:51-54]()

### TargetCodegenConfiguration

The `TargetCodegenConfiguration` enum specifies target-specific settings used by the `PackageCompiler`:

```rust
pub enum TargetCodegenConfiguration {
    JavaScript {
        emit_typescript_definitions: bool,
        emit_source_maps: bool,
        prelude_location: Utf8PathBuf,
    },
    Erlang {
        app_file: Option<ErlangAppCodegenConfiguration>,
    },
}
```

**Sources:** [compiler-core/src/build.rs:179-188]()

---

## Incremental Compilation

The build system implements sophisticated caching to avoid recompiling unchanged modules.

### Cache Files

For each compiled module, artifacts are generated in the `_gleam_artefacts/` directory. The `CacheFiles` struct manages these paths:

- `.cache`: Bincode serialized `ModuleInterface` containing type information [compiler-core/src/build/package_loader.rs:191]().
- `.cache_meta`: `CacheMetadata` containing mtimes and fingerprints.
- `.warnings`: Serialized cached warnings to be emitted on subsequent runs [compiler-core/src/build/package_compiler.rs:77]().

For details, see [Incremental Compilation](#4.3).

**Sources:** [compiler-core/src/build/package_loader.rs:123-130](), [compiler-core/src/build/package_compiler.rs:138-155]()

### Stale Module Tracking

The `StaleTracker` determines which cached modules must be recompiled based on several factors:

1.  **Direct Changes**: If the source file's `mtime` or `SourceFingerprint` has changed.
2.  **Dependency Changes**: If any module that the current module imports has been marked as stale [compiler-core/src/build/package_loader.rs:169-174]().
3.  **Incomplete State**: If a module was previously partially compiled [compiler-core/src/build/package_loader.rs:74]().

**Sources:** [compiler-core/src/build/package_loader.rs:162-184](), [compiler-core/src/build/project_compiler.rs:172-184]()

---

## Package Compilation Pipeline

The `PackageCompiler` executes a multi-stage pipeline:

### Stage 1: Module Loading (`PackageLoader`)
Reads source files and determines what needs compilation vs what can be loaded from cache. It performs a topological sort using `dep_tree::toposort_deps` to determine the correct processing order within a package [compiler-core/src/build/package_loader.rs:146]().

For details, see [Package Compilation](#4.4).

**Sources:** [compiler-core/src/build/package_loader.rs:114-147]()

### Stage 2: Type Analysis (`analyse`)
Type-checks all modules that were not loaded from cache. This phase transforms `UncompiledModule` (untyped AST) into `Module` (typed AST) [compiler-core/src/build/package_compiler.rs:199-210]().

**Sources:** [compiler-core/src/build/package_compiler.rs:199-210]()

### Stage 3: Code Generation (`perform_codegen`)
Produces target-specific source code.
- **Erlang**: Generates `.erl` files and the OTP `.app` file via `ErlangApp` [compiler-core/src/build/package_compiler.rs:24]().
- **JavaScript**: Generates `.mjs` files and optionally TypeScript definitions (`.d.mts`) [compiler-core/src/build/package_compiler.rs:24]().

**Sources:** [compiler-core/src/build/package_compiler.rs:139-143]()

---

## Dependency Orchestration

`ProjectCompiler` handles multi-package projects by building dependencies before the root package.

### Build Tool Integration
Gleam can compile dependencies that use other build tools:
- **Gleam**: Compiled natively via `PackageCompiler`.
- **Rebar3**: Invoked for Erlang dependencies via `REBAR_EXECUTABLE` [compiler-core/src/build/project_compiler.rs:51-54]().
- **Elixir**: Invoked for Elixir libraries via `ELIXIR_EXECUTABLE` [compiler-core/src/build/project_compiler.rs:56-59]().

For details, see [Dependency Resolution](#4.2).

**Sources:** [compiler-core/src/build/project_compiler.rs:49-60]()

### Build Concurrency and Locking
The build system uses a file-based locking mechanism (`BuildLock`) to prevent concurrent processes (like the CLI and LSP) from writing to the build directory simultaneously [compiler-cli/src/lsp.rs:55-62]().

For details, see [Build Concurrency and Locking](#4.5).

**Sources:** [compiler-cli/src/lsp.rs:55-69](), [compiler-cli/src/fs.rs:16]()

---

## Project Configuration

The build process is governed by the `gleam.toml` file, represented in code by the `PackageConfig` struct [compiler-core/src/build/project_compiler.rs:107]().

| Component | Description |
|-----------|-------------|
| **gleam.toml** | The project manifest defining name, version, and dependencies. |
| **manifest.toml** | The lock file containing resolved versions of all dependencies [compiler-cli/src/fs.rs:12](). |
| **ProjectPaths** | A utility for calculating standard directory locations (build, lib, etc) [compiler-core/src/paths.rs:21](). |

For details on configuration structure, see [Project Configuration](#4.1).

**Sources:** [compiler-core/src/build/project_compiler.rs:107](), [compiler-core/src/paths.rs:21]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/config.rs](compiler-cli/src/config.rs)
- [compiler-cli/test/hello_world/.gitignore](compiler-cli/test/hello_world/.gitignore)
- [compiler-cli/test/hello_world/manifest.toml](compiler-cli/test/hello_world/manifest.toml)
- [compiler-core/src/config.rs](compiler-core/src/config.rs)
- [compiler-core/src/docs.rs](compiler-core/src/docs.rs)
- [compiler-core/src/docs/printer.rs](compiler-core/src/docs/printer.rs)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_different_module.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_different_module.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter_colours.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter_colours.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__public_type_reexport_in_different_internal_module.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__public_type_reexport_in_different_internal_module.snap)
- [compiler-core/src/docs/tests.rs](compiler-core/src/docs/tests.rs)
- [compiler-core/templates/docs-css/index.css](compiler-core/templates/docs-css/index.css)
- [compiler-core/templates/docs-fonts/ubuntu-mono-v15-regular-box.woff2](compiler-core/templates/docs-fonts/ubuntu-mono-v15-regular-box.woff2)
- [compiler-core/templates/documentation_layout.html](compiler-core/templates/documentation_layout.html)
- [compiler-core/templates/documentation_module.html](compiler-core/templates/documentation_module.html)
- [compiler-core/templates/documentation_page.html](compiler-core/templates/documentation_page.html)
- [test/project_erlang_windows/gleam.toml](test/project_erlang_windows/gleam.toml)
- [test/project_erlang_windows/manifest.toml](test/project_erlang_windows/manifest.toml)
- [test/running_modules/.gitignore](test/running_modules/.gitignore)
- [test/running_modules/README.md](test/running_modules/README.md)
- [test/running_modules/gleam.toml](test/running_modules/gleam.toml)
- [test/running_modules/manifest.toml](test/running_modules/manifest.toml)
- [test/running_modules/run_tests.sh](test/running_modules/run_tests.sh)
- [test/running_modules/src/module.gleam](test/running_modules/src/module.gleam)
- [test/running_modules/src/module/sub_module.gleam](test/running_modules/src/module/sub_module.gleam)

</details>



## Overview

This document describes the project configuration system in Gleam, which manages package metadata, dependencies, target-specific settings, and build paths through the `gleam.toml` configuration file and the `manifest.toml` lockfile. 

The configuration system is primarily implemented in `compiler-core/src/config.rs` and provides the foundation for dependency resolution, code generation, and documentation generation.

Sources: [compiler-core/src/config.rs:1-24]()

## Configuration File Structure

### gleam.toml Format

Gleam projects are configured through a `gleam.toml` file located at the project root. This TOML file is deserialized into the `PackageConfig` struct and contains all package metadata, dependencies, and target-specific settings.

**Natural Language to Code Entity Space: Configuration Resolution**

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Root Config Reader** | `root_config` | [compiler-cli/src/config.rs:58-60]() |
| **TOML Deserializer** | `PackageConfig` | [compiler-core/src/config.rs:143-188]() |
| **Version Constraint** | `GleamVersion` | [compiler-core/src/config.rs:95-141]() |
| **License Validation** | `SpdxLicense` | [compiler-core/src/config.rs:42-93]() |
| **Config Loader** | `read` | [compiler-cli/src/config.rs:62-72]() |

Title: Configuration Data Flow
```mermaid
graph TB
    subgraph "Configuration Files"
        TOML["gleam.toml<br/>Project Configuration"]
        MANIFEST["manifest.toml<br/>Dependency Lock"]
    end
    
    subgraph "Core Structures"
        PKG["PackageConfig<br/>(config.rs:144)"]
        DEPS["dependencies<br/>HashMap&lt;EcoString, Requirement&gt;"]
        ERLANG["ErlangConfig<br/>(config.rs:181)"]
        JS["JavaScriptConfig<br/>(config.rs:183)"]
        REPO["Repository<br/>(config.rs:177)"]
    end
    
    subgraph "Validation & Reading"
        READ_CLI["config::read<br/>(compiler-cli/src/config.rs:62)"]
        READ_CORE["PackageConfig::read<br/>(compiler-core/src/config.rs:238)"]
        COMPAT["check_gleam_compatibility<br/>(config.rs:299)"]
        SPDX["SpdxLicenseVisitor<br/>(config.rs:56)"]
    end
    
    TOML --> READ_CLI
    READ_CLI --> PKG
    READ_CORE --> PKG
    PKG --> DEPS
    PKG --> ERLANG
    PKG --> JS
    PKG --> REPO
    PKG --> COMPAT
    PKG --> SPDX
    
    MANIFEST -.->|"locked versions"| DEPS
```

Sources: [compiler-core/src/config.rs:143-191](), [compiler-cli/src/config.rs:58-72](), [compiler-core/src/config.rs:238-250]()

## PackageConfig Structure

The `PackageConfig` struct is the central data structure representing a project's configuration, defined at [compiler-core/src/config.rs:143-188]().

### Core Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `name` | `EcoString` | Required | Package name (validated via `package_name::deserialize`) |
| `version` | `Version` | `0.1.0` | Package version (semantic versioning) |
| `gleam_version` | `Option<GleamVersion>` | `None` | Required Gleam compiler version range |
| `licences` | `Vec<SpdxLicense>` | `[]` | SPDX license identifiers |
| `description` | `EcoString` | `""` | Package description |
| `target` | `Target` | `Erlang` | Default compilation target |
| `dependencies` | `HashMap<EcoString, Requirement>` | `{}` | Production dependencies |
| `dev_dependencies` | `HashMap<EcoString, Requirement>` | `{}` | Development-only dependencies |
| `documentation` | `Docs` | Default | Documentation configuration |
| `repository` | `Option<Repository>` | `None` | Source repository information |
| `links` | `Vec<Link>` | `[]` | External links |
| `erlang` | `ErlangConfig` | Default | Erlang-specific configuration |
| `javascript` | `JavaScriptConfig` | Default | JavaScript-specific configuration |
| `internal_modules` | `Option<Vec<Glob>>` | `None` | Patterns for internal modules |

Sources: [compiler-core/src/config.rs:143-188]()

## Target-Specific Configuration

### ErlangConfig

The `ErlangConfig` structure configures Erlang/OTP application settings.

| Field | Type | Description |
|-------|------|-------------|
| `application_start_module` | `Option<EcoString>` | Module name for OTP application start callback |
| `application_start_argument` | `Option<EcoString>` | Argument passed to start function |
| `extra_applications` | `Vec<EcoString>` | Additional OTP applications to include in `.app` file |

Sources: [compiler-core/src/config.rs:181-181]()

### JavaScriptConfig

The `JavaScriptConfig` structure configures JavaScript target settings.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `typescript_declarations` | `bool` | `false` | Generate `.d.mts` TypeScript declaration files |
| `runtime` | `Runtime` | `NodeJs` | JavaScript runtime (`nodejs`, `deno`, or `bun`) |
| `deno` | `DenoConfig` | Default | Deno-specific permissions and flags |

Sources: [compiler-core/src/config.rs:183-183]()

## Dependencies Configuration

### Dependency Resolution

Dependencies are stored as a `HashMap<EcoString, Requirement>`. The compiler resolves which dependencies to include based on the build `Mode`.

Title: Dependency Filtering Logic
```mermaid
graph TD
    MODE_DEV["Mode::Dev / Mode::Lsp"]
    MODE_PROD["Mode::Prod"]
    
    PKG_CONFIG["PackageConfig"]
    
    PKG_CONFIG -->|"dependencies_for(mode)"| RESOLVE["dependencies_for<br/>(config.rs:217)"]
    
    MODE_DEV --> RESOLVE
    MODE_PROD --> RESOLVE
    
    RESOLVE -->|"Prod"| ONLY_PROD["dependencies"]
    RESOLVE -->|"Dev/Lsp"| ALL_DEPS["all_direct_dependencies<br/>(config.rs:226)"]
    
    ALL_DEPS -->|"Combine"| COMBINED["dependencies + dev_dependencies"]
```

The `dependencies_for` method at [compiler-core/src/config.rs:217-222]() determines the set of direct dependencies. If in `Mode::Prod`, only production dependencies are returned. In `Mode::Dev` or `Mode::Lsp`, both production and development dependencies are merged via `all_direct_dependencies` [compiler-core/src/config.rs:226-236]().

Sources: [compiler-core/src/config.rs:217-236]()

## Manifest File (manifest.toml)

The `manifest.toml` file is the project's lockfile. It contains the exact versions, build tools, and checksums of all packages in the dependency graph.

**Natural Language to Code Entity Space: Manifest Management**

| Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Manifest Structure** | `Manifest` | [compiler-cli/src/config.rs:9]() |
| **Manifest Package** | `ManifestPackage` | [compiler-cli/src/config.rs:9]() |
| **Source Type** | `ManifestPackageSource` | [compiler-cli/src/config.rs:9]() |
| **Package Resolution** | `find_package_config_for_module` | [compiler-cli/src/config.rs:21-46]() |

The `ManifestPackageSource` distinguishes between packages from Hex, Git repositories, or local paths [compiler-cli/src/config.rs:49-55]().

Sources: [compiler-cli/src/config.rs:9-55](), [test/running_modules/manifest.toml:1-15]()

## ProjectPaths System

The `ProjectPaths` struct provides centralized path management for the project. It is used to resolve locations for configuration files and package roots.

| Method | Path Returned | Description |
|--------|---------------|-------------|
| `root_config()` | `gleam.toml` | Main configuration file [compiler-cli/src/config.rs:59]() |
| `build_packages_package(name)` | `build/packages/<name>` | Location of dependency [compiler-cli/src/config.rs:53]() |
| `package_root(package, paths)` | Dynamic | Resolves root based on `ManifestPackageSource` [compiler-cli/src/config.rs:48-56]() |

Sources: [compiler-cli/src/config.rs:48-60]()

## Configuration Validation

### Gleam Version Compatibility
The `check_gleam_compatibility` method at [compiler-core/src/config.rs:299-318]() validates that the current compiler version (defined as `COMPILER_VERSION` in [compiler-core/src/version.rs]()) satisfies the requirement specified in `gleam.toml`. This check is performed during the configuration reading process [compiler-cli/src/config.rs:70]().

### SPDX License Validation
License identifiers are validated against the SPDX standard during deserialization. The `SpdxLicenseVisitor` at [compiler-core/src/config.rs:58-78]() uses `spdx::license_id` to verify that the provided string is a known identifier.

### Internal Modules
The `internal_modules` field [compiler-core/src/config.rs:187]() allows developers to specify glob patterns for modules that should be considered private. These modules are excluded from generated documentation in `generate_html` by filtering the analysed modules [compiler-core/src/docs.rs:82-85]().

Sources: [compiler-core/src/config.rs:42-78](), [compiler-core/src/config.rs:299-318](), [compiler-cli/src/config.rs:70](), [compiler-core/src/docs.rs:82-85]()

---

# Page: Dependency Resolution

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/cli.rs](compiler-cli/src/cli.rs)
- [compiler-cli/src/dependencies.rs](compiler-cli/src/dependencies.rs)
- [compiler-cli/src/dependencies/dependency_manager.rs](compiler-cli/src/dependencies/dependency_manager.rs)
- [compiler-cli/src/dependencies/tests.rs](compiler-cli/src/dependencies/tests.rs)
- [compiler-cli/src/fs/tests.rs](compiler-cli/src/fs/tests.rs)
- [compiler-cli/src/hex.rs](compiler-cli/src/hex.rs)
- [compiler-cli/src/hex/auth.rs](compiler-cli/src/hex/auth.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/build/telemetry.rs](compiler-core/src/build/telemetry.rs)
- [compiler-core/src/dependency.rs](compiler-core/src/dependency.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/docs/source_links.rs](compiler-core/src/docs/source_links.rs)
- [compiler-core/src/hex.rs](compiler-core/src/hex.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/manifest.rs](compiler-core/src/manifest.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [compiler-core/src/requirement.rs](compiler-core/src/requirement.rs)
- [compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap](compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap)
- [hexpm/src/lib.rs](hexpm/src/lib.rs)
- [hexpm/src/tests.rs](hexpm/src/tests.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [test/project_git_deps_path/test.sh](test/project_git_deps_path/test.sh)

</details>



## Purpose and Scope

This document describes Gleam's dependency resolution system, which determines which versions of packages to use in a project and downloads them from various sources. The system uses the **PubGrub algorithm** to solve version constraints across transitive dependencies and maintains a `manifest.toml` lock file for reproducible builds.

The system is primarily orchestrated by the `DependencyManager` in [compiler-cli/src/dependencies/dependency_manager.rs:1-20]().

## Package Sources

Gleam supports three types of package sources, each represented as a variant in `ManifestPackageSource` defined in [compiler-core/src/manifest.rs:212-226]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Source["ManifestPackageSource (Enum)"]
        Hex["Hex { outer_checksum: Base16Checksum }"]
        Git["Git { repo: String, commit: String, path: Option&lt;Utf8PathBuf&gt; }"]
        Local["Local { path: Utf8PathBuf }"]
    end
    
    Source --> Hex
    Source --> Git
    Source --> Local
    
    subgraph "Natural Language Space"
        Hex --> HexPM["Hex.pm Registry<br/>(Remote Tarballs)"]
        Git --> GitRepo["Git Repository<br/>(SSH/HTTPS Clone)"]
        Local --> FileSystem["Local File System<br/>(Path Dependencies)"]
    end
```

Sources: [compiler-core/src/manifest.rs:212-226]()

### Hex Packages
Hex packages are downloaded from the Hex.pm package registry. They are identified by an `outer_checksum` (`Base16Checksum`) that ensures integrity [compiler-core/src/manifest.rs:94-98]().
- **Cache**: Tarballs are stored in the global cache [compiler-core/src/paths.rs:146-148]().
- **Extraction**: Packages are extracted to the project's build directory at `build/packages/{package_name}` [compiler-core/src/paths.rs:70-72]().
- **Implementation**: Managed by `hex::Downloader` which coordinates `FileSystemReader`, `FileSystemWriter`, and `HttpClient` [compiler-core/src/hex.rs:191-212]().

### Git Packages
Git packages are cloned from remote repositories.
- **Resolution**: References (tags, branches) are resolved to full SHA commits during the resolution process.
- **Storage**: Cloned into the project's package directory as specified in `ManifestPackageSource::Git` [compiler-core/src/manifest.rs:99-110]().

### Local Packages
Local packages reference projects on the filesystem via relative or absolute paths.
- **Path Handling**: The `ManifestPackageSource::Local` variant stores the path [compiler-core/src/manifest.rs:111-116]().
- **Validation**: The system ensures these packages contain a valid `gleam.toml` and are treated as "provided" during version resolution to satisfy constraints without hitting remote registries [compiler-core/src/dependency.rs:22-25]().

Sources: [compiler-core/src/manifest.rs:94-116](), [compiler-core/src/paths.rs:70-82](), [compiler-core/src/hex.rs:191-212]()

## Version Resolution Algorithm

Gleam uses the **PubGrub algorithm** (via the `pubgrub` crate) for dependency resolution.

### The Resolution Loop
The core resolution logic resides in `dependency::resolve_versions` [compiler-core/src/dependency.rs:20-67]().

```mermaid
graph LR
    subgraph "Code Entities"
        RV["resolve_versions()"]
        DP["DependencyProvider"]
        PR["pubgrub::resolve()"]
        PF["PackageFetcher (Trait)"]
    end

    RV --> PR
    PR --> DP
    DP --> PF
    
    subgraph "Data Flow"
        Locked["locked: HashMap&lt;EcoString, Version&gt;"]
        Reqs["dependencies: Requirements"]
        Locked --> RV
        Reqs --> RV
        PR --> Result["PackageVersions (HashMap)"]
    end
```

Sources: [compiler-core/src/dependency.rs:20-67]()

### DependencyProvider
The `DependencyProvider` struct bridges the PubGrub algorithm to Gleam's package data. It implements the necessary traits to allow PubGrub to explore the version space.

**Key behaviors**:
1. **Locked Versions**: If a version is locked in `manifest.toml`, the provider ensures it is compatible with new requirements by treating the locked version as a hard requirement [compiler-core/src/dependency.rs:187-201]().
2. **Exact Versions**: The system identifies exact version requirements (e.g., `== 1.0.0` or a bare version number) to prune the search space early [compiler-core/src/dependency.rs:36-42]().
3. **Root Version**: The root project is treated as version `0.0.0` to kickstart the resolution [compiler-core/src/dependency.rs:31-31]().

Sources: [compiler-core/src/dependency.rs:31-61](), [compiler-core/src/dependency.rs:180-201](), [compiler-core/src/dependency.rs:166-178]()

## Manifest and Locking

The `manifest.toml` file ensures reproducible builds by locking every dependency to a specific version and source.

### Manifest Structure
Defined in [compiler-core/src/manifest.rs:16-24](), the `Manifest` contains:
- `requirements`: Direct dependencies and their version ranges [compiler-core/src/manifest.rs:21-21]().
- `packages`: A flat list of `ManifestPackage` objects representing the full resolved tree [compiler-core/src/manifest.rs:23-23]().

```mermaid
classDiagram
    class Manifest {
        +HashMap~EcoString, Requirement~ requirements
        +Vec~ManifestPackage~ packages
        +to_toml(root_path) String
    }
    class ManifestPackage {
        +EcoString name
        +Version version
        +Vec~EcoString~ build_tools
        +Option~EcoString~ otp_app
        +Vec~EcoString~ requirements
        +ManifestPackageSource source
    }
    Manifest "1" *-- "many" ManifestPackage
```

Sources: [compiler-core/src/manifest.rs:16-196]()

### Dependency Updates
- **`gleam update`**: Triggers a re-resolution that ignores the current `manifest.toml` to find the latest compatible versions.
- **`gleam add`**: Appends a new requirement to `gleam.toml`, then runs resolution to update `manifest.toml`. It calculates a compatible range for the new entry.
- **Outdated Checks**: The system can compare currently locked versions against the latest available on Hex using `check_for_version_updates` [compiler-core/src/dependency.rs:146-163]() and `check_for_major_version_updates` [compiler-core/src/dependency.rs:116-142]().

Sources: [compiler-core/src/dependency.rs:116-163](), [compiler-cli/src/dependencies.rs:220-227]()

## Resolution Process Flow

The process flow bridges CLI commands to the core resolution engine.

```mermaid
sequenceDiagram
    participant CLI as compiler-cli/src/dependencies.rs
    participant Core as compiler-core/src/dependency.rs
    participant Hex as Hex.pm / Registry

    CLI->>CLI: get_manifest_details(paths)
    CLI->>Core: resolve_versions(fetcher, provided, root, deps, locked)
    Note over Core: Initialize PubGrub with DependencyProvider
    Core->>Hex: get_dependencies(package)
    Hex-->>Core: List of releases and requirements
    Note over Core: PubGrub finds compatible version set
    Core-->>CLI: PackageVersions (HashMap)
    CLI->>CLI: Update Manifest and manifest.toml
```

Sources: [compiler-cli/src/dependencies.rs:98-116](), [compiler-core/src/dependency.rs:20-67]()

## Dependency Tree Visualization

Gleam provides tools to inspect the resolved dependency graph:
- **List**: `gleam deps list` prints a table of all packages and versions from the manifest [compiler-cli/src/dependencies.rs:71-74]().
- **Tree**: `gleam deps tree` renders a visual tree [compiler-cli/src/dependencies.rs:76-96]().

The tree rendering uses a recursive function `list_dependencies_tree` that handles both standard and inverted trees (showing what depends on a specific package) [compiler-cli/src/dependencies.rs:170-218]().

Sources: [compiler-cli/src/dependencies.rs:56-61](), [compiler-cli/src/dependencies.rs:170-218]()

## Integrity and Security
- **Checksums**: Hex packages include a `Base16Checksum` in the manifest to verify tarball integrity [compiler-core/src/manifest.rs:94-98]().
- **Authentication**: Actions that modify remote state (like `publish` or `retire`) require Hex credentials and API keys [compiler-core/src/hex.rs:35-43](), [compiler-core/src/hex.rs:143-151]().
- **Public Key**: Hex package signatures are verified using a hardcoded public key `HEXPM_PUBLIC_KEY` [compiler-core/src/hex.rs:20-29]().

Sources: [compiler-core/src/hex.rs:20-29](), [compiler-core/src/hex.rs:35-73](), [compiler-core/src/manifest.rs:136-142]()

---

# Page: Incremental Compilation

# Incremental Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/native_file_copier.rs](compiler-core/src/build/native_file_copier.rs)
- [compiler-core/src/build/native_file_copier/tests.rs](compiler-core/src/build/native_file_copier/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)

</details>



## Purpose and Scope

The incremental compilation system avoids recompiling unchanged modules by tracking source changes and dependency relationships. The `PackageLoader` reads source files and cached compilation artifacts, the `StaleTracker` propagates staleness through the module dependency graph, and `CacheFiles` manages persistent storage of type information. This enables fast rebuilds by reusing previous compilation results when module sources and dependencies are unchanged.

Related pages: [2.1 Compilation Pipeline](), [4.4 Package Compilation]()

## System Overview

The incremental compilation system operates through three main components: the `StaleTracker` for tracking which modules need recompilation, the `PackageLoader` for reading sources and caches, and the `CacheFiles` system for persisting compiled module data. Together, these components minimize redundant work by reusing previous compilation results when possible.

```mermaid
graph TB
    subgraph "Core Components"
        PackageLoader["PackageLoader<br/>package_loader.rs"]
        StaleTracker["StaleTracker<br/>Tracks stale modules"]
        ModuleLoader["ModuleLoader<br/>module_loader.rs"]
        CacheFiles["CacheFiles struct<br/>package_loader.rs"]
    end
    
    subgraph "Cache Files (per module)"
        CacheFile["module_name.cache<br/>ModuleInterface (binary)"]
        MetaFile["module_name.cache_meta<br/>CacheMetadata (binary)"]
        InlineFile["module_name.cache_inline<br/>inline functions (binary)"]
        WarningsFile["module_name.warnings<br/>type warnings (binary)"]
    end
    
    subgraph "Staleness Detection"
        MtimeCheck["Compare SystemTime mtime"]
        FingerprintCheck["Compare SourceFingerprint<br/>(128-bit hash)"]
        DepCheck["Check StaleTracker<br/>for dep staleness"]
        CodegenCheck["Check codegen_performed<br/>vs CodegenRequired"]
    end
    
    PackageLoader --> ModuleLoader
    PackageLoader --> StaleTracker
    ModuleLoader --> CacheFiles
    
    CacheFiles --> CacheFile
    CacheFiles --> MetaFile
    CacheFiles --> InlineFile
    CacheFiles --> WarningsFile
    
    ModuleLoader --> MtimeCheck
    ModuleLoader --> FingerprintCheck
    ModuleLoader --> DepCheck
    ModuleLoader --> CodegenCheck
    
    MtimeCheck --> Decision{"Cache<br/>valid?"}
    FingerprintCheck --> Decision
    DepCheck --> Decision
    CodegenCheck --> Decision
    
    Decision -->|No| AddToCompile["Add to to_compile list<br/>StaleTracker.add()"]
    Decision -->|Yes| AddToCached["Add to cached list<br/>Load ModuleInterface"]
```

**Diagram: Incremental Compilation Architecture with Code Entities**

The `PackageLoader::run()` method orchestrates module loading by reading sources via `ModuleLoader`, checking cache validity using multiple criteria, and consulting `StaleTracker` to propagate dependency staleness [compiler-core/src/build/package_loader.rs:114-187](). The `CacheFiles` struct provides paths to the cache files written during compilation [compiler-core/src/build/package_loader.rs:190-191]().

Sources: [compiler-core/src/build/package_loader.rs:62-112](), [compiler-core/src/build/package_loader.rs:114-187](), [compiler-core/src/build/package_compiler.rs:145-159]()

## StaleTracker: Dependency Change Propagation

The `StaleTracker` maintains a `HashSet<EcoString>` of modules requiring recompilation. It propagates staleness through the dependency graph: when a module is marked stale, all modules importing it are also marked stale during the loading phase.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add(module: EcoString)` | Mark module as stale | Triggers dependent recompilation |
| `is_stale(module: &EcoString)` | Check if module is stale | Used in cache validity checks |
| `includes_any(deps: &[(EcoString, SrcSpan)])` | Check if any dependency is stale | Bulk staleness check |
| `empty()` | Clear all tracked modules | Called in `reset_state_for_new_compile_run()` |

The `ProjectCompiler` calls `reset_state_for_new_compile_run()` before each build to clear the tracker [compiler-core/src/build/project_compiler.rs:172-184](). This is critical in LSP mode where the same `ProjectCompiler` instance handles multiple consecutive builds.

Sources: [compiler-core/src/build/package_loader.rs:72](), [compiler-core/src/build/project_compiler.rs:111](), [compiler-core/src/build/project_compiler.rs:172-184](), [compiler-core/src/build.rs:18]()

## Cache File Structure

Each compiled module generates several cache files in the package's artifacts directory (`build/<package>/dev|prod/erlang|javascript/<package>/_gleam_artefacts/`):

```mermaid
graph LR
    Module["my_module"]
    
    Cache["my_module.cache<br/>Binary serialized<br/>ModuleInterface"]
    Meta["my_module.cache_meta<br/>Binary serialized<br/>CacheMetadata"]
    Inline["my_module.cache_inline<br/>Binary serialized<br/>Inline functions"]
    Warnings["my_module.warnings<br/>Binary serialized<br/>Type warnings"]
    
    Module --> Cache
    Module --> Meta
    Module --> Inline
    Module --> Warnings
```

**Diagram: Cache Files for a Single Module**

### Cache File Contents

| File | Type | Serialization | Contents |
|------|------|---------------|----------|
| `.cache` | Binary | `metadata::encode()` | `ModuleInterface` - type info, exports, definitions |
| `.cache_meta` | Binary | `CacheMetadata::to_binary()` | mtime, fingerprint, dependencies, line_numbers, codegen_performed |
| `.cache_inline` | Binary | `bincode` | Inline function data for optimization |
| `.warnings` | Binary | `bincode` | `Vec<Warning>` for cached reporting |

**CacheMetadata fields**:
- `mtime: SystemTime` - Source file modification time from `FileSystemReader::modification_time()` [compiler-core/src/build/package_loader.rs:39-43]()
- `codegen_performed: bool` - Whether code generation was true during compilation
- `dependencies: Vec<(EcoString, SrcSpan)>` - Imported modules with import locations
- `fingerprint: SourceFingerprint` - 128-bit content hash via `SourceFingerprint::new(&code)`
- `line_numbers: LineNumbers` - Line offset mapping for diagnostics

The `.cache` file is read by `metadata::decode()` and contains the full `type_::ModuleInterface` [compiler-core/src/build/package_loader.rs:192]().

Sources: [compiler-core/src/build/package_loader.rs:190-205](), [compiler-core/src/build/package_compiler.rs:138-143]()

## Module Loading and Staleness Detection

`PackageLoader::run()` determines which modules need recompilation versus cache loading. The process uses topological ordering to propagate staleness through dependencies [compiler-core/src/build/package_loader.rs:146-148]():

```mermaid
flowchart TD
    Start["PackageLoader::run()"]
    
    ReadSources["read_sources_and_caches()<br/>Returns HashMap<EcoString, Input>"]
    CheckRemoved["Check for removed modules<br/>CacheFiles::modules_with_meta_files()"]
    
    Start --> ReadSources
    ReadSources --> CheckRemoved
    
    CheckRemoved --> DeleteRemoved["Delete cache for removed<br/>StaleTracker.add(module)"]
    DeleteRemoved --> BuildDeps["Build dep graph from<br/>input.dependencies()"]
    
    BuildDeps --> Toposort["dep_tree::toposort_deps()<br/>Returns Vec<EcoString>"]
    Toposort --> ProcessLoop["For module in sequence"]
    
    ProcessLoop --> GetInput["inputs.remove(name)"]
    GetInput --> InputType{"Input<br/>variant?"}
    
    InputType -->|"Input::New"| MarkNew["StaleTracker.add()<br/>loaded.to_compile.push()"]
    InputType -->|"Input::Cached"| CheckDeps{"stale_modules<br/>.includes_any<br/>(dependencies)?"}
    
    CheckDeps -->|true| MarkDepStale["StaleTracker.add()<br/>load_stale_module()<br/>loaded.to_compile.push()"]
    CheckDeps -->|false| LoadFromCache["load_cached_module()<br/>metadata::decode()<br/>loaded.cached.push()"]
    
    MarkNew --> Next["Next module"]
    MarkDepStale --> Next
    LoadFromCache --> Next
    
    Next --> ProcessLoop
    ProcessLoop --> Done["Return Loaded{<br/>to_compile, cached}"]
```

**Diagram: PackageLoader::run() Module Processing Flow**

**Staleness Detection Criteria**:

1. **Source mtime/fingerprint**: Checked during `read_sources_and_caches` via `ModuleLoader`.
2. **Dependency staleness**: `stale_modules.includes_any(&info.dependencies)` checks if any import is stale [compiler-core/src/build/package_loader.rs:169]().
3. **Codegen requirement**: `codegen.is_required()` vs `meta.codegen_performed` mismatch.
4. **Incomplete modules**: Module name in `incomplete_modules` HashSet forces recompilation [compiler-core/src/build/package_loader.rs:74]().
5. **Removed sources**: Cache exists but source file missing (detected in `run()` via `inputs.contains_key`) [compiler-core/src/build/package_loader.rs:124]().

Sources: [compiler-core/src/build/package_loader.rs:114-187](), [compiler-core/src/build/package_loader.rs:169-174](), [compiler-core/src/build/package_loader.rs:123-129]()

## Source Fingerprinting

`SourceFingerprint` provides content-based change detection as a 128-bit hash computed from module source code.

```mermaid
graph LR
    Source["EcoString source"]
    NewCall["SourceFingerprint::new(&code)"]
    Hasher["DefaultHasher::new()"]
    Hash["hash(&source)<br/>returns u64"]
    ToBytes["to_le_bytes()"]
    Array["[u8; 16]"]
    
    Source --> NewCall
    NewCall --> Hasher
    Hasher --> Hash
    Hash --> ToBytes
    ToBytes --> Array
    
    Stored["CacheMetadata<br/>.fingerprint field"]
    Current["Current<br/>fingerprint"]
    
    Array --> Stored
    Array --> Current
    
    Compare["fingerprint != info.fingerprint"]
    Stored --> Compare
    Current --> Compare
    
    Compare -->|true| Stale["Mark stale"]
    Compare -->|false| CheckNext["Check next criterion"]
```

**Diagram: SourceFingerprint Computation and Comparison**

The `SourceFingerprint` ensures that if a file's timestamp changes but its content remains identical, the compiler can still potentially reuse the cache.

Sources: [compiler-core/src/build/package_compiler.rs:19]()

## Removed Module Detection

The system detects modules that were present in a previous build but have been deleted from the source tree. This prevents orphaned artifact files from polluting the build directory and ensures that importers of the deleted module are correctly flagged for errors.

```mermaid
flowchart LR
    CacheFiles["Cache files in<br/>artifacts directory"]
    SourceInputs["Source files<br/>loaded by ModuleLoader"]
    
    CacheFiles --> ListCached["CacheFiles::modules_with_meta_files()"]
    SourceInputs --> ModuleSet["Set of module names"]
    
    ListCached --> CheckExists{"Module in<br/>source set?"}
    ModuleSet --> CheckExists
    
    CheckExists -->|No| DeleteCache["CacheFiles::delete()"]
    CheckExists -->|Yes| Skip["Skip (still exists)"]
    
    DeleteCache --> MarkStale["stale_modules.add(module)"]
```

**Diagram: Removed Module Detection Logic**

Sources: [compiler-core/src/build/package_loader.rs:123-129]()

## Integration with Package Compilation

The incremental compilation system integrates into package compilation through `PackageCompiler::compile()`.

```mermaid
sequenceDiagram
    participant PC as ProjectCompiler
    participant PL as PackageLoader
    participant ST as StaleTracker
    participant Analyse as analyse()
    participant PKGC as PackageCompiler
    
    PC->>PC: reset_state_for_new_compile_run()<br/>stale_modules.empty()
    
    PC->>PKGC: compile()
    PKGC->>PL: PackageLoader::new(<br/>stale_modules,<br/>already_defined_modules,<br/>incomplete_modules)
    PL->>PL: run()
    PL->>ST: Check staleness for modules
    
    PL-->>PKGC: Loaded{to_compile, cached}
    
    loop For cached in loaded.cached
        PKGC->>PKGC: existing_modules.insert(<br/>name, module_interface)
    end
    
    PKGC->>Analyse: analyse(to_compile,<br/>existing_modules)
    Analyse-->>PKGC: Vec<Module>
```

**Diagram: PackageCompiler::compile() with Incremental Compilation**

The `ProjectCompiler` maintains a single `StaleTracker` instance in its `stale_modules` field [compiler-core/src/build/project_compiler.rs:111](). This tracker is passed to each `PackageLoader` when compiling [compiler-core/src/build/package_compiler.rs:156](). The `reset_state_for_new_compile_run()` method clears the tracker before each build, which is essential for the Language Server (LSP) where the same compiler instance is reused [compiler-core/src/build/project_compiler.rs:172-184]().

Sources: [compiler-core/src/build/project_compiler.rs:172-184](), [compiler-core/src/build/package_compiler.rs:121-168](), [compiler-core/src/build/package_compiler.rs:173-186]()

## Incomplete Module Tracking

The system tracks modules that experienced partial compilation failures. These modules are stored in the `incomplete_modules` set and are never loaded from cache until a successful compilation occurs.

```mermaid
graph TD
    CompileAttempt["analyse()"]
    Result{"Outcome?"}
    
    CompileAttempt --> Result
    
    Result -->|Ok| Success["Remove from incomplete_modules"]
    Result -->|PartialFailure| AddIncomplete["Add to incomplete_modules"]
    
    NextBuild["Next build starts"]
    LoadPhase["PackageLoader::run()"]
    
    NextBuild --> LoadPhase
    LoadPhase --> CheckIncomplete{"Module in<br/>incomplete_modules?"}
    
    CheckIncomplete -->|Yes| ForceRecompile["Force recompilation"]
    CheckIncomplete -->|No| NormalCheck["Normal cache check"]
```

**Diagram: Incomplete Module Logic**

Sources: [compiler-core/src/build/project_compiler.rs:114](), [compiler-core/src/build/package_loader.rs:74](), [compiler-core/src/build/package_compiler.rs:127]()

## Warning Caching

Type warnings are cached separately based on the `CachedWarnings` setting [compiler-core/src/build/package_compiler.rs:78](). For the root package, warnings are serialized and re-emitted when the module is loaded from cache via `PackageCompiler::emit_warnings()` [compiler-core/src/build/package_compiler.rs:177]().

Sources: [compiler-core/src/build/package_compiler.rs:112](), [compiler-core/src/build/package_compiler.rs:173-179]()

## Build Version Invalidation

The compiler version is tracked to invalidate caches when upgrading Gleam. This check occurs in `ProjectCompiler::check_gleam_version_and_build_configuration()`. If the version recorded in the build directory doesn't match `COMPILER_VERSION`, the build directory is cleared to ensure cache compatibility.

Sources: [compiler-core/src/build/project_compiler.rs:213](), [compiler-core/src/version.rs:24]()

---

# Page: Package Compilation

# Package Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [test-package-compiler/build.rs](test-package-compiler/build.rs)
- [test-package-compiler/cases/empty_module_warning/src/internal.gleam](test-package-compiler/cases/empty_module_warning/src/internal.gleam)
- [test-package-compiler/cases/empty_module_warning/src/private.gleam](test-package-compiler/cases/empty_module_warning/src/private.gleam)
- [test-package-compiler/cases/empty_module_warning/src/public.gleam](test-package-compiler/cases/empty_module_warning/src/public.gleam)
- [test-package-compiler/src/generated_tests.rs](test-package-compiler/src/generated_tests.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__empty_module_warning.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__empty_module_warning.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_app_generation_with_argument.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_app_generation_with_argument.snap)

</details>



This page documents the `PackageCompiler` operation, which handles the compilation of individual Gleam packages. It covers module loading, dependency ordering, code generation, and integration with external build tools (Rebar3 and Mix) for non-Gleam packages.

For information about orchestrating multi-package builds and dependency resolution, see [Build System](#4). For incremental compilation and caching strategies, see [Incremental Compilation](#4.3).

## Overview

Package compilation is the core process that transforms Gleam source files into target code (Erlang or JavaScript). The `PackageCompiler` manages this process for a single package, while the `ProjectCompiler` orchestrates compilation across multiple packages in dependency order.

**Key Responsibilities:**
- Loading source files and cached module interfaces via `PackageLoader` [[compiler-core/src/build/package_compiler.rs:145-168]()]
- Determining which modules need recompilation using `StaleTracker` [[compiler-core/src/build/package_loader.rs:169-174]()]
- Type-checking and analyzing modules via `analyse` [[compiler-core/src/build/package_compiler.rs:199-209]()]
- Generating target code (Erlang/JavaScript) [[compiler-core/src/build/package_compiler.rs:356-452]()]
- Compiling Erlang to BEAM bytecode via `BeamCompilerIO` [[compiler-core/src/build/package_compiler.rs:454-467]()]
- Writing cache files for incremental compilation [[compiler-core/src/build/package_compiler.rs:305-354]()]
- Integrating with external build tools like `rebar3` or `mix` [[compiler-core/src/build/project_compiler.rs:340-512]()]

Sources: [[compiler-core/src/build/package_compiler.rs:54-115]()], [[compiler-core/src/build/project_compiler.rs:105-124]()]

## Package Compilation Architecture

```mermaid
graph TB
    subgraph "ProjectCompiler [project_compiler.rs]"
        CD["compile()"]
        LCP["load_cache_or_compile_package()"]
        DBT["usable_build_tools()"]
    end
    
    subgraph "Build Tool Selection"
        CGP["compile_gleam_dep_package()"]
        CR3["compile_rebar3_dep_package()"]
        CMX["compile_mix_dep_package()"]
    end
    
    subgraph "PackageCompiler [package_compiler.rs]"
        PC["PackageCompiler::compile()"]
        PL["PackageLoader::run()"]
        AN["analyse()"]
        CG["perform_codegen()"]
        EM["encode_and_write_metadata()"]
    end
    
    subgraph "Module Loading [package_loader.rs]"
        LD["Loaded struct"]
        RS["read_sources_and_caches()"]
        ML["ModuleLoader"]
    end
    
    subgraph "Code Generation"
        EG["perform_erlang_codegen()"]
        JG["perform_javascript_codegen()"]
        EB["compile_beam_bytecode flag"]
        NFC["NativeFileCopier"]
    end
    
    CD --> LCP
    LCP --> DBT
    DBT --> CGP
    DBT --> CR3
    DBT --> CMX
    
    CGP --> PC
    PC --> PL
    PL --> RS
    RS --> ML
    PL --> LD
    
    LD --> AN
    AN --> CG
    CG --> EG
    CG --> JG
    EG --> NFC
    EG --> EB
    CG --> EM
    
    CR3 -.->|"REBAR_EXECUTABLE"| REBAR["rebar3 CLI"]
    CMX -.->|"ELIXIR_EXECUTABLE"| MIX["Elixir/Mix CLI"]
```

**Diagram: Package Compilation Flow**

This diagram shows how `ProjectCompiler` selects the appropriate compilation strategy based on the package's build tools, and how `PackageCompiler` orchestrates the compilation pipeline for Gleam packages.

Sources: [[compiler-core/src/build/project_compiler.rs:202-243]()], [[compiler-core/src/build/package_compiler.rs:121-249]()]

## PackageCompiler Structure

```mermaid
classDiagram
    class PackageCompiler {
        +IO io
        +Utf8Path out
        +Utf8Path lib
        +Utf8Path root
        +Mode mode
        +TargetCodegenConfiguration target
        +PackageConfig config
        +bool write_metadata
        +bool perform_codegen
        +bool compile_modules
        +bool write_entrypoint
        +bool copy_native_files
        +bool compile_beam_bytecode
        +TargetSupport target_support
        +CachedWarnings cached_warnings
        +CheckModuleConflicts check_module_conflicts
        +compile() Outcome~Compiled~
    }
    
    class Compiled {
        +Vec~Module~ modules
        +Vec~EcoString~ cached_module_names
    }
    
    class PackageLoader {
        +IO io
        +Mode mode
        +CodegenRequired codegen
        +StaleTracker stale_modules
        +run() Result~Loaded~
    }
    
    class Loaded {
        +Vec~UncompiledModule~ to_compile
        +Vec~ModuleInterface~ cached
    }
    
    PackageCompiler --> Compiled : returns
    PackageCompiler --> PackageLoader : uses
    PackageLoader --> Loaded : returns
```

**Diagram: PackageCompiler Core Classes**

The `PackageCompiler` coordinates compilation through configurable flags that control each phase. `PackageLoader` determines which modules need compilation versus cache loading.

Sources: [[compiler-core/src/build/package_compiler.rs:46-79]()], [[compiler-core/src/build/package_loader.rs:62-76]()]

## Compilation Pipeline Stages

### Stage 1: Package Loading and Cache Check

The `PackageLoader` is responsible for reading source files and determining which modules can be loaded from cache versus which need recompilation:

1. **Read sources and caches** via `read_sources_and_caches` [[compiler-core/src/build/package_loader.rs:118-118]()]
2. **Detect removed modules** by checking for orphaned cache files in `artefact_directory` [[compiler-core/src/build/package_loader.rs:123-129]()]
3. **Order modules** using `toposort_deps` [[compiler-core/src/build/package_loader.rs:146-146]()]
4. **Classify modules** as `Input::New` or `Input::Cached` [[compiler-core/src/build/package_loader.rs:158-183]()]
5. **Check staleness** - if a cached module has any stale dependencies (tracked in `StaleTracker`), it is moved to the `to_compile` list [[compiler-core/src/build/package_loader.rs:169-174]()]

Sources: [[compiler-core/src/build/package_loader.rs:114-187]()]

### Stage 2: Module Analysis

Modules that require compilation are type-checked by the `analyse` function [[compiler-core/src/build/package_compiler.rs:199-209]()]. This involves running type inference and checking target support. Successful analysis produces a `TypedModule` which is then registered in the `existing_modules` map so that subsequent modules in the package can import it [[compiler-core/src/build/package_compiler.rs:219-224]()].

Sources: [[compiler-core/src/build/package_compiler.rs:196-249]()]

### Stage 3: Code Generation

Based on the target configuration (defined in `TargetCodegenConfiguration`), the compiler generates either Erlang or JavaScript code:

**Erlang Path:**
1. Copy native FFI files using `NativeFileCopier` [[compiler-core/src/build/package_compiler.rs:267-275]()]
2. Render Erlang source from the typed AST [[compiler-core/src/build/package_compiler.rs:377-405]()]
3. Compile Erlang to BEAM bytecode if `compile_beam_bytecode` is enabled [[compiler-core/src/build/package_compiler.rs:454-467]()]
4. Generate the OTP `.app` file using `ErlangApp` [[compiler-core/src/build/package_compiler.rs:407-424]()]

**JavaScript Path:**
1. Render JavaScript modules from the typed AST [[compiler-core/src/build/package_compiler.rs:426-440]()]
2. Generate TypeScript declarations (`.d.mts`) if configured via `TypeScriptDeclarations` [[compiler-core/src/build/package_compiler.rs:442-450]()]

Sources: [[compiler-core/src/build/package_compiler.rs:356-452]()]

### Stage 4: Metadata and Cache Writing

After successful compilation, module metadata is written to the `_gleam_artefacts` directory to enable incremental compilation in future runs [[compiler-core/src/build/package_compiler.rs:305-354]()].

| File Extension | Purpose |
|------|---------|
| `.cache` | Binary-encoded `ModuleInterface` containing types, values, and accessors [[compiler-core/src/build/package_loader.rs:191-192]()] |
| `.cache_meta` | `CacheMetadata` including mtime, fingerprint, and dependency names [[compiler-core/src/build/package_loader.rs:40-41]()] |

Sources: [[compiler-core/src/build/package_compiler.rs:305-354]()]

## Build Tool Integration

### Gleam Packages

Gleam packages are compiled directly by `PackageCompiler` initialized with the package's configuration [[compiler-core/src/build/project_compiler.rs:514-542]()].

### Rebar3 Packages

Non-Gleam Erlang packages are compiled by invoking the `REBAR_EXECUTABLE` [[compiler-core/src/build/project_compiler.rs:51-54]()]. The compiler sets specific environment variables and flags to integrate with the Gleam build directory [[compiler-core/src/build/project_compiler.rs:380-405]()].

Sources: [[compiler-core/src/build/project_compiler.rs:340-413]()]

### Mix/Elixir Packages

Elixir packages are compiled using the `ELIXIR_EXECUTABLE` [[compiler-core/src/build/project_compiler.rs:56-59]()]. The `ElixirLibraries` helper ensures that the Elixir standard library is available to the compiler [[compiler-core/src/build/project_compiler.rs:415-430]()].

Sources: [[compiler-core/src/build/project_compiler.rs:415-512]()]

## Module Dependency Ordering

The compiler uses a topological sort to determine the correct order for compiling modules within a package, ensuring that a module is always compiled after its dependencies.

```mermaid
graph LR
    A["Module A (import B)"] --> B["Module B"]
    B --> C["Module C"]
    
    subgraph "Topological Sort [dep_tree.rs]"
        TS["toposort_deps()"]
    end
    
    A & B & C --> TS
    TS --> SEQ["Sequence: [C, B, A]"]
```

**Diagram: Module Dependency Ordering**

Sources: [[compiler-core/src/build/package_loader.rs:132-147]()], [[compiler-core/src/build/project_compiler.rs:641-669]()]

## Compilation Configuration

`PackageCompiler` behavior is controlled through flags typically set by the `ProjectCompiler` [[compiler-core/src/build/package_compiler.rs:54-79]()]:

| Flag | Description |
|------|-------------|
| `write_metadata` | Whether to write `.cache` and `.cache_meta` files. |
| `perform_codegen` | Whether to generate Erlang/JS source code. |
| `compile_modules` | If false, the compiler skips analysis and only runs codegen. |
| `compile_beam_bytecode` | Whether to invoke `BeamCompilerIO` to produce BEAM files. |
| `copy_native_files` | Whether to copy FFI files from `src` to the build directory. |

Sources: [[compiler-core/src/build/package_compiler.rs:63-79]()]

## Erlang Compilation to BEAM

For Erlang targets, the generated `.erl` files must be compiled to BEAM bytecode. This is handled by the `BeamCompilerIO` trait, which is implemented by `ProjectIO` in the CLI [[compiler-cli/src/fs.rs:92-117]()]. It invokes the Erlang compiler to transform source files into bytecode [[compiler-core/src/build/package_compiler.rs:454-467]()].

Sources: [[compiler-core/src/build/package_compiler.rs:454-467]()], [[compiler-cli/src/fs.rs:92-117]()]

## Summary

The `PackageCompiler` is a stateful engine that transforms a Gleam package into its compiled form. It leverages the `PackageLoader` to minimize work via incremental compilation and integrates with the Erlang and JavaScript ecosystems by generating target-specific source code and bytecode.

Sources: [[compiler-core/src/build/package_compiler.rs:121-249]()], [[compiler-core/src/build/project_compiler.rs:202-243]()]

---

# Page: Build Concurrency and Locking

# Build Concurrency and Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)

</details>



The Build Concurrency and Locking system prevents race conditions when multiple processes attempt to build the same Gleam project simultaneously. This is critical when the Language Server Protocol (LSP) and Command-Line Interface (CLI) operate concurrently, or when multiple build commands run in parallel. For information about the broader build orchestration, see [Build System](). For package compilation details, see [Package Compilation]().

## Overview

The system uses file-based locks to ensure mutual exclusion across different build modes (`Dev`, `Prod`, `Lsp`) and targets (`Erlang`, `JavaScript`). Each mode-target combination has its own lock file, allowing concurrent builds of different configurations while preventing conflicts within the same configuration.

Title: Lock Granularity and Process Interaction
```mermaid
graph TB
    subgraph "Lock Granularity"
        DevErl["gleam-dev-erlang.lock"]
        DevJS["gleam-dev-javascript.lock"]
        ProdErl["gleam-prod-erlang.lock"]
        ProdJS["gleam-prod-javascript.lock"]
        LspErl["gleam-lsp-erlang.lock"]
        LspJS["gleam-lsp-javascript.lock"]
        Packages["gleam.lock<br/>(packages directory)"]
    end
    
    subgraph "Processes"
        CLI1["gleam build<br/>--target erlang"]
        CLI2["gleam build<br/>--target javascript"]
        LSP["Language Server"]
        DepMgr["Dependency Manager"]
    end
    
    CLI1 --> DevErl
    CLI2 --> DevJS
    LSP --> LspErl
    LSP --> LspJS
    DepMgr --> Packages
    
    DevErl -.->|"allows concurrent"| DevJS
    DevErl -.->|"blocks same target"| DevErl
    LspErl -.->|"separate from CLI"| DevErl
```

**Sources:** [compiler-cli/src/build_lock.rs:1-146](), [compiler-core/src/build.rs:216-225]()

## Lock Types

The `BuildLock` struct manages two categories of locks, each protecting different parts of the build system.

| Lock Type | Constructor | Filename Format | Location | Purpose |
|-----------|-------------|-----------------|----------|---------|
| Target Lock | `BuildLock::new_target()` | `gleam-{mode}-{target}.lock` | `build/` directory | Protects target-specific compilation artifacts |
| Package Lock | `BuildLock::new_packages()` | `gleam.lock` | `build/packages/` directory | Protects downloaded dependency sources |

**Target Locks** ensure that builds for the same mode and target do not conflict. For example, `gleam build --target erlang` and the LSP compiling for Erlang can both proceed if one uses `Dev` mode and the other uses `Lsp` mode.

**Package Locks** protect the dependency download and extraction process in the `build/packages/` directory.

**Sources:** [compiler-cli/src/build_lock.rs:17-39](), [compiler-core/src/build.rs:216-225]()

## BuildLock Structure

The core locking mechanism is implemented in the `BuildLock` struct.

Title: BuildLock Code Entity Relationship
```mermaid
classDiagram
    class BuildLock {
        -Utf8PathBuf directory
        -String filename
        +new_target(paths: &ProjectPaths, mode: Mode, target: Target) BuildLock
        +new_packages(paths: &ProjectPaths) BuildLock
        +lock_path() Utf8PathBuf
        +lock(telemetry: &dyn Telemetry) Guard
        +lock_all_build(paths: &ProjectPaths, telemetry: &dyn Telemetry) Vec~Guard~
    }
    
    class Guard {
        -fslock::LockFile lock
    }
    
    class Mode {
        <<enumeration>>
        Dev
        Prod
        Lsp
    }
    
    class Target {
        <<enumeration>>
        Erlang
        JavaScript
    }
    
    BuildLock --> Guard : lock() returns
    BuildLock ..> Mode : configures via
    BuildLock ..> Target : configures via
```

**Sources:** [compiler-cli/src/build_lock.rs:10-14](), [compiler-cli/src/build_lock.rs:84-89](), [compiler-core/src/build.rs:67-76](), [compiler-core/src/build.rs:216-225]()

## Lock File Naming Convention

Lock files follow a consistent naming pattern based on mode and target.

Title: Naming Logic for Target Locks
```mermaid
graph LR
    subgraph "Mode Values"
        ModeDev["Dev"]
        ModeProd["Prod"]
        ModeLsp["Lsp"]
    end
    
    subgraph "Target Values"
        TargetErl["Erlang → erl"]
        TargetJS["JavaScript → js"]
    end
    
    subgraph "Lock File Examples"
        File1["gleam-dev-erlang.lock"]
        File2["gleam-prod-javascript.lock"]
        File3["gleam-lsp-erlang.lock"]
    end
    
    ModeDev --> File1
    TargetErl --> File1
    
    ModeProd --> File2
    TargetJS --> File2
    
    ModeLsp --> File3
    TargetErl --> File3
```

The format is: `gleam-{mode}-{target}.lock` where mode and target are converted to lowercase strings. Note that while the internal target strings might be `erl` or `js`, the build lock uses the presentable names or consistent identifiers derived from the `Mode` and `Target` enums.

**Sources:** [compiler-cli/src/build_lock.rs:18-29](), [compiler-core/src/build.rs:79-84](), [compiler-core/src/build.rs:216-225]()

## Locking Mechanism

The locking process uses a two-phase approach to minimize blocking.

Title: Locking Sequence with Telemetry
```mermaid
sequenceDiagram
    participant Process
    participant BuildLock
    participant fslock
    participant Telemetry
    
    Process->>BuildLock: lock(telemetry)
    BuildLock->>BuildLock: mkdir(directory)
    BuildLock->>fslock: open(lock_path)
    BuildLock->>fslock: try_lock_with_pid()
    
    alt Lock acquired immediately
        fslock-->>BuildLock: true
        BuildLock-->>Process: Guard
    else Lock busy
        fslock-->>BuildLock: false
        BuildLock->>Telemetry: waiting_for_build_directory_lock()
        BuildLock->>fslock: lock_with_pid() [blocks]
        fslock-->>BuildLock: success
        BuildLock-->>Process: Guard
    end
    
    Note over Process,Guard: Build proceeds...
    
    Process->>Guard: drop()
    Guard->>fslock: unlock (automatic)
```

The implementation at [compiler-cli/src/build_lock.rs:47-66]() first attempts a non-blocking lock with `try_lock_with_pid()`. If the lock is already held, it notifies the telemetry system via `waiting_for_build_directory_lock()` and then performs a blocking lock with `lock_with_pid()`. This provides user feedback when waiting for another process.

**Sources:** [compiler-cli/src/build_lock.rs:47-66](), [compiler-core/src/build.rs:20-20]()

## Guard Pattern

The `Guard` struct implements the RAII (Resource Acquisition Is Initialization) pattern, automatically releasing the lock when dropped.

Title: RAII Guard Lifecycle
```mermaid
graph TB
    subgraph "Guard Lifecycle"
        Create["Guard created<br/>by BuildLock::lock()"]
        Hold["Lock held during build"]
        Drop["Guard dropped<br/>(out of scope)"]
        Release["fslock::LockFile drops<br/>lock automatically released"]
    end
    
    Create --> Hold
    Hold --> Drop
    Drop --> Release
    
    subgraph "Automatic Cleanup"
        Normal["Normal completion"]
        Panic["Panic/early return"]
        Both["Both release lock"]
    end
    
    Drop -.-> Normal
    Drop -.-> Panic
    Normal --> Both
    Panic --> Both
```

The `Guard` struct wraps `fslock::LockFile` at [compiler-cli/src/build_lock.rs:84-89](). The field's only purpose is to be dropped, triggering the unlock.

**Sources:** [compiler-cli/src/build_lock.rs:84-89]()

## LSP Integration

The Language Server Protocol implementation uses a dedicated locking mechanism through the `LspLocker` struct.

Title: LSP Locking Architecture
```mermaid
classDiagram
    class LspLocker {
        -BuildLock 0
        +new(paths: &ProjectPaths, target: Target) LspLocker
        +lock_for_build() LockGuard
    }
    
    class Locker {
        <<trait>>
        +lock_for_build() LockGuard
    }
    
    class LanguageServer {
        +new(connection, io)
        +run()
    }
    
    LspLocker ..|> Locker : implements
    LanguageServer --> LspLocker : uses via ProjectIO
    LspLocker --> BuildLock : wraps
```

The `LspLocker` at [compiler-cli/src/lsp.rs:54-62]() creates a `BuildLock` with `Mode::Lsp`, ensuring LSP builds use separate lock files from CLI `Dev` or `Prod` builds. This allows the LSP to perform incremental compilation without blocking user-initiated builds. The `LanguageServer` interacts with this through the `Locker` trait.

**Sources:** [compiler-cli/src/lsp.rs:54-69](), [compiler-cli/src/lsp.rs:13-13]()

## Lock Matrix

The complete matrix of lock files for a single project:

| Mode | Target | Lock File | Use Case |
|------|--------|-----------|----------|
| `Dev` | `Erlang` | `gleam-dev-erlang.lock` | `gleam build` default |
| `Dev` | `JavaScript` | `gleam-dev-javascript.lock` | `gleam build --target javascript` |
| `Prod` | `Erlang` | `gleam-prod-erlang.lock` | `gleam build --production` |
| `Prod` | `JavaScript` | `gleam-prod-javascript.lock` | `gleam build --target javascript --production` |
| `Lsp` | `Erlang` | `gleam-lsp-erlang.lock` | Language server (Erlang target) |
| `Lsp` | `JavaScript` | `gleam-lsp-javascript.lock` | Language server (JavaScript target) |
| - | - | `gleam.lock` | Package downloads |

The `lock_all_build()` function at [compiler-cli/src/build_lock.rs:69-81]() iterates over all `Mode` and `Target` combinations, acquiring all target locks simultaneously. This is used when operations need exclusive access to all build artifacts.

**Sources:** [compiler-cli/src/build_lock.rs:69-81](), [compiler-core/src/build.rs:221-225]()

## PID-Based Locking

The system uses `lock_with_pid()` and `try_lock_with_pid()` methods from the `fslock` crate, which store the process ID in the lock file. This provides robustness against crashed processes.

Title: Crash Recovery Flow
```mermaid
graph TB
    subgraph "Normal Flow"
        P1["Process acquires lock"]
        P2["PID written to lock file"]
        P3["Process completes"]
        P4["Lock released"]
    end
    
    subgraph "Crash Recovery"
        C1["Process crashes"]
        C2["Lock file remains"]
        C3["New process attempts lock"]
        C4["Detects stale PID"]
        C5["Removes stale lock"]
        C6["Acquires new lock"]
    end
    
    P1 --> P2 --> P3 --> P4
    P1 -.-> C1
    C1 --> C2 --> C3 --> C4 --> C5 --> C6
```

The PID-based mechanism prevents deadlocks when a process terminates abnormally without releasing its lock. The `fslock` library automatically detects when a PID no longer exists and considers the lock stale.

**Sources:** [compiler-cli/src/build_lock.rs:60-63]()

## Lock Locations

Lock files are stored in build-related directories as defined by `ProjectPaths`.

```
project/
├── build/
│   ├── gleam-dev-erlang.lock
│   ├── gleam-dev-javascript.lock
│   ├── gleam-prod-erlang.lock
│   ├── gleam-prod-javascript.lock
│   ├── gleam-lsp-erlang.lock
│   ├── gleam-lsp-javascript.lock
│   └── packages/
│       └── gleam.lock  (protects packages/ directory)
```

The `lock_path()` method at [compiler-cli/src/build_lock.rs:42-44]() constructs the full path by joining the directory and filename.

**Sources:** [compiler-cli/src/build_lock.rs:18-39](), [compiler-cli/src/build_lock.rs:42-44](), [compiler-core/src/paths.rs:1-100]()

## Telemetry Integration

The locking system integrates with the `Telemetry` trait to provide user feedback.

Title: Telemetry Feedback Loop
```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant BuildLock
    participant Telemetry
    participant fslock
    
    User->>CLI: gleam build
    CLI->>BuildLock: lock(telemetry)
    BuildLock->>fslock: try_lock_with_pid()
    
    alt Lock is busy
        fslock-->>BuildLock: false
        BuildLock->>Telemetry: waiting_for_build_directory_lock()
        Telemetry-->>User: "Waiting for build lock..."
        BuildLock->>fslock: lock_with_pid() [blocks]
        Note over BuildLock,fslock: Waits for other process
        fslock-->>BuildLock: acquired
    end
    
    BuildLock-->>CLI: Guard
    CLI-->>User: Build proceeds
```

The `Telemetry` trait provides the `waiting_for_build_directory_lock()` method, called at [compiler-cli/src/build_lock.rs:61]() when a blocking lock is necessary. This ensures that the user is informed why the compiler appears to be hanging.

**Sources:** [compiler-cli/src/build_lock.rs:60-63](), [compiler-core/src/build.rs:20-20]()

## Concurrent Build Scenarios

The lock system enables several concurrent scenarios.

Title: Build Concurrency Permissions
```mermaid
graph TB
    subgraph "Allowed Concurrency"
        S1["CLI: Dev Erlang build"]
        S2["CLI: Dev JavaScript build"]
        S3["LSP: Lsp Erlang compilation"]
        
        S1 -.->|"different lock"| S2
        S1 -.->|"different lock"| S3
        S2 -.->|"different lock"| S3
    end
    
    subgraph "Blocked Concurrency"
        B1["CLI: Dev Erlang build"]
        B2["CLI: Dev Erlang build (2nd)"]
        
        B1 -->|"same lock blocks"| B2
    end
```

**Allowed:**
- Multiple targets building simultaneously (Erlang + JavaScript).
- CLI and LSP building different targets.
- CLI `Dev` build alongside LSP compilation.

**Blocked:**
- Two CLI builds for the same mode and target.
- CLI and LSP both compiling the same target in the same mode.
- Multiple dependency resolution operations (protected by `gleam.lock`).

**Sources:** [compiler-cli/src/build_lock.rs:1-146](), [compiler-cli/src/lsp.rs:54-69]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [changelog/v1.1.md](changelog/v1.1.md)
- [changelog/v1.12.md](changelog/v1.12.md)
- [changelog/v1.13.md](changelog/v1.13.md)
- [changelog/v1.3.md](changelog/v1.3.md)
- [changelog/v1.5.md](changelog/v1.5.md)
- [changelog/v1.6.md](changelog/v1.6.md)
- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-cli/test/hello_world/gleam.toml](compiler-cli/test/hello_world/gleam.toml)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [compiler-core/src/version.rs](compiler-core/src/version.rs)
- [compiler-wasm/README.md](compiler-wasm/README.md)
- [docs/compiler/README.md](docs/compiler/README.md)
- [docs/incident-response-plan.md](docs/incident-response-plan.md)
- [docs/threat-model.md](docs/threat-model.md)
- [images/lucy.png](images/lucy.png)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)

</details>



This page provides an overview of the command-line interface (CLI) provided by the `gleam-cli` crate. The CLI is the primary user-facing interface for interacting with the Gleam compiler, build system, and package manager. It provides commands for building projects, managing dependencies, publishing packages, generating documentation, and more.

For detailed information about specific command categories, see:
- Build and run operations: [Build and Run Commands](#5.1)
- Package dependency management: [Dependency Management Commands](#5.2)
- Creating new projects: [Project Creation](#5.3)
- Publishing to Hex.pm: [Publishing Packages](#5.4)
- HTML documentation: [Documentation Generation](#5.5)
- Code formatting and exports: [Format and Export Commands](#5.6)

## CLI Architecture

The Gleam CLI is implemented in the `compiler-cli` crate. It uses the `clap` crate with derive macros to define the command-line interface structure, including arguments and subcommands [compiler-cli/src/lib.rs:135-150]().

| Component | Role |
|-------|---------|
| `Command` | Enum defining all available subcommands (Build, Check, Publish, etc.) [compiler-cli/src/lib.rs:151-160]() |
| `UpdateOptions` | Configuration for dependency updates [compiler-cli/src/lib.rs:104-110]() |
| `TreeOptions` | Configuration for viewing dependency trees [compiler-cli/src/lib.rs:112-133]() |

Sources: [compiler-cli/src/lib.rs:104-160]()

## Natural Language to Code Entity Mapping

The following diagram maps high-level developer tasks to the specific Rust modules and functions within `compiler-cli` that implement them.

```mermaid
graph LR
    subgraph "Developer Task"
        TaskNew["Create Project"]
        TaskRun["Execute Code"]
        TaskPub["Publish to Hex"]
        TaskDep["Manage Deps"]
        TaskFix["Fix Deprecations"]
    end

    subgraph "Code Entity (compiler-cli/src/)"
        ModNew["new.rs<br/>Creator::run"]
        ModRun["run::command"]
        ModPub["publish::command"]
        ModAdd["add::command"]
        ModFix["fix::command"]
    end

    TaskNew --> ModNew
    TaskRun --> ModRun
    TaskPub --> ModPub
    TaskDep --> ModAdd
    TaskFix --> ModFix
```

Sources: [compiler-cli/src/lib.rs:62-85](), [compiler-cli/src/add.rs:20-102](), [compiler-cli/src/lib.rs:151-241]()

## Command Execution Flow

Most CLI commands follow a standard lifecycle: validating project configuration via `root_config`, ensuring dependencies are resolved, and then performing the requested action.

### System Architecture: CLI Dispatcher

This diagram illustrates how a command flows from the user into the internal logic of the compiler, using `gleam add` as an example for dependency management.

```mermaid
flowchart TD
    User["User: 'gleam add package'"]
    Dispatcher["compiler-cli Dispatcher"]
    
    subgraph "Logic Execution"
        AddCmd["add::command"]
        Config["config::root_config"]
        Resolve["dependencies::resolve_and_download"]
        WriteConfig["fs::write (gleam.toml)"]
    end

    User --> Dispatcher
    Dispatcher --> AddCmd
    AddCmd --> Config
    AddCmd --> Resolve
    Resolve --> WriteConfig
```

Sources: [compiler-cli/src/add.rs:20-42](), [compiler-cli/src/add.rs:98-99](), [compiler-cli/src/lib.rs:87-88]()

## Configuration and State

The CLI interacts with several configuration and state files defined in the `ProjectPaths` struct:

| File | Code Reference | Purpose |
|------|--------|---------|
| `gleam.toml` | `paths.root_config()` | Root package configuration [compiler-cli/src/add.rs:45-45]() |
| `manifest.toml` | `paths.manifest()` | Locked dependency versions [compiler-cli/src/add.rs:46-46]() |

Sources: [compiler-cli/src/add.rs:45-46](), [compiler-core/src/lib.rs:89-89]()

## Core Subsystems

### Dependency Management
The CLI manages dependencies by updating `gleam.toml` and `manifest.toml`. 
- **Adding**: `add::command` parses specifiers, resolves versions using the manifest, and updates the configuration with version ranges (e.g., `>= 1.2.3 and < 2.0.0`) [compiler-cli/src/add.rs:20-68]().
- **Removing**: `remove::command` handles the cleanup of dependencies from the project configuration.

### Hex.pm Integration
Gleam integrates with Hex.pm for package distribution.
- **Publishing**: `Publish` command allows users to push their projects to Hex, with options to `replace` existing releases [compiler-cli/src/lib.rs:191-198]().
- **Retirement**: Support for retiring packages with specific reasons like `Security` or `Deprecated` [compiler-cli/src/lib.rs:99-99]().

### Project Maintenance
- **Fix**: The `gleam fix` command helps automate the migration of code, such as updating deprecated syntax [compiler-cli/src/lib.rs:72-72]().
- **Docs**: `gleam docs` handles HTML documentation generation, supporting configuration for repository links and custom pages [compiler-cli/src/lib.rs:200-227]().

Sources: [compiler-cli/src/add.rs:20-102](), [compiler-cli/src/lib.rs:151-241](), [compiler-core/src/lib.rs:108-109]()

---

# Page: Build and Run Commands

# Build and Run Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/config.rs](compiler-cli/src/config.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-cli/test/hello_world/.gitignore](compiler-cli/test/hello_world/.gitignore)
- [compiler-cli/test/hello_world/manifest.toml](compiler-cli/test/hello_world/manifest.toml)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)
- [test/project_erlang_windows/gleam.toml](test/project_erlang_windows/gleam.toml)
- [test/project_erlang_windows/manifest.toml](test/project_erlang_windows/manifest.toml)
- [test/running_modules/.gitignore](test/running_modules/.gitignore)
- [test/running_modules/README.md](test/running_modules/README.md)
- [test/running_modules/gleam.toml](test/running_modules/gleam.toml)
- [test/running_modules/manifest.toml](test/running_modules/manifest.toml)
- [test/running_modules/run_tests.sh](test/running_modules/run_tests.sh)
- [test/running_modules/src/module.gleam](test/running_modules/src/module.gleam)
- [test/running_modules/src/module/sub_module.gleam](test/running_modules/src/module/sub_module.gleam)

</details>



This page documents the primary commands developers use to compile and execute Gleam code: `gleam build`, `gleam run`, `gleam test`, and `gleam check`. These commands orchestrate dependency resolution, compilation, and code execution across Erlang and JavaScript targets.

For dependency management commands (`gleam add`, `gleam update`), see [Dependency Management Commands](#5.2). For documentation generation, see [Documentation Generation](#5.5).

## Command Overview

The build and run commands share a common compilation pipeline but differ in their execution behavior and output:

| Command | Purpose | Codegen | Execution |
|---------|---------|---------|-----------|
| `gleam build` | Compile project to target code | Full | None |
| `gleam run` | Compile and execute main function | Full | Target-specific runtime |
| `gleam test` | Compile and execute test modules | Full | Target-specific runtime |
| `gleam check` | Type-check without code generation | None | None |

### CLI Entry Points to Code Entities

The following diagram maps the natural language CLI commands to their specific entry points and setup logic within the `compiler-cli` crate.

```mermaid
graph TB
    subgraph "CLI Entry Points (compiler-cli/src/lib.rs)"
        BuildCmd["'gleam build'<br/>Command::Build"]
        RunCmd["'gleam run'<br/>Command::Run"]
        TestCmd["'gleam test'<br/>Command::Test"]
        CheckCmd["'gleam check'<br/>Command::Check"]
    end
    
    subgraph "Implementation Logic"
        BuildMain["build::main()<br/>compiler-cli/src/build.rs"]
        RunSetup["run::setup()<br/>compiler-cli/src/run.rs:53"]
        TestSetup["run::setup()<br/>with Which::Test"]
        CheckMain["build::main()<br/>with Codegen::None"]
    end
    
    subgraph "Shared Core Orchestration"
        DownloadDeps["download_dependencies()<br/>compiler-cli/src/build.rs"]
        ProjectCompiler["ProjectCompiler::compile()<br/>compiler-core/src/build/project_compiler.rs:202"]
    end
    
    BuildCmd --> BuildMain
    RunCmd --> RunSetup
    TestCmd --> TestSetup
    CheckCmd --> CheckMain
    
    BuildMain --> DownloadDeps
    RunSetup --> DownloadDeps
    TestSetup --> DownloadDeps
    CheckMain --> DownloadDeps
    
    DownloadDeps --> ProjectCompiler
```

Sources: [compiler-cli/src/run.rs:22-27](), [compiler-cli/src/run.rs:53-61](), [compiler-core/src/build/project_compiler.rs:202-210]()

## gleam build

The `build` command compiles the entire project and its dependencies, generating target-specific code (Erlang `.erl` files or JavaScript `.mjs` files).

### Build Options Structure

The build process is controlled by the `Options` struct in `compiler-core`, which defines the behavior of the `ProjectCompiler`.

```rust
pub struct Options {
    pub mode: Mode,                          // Dev, Prod, or Lsp
    pub target: Option<Target>,              // Erlang or JavaScript
    pub compile: Compile,                    // All or DepsOnly
    pub codegen: Codegen,                    // All, DepsOnly, or None
    pub warnings_as_errors: bool,
    pub root_target_support: TargetSupport,  // Enforced or NotEnforced
    pub no_print_progress: bool,
}
```

Sources: [compiler-core/src/build/project_compiler.rs:62-70](), [compiler-cli/src/run.rs:106-127]()

### Build Pipeline Flow

The pipeline transitions from CLI argument parsing to dependency resolution and finally core compilation.

```mermaid
flowchart TB
    Start["'gleam build' command"]
    ParseArgs["Parse CLI arguments into<br/>'Options' struct"]
    
    subgraph "Dependency Phase (compiler-cli/src/dependencies.rs)"
        ReadConfig["Read 'gleam.toml'<br/>'PackageConfig'"]
        ResolveVersions["'dependency_manager.resolve_versions()'<br/>PubGrub algorithm"]
        DownloadPackages["'PackageFetcher::ensure_package_downloaded()'"]
        WriteManifest["Write 'manifest.toml'"]
    end
    
    subgraph "Compilation Phase (compiler-core/src/build/project_compiler.rs)"
        CreateCompiler["'ProjectCompiler::new()'"]
        CheckVersion["'check_gleam_version()'<br/>compiler-core/src/build/project_compiler.rs:213"]
        CompileDeps["'compile_dependencies()'<br/>compiler-core/src/build/project_compiler.rs:244"]
        CompileRoot["'compile_root_package()'<br/>compiler-core/src/build/project_compiler.rs:261"]
    end
    
    subgraph "Output Generation"
        CodeGen["Code generation<br/>Erlang .erl or JS .mjs"]
        WriteMetadata["Write module metadata<br/>.cache files"]
        CompileBeam["'beam_compiler::compile()'<br/>(Erlang target only)"]
    end
    
    Success["Build complete<br/>Return 'Built' struct"]
    
    Start --> ParseArgs
    ParseArgs --> ReadConfig
    ReadConfig --> ResolveVersions
    ResolveVersions --> DownloadPackages
    DownloadPackages --> WriteManifest
    
    WriteManifest --> CreateCompiler
    CreateCompiler --> CheckVersion
    CheckVersion --> CompileDeps
    CompileDeps --> CompileRoot
    
    CompileRoot --> CodeGen
    CodeGen --> WriteMetadata
    WriteMetadata --> CompileBeam
    CompileBeam --> Success
```

Sources: [compiler-cli/src/run.rs:71-129](), [compiler-core/src/build/project_compiler.rs:202-265](), [compiler-core/src/build/package_compiler.rs:138-159]()

## gleam run

The `run` command compiles the project and executes a main function. By default, it runs the `main` function from the root package's main module.

### Module Resolution

The `run` command determines which module to execute based on the `Which` enum and optional module path override:

| `Which` Variant | Default Module Path | Context |
|-----------|--------------|---------|
| `Which::Src` | `{root_config.name}` | Standard execution |
| `Which::Test` | `{root_config.name}_test` | Test execution |
| `Which::Dev` | `{root_config.name}_dev` | Dev-only execution |

Sources: [compiler-cli/src/run.rs:22-27](), [compiler-cli/src/run.rs:98-102]()

### Target-Specific Execution Logic

The `run` command maps to different system processes depending on the `Target` and `Runtime`.

```mermaid
graph TD
    subgraph "Run Dispatcher (compiler-cli/src/run.rs)"
        RunSetup["run::setup()"]
        TargetSelect{"Match 'target'"}
    end

    subgraph "Erlang Runtime"
        ErlCmd["'run_erlang_command()'<br/>compiler-cli/src/run.rs:163"]
        ErlExec["'erl -noshell -eval ...'"]
    end

    subgraph "JavaScript Runtimes"
        JSSelect{"Match 'runtime'"}
        NodeCmd["'run_javascript_node_command()'<br/>compiler-cli/src/run.rs:227"]
        DenoCmd["'run_javascript_deno_command()'<br/>compiler-cli/src/run.rs:268"]
        BunCmd["'run_javascript_bun_command()'<br/>compiler-cli/src/run.rs:203"]
    end

    RunSetup --> TargetSelect
    TargetSelect -->|Target::Erlang| ErlCmd
    ErlCmd --> ErlExec

    TargetSelect -->|Target::JavaScript| JSSelect
    JSSelect -->|Runtime::NodeJs| NodeCmd
    JSSelect -->|Runtime::Deno| DenoCmd
    JSSelect -->|Runtime::Bun| BunCmd
```

Sources: [compiler-cli/src/run.rs:137-160](), [compiler-cli/src/run.rs:163-201](), [compiler-cli/src/run.rs:203-225]()

### Erlang Execution Details
For Erlang, the CLI constructs an `erl` command that includes all package `ebin` directories in the code path using the `-pa` flag [compiler-cli/src/run.rs:172-177](). It then evaluates a call to the Gleam entrypoint: `{package}@@main:run({module})` [compiler-cli/src/run.rs:182-183]().

Sources: [compiler-cli/src/run.rs:163-201]()

### JavaScript Execution Details
For JavaScript, the CLI generates a temporary entrypoint file using `write_javascript_entrypoint` [compiler-cli/src/run.rs:210](). This file imports the target module and invokes its `main` function. The command then executes this file using the chosen engine such as `node`, `deno`, or `bun` [compiler-cli/src/run.rs:218-224]().

Sources: [compiler-cli/src/run.rs:203-273]()

## gleam test

The `test` command is a wrapper around `run` that specifically targets the test suite.

*   **Behavior**: It sets `Which` to `Which::Test` [compiler-cli/src/run.rs:25]().
*   **Module**: It defaults to running the `{package_name}_test` module [compiler-cli/src/run.rs:100]().
*   **Mode**: It typically runs in `Mode::Dev` to ensure test dependencies and test code are included in the build [compiler-cli/src/run.rs:116]().

Sources: [compiler-cli/src/run.rs:22-27](), [compiler-cli/src/run.rs:100](), [compiler-cli/src/run.rs:116]()

## gleam check

The `check` command is used for rapid feedback during development. It performs full type checking but skips the expensive code generation and bytecode compilation steps.

*   **Implementation**: It triggers a build where `codegen` is set to `Codegen::None`.
*   **Efficiency**: By skipping `Codegen::All`, it avoids writing `.erl` or `.mjs` files and calling external compilers like `erlc` [compiler-cli/src/docs.rs:97]().

Sources: [compiler-cli/src/docs.rs:91-102](), [compiler-core/src/build.rs:122-136]()

## Export and Shipment Commands

Beyond standard build/run, Gleam provides commands to prepare code for production environments.

*   **`gleam export erlang-shipment`**: Generates a self-contained directory containing `ebin`, `priv`, and `include` folders for all packages, along with POSIX and PowerShell entrypoint scripts [compiler-cli/src/export.rs:126-205]().
*   **`gleam export hex-tarball`**: Bundles the project into a `.tar` file suitable for publishing to Hex.pm [compiler-cli/src/export.rs:218-220]().
*   **`gleam export escript`**: Generates a single executable Erlang script (escript) for CLI applications [compiler-cli/src/export.rs:25-116]().

Sources: [compiler-cli/src/export.rs:25-116](), [compiler-cli/src/export.rs:126-205](), [compiler-cli/src/export.rs:218-220]()

---

# Page: Dependency Management Commands

# Dependency Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/cli.rs](compiler-cli/src/cli.rs)
- [compiler-cli/src/dependencies.rs](compiler-cli/src/dependencies.rs)
- [compiler-cli/src/dependencies/dependency_manager.rs](compiler-cli/src/dependencies/dependency_manager.rs)
- [compiler-cli/src/dependencies/tests.rs](compiler-cli/src/dependencies/tests.rs)
- [compiler-cli/src/fs/tests.rs](compiler-cli/src/fs/tests.rs)
- [compiler-cli/src/hex.rs](compiler-cli/src/hex.rs)
- [compiler-cli/src/hex/auth.rs](compiler-cli/src/hex/auth.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/build/telemetry.rs](compiler-core/src/build/telemetry.rs)
- [compiler-core/src/dependency.rs](compiler-core/src/dependency.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/docs/source_links.rs](compiler-core/src/docs/source_links.rs)
- [compiler-core/src/hex.rs](compiler-core/src/hex.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/manifest.rs](compiler-core/src/manifest.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [compiler-core/src/requirement.rs](compiler-core/src/requirement.rs)
- [compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap](compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap)
- [hexpm/src/lib.rs](hexpm/src/lib.rs)
- [hexpm/src/tests.rs](hexpm/src/tests.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [test/project_git_deps_path/test.sh](test/project_git_deps_path/test.sh)

</details>



This page documents the Gleam CLI commands for managing project dependencies: `gleam add`, `gleam remove`, `gleam update`, `gleam deps list`, `gleam deps tree`, and `gleam deps outdated`. These commands handle adding, updating, listing, and analyzing dependencies declared in `gleam.toml` and locked in `manifest.toml`.

For information about downloading dependencies during builds, see [Build and Run Commands](5.1). For publishing packages to Hex.pm, see [Publishing Packages](5.4).

## Command Overview

| Command | Purpose | Entry Point |
|---------|---------|-------------|
| `gleam add <package>[@version]` | Add a new dependency to `gleam.toml` | [compiler-cli/src/add.rs:16-100]() |
| `gleam remove <packages...>` | Remove dependencies from `gleam.toml` | [compiler-cli/src/remove.rs:6-68]() |
| `gleam update [packages...]` | Update all or specific dependencies | [compiler-cli/src/dependencies.rs:243-263]() |
| `gleam deps list` | Display all dependencies with versions | [compiler-cli/src/dependencies.rs:71-74]() |
| `gleam deps tree` | Show dependency tree structure | [compiler-cli/src/dependencies.rs:76-96]() |
| `gleam deps outdated` | Check for available updates | [compiler-cli/src/dependencies.rs:220-241]() |

Sources: [compiler-cli/src/dependencies.rs:1-263](), [compiler-cli/src/add.rs:1-100](), [compiler-cli/src/remove.rs:1-68]()

## Command Architecture

The dependency system bridges high-level CLI commands to the underlying `pubgrub` resolution engine and the Hex.pm API.

### Natural Language to Code Entity Space

This diagram maps user-facing concepts to the internal Rust modules and functions that implement them.

Title: Dependency Command Mapping
```mermaid
graph TB
    subgraph "User Command Space"
        UserAdd["'gleam add'"]
        UserUpdate["'gleam update'"]
        UserList["'gleam deps list'"]
    end

    subgraph "Code Entity Space"
        AddCmd["add::command()"]
        DepMgr["dependency_manager::DependencyManager"]
        ResolveVersions["dependency::resolve_versions()"]
        ManifestPkg["manifest::ManifestPackage"]
        HexDownloader["hex::Downloader"]
    end

    UserAdd --> AddCmd
    UserUpdate --> DepMgr
    UserList --> ManifestPkg
    AddCmd --> DepMgr
    DepMgr --> ResolveVersions
    DepMgr --> HexDownloader
```

Sources: [compiler-cli/src/dependencies.rs:71-116](), [compiler-cli/src/add.rs:16-100](), [compiler-core/src/dependency.rs:20-67](), [compiler-core/src/hex.rs:191-210]()

### Data Flow Diagram

Title: Dependency Data Flow
```mermaid
graph TB
    subgraph "CLI Entry Points"
        Add["add::command()"]
        Remove["remove::command()"]
        Update["dependencies::update()"]
        List["dependencies::list()"]
        Tree["dependencies::tree()"]
        Outdated["dependencies::outdated()"]
    end
    
    subgraph "Core Resolution"
        ResolveDownload["dependencies::resolve_and_download()"]
        DependencyManager["dependency_manager::DependencyManager"]
        DepResolver["dependency::resolve_versions()"]
        PubGrub["pubgrub::resolve()"]
    end
    
    subgraph "Package Sources"
        PackageFetcher["dependencies::PackageFetcher"]
        HexClient["http::HttpClient + hexpm"]
        GitDownload["dependencies::download_git_package()"]
        LocalPath["dependencies::provide_local_package()"]
    end
    
    subgraph "Manifest Management"
        ReadManifest["dependencies::get_manifest_details()"]
        WriteManifest["dependencies::write_manifest_to_disc()"]
        ManifestFile["manifest.toml"]
    end
    
    Add --> ResolveDownload
    Remove --> ResolveDownload
    Update --> ResolveDownload
    List --> ReadManifest
    Tree --> ReadManifest
    Outdated --> ReadManifest
    Outdated --> PackageFetcher
    
    ResolveDownload --> DependencyManager
    DependencyManager --> DepResolver
    DepResolver --> PubGrub
    DependencyManager --> PackageFetcher
    
    PackageFetcher --> HexClient
    PackageFetcher --> GitDownload
    PackageFetcher --> LocalPath
    
    DependencyManager --> ReadManifest
    DependencyManager --> WriteManifest
    WriteManifest --> ManifestFile
    ReadManifest --> ManifestFile
```

Sources: [compiler-cli/src/dependencies.rs:71-116](), [compiler-cli/src/add.rs:16-100](), [compiler-core/src/dependency.rs:20-67](), [compiler-cli/src/dependencies/dependency_manager.rs:48-75]()

## gleam add

The `gleam add` command adds a new dependency to the project's `gleam.toml` and resolves its version.

### Command Flow

Title: Gleam Add Implementation
```mermaid
flowchart TD
    Start["gleam add package@version"] --> ParseSpec["dependencies::parse_gleam_add_specifier()"]
    ParseSpec --> RootConfig["config::root_config()"]
    
    RootConfig --> Resolve["dependencies::resolve_and_download()"]
    
    Resolve --> DepManager["DependencyManagerConfig::into_dependency_manager()"]
    DepManager --> ResolvePub["dependency::resolve_versions() with PubGrub"]
    
    ResolvePub --> Download["download packages"]
    Download --> UpdateToml["Update gleam.toml with toml_edit"]
    UpdateToml --> UpdateManifest["Update manifest.toml"]
    UpdateManifest --> Success["Report added package"]
```

**Version Specifier Parsing**: The function `parse_gleam_add_specifier()` handles version syntax [compiler-cli/src/dependencies.rs:415-488]():

- `gleam add mypackage` → Uses constraint `>= 0.0.0` [compiler-cli/src/dependencies.rs:429-431]()
- `gleam add mypackage@1` → Uses constraint `>= 1.0.0 and < 2.0.0` [compiler-cli/src/dependencies.rs:438-442]()
- `gleam add mypackage@1.2` → Uses constraint `>= 1.2.0 and < 2.0.0` [compiler-cli/src/dependencies.rs:444-448]()
- `gleam add mypackage@1.2.3` → Uses exact constraint `1.2.3` [compiler-cli/src/dependencies.rs:450-453]()

**TOML Update Process**: The `add::command()` function uses `toml_edit::DocumentMut` to preserve formatting and comments while adding the new dependency [compiler-cli/src/add.rs:43-97](). It determines the correct section (`dependencies` or `dev_dependencies`) and inserts a version range locked to the major version (e.g., `>= 1.2.3 and < 2.0.0`) [compiler-cli/src/add.rs:62-90]().

Sources: [compiler-cli/src/add.rs:16-100](), [compiler-cli/src/dependencies.rs:415-488]()

## gleam remove

The `gleam remove` command removes one or more dependencies from the project's `gleam.toml` and updates the manifest.

**Removal Process**: The `remove::command()` function performs the following steps:

1. **Load Configuration**: Reads `gleam.toml` via `crate::config::root_config()` [compiler-cli/src/remove.rs:10]().
2. **Update TOML**: Uses `toml_edit` to remove entries from both `dependencies` and `dev_dependencies` sections [compiler-cli/src/remove.rs:24-52]().
3. **Resolve and Download**: Calls `dependencies::resolve_and_download()` to recalculate the dependency graph and update `manifest.toml` [compiler-cli/src/remove.rs:56-62]().
4. **Cleanup**: The `DependencyManager` handles removing build artifacts and cache files for packages no longer in the graph via `stale_package_remover` [compiler-cli/src/dependencies/dependency_manager.rs:267-338]().

Sources: [compiler-cli/src/remove.rs:6-68](), [compiler-cli/src/dependencies/dependency_manager.rs:267-338]()

## gleam update

The `gleam update` command refreshes dependency versions, either for all packages or specific ones.

**UseManifest Flag**: When updating all packages, `UseManifest::No` is passed to the `DependencyManager` [compiler-cli/src/dependencies.rs:248-251](). This tells the resolver to ignore the current `manifest.toml` and fetch the latest compatible versions. When updating specific packages, those packages are "unlocked" while others remain fixed [compiler-cli/src/dependencies.rs:253-261]().

**Major Version Warnings**: The system can check if any direct dependencies have major version updates available that are blocked by current constraints using `dependency::check_for_major_version_updates()` [compiler-core/src/dependency.rs:116-142]().

Sources: [compiler-cli/src/dependencies.rs:243-263](), [compiler-core/src/dependency.rs:116-142]()

## gleam deps list and tree

### List
The `gleam deps list` command displays all dependencies in a formatted table [compiler-cli/src/dependencies.rs:71-74](). It reads the manifest details and passes them to `list_manifest_packages()`, which uses `space_table()` for alignment [compiler-cli/src/dependencies.rs:118-130]().

### Tree
The `gleam deps tree` command visualizes the dependency tree using Unicode box-drawing characters [compiler-cli/src/dependencies.rs:56-61]().

Title: Dependency Tree Visualization Logic
```mermaid
graph TB
    TreeCmd["dependencies::tree()"] --> RootPkg["Initialize root ManifestPackage"]
    RootPkg --> BuildTree["dependencies::list_dependencies_tree()"]
    
    BuildTree --> Recursive["Recursive traversal"]
    Recursive --> Symbols["UTF8_SYMBOLS (│, ├, └, ─)"]
    Symbols --> Display["Output tree lines"]
```

**Options**:
- `--package`: Sets a specific package as the root of the tree [compiler-cli/src/dependencies.rs:140-141]().
- `--invert`: Shows what depends on a specific package [compiler-cli/src/dependencies.rs:142-144]().

Sources: [compiler-cli/src/dependencies.rs:76-218]()

## gleam deps outdated

The `gleam deps outdated` command checks for available package updates by comparing locked versions with the latest versions on Hex.pm.

**Implementation**: It uses `dependency::check_for_version_updates()` to find differences between the manifest and the registry [compiler-core/src/dependency.rs:146-163](). The results are then pretty-printed to the console [compiler-cli/src/dependencies.rs:220-241]().

Sources: [compiler-cli/src/dependencies.rs:220-241](), [compiler-core/src/dependency.rs:146-163]()

## Dependency Resolution with PubGrub

Gleam uses the PubGrub algorithm via the `pubgrub` crate to solve version constraints [compiler-core/src/dependency.rs:56-61]().

**Locked Versions**: The resolver respects versions currently stored in `manifest.toml` by treating them as hard requirements during normal builds [compiler-core/src/dependency.rs:182-201]().

**Exact Versions**: If a dependency requirement is an exact version (e.g., `== 1.2.3`), it is parsed and prioritized by the `DependencyProvider` [compiler-core/src/dependency.rs:166-178]().

Sources: [compiler-core/src/dependency.rs:20-67](), [compiler-core/src/dependency.rs:166-210]()

## Package Sources and Hex Integration

### Hex.pm
The `hex::Downloader` handles fetching tarballs from Hex.pm [compiler-core/src/hex.rs:191-210](). Tarballs are cached globally in `~/.cache/gleam/hex/hexpm/packages` [compiler-core/src/paths.rs:146-164]().

### Git and Local
- **Git**: Dependencies can be sourced from Git repositories, resolved to a specific commit hash in the manifest [compiler-core/src/manifest.rs:99-110]().
- **Local**: Path dependencies are supported for multi-package monorepos [compiler-core/src/manifest.rs:111-115]().

### Authentication
Commands that interact with Hex (like `gleam publish` or `gleam owner add`) use `HexAuthentication` to manage API keys and OAuth tokens [compiler-cli/src/hex/auth.rs:1-30](). Credentials are stored in the project's data directory or global cache [compiler-core/src/paths.rs:150-152]().

Sources: [compiler-core/src/hex.rs:191-210](), [compiler-core/src/paths.rs:146-173](), [compiler-cli/src/hex.rs:15-28]()

---

# Page: Project Creation

# Project Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)

</details>



## Purpose and Scope

This document describes the `gleam new` command, which creates new Gleam projects with the appropriate directory structure, configuration files, and initial source code. It covers project templates, name validation rules, and the file generation process.

For information about building existing projects, see [Build and Run Commands](). For package configuration details, see [Project Configuration]().

---

## Command Structure

The `gleam new` command creates a new Gleam project in a specified directory. The implementation is located in [compiler-cli/src/new.rs]().

### Command Options

The command accepts several options through the `NewOptions` struct defined in the CLI module:

| Option | Type | Description |
|--------|------|-------------|
| `project_root` | String | Directory path where the project will be created (defaults to project name) |
| `name` | Option<String> | Explicit project name (if not provided, derived from directory name) |
| `template` | Template | Project template to use (Lib, Erlang, JavaScript) |
| `skip_git` | bool | Skip Git repository initialization |
| `skip_github` | bool | Skip GitHub Actions workflow creation |

The `NewOptions` struct is passed to the `create()` function [compiler-cli/src/new.rs:269-270]() which coordinates the project creation process.

Sources: [compiler-cli/src/new.rs:47](), [compiler-cli/src/new.rs:269-270](), [compiler-cli/src/new/tests.rs:14-23]()

---

## Project Templates

Three templates are available via the `Template` enum [compiler-cli/src/new.rs:32-37]():

```mermaid
graph LR
    Template["Template Enum"]
    
    Template --> Lib["Lib<br/>(Default Library)"]
    Template --> Erlang["Erlang<br/>(Erlang Target)"]
    Template --> JavaScript["JavaScript<br/>(JavaScript Target)"]
    
    Lib --> DefaultTarget["No target specified<br/>in gleam.toml"]
    Erlang --> ErlangTarget["No target specified<br/>in gleam.toml"]
    JavaScript --> JSTarget["target = javascript<br/>in gleam.toml"]
```

**Diagram: Template Options and Target Configuration**

The primary difference between templates is the `target` field in `gleam.toml`:
- **Lib/Erlang**: No target field (defaults to Erlang runtime) [compiler-cli/src/new.rs:86-87]()
- **JavaScript**: Includes `target = "javascript"` [compiler-cli/src/new.rs:85]()

Sources: [compiler-cli/src/new.rs:32-37](), [compiler-cli/src/new.rs:84-87]()

---

## Project Structure

### Directory Layout

The `Creator` struct maintains the directory structure [compiler-cli/src/new.rs:40-49]():

```mermaid
graph TB
    Root["root/<br/>Project Root"]
    Src["src/<br/>Source Code"]
    Test["test/<br/>Test Files"]
    GitHub[".github/<br/>GitHub Config"]
    Workflows[".github/workflows/<br/>CI Workflows"]
    
    Root --> Src
    Root --> Test
    Root --> GitHub
    GitHub --> Workflows
```

**Diagram: Directory Structure Created by Creator Struct**

The directories are created in sequence [compiler-cli/src/new.rs:249-251]():

| Directory | Purpose | Conditional |
|-----------|---------|-------------|
| `root` | Project root directory | Always created |
| `src` | Source code files | Always created |
| `test` | Test files | Always created |
| `.github` | GitHub metadata | Created unless `skip_git` or `skip_github` |
| `.github/workflows` | CI workflow definitions | Created unless `skip_git` or `skip_github` |

Sources: [compiler-cli/src/new.rs:40-49](), [compiler-cli/src/new.rs:249-251]()

### Files Generated

The `FileToCreate` enum defines all files generated during project creation [compiler-cli/src/new.rs:51-59]():

```mermaid
graph TB
    subgraph AlwaysCreated["Always Created"]
        Readme["README.md<br/>Project documentation"]
        GleamToml["gleam.toml<br/>Package configuration"]
        SrcModule["src/name.gleam<br/>Main source module"]
        TestModule["test/name_test.gleam<br/>Test module"]
    end
    
    subgraph ConditionalFiles["Conditional Files"]
        Gitignore[".gitignore<br/>(unless skip_git)"]
        GithubCI[".github/workflows/test.yml<br/>(unless skip_git or skip_github)"]
    end
    
    CreatorRun["Creator::run()"] --> Readme
    CreatorRun --> GleamToml
    CreatorRun --> SrcModule
    CreatorRun --> TestModule
    CreatorRun --> Gitignore
    CreatorRun --> GithubCI
```

**Diagram: Files Generated by FileToCreate Enum**

Each file has a specific location and content template:

| File | Location Method | Content Method |
|------|----------------|----------------|
| README.md | [compiler-cli/src/new.rs:66]() | [compiler-cli/src/new.rs:90]() |
| .gitignore | [compiler-cli/src/new.rs:67]() | [compiler-cli/src/new.rs:91-98]() |
| src/{name}.gleam | [compiler-cli/src/new.rs:68-70]() | [compiler-cli/src/new.rs:100-107]() |
| test/{name}_test.gleam | [compiler-cli/src/new.rs:71-73]() | [compiler-cli/src/new.rs:109-125]() |
| gleam.toml | [compiler-cli/src/new.rs:74]() | [compiler-cli/src/new.rs:127-148]() |
| .github/workflows/test.yml | [compiler-cli/src/new.rs:75]() | [compiler-cli/src/new.rs:150-175]() |

Sources: [compiler-cli/src/new.rs:51-179]()

### Package Configuration

The generated `gleam.toml` includes [compiler-cli/src/new.rs:127-148]():

| Field | Value | Description |
|-------|-------|-------------|
| `name` | Project name | Package identifier |
| `version` | `"1.0.0"` | Initial semantic version |
| `target` | `"javascript"` (if JS template) | Target runtime (omitted for Erlang) |
| `dependencies.gleam_stdlib` | `">= 1.0.0 and < 2.0.0"` | Standard library requirement (const `GLEAM_STDLIB_REQUIREMENT` [compiler-cli/src/new.rs:21]()) |
| `dev_dependencies.gleeunit` | `">= 1.0.0 and < 2.0.0"` | Test framework requirement (const `GLEEUNIT_REQUIREMENT` [compiler-cli/src/new.rs:22]()) |

### CI Configuration

The GitHub Actions workflow template [compiler-cli/src/new.rs:150-175]() includes:

| Configuration | Value | Source |
|--------------|-------|--------|
| OTP Version | `"29"` | [compiler-cli/src/new.rs:23]() |
| Rebar3 Version | `"3"` | [compiler-cli/src/new.rs:24]() |
| Elixir Version | `"1"` | [compiler-cli/src/new.rs:25]() |

Sources: [compiler-cli/src/new.rs:21-25](), [compiler-cli/src/new.rs:127-175]()

---

## Name Validation

### Validation Flow

```mermaid
flowchart TD
    Start["get_valid_project_name()"] --> GetInitialName["Get initial name<br/>from arg or directory"]
    GetInitialName --> ValidateName["validate_name()"]
    
    ValidateName --> CheckPrefix{"Starts with<br/>gleam_ ?"}
    CheckPrefix -->|Yes| GleamPrefixError["InvalidProjectNameReason<br/>GleamPrefix"]
    CheckPrefix -->|No| CheckErlangReserved
    
    CheckErlangReserved{"Erlang<br/>reserved word?"}
    CheckErlangReserved -->|Yes| ErlangReservedError["InvalidProjectNameReason<br/>ErlangReservedWord"]
    CheckErlangReserved -->|No| CheckErlangStdLib
    
    CheckErlangStdLib{"Erlang stdlib<br/>module?"}
    CheckErlangStdLib -->|Yes| ErlangStdLibError["InvalidProjectNameReason<br/>ErlangStandardLibraryModule"]
    CheckErlangStdLib -->|No| CheckGleamReserved
    
    CheckGleamReserved{"Gleam<br/>keyword?"}
    CheckGleamReserved -->|Yes| GleamReservedError["InvalidProjectNameReason<br/>GleamReservedWord"]
    CheckGleamReserved -->|No| CheckGleamModule
    
    CheckGleamModule{"Name is<br/>gleam?"}
    CheckGleamModule -->|Yes| GleamModuleError["InvalidProjectNameReason<br/>GleamReservedModule"]
    CheckGleamModule -->|No| CheckFormat
    
    CheckFormat{"Matches regex<br/>a-z start, a-z0-9_ ?"}
    CheckFormat -->|Yes| Valid["Return OK"]
    CheckFormat -->|No| CheckCaseFormat
    
    CheckCaseFormat{"Has uppercase<br/>but valid format?"}
    CheckCaseFormat -->|Yes| NotLowercaseError["InvalidProjectNameReason<br/>FormatNotLowercase"]
    CheckCaseFormat -->|No| FormatError["InvalidProjectNameReason<br/>Format"]
    
    GleamPrefixError --> SuggestName["suggest_valid_name()"]
    ErlangReservedError --> SuggestName
    ErlangStdLibError --> SuggestName
    GleamReservedError --> SuggestName
    GleamModuleError --> SuggestName
    NotLowercaseError --> SuggestName
    FormatError --> SuggestName
    
    SuggestName --> HasSuggestion{"Has valid<br/>suggestion?"}
    HasSuggestion -->|Yes| PromptUser["Prompt user via<br/>confirm() function"]
    HasSuggestion -->|No| ReturnError["Return Error<br/>InvalidProjectName"]
    
    PromptUser --> UserAccepts{"User<br/>accepts?"}
    UserAccepts -->|Yes| ReturnSuggestion["Return suggested name<br/>as ProjectName"]
    UserAccepts -->|No| ReturnError
```

**Diagram: Name Validation Flow Through validate_name() and suggest_valid_name()**

Sources: [compiler-cli/src/new.rs:323-368] (assumed based on logic), [compiler-cli/src/new.rs:370-412] (assumed based on logic)

### Validation Rules

The `validate_name()` function enforces these rules:

| Rule | Check | Error Reason |
|------|-------|--------------|
| No `gleam_` prefix | `name.starts_with("gleam_")` | `GleamPrefix` |
| Not Erlang keyword | `erlang::is_erlang_reserved_word(name)` | `ErlangReservedWord` |
| Not Erlang stdlib module | `erlang::is_erlang_standard_library_module(name)` | `ErlangStandardLibraryModule` |
| Not Gleam keyword | `parse::lexer::str_to_keyword(name).is_some()` | `GleamReservedWord` |
| Not "gleam" itself | `name == "gleam"` | `GleamReservedModule` |
| Lowercase alphanumeric | Regex: `^[a-z][a-z0-9_]*$` | `Format` or `FormatNotLowercase` |

Sources: [compiler-cli/src/new.rs:6-10]() (Imports used for validation)

### Name Suggestion Rules

The `suggest_valid_name()` function provides automatic fixes:

| Invalid Reason | Suggestion Strategy | Example |
|----------------|---------------------|---------|
| `GleamPrefix` | Strip `"gleam_"` prefix | `gleam_project` → `project` |
| `ErlangReservedWord` | Append `"_app"` | `try` → `try_app` |
| `ErlangStandardLibraryModule` | Append `"_app"` | `erl_eval` → `erl_eval_app` |
| `GleamReservedWord` | Append `"_app"` | `assert` → `assert_app` |
| `GleamReservedModule` | Special handling for "gleam" | `gleam` → `app_gleam` |
| `FormatNotLowercase` | Convert to lowercase | `Project_Name` → `project_name` |
| `Format` | Replace non-alphanumeric with `_`, collapse consecutive `_` | `Pr0ject-n4me!` → `pr0ject_n4me_` |

The user is prompted to accept the suggestion using a confirmation function passed as a parameter. In production, this is `crate::cli::confirm` [compiler-cli/src/new.rs:215]().

Sources: [compiler-cli/src/new.rs:214-222]()

---

## Creation Process

### Execution Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant create as "create()"
    participant Creator as "Creator::new()"
    participant Validation as "get_valid_project_name()"
    participant run as "Creator::run()"
    participant FS as "crate::fs module"
    
    CLI->>create: NewOptions, version
    create->>Creator: NewOptions, version
    Creator->>Validation: name, project_root, confirm
    
    alt Name is invalid
        Validation->>Validation: suggest_valid_name()
        Validation->>CLI: Prompt via confirm()
        CLI->>Validation: User response
    end
    
    Validation-->>Creator: ProjectName
    Creator->>Creator: validate_root_folder()
    
    alt Files already exist
        Creator-->>create: Error::OutputFilesAlreadyExist
    end
    
    Creator-->>create: Creator instance
    create->>run: Execute creation
    
    run->>FS: mkdir(root)
    run->>FS: mkdir(src)
    run->>FS: mkdir(test)
    
    opt Not skip_git and not skip_github
        run->>FS: mkdir(.github)
        run->>FS: mkdir(.github/workflows)
    end
    
    opt Not skip_git
        run->>FS: git_init(root)
    end
    
    loop For each FileToCreate variant
        run->>run: file.location(creator)
        run->>run: file.contents(creator)
        opt Content is Some
            run->>FS: write(path, contents)
        end
    end
    
    run-->>create: Ok()
    create->>CLI: Print success message
```

**Diagram: Project Creation Sequence Through create() and Creator**

Sources: [compiler-cli/src/new.rs:214-246]() (Creator instantiation), [compiler-cli/src/new.rs:248-267]() (Creator::run execution)

### Step-by-Step Process

1. **Initialization** [compiler-cli/src/new.rs:214-246]():
   - Validate and determine project name via `get_valid_project_name()` [compiler-cli/src/new.rs:223-224]()
   - Resolve project root path [compiler-cli/src/new.rs:225]()
   - Construct directory paths for `src`, `test`, `.github`, and `.github/workflows` [compiler-cli/src/new.rs:227-231]()
   - Validate root folder for conflicts via `validate_root_folder()` [compiler-cli/src/new.rs:243]()

2. **Directory Creation** [compiler-cli/src/new.rs:249-251]():
   - Create `root`, `src`, and `test` directories using `crate::fs::mkdir()` [compiler-cli/src/new.rs:249-251]()

3. **Git Initialization** [compiler-cli/src/new.rs:253-255]():
   - Initialize Git repository unless `skip_git` is set [compiler-cli/src/new.rs:254]()

4. **File Generation** [compiler-cli/src/new.rs:257-267]():
   - Iterate through `FileToCreate` enum variants [compiler-cli/src/new.rs:258]()
   - Compute file path and generate content [compiler-cli/src/new.rs:259-260]()
   - Write files if content is available [compiler-cli/src/new.rs:262-265]()

Sources: [compiler-cli/src/new.rs:214-267]()

---

## Testing and Validation

### CI Integration

The project creation is tested in the CI pipeline [.github/workflows/ci.yaml:169-185]():

```mermaid
graph TB
    CI["CI Test: Test project generation"] --> CreateErlang["gleam run (test/project_erlang)"]
    CreateErlang --> Check["gleam check"]
    Check --> Test["gleam test"]
    
    Test --> Docs["gleam docs build"]
    Docs --> Export["gleam export erlang-shipment"]
    
    Export --> RunShipment["./build/erlang-shipment/entrypoint.sh run"]
```

**Diagram: CI Integration Test Flow for project validation**

The CI verifies:
- Project can be created and run successfully [.github/workflows/ci.yaml:171]()
- Generated project passes type checking [.github/workflows/ci.yaml:172]()
- Tests execute correctly [.github/workflows/ci.yaml:173]()
- Documentation can be generated [.github/workflows/ci.yaml:174]()
- Export functionality works [.github/workflows/ci.yaml:189]()

Sources: [.github/workflows/ci.yaml:169-201]()

### Test Cases

Key test scenarios in [compiler-cli/src/new/tests.rs]():

| Test | Purpose | File Reference |
|------|---------|----------------|
| `new()` | Basic project creation with all files | [compiler-cli/src/new/tests.rs:10-37]() |
| `new_with_default_template()` | Default (Erlang) template | [compiler-cli/src/new/tests.rs:40-67]() |
| `new_with_javascript_template()` | JavaScript template | [compiler-cli/src/new/tests.rs:70-97]() |
| `new_with_skip_git()` | Skip Git initialization | [compiler-cli/src/new/tests.rs:100-118]() |
| `new_with_skip_github()` | Skip GitHub Actions | [compiler-cli/src/new/tests.rs:121-142]() |
| `new_with_skip_git_and_github()` | Skip both | [compiler-cli/src/new/tests.rs:145-166]() |
| `invalid_path()` | Handle invalid project paths | [compiler-cli/src/new/tests.rs:169-186]() |
| `existing_directory_no_files()` | Allow creation in empty existing dir | [compiler-cli/src/new/tests.rs:209-230]() |

Sources: [compiler-cli/src/new/tests.rs]()

---

## Integration with Version Control

### Git Repository Initialization

When `skip_git` is false, the creator initializes a Git repository [compiler-cli/src/new.rs:253-255]():

```mermaid
flowchart LR
    CheckGit{"skip_git<br/>flag?"}
    CheckGit -->|false| CheckExisting["is_inside_git_work_tree()"]
    CheckGit -->|true| SkipGit["Skip git_init()"]
    
    CheckExisting --> IsInGit{"Already in<br/>Git repo?"}
    IsInGit -->|Yes| SkipInit["Skip git_init()<br/>avoid nested repos"]
    IsInGit -->|No| InitGit["crate::fs::git_init(root)"]
    
    InitGit --> CreateGitignore["FileToCreate::Gitignore<br/>generates .gitignore"]
    CreateGitignore --> Done["Complete"]
```

**Diagram: Git Initialization Logic in Creator::run()**

The `.gitignore` file [compiler-cli/src/new.rs:91-96]() excludes:
```
*.beam
*.ez
/build
erl_crash.dump
```

Sources: [compiler-cli/src/new.rs:91-96](), [compiler-cli/src/new.rs:253-255]()

### GitHub Actions Workflow

The generated CI workflow [compiler-cli/src/new.rs:150-175]() includes:

| Step | Command | Purpose |
|------|---------|---------|
| `setup-beam` | Install OTP 29, Gleam, Rebar3 | Set up Erlang environment [compiler-cli/src/new.rs:165-170]() |
| `gleam deps download` | Download dependencies | Fetch packages [compiler-cli/src/new.rs:171]() |
| `gleam test` | Run tests | Verify functionality [compiler-cli/src/new.rs:172]() |
| `gleam format --check` | Check formatting | Enforce code style [compiler-cli/src/new.rs:173]() |

The workflow runs on:
- Push to `master` or `main` branches [compiler-cli/src/new.rs:154-157]()
- Pull requests [compiler-cli/src/new.rs:158]()

Sources: [compiler-cli/src/new.rs:150-175]()

---

# Page: Publishing Packages

# Publishing Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/cli.rs](compiler-cli/src/cli.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/dependencies.rs](compiler-cli/src/dependencies.rs)
- [compiler-cli/src/dependencies/dependency_manager.rs](compiler-cli/src/dependencies/dependency_manager.rs)
- [compiler-cli/src/dependencies/tests.rs](compiler-cli/src/dependencies/tests.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/fs/tests.rs](compiler-cli/src/fs/tests.rs)
- [compiler-cli/src/hex.rs](compiler-cli/src/hex.rs)
- [compiler-cli/src/hex/auth.rs](compiler-cli/src/hex/auth.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/build/telemetry.rs](compiler-core/src/build/telemetry.rs)
- [compiler-core/src/dependency.rs](compiler-core/src/dependency.rs)
- [compiler-core/src/docs/source_links.rs](compiler-core/src/docs/source_links.rs)
- [compiler-core/src/hex.rs](compiler-core/src/hex.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/manifest.rs](compiler-core/src/manifest.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-core/src/requirement.rs](compiler-core/src/requirement.rs)
- [compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap](compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [hexpm/src/lib.rs](hexpm/src/lib.rs)
- [hexpm/src/tests.rs](hexpm/src/tests.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)
- [test/project_git_deps_path/test.sh](test/project_git_deps_path/test.sh)

</details>



## Purpose and Scope

This document describes the `gleam publish` command and its implementation for publishing Gleam packages to [Hex.pm](https://hex.pm). It covers package validation, tarball creation, documentation generation, and the Hex.pm API integration.

For information about downloading and managing dependencies, see [Dependency Management Commands](5.2). For documentation generation outside of publishing, see [Documentation Generation](5.5).

## Publishing Workflow

The `gleam publish` command orchestrates a multi-stage process that validates, builds, and uploads packages to Hex.pm along with their documentation.

**Publishing Pipeline**

```mermaid
flowchart TD
    Start["gleam publish"] --> LoadConfig["Load PackageConfig<br/>from gleam.toml"]
    LoadConfig --> Validate["Validation Checks"]
    
    Validate --> PrefixCheck{"check_for_gleam_prefix()"}
    PrefixCheck -->|"gleam_* prefix"| CoreTeamPassword["Prompt for<br/>core team password"]
    CoreTeamPassword -->|"Incorrect"| Abort1["Abort"]
    CoreTeamPassword -->|"Correct"| VersionCheck
    PrefixCheck -->|"No prefix"| VersionCheck
    
    VersionCheck{"check_for_version_zero()"}
    VersionCheck -->|"v0.x.x"| WarnVersion["Warn about<br/>semver limitations"]
    WarnVersion --> RepoCheck
    VersionCheck -->|">= v1.0.0"| RepoCheck
    
    RepoCheck{"check_repo_url()"}
    RepoCheck -->|"Invalid URL"| WarnRepo["Warn and confirm"]
    WarnRepo --> BuildTarball
    RepoCheck -->|"Valid URL"| BuildTarball
    
    BuildTarball["do_build_hex_tarball()"] --> ConfigCheck{"description & licenses<br/>present?"}
    ConfigCheck -->|"No"| Abort2["Error:<br/>MissingHexPublishFields"]
    ConfigCheck -->|"Yes"| CompileProject
    
    CompileProject["Build in Prod mode"] --> ContentChecks["Content Validation"]
    
    ContentChecks --> TodoCheck{"Contains todo?"}
    TodoCheck -->|"Yes"| Abort3["Error:<br/>CannotPublishTodo"]
    TodoCheck -->|"No"| EchoCheck
    
    EchoCheck{"Contains echo?"}
    EchoCheck -->|"Yes"| Abort4["Error:<br/>CannotPublishEcho"]
    EchoCheck -->|"No"| EmptyCheck
    
    EmptyCheck{"Empty modules?"}
    EmptyCheck -->|"Yes"| Abort5["Error:<br/>CannotPublishEmptyModules"]
    EmptyCheck -->|"No"| SquatCheck
    
    SquatCheck["check_for_name_squatting()"] --> MainCheck["check_for_default_main()"]
    MainCheck --> MultiModCheck["check_for_multiple_top_level_modules()"]
    
    MultiModCheck --> CreateTarball["Create tarball:<br/>VERSION, metadata.config,<br/>contents.tar.gz, CHECKSUM"]
    CreateTarball --> BuildDocs["docs::build_documentation()"]
    
    BuildDocs --> Confirm["User confirmation"]
    Confirm -->|"No"| Abort6["Abort"]
    Confirm -->|"Yes"| GetApiKey
    
    GetApiKey["HexAuthentication<br/>get_or_create_api_credentials()"] --> UploadPackage["hex::publish_package()"]
    UploadPackage --> UploadDocs["hex::publish_documentation()"]
    UploadDocs --> Success["Success!<br/>Print hex.pm URL"]
```

**Sources:**
- [compiler-cli/src/publish.rs:30-143]()
- [compiler-cli/src/publish.rs:356-518]()
- [compiler-cli/src/publish.rs:520-531]()

## Entry Point and Command Structure

The `command()` function at [compiler-cli/src/publish.rs:30-143]() is the main entry point, invoked by the CLI parser.

```bash
gleam publish [--replace] [--yes]
```

| Flag | Description |
|------|-------------|
| `--replace` | Replace an existing package version (requires special permissions) |
| `--yes` / `-i-am-sure` | Skip confirmation prompts |

**Sources:**
- [compiler-cli/src/publish.rs:30-143]()

## Package Validation Checks

The publishing process enforces strict validation rules to ensure package quality and prevent namespace pollution.

**Validation Check Flow**

```mermaid
flowchart LR
    subgraph "Pre-Build Checks"
        A["check_for_gleam_prefix()<br/>line 323-340"] --> B["check_for_version_zero()<br/>line 300-321"]
        B --> C["check_repo_url()<br/>line 275-298"]
        C --> RM["check_for_invalid_readme()<br/>line 145-182"]
    end
    
    subgraph "Config Validation"
        D["check_config_for_publishing()<br/>line 520-531"]
    end
    
    subgraph "Post-Build Checks"
        E["check_for_name_squatting()<br/>line 184-218"]
        F["check_for_multiple_top_level_modules()<br/>line 235-273"]
        G["check_for_default_main()<br/>line 222-233"]
        H["Todo/Echo Detection<br/>line 426-449"]
        I["Empty Module Detection<br/>line 451-474"]
    end
    
    RM --> D
    D --> Build["Build Package"]
    Build --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### Name Prefix Validation
The `check_for_gleam_prefix()` function at [compiler-cli/src/publish.rs:323-340]() prevents unauthorized use of the `gleam_` prefix:
- Packages starting with `gleam_` require the core team password: `"Trans rights are human rights"` ([compiler-cli/src/publish.rs:28]()).
- Exception: Packages starting with `gleam_community_` are allowed.

### Version Zero Warning
The `check_for_version_zero()` function at [compiler-cli/src/publish.rs:300-321]() warns when publishing versions below `1.0.0`:
- Semantic versioning doesn't apply to `0.x.x` releases.
- Users are not protected from breaking changes.
- Requires explicit confirmation.

### README Validation
The `check_for_invalid_readme()` function at [compiler-cli/src/publish.rs:145-182]() ensures a valid README exists:
- Rejects if the README is missing, empty, or still contains the default template generated by `gleam new` ([compiler-cli/src/publish.rs:174-179]()).

### Name Squatting Prevention
The `check_for_name_squatting()` function at [compiler-cli/src/publish.rs:184-218]() prevents minimal placeholder packages:
- Rejects packages with only 1 module, ≤1 dependency, and ≤2 definitions ([compiler-cli/src/publish.rs:185-199]()).
- Rejects if the `main` function body consists only of a `println` call ([compiler-cli/src/publish.rs:211-215]()).

### Default Main Function Check
The `check_for_default_main()` function at [compiler-cli/src/publish.rs:222-233]() prevents accidental publishing of template code:
- Detects `main` functions that lack documentation and match the default template generated by `gleam new`.

### Content Validation
Post-build validation at [compiler-cli/src/publish.rs:426-474]() checks for unfinished code:
- **Todo Detection**: Rejects modules containing `todo` expressions.
- **Echo Detection**: Rejects modules containing `echo` expressions.
- **Empty Modules**: Rejects modules with no exported values or types.

**Sources:**
- [compiler-cli/src/publish.rs:145-218]()
- [compiler-cli/src/publish.rs:222-340]()
- [compiler-cli/src/publish.rs:426-474]()

## Configuration Requirements

The `check_config_for_publishing()` function at [compiler-cli/src/publish.rs:520-531]() validates required fields in `gleam.toml`:
- `description`: Must be present and non-empty.
- `licences`: Must be present and contain at least one valid license.

**Sources:**
- [compiler-cli/src/publish.rs:520-531]()

## Hex Tarball Creation

The `do_build_hex_tarball()` function at [compiler-cli/src/publish.rs:356-518]() creates the package tarball following Hex specification version 3.

**Tarball Structure**

```mermaid
flowchart TD
    Root["Package Tarball<br/>(gzipped tar)"] --> Version["VERSION<br/>Contains: '3'"]
    Root --> Metadata["metadata.config<br/>(Erlang term format)"]
    Root --> Contents["contents.tar.gz<br/>(nested gzipped tar)"]
    Root --> Checksum["CHECKSUM<br/>(SHA256)"]
    
    Metadata --> MetaFields["name, version, description<br/>licenses, links<br/>requirements, build_tools<br/>files"]
    
    Contents --> SrcFiles["Source Files<br/>src/**/*.gleam"]
    Contents --> NativeFiles["Native FFI<br/>src/**/*.{erl,ex,mjs}"]
    Contents --> PrivFiles["priv/**/*"]
    Contents --> Docs["README, LICENSE,<br/>gleam.toml"]
    Contents --> GenFiles["Generated Files<br/>(Erlang target only)"]
    
    GenFiles --> ErlModules["src/*.erl<br/>(compiled modules)"]
    GenFiles --> AppFile["src/package.app.src"]
    GenFiles --> Headers["include/*.hrl<br/>(record headers)"]
    
    Checksum --> HashInput["SHA256 of:<br/>VERSION bytes +<br/>metadata bytes +<br/>contents bytes"]
```

### Version and Checksum
The tarball uses Hex package format version 3 ([compiler-cli/src/publish.rs:488]()). The checksum is calculated by hashing the concatenation of the version string, metadata, and the inner contents tarball ([compiler-cli/src/publish.rs:492-497]()).

### Metadata Configuration
The `metadata_config()` function at [compiler-cli/src/publish.rs:533-578]() generates Erlang term format metadata. Dependencies must be Hex packages; local path or Git dependencies cause a `PublishNonHexDependencies` error ([compiler-cli/src/publish.rs:554-558]()).

### Contents Tarball
The `contents_tarball()` function at [compiler-cli/src/publish.rs:580-598]() creates the nested contents archive, including:
- **Source Files**: Collected by `project_files()` at [compiler-cli/src/publish.rs:600-628]().
- **Generated Files**: For Erlang targets, `generated_erlang_files()` at [compiler-cli/src/publish.rs:631-670]() includes compiled `.erl` files and `.app.src` files.

**Sources:**
- [compiler-cli/src/publish.rs:488-497]()
- [compiler-cli/src/publish.rs:533-670]()

## Hex.pm API Integration

The integration uses the `hexpm` crate and is implemented in [compiler-core/src/hex.rs]() and [compiler-cli/src/hex.rs]().

### Authentication
The `HexAuthentication` struct manages credentials:
- It attempts to find or create API credentials ([compiler-cli/src/publish.rs:90-91]()).
- Supports OAuth-based login and storage in local configuration files.
- Prompts for two-factor authentication codes via `write_credentials` ([compiler-cli/src/publish.rs:92]()).

### Package and Documentation Upload
The `publish_package` function at [compiler-core/src/hex.rs:35-73]() performs the actual HTTP request to Hex.pm. Documentation is similarly uploaded using `publish_documentation` ([compiler-cli/src/publish.rs:106-113]()).

**Sources:**
- [compiler-core/src/hex.rs:35-73]()
- [compiler-cli/src/publish.rs:90-113]()

## Git Tag Suggestion

After successful publication, the command suggests creating a Git tag at [compiler-cli/src/publish.rs:120-141]():
- It checks if a `.git` directory exists and if a tag for the current version already exists ([compiler-cli/src/publish.rs:123-128]()).
- If missing, it prints the specific `git tag` and `git push` commands to ensure source code links in documentation remain functional ([compiler-cli/src/publish.rs:130-140]()).

**Sources:**
- [compiler-cli/src/publish.rs:120-141]()

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-core/src/config.rs](compiler-core/src/config.rs)
- [compiler-core/src/docs.rs](compiler-core/src/docs.rs)
- [compiler-core/src/docs/printer.rs](compiler-core/src/docs/printer.rs)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__canonical_link.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__canonical_link.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__discarded_arguments_are_not_shown.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__discarded_arguments_are_not_shown.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__docs_of_a_type_constructor_are_not_used_by_the_following_function.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__docs_of_a_type_constructor_are_not_used_by_the_following_function.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__hello_docs.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__hello_docs.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_definitions_are_not_included.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_definitions_are_not_included.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_different_module.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_different_module.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter_colours.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__internal_type_reexport_in_same_module_as_parameter_colours.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__long_function_wrapping.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__long_function_wrapping.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__markdown_code_from_function_comment_is_trimmed.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__markdown_code_from_function_comment_is_trimmed.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__markdown_code_from_module_comment_is_trimmed.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__markdown_code_from_module_comment_is_trimmed.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__markdown_code_from_standalone_pages_is_not_trimmed.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__markdown_code_from_standalone_pages_is_not_trimmed.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__no_hex_publish.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__no_hex_publish.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__public_type_reexport_in_different_internal_module.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__public_type_reexport_in_different_internal_module.snap)
- [compiler-core/src/docs/snapshots/gleam_core__docs__tests__tables.snap](compiler-core/src/docs/snapshots/gleam_core__docs__tests__tables.snap)
- [compiler-core/src/docs/tests.rs](compiler-core/src/docs/tests.rs)
- [compiler-core/templates/docs-css/index.css](compiler-core/templates/docs-css/index.css)
- [compiler-core/templates/docs-fonts/ubuntu-mono-v15-regular-box.woff2](compiler-core/templates/docs-fonts/ubuntu-mono-v15-regular-box.woff2)
- [compiler-core/templates/documentation_layout.html](compiler-core/templates/documentation_layout.html)
- [compiler-core/templates/documentation_module.html](compiler-core/templates/documentation_module.html)
- [compiler-core/templates/documentation_page.html](compiler-core/templates/documentation_page.html)

</details>



The Gleam documentation generation system transforms Gleam source code and Markdown files into browsable HTML documentation. The `gleam docs` command invokes this system to generate documentation that can be viewed locally or published to HexDocs.

## Command Usage

The documentation generation system is invoked via the `gleam docs` command, which performs the following technical steps:
- Compiles all modules in the project using the `PackageCompiler` [compiler-core/src/docs/tests.rs:76-91]().
- Attaches documentation and module comments to the resulting modules [compiler-core/src/docs/tests.rs:93-95]().
- Extracts type information and documentation comments from the `TypedModule` AST.
- Generates HTML files for each module via `generate_html` [compiler-core/src/docs.rs:68-72]().
- Creates a search index for the documentation site [compiler-core/src/docs.rs:136-148]().
- Outputs files to `build/dev/docs/` or `build/prod/docs/`.

Sources: [compiler-core/src/docs.rs:68-72](), [compiler-core/src/docs/tests.rs:76-95](), [compiler-core/src/docs.rs:136-148]()

## System Architecture

Title: Documentation Generation Pipeline

```mermaid
flowchart TD
    CLI["gleam docs command"]
    Build["PackageCompiler\n(compiler-core/src/build.rs)"]
    Config["PackageConfig\n(compiler-core/src/config.rs)"]
    Modules["Vec<Module>\n(compiler-core/src/build.rs)"]
    
    CLI --> Build
    Build --> Modules
    Config --> DocGen["generate_html()\n(compiler-core/src/docs.rs)"]
    Modules --> DocGen
    
    DocGen --> Filter["is_internal_module()\n(compiler-core/src/config.rs)"]
    DocGen --> SourceLinker["SourceLinker::new()\n(compiler-core/src/docs/source_links.rs)"]
    DocGen --> Printer["Printer::new()\n(compiler-core/src/docs/printer.rs)"]
    
    Printer --> TypeDefs["type_definitions()"]
    Printer --> ValueDefs["value_definitions()"]
    
    DocGen --> PageTemplate["PageTemplate\n(compiler-core/src/docs.rs)"]
    DocGen --> SearchData["SearchData JSON\n(compiler-core/src/docs.rs)"]
    
    PageTemplate --> OutputFiles["Vec<OutputFile>"]
    SearchData --> OutputFiles
    
    OutputFiles --> BuildDir["build/dev/docs/"]
```

The core function `generate_html()` at [compiler-core/src/docs.rs:68-419]() orchestrates the process. It consumes a `DocumentationConfig` struct [compiler-core/src/docs.rs:59-66]() which contains the `PackageConfig`, analyzed modules, and metadata like `rendering_timestamp`.

Sources: [compiler-core/src/docs.rs:59-66](), [compiler-core/src/docs.rs:68-419](), [compiler-core/src/config.rs:144-188]()

## Configuration

Documentation generation is controlled by the `PackageConfig` struct, deserialized from `gleam.toml` [compiler-core/src/config.rs:144-188]().

### Documentation Pages

Users can define custom Markdown pages in `gleam.toml`. These are represented by the `DocsPage` struct [compiler-core/src/config.rs:847-858]().
- `title`: Displayed in the sidebar.
- `path`: The target HTML filename.
- `source`: The local path to the `.md` file.

Sources: [compiler-core/src/config.rs:847-858]()

### Internal Modules

Modules can be excluded from documentation using glob patterns in the `internal_modules` field [compiler-core/src/config.rs:187-188](). The `PackageConfig::is_internal_module` function [compiler-core/src/config.rs:272-295]() checks module names against these patterns. If no patterns are provided, it defaults to excluding modules named `internal` or under the `internal/` namespace.

Title: Internal Module Filtering Logic

```mermaid
flowchart TD
    Module["Module::name"]
    Config["PackageConfig"]
    
    Module --> IsInternal["is_internal_module()"]
    Config --> IsInternal
    
    IsInternal --> Patterns{"internal_modules\nconfigured?"}
    Patterns -->|Yes| Custom["Use GlobSetBuilder"]
    Patterns -->|No| Default["Default: package/internal\npackage/internal/*"]
    
    Custom --> Match{"Match?"}
    Default --> Match
    
    Match -->|Yes| Filtered["Filtered out in\ngenerate_html()"]
    Match -->|No| Rendered["Included in\nmodules_links"]
```

Sources: [compiler-core/src/config.rs:272-295](), [compiler-core/src/docs.rs:82-85]()

## Documentation Generation Process

### Main Generation Flow

The `generate_html` function [compiler-core/src/docs.rs:68-419]() iterates through both static pages and compiled modules to produce a `Vec<OutputFile>`.

1.  **Page Generation**: Iterates through `docs_pages`, reads Markdown from disk via `FileSystemReader`, and renders it using `PageTemplate` [compiler-core/src/docs.rs:151-195]().
2.  **Module Generation**: Iterates through modules where `module.origin.is_src()` and are not internal [compiler-core/src/docs.rs:82-85]().

Sources: [compiler-core/src/docs.rs:151-198]()

### Module Documentation Extraction

For each module, the system performs the following steps:

1.  **Source Linking**: Initializes a `SourceLinker` [compiler-core/src/docs/source_links.rs:17-91]() to generate URLs to the source code repository. It resolves line numbers and file paths to create "View Source" links [compiler-core/src/docs.rs:203]().
2.  **Code Printing**: Uses the `Printer` [compiler-core/src/docs/printer.rs:64-79]() to convert typed AST definitions into formatted Gleam code snippets.
    - `type_definitions()`: Extracts public custom types and type aliases [compiler-core/src/docs/printer.rs:89-198]().
    - `value_definitions()`: Extracts public functions and constants [compiler-core/src/docs/printer.rs:202-205]().
3.  **Markdown Rendering**: Module-level documentation and doc-comments are rendered via `render_markdown` [compiler-core/src/docs.rs:206-207]().

Sources: [compiler-core/src/docs.rs:198-252](), [compiler-core/src/docs/printer.rs:89-205](), [compiler-core/src/docs/source_links.rs:17-91]()

### Search Index Generation

A `search-data.json` file is produced to enable client-side search. The data is structured into `SearchItem` entries [compiler-core/src/docs.rs:688-706]().

| SearchItem Field | Purpose |
| :--- | :--- |
| `type_` | Category: `Module`, `Type`, `Value`, or `Page` [compiler-core/src/docs.rs:672-677]() |
| `title` | The name of the entity (e.g., function name) [compiler-core/src/docs.rs:693]() |
| `content` | The documentation text and synonyms for indexing [compiler-core/src/docs.rs:695]() |
| `reference` | The HTML anchor or file path (e.g., `my_mod.html#my_func`) [compiler-core/src/docs.rs:697]() |

Title: Search Index Construction Data Flow

```mermaid
flowchart LR
    AST["TypedModule AST"]
    Pages["Markdown Files"]
    
    AST --> S_Mod["search_item_for_module()"]
    AST --> S_Type["search_item_for_type()"]
    AST --> S_Val["search_item_for_value()"]
    Pages --> S_Page["search_item_for_page()"]
    
    S_Mod & S_Type & S_Val & S_Page --> Collector["search_items: Vec<SearchItem>"]
    Collector --> SearchData["SearchData struct\n(compiler-core/src/docs.rs)"]
    SearchData --> JSON["serde_json::to_string()"]
```

Sources: [compiler-core/src/docs.rs:421-487](), [compiler-core/src/docs.rs:680-723](), [compiler-core/src/docs.rs:672-677]()

## Templates and Styling

The system uses the `Askama` template engine. The primary templates are located in `compiler-core/templates/`:
- `documentation_layout.html`: The skeleton including the `<head>`, sidebar, and search bar [compiler-core/templates/documentation_layout.html:1-198]().
- `documentation_module.html`: Renders the specific content for a Gleam module, including Types, Values, and Constructors [compiler-core/templates/documentation_module.html:1-133]().
- `documentation_page.html`: Renders standalone Markdown pages.

The visual style is defined in `index.css` [compiler-core/templates/docs-css/index.css:1-280](), which includes custom fonts like "Karla" and "Ubuntu Mono" [compiler-core/templates/docs-css/index.css:6-114]().

Sources: [compiler-core/templates/documentation_layout.html:1-198](), [compiler-core/templates/documentation_module.html:1-133](), [compiler-core/templates/docs-css/index.css:1-280]()

## Client-Side Features

### Theme and Persistence
The documentation site includes a JavaScript-based theme switcher (light/dark) [compiler-core/templates/documentation_layout.html:45-103](). Theme preferences and code snippet wrapping ("prewrap") are persisted in `localStorage` [compiler-core/templates/documentation_layout.html:109-140]().

### Syntax Highlighting
Code blocks are rendered with `hljs` classes to support syntax highlighting [compiler-core/templates/documentation_module.html:62](). The system switches between `atom-one-light` and `atom-one-dark` based on the selected theme [compiler-core/templates/documentation_layout.html:71-84]().

Sources: [compiler-core/templates/documentation_layout.html:45-140](), [compiler-core/templates/documentation_module.html:62-126]()

---

# Page: Format and Export Commands

# Format and Export Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/package_interface.rs](compiler-core/src/package_interface.rs)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__generic_function.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__generic_function.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__imported_aliased_type_keeps_original_name.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__imported_aliased_type_keeps_original_name.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__imported_type.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__imported_type.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__internal_modules_are_not_exported.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__internal_modules_are_not_exported.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__multiple_type_variables.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__multiple_type_variables.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__opaque_constructors_are_not_exposed.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__opaque_constructors_are_not_exposed.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__package_documentation_is_included.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__package_documentation_is_included.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__prelude_types.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__prelude_types.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__private_definitions_are_not_included.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__private_definitions_are_not_included.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__type_aliases.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__type_aliases.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__type_constructors.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__type_constructors.snap)
- [compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__type_definition.snap](compiler-core/src/package_interface/snapshots/gleam_core__package_interface__tests__type_definition.snap)
- [compiler-core/src/package_interface/tests.rs](compiler-core/src/package_interface/tests.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [format/src/lib.rs](format/src/lib.rs)
- [format/src/tests.rs](format/src/tests.rs)
- [format/src/tests/asignments.rs](format/src/tests/asignments.rs)
- [format/src/tests/binary_operators.rs](format/src/tests/binary_operators.rs)
- [format/src/tests/bit_array.rs](format/src/tests/bit_array.rs)
- [format/src/tests/guards.rs](format/src/tests/guards.rs)
- [format/src/tests/imports.rs](format/src/tests/imports.rs)
- [format/src/tests/lists.rs](format/src/tests/lists.rs)
- [format/src/tests/tuple.rs](format/src/tests/tuple.rs)
- [test-commands/cases/escript_ok/.gitignore](test-commands/cases/escript_ok/.gitignore)
- [test-commands/cases/escript_with_dependency/.gitignore](test-commands/cases/escript_with_dependency/.gitignore)
- [test-commands/cases/escript_with_dependency/gleam.toml](test-commands/cases/escript_with_dependency/gleam.toml)
- [test-commands/cases/escript_with_dependency/src/escript_with_dependency.gleam](test-commands/cases/escript_with_dependency/src/escript_with_dependency.gleam)
- [test-commands/src/tests.rs](test-commands/src/tests.rs)
- [test-output/.gitignore](test-output/.gitignore)
- [test-output/src/lib.rs](test-output/src/lib.rs)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)

</details>



This page documents the `gleam format` and `gleam export` commands, which provide code formatting and various artifact export capabilities. For information about the build and run commands, see [Build and Run Commands](#5.1). For details on publishing packages to Hex.pm, see [Publishing Packages](#5.4).

## Purpose and Scope

The format command automatically reformats Gleam source code according to the project's style conventions. The export commands generate various deployment and metadata artifacts:
- **erlang-shipment**: Precompiled Erlang deployment package for server environments.
- **escript**: Single-file executable Erlang archive.
- **hex-tarball**: Package tarball for Hex.pm distribution.
- **package-interface**: JSON module interface metadata for tooling.
- **javascript-prelude / typescript-prelude**: The Gleam runtime support code.

These commands leverage the core compilation infrastructure and the `ProjectPaths` utility to manage build artifacts.

---

## Format Command

### Overview

The `gleam format` command reformats Gleam source files using the built-in pretty printer. It can format individual files or entire projects, with options to check formatting without modifying files.

**Command Flow Diagram**

```mermaid
flowchart TD
    User["User executes<br/>gleam format"]
    Parse["Parse CLI arguments<br/>files, check mode"]
    Discover["Discover .gleam files<br/>fs::gleam_files"]
    Read["Read source files"]
    Format["Pretty print AST<br/>gleam_core::format::Formatter"]
    Check{"Check mode?"}
    Compare["Compare with original"]
    Write["Write formatted code"]
    Report["Report changes/errors"]
    
    User --> Parse
    Parse --> Discover
    Discover --> Read
    Read --> Format
    Format --> Check
    Check -->|Yes| Compare
    Check -->|No| Write
    Compare --> Report
    Write --> Report
```

Sources: [compiler-cli/src/lib.rs:241-262](), [format/src/lib.rs:1-20]()

### Implementation

The format command operates by:

1.  **File Discovery**: Uses `fs::gleam_files()` to recursively find all `.gleam` files in the specified directories.
2.  **Parsing**: Parses each file into an untyped AST.
3.  **Pretty Printing**: Applies the `Formatter` to generate canonical formatted output.
4.  **Writing/Checking**: Either writes the formatted code back or compares it with the original for verification.

The formatter preserves comments and applies consistent indentation and line breaking rules. The underlying formatting system is documented in [Code Formatting](#2.6).

| Mode | Behavior |
| :--- | :--- |
| Default | Reformats files in place. |
| `--check` | Verifies formatting without modification; exits with error if files are unformatted. |
| `--stdin` | Formats stdin and outputs to stdout. |

Sources: [compiler-cli/src/lib.rs:241-262](), [compiler-cli/src/fs.rs:405-421]()

---

## Export Commands

The `gleam export` command provides several modes for different deployment and distribution scenarios.

### Export Types Comparison

| Export Type | Target | Output | Use Case |
| :--- | :--- | :--- | :--- |
| `erlang-shipment` | Erlang | Compiled BEAM + scripts | Server deployment |
| `escript` | Erlang | Single executable file | CLI tools |
| `hex-tarball` | Any | Compressed package | Hex.pm publishing |
| `package-interface` | Any | JSON metadata | IDE/tooling integration |
| `javascript-prelude` | JS | JS Source | Bundling Gleam runtime |

Sources: [compiler-cli/src/export.rs:25-216]()

---

## Erlang Shipment Export

### Purpose

The `gleam export erlang-shipment` command creates a self-contained Erlang deployment package. This includes compiled BEAM bytecode and entrypoint scripts to start the application without the Gleam compiler present.

**Erlang Shipment Structure Diagram**

```mermaid
flowchart TB
    subgraph Input["Project Structure"]
        Src["src/*.gleam"]
        Deps["build/packages/*"]
    end
    
    subgraph Compile["Compilation Phase"]
        Build["crate::build::main<br/>Mode::Prod, Target::Erlang"]
    end
    
    subgraph Output["Shipment Directory"]
        subgraph Package1["root_package/"]
            Ebin1["ebin/<br/>.beam + .app"]
            Priv1["priv/"]
            Include1["include/"]
        end
        subgraph Package2["dependency/"]
            Ebin2["ebin/"]
        end
        Scripts["entrypoint.sh<br/>entrypoint.ps1"]
    end
    
    Src --> Compile
    Deps --> Compile
    Build --> Package1
    Build --> Package2
    Package1 --> Scripts
```

Sources: [compiler-cli/src/export.rs:126-205]()

### Implementation Details

The shipment export process follows these steps:

1.  **Build Phase**: Deletes existing build and shipment directories to ensure a clean state [compiler-cli/src/export.rs:135-136](). It then calls `crate::build::main` with `Mode::Prod` and `Target::Erlang` [compiler-cli/src/export.rs:139-151]().
2.  **Directory Copying**: For each package directory in the build output, it copies the `ebin`, `priv`, and `include` subdirectories if they exist [compiler-cli/src/export.rs:167-175]().
3.  **Entrypoint Generation**: Two scripts are generated using templates:
    *   `entrypoint.sh` (POSIX) [compiler-cli/src/export.rs:185-189]().
    *   `entrypoint.ps1` (PowerShell) [compiler-cli/src/export.rs:178-182]().
    *   The scripts replace `$PACKAGE_NAME_FROM_GLEAM` with the actual project name [compiler-cli/src/export.rs:212]().

Sources: [compiler-cli/src/export.rs:126-217](), [compiler-core/src/paths.rs:88-90]()

---

## Escript Export

### Purpose

The `gleam export escript` command generates a single executable file containing precompiled BEAM bytecode and a header that allows it to be run directly via the Erlang `escript` utility.

**Escript Generation Flow**

```mermaid
flowchart TD
    Build["ProjectCompiler::compile<br/>Mode::Prod"]
    Main["Built::get_main_function"]
    Zip["ZipArchive::add_file_from_disc<br/>.beam and .app files"]
    Header["Write #!/usr/bin/env escript<br/>-escript main package@@main"]
    Write["Write Header + Zip Data"]

    Build --> Main
    Main --> Zip
    Zip --> Header
    Header --> Write
```

Sources: [compiler-cli/src/export.rs:25-116]()

### Implementation

1.  **Validation**: Ensures the project has a public `main` function [compiler-cli/src/export.rs:50]().
2.  **Archiving**: Iterates through the build directory, collecting `.beam` and `.app` files into an in-memory ZIP archive [compiler-cli/src/export.rs:53-82]().
3.  **Assembly**: Prepends the escript shebang and the `-escript main` directive (pointing to the Gleam entrypoint) to the ZIP data [compiler-cli/src/export.rs:91-99]().
4.  **Windows Support**: On Windows, a `.cmd` wrapper is generated to allow execution without explicit `escript.exe` calls [compiler-cli/src/export.rs:104-107]().

Sources: [compiler-cli/src/export.rs:25-116]()

---

## Hex Tarball Export

### Purpose

The `gleam export hex-tarball` command generates a tarball suitable for publishing to Hex.pm.

**Hex Tarball Serialization**

```mermaid
flowchart LR
    Config["crate::config::root_config"]
    Build["crate::publish::do_build_hex_tarball"]
    FS["crate::fs::write_bytes"]
    Path["ProjectPaths::build_export_hex_tarball"]

    Config --> Build
    Build --> FS
    Path --> FS
```

Sources: [compiler-cli/src/export.rs:218-221](), [compiler-cli/src/publish.rs:44-51]()

### Tarball Creation Process

The tarball creation leverages `do_build_hex_tarball` in the publish module:
1.  **Compilation**: Compiles the project to ensure all generated Erlang files are up to date [compiler-cli/src/publish.rs:51]().
2.  **File Collection**: Gathers Gleam source files, generated Erlang files, and project metadata (README, LICENSE, `gleam.toml`) [compiler-cli/src/publish.rs:44-51]().
3.  **Tar Assembly**: Uses `flate2` and `tar` to create the compressed archive [compiler-cli/src/publish.rs:6-24]().

Sources: [compiler-cli/src/publish.rs:44-51](), [compiler-core/src/paths.rs:79-82]()

---

## Package Interface Export

### Purpose

The `gleam export package-interface` command exports machine-readable module interface metadata in JSON format. This is primarily used by the language server and documentation generators.

**Interface Export Implementation**

```mermaid
flowchart TD
    Cmd["package_interface()"]
    Build["crate::build::main<br/>Codegen::None"]
    Attach["attach_doc_and_module_comments()"]
    Gen["gleam_core::docs::generate_json_package_interface"]
    Write["crate::fs::write_outputs_under"]

    Cmd --> Build
    Build --> Attach
    Attach --> Gen
    Gen --> Write
```

Sources: [compiler-cli/src/docs.rs:147-182](), [compiler-core/src/package_interface.rs:1-50]()

### Implementation

1.  **Compilation**: Runs a full project build but skips code generation (`Codegen::None`) to extract type information [compiler-cli/src/docs.rs:97-102]().
2.  **Doc Attachment**: Attaches comments from the source code to the AST definitions via `compiled.attach_doc_and_module_comments()` [compiler-cli/src/docs.rs:155]().
3.  **JSON Generation**: Calls `generate_json_package_interface` which iterates through the `TypedModule` interfaces and serializes them [compiler-cli/src/docs.rs:176-180]().

Sources: [compiler-cli/src/docs.rs:147-182](), [compiler-core/src/package_interface.rs:1-50]()

---

## Cross-Command Integration

All export commands share common infrastructure for project path resolution and build orchestration.

**Shared Components Diagram**

```mermaid
flowchart TB
    subgraph CLI["CLI Layer"]
        Export["compiler-cli/src/export.rs"]
        BuildCLI["compiler-cli/src/build.rs"]
    end
    
    subgraph Core["Core Logic"]
        Paths["gleam_core::paths::ProjectPaths"]
        Docs["gleam_core::docs"]
        JS["gleam_core::codegen::JavaScript"]
    end
    
    Export --> Paths
    Export --> BuildCLI
    Export --> Docs
    Export --> JS
```

Sources: [compiler-cli/src/export.rs:1-20](), [compiler-core/src/paths.rs:1-50](), [compiler-cli/src/build.rs:1-30]()

### Prelude Exports

The export command also provides access to the Gleam runtime "prelude" for both JavaScript and TypeScript, which is useful for external build tools.

*   `javascript_prelude`: Accesses the prelude via the JavaScript codegen module [compiler-core/src/build/package_compiler.rs:24]().
*   `typescript_prelude`: Accesses TypeScript definitions for the prelude [compiler-core/src/build/package_compiler.rs:24]().

Sources: [compiler-core/src/build/package_compiler.rs:24](), [compiler-cli/src/export.rs:1-10]()

---

# Page: Language Server Protocol

# Language Server Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/feedback.rs](language-server/src/feedback.rs)
- [language-server/src/files.rs](language-server/src/files.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/messages.rs](language-server/src/messages.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/server.rs](language-server/src/server.rs)
- [language-server/src/tests.rs](language-server/src/tests.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/folding_range.rs](language-server/src/tests/folding_range.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_separated_comment_blocks.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_separated_comment_blocks.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_single_line_comments.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_single_line_comments.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments_breaked_with_code.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments_breaked_with_code.snap)

</details>



The Gleam Language Server implements the Language Server Protocol (LSP) to provide IDE features including code completion, hover information, go-to-definition, diagnostics, and code actions. It enables Gleam language support in LSP-compatible editors such as Visual Studio Code, Vim/Neovim, Emacs, and others.

## Crate Structure

The language server functionality is distributed across the workspace to separate core logic from CLI integration:

| Crate | Purpose |
|-------|---------|
| `gleam-language-server` | Core LSP implementation, message routing, and engine logic. |
| `compiler-cli` | CLI entry point (`gleam lsp`), stdio transport setup, and build locking. |
| `compiler-core` | Underlying compiler logic, AST structures, and type inference used by the server. |

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/code_action.rs:7-32]()

## Entry Point and Transport

The language server is invoked via the `gleam lsp` command [compiler-cli/src/lib.rs:172-177](). It uses a stdio-based transport for communication, where JSON-RPC messages are exchanged over standard input and output.

**LSP Startup Flow**
```mermaid
flowchart LR
    CLI["gleam lsp command"] --> Main["lsp::main()"]
    Main["lsp::main()"] --> Connection["lsp_server::Connection::stdio()"]
    Connection --> LSServer["LanguageServer::new()"]
    LSServer --> Run["server.run()"]
    Run --> IOThreads["I/O threads (stdin/stdout)"]
    
    IOThreads -->|"Read LSP messages"| LSServer
    LSServer -->|"Write LSP responses"| IOThreads
```

The initialization process sets up the `LanguageServerEngine`, which handles the heavy lifting of compilation and feature resolution [language-server/src/engine.rs:133-176]().

Sources: [language-server/src/engine.rs:133-176](), [compiler-cli/src/lib.rs:172-177]()

## Architecture Overview

The Language Server architecture is designed to handle multiple projects by routing requests to specific project engines.

**LSP System Components**
```mermaid
flowchart TD
    subgraph Transport["Transport Layer"]
        Stdin["stdin"] --> Connection["lsp_server::Connection"]
        Connection --> Stdout["stdout"]
    end
    
    Connection <--> LS["LanguageServer (State & Loop)"]
    LS --> Router["Router (Project Management)"]
    
    subgraph ProjectEngines["Project Engines"]
        Router --> Engine["LanguageServerEngine"]
    end
    
    Engine --> Compiler["LspProjectCompiler"]
    Engine --> Features["LSP Features"]
    
    subgraph Features["LSP Features"]
        Completer["Completer"]
        CodeActions["CodeActionBuilder"]
        Refs["FindVariableReferences"]
    end
```

For details on the internal structure and message routing, see [LSP Server Architecture](#6.1).

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/engine.rs:150-152]()

## Key Components

### LanguageServerEngine
This is the core logic provider for a single Gleam project. It maintains the compilation state using an `LspProjectCompiler` [language-server/src/engine.rs:105-105]() and provides methods for every LSP feature. It manages `hex_deps` [language-server/src/engine.rs:117-117]() to provide documentation links and uses a `progress_reporter` [language-server/src/engine.rs:113-113]() to notify the client of background tasks.

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/engine.rs:178-180]()

### LspProjectCompiler
A specialized compiler wrapper that supports repeat compilation of the root package within the LSP context [language-server/src/engine.rs:101-105](). It tracks `modules_compiled_since_last_feedback` [language-server/src/engine.rs:107-107]() to efficiently update diagnostics.

Sources: [language-server/src/engine.rs:101-107](), [language-server/src/engine.rs:183-189]()

### CodeActionBuilder
A helper utility used to construct `lsp_types::CodeAction` objects [language-server/src/code_action.rs:56-58](). It simplifies the process of attaching `TextEdit` changes [language-server/src/code_action.rs:82-90]() and setting action metadata like `is_preferred` [language-server/src/code_action.rs:101-104]().

Sources: [language-server/src/code_action.rs:56-109]()

## Language Features

### Code Completion
The server provides context-aware completions. It uses the `Completer` struct [language-server/src/engine.rs:68-68]() to suggest variables, module functions, types, and record fields based on the cursor position and the current `TypedModule` state.

For details, see [Code Completion](#6.2).

Sources: [language-server/src/engine.rs:68-68](), [language-server/src/engine.rs:31-35]()

### Code Actions and Refactoring
Gleam supports a wide array of automated refactorings [language-server/src/tests/action.rs:167-200](). These include complex transformations like `GenerateDynamicDecoder` [language-server/src/code_action.rs:182-182](), which generates a full decoder function for a custom type, and `RedundantTupleInCaseSubject` [language-server/src/code_action.rs:183-190](), which flattens nested tuples in pattern matching.

**Code Action Dispatch**
```mermaid
flowchart TD
    Req["LSP CodeAction Request"] --> Engine["LanguageServerEngine::code_actions"]
    Engine --> Builder["CodeActionBuilder"]
    
    subgraph Actions["Available Actions"]
        Decoder["GenerateDynamicDecoder"]
        Extract["ExtractVariable / ExtractFunction"]
        Imports["RemoveUnusedImports"]
        Annotations["AddAnnotations"]
    end
    
    Actions --> Builder
    Builder --> Resp["LSP CodeAction Response"]
```

For details, see [Code Actions and Refactoring](#6.3).

Sources: [language-server/src/code_action.rs:183-200](), [language-server/src/tests/action.rs:167-200]()

### Diagnostics and Navigation
Real-time feedback is provided via compilation diagnostics. Navigation features like "Find References" use `FindVariableReferences` [language-server/src/engine.rs:71-71]() and `reference_for_ast_node` [language-server/src/reference.rs:79-82]() to scan the AST for occurrences of local variables or module-level entities.

**Reference Tracking**
```mermaid
flowchart TD
    UserReq["LSP References Request"] --> FindRef["FindVariableReferences"]
    FindRef --> Visit["ast::visit::Visit"]
    
    subgraph Entities["Code Entity Space"]
        Var["ValueConstructorVariant::LocalVariable"]
        ModVal["ValueConstructorVariant::ModuleFn"]
        ModType["Referenced::ModuleType"]
    end
    
    Visit --> Entities
    Entities --> Locs["List of Location"]
    Locs --> UserReq
```

For details, see [Diagnostics and Navigation](#6.4).

Sources: [language-server/src/reference.rs:28-77](), [language-server/src/reference.rs:79-181](), [compiler-core/src/reference.rs:117-121]()

## Build Locking and Concurrency

The LSP integrates with the compiler's `BuildLock` system to safely perform incremental builds. The `LanguageServerEngine` initializes a locker via `io.inner().make_locker(&paths, config.target)` [language-server/src/engine.rs:139-139]() to ensure that background compilation does not conflict with external CLI commands.

Sources: [language-server/src/engine.rs:139-139](), [compiler-cli/src/lib.rs:65-65]()

---

# Page: LSP Server Architecture

# LSP Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/feedback.rs](language-server/src/feedback.rs)
- [language-server/src/files.rs](language-server/src/files.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/messages.rs](language-server/src/messages.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/server.rs](language-server/src/server.rs)
- [language-server/src/tests.rs](language-server/src/tests.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/folding_range.rs](language-server/src/tests/folding_range.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_separated_comment_blocks.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_separated_comment_blocks.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_single_line_comments.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__doesnt_fold_single_line_comments.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments_breaked_with_code.snap](language-server/src/tests/snapshots/gleam_language_server__tests__folding_range__folds_for_comments_breaked_with_code.snap)

</details>



The Gleam Language Server implements the Language Server Protocol (LSP) to provide IDE features such as code completion, go-to-definition, hover information, diagnostics, and code actions. It is designed to handle multi-project workspaces efficiently while integrating with the core compiler's build and locking mechanisms.

## Entry Point and Connection Handling

The LSP server is initiated via the `gleam lsp` command. The entry point in `compiler-cli` establishes a connection over standard input/output (stdio) using the `lsp_server` crate.

### Connection Initialization

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant CLI as "compiler-cli/src/lsp.rs"
    participant Core as "gleam_language_server::LanguageServer"
    
    OS->>CLI: main()
    CLI->>CLI: Check if terminal [Line 15]
    CLI->>CLI: Connection::stdio() [Line 37]
    CLI->>Core: new(&connection, ProjectIO)
    Core->>Core: run()
    Note over Core: Event Loop Starts
    Core-->>CLI: Return Result
    CLI->>OS: Exit
```

The server identifies if it is being run manually in a terminal and provides a warning message, as it expects to communicate with an LSP client via JSON-RPC [compiler-cli/src/lib.rs:151-177]().

Sources:
- [compiler-cli/src/lib.rs:151-177]()
- [language-server/src/lib.rs:1-20]()

## Build Lock Integration

To prevent conflicts between the LSP's background compilation and manual CLI commands (like `gleam build`), the server utilizes a locking mechanism. The `LspLocker` struct implements the `Locker` trait, wrapping a `BuildLock`.

### Lock Strategy
Locks are target-specific and mode-specific. For the LSP, the mode is explicitly set to `Mode::Lsp`.

| Lock Type | Filename Pattern | Purpose |
| :--- | :--- | :--- |
| **Target Lock** | `gleam-lsp-{target}.lock` | Prevents concurrent writes to build artifacts for a specific target (Erlang/JS). |

The `LspLocker` ensures that the LSP can safely perform compilation tasks by acquiring a `Guard` via the `lock_for_build` method.

Sources:
- [compiler-cli/src/lib.rs:96-102]()
- [compiler-core/src/build.rs:72-98]()

## State Management and The Language Server Engine

The LSP leverages the `LanguageServerEngine` to maintain persistent state across compilation runs. This engine encapsulates the `LspProjectCompiler`, which is a specialized version of the standard compiler that supports repeat compilation of the root package [language-server/src/engine.rs:105-106]().

### Engine Initialization
When a project is loaded, the `LanguageServerEngine` performs several initialization steps:
1. Creates a locker for the specific target [language-server/src/engine.rs:139-139]().
2. Downloads dependencies to ensure the local cache is up-to-date [language-server/src/engine.rs:144-144]().
3. Initializes the `LspProjectCompiler` with the project manifest and configuration [language-server/src/engine.rs:150-151]().

### State Flow

```mermaid
flowchart TD
    subgraph "LanguageServerEngine"
        LS_ENG["LanguageServerEngine struct"]
        LPC["LspProjectCompiler"]
        PR["ProgressReporter"]
    end

    subgraph "State Data"
        MODS["modules_compiled_since_last_feedback"]
        HEX["hex_deps (HashSet)"]
        ERR["error (Option<Error>)"]
    end

    LS_ENG --> LPC
    LS_ENG --> MODS
    LS_ENG --> HEX
    LS_ENG --> ERR
```

Sources:
- [language-server/src/engine.rs:98-118]()
- [language-server/src/engine.rs:133-176]()

## Message Routing and Response Handling

The server processes incoming LSP messages and wraps responses in a `Response<T>` struct, which includes the result, any warnings generated during the operation, and the compilation status [language-server/src/engine.rs:82-87]().

The `Compilation` enum tracks whether compilation was attempted:
- `Compilation::Yes(Vec<Utf8PathBuf>)`: Compilation succeeded for specific modules [language-server/src/engine.rs:92-92]().
- `Compilation::No`: Compilation was not attempted for the requested operation [language-server/src/engine.rs:94-94]().

Sources:
- [language-server/src/engine.rs:82-95]()
- [language-server/src/messages.rs:1-10]()

## File System and Path Management

The LSP server interacts with the file system through a `FileSystemProxy`. It translates between LSP `Url` types and internal `Utf8PathBuf` paths using `url_from_path` [language-server/src/reference.rs:24-24]().

### Reference Tracking
The server maintains complex maps to track how entities (modules, values, types) are referenced across the project. This is critical for "Find References" and "Rename" operations.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        REF["Referenced enum"]
        LV["LocalVariable"]
        MV["ModuleValue"]
        MT["ModuleType"]
        LB["Label"]
    end

    subgraph "AST Mapping"
        TE_VAR["TypedExpr::Var"]
        P_VAR["Pattern::Variable"]
        MS["ModuleSelect"]
    end

    TE_VAR -->|reference_for_ast_node| MV
    P_VAR -->|reference_for_ast_node| LV
    MS -->|reference_for_ast_node| MV
```

The `Referenced` enum captures the definition location, current location, and the name of the entity being tracked [language-server/src/reference.rs:28-77]().

Sources:
- [language-server/src/reference.rs:28-77]()
- [language-server/src/reference.rs:79-202]()
- [compiler-core/src/reference.rs:117-121]()

## Code Actions and Refactoring

Code actions are generated by the `CodeActionBuilder` [language-server/src/code_action.rs:56-58](). The server supports a wide array of refactorings, including:
- Removing unused imports [language-server/src/tests/action.rs:167-167]().
- Converting between `use` and standard function calls [language-server/src/tests/action.rs:177-178]().
- Extracting variables and constants [language-server/src/tests/action.rs:179-180]().
- Generating dynamic decoders [language-server/src/tests/action.rs:182-182]().

### Implementation Example: Redundant Tuples
The `RedundantTupleInCaseSubject` visitor traverses the Typed AST looking for `case` subjects that are tuples where every clause also uses a tuple pattern [language-server/src/code_action.rs:183-225](). If found, it provides a code action to flatten the subjects.

Sources:
- [language-server/src/code_action.rs:56-109]()
- [language-server/src/code_action.rs:183-225]()
- [language-server/src/tests/action.rs:167-197]()

---

# Page: Code Completion

# Code Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language-server/src/completer.rs](language-server/src/completer.rs)
- [language-server/src/tests/completion.rs](language-server/src/tests/completion.rs)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion___completions_for_deprecated_types_in_dep.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion___completions_for_deprecated_types_in_dep.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__completion_for_type.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__completion_for_type.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__completions_for_imported_internal_record_fields_in_same_package.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__completions_for_imported_internal_record_fields_in_same_package.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__do_not_show_completions_for_deprecated_values_in_dep.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__do_not_show_completions_for_deprecated_values_in_dep.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__do_not_show_completions_for_deprecated_values_in_dep_import.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__do_not_show_completions_for_deprecated_values_in_dep_import.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_after_dot.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_after_dot.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_after_dot_other_matching_modules.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_after_dot_other_matching_modules.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_after_dot_other_modules.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_after_dot_other_modules.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_mid_phrase_other_modules.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__imported_type_cursor_mid_phrase_other_modules.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__local_variable_case_expression.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__local_variable_case_expression.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__local_variable_inside_nested_exprs.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__local_variable_inside_nested_exprs.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__show_completions_for_local_deprecated_values.snap](language-server/src/tests/snapshots/gleam_language_server__tests__completion__show_completions_for_local_deprecated_values.snap)

</details>



The code completion system provides context-aware suggestions to users as they type. This functionality is implemented within the `language-server` crate as part of the Language Server Protocol (LSP) integration.

## Overview

The completion system analyzes source code at the cursor position to generate suggestions for:

- Local variables, functions, and types.
- Imported module members and record field accessors.
- Function argument labels and record update labels.
- Modules available for import (including those not yet imported).
- Prelude (standard library) types and values.

Completions are prioritized based on relevance and type compatibility.

## Completion Architecture

### Component Structure

```mermaid
flowchart TD
    LSPClient["LSP Client"] --> |"textDocument/completion"| LspServer["LanguageServer"]
    LspServer --> |"completion()"| LspProjectCompiler["LspProjectCompiler"]
    LspProjectCompiler --> |"completer::CompletionBuilder"| Completer["completer.rs"]
    
    subgraph "Completion Logic"
        Completer --> ValueComp["completions_for_value()"]
        Completer --> TypeComp["completions_for_type()"]
        Completer --> FieldComp["completions_for_field_access()"]
        Completer --> LabelComp["completions_for_labelled_arguments()"]
        Completer --> ImportComp["import_completions()"]
    end
    
    ValueComp --> Results["Vec<CompletionItem>"]
    TypeComp --> Results
    FieldComp --> Results
    LabelComp --> Results
    ImportComp --> Results
    
    Results --> LspServer
    LspServer --> |"CompletionResponse"| LSPClient
```

Sources: [language-server/src/completer.rs:42-59](), [language-server/src/completer.rs:214-230]()

The completion logic resides primarily in `language-server/src/completer.rs`. When a completion request is received, the server identifies the `CursorSurroundings` [language-server/src/completer.rs:153-199]() to understand the text immediately before and after the cursor.

### Completion Request Flow

```mermaid
sequenceDiagram
    participant Client as "LSP Client"
    participant Server as "LanguageServer"
    participant Completer as "CompletionBuilder"
    participant Typer as "ExprTyper"

    Client->>Server: textDocument/completion(params)
    Server->>Completer: new(project_compiler, module, ...)
    
    alt Module Select (e.g. list.)
        Completer->>Completer: completions_for_module_select()
    else Record Access (e.g. user.)
        Completer->>Completer: completions_for_field_access()
    else Import Context
        Completer->>Completer: import_completions()
    else General Expression
        Completer->>Completer: completions_for_value()
        Note over Completer, Typer: Uses type inference to prioritize matches
    end
    
    Completer-->>Server: Vec<CompletionItem>
    Server-->>Client: CompletionResponse
```

Sources: [language-server/src/completer.rs:202-206](), [language-server/src/completer.rs:214-230]()

## Completion Types and Priorities

The `CompletionKind` enum defines the specificity of the request [language-server/src/completer.rs:43-59](). Items are sorted using the `sort_text` function, which combines the priority of the kind with whether the item's type matches the expected type in that context [language-server/src/completer.rs:71-87]().

| Completion Kind | Priority | Description |
| :--- | :--- | :--- |
| `Keyword` | 0 | Language keywords like `todo`, `panic`, `echo`. |
| `Label` | 1 | Function argument labels or record labels. |
| `FieldAccessor` | 2 | Fields of a record after a `.` operator. |
| `LocallyDefined` | 3 | Values/types in the current module. |
| `ImportedModule` | 4 | Values/types from already imported modules. |
| `Prelude` | 5 | Types or values from the Gleam prelude. |
| `ImportableModule` | 6 | Modules not yet imported. |

Sources: [language-server/src/completer.rs:72-80](), [language-server/src/completer.rs:81-87]()

## Context-Sensitive Completion

### Type Inference Integration

Completion leverages Gleam's type system to provide "Matching" priorities. If the compiler expects a specific type (e.g., in a function argument), completion items that unify with that type are prefixed with `0` in their `sort_text`, moving them to the top of the list [language-server/src/completer.rs:81-87](). This leverages the `TypeMatch` enum which categorizes suggestions as `Matching`, `Incompatible`, or `Unknown` [language-server/src/completer.rs:62-66]().

### Field Access Completion

When a user types `variable.`, the system identifies if it is a module selection or a record field access. For records, it retrieves the type of the variable and suggests all accessible fields based on the `Type` definition [language-server/src/completer.rs:49-50](). Snapshots show that internal fields are suggested if the module is in the same package [language-server/src/tests/snapshots/gleam_language_server__tests__completion__completions_for_imported_internal_record_fields_in_same_package.snap:16-24]().

### Import Completion

The system handles multiple import scenarios via the `TypeCompletionContext` enum [language-server/src/completer.rs:91-143]():
1. **UnqualifiedImport**: Adding a type to an import that doesn't have braces yet [language-server/src/completer.rs:91-102]().
2. **UnqualifiedImportWithinBraces**: Adding a type to an existing import list [language-server/src/completer.rs:104-114]().
3. **UnqualifiedType**: Suggesting a type that is already available in the scope [language-server/src/completer.rs:116-129]().
4. **QualifiedType**: Suggesting a type from a qualified module (e.g., `module.Type`) [language-server/src/completer.rs:131-143]().

## Implementation Details

### Cursor Surroundings

The `CursorSurroundings` struct is critical for calculating `TextEdit` ranges. It tracks:
- `text_before_cursor`: Used to filter results based on what the user has already typed [language-server/src/completer.rs:174-175]().
- `text_after_cursor`: Used to avoid duplicating existing text when a completion is accepted [language-server/src/completer.rs:198-199]().
- `selected_module()`: Helper to extract the module name if the cursor is after a `.` [language-server/src/completer.rs:202-206]().

### Deprecation Handling

The completion engine respects the `@deprecated` attribute. It filters out deprecated values from external dependencies [language-server/src/tests/snapshots/gleam_language_server__tests__completion__do_not_show_completions_for_deprecated_values_in_dep.snap:9-42](), but continues to show them for the current module to allow for local usage during refactoring [language-server/src/tests/snapshots/gleam_language_server__tests__completion__show_completions_for_local_deprecated_values.snap:38-52]().

## Testing

Completion is verified using snapshot tests in `language-server/src/tests/completion.rs`. These tests simulate a cursor position (marked with `|`) using the `show_complete` helper [language-server/src/tests/completion.rs:10-26]().

The `assert_completion!` macro executes a completion request and compares the formatted results against a stored snapshot [language-server/src/tests/completion.rs:56-77](). The `apply_completion` function validates that the `TextEdit` produced by the server correctly transforms the source code [language-server/src/tests/completion.rs:28-39]().

Sources:
- [language-server/src/completer.rs:43-87]() (Completion kinds and sorting)
- [language-server/src/completer.rs:153-199]() (Cursor surroundings)
- [language-server/src/completer.rs:91-143]() (Type completion contexts)
- [language-server/src/tests/completion.rs:10-53]() (Testing infrastructure)
- [language-server/src/tests/snapshots/gleam_language_server__tests__completion__local_variable_inside_nested_exprs.snap:16-47]() (Prioritization example)

---

# Page: Code Actions and Refactoring

# Code Actions and Refactoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_first_step.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_first_step.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_first_step_single_line.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_first_step_single_line.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_last_step.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_last_step.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_last_step_single_line.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_last_step_single_line.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_second_step.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_second_step.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_second_step_single_line.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_second_step_single_line.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_single_step_pipeline.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_single_step_pipeline.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_single_step_pipeline_on_value.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_single_step_pipeline_on_value.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_value.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_value.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_value_single_line.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__convert_to_function_call_on_value_single_line.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_all_statements_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_all_statements_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_first_few_statements_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_first_few_statements_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_first_statement_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_first_statement_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_last_few_statements_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_last_few_statements_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_last_statement_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_last_statement_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_middle_few_statements_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_middle_few_statements_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_second_statement_inside_of_use.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_second_statement_inside_of_use.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_which_uses_no_extracted_variables.snap](language-server/src/tests/snapshots/gleam_language_server__tests__action__extract_function_which_uses_no_extracted_variables.snap)

</details>



Code Actions in the Gleam Language Server provide automated code refactoring, quick fixes, and code generation capabilities. These actions appear as lightbulb or quick fix suggestions in LSP-compatible editors, transforming the AST while preserving semantics.

## Architecture Overview

Code actions transform AST nodes into editor-applicable text edits. The system operates on the `TypedModule` produced by the compiler after type inference [language-server/src/code_action.rs:188]().

### Request Flow Diagram

The following diagram illustrates the data flow from an LSP request to the generation of text edits, bridging the gap between the LSP protocol and the internal compiler engine.

```mermaid
graph TD
    subgraph "LSP Layer (Natural Language Space)"
        Params["lsp_types::CodeActionParams"]
        Engine["LanguageServerEngine"]
        Builder["CodeActionBuilder"]
    end

    subgraph "Analysis Layer (Code Entity Space)"
        TypedAST["ast::TypedModule"]
        LineMap["line_numbers::LineNumbers"]
        Visitor["ast::visit::Visit"]
    end

    subgraph "Transformation Layer"
        Provider["CodeAction Provider (e.g., ExtractVariable)"]
        Edits["TextEdits"]
        LSP_Edit["lsp_types::TextEdit"]
    end

    Params --> Engine
    Engine --> TypedAST
    Engine --> LineMap
    TypedAST --> Visitor
    Visitor --> Provider
    Provider --> Builder
    Builder --> Edits
    Edits --> LSP_Edit
```
Sources: [language-server/src/code_action.rs:56-109](), [language-server/src/engine.rs:178-210](), [language-server/src/code_action.rs:183-200]()

## Core Transformation Components

Refactoring in Gleam relies on precise AST navigation, coordinate mapping, and whitespace-aware text editing.

### 1. AST Navigation and Visiting
The system uses the `Visit` trait to traverse the `TypedModule`. For example, `RedundantTupleInCaseSubject` implements `visit_typed_expr_case` to identify patterns where literal tuples in `case` subjects can be flattened into multiple subjects [language-server/src/code_action.rs:192-225]().

### 2. Coordinate Mapping
Since LSP uses line/character coordinates and the compiler uses byte offsets (`SrcSpan`), the system performs constant conversion:
- `src_span_to_lsp_range`: Converts internal `SrcSpan` to LSP `Range` [language-server/src/code_action.rs:52]().
- `LineNumbers`: A lookup table used to find line starts and calculate indentation [language-server/src/code_action.rs:112-125]().

### 3. Whitespace Preservation
Refactorings must maintain code style. Helpers like `next_nonwhitespace` and `previous_nonwhitespace` ensure that when a node is deleted or replaced, the surrounding tokens and newlines remain valid [language-server/src/code_action.rs:129-147]().

## Code Action Providers

Code actions are registered in `LanguageServerEngine` and implemented as discrete providers or functions in `code_action.rs`.

### Refactoring Actions
These actions restructure existing code to improve clarity or idiomaticity.

| Action | Logic | Implementation Detail |
| :--- | :--- | :--- |
| **Extract Constant** | Hoists an expression to a top-level `const` | Uses `ExtractConstant` struct to identify expression scope and insert the new definition [language-server/src/engine.rs:56]() |
| **Redundant Tuples** | Flattens `case #(a, b)` into `case a, b` | Deletes tuple delimiters while ensuring all clauses match the new subject count [language-server/src/code_action.rs:149-182]() |
| **Inline Variable** | Replaces a variable usage with its definition | Uses `FindVariableReferences` to locate all occurrences and `VariableReferenceKind` to filter [language-server/src/code_action.rs:51]() |
| **Convert to Pipe** | Transforms function calls into pipeline syntax | Reorders expressions into `\|>` sequences [language-server/src/engine.rs:59]() |

### Code Generation Actions
These actions generate boilerplate based on the type system.

| Action | Description | Technical Detail |
| :--- | :--- | :--- |
| **Generate Dynamic Decoder** | Creates a `decode.Decoder` for a custom type | Leverages `GenerateDynamicDecoder` to map type fields to decoder functions [language-server/src/engine.rs:58]() |
| **Add Missing Patterns** | Completes an inexhaustive `case` expression | Leverages `CompiledCase` from the exhaustiveness checker to determine missing variants [language-server/src/code_action.rs:13-21]() |
| **Replace Underscore** | Swaps `_` for a concrete type name | Triggered via `ReplaceUnderscoreWithType` when the compiler has inferred the specific type [language-server/src/engine.rs:44]() |

## Technical Implementation: Generate Dynamic Decoder

The "Generate Dynamic Decoder" action demonstrates the bridge between the IDE and the internal Type system.

```mermaid
sequenceDiagram
    participant User as "User (IDE)"
    participant Engine as "LanguageServerEngine"
    participant Action as "GenerateDynamicDecoder"
    participant Typer as "type_::Environment"

    User->>Engine: Code Action at CustomType definition
    Engine->>Action: new(type_definition)
    Action->>Typer: lookup_constructors(type_name)
    Typer-->>Action: [ValueConstructor(Record), ValueConstructor(Record)]
    Action->>Action: generate_decoder_body()
    Note over Action: Map Int -> decode.int, String -> decode.string
    Action->>Engine: TextEdit(insert_decoder_fn)
    Engine-->>User: Apply WorkspaceEdit
```
Sources: [language-server/src/engine.rs:50-66](), [language-server/src/code_action.rs:26-31](), [compiler-core/src/analyse/imports.rs:143-187]()

## Rename and Reference Tracking

Refactoring often involves renaming entities across modules. This is handled by the `reference` and `rename` modules.

- **Reference Tracking**: The `Referenced` enum identifies whether a node is a `LocalVariable`, `ModuleName`, `ModuleValue`, or `Label` [language-server/src/reference.rs:28-77]().
- **Rename Logic**: `rename_local_variable` and `rename_module_entity` perform the actual text transformations across the workspace [language-server/src/engine.rs:75-78]().

## Testing Infrastructure

Refactorings are validated using integration tests in `language-server/src/tests/action.rs`.

1. **Setup**: Creates a `TestProject` from source code [language-server/src/tests/action.rs:14-24]().
2. **Execution**: Finds the range and applies the action by title (e.g., `EXTRACT_VARIABLE`) [language-server/src/tests/action.rs:54-74]().
3. **Verification**: Compares the result against snapshots using `insta` [language-server/src/tests/action.rs:167-180]().

### Common Test Titles
Constants used in tests to identify actions:
- `REMOVE_UNUSED_IMPORTS`: [language-server/src/tests/action.rs:167]()
- `EXTRACT_VARIABLE`: [language-server/src/tests/action.rs:179]()
- `GENERATE_DYNAMIC_DECODER`: [language-server/src/tests/action.rs:182]()
- `CONVERT_TO_PIPE`: [language-server/src/tests/action.rs:191]()

Sources: [language-server/src/code_action.rs](), [language-server/src/engine.rs](), [language-server/src/tests/action.rs](), [language-server/src/reference.rs]()

---

# Page: Diagnostics and Navigation

# Diagnostics and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/hover.rs](language-server/src/tests/hover.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [language-server/src/tests/snapshots/gleam_language_server__tests__hover__hover_for_custom_type.snap](language-server/src/tests/snapshots/gleam_language_server__tests__hover__hover_for_custom_type.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__hover__hover_for_module_select_pattern.snap](language-server/src/tests/snapshots/gleam_language_server__tests__hover__hover_for_module_select_pattern.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_alias_with_weird_spacing.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_alias_with_weird_spacing.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_alias_with_weird_spacing_to_original_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_alias_with_weird_spacing_to_original_name.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_constant_from_aliased_import.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_constant_from_aliased_import.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_constant_from_aliased_import_to_original_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_constant_from_aliased_import_to_original_name.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_function_from_aliased_import.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_function_from_aliased_import.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_function_from_aliased_import_to_original_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_function_from_aliased_import_to_original_name.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_aliased_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_aliased_name.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_as.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_as.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_imported_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_imported_name.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_to_original_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_from_aliased_import_to_original_name.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_variant_from_aliased_import.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_variant_from_aliased_import.snap)
- [language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_variant_from_aliased_import_to_original_name.snap](language-server/src/tests/snapshots/gleam_language_server__tests__rename__rename_type_variant_from_aliased_import_to_original_name.snap)

</details>



## Purpose and Scope

This document covers the Language Server Protocol's diagnostic reporting and code navigation features in the Gleam compiler. It explains how errors and warnings are collected and displayed in real-time, and how navigation features like find references, rename, hover information, folding ranges, and document symbols are implemented.

For information about code actions and refactoring (extract function, extract constant), see [6.3 Code Actions and Refactoring](). For general LSP architecture and state management, see [6.1 LSP Server Architecture]().

---

## Diagnostic System Architecture

The diagnostic system in Gleam provides real-time feedback by integrating the compiler's analysis phase with the LSP. The `LanguageServerEngine` manages the compilation lifecycle, calling `LspProjectCompiler::compile()` [language-server/src/engine.rs:187-187]() to gather results.

### Core Diagnostic Types

The diagnostic system is built around several key types that bridge the gap between internal compiler errors and LSP-compatible messages.

```mermaid
graph TB
    subgraph "Diagnostic Components"
        Diagnostic["Diagnostic<br/>title, text, level,<br/>location, hint"]
        Location["Location<br/>src, path, label,<br/>extra_labels"]
        Label["Label<br/>text, span"]
        ExtraLabel["ExtraLabel<br/>src_info, label"]
        Level["Level<br/>Error | Warning"]
    end
    
    subgraph "External Libraries"
        Codespan["codespan-reporting<br/>SimpleFiles, CodespanLabel"]
        Termcolor["termcolor<br/>Buffer"]
    end
    
    Diagnostic --> Level
    Diagnostic --> Location
    Location --> Label
    Location --> ExtraLabel
    ExtraLabel --> Label
    
    Diagnostic --> Codespan
    Diagnostic --> Termcolor
    
    style Diagnostic stroke-width:2px
    style Codespan stroke-width:1px
```

**Diagram: Diagnostic type hierarchy and dependencies**

The diagnostic data flow is managed by `LanguageServerEngine`, which processes results through the `respond` helper [language-server/src/engine.rs:179-179](). Warnings are collected from the `LspProjectCompiler` and converted to LSP `Diagnostic` objects. The `type_errors_for_module` function [language-server/src/engine.rs:44-44]() is also utilized to generate diagnostics specifically from type-checking failures.

Sources: [language-server/src/engine.rs:178-193](), [language-server/src/code_action.rs:7-32](), [compiler-core/src/analyse/imports.rs:56-63]()

---

## Navigation Features

### Hover Information

The hover feature displays type information and documentation. The engine determines the entity under the cursor by mapping the `Position` to a `Located` AST node [language-server/src/reference.rs:79-80]().

Gleam supports hovering over:
- **Function Definitions**: Displays the signature and doc-comments.
- **Local Variables**: Shows the inferred type and `VariableOrigin` [language-server/src/reference.rs:32-32]().
- **Piped Functions**: Correctly identifies functions even within complex pipelines.
- **External Modules**: If a value is from a Hex package (tracked in `hex_deps` [language-server/src/engine.rs:117-117]()), the hover content may include a "View on HexDocs" link [language-server/src/engine.rs:115-116]().

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/reference.rs:28-77](), [language-server/src/reference.rs:160-181]()

### Find References and Definition

Navigation logic relies on `Referenced` [language-server/src/reference.rs:28-77](), an enum that classifies what the user is interacting with:
- `LocalVariable`: Scoped to a function, includes `definition_location` [language-server/src/reference.rs:29-34]().
- `ModuleName`: References to imported modules, including aliases [language-server/src/reference.rs:35-39]().
- `ModuleValue`: Functions, constants, or constructors [language-server/src/reference.rs:40-52]().
- `ModuleType`: Custom types or type variables [language-server/src/reference.rs:53-66]().
- `Label`: Record field labels used in constructors or updates [language-server/src/reference.rs:71-76]().

The `reference_for_ast_node` function [language-server/src/reference.rs:79-82]() maps AST nodes (found via `Located`) to these reference types. It specifically handles `TypedExpr::Var` [language-server/src/reference.rs:86-105]() and `Pattern::Variable` [language-server/src/reference.rs:106-116]().

Sources: [language-server/src/reference.rs:28-159](), [compiler-core/src/reference.rs:118-121]()

### Rename Functionality

Renaming is performed by identifying all occurrences of a `RenameTarget`.

1. **Local Variables**: `rename_local_variable` [language-server/src/engine.rs:76-76]() uses `FindVariableReferences` to update usages within the same module.
2. **Module Entities**: `rename_module_entity` [language-server/src/engine.rs:76-77]() handles public functions and types across the entire project.
3. **Module Aliases**: `rename_module_alias` [language-server/src/engine.rs:47-47]() allows renaming the `as` part of an import.
4. **Labels**: `rename_label` [language-server/src/engine.rs:76-76]() handles record field labels, accounting for `LabelSyntax::Shorthand` [compiler-core/src/reference.rs:199-208]().

```mermaid
sequenceDiagram
    participant Editor
    participant Engine as "LanguageServerEngine"
    participant RenameLogic as "rename.rs"
    participant RefTracker as "reference.rs"

    Editor->>Engine: textDocument/rename (params)
    Engine->>RenameLogic: rename_module_entity()
    RenameLogic->>RefTracker: find_module_references()
    RefTracker-->>RenameLogic: List of Location
    RenameLogic->>RenameLogic: Create TextEdits
    RenameLogic-->>Engine: RenameOutcome::Renamed
    Engine-->>Editor: WorkspaceEdit
```

**Diagram: Sequence of module entity renaming**

Sources: [language-server/src/engine.rs:41-80](), [compiler-core/src/reference.rs:189-208](), [language-server/src/tests/rename.rs:19-62]()

### Folding Ranges

Folding ranges allow editors to collapse blocks of code. `LanguageServerEngine` computes these ranges based on the AST structure.

| Entity | Kind | Description |
| :--- | :--- | :--- |
| **Imports** | `FoldingRangeKind::Imports` | Groups consecutive import statements. |
| **Functions** | `None` | Multi-line function bodies. |
| **Custom Types** | `None` | Multi-line type definitions. |
| **Constants** | `None` | Multi-line constant assignments. |

Sources: [language-server/src/engine.rs:31-35](), [language-server/src/tests/action.rs:195-197]()

---

## Reference Tracking with Call Graphs

The LSP maintains a project-wide view of symbols to support navigation. This is enabled by the `LspProjectCompiler`, which retains `Module` information and `TypedModule` ASTs after compilation.

```mermaid
classDiagram
    class LanguageServerEngine {
        +LspProjectCompiler compiler
        +ProjectPaths paths
        +compile_please()
    }
    class LspProjectCompiler {
        +ProjectCompiler project_compiler
        +take_warnings()
        +compile()
    }
    class Referenced {
        <<enumeration>>
        LocalVariable
        ModuleName
        ModuleValue
        ModuleType
        Label
    }
    class FindVariableReferences {
        +visit_typed_expr()
        +visit_typed_pattern()
    }

    LanguageServerEngine "1" *-- "1" LspProjectCompiler
    FindVariableReferences ..> Referenced : identifies
```

**Diagram: Engine components for reference tracking**

When a request like `find_references` is made, the engine uses `find_module_references` [language-server/src/reference.rs:73-73]() to scan the `TypedModule` of every module in the project. It uses the `Visit` trait [language-server/src/reference.rs:13-13]() to traverse the AST and collect `SrcSpan` locations that match the target symbol. Unqualified imports are tracked specifically via `Importer` [compiler-core/src/analyse/imports.rs:19-23]() to ensure cross-module references are resolved.

Sources: [language-server/src/engine.rs:98-118](), [language-server/src/reference.rs:79-159](), [compiler-core/src/analyse/imports.rs:75-82]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [compiler-cli/templates/erlang-shipment-entrypoint.sh](compiler-cli/templates/erlang-shipment-entrypoint.sh)
- [compiler-core/src/erlang/tests/bit_arrays.rs](compiler-core/src/erlang/tests/bit_arrays.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap)
- [compiler-core/src/javascript/tests/bit_arrays.rs](compiler-core/src/javascript/tests/bit_arrays.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap)
- [compiler-core/src/tests.rs](compiler-core/src/tests.rs)
- [compiler-core/templates/gleam@@main.erl](compiler-core/templates/gleam@@main.erl)
- [compiler-core/templates/prelude.d.mts](compiler-core/templates/prelude.d.mts)
- [compiler-core/templates/prelude.mjs](compiler-core/templates/prelude.mjs)
- [deny.toml](deny.toml)
- [pretty-arena/Cargo.toml](pretty-arena/Cargo.toml)
- [test-helpers-rs/src/lib.rs](test-helpers-rs/src/lib.rs)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_lsp.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_lsp.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_prod.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_prod.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_dev.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_dev.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_lsp.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_lsp.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap)
- [test/javascript_prelude/main.mjs](test/javascript_prelude/main.mjs)
- [test/language/test/language_test.gleam](test/language/test/language_test.gleam)

</details>



This page provides an overview of the comprehensive testing strategy used to verify the Gleam compiler's correctness. The infrastructure spans unit tests, integration tests, snapshot-based validation, and cross-platform verification across multiple compilation targets and runtime environments.

## Overview

Gleam's testing infrastructure is designed to ensure parity between the Erlang and JavaScript backends while maintaining high confidence in the compiler's type system and code generation.

1.  **Unit Tests**: Rust-based tests within `compiler-core` and `compiler-cli` verifying individual components like the lexer, parser, and type inferrer.
2.  **Integration Tests**: Full project scenarios in the `test/` directory that verify end-to-end compilation, dependency resolution, and execution.
3.  **Language Feature Tests**: A dedicated suite written in Gleam that validates language semantics across all supported runtimes.
4.  **Snapshot Tests**: Extensive use of the `insta` crate to verify that generated code (Erlang, JS, TypeScript) matches expected outputs.
5.  **Cross-Platform Validation**: CI matrix testing across 7 platform targets (Linux, macOS, Windows) and multiple architectures (x86_64, ARM64).
6.  **Multi-Runtime Validation**: JavaScript tests are executed against Node.js, Deno, and Bun to ensure compatibility.

Sources: [test/language/test/language_test.gleam:1-8](), [test-helpers-rs/src/lib.rs:15-18]()

### Test Infrastructure Architecture

The following diagram illustrates how different test suites map to code entities and how they are orchestrated.

```mermaid
flowchart TB
    subgraph "Unit & Snapshot Tests"
        CoreTests["compiler-core/src/.../tests/\nassert_js!, assert_erl!"]
        PkgCompTests["test-package-compiler\nPackageCompiler snapshots"]
        CLITests["compiler-cli/src/.../tests.rs\nCLI commands"]
    end

    subgraph "Integration & Runtime Tests"
        LangTests["test/language/\nlanguage_test.gleam"]
        JSPreTests["test/javascript_prelude/\nmain.mjs (Runtime tests)"]
        ProjTests["test-project-compiler\nDependency scenarios"]
    end

    subgraph "Runners & Tools"
        Cargo["cargo test"]
        Insta["insta crate\n(Snapshot management)"]
        Gleeunit["gleeunit\n(Gleam test runner)"]
        Helpers["test-helpers-rs\nTestCompileOutput"]
    end

    CoreTests --> Cargo
    PkgCompTests --> Insta
    LangTests --> Gleeunit
    Helpers --> PkgCompTests
    
    JSPreTests --> Cargo
```

Sources: [test-helpers-rs/src/lib.rs:15-18](), [test/language/test/language_test.gleam:4-8](), [compiler-core/src/javascript/tests/bit_arrays.rs:12-21]()

## Language Feature Tests

The `test/language/` suite is the primary mechanism for ensuring Gleam code behaves identically regardless of the target backend. Unlike unit tests, these are written in Gleam and use `gleeunit` for assertions [test/language/test/language_test.gleam:4-7]().

For details, see [Language Feature Tests](#7.1).

The suite validates language constructs like bit arrays across Erlang [compiler-core/src/erlang/tests/bit_arrays.rs:6-19]() and JavaScript targets [compiler-core/src/javascript/tests/bit_arrays.rs:12-21](), ensuring that the semantic behavior remains consistent.

## Package Compiler Tests

The `test-package-compiler` and `test-project-compiler` suites focus on the `PackageCompiler` and `ProjectCompiler` logic. They verify how the compiler handles module discovery, dependency ordering, and target-specific output generation.

For details, see [Package Compiler Tests](#7.2).

These tests utilize `TestCompileOutput` from `test-helpers-rs` to capture the state of the `InMemoryFileSystem` after compilation [test-helpers-rs/src/lib.rs:15-18](). Snapshots capture the generated `.erl` or `.mjs` files, as well as metadata like `.cache` files [test-helpers-rs/src/lib.rs:41-44]().

Sources: [test-helpers-rs/src/lib.rs:15-83](), [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap:1-10]()

## JavaScript Prelude Tests

Gleam relies on a JavaScript runtime (the "prelude") to implement features like `BitArray` operations and structural equality. The tests in `test/javascript_prelude/main.mjs` ensure the prelude's correctness across different JS engines [test/javascript_prelude/main.mjs:4-26]().

For details, see [JavaScript Prelude Tests](#7.3).

This suite validates:
- **BitArray**: Correctness of bit-string construction and slicing [test/javascript_prelude/main.mjs:158-180]().
- **Equality**: Structural equality using `isEqual` [test/javascript_prelude/main.mjs:95-120]().
- **Custom Types**: Proper inheritance and field management via `CustomType` [test/javascript_prelude/main.mjs:83-90]().

Sources: [compiler-core/templates/prelude.mjs:1-135](), [test/javascript_prelude/main.mjs:1-280]()

## Snapshot Normalization

Because tests are run on multiple operating systems, Gleam uses a normalization layer in `test-helpers-rs` to ensure snapshots remain stable across environments.

| Normalization Type | Implementation | Code Reference |
| :--- | :--- | :--- |
| **Path Normalization** | Converts backslashes to forward slashes. | [test-helpers-rs/src/lib.rs:24-36]() |
| **Version Masking** | Replaces compiler version with a placeholder. | [test-helpers-rs/src/lib.rs:77-77]() |
| **Diagnostic Cleaning** | Squashes platform-specific caret symbols (`^`). | [test-helpers-rs/src/lib.rs:121-131]() |
| **Erlang Macros** | Normalizes `-file` and `-define(FILEPATH, ...)` macros. | [test-helpers-rs/src/lib.rs:61-76]() |

Sources: [test-helpers-rs/src/lib.rs:21-91](), [test-helpers-rs/src/lib.rs:121-131]()

## Specialized Integration Tests

The repository contains several specialized integration tests to verify specific compiler behaviors, particularly regarding project structures and dependency configurations.

| Test Case | Purpose | Snapshot Pointer |
| :--- | :--- | :--- |
| `with_dep` | Validates compilation with standard dependencies. | [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap:1-5]() |
| `with_dev_dep` | Validates dev-only dependency exclusion in prod builds. | [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap:1-5]() |
| `bit_arrays` | Verifies complex bit-string generation for Erlang. | [compiler-core/src/erlang/tests/bit_arrays.rs:7-19]() |

Sources: [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap:1-10](), [compiler-core/src/erlang/tests/bit_arrays.rs:1-19]()

---

# Page: Language Feature Tests

# Language Feature Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [compiler-cli/templates/erlang-shipment-entrypoint.sh](compiler-cli/templates/erlang-shipment-entrypoint.sh)
- [compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__allowed_string_escapes.snap](compiler-core/src/erlang/snapshots/gleam_core__erlang__tests__allowed_string_escapes.snap)
- [compiler-core/src/erlang/tests/bit_arrays.rs](compiler-core/src/erlang/tests/bit_arrays.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap)
- [compiler-core/src/javascript/tests/bit_arrays.rs](compiler-core/src/javascript/tests/bit_arrays.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap)
- [compiler-core/src/tests.rs](compiler-core/src/tests.rs)
- [compiler-core/templates/gleam@@main.erl](compiler-core/templates/gleam@@main.erl)
- [compiler-core/templates/prelude.d.mts](compiler-core/templates/prelude.d.mts)
- [compiler-core/templates/prelude.mjs](compiler-core/templates/prelude.mjs)
- [deny.toml](deny.toml)
- [pretty-arena/Cargo.toml](pretty-arena/Cargo.toml)
- [test/compile_package0/Makefile](test/compile_package0/Makefile)
- [test/compile_package0/gleam.toml](test/compile_package0/gleam.toml)
- [test/compile_package0/manifest.toml](test/compile_package0/manifest.toml)
- [test/compile_package0/src/one.gleam](test/compile_package0/src/one.gleam)
- [test/compile_package0/src/two.gleam](test/compile_package0/src/two.gleam)
- [test/compile_package0/test/three.gleam](test/compile_package0/test/three.gleam)
- [test/compile_package1/Makefile](test/compile_package1/Makefile)
- [test/compile_package1/app1/gleam.toml](test/compile_package1/app1/gleam.toml)
- [test/compile_package1/app1/src/one.gleam](test/compile_package1/app1/src/one.gleam)
- [test/compile_package1/app1/src/one/nested.gleam](test/compile_package1/app1/src/one/nested.gleam)
- [test/compile_package1/app2/gleam.toml](test/compile_package1/app2/gleam.toml)
- [test/compile_package1/app2/src/two.gleam](test/compile_package1/app2/src/two.gleam)
- [test/hello_world/manifest.toml](test/hello_world/manifest.toml)
- [test/hello_world/src/hello_world.gleam](test/hello_world/src/hello_world.gleam)
- [test/hello_world/src/nest/bird.gleam](test/hello_world/src/nest/bird.gleam)
- [test/javascript_prelude/main.mjs](test/javascript_prelude/main.mjs)
- [test/language/.gitignore](test/language/.gitignore)
- [test/language/Makefile](test/language/Makefile)
- [test/language/manifest.toml](test/language/manifest.toml)
- [test/language/src/language.gleam](test/language/src/language.gleam)
- [test/language/test/ffi.gleam](test/language/test/ffi.gleam)
- [test/language/test/ffi_erlang.erl](test/language/test/ffi_erlang.erl)
- [test/language/test/ffi_javascript.mjs](test/language/test/ffi_javascript.mjs)
- [test/language/test/ffi_typescript.ts](test/language/test/ffi_typescript.ts)
- [test/language/test/language/bit_array_test.gleam](test/language/test/language/bit_array_test.gleam)
- [test/language/test/language_test.gleam](test/language/test/language_test.gleam)
- [test/project_erlang/gleam.toml](test/project_erlang/gleam.toml)
- [test/project_erlang/manifest.toml](test/project_erlang/manifest.toml)
- [test/project_erlang/src/project.gleam](test/project_erlang/src/project.gleam)
- [test/project_erlang/test/project_test.gleam](test/project_erlang/test/project_test.gleam)
- [test/project_javascript/gleam.toml](test/project_javascript/gleam.toml)
- [test/project_javascript/manifest.toml](test/project_javascript/manifest.toml)
- [test/project_javascript/src/project.gleam](test/project_javascript/src/project.gleam)
- [test/project_javascript/src/project_ffi.mjs](test/project_javascript/src/project_ffi.mjs)
- [test/project_javascript/test/project_test.gleam](test/project_javascript/test/project_test.gleam)
- [test/running_modules/Makefile](test/running_modules/Makefile)

</details>



**Purpose**: This page documents the test infrastructure that validates Gleam language features behave correctly and consistently across all compilation targets (Erlang and JavaScript) and runtime environments (BEAM, Node.js, Deno, Bun). These tests ensure semantic equivalence between backends and catch regressions in language feature implementations.

For information about testing the package compiler itself, see [Package Compiler Tests](#7.2). For JavaScript runtime (prelude) specific tests, see [JavaScript Prelude Tests](#7.3).

## Test Architecture Overview

The language feature testing system operates at multiple levels to ensure comprehensive validation:

```mermaid
graph TB
    subgraph "Integration Tests"
        LangTests["test/language/<br/>End-to-End Feature Tests"]
        Gleeunit["gleeunit Test Runner"]
    end
    
    subgraph "Unit Tests"
        JSTests["compiler-core/src/javascript/tests/<br/>JavaScript Backend Tests"]
        ErlTests["compiler-core/src/erlang/tests/<br/>Erlang Backend Tests"]
        SnapshotTests["insta Snapshot Tests"]
    end
    
    subgraph "Runtime Validation"
        ErlangRuntime["Erlang/BEAM Runtime"]
        NodeJS["Node.js Runtime"]
        Deno["Deno Runtime"]
        Bun["Bun Runtime"]
    end
    
    LangTests --> Gleeunit
    Gleeunit --> ErlangRuntime
    Gleeunit --> NodeJS
    Gleeunit --> Deno
    Gleeunit --> Bun
    
    JSTests --> SnapshotTests
    ErlTests --> SnapshotTests
    
    style LangTests fill:none
    style JSTests fill:none
    style ErlTests fill:none
```

**Sources**: [test/language/test/language_test.gleam:1-8](), [test/language/Makefile:1-27](), [test/javascript_prelude/main.mjs:1-26]()

## Test Directory Structure

| Directory | Purpose | Test Type |
|-----------|---------|-----------|
| `test/language/` | Integration tests for language features | End-to-end compilation and execution |
| `compiler-core/src/javascript/tests/` | JavaScript backend unit tests | Code generation validation with snapshots |
| `compiler-core/src/erlang/tests/` | Erlang backend unit tests | Code generation validation with snapshots |
| `test/javascript_prelude/` | JavaScript runtime tests | Prelude/runtime library validation |

**Sources**: [test/language/test/language_test.gleam:1-8](), [test/javascript_prelude/main.mjs:1-26](), [compiler-core/src/javascript/tests/bit_arrays.rs:1-11](), [compiler-core/src/erlang/tests/bit_arrays.rs:1-5]()

## Running Language Feature Tests

### Test Execution Commands

The `test/language/` directory contains a `Makefile` that orchestrates multi-target testing:

```mermaid
graph LR
    MakeBuild["make build"] --> CleanStep["clean"]
    CleanStep --> ErlangTarget["make erlang"]
    CleanStep --> NodeJSTarget["make nodejs"]
    CleanStep --> DenoTarget["make deno"]
    CleanStep --> BunTarget["make bun"]
    
    ErlangTarget --> CargoRun1["cargo run -- test<br/>--target erlang"]
    NodeJSTarget --> CargoRun2["cargo run -- test<br/>--target javascript<br/>--runtime nodejs"]
    DenoTarget --> CargoRun3["cargo run -- test<br/>--target javascript<br/>--runtime deno"]
    BunTarget --> CargoRun4["cargo run -- test<br/>--target javascript<br/>--runtime bun"]
    
    style MakeBuild fill:none
```

**Commands**:
- `make erlang`: Run tests on Erlang/BEAM [test/language/Makefile:9-11]()
- `make nodejs`: Run tests on JavaScript with Node.js runtime [test/language/Makefile:14-16]()
- `make deno`: Run tests on JavaScript with Deno runtime [test/language/Makefile:19-21]()
- `make bun`: Run tests on JavaScript with Bun runtime [test/language/Makefile:24-26]()
- `make build`: Run all tests (clean + erlang + nodejs + deno) [test/language/Makefile:1-2]()

**Sources**: [test/language/Makefile:1-27]()

### Test Runner Integration

The language tests use `gleeunit` as the test runner, which provides a simple entry point:

```gleam
// test/language/test/language_test.gleam
import gleeunit

pub fn main() {
  gleeunit.main()
}
```

This discovers and runs all test functions following the `*_test` naming convention across the project.

**Sources**: [test/language/test/language_test.gleam:1-8]()

## Backend-Specific Unit Tests

Backend tests validate that the compiler generates correct target code for each language feature. These use Rust-based test macros (e.g., `assert_js!`, `assert_erl!`) to compare generated output against expected results.

### Bit Array Tests
The `bit_arrays.rs` files in both backends test various segments, sizes, and endianness.

- **JavaScript**: Tests construction of bit arrays with `float-big`, `float-little`, and `utf8` segments [compiler-core/src/javascript/tests/bit_arrays.rs:68-87](), [compiler-core/src/javascript/tests/bit_arrays.rs:266-274]().
- **Erlang**: Validates complex segments like `4:int-big, 5.0:little-float` and pattern matching with variables like `<<name_size:8, name:bytes-size(name_size)>>` [compiler-core/src/erlang/tests/bit_arrays.rs:7-13](), [compiler-core/src/erlang/tests/bit_arrays.rs:126-133]().

**Sources**: [compiler-core/src/javascript/tests/bit_arrays.rs:1-11](), [compiler-core/src/erlang/tests/bit_arrays.rs:1-109]()

## JavaScript Prelude Runtime Tests

The JavaScript prelude implements Gleam's runtime semantics in JavaScript and has its own dedicated test suite in `test/javascript_prelude/main.mjs`. This validates core data structures like `List`, `BitArray`, and `Result`.

### Prelude Test Coverage

```mermaid
graph TB
    PreludeTests["test/javascript_prelude/main.mjs"]
    
    PreludeTests --> EqualityTests["Equality Tests<br/>isEqual() function"]
    PreludeTests --> BitArrayTests["BitArray Tests<br/>Construction & Operations"]
    PreludeTests --> ListTests["List Tests<br/>toList, fromArray"]
    PreludeTests --> TypeTests["Type Coercion Tests<br/>sizedInt, sizedFloat"]
    
    BitArrayTests --> BitArrayConstr["new BitArray()"]
    BitArrayTests --> BitArrayOps["toBitArray()"]
    BitArrayTests --> BitArraySlice["bitArraySlice()"]
    
    TypeTests --> SizedInt["sizedInt()"]
    TypeTests --> SizedFloat["sizedFloat()"]
    
    style PreludeTests fill:none
    style BitArrayTests fill:none
```

**Sources**: [test/javascript_prelude/main.mjs:1-26](), [compiler-core/templates/prelude.mjs:10-92]()

### BitArray Runtime Implementation

The JavaScript `BitArray` class provides cross-platform binary data handling.

**Core Properties** ([compiler-core/templates/prelude.mjs:97-180]()):
- `bitSize`: Total size in bits. [compiler-core/templates/prelude.mjs:103]()
- `byteSize`: Total size in bytes (rounded up). [compiler-core/templates/prelude.mjs:111]()
- `bitOffset`: Unused high bits in first byte (0-7). [compiler-core/templates/prelude.mjs:122]()
- `rawBuffer`: Underlying `Uint8Array`. [compiler-core/templates/prelude.mjs:135]()

**Key Methods**:
- `byteAt(index)`: Read byte at index accounting for bit offset. [compiler-core/templates/prelude.mjs:192-198]()
- `equals(other)`: Structural equality with bit-level precision, using faster byte-aligned checks when `bitOffset` is zero. [compiler-core/templates/prelude.mjs:200-258]()

**Sources**: [compiler-core/templates/prelude.mjs:97-260]()

### Prelude Test Assertions

The prelude tests use a custom assertion framework to validate runtime behavior:

**Test Helpers** ([test/javascript_prelude/main.mjs:31-81]()):
- `assertEqual(a, b)`: Compares values using `isEqual`. [test/javascript_prelude/main.mjs:50-56]()
- `assertNotEqual(a, b)`: Inverse of `assertEqual`. [test/javascript_prelude/main.mjs:58-64]()
- `assertThrows(msg, callable)`: Validates that a function call results in an exception. [test/javascript_prelude/main.mjs:66-73]()

**Example Test Cases** ([test/javascript_prelude/main.mjs:160-206]()):
- `new BitArray()` throws with an `ArrayBuffer` or raw array. [test/javascript_prelude/main.mjs:165-172]()
- `new BitArray()` throws with invalid bit size or offset. [test/javascript_prelude/main.mjs:174-197]()
- `toBitArray()` correctly concatenates `Uint8Array`, `BitArray`, and string segments. [test/javascript_prelude/main.mjs:201-256]()

**Sources**: [test/javascript_prelude/main.mjs:31-256]()

## FFI Integration Tests

Foreign Function Interface (FFI) tests ensure that Gleam can correctly call external code on both Erlang and JavaScript targets.

**Gleam FFI Definitions** ([test/language/test/ffi.gleam:3-33]()):
```gleam
@external(erlang, "ffi_erlang", "append")
@external(javascript, "./ffi_javascript.mjs", "append")
pub fn append(a: String, b: String) -> String

@external(erlang, "ffi_erlang", "read_uint16_from_bit_array")
@external(javascript, "./ffi_javascript.mjs", "readUint16FromBitArray")
pub fn read_uint16_from_bit_array(a: BitArray) -> Int
```

**Sources**: [test/language/test/ffi.gleam:3-33]()

## Project-Level Configuration Tests

The repository includes several sample projects to test the build system and configuration resolution across targets.

| Project Path | Primary Target | Notable Configuration |
|--------------|----------------|-----------------------|
| `test/project_erlang/` | Erlang | Mix and Rebar3 dependencies (`bcrypt`, `cowboy`, `certifi`). [test/project_erlang/gleam.toml:4-32]() |
| `test/project_javascript/` | JavaScript | `typescript_declarations = true`, `runtime = "node"`. [test/project_javascript/gleam.toml:3-8]() |

**Sources**: [test/project_erlang/gleam.toml:1-40](), [test/project_javascript/gleam.toml:1-15]()

## Test Data Flow

```mermaid
graph TB
    GleamSource["Gleam Source Code<br/>.gleam files"]
    
    GleamSource --> Parser["Parser"]
    Parser --> AST["Typed AST"]
    
    AST --> ErlangGen["Erlang Generator"]
    AST --> JSGen["JavaScript Generator"]
    
    ErlangGen --> ErlOutput[".erl Files"]
    JSGen --> JSOutput[".mjs Files"]
    
    ErlOutput --> ErlRuntime["BEAM Runtime<br/>Execute Tests"]
    JSOutput --> NodeRuntime["Node.js Runtime<br/>Execute Tests"]
    JSOutput --> DenoRuntime["Deno Runtime<br/>Execute Tests"]
    JSOutput --> BunRuntime["Bun Runtime<br/>Execute Tests"]
    
    ErlRuntime --> Results["Test Results"]
    NodeRuntime --> Results
    DenoRuntime --> Results
    BunRuntime --> Results
    
    style GleamSource fill:none
    style AST fill:none
    style Results fill:none
```

**Sources**: [test/language/Makefile:1-27](), [test/language/test/language_test.gleam:1-8](), [compiler-core/templates/gleam@@main.erl:1-38]()

---

# Page: Package Compiler Tests

# Package Compiler Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [test-commands/cases/escript_ok/.gitignore](test-commands/cases/escript_ok/.gitignore)
- [test-commands/cases/escript_with_dependency/.gitignore](test-commands/cases/escript_with_dependency/.gitignore)
- [test-commands/cases/escript_with_dependency/gleam.toml](test-commands/cases/escript_with_dependency/gleam.toml)
- [test-commands/cases/escript_with_dependency/src/escript_with_dependency.gleam](test-commands/cases/escript_with_dependency/src/escript_with_dependency.gleam)
- [test-commands/src/tests.rs](test-commands/src/tests.rs)
- [test-helpers-rs/src/lib.rs](test-helpers-rs/src/lib.rs)
- [test-output/.gitignore](test-output/.gitignore)
- [test-output/src/lib.rs](test-output/src/lib.rs)
- [test-package-compiler/build.rs](test-package-compiler/build.rs)
- [test-package-compiler/cases/empty_module_warning/src/internal.gleam](test-package-compiler/cases/empty_module_warning/src/internal.gleam)
- [test-package-compiler/cases/empty_module_warning/src/private.gleam](test-package-compiler/cases/empty_module_warning/src/private.gleam)
- [test-package-compiler/cases/empty_module_warning/src/public.gleam](test-package-compiler/cases/empty_module_warning/src/public.gleam)
- [test-package-compiler/src/generated_tests.rs](test-package-compiler/src/generated_tests.rs)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__alias_unqualified_import.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__alias_unqualified_import.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__empty_module_warning.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__empty_module_warning.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_app_generation_with_argument.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_app_generation_with_argument.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_bug_752.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_bug_752.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_escape_names.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_escape_names.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_import.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_import.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_import_shadowing_prelude.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_import_shadowing_prelude.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_nested_qualified_constant.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__erlang_nested_qualified_constant.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__imported_constants.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__imported_constants.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__imported_external_fns.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__imported_external_fns.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__imported_record_constructors.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__imported_record_constructors.snap)
- [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__variable_or_module.snap](test-package-compiler/src/snapshots/test_package_compiler__generated_tests__variable_or_module.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_dev.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_lsp.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_lsp.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_prod.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dep_prod.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_dev.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_dev.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_lsp.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_lsp.snap)
- [test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap](test-project-compiler/src/snapshots/test_project_compiler__generated_tests__with_dev_dep_prod.snap)

</details>



## Purpose and Scope

The Package Compiler Tests validate the complete compilation process of Gleam packages, including module compilation, code generation for both Erlang and JavaScript targets, type checking, import resolution, and artifact generation. This test suite uses snapshot testing to capture and verify the exact output of the compiler.

For testing of individual language features across different runtimes, see [Language Feature Tests](). For JavaScript runtime-specific validation, see [JavaScript Prelude Tests]().

Sources: [test-package-compiler/src/generated_tests.rs:1-4113](), [test-package-compiler/build.rs:1-61]()

## Test Generation Architecture

The test suite uses a code generation approach where test cases are automatically discovered and converted into Rust test functions at build time.

```mermaid
graph LR
    Cases["cases/ directory<br/>Test case folders"]
    BuildScript["build.rs<br/>Test generator"]
    GenTests["generated_tests.rs<br/>Test functions"]
    CargoTest["cargo test<br/>Execution"]
    Insta["insta crate<br/>Snapshot assertions"]
    
    Cases --> BuildScript
    BuildScript --> GenTests
    GenTests --> CargoTest
    CargoTest --> Insta
    
    BuildScript -.->|"Reads directory<br/>std::fs::read_dir"| Cases
    BuildScript -.->|"Writes file<br/>std::fs::write"| GenTests
    Insta -.->|"Compares snapshots<br/>assert_snapshot!"| Snapshots["snapshots/<br/>*.snap files"]
```

**Diagram: Test Generation Pipeline**

The build script at [test-package-compiler/build.rs:6-60]() scans the `cases/` directory and generates a test function for each subdirectory:

| Step | Component | Action |
|------|-----------|--------|
| 1 | `build.rs` | Scans `./cases` directory for test case folders [test-package-compiler/build.rs:17-22]() |
| 2 | `build.rs` | Sorts case names alphabetically [test-package-compiler/build.rs:23]() |
| 3 | `build.rs` | Generates Rust test function for each case [test-package-compiler/build.rs:25-56]() |
| 4 | `build.rs` | Writes output to `src/generated_tests.rs` [test-package-compiler/build.rs:58-59]() |
| 5 | Cargo | Compiles generated tests |
| 6 | Test runner | Executes each test function |
| 7 | `insta` | Validates output against snapshots [test-package-compiler/src/generated_tests.rs:8-16]() |

Sources: [test-package-compiler/build.rs:6-60]()

## Generated Test Structure

Each generated test follows a consistent pattern:

```mermaid
graph TB
    TestFunc["Test Function<br/>fn test_name()"]
    Prepare["crate::prepare()<br/>Compile test case"]
    Assert["insta::assert_snapshot!()<br/>Validate output"]
    
    TestFunc --> Prepare
    Prepare --> Assert
    
    Prepare -.->|"Reads project files"| CaseDir["./cases/test_name/"]
    Prepare -.->|"Compiles package"| Compiler["Package Compiler"]
    Prepare -.->|"Formats output"| Output["Formatted output<br/>string"]
    
    Assert -.->|"Compares with"| Snapshot["snapshots/<br/>test_name.snap"]
    Assert -.->|"Creates if missing"| Snapshot
```

**Diagram: Individual Test Execution Flow**

The generated test functions [test-package-compiler/src/generated_tests.rs:8-4223]() follow this template:

```rust
#[rustfmt::skip]
#[test]
fn test_case_name() {
    let output = crate::prepare("./cases/test_case_name");
    insta::assert_snapshot!(
        "test_case_name",
        output,
        "./cases/test_case_name",
    );
}
```

Each test:
1. Calls `crate::prepare()` with the test case directory path [test-package-compiler/src/generated_tests.rs:10]()
2. Receives formatted compilation output as a string
3. Uses `insta::assert_snapshot!()` to compare against stored snapshot [test-package-compiler/src/generated_tests.rs:11-15]()

Sources: [test-package-compiler/src/generated_tests.rs:8-16](), [test-package-compiler/src/generated_tests.rs:18-27]()

## Snapshot Format and Contents

Snapshots capture the complete compilation output in a structured text format. The `TestCompileOutput` struct is used to collect files and warnings, which are then formatted into the snapshot text using `as_overview_text` [test-helpers-rs/src/lib.rs:15-21]().

```mermaid
graph TB
    Snapshot["Snapshot File<br/>*.snap"]
    
    subgraph "Snapshot Structure"
        Meta["Metadata Section<br/>source, assertion_line,<br/>expression, snapshot_kind"]
        Separator["---"]
        Content["Content Section"]
    end
    
    Snapshot --> Meta
    Meta --> Separator
    Separator --> Content
    
    subgraph "Content Components"
        CacheFiles[".cache files<br/>(binary markers)"]
        GenCode["Generated code<br/>(.erl, .mjs, .d.mts)"]
        AppFiles["Application files<br/>(.app)"]
        Warnings["Warning messages"]
        Errors["Error messages"]
    end
    
    Content --> CacheFiles
    Content --> GenCode
    Content --> AppFiles
    Content --> Warnings
    Content --> Errors
```

**Diagram: Snapshot File Structure**

Example snapshot structure for an Erlang target test:

| Section | Example Path | Purpose |
|---------|--------------|---------|
| Cache files | `/out/lib/the_package/_gleam_artefacts/one.cache` | Module interface cache (binary) [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:5-6]() |
| Cache metadata | `/out/lib/the_package/_gleam_artefacts/one.cache_meta` | Cache metadata [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:8-9]() |
| Generated code | `/out/lib/the_package/_gleam_artefacts/one.erl` | Erlang source code [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:11-19]() |
| Application file | `/out/lib/the_package/ebin/importy.app` | OTP application configuration [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:42-50]() |
| Warnings | `warning: Unused private constructor` | Compiler warnings [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:53-62]() |

Sources: [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:1-72](), [test-helpers-rs/src/lib.rs:21-92]()

## Test Case Structure

Each test case is a minimal Gleam package in the `cases/` directory:

```mermaid
graph TB
    CaseDir["cases/test_case_name/"]
    
    subgraph "Required Files"
        Config["gleam.toml<br/>Package configuration"]
        SrcDir["src/<br/>Source modules"]
    end
    
    subgraph "Optional Files"
        TestDir["test/<br/>Test modules"]
        DevDir["dev/<br/>Dev modules"]
    end
    
    CaseDir --> Config
    CaseDir --> SrcDir
    CaseDir -.-> TestDir
    CaseDir -.-> DevDir
    
    Config -.->|"Specifies"| Target["target = 'erlang'<br/>or 'javascript'"]
    Config -.->|"Defines"| Metadata["name, version,<br/>dependencies"]
    
    SrcDir --> GleamFiles["*.gleam files<br/>Source modules"]
```

**Diagram: Test Case Directory Layout**

Minimal test cases involve a directory containing a `gleam.toml` and Gleam source files. For example, `empty_module_warning` includes several files in its `src/` directory to test specific compiler behaviors [test-package-compiler/cases/empty_module_warning/src/internal.gleam:1]().

Sources: [test-package-compiler/build.rs:17-27](), [test-package-compiler/cases/empty_module_warning/src/internal.gleam:1]()

## Test Coverage Categories

The test suite validates multiple aspects of package compilation:

```mermaid
graph TB
    Tests["Package Compiler Tests"]
    
    subgraph "Code Generation"
        ErlGen["Erlang Generation<br/>erlang_empty,<br/>erlang_import,<br/>erlang_nested"]
        JSGen["JavaScript Generation<br/>javascript_empty,<br/>javascript_import,<br/>javascript_d_ts"]
        AppGen["Application Files<br/>erlang_app_generation"]
    end
    
    subgraph "Import System"
        Imports["Module Imports<br/>imported_constants,<br/>imported_external_fns"]
        Cycles["Cycle Detection<br/>import_cycle,<br/>import_cycle_multi"]
        Shadowing["Import Shadowing<br/>import_shadowed_name_warning"]
    end
    
    subgraph "Module Organization"
        Dupes["Duplicate Detection<br/>duplicate_module,<br/>duplicate_module_dev"]
        Visibility["Module Visibility<br/>dev_importing_test"]
        Nesting["Nested Modules<br/>erlang_nested"]
    end
    
    subgraph "Diagnostics"
        EmptyMod["Empty Modules<br/>empty_module_warning"]
        Warnings["Warning Generation"]
        Errors["Error Messages"]
    end
    
    Tests --> ErlGen
    Tests --> JSGen
    Tests --> AppGen
    Tests --> Imports
    Tests --> Cycles
    Tests --> Shadowing
    Tests --> Dupes
    Tests --> Visibility
    Tests --> Nesting
    Tests --> EmptyMod
    Tests --> Warnings
    Tests --> Errors
```

**Diagram: Test Coverage Areas**

### Erlang Target Tests

Tests validating Erlang-specific code generation:

| Test Name | Purpose |
|-----------|---------|
| `erlang_empty` | Empty module compilation [test-package-compiler/src/generated_tests.rs:108-115]() |
| `erlang_import` | Module import mechanics [test-package-compiler/src/generated_tests.rs:130-137]() |
| `erlang_nested` | Nested module paths (e.g., `one/two.gleam`) [test-package-compiler/src/generated_tests.rs:152-159]() |
| `erlang_escape_names` | Reserved keyword escaping [test-package-compiler/src/generated_tests.rs:119-126]() |
| `erlang_app_generation` | OTP `.app` file generation [test-package-compiler/src/generated_tests.rs:75-82]() |
| `erlang_app_generation_with_argument` | Application supervisor arguments [test-package-compiler/src/generated_tests.rs:86-93]() |

Sources: [test-package-compiler/src/generated_tests.rs:75-159]()

### JavaScript Target Tests

Tests validating JavaScript-specific code generation:

| Test Name | Purpose |
|-----------|---------|
| `javascript_d_ts` | TypeScript declaration file generation [test-package-compiler/src/generated_tests.rs:284-285]() |

Sources: [test-package-compiler/src/generated_tests.rs:284-285]()

### Import and Module Tests

Tests validating module system semantics:

| Test Name | Purpose |
|-----------|---------|
| `import_cycle` | Detect circular dependencies [test-package-compiler/src/generated_tests.rs:218-225]() |
| `import_cycle_multi` | Multi-module circular dependencies [test-package-compiler/src/generated_tests.rs:229-236]() |
| `imported_constants` | Constant value imports [test-package-compiler/src/generated_tests.rs:251-258]() |
| `imported_external_fns` | External function imports [test-package-compiler/src/generated_tests.rs:262-269]() |
| `imported_record_constructors` | Type constructor imports [test-package-compiler/src/generated_tests.rs:273-280]() |
| `alias_unqualified_import` | Import aliasing [test-package-compiler/src/generated_tests.rs:9-16]() |

Sources: [test-package-compiler/src/generated_tests.rs:9-280]()

### Visibility and Organization Tests

Tests validating module visibility rules:

| Test Name | Purpose |
|-----------|---------|
| `dev_importing_test` | Dev modules importing test modules [test-package-compiler/src/generated_tests.rs:20-27]() |
| `duplicate_module` | Duplicate module name detection [test-package-compiler/src/generated_tests.rs:31-38]() |
| `duplicate_module_dev` | Dev module name conflicts [test-package-compiler/src/generated_tests.rs:42-49]() |

Sources: [test-package-compiler/src/generated_tests.rs:20-60]()

### Warning and Error Tests

Tests validating diagnostic output:

Example: The `import_shadowed_name_warning` test case demonstrates how shadowed imports are handled and reported [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:53-72]().

The snapshot captures multiple warnings:

```
//// Warning
warning: Unused private constructor
   ┌─ src/two.gleam:12:3
   │
12 │   Port
   │   ^ This private constructor is never used

Hint: You can safely remove it.
```

Sources: [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:53-72]()

## Snapshot Validation with Insta

The `insta` crate provides the snapshot testing infrastructure. When a test fails due to output changes:

1. `insta` generates a `.snap.new` file with the new output.
2. Developer runs `cargo insta review` to see differences.
3. Developer accepts or rejects changes.
4. Accepted changes update the `.snap` file.

This workflow ensures intentional changes to compiler output are explicitly reviewed.

Sources: [test-package-compiler/src/generated_tests.rs:11-15]()

## Binary Content Representation

Cache files are binary data but are represented in snapshots as text markers to maintain readability while tracking presence and size:

| Marker | Meaning |
|--------|---------|
| `<.cache binary>` | Module interface cache file [test-helpers-rs/src/lib.rs:44]() |
| `<N byte binary>` | General binary data of N bytes [test-helpers-rs/src/lib.rs:54]() |

Sources: [test-helpers-rs/src/lib.rs:43-54](), [test-package-compiler/src/snapshots/test_package_compiler__generated_tests__import_shadowed_name_warning.snap:6-9]()

## Adding New Test Cases

To add a new test case:

1. Create a new directory in `cases/` with a descriptive name.
2. Add a `gleam.toml` configuration file.
3. Add source modules in `src/` directory.
4. Run `cargo test` to generate the test function and initial snapshot.
5. Review the snapshot with `cargo insta review`.

The `build.rs` script [test-package-compiler/build.rs:7]() watches the `cases/` directory, so new test cases are automatically detected on the next build:

```rust
println!("cargo:rerun-if-changed=cases");
```

Sources: [test-package-compiler/build.rs:6-15]()

---

# Page: JavaScript Prelude Tests

# JavaScript Prelude Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [compiler-cli/templates/erlang-shipment-entrypoint.sh](compiler-cli/templates/erlang-shipment-entrypoint.sh)
- [compiler-core/src/erlang/tests/bit_arrays.rs](compiler-core/src/erlang/tests/bit_arrays.rs)
- [compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap](compiler-core/src/erlang/tests/snapshots/gleam_core__erlang__tests__bit_arrays__unicode_character_encoding_in_bit_array_pattern_segment.snap)
- [compiler-core/src/javascript/tests/bit_arrays.rs](compiler-core/src/javascript/tests/bit_arrays.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_on_negative_size_calculation.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__bit_arrays__pattern_match_size_arithmetic.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_in_a_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_in_a_pipeline.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_block.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_block.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_case_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_case_expression.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_function_call.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_function_call.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_panic.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_panic.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_simple_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__echo_with_a_simple_expression.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__module_named_inspect.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__module_named_inspect.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_in_a_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_in_a_pipeline.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_inside_expression.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__echo__multiple_echos_inside_expression.snap)
- [compiler-core/src/tests.rs](compiler-core/src/tests.rs)
- [compiler-core/templates/echo.mjs](compiler-core/templates/echo.mjs)
- [compiler-core/templates/gleam@@main.erl](compiler-core/templates/gleam@@main.erl)
- [compiler-core/templates/prelude.d.mts](compiler-core/templates/prelude.d.mts)
- [compiler-core/templates/prelude.mjs](compiler-core/templates/prelude.mjs)
- [deny.toml](deny.toml)
- [pretty-arena/Cargo.toml](pretty-arena/Cargo.toml)
- [test-output/cases/echo_with_message/gleam.toml](test-output/cases/echo_with_message/gleam.toml)
- [test-output/cases/echo_with_message/src/main.gleam](test-output/cases/echo_with_message/src/main.gleam)
- [test-output/cases/linked_process_exit/gleam.toml](test-output/cases/linked_process_exit/gleam.toml)
- [test-output/cases/linked_process_exit/src/main.gleam](test-output/cases/linked_process_exit/src/main.gleam)
- [test-output/cases/linked_process_exit/src/main_ffi.erl](test-output/cases/linked_process_exit/src/main_ffi.erl)
- [test-output/src/tests/echo.rs](test-output/src/tests/echo.rs)
- [test-output/src/tests/snapshots/test_output__tests__echo__echo_with_message.snap](test-output/src/tests/snapshots/test_output__tests__echo__echo_with_message.snap)
- [test-output/src/tests/snapshots/test_output__tests__echo__erlang-linked_process_exit.snap](test-output/src/tests/snapshots/test_output__tests__echo__erlang-linked_process_exit.snap)
- [test/javascript_prelude/main.mjs](test/javascript_prelude/main.mjs)
- [test/language/test/language_test.gleam](test/language/test/language_test.gleam)

</details>



## Purpose and Scope

This page documents the test suite for the JavaScript prelude (runtime library), which provides core Gleam data structures and utilities when compiling to JavaScript targets. These tests validate the implementation of `BitArray`, `List`, `CustomType`, and associated helper functions defined in `compiler-core/templates/prelude.mjs`.

The suite ensures consistent behavior across supported JavaScript runtimes, including Node.js, Deno, and Bun, specifically focusing on complex operations like unaligned bit manipulation, type coercions, and structural equality. It also validates the `echo` utility used for runtime inspection.

**Sources:** [test/javascript_prelude/main.mjs:1-80](), [compiler-core/templates/prelude.mjs:1-100](), [compiler-core/templates/echo.mjs:1-25]()

## Test Structure

### Test Location and Organization

The JavaScript prelude tests are located in `test/javascript_prelude/` with the following structure:

| File | Purpose |
|------|---------|
| `main.mjs` | Main test suite with inline test cases [test/javascript_prelude/main.mjs:1-548]() |
| `prelude.mjs` | Copied from `compiler-core/templates/prelude.mjs` during test execution |
| `echo.mjs` | Copied from `compiler-core/templates/echo.mjs` for runtime validation |

**Sources:** [test/javascript_prelude/main.mjs:4-26](), [compiler-core/templates/prelude.mjs:1-100]()

### Test Runner Implementation

The test runner is implemented directly in `test/javascript_prelude/main.mjs` without external dependencies. It tracks test results using simple counters and ANSI escape codes for reporting [test/javascript_prelude/main.mjs:28-40]().

```javascript
let failures = 0;
let passes = 0;

function pass() {
  process.stdout.write(`\u001b[${32}m.\u001b[${0}m`);  // Green dot
  passes++;
}

function fail(message) {
  console.log("");
  console.assert(false, message);
  failures++;
}
```

The test framework provides four assertion helpers:
- `assertEqual(a, b)`: Validates equality using `isEqual()` from the prelude [test/javascript_prelude/main.mjs:50-56]().
- `assertNotEqual(a, b)`: Validates inequality [test/javascript_prelude/main.mjs:58-64]().
- `assertThrows(msg, callable)`: Validates that a function throws an error [test/javascript_prelude/main.mjs:66-73]().
- `assert(msg, value)`: Basic boolean assertion [test/javascript_prelude/main.mjs:75-81]().

**Sources:** [test/javascript_prelude/main.mjs:28-81]()

### Test Execution Flow

```mermaid
flowchart TB
    Start["Test Execution Start"]
    Copy["Copy prelude.mjs & echo.mjs<br/>from compiler-core/templates/"]
    Run["Run main.mjs (Node/Deno/Bun)"]
    Import["Import prelude classes<br/>(BitArray, List, etc.)"]
    Tests["Execute test cases"]
    Exit["Exit with status code<br/>(0 if all pass, 1 if failures)"]
    
    Start --> Copy
    Copy --> Run
    Run --> Import
    Import --> Tests
    Tests --> Exit
    
    Tests --> PassCount["Track passes:<br/>process.stdout.write('.')"]
    Tests --> FailCount["Track failures:<br/>console.assert(false, msg)"]
```

**Sources:** [test/javascript_prelude/main.mjs:4-26](), [test/javascript_prelude/main.mjs:31-40]()

## Prelude Component Architecture

The prelude defines the core classes and functions that represent Gleam's semantics in the JavaScript runtime.

```mermaid
classDiagram
    class CustomType {
        +withFields(fields)
    }
    
    class List {
        +fromArray(array, tail)
        +toArray()
        +atLeastLength(desired)
        +hasLength(desired)
        +countLength()
        +[Symbol.iterator]()
    }
    
    class Empty {
        <<extends List>>
    }
    
    class NonEmpty {
        <<extends List>>
        +head
        +tail
    }
    
    class BitArray {
        +bitSize: number
        +byteSize: number
        +bitOffset: number
        +rawBuffer: Uint8Array
        +byteAt(index)
        +equals(other)
    }
    
    class UtfCodepoint {
        +value: string
    }
    
    List <|-- Empty
    List <|-- NonEmpty
    CustomType <|-- Ok
    CustomType <|-- Error
    
    note for BitArray "Represents unaligned bit sequences<br/>with bit-level precision"
    note for List "Immutable singly-linked list<br/>with iterator support"
```

**Sources:** [compiler-core/templates/prelude.mjs:1-180](), [compiler-core/templates/prelude.d.mts:78-87](), [compiler-core/templates/prelude.d.mts:105-125]()

## Test Coverage by Component

### BitArray Tests

The test suite validates `BitArray` construction, validation, and comparison. Gleam's `BitArray` differs from standard `Uint8Array` by supporting arbitrary bit lengths and offsets [compiler-core/templates/prelude.mjs:97-135]().

| Test Category | Functions Tested | Description |
|--------------|------------------|-------------|
| Construction | `new BitArray()`, `toBitArray()` | Validates construction from `Uint8Array` with optional bit sizes/offsets [test/javascript_prelude/main.mjs:160-204](). |
| Validation | Constructor checks | Ensures `BitArray` throws on invalid buffers, negative sizes, or offsets > 7 [test/javascript_prelude/main.mjs:165-197](). |
| Equality | `BitArray.equals()` | Compares bit arrays even when bit-offsets differ [compiler-core/templates/prelude.mjs:200-258](). |
| Integer Encoding | `sizedInt()` | Tests conversion between bit segments and JS `Number`/`BigInt` [test/javascript_prelude/main.mjs:208-231](). |

**Sources:** [test/javascript_prelude/main.mjs:160-231](), [compiler-core/templates/prelude.mjs:151-180](), [compiler-core/templates/prelude.mjs:200-258]()

### Equality and Echo Tests

The `isEqual` helper in the prelude performs deep structural equality checks [test/javascript_prelude/main.mjs:51](). The `echo` utility provides runtime inspection, handling various environments and circular references [compiler-core/templates/echo.mjs:1-25](), [compiler-core/templates/echo.mjs:83-85]().

```mermaid
flowchart LR
    subgraph "isEqual() Logic"
        P["Primitives<br/>(Bool, Int, Float, Nil)"]
        R["Result types<br/>(Ok, Error)"]
        C["Custom Types<br/>(Records)"]
        B["BitArrays<br/>(Bit-level comparison)"]
    end
    
    subgraph "echo() Output"
        E1["Node.js: process.stderr.write"]
        E2["Deno: Deno.stderr.writeSync"]
        E3["Browser: console.log"]
    end
    
    P --> Eq["isEqual(a, b)"]
    R --> Eq
    C --> Eq
    B --> Eq
    
    Eq --> Insp["Echo$Inspector.inspect(v)"]
    Insp --> E1
    Insp --> E2
    Insp --> E3
```

The `Echo$Inspector` class uses `Object.keys` to inspect `CustomType` records and `Symbol.iterator` for `List` types [compiler-core/templates/echo.mjs:136-145](), [compiler-core/templates/echo.mjs:156-176]().

**Sources:** [test/javascript_prelude/main.mjs:97-156](), [compiler-core/templates/echo.mjs:9-22](), [compiler-core/templates/echo.mjs:83-103]()

### Snapshot Testing for Echo

The `test-output` suite verifies `echo` behavior across runtimes by capturing `stderr` and comparing it against snapshots. This ensures that Gleam's runtime inspection remains consistent whether running on Erlang or JavaScript (Node/Deno/Bun) [test-output/src/tests/echo.rs:96-127]().

| Snapshot Name | Target | Runtime |
|---------------|--------|---------|
| `javascript-nodejs-echo_bitarray` | JavaScript | Node.js |
| `javascript-deno-echo_bool` | JavaScript | Deno |
| `erlang-echo_custom_type` | Erlang | BEAM |

**Sources:** [test-output/src/tests/echo.rs:150-242](), [test-output/src/tests/echo.rs:129-148]()

## Integer and Float Encoding

The prelude handles Gleam's bit array semantics by converting values into buffers via `sizedInt` and `sizedFloat`.

### Integer Encoding Strategies

The `sizedInt` function selects an encoding strategy based on bit size:
- **Small Integers**: Uses standard JavaScript `Number` for sizes up to 32 bits.
- **Large Integers**: Uses `BigInt` to avoid precision loss for sizes greater than 32 bits.

The test suite validates wrapping behavior for out-of-range values (e.g., `256` wrapping to `0` in an 8-bit segment) [test/javascript_prelude/main.mjs:208-231]().

**Sources:** [compiler-core/templates/prelude.d.mts:136-143](), [test/javascript_prelude/main.mjs:208-231]()

### Float Conversion

Float conversion supports 32-bit and 64-bit IEEE 754 formats. The `sizedFloat` function handles the conversion of Gleam floats into `Uint8Array` representations [compiler-core/templates/prelude.d.mts:152-156]().

**Sources:** [compiler-core/templates/prelude.d.mts:152-156](), [compiler-core/src/javascript/tests/bit_arrays.rs:57-65]()

## Cross-Runtime Validation

The `echo` implementation explicitly checks the environment to select the appropriate output stream:
- **Node.js**: `globalThis.process.stderr.write` [compiler-core/templates/echo.mjs:9-12]()
- **Deno**: `globalThis.Deno.stderr.writeSync` [compiler-core/templates/echo.mjs:13-16]()
- **Other**: `globalThis.console.log` [compiler-core/templates/echo.mjs:18-22]()

The `run_and_capture_output` function in the `test-output` suite automates this validation by spawning the relevant runtime process and capturing its `stderr` for comparison [test-output/src/tests/echo.rs:54-94]().

**Sources:** [compiler-core/templates/echo.mjs:9-22](), [test-output/src/tests/echo.rs:54-94]()

---

# Page: CI/CD and Release

# CI/CD and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-container/action.yml](.github/actions/build-container/action.yml)
- [.github/actions/build-release/action.yml](.github/actions/build-release/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)
- [licence-bundler/.gitignore](licence-bundler/.gitignore)
- [licence-bundler/README.md](licence-bundler/README.md)
- [licence-bundler/gleam.toml](licence-bundler/gleam.toml)
- [licence-bundler/manifest.toml](licence-bundler/manifest.toml)
- [licence-bundler/src/licence_bundler.gleam](licence-bundler/src/licence_bundler.gleam)
- [licence-bundler/test/licence_bundler_test.gleam](licence-bundler/test/licence_bundler_test.gleam)

</details>



This document provides an overview of the continuous integration, testing, release pipeline, and distribution infrastructure for the Gleam compiler. It covers the GitHub Actions workflows that validate pull requests, build release binaries, generate security artifacts, and publish container images.

For detailed information about specific aspects, see:
- [Continuous Integration](#8.1) for CI matrix testing and validation
- [Release Pipeline](#8.2) for binary builds, code signing, and SBoM generation
- [Container Images](#8.3) for multi-platform Docker image builds

## Workflow Architecture

The Gleam repository uses four primary GitHub Actions workflows that orchestrate testing, building, and distribution:

Title: Gleam CI/CD Workflow Orchestration
```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(ci.yaml)"]
        MainPush["Push to main<br/>(ci.yaml)"]
        TagPush["Version Tag v*<br/>(release.yaml)"]
        Schedule["Daily at 00:45 UTC<br/>(release-nightly.yaml)"]
        Published["Release Published<br/>(release-containers.yaml)"]
    end
    
    subgraph "Workflows"
        CI[".github/workflows/ci.yaml<br/>Test & Validate"]
        Release[".github/workflows/release.yaml<br/>Build Tagged Release"]
        Nightly[".github/workflows/release-nightly.yaml<br/>Build Nightly Release"]
        Containers[".github/workflows/release-containers.yaml<br/>Publish Containers"]
    end
    
    subgraph "Shared Actions"
        BuildRelease[".github/actions/build-release<br/>Build & Sign Binaries"]
        BuildContainer[".github/actions/build-container<br/>Build Docker Images"]
    end
    
    subgraph "Outputs"
        Artifacts["GitHub Artifacts<br/>Test Results"]
        GHRelease["GitHub Releases<br/>Binary Archives"]
        GHCR["ghcr.io/gleam-lang<br/>Container Registry"]
    end
    
    PR --> CI
    MainPush --> CI
    TagPush --> Release
    Schedule --> Nightly
    Published --> Containers
    
    CI --> Artifacts
    
    Release --> BuildRelease
    Nightly --> BuildRelease
    
    BuildRelease --> GHRelease
    
    Nightly --> BuildContainer
    Containers --> BuildContainer
    
    BuildContainer --> GHCR
```

**Sources:** [.github/workflows/ci.yaml:1-10](), [.github/workflows/release.yaml:1-5](), [.github/workflows/release-nightly.yaml:1-6](), [.github/workflows/release-containers.yaml:1-5]()

## Build Matrix and Targets

The CI and release pipelines test and build for multiple platforms and architectures. The matrix is defined across `ci.yaml` and `release.yaml` workflows:

| Target | Operating System | Architecture | Cargo Tool | Integration Tests |
|--------|-----------------|--------------|------------|-------------------|
| `x86_64-unknown-linux-gnu` | ubuntu-latest | x86-64 | cargo | ✓ |
| `x86_64-unknown-linux-musl` | ubuntu-latest | x86-64 | cross | ✓ |
| `aarch64-unknown-linux-gnu` | ubuntu-latest | aarch64 | cross | ✗ (cross-compile) |
| `aarch64-unknown-linux-musl` | ubuntu-latest | aarch64 | cross | ✗ (cross-compile) |
| `x86_64-apple-darwin` | macos-15-intel | x86_64 | cargo | ✓ |
| `aarch64-apple-darwin` | macos-latest | arm64 | cargo | ✓ |
| `x86_64-pc-windows-msvc` | windows-2022 | x86-64 | cargo | ✓ |
| `aarch64-pc-windows-msvc` | windows-11-arm | arm64 | cargo | ✗ |
| `wasm32-unknown-unknown` | ubuntu-latest | wasm | wasm-pack | N/A |

**Runtime Environment Versions:**
- Erlang/OTP: 29 [[.github/workflows/ci.yaml:103-103]()]
- Elixir: 1.19 [[.github/workflows/ci.yaml:104-104]()]
- Rebar3: 3 [[.github/workflows/ci.yaml:105-105]()]
- Node.js: 25 [[.github/workflows/ci.yaml:110-110]()]
- Deno: 2.2 [[.github/workflows/ci.yaml:115-115]()]
- Bun: 1.2 [[.github/workflows/ci.yaml:120-120]()]

**Sources:** [.github/workflows/ci.yaml:28-79](), [.github/workflows/release.yaml:23-59]()

## Test Coverage

The CI workflow executes multiple categories of tests to ensure correctness across platforms and targets:

Title: CI Test Execution Flow
```mermaid
graph LR
    subgraph "Unit Tests"
        CargoTest["cargo test --workspace<br/>Rust unit tests"]
    end
    
    subgraph "Integration Tests"
        ProjectErlang["test/project_erlang/<br/>Erlang target"]
        ProjectJS["test/project_javascript/<br/>JavaScript target"]
        Export["gleam export<br/>erlang-shipment,<br/>package-interface"]
    end
    
    subgraph "Language Tests"
        LangErlang["test/language/<br/>Erlang runtime"]
        LangNode["test/language/<br/>Node.js runtime"]
        LangDeno["test/language/<br/>Deno runtime"]
        LangBun["test/language/<br/>Bun runtime"]
    end
    
    Matrix["Test Matrix<br/>7 platforms"] --> CargoTest
    Matrix --> ProjectErlang
    Matrix --> LangErlang
    
    ProjectErlang --> Export
    LangErlang --> LangNode
    LangErlang --> LangDeno
    LangErlang --> LangBun
```

**Sources:** [.github/workflows/ci.yaml:152-168](), [.github/workflows/ci.yaml:169-212]()

## Release Artifact Generation

When a version tag (e.g., `v1.0.0`) is pushed, the release pipeline generates multiple artifacts for distribution:

Title: Release Artifact Production Pipeline
```mermaid
graph TB
    subgraph "Build Process"
        Source["Source Code<br/>git tag v*"]
        Compile["cargo build --release<br/>or wasm-pack build"]
        Sign["Windows Code Signing<br/>azure/trusted-signing-action"]
        Archive["Create Archive<br/>7z or tar"]
    end
    
    subgraph "Security Artifacts"
        SBoM["Software Bill of Materials<br/>cargo-sbom install"]
        Hashes["Checksums<br/>sha256sum / sha512sum"]
        Provenance["SLSA Provenance<br/>github/attestation-action"]
    end
    
    subgraph "Distribution"
        GHRelease["GitHub Release<br/>gh release create"]
        Assets["Release Assets<br/>Per-platform archives"]
    end
    
    Source --> Compile
    Compile --> Sign
    Sign --> Archive
    
    Archive --> SBoM
    Archive --> Hashes
    Archive --> Provenance
    
    Archive --> Assets
    SBoM --> Assets
    Hashes --> Assets
    Provenance --> Assets
    
    Assets --> GHRelease
```

**Sources:** [.github/actions/build-release/action.yml:60-155](), [.github/workflows/release.yaml:94-116]()

## Security and Supply Chain Features

The release pipeline implements several security best practices:

### Windows Code Signing

Windows binaries are signed using Azure Trusted Signing to establish authenticity [[.github/actions/build-release/action.yml:109-118]()]:

The signing process uses federated OIDC credentials via `azure/login` [[.github/actions/build-release/action.yml:122-128]()] and the `azure/artifact-signing-action` [[.github/actions/build-release/action.yml:129-141]()] to sign `gleam.exe` [[.github/actions/build-release/action.yml:136-136]()].

### Software Bill of Materials (SBoM)

SBoM formats (SPDX and CycloneDX) are generated using `cargo install cargo-sbom@~0.9.1` [[.github/actions/build-release/action.yml:65-69]()]. These files are included in the release outputs [[.github/actions/build-release/action.yml:51-52]()].

### SLSA Provenance Attestation

SLSA provenance and attestations are generated during the release process [[.github/workflows/release.yaml:19-21]()] and nightly builds [[.github/workflows/release-nightly.yaml:51-52]()]. This cryptographically links the binary to the source repository and build environment.

## Nightly Builds

The nightly workflow runs daily via cron schedule [[.github/workflows/release-nightly.yaml:6-6]()]. It includes logic to skip runs if no commits occurred in the last 24 hours [[.github/workflows/release-nightly.yaml:32-36]()].

The script `./bin/add-nightly-suffix-to-versions.sh` is used to update version strings before building [[.github/workflows/release-nightly.yaml:100-102]()].

**Sources:** [.github/workflows/release-nightly.yaml:1-133]()

## Container Image Distribution

Container images are built for 10 different base images [[.github/workflows/release-containers.yaml:20-30]()]:

| Base Image | Purpose |
|------------|----------|
| `scratch` | Minimal static binary [[.github/workflows/release-containers.yaml:21-21]()] |
| `erlang` | Default BEAM runtime [[.github/workflows/release-containers.yaml:22-22]()] |
| `node` | JavaScript runtime [[.github/workflows/release-containers.yaml:28-28]()] |
| `elixir` | Elixir interoperability [[.github/workflows/release-containers.yaml:25-25]()] |

All images support multi-platform builds (amd64/arm64) using `docker/build-push-action` [[.github/actions/build-container/action.yml:75-80]()].

**Sources:** [.github/workflows/release-containers.yaml:1-45](), [.github/actions/build-container/action.yml:1-114]()

## Generated Project CI

When users run `gleam new` [[compiler-cli/src/new.rs:248-251]()], the CLI generates a basic GitHub Actions workflow at `.github/workflows/test.yml` [[compiler-cli/src/new.rs:75-75]()].

Title: Generated Project CI Template
```mermaid
graph TD
    Start["on: push/pull_request"] --> Checkout["actions/checkout@v7"]
    Checkout --> SetupBEAM["erlef/setup-beam@v1"]
    SetupBEAM --> Deps["gleam deps download"]
    Deps --> Test["gleam test"]
    Test --> Format["gleam format --check src test"]
```

The template uses fixed versions for Erlang and Gleam based on compiler constants:
- `ERLANG_OTP_VERSION`: "29" [[compiler-cli/src/new.rs:23-23]()]
- `REBAR3_VERSION`: "3" [[compiler-cli/src/new.rs:24-24]()]
- `ELIXIR_VERSION`: "1" [[compiler-cli/src/new.rs:25-25]()]

**Sources:** [compiler-cli/src/new.rs:150-175](), [compiler-cli/src/new/tests.rs:33-33]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)

</details>



## Purpose and Scope

This page documents the continuous integration (CI) testing infrastructure that validates code quality, correctness, and cross-platform compatibility for the Gleam compiler. The CI system runs on every pull request and push to main, executing unit tests, integration tests, linting, and cross-platform builds across seven distinct targets.

For information about building release binaries and creating distributions, see [Release Pipeline (8.2)](). For container image builds and publication, see [Container Images (8.3)]().

Sources: [.github/workflows/ci.yaml:1-10]()

---

## Workflow Triggers and Configuration

The CI workflow is triggered by:
- **Pull requests** (excluding changes to `CHANGELOG.md` and `docs/**`) [[.github/workflows/ci.yaml:3-6]()]
- **Pushes to main branch** [[.github/workflows/ci.yaml:7-9]()]
- **Manual workflow dispatch** [[.github/workflows/ci.yaml:10]()]

The workflow enforces strict build settings through environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CARGO_TERM_COLOR` | `always` | Enable colored output in logs [[.github/workflows/ci.yaml:13]()] |
| `RUSTFLAGS` | `"-D warnings"` | Treat all warnings as errors [[.github/workflows/ci.yaml:14]()] |
| `CARGO_INCREMENTAL` | `0` | Disable incremental compilation for CI consistency [[.github/workflows/ci.yaml:15]()] |
| `CARGO_PROFILE_DEV_DEBUG` | `0` | Disable debug info to speed up builds [[.github/workflows/ci.yaml:16]()] |
| `CARGO_PROFILE_TEST_DEBUG` | `0` | Disable debug info in test builds [[.github/workflows/ci.yaml:17]()] |
| `CROSS_CONTAINER_UID` | `0` | Set container UID for cross-compilation [[.github/workflows/ci.yaml:18]()] |

Concurrency control ensures only one CI run executes per branch/PR at a time, canceling in-progress runs when new commits are pushed [[.github/workflows/ci.yaml:23-25]()].

Sources: [.github/workflows/ci.yaml:2-25]()

---

## CI Job Architecture

```mermaid
graph TB
    PR["Pull Request / Push to main"]
    
    subgraph "Parallel Jobs"
        Test["test<br/>(Multi-platform Matrix)"]
        TestWASM["test-wasm<br/>(WASM Compilation)"]
        RustFmt["rustfmt<br/>(Code Formatting)"]
        Validate["validate<br/>(Dependencies & Commits)"]
        LintBuild["lint-build<br/>(Clippy + Build)"]
        CodeQL["CodeQL Advanced<br/>(Security Analysis)"]
    end
    
    TestProjects["test-projects<br/>(Integration Tests)"]
    
    PR --> Test
    PR --> TestWASM
    PR --> RustFmt
    PR --> Validate
    PR --> LintBuild
    PR --> CodeQL
    
    LintBuild --> TestProjects
```

**CI Job Dependency Flow**

The CI workflow executes several main jobs:

1. **`test`** - Multi-platform matrix testing with unit and integration tests [[.github/workflows/ci.yaml:28-256]()]
2. **`test-wasm`** - WebAssembly compilation testing [[.github/workflows/ci.yaml:309-331]()]
3. **`rustfmt`** - Code formatting validation [[.github/workflows/ci.yaml:333-347]()]
4. **`validate`** - Dependency checks via `cargo-deny` and commit validation [[.github/workflows/ci.yaml:349-376]()]
5. **`lint-build`** - Linting with `cargo clippy` and artifact build [[.github/workflows/ci.yaml:378-407]()]
6. **`test-projects`** - Language feature tests using pre-built binary (depends on `lint-build`) [[.github/workflows/ci.yaml:408-504]()]
7. **`CodeQL Advanced`** - Static analysis for security issues in Rust, JS/TS, and Actions [[.github/workflows/codeql.yml:4-49]()]

Sources: [.github/workflows/ci.yaml:27-504](), [.github/workflows/codeql.yml:4-49]()

---

## Multi-Platform Test Matrix

The primary `test` job runs across 7 platform targets with varying levels of integration testing:

```mermaid
graph TB
    subgraph "Linux x86_64"
        LinuxGNU["x86_64-unknown-linux-gnu<br/>OS: ubuntu-latest<br/>Tool: cargo<br/>Integration: ✓"]
        LinuxMusl["x86_64-unknown-linux-musl<br/>OS: ubuntu-latest<br/>Tool: cross<br/>Integration: ✓"]
    end
    
    subgraph "Linux ARM64"
        LinuxARM["aarch64-unknown-linux-gnu<br/>OS: ubuntu-latest<br/>Tool: cross<br/>Integration: ✗"]
        LinuxARMMusl["aarch64-unknown-linux-musl<br/>OS: ubuntu-latest<br/>Tool: cross<br/>Integration: ✗"]
    end
    
    subgraph "macOS"
        MacIntel["x86_64-apple-darwin<br/>OS: macos-15-intel<br/>Tool: cargo<br/>Integration: ✓"]
        MacARM["aarch64-apple-darwin<br/>OS: macos-latest<br/>Tool: cargo<br/>Integration: ✓"]
    end
    
    subgraph "Windows"
        Win["x86_64-pc-windows-msvc<br/>OS: windows-2022<br/>Tool: cargo<br/>Integration: ✓"]
    end
```

**Platform Test Matrix Architecture**

### Build Tools

- **cargo**: Native Rust compiler (used when target matches host architecture) [[.github/workflows/ci.yaml:47, 67, 73, 78]()]
- **cross**: Cross-compilation tool using Docker containers (used for musl and ARM builds on x86_64) [[.github/workflows/ci.yaml:52, 57, 62]()]

### Integration Test Exclusions

ARM targets (`aarch64-unknown-linux-gnu`, `aarch64-unknown-linux-musl`) do not run integration tests because the GitHub Actions runners are x86_64-based and cannot execute ARM binaries [[.github/workflows/ci.yaml:58, 63]()].

Similarly, when using `cross` (which runs in containers), the `test-output` and `test-commands` tests are excluded because they require environment binaries (like `escript`) not available inside the cross-compilation container [[.github/workflows/ci.yaml:156-160, 164-166]()]:

```yaml
args: >-
  --workspace
  --target ${{ matrix.target }}
  ${{ ((matrix.run-integration-tests && matrix.cargo-tool == 'cargo')
        && ' ')
        || '--exclude test-output --exclude test-commands' }}
```

Sources: [.github/workflows/ci.yaml:28-167]()

---

## Runtime Dependencies Installation

The CI system installs multiple runtime environments to support Gleam's multi-target nature:

### Erlang/Elixir Stack
The `erlef/setup-beam` action installs the BEAM ecosystem [[.github/workflows/ci.yaml:101-105]()]:
- **OTP**: 29
- **Elixir**: 1.19
- **Rebar3**: 3

### JavaScript Runtimes

| Runtime | Version | Purpose |
|---------|---------|---------|
| Node.js | 25 | Primary JavaScript runtime [[.github/workflows/ci.yaml:108-110]()] |
| Deno | 2.2 | Alternative JavaScript runtime testing [[.github/workflows/ci.yaml:113-115]()] |
| Bun | 1.2 | Fast JavaScript runtime testing [[.github/workflows/ci.yaml:118-120]()] |

### Rust Toolchain
The stable Rust toolchain is installed with platform-specific targets using `dtolnay/rust-toolchain` [[.github/workflows/ci.yaml:94-98]()]. Dependency caching is handled by `Swatinem/rust-cache` with a key based on the target architecture [[.github/workflows/ci.yaml:123-125]()].

Sources: [.github/workflows/ci.yaml:85-126]()

---

## Unit and Workspace Tests

The `test` job runs the full Cargo workspace test suite [[.github/workflows/ci.yaml:152-167]()]:

```bash
cargo test --workspace --target ${{ matrix.target }}
```

The workspace includes:
- **compiler-core**: Core compilation pipeline tests
- **compiler-cli**: CLI command tests
- **compiler-wasm**: WASM interface tests
- **test-output**: Output verification tests (excluded when using `cross`) [[.github/workflows/ci.yaml:166]()]

### Binary Architecture Verification
After building, the CI verifies the binary matches the expected architecture using the `file` utility to prevent silent cross-compilation mismatches [[.github/workflows/ci.yaml:135-150]()].

Sources: [.github/workflows/ci.yaml:133-167]()

---

## Integration Test Suite

```mermaid
graph TB
    subgraph "Project-Based Tests"
        ProjErl["test/project_erlang<br/>Run, Check, Test, Docs"]
        ProjJS["test/project_javascript<br/>Run, Check, Test, Docs"]
        ProjPath["test/project_path_deps<br/>Local Dependencies"]
        ProjGit["test/project_git_deps<br/>Git Dependencies"]
    end
    
    subgraph "Export Command Tests"
        ExportShip["erlang-shipment Export<br/>+ entrypoint.sh/ps1"]
        ExportIntf["package-interface Export<br/>interface.json"]
        ExportInfo["package-information Export<br/>gleam.json"]
    end
    
    subgraph "Edge Case Tests"
        RootDep["root_package_not_compiled<br/>Dependency Isolation"]
        MultiNS["multi_namespace<br/>Namespace Handling"]
        SubdirFFI["subdir_ffi<br/>FFI in Subdirectories"]
        Unicode["unicode_path ⭐<br/>Unicode Path Handling"]
        Assert["assert<br/>Assert Behavior"]
        DefMain["publishing_default_main<br/>Default Main Validation"]
    end
```

**Integration Test Coverage**

### Project Tests
The CI runs complete build cycles on real Gleam projects. For Erlang projects, it executes `gleam run`, `gleam check`, `gleam test`, and `gleam docs build` [[.github/workflows/ci.yaml:169-176]()]. A separate directory `test/project_erlang_windows` is used for Windows-specific validation [[.github/workflows/ci.yaml:178-185]()].

### Export Commands
The CI validates all export formats:
1. **erlang-shipment**: Standalone Erlang releases, verified by running the generated `entrypoint.sh` or `entrypoint.ps1` [[.github/workflows/ci.yaml:187-199]()].
2. **package-interface**: JSON interface files (`interface.json`) used for documentation and interop [[.github/workflows/ci.yaml:201-214]()].
3. **package-information**: Package metadata (`gleam.json`) [[.github/workflows/ci.yaml:216-219]()].

### Project Generation Test
The CI validates the `gleam new` command by creating a fresh project and verifying that `gleam run`, `gleam test`, and dependency management (`gleam add`) work correctly in the generated environment [[.github/workflows/ci.yaml:265-307]()]. This ensures the templates and logic in `compiler-cli/src/new.rs` are functional [[compiler-cli/src/new.rs:40-49, 248-253]()].

Sources: [.github/workflows/ci.yaml:168-307](), [compiler-cli/src/new.rs:40-253]()

---

## Language Feature Tests

The `test-projects` job runs comprehensive language feature tests across all supported runtimes. It specifically tests the Erlang, Node.js, Deno, and Bun targets using a pre-built binary from the `lint-build` job [[.github/workflows/ci.yaml:408-504]()].

Sources: [.github/workflows/ci.yaml:408-504]()

---

## Code Quality and Validation

### Formatting and Linting
- **rustfmt**: Ensures all Rust code follows standards via `cargo fmt --all -- --check` [[.github/workflows/ci.yaml:333-347]()].
- **clippy**: Runs the Rust linter with warnings treated as errors via `cargo clippy --workspace` [[.github/workflows/ci.yaml:378-407]()].
- **zizmor**: Audits GitHub Actions workflows for security vulnerabilities [[.github/workflows/codeql.yml:52-64]()].

### Dependency and Security Audit
The `validate` job uses `cargo-deny` to check for security advisories and license compliance [[.github/workflows/ci.yaml:349-376]()].

Sources: [.github/workflows/ci.yaml:333-407](), [.github/workflows/codeql.yml:52-64]()

---

## Generated CI Template for New Projects

When developers run `gleam new`, a GitHub Actions workflow is automatically generated at `.github/workflows/test.yml` using the logic in `compiler-cli/src/new.rs` [[compiler-cli/src/new.rs:75, 150-175]()].

```rust
// compiler-cli/src/new.rs:150-175
r#"name: test

on:
  push:
    branches:
      - master
      - main
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: erlef/setup-beam@v1
        with:
          otp-version: "{ERLANG_OTP_VERSION}"
          gleam-version: "{gleam_version}"
          rebar3-version: "{REBAR3_VERSION}"
          # elixir-version: "{ELIXIR_VERSION}"
      - run: gleam deps download
      - run: gleam test
      - run: gleam format --check src test
"#,
```

The version constants used in the template are:
- `ERLANG_OTP_VERSION`: "29" [[compiler-cli/src/new.rs:23]()]
- `REBAR3_VERSION`: "3" [[compiler-cli/src/new.rs:24]()]
- `ELIXIR_VERSION`: "1" [[compiler-cli/src/new.rs:25]()]

Sources: [compiler-cli/src/new.rs:23-25, 150-175]()

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-container/action.yml](.github/actions/build-container/action.yml)
- [.github/actions/build-release/action.yml](.github/actions/build-release/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [RELEASE.md](RELEASE.md)
- [changelog/v1.16.md](changelog/v1.16.md)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__bit_array_match_on_integer_over_js_limit.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__bit_array_match_on_integer_over_js_limit.snap)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__bit_array_match_on_integer_over_js_limit_1.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__bit_array_match_on_integer_over_js_limit_1.snap)
- [compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__bit_array_match_on_integer_over_js_limit_with_unit.snap](compiler-core/src/type_/tests/snapshots/gleam_core__type___tests__warnings__bit_array_match_on_integer_over_js_limit_with_unit.snap)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)
- [licence-bundler/.gitignore](licence-bundler/.gitignore)
- [licence-bundler/README.md](licence-bundler/README.md)
- [licence-bundler/gleam.toml](licence-bundler/gleam.toml)
- [licence-bundler/manifest.toml](licence-bundler/manifest.toml)
- [licence-bundler/src/licence_bundler.gleam](licence-bundler/src/licence_bundler.gleam)
- [licence-bundler/test/licence_bundler_test.gleam](licence-bundler/test/licence_bundler_test.gleam)

</details>



## Purpose and Scope

This document describes the automated release pipeline that builds, signs, and distributes Gleam compiler binaries and container images. The pipeline handles version-tagged releases, nightly builds, and multi-platform binary compilation with comprehensive security attestations and Software Bill of Materials (SBoM) generation.

For information about continuous integration testing, see [Continuous Integration](8.1). For details on container image variants, see [Container Images](8.3).

## Release Triggers

The release pipeline activates through three primary workflows:

1.  **Version Release**: Triggered when a version tag matching `v*` is pushed to the repository [[.github/workflows/release.yaml:1-5]](). This creates draft releases on GitHub with signed binaries and full attestation.
2.  **Nightly Release**: Runs on a cron schedule at 00:45 UTC daily, or via manual `workflow_dispatch` [[.github/workflows/release-nightly.yaml:1-6]](). The pipeline checks if commits exist within the last 24 hours before proceeding [[.github/workflows/release-nightly.yaml:32-37]]().
3.  **Container Publication**: Activated when a GitHub release is published [[.github/workflows/release-containers.yaml:1-5]](). This workflow builds and pushes container images to GitHub Container Registry.

Sources: [[.github/workflows/release.yaml:1-5]](), [[.github/workflows/release-nightly.yaml:1-37]](), [[.github/workflows/release-containers.yaml:1-5]]()

## Build Matrix and Targets

The pipeline builds seven platform targets across three operating systems and a browser-based WASM target.

| Target Triple | OS Runner | Tool | Architecture |
| :--- | :--- | :--- | :--- |
| `x86_64-unknown-linux-musl` | `ubuntu-latest` | `cross` | `x86-64` |
| `aarch64-unknown-linux-musl` | `ubuntu-latest` | `cross` | `aarch64` |
| `x86_64-apple-darwin` | `macos-15-intel` | `cargo` | `x86_64` |
| `aarch64-apple-darwin` | `macos-latest` | `cargo` | `arm64` |
| `x86_64-pc-windows-msvc` | `windows-2022` | `cargo` | `x86-64` |
| `aarch64-pc-windows-msvc` | `windows-11-arm` | `cargo` | `arm64` |
| `wasm32-unknown-unknown` | `ubuntu-latest` | `wasm-pack` | N/A |

Sources: [[.github/workflows/release.yaml:23-59]](), [[.github/workflows/release-nightly.yaml:56-93]]()

## Binary Build and Signing Process

The build process is encapsulated in a composite GitHub Action `build-release` [[.github/actions/build-release/action.yml:4]](). It handles toolchain setup, compilation, architecture verification, and Windows code signing.

### Build and Distribution Flow

```mermaid
graph TD
    subgraph "Build Action [.github/actions/build-release/action.yml]"
        Setup["Install Rust & cargo-sbom"]
        BuildChoice{"Target?"}
        CargoBuild["cargo build --release"]
        WasmBuild["wasm-pack build compiler-wasm"]
        VerifyArch["Verify Architecture (file -b)"]
        WinSign{"Windows?"}
        AzureSign["Azure Trusted Signing"]
        Pack["Create Archive (.tar.gz / .zip)"]
        Test["Boot Test (gleam --version)"]
    end

    Setup --> BuildChoice
    BuildChoice -->|Native| CargoBuild
    BuildChoice -->|WASM| WasmBuild
    CargoBuild --> VerifyArch
    VerifyArch --> WinSign
    WinSign -->|Yes| AzureSign
    WinSign -->|No| Pack
    AzureSign --> Pack
    WasmBuild --> Pack
    Pack --> Test
```

### Windows Code Signing
Gleam uses **Azure Trusted Signing** to ensure binary integrity on Windows. The pipeline authenticates via OIDC [[.github/actions/build-release/action.yml:122-128]()] and uses the `azure/artifact-signing-action` to sign `gleam.exe` with a SHA256 digest and RFC3161 timestamp [[.github/actions/build-release/action.yml:129-141]]().

### Architecture Verification
To prevent accidental cross-compilation mismatches, the pipeline runs the `file` command on the produced binary and greps for the `expected-binary-architecture` string [[.github/actions/build-release/action.yml:89-107]]().

Sources: [[.github/actions/build-release/action.yml:58-141]](), [[.github/actions/build-release/action.yml:89-107]]()

## Security and SBoM Generation

Gleam implements a secure supply chain by generating Software Bill of Materials (SBoM) and SLSA provenance for every release artifact.

### SBoM and Attestation Data Flow

```mermaid
flowchart LR
    Binary["gleam binary"]
    SBoM_Tool["cargo-sbom ~0.9.1"]
    
    Binary --> SBoM_Tool
    SBoM_Tool --> SPDX["*.sbom.spdx.json"]
    SBoM_Tool --> CycloneDX["*.sbom.cyclonedx.json"]
    
    SPDX --> Attest["actions/attest-sbom"]
    CycloneDX --> Attest
    
    Attest --> Sigstore["*.sigstore (Provenance)"]
    
    Binary --> Hash["SHA256 / SHA512"]
```

1.  **SBoM Generation**: The pipeline installs `cargo-sbom` [[.github/actions/build-release/action.yml:65-69]()] and generates both SPDX 2.3 and CycloneDX 1.4 JSON files [[.github/actions/build-release/action.yml:200-212]]().
2.  **SLSA Provenance**: Using `actions/attest-sbom`, the pipeline creates a signed attestation for the binaries and SBoMs, which is stored in the GitHub transparency log and distributed as a `.sigstore` file [[.github/actions/build-release/action.yml:223-237]]().
3.  **Checksums**: Standard SHA256 and SHA512 checksums are generated for every archive [[.github/actions/build-release/action.yml:239-266]]().

### Licence Bundling
For Linux targets, the pipeline generates a `gleam-licences.html` file using a dedicated `licence-bundler` tool [[.github/actions/build-release/action.yml:75]](). This tool uses `cargo tree` to identify all dependencies [[licence-bundler/src/licence_bundler.gleam:29-43]]() and bundles their license texts [[licence-bundler/src/licence_bundler.gleam:59-66]]() into a single HTML page [[licence-bundler/src/licence_bundler.gleam:77-119]]().

Sources: [[.github/actions/build-release/action.yml:65-266]](), [[licence-bundler/src/licence_bundler.gleam:29-119]]()

## Binary Distribution

Once all platform builds are complete, the `create-release` job aggregates the artifacts.

- **Draft Releases**: For version tags, a draft release is created using the GitHub CLI (`gh release create`) [[.github/workflows/release.yaml:108-117]]().
- **Prereleases**: If the tag contains `-rc`, the release is marked as a prerelease [[.github/workflows/release.yaml:115]]().
- **Notes**: Release notes automatically link to the `CHANGELOG.md` for the specific tag [[.github/workflows/release.yaml:107]]().

Sources: [[.github/workflows/release.yaml:95-117]]()

## Nightly Pipeline

The nightly pipeline differs from standard releases by refreshing a static `nightly` tag.

1.  **Cleanup**: Before building, the pipeline deletes all existing assets from the `nightly` tag using `gh release delete-asset` [[.github/workflows/release-nightly.yaml:38-44]]().
2.  **Version Modification**: It runs a script `./bin/add-nightly-suffix-to-versions.sh` to ensure the internal compiler version reflects the nightly status [[.github/workflows/release-nightly.yaml:100-102]]().
3.  **Nightly Containers**: Nightly container images are built and pushed to GHCR, following the same matrix as standard releases [[.github/workflows/release-nightly.yaml:135-172]]().

Sources: [[.github/workflows/release-nightly.yaml:38-44]](), [[.github/workflows/release-nightly.yaml:100-102]](), [[.github/workflows/release-nightly.yaml:135-172]]()

## Container Image Matrix

Container images are built for multiple runtimes to support various Gleam targets (Erlang, JavaScript).

| Base Runtime | Variants |
| :--- | :--- |
| **Scratch** | `scratch` |
| **Erlang** | `erlang`, `erlang-slim`, `erlang-alpine` |
| **Elixir** | `elixir`, `elixir-slim`, `elixir-alpine` |
| **Node.js** | `node`, `node-slim`, `node-alpine` |

Each image includes:
- The architecture-specific `gleam` binary [[containers/scratch.dockerfile:4]]().
- The corresponding SPDX SBoM file in `/opt/sbom/` [[containers/scratch.dockerfile:5]]().
- SLSA provenance and SBoM attestations attached to the container manifest via `docker/build-push-action` [[.github/actions/build-container/action.yml:83-106]]().

Sources: [[.github/workflows/release-containers.yaml:18-30]](), [[containers/scratch.dockerfile:1-7]](), [[.github/actions/build-container/action.yml:83-106]]()

---

# Page: Container Images

# Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-container/action.yml](.github/actions/build-container/action.yml)
- [.github/actions/build-release/action.yml](.github/actions/build-release/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)
- [licence-bundler/.gitignore](licence-bundler/.gitignore)
- [licence-bundler/README.md](licence-bundler/README.md)
- [licence-bundler/gleam.toml](licence-bundler/gleam.toml)
- [licence-bundler/manifest.toml](licence-bundler/manifest.toml)
- [licence-bundler/src/licence_bundler.gleam](licence-bundler/src/licence_bundler.gleam)
- [licence-bundler/test/licence_bundler_test.gleam](licence-bundler/test/licence_bundler_test.gleam)

</details>



This document describes the container image distribution system for Gleam. Container images provide pre-built, ready-to-use environments for running Gleam applications across different runtime platforms (Erlang, Elixir, Node.js) and system configurations. These images are built for multiple architectures and published to GitHub Container Registry (GHCR) with embedded security metadata.

For information about building release binaries that are packaged into these containers, see **8.2 Release Pipeline**. For information about the CI testing infrastructure, see **8.1 Continuous Integration**.

## Image Variants

Gleam provides 10 container image variants, each based on different upstream images to support various deployment scenarios. All variants include the Gleam binary and embedded Software Bill of Materials (SBOM).

### Variant Matrix

| Variant | Base Image | Runtime | Use Case |
|---------|------------|---------|----------|
| `scratch` | `scratch` | None | Minimal; static binaries only, no runtime dependencies |
| `erlang` | `erlang:latest` | Erlang/OTP | Full Erlang development environment |
| `erlang-slim` | `erlang:slim` | Erlang/OTP | Erlang runtime without development tools |
| `erlang-alpine` | `erlang:alpine` | Erlang/OTP | Minimal Alpine-based Erlang runtime |
| `elixir` | `elixir:latest` | Elixir + Erlang | Full Elixir development environment |
| `elixir-slim` | `elixir:slim` | Elixir + Erlang | Elixir runtime without development tools |
| `elixir-alpine` | `elixir:alpine` | Elixir + Erlang | Minimal Alpine-based Elixir runtime |
| `node` | `node:latest` | Node.js | Full Node.js development environment |
| `node-slim` | `node:slim` | Node.js | Node.js runtime without development tools |
| `node-alpine` | `node:alpine` | Node.js | Minimal Alpine-based Node.js runtime |

Sources: [.github/workflows/release-nightly.yaml:146-156](), [.github/workflows/release-containers.yaml:21-30]()

### Dockerfile Structure

All Dockerfiles follow a consistent pattern to ensure uniformity across the variant matrix.

```dockerfile
FROM <base-image>

ARG TARGETARCH
COPY gleam-${TARGETARCH} /bin/gleam
COPY gleam-${TARGETARCH}.sbom.spdx.json /opt/sbom/

CMD ["gleam"]
```

The `TARGETARCH` argument is provided by Docker's multi-platform build system and resolves to either `amd64` or `arm64`. Each image contains:
- The Gleam binary at `/bin/gleam`.
- The build SBOM at `/opt/sbom/gleam-${TARGETARCH}.sbom.spdx.json`.

Sources: [containers/node.dockerfile:1-8](), [containers/scratch.dockerfile:1-8](), [.github/actions/build-container/action.yml:39-42]()

## Multi-Architecture Support

Gleam supports both `x86_64` (amd64) and `aarch64` (arm64) architectures. The build process maps Rust target triples to Docker platform architectures.

### Architecture Mapping

| Rust Target | Docker TARGETARCH | Docker Platform |
|-------------|-------------------|-----------------|
| `x86_64-unknown-linux-musl` | `amd64` | `linux/amd64` |
| `aarch64-unknown-linux-musl` | `arm64` | `linux/arm64` |

This mapping is performed during the unpacking phase of the container build action in `.github/actions/build-container/action.yml`. When users pull an image, Docker automatically selects the appropriate architecture variant based on their host platform.

Sources: [.github/workflows/release-nightly.yaml:59-60](), [.github/actions/build-container/action.yml:26-31]()

### Architecture Build Flow

The following diagram illustrates how release assets are transformed into multi-architecture container images.

Title: Container Architecture Transformation Flow
```mermaid
graph TB
    subgraph "Release Assets"
        X86Binary["gleam-x86_64-unknown-linux-musl.tar.gz"]
        ARM64Binary["gleam-aarch64-unknown-linux-musl.tar.gz"]
        X86SBOM["gleam-...-musl.tar.gz.sbom.spdx.json"]
        ARM64SBOM["gleam-...-musl.tar.gz.sbom.spdx.json"]
    end
    
    subgraph "Build Process"
        Download["release-downloader<br/>Download Release Assets"]
        Unpack["Unpack and Rename<br/>gleam → gleam-amd64<br/>gleam → gleam-arm64"]
    end
    
    subgraph "Docker Buildx"
        BuildPlatforms["build-push-action<br/>platforms: linux/amd64, linux/arm64"]
        BuildAMD64["Build for linux/amd64<br/>TARGETARCH=amd64<br/>COPY gleam-amd64"]
        BuildARM64["Build for linux/arm64<br/>TARGETARCH=arm64<br/>COPY gleam-arm64"]
    end
    
    subgraph "Registry"
        ManifestList["Multi-Arch Manifest<br/>ghcr.io/gleam-lang/gleam:version-variant"]
        AMD64Image["linux/amd64 Image"]
        ARM64Image["linux/arm64 Image"]
    end
    
    X86Binary --> Download
    ARM64Binary --> Download
    X86SBOM --> Download
    ARM64SBOM --> Download
    
    Download --> Unpack
    Unpack --> BuildPlatforms
    
    BuildPlatforms --> BuildAMD64
    BuildPlatforms --> BuildARM64
    
    BuildAMD64 --> AMD64Image
    BuildARM64 --> ARM64Image
    
    AMD64Image --> ManifestList
    ARM64Image --> ManifestList
```

Sources: [.github/actions/build-container/action.yml:17-46](), [.github/actions/build-container/action.yml:75-80]()

## Build Pipeline

The container build pipeline is integrated into both the standard release process and the nightly build cycle.

### Release Container Workflow

The `release-containers.yaml` workflow is triggered when a new release is published. It executes the `build-container` action for each of the 10 image variants in parallel.

**Trigger Condition:**
```yaml
on:
  release:
    types:
      - "published"
```

The workflow explicitly skips the `nightly` tag to avoid duplication with the scheduled nightly workflow.

Sources: [.github/workflows/release-containers.yaml:1-5](), [.github/workflows/release-containers.yaml:17-17]()

### Nightly Container Workflow

The `release-nightly.yaml` workflow runs on a schedule (cron: `45 0 * * *`) or manual dispatch. It includes logic to check for recent activity before proceeding.

**Nightly Guard Logic:**
```bash
test -z $(git rev-list --after="24 hours" ${{ github.sha }}) && echo "should-run=false" >> $GITHUB_OUTPUT
```

If recent commits exist, the workflow:
1. Deletes old release assets using the GitHub CLI.
2. Builds release binaries for all targets via the `build-release` job.
3. Builds and pushes the 10 container variants to GHCR via the `build-container-images` job.

Sources: [.github/workflows/release-nightly.yaml:5-6](), [.github/workflows/release-nightly.yaml:36-36](), [.github/workflows/release-nightly.yaml:42-44](), [.github/workflows/release-nightly.yaml:135-172]()

### Pipeline Execution Flow

The following diagram maps the high-level CI/CD triggers to the specific build steps and outputs.

Title: CI/CD Pipeline to Container Registry Flow
```mermaid
flowchart TB
    subgraph "Triggers"
        ReleasePublished["release: published<br/>(release-containers.yaml)"]
        NightlySchedule["cron: 45 0 * * *<br/>(release-nightly.yaml)"]
    end
    
    subgraph "Preparation"
        PrepareNightly["Prepare Nightly Release<br/>(prepare-nightly job)"]
        DeleteAssets["gh release delete-asset nightly"]
    end
    
    subgraph "Binary Build"
        BuildRelease["build-release job"]
        BuildArchive["Build Archive (.tar.gz / .zip)"]
        GenSBOM["Generate SBoM (cargo-sbom)"]
    end
    
    subgraph "Container Build"
        BuildImages["build-container-images job"]
        BuildPush["build-container action"]
    end
    
    subgraph "Distribution"
        GHCR["GitHub Container Registry<br/>(ghcr.io)"]
    end
    
    ReleasePublished --> BuildImages
    NightlySchedule --> PrepareNightly
    PrepareNightly -->|should-run| DeleteAssets
    DeleteAssets --> BuildRelease
    BuildRelease --> BuildArchive
    BuildArchive --> GenSBOM
    GenSBOM --> BuildImages
    BuildImages --> BuildPush
    BuildPush --> GHCR
```

Sources: [.github/workflows/release-nightly.yaml:1-172](), [.github/workflows/release-containers.yaml:1-46]()

## Security and Supply Chain Features

Container images include multiple security attestations and metadata to enable verification and vulnerability scanning.

### Software Bill of Materials (SBOM)

Each container image includes a build-time SBOM in SPDX format. This is generated during the binary build phase using `cargo-sbom` and embedded in the final image.

**SBOM Generation in `build-release` action:**
```yaml
- name: Install Cargo SBoM
  shell: bash
  run: cargo install cargo-sbom@~0.9.1
```

The SBOM provides visibility into the dependencies and versions present in the Gleam compiler binary itself.

Sources: [.github/actions/build-release/action.yml:65-69](), [.github/actions/build-container/action.yml:39-42]()

### SLSA Provenance and Attestations

The build process generates SLSA (Supply-chain Levels for Software Artifacts) provenance. This is handled via Docker's `build-push-action` and GitHub's attestation system.

**Permissions required:**
```yaml
permissions:
  packages: write
  id-token: write
  attestations: write
```

Sources: [.github/workflows/release-nightly.yaml:139-142](), [.github/workflows/release-containers.yaml:7-10](), [.github/actions/build-container/action.yml:83-90]()

## Distribution and Usage

All images are published to the GitHub Container Registry (GHCR) under the `gleam-lang/gleam` namespace.

### Versioning Scheme

- **Release Images:** Tagged with the version (e.g., `v1.0.0-erlang`, `v1.0.0-node-alpine`).
- **Nightly Images:** Tagged with `nightly` (e.g., `nightly-erlang`, `nightly-scratch`).

The `release-nightly.yaml` workflow includes a step to add a nightly suffix to versions before building via the `add-nightly-suffix-to-versions.sh` script.

Sources: [.github/workflows/release-nightly.yaml:102-102](), [.github/workflows/release-nightly.yaml:128-128](), [.github/actions/build-container/action.yml:68-71]()

### Usage in Local Projects

Gleam projects can utilize these containers for CI or local development. The `gleam new` command generates a GitHub Actions workflow that by default uses `erlef/setup-beam`, but these containers offer a pre-configured alternative.

**Example Gleam Project CI Configuration:**
```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    container:
      image: ghcr.io/gleam-lang/gleam:latest-erlang
    steps:
      - uses: actions/checkout@v7
      - run: gleam test
```

Sources: [compiler-cli/src/new.rs:150-175]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [compiler-cli/Cargo.toml](compiler-cli/Cargo.toml)
- [compiler-cli/src/add.rs](compiler-cli/src/add.rs)
- [compiler-cli/src/build.rs](compiler-cli/src/build.rs)
- [compiler-cli/src/build_lock.rs](compiler-cli/src/build_lock.rs)
- [compiler-cli/src/cli.rs](compiler-cli/src/cli.rs)
- [compiler-cli/src/compile_package.rs](compiler-cli/src/compile_package.rs)
- [compiler-cli/src/dependencies.rs](compiler-cli/src/dependencies.rs)
- [compiler-cli/src/dependencies/dependency_manager.rs](compiler-cli/src/dependencies/dependency_manager.rs)
- [compiler-cli/src/dependencies/tests.rs](compiler-cli/src/dependencies/tests.rs)
- [compiler-cli/src/docs.rs](compiler-cli/src/docs.rs)
- [compiler-cli/src/export.rs](compiler-cli/src/export.rs)
- [compiler-cli/src/fs.rs](compiler-cli/src/fs.rs)
- [compiler-cli/src/fs/tests.rs](compiler-cli/src/fs/tests.rs)
- [compiler-cli/src/hex.rs](compiler-cli/src/hex.rs)
- [compiler-cli/src/hex/auth.rs](compiler-cli/src/hex/auth.rs)
- [compiler-cli/src/lib.rs](compiler-cli/src/lib.rs)
- [compiler-cli/src/lsp.rs](compiler-cli/src/lsp.rs)
- [compiler-cli/src/publish.rs](compiler-cli/src/publish.rs)
- [compiler-cli/src/remove.rs](compiler-cli/src/remove.rs)
- [compiler-cli/src/run.rs](compiler-cli/src/run.rs)
- [compiler-cli/src/shell.rs](compiler-cli/src/shell.rs)
- [compiler-core/Cargo.toml](compiler-core/Cargo.toml)
- [compiler-core/src/analyse.rs](compiler-core/src/analyse.rs)
- [compiler-core/src/analyse/imports.rs](compiler-core/src/analyse/imports.rs)
- [compiler-core/src/ast.rs](compiler-core/src/ast.rs)
- [compiler-core/src/ast/tests.rs](compiler-core/src/ast/tests.rs)
- [compiler-core/src/ast/typed.rs](compiler-core/src/ast/typed.rs)
- [compiler-core/src/ast/untyped.rs](compiler-core/src/ast/untyped.rs)
- [compiler-core/src/ast/visit.rs](compiler-core/src/ast/visit.rs)
- [compiler-core/src/ast_folder.rs](compiler-core/src/ast_folder.rs)
- [compiler-core/src/build.rs](compiler-core/src/build.rs)
- [compiler-core/src/build/module_loader.rs](compiler-core/src/build/module_loader.rs)
- [compiler-core/src/build/module_loader/tests.rs](compiler-core/src/build/module_loader/tests.rs)
- [compiler-core/src/build/package_compiler.rs](compiler-core/src/build/package_compiler.rs)
- [compiler-core/src/build/package_loader.rs](compiler-core/src/build/package_loader.rs)
- [compiler-core/src/build/package_loader/tests.rs](compiler-core/src/build/package_loader/tests.rs)
- [compiler-core/src/build/project_compiler.rs](compiler-core/src/build/project_compiler.rs)
- [compiler-core/src/build/telemetry.rs](compiler-core/src/build/telemetry.rs)
- [compiler-core/src/call_graph.rs](compiler-core/src/call_graph.rs)
- [compiler-core/src/call_graph/into_dependency_order_tests.rs](compiler-core/src/call_graph/into_dependency_order_tests.rs)
- [compiler-core/src/codegen.rs](compiler-core/src/codegen.rs)
- [compiler-core/src/dependency.rs](compiler-core/src/dependency.rs)
- [compiler-core/src/derivation_tree.rs](compiler-core/src/derivation_tree.rs)
- [compiler-core/src/docs/source_links.rs](compiler-core/src/docs/source_links.rs)
- [compiler-core/src/erlang.rs](compiler-core/src/erlang.rs)
- [compiler-core/src/erlang/pattern.rs](compiler-core/src/erlang/pattern.rs)
- [compiler-core/src/erlang/tests.rs](compiler-core/src/erlang/tests.rs)
- [compiler-core/src/error.rs](compiler-core/src/error.rs)
- [compiler-core/src/exhaustiveness.rs](compiler-core/src/exhaustiveness.rs)
- [compiler-core/src/exhaustiveness/missing_patterns.rs](compiler-core/src/exhaustiveness/missing_patterns.rs)
- [compiler-core/src/exhaustiveness/printer.rs](compiler-core/src/exhaustiveness/printer.rs)
- [compiler-core/src/hex.rs](compiler-core/src/hex.rs)
- [compiler-core/src/io.rs](compiler-core/src/io.rs)
- [compiler-core/src/io/memory.rs](compiler-core/src/io/memory.rs)
- [compiler-core/src/javascript.rs](compiler-core/src/javascript.rs)
- [compiler-core/src/javascript/decision.rs](compiler-core/src/javascript/decision.rs)
- [compiler-core/src/javascript/expression.rs](compiler-core/src/javascript/expression.rs)
- [compiler-core/src/javascript/import.rs](compiler-core/src/javascript/import.rs)
- [compiler-core/src/javascript/tests.rs](compiler-core/src/javascript/tests.rs)
- [compiler-core/src/javascript/tests/case.rs](compiler-core/src/javascript/tests/case.rs)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_after_case_with_same_named_variable_with_declaration_before_and_after.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_let_when_rebinding_variable_after_directly_matching_case.snap)
- [compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap](compiler-core/src/javascript/tests/snapshots/gleam_core__javascript__tests__case__no_duplicate_pipe_variable_with_case_in_pipeline.snap)
- [compiler-core/src/javascript/typescript.rs](compiler-core/src/javascript/typescript.rs)
- [compiler-core/src/lib.rs](compiler-core/src/lib.rs)
- [compiler-core/src/manifest.rs](compiler-core/src/manifest.rs)
- [compiler-core/src/metadata/tests.rs](compiler-core/src/metadata/tests.rs)
- [compiler-core/src/parse.rs](compiler-core/src/parse.rs)
- [compiler-core/src/parse/error.rs](compiler-core/src/parse/error.rs)
- [compiler-core/src/parse/lexer.rs](compiler-core/src/parse/lexer.rs)
- [compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap](compiler-core/src/parse/snapshots/gleam_core__parse__tests__case_list_pattern_after_spread.snap)
- [compiler-core/src/parse/tests.rs](compiler-core/src/parse/tests.rs)
- [compiler-core/src/parse/token.rs](compiler-core/src/parse/token.rs)
- [compiler-core/src/paths.rs](compiler-core/src/paths.rs)
- [compiler-core/src/reference.rs](compiler-core/src/reference.rs)
- [compiler-core/src/requirement.rs](compiler-core/src/requirement.rs)
- [compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__config__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__barebones_package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap](compiler-core/src/snapshots/gleam_core__docs__package_config_to_json.snap)
- [compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap](compiler-core/src/snapshots/gleam_core__requirement__tests__read_git_requirement_with_empty_path.snap)
- [compiler-core/src/type_.rs](compiler-core/src/type_.rs)
- [compiler-core/src/type_/environment.rs](compiler-core/src/type_/environment.rs)
- [compiler-core/src/type_/error.rs](compiler-core/src/type_/error.rs)
- [compiler-core/src/type_/expression.rs](compiler-core/src/type_/expression.rs)
- [compiler-core/src/type_/pattern.rs](compiler-core/src/type_/pattern.rs)
- [compiler-core/src/type_/prelude.rs](compiler-core/src/type_/prelude.rs)
- [compiler-core/src/type_/printer.rs](compiler-core/src/type_/printer.rs)
- [compiler-core/src/type_/tests.rs](compiler-core/src/type_/tests.rs)
- [compiler-core/src/type_/tests/errors.rs](compiler-core/src/type_/tests/errors.rs)
- [compiler-core/src/type_/tests/exhaustiveness.rs](compiler-core/src/type_/tests/exhaustiveness.rs)
- [compiler-core/src/type_/tests/warnings.rs](compiler-core/src/type_/tests/warnings.rs)
- [compiler-core/src/warning.rs](compiler-core/src/warning.rs)
- [compiler-wasm/Cargo.toml](compiler-wasm/Cargo.toml)
- [compiler-wasm/src/lib.rs](compiler-wasm/src/lib.rs)
- [compiler-wasm/src/wasm_filesystem.rs](compiler-wasm/src/wasm_filesystem.rs)
- [gleam-bin/Cargo.toml](gleam-bin/Cargo.toml)
- [hexpm/Cargo.toml](hexpm/Cargo.toml)
- [hexpm/src/lib.rs](hexpm/src/lib.rs)
- [hexpm/src/tests.rs](hexpm/src/tests.rs)
- [language-server/Cargo.toml](language-server/Cargo.toml)
- [language-server/src/code_action.rs](language-server/src/code_action.rs)
- [language-server/src/engine.rs](language-server/src/engine.rs)
- [language-server/src/lib.rs](language-server/src/lib.rs)
- [language-server/src/reference.rs](language-server/src/reference.rs)
- [language-server/src/rename.rs](language-server/src/rename.rs)
- [language-server/src/tests/action.rs](language-server/src/tests/action.rs)
- [language-server/src/tests/document_highlight.rs](language-server/src/tests/document_highlight.rs)
- [language-server/src/tests/reference.rs](language-server/src/tests/reference.rs)
- [language-server/src/tests/rename.rs](language-server/src/tests/rename.rs)
- [pretty-arena/src/lib.rs](pretty-arena/src/lib.rs)
- [test-output/Cargo.toml](test-output/Cargo.toml)
- [test-package-compiler/Cargo.toml](test-package-compiler/Cargo.toml)
- [test-package-compiler/src/lib.rs](test-package-compiler/src/lib.rs)
- [test-project-compiler/Cargo.toml](test-project-compiler/Cargo.toml)
- [test/language/test/language/directly_matching_case_subject_test.gleam](test/language/test/language/directly_matching_case_subject_test.gleam)
- [test/project_git_deps_path/test.sh](test/project_git_deps_path/test.sh)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Gleam compiler and build tool. It serves as a reference for onboarding engineers to understand the internal language of the repository.

## Core Compilation Terms

### AST (Abstract Syntax Tree)
The internal tree representation of Gleam source code. The compiler transitions through several states of the AST:
*   **Untyped AST**: Produced by the parser [compiler-core/src/parse.rs:163-191](). It represents the structure of the code without type information. Defined as `UntypedModule` [compiler-core/src/ast.rs:55-55]().
*   **Typed AST**: Produced by the type analyzer [compiler-core/src/analyse.rs:167-193](). Every node is annotated with its inferred type. Defined as `TypedModule` [compiler-core/src/ast.rs:56-56]().

### Unification
The process of determining if two types are compatible and finding a common type that satisfies both. This is the heart of the type inference system. Errors during this process are captured in `UnifyErrorSituation` [compiler-core/src/type_.rs:20-20]().

### Purity
An approximation of whether a function has side effects. Gleam tracks this to emit warnings for unused pure functions [compiler-core/src/type_/expression.rs:92-122]().
*   `Pure`: No side effects (no `panic`, `echo`, or FFI) [compiler-core/src/type_/expression.rs:93-97]().
*   `Impure`: Contains side-effecting operations like `echo`, `panic`, or FFI [compiler-core/src/type_/expression.rs:102-104]().
*   `TrustedPure`: Standard library functions that use FFI but are guaranteed to be pure [compiler-core/src/type_/expression.rs:98-101]().

### Hydrator
A utility used during type inference to convert `TypeAst` (the syntactic representation of a type in source code) into a `Type` (the internal semantic representation used by the inference engine) [compiler-core/src/analyse.rs:38-38](). It is managed within the `ModuleAnalyzer` [compiler-core/src/analyse.rs:206-206]().

**Sources:** [compiler-core/src/ast.rs:55-56](), [compiler-core/src/parse.rs:163-191](), [compiler-core/src/type_/expression.rs:92-122](), [compiler-core/src/analyse.rs:38-38]()

---

## Build System Jargon

### Target
The compilation backend for Gleam code. Currently, Gleam supports two primary targets:
*   `Erlang`: Compiles to Erlang source code for the BEAM VM [compiler-core/src/ast.rs:20-20]().
*   `JavaScript`: Compiles to JavaScript modules [compiler-core/src/ast.rs:20-20]().

### Manifest
A file (`manifest.toml`) that records the exact versions and checksums of all dependencies in a project, ensuring reproducible builds [compiler-cli/src/dependencies.rs:26-26](). It is represented by the `Manifest` struct [compiler-cli/src/dependencies.rs:26-26]().

### Prelude
A special module containing the core types and functions built into the language (e.g., `Int`, `String`, `Nil`). It is automatically constructed during analysis [compiler-core/src/type_/tests.rs:11-11]().

---

## Code Entity Mapping

The following diagrams bridge the gap between natural language concepts and the specific Rust entities used in the implementation.

### Type Analysis Flow
This diagram shows how a module moves from raw source to a fully typed representation via the `ModuleAnalyzer`.

```mermaid
graph TD
    "Source Code" --> |"parse_module()"| UntypedModule["UntypedModule [compiler-core/src/ast.rs:55]"]
    UntypedModule --> |"ModuleAnalyzerConstructor::infer_module()"| TypedModule["TypedModule [compiler-core/src/ast.rs:56]"]
    
    subgraph "Analysis Entities [compiler-core/src/analyse.rs]"
        "ModuleAnalyzer [line 196]"
        "ExprTyper [line 36]"
        "Hydrator [line 38]"
    end
    
    TypedModule --> |"Generator::new()"| ErlangCode["Erlang Output [compiler-core/src/erlang.rs:193]"]
    TypedModule --> |"javascript::module()"| JSCode["JS Output"]
```
**Sources:** [compiler-core/src/ast.rs:55-56](), [compiler-core/src/analyse.rs:167-193](), [compiler-core/src/analyse.rs:196-206](), [compiler-core/src/erlang.rs:193-214]()

### JavaScript Expression Positions
Gleam handles expressions differently in JavaScript depending on their location in the code to handle JS's statement/expression distinction.

```mermaid
graph TD
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Tail["Tail: Uses 'return' keyword [line 23]"]
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Statement["Statement: Value is discarded [line 26]"]
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Expression["Expression: Used as value [line 29]"]
    "Position [compiler-core/src/javascript/expression.rs:20]" --> Assign["Assign: Stored in '_block' variable [line 36]"]

    subgraph "Ordering Logic [compiler-core/src/javascript/expression.rs]"
        "Ordering::Strict [line 86]"
        "Ordering::Loose [line 87]"
    end
```
**Sources:** [compiler-core/src/javascript/expression.rs:20-37](), [compiler-core/src/javascript/expression.rs:85-88]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **FFI** | Foreign Function Interface | Used when calling Erlang or JS from Gleam via `@external` attributes [compiler-core/src/type_/expression.rs:56-59](). |
| **LSP** | Language Server Protocol | The backend for IDE features implemented in `compiler-cli/src/lsp.rs` [compiler-cli/src/lsp.rs:1-10](). |
| **AST** | Abstract Syntax Tree | The internal data structure representing code [compiler-core/src/ast.rs:1-15](). |
| **MFA** | Module, Function, Arity | A standard identifier for functions in the Erlang ecosystem. |

---

## Implementation Details

### External Implementation Tracking
The `Implementations` struct tracks which targets a specific function supports. This is critical for cross-platform compatibility checks [compiler-core/src/type_/expression.rs:35-60]().

```rust
pub struct Implementations {
    pub gleam: bool,
    pub can_run_on_erlang: bool,
    pub can_run_on_javascript: bool,
    pub uses_erlang_externals: bool,
    pub uses_javascript_externals: bool,
}
```
**Sources:** [compiler-core/src/type_/expression.rs:35-60]()

### Pattern Matching Exhaustiveness
The compiler checks if a `case` expression covers all possible variants of a type. This uses a decision tree algorithm.
*   **Compiled Case**: The result of compiling a pattern match into a structure suitable for code generation [compiler-core/src/type_/expression.rs:21-21]().
*   **Reachability**: Used during analysis to detect unreachable patterns [compiler-core/src/type_/expression.rs:21-21]().

### Build Locking
To prevent concurrent Gleam processes from corrupting the build directory (e.g., an LSP build and a CLI build running simultaneously), the compiler uses a `BuildLock` [compiler-cli/src/dependencies.rs:42-42]().

### Variable Renaming (Erlang)
Erlang does not allow variable shadowing. The `FunctionGenerator` tracks `variable_names` to map Gleam `SrcSpan` locations to unique Erlang identifiers like `Wibble@1` [compiler-core/src/erlang.rs:155-191]().

**Sources:**
* [compiler-core/src/ast.rs:1-124]()
* [compiler-core/src/analyse.rs:1-206]()
* [compiler-core/src/type_/expression.rs:1-172]()
* [compiler-core/src/javascript/expression.rs:1-180]()
* [compiler-cli/src/dependencies.rs:1-116]()
* [compiler-core/src/erlang.rs:123-191]()