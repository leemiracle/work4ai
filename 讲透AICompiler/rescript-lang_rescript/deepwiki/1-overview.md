<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [yarn.config.cjs](yarn.config.cjs)

</details>



ReScript is a robustly typed language that compiles to efficient and human-readable JavaScript. This repository contains the complete ReScript compiler toolchain, including the OCaml-based compiler core (`bsc`), a Rust-based build system (`rewatch`), editor tooling, and the standard library runtime.

The system is distributed as an npm package with platform-specific binaries, supporting macOS, Linux, and Windows across multiple architectures. As of version 13.0.0-alpha.1, ReScript uses `rewatch` as the default build system, with the legacy Ninja-based system available as a fallback.

This page provides a high-level overview of the repository structure and major components. For detailed information, see:
- **[Package Distribution](#1.1)**: npm package structure and platform-specific binaries
- **[Architecture Overview](#1.2)**: detailed system architecture diagrams
- **[ReScript Toolchain](#2)**: compiler, build systems, CLI, and runtime
- **[Language Processing](#3)**: parsing, AST processing, and code generation
- **[Static Analysis and Tooling](#4)**: editor support, analysis tools
- **[Project Configuration](#5)**: rescript.json and build configuration
- **[Development Workflow](#6)**: building, testing, and releasing
- **[Platform Support](#7)**: platform-specific packages and artifacts

**Sources:** [README.md:31-36](), [package.json:1-7](), [compiler/common/bs_version.ml:24]()

## Repository Structure

The ReScript repository is organized into several major subsystems:

**High-Level Repository Organization**

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Tools<br/>cli/rescript.js<br/>cli/rescript-legacy.js<br/>cli/rescript-tools.js"]
    end
    
    subgraph "Core Compilation"
        Compiler["bsc Compiler<br/>compiler/<br/>OCaml implementation"]
        Syntax["Syntax Parser<br/>compiler/syntax/<br/>res_core, res_parser"]
    end
    
    subgraph "Build Systems"
        Rewatch["rewatch<br/>rewatch/<br/>Rust (default v12+)"]
        Ninja["Ninja Build<br/>Legacy system"]
    end
    
    subgraph "Tooling & Analysis"
        EditorSupport["rescript-editor-analysis<br/>LSP server"]
        Reanalyze["reanalyze<br/>Static analysis"]
        GenType["gentype<br/>TypeScript generation"]
    end
    
    subgraph "Runtime & Standard Library"
        Runtime["@rescript/runtime<br/>packages/@rescript/runtime<br/>Core runtime & stdlib"]
    end
    
    subgraph "Distribution"
        MainPackage["rescript<br/>Main npm package"]
        PlatformPackages["Platform Binaries<br/>@rescript/linux-x64<br/>@rescript/darwin-arm64<br/>etc."]
    end
    
    CLI --> Rewatch
    CLI --> Ninja
    Rewatch --> Compiler
    Ninja --> Compiler
    Compiler --> Syntax
    Compiler --> Runtime
    EditorSupport -.-> Compiler
    Reanalyze -.-> Compiler
    MainPackage --> PlatformPackages
    MainPackage --> Runtime
```

The repository uses a monorepo structure with Yarn workspaces. Version synchronization across all packages is enforced by [yarn.config.cjs:16-96](), ensuring consistency between the OCaml compiler version in [compiler/common/bs_version.ml:24](), the Rust rewatch version in [rewatch/Cargo.toml:3](), and all npm package versions.

**Sources:** [package.json:100-109](), [yarn.config.cjs:16-96](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:1-5]()

## Language and Compilation Pipeline

ReScript source files (`.res` and `.resi`) flow through a multi-stage compilation pipeline:

**Compilation Flow from Source to JavaScript**

```mermaid
graph LR
    Source[".res Source Files"] --> Parser["Syntax Parser<br/>res_scanner<br/>res_parser"]
    Parser --> AST["Parsetree<br/>OCaml AST"]
    AST --> Transform["Transformations<br/>JSX, externals<br/>ast_derive"]
    Transform --> Backend["bsc Backend<br/>Lambda IR → JS"]
    Backend --> Output["JavaScript Output<br/>.js / .mjs"]
    Backend --> Types[".cmi Type Files"]
    
    Config["rescript.json"] -.-> Parser
    Config -.-> Transform
    Config -.-> Backend
```

The compilation process is orchestrated by one of two build systems:

| Component | Implementation | Primary Files | Purpose |
|-----------|---------------|---------------|---------|
| **rewatch** | Rust | [rewatch/]() | Default build orchestrator (v12+), file watching, parallel compilation |
| **Ninja/bsb** | C++/OCaml | [ninja/]() | Legacy build system, accessed via `rescript-legacy` |
| **bsc** | OCaml | [compiler/]() | Core compiler transforming ReScript to JavaScript |
| **Parser** | OCaml | [compiler/syntax/]() | Tokenization and parsing of `.res` syntax |

The parser converts ReScript syntax into an OCaml Parsetree AST, which then undergoes various transformations (JSX processing, external binding resolution, code derivation) before the backend generates optimized JavaScript output.

**Sources:** [compiler/syntax/](), [compiler/](), [rewatch/](), [CHANGELOG.md:500-503]()

## Tooling Ecosystem

Beyond the core compiler, ReScript includes a comprehensive tooling ecosystem:

**Tooling Components and Their Interactions**

```mermaid
graph TB
    subgraph "Developer Tools"
        CLI["rescript CLI<br/>cli/rescript.js"]
        Format["rescript format<br/>Rust formatter"]
        Clean["rescript clean"]
    end
    
    subgraph "Editor Integration"
        LSP["rescript-editor-analysis<br/>LSP server"]
        VSCode["VS Code Extension"]
        Vim["Vim Plugin"]
    end
    
    subgraph "Static Analysis"
        Reanalyze["reanalyze<br/>Dead code elimination<br/>Exception analysis<br/>Termination checking"]
    end
    
    subgraph "Interop"
        GenType["gentype<br/>TypeScript type<br/>generation"]
    end
    
    subgraph "Compilation Artifacts"
        CMT[".cmt / .cmti files<br/>Compiled module info"]
        JS["JavaScript output"]
        TypeDefs[".d.ts files"]
    end
    
    CLI --> Format
    CLI --> Clean
    LSP --> VSCode
    LSP --> Vim
    CMT --> LSP
    CMT --> Reanalyze
    JS --> GenType
    GenType --> TypeDefs
```

The `rescript-editor-analysis` binary provides Language Server Protocol (LSP) support, enabling features like hover information, completion, code actions, and diagnostics in supported editors. The `reanalyze` tool performs sophisticated static analysis by processing compiled module type files (`.cmt`). The `gentype` tool automatically generates TypeScript definitions for interoperability with TypeScript projects.

**Sources:** [package.json:44-49](), [CHANGELOG.md:36-37](), [CHANGELOG.md:408]()

## Core Components

The ReScript system consists of several core components that work together to provide the complete compilation experience:

### Compiler Toolchain
- **`bsc.exe`**: Core compiler that transforms ReScript to JavaScript, implemented in OCaml
- **`rescript-tools.exe`**: Additional tooling for documentation generation and code analysis
- **`rescript-editor-analysis.exe`**: Language server protocol implementation for editor integration

### Build Systems
- **`rewatch`**: Modern Rust-based build system with file watching and incremental compilation
- **`ninja.exe` + `bsb_helper.exe`**: Legacy build system components for fallback compatibility

### Standard Library
- **Bundled Runtime**: Located in `lib/es6/` and `lib/js/` directories, included with main package
- **`@rescript/std`**: Standalone standard library package with unified core modules
- **Legacy Belt/Js**: Existing data structures and JavaScript bindings for backward compatibility

### CLI Interface
All CLI commands are routed through Node.js wrapper scripts in the `cli/` directory:
- `cli/rescript.js`: Main entry point, routes to rewatch or legacy system
- `cli/bsc.js`: Direct compiler access
- `cli/rescript-tools.js`: Additional tooling access
- `cli/rescript-legacy.js`: Explicit legacy system access

The system requires Node.js >=20.11.0 as specified in [package.json:37-39]() and supports multi-platform deployment across macOS (Intel/ARM64), Linux (x64/ARM64), and Windows (x64).

**Sources:** [package.json:40-45](), [package.json:37-39](), [packages/@rescript/darwin-arm64/package.json:31-39](), [packages/std/package.json:1-40]()

---

