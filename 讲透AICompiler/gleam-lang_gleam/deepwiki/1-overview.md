<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 1 Overview · fetched 2026-11-17 -->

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

