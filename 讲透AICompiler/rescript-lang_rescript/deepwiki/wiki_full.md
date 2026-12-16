# Page: Overview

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

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



## Purpose and Scope

This document explains how ReScript is distributed via npm as a main package with platform-specific optional dependencies. This approach significantly reduces download size by allowing users to only download binaries for their specific platform. For information about the build artifacts themselves, see [Build Artifacts and Executables](#7.2). For the release process that publishes these packages, see [Release Process](#6.4).

## Distribution Architecture

Starting with version 12.0.0-alpha.13, ReScript uses a split package distribution model where the main `rescript` package contains shared code and configuration, while platform-specific binaries are distributed in separate optional dependency packages.

### Package Structure

```mermaid
graph TB
    MainPkg["rescript<br/>Main package<br/>CLI, runtime lib"]
    Runtime["@rescript/runtime<br/>Standard library JS files"]
    
    Darwin64["@rescript/darwin-x64<br/>macOS Intel binaries"]
    DarwinArm64["@rescript/darwin-arm64<br/>macOS Apple Silicon binaries"]
    Linux64["@rescript/linux-x64<br/>Linux x86_64 binaries"]
    LinuxArm64["@rescript/linux-arm64<br/>Linux ARM64 binaries"]
    Win64["@rescript/win32-x64<br/>Windows x86_64 binaries"]
    
    MainPkg -->|"dependencies"| Runtime
    MainPkg -.->|"optionalDependencies"| Darwin64
    MainPkg -.->|"optionalDependencies"| DarwinArm64
    MainPkg -.->|"optionalDependencies"| Linux64
    MainPkg -.->|"optionalDependencies"| LinuxArm64
    MainPkg -.->|"optionalDependencies"| Win64
    
    User["npm install rescript"]
    User --> MainPkg
    User --> Runtime
    User -.->|"Downloads only matching platform"| Darwin64
    
    style MainPkg fill:#f9f9f9
    style Runtime fill:#f9f9f9
```

**Platform Resolution Flow**

npm automatically resolves which optional dependency to install based on the `os` and `cpu` fields in each platform package's `package.json`. Only the matching platform package is downloaded and installed.

Sources: [package.json:83-89](), [CHANGELOG.md:621]()

### Main Package Structure

The `rescript` package contains:
- **CLI entry points**: JavaScript wrappers in `cli/` directory
- **Build schema**: Configuration schema in `docs/docson/build-schema.json`
- **Documentation files**: `CHANGELOG.md`, `COPYING`, `CREDITS.md`

The main package declares five platform packages as `optionalDependencies`:

| Package Name | OS | CPU | Description |
|--------------|-----|-----|-------------|
| `@rescript/darwin-arm64` | darwin | arm64 | macOS Apple Silicon |
| `@rescript/darwin-x64` | darwin | x64 | macOS Intel |
| `@rescript/linux-arm64` | linux | arm64 | Linux ARM64 |
| `@rescript/linux-x64` | linux | x64 | Linux x86_64 |
| `@rescript/win32-x64` | win32 | x64 | Windows x86_64 |

Sources: [package.json:83-89](), [package.json:62-75]()

### Platform Package Structure

Each platform-specific package follows an identical structure:

```mermaid
graph LR
    PlatformPkg["@rescript/<br/>platform-name"]
    
    BinJS["bin.js<br/>Entry point module"]
    BinDir["bin/<br/>Executables directory"]
    
    BscExe["bsc.exe<br/>Compiler binary"]
    RescriptExe["rescript.exe<br/>Rewatch build system"]
    LegacyExe["rescript-legacy.exe<br/>Ninja build system"]
    EditorExe["rescript-editor-analysis.exe<br/>LSP server"]
    ToolsExe["rescript-tools.exe<br/>Reanalyze tool"]
    NinjaExe["ninja.exe<br/>Ninja binary"]
    HelperExe["bsb_helper.exe<br/>Build helper"]
    
    PlatformPkg --> BinJS
    PlatformPkg --> BinDir
    
    BinDir --> BscExe
    BinDir --> RescriptExe
    BinDir --> LegacyExe
    BinDir --> EditorExe
    BinDir --> ToolsExe
    BinDir --> NinjaExe
    BinDir --> HelperExe
```

**Package Metadata**

Each platform package specifies:
- **`os` field**: Operating system constraint (e.g., `["linux"]`, `["darwin"]`, `["win32"]`)
- **`cpu` field**: CPU architecture constraint (e.g., `["x64"]`, `["arm64"]`)
- **`exports` field**: Points to `./bin.js` as the module entry point
- **`publishConfig.executableFiles`**: Lists all binaries that need execute permissions

Sources: [packages/@rescript/linux-x64/package.json:45-57](), [packages/@rescript/darwin-arm64/package.json:45-57]()

## Binary Resolution Mechanism

The main `rescript` package's CLI scripts use Node.js module resolution to locate platform binaries dynamically at runtime.

```mermaid
graph TD
    CLI["cli/rescript.js<br/>Main CLI wrapper"]
    
    Resolve["Node.js require.resolve()<br/>Resolves optional dependency"]
    
    Darwin["@rescript/darwin-arm64<br/>or @rescript/darwin-x64"]
    Linux["@rescript/linux-x64<br/>or @rescript/linux-arm64"]
    Win["@rescript/win32-x64"]
    
    BinJS["bin.js module<br/>Exports binary paths"]
    
    Executable["Execute platform binary<br/>bsc.exe, rescript.exe, etc."]
    
    CLI --> Resolve
    Resolve -->|"if darwin"| Darwin
    Resolve -->|"if linux"| Linux
    Resolve -->|"if win32"| Win
    
    Darwin --> BinJS
    Linux --> BinJS
    Win --> BinJS
    
    BinJS --> Executable
```

**Key Characteristics:**
- **Lazy resolution**: Binaries are located at runtime, not build time
- **Automatic fallback**: If no platform package is installed, the CLI displays an error message directing users to install the correct package
- **Module exports**: Each platform package exports a `bin.js` module that provides paths to all executables

Sources: [package.json:44-50](), [packages/@rescript/linux-x64/package.json:32-40]()

## Version Management

All ReScript packages share a synchronized version number managed by `yarn.config.cjs` constraint system.

```mermaid
graph TB
    Constraint["yarn.config.cjs<br/>enforceCompilerMeta()"]
    
    Version["EXPECTED_VERSION<br/>13.0.0-alpha.1"]
    
    MainPkg["package.json<br/>rescript"]
    RuntimePkg["@rescript/runtime<br/>package.json"]
    
    Platform1["@rescript/darwin-arm64<br/>package.json"]
    Platform2["@rescript/darwin-x64<br/>package.json"]
    Platform3["@rescript/linux-arm64<br/>package.json"]
    Platform4["@rescript/linux-x64<br/>package.json"]
    Platform5["@rescript/win32-x64<br/>package.json"]
    
    BsVersion["compiler/common/<br/>bs_version.ml"]
    Cargo["rewatch/Cargo.toml"]
    
    Constraint --> Version
    
    Version --> MainPkg
    Version --> RuntimePkg
    Version --> Platform1
    Version --> Platform2
    Version --> Platform3
    Version --> Platform4
    Version --> Platform5
    Version --> BsVersion
    Version --> Cargo
```

**Constraint Enforcement**

The `enforceCompilerMeta` function in `yarn.config.cjs` ensures version consistency:

1. **Workspace version sync**: All packages with `ident === "rescript"` or `ident.startsWith("@rescript/")` get the same version
2. **Compiler version file**: Validates and updates `compiler/common/bs_version.ml`
3. **Rewatch Cargo.toml**: Validates and updates `rewatch/Cargo.toml`
4. **Metadata uniformity**: Sets consistent `homepage`, `bugs`, `repository`, `author`, and `maintainers` fields

The constraint system runs during `yarn install` and can fix inconsistencies with `yarn constraints --fix`.

Sources: [yarn.config.cjs:16-96](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3]()

## Package Publishing Configuration

All ReScript packages use standardized publishing configuration:

```json
{
  "publishConfig": {
    "access": "public",
    "provenance": true
  }
}
```

**Platform Package Additional Config:**
```json
{
  "publishConfig": {
    "access": "public",
    "provenance": true,
    "executableFiles": [
      "./bin/bsb_helper.exe",
      "./bin/bsc.exe",
      "./bin/ninja.exe",
      "./bin/rescript-legacy.exe",
      "./bin/rescript-editor-analysis.exe",
      "./bin/rescript-tools.exe",
      "./bin/rescript.exe"
    ]
  }
}
```

The `executableFiles` array ensures npm preserves execute permissions on Unix-like systems when the package is installed.

Sources: [package.json:37-40](), [packages/@rescript/linux-x64/package.json:29-41]()

## Download Size Benefits

The split package architecture provides significant download size reduction:

| Distribution Model | Download Size |
|-------------------|---------------|
| **Pre-12.0.0**: Single package with all platform binaries | ~100-150 MB |
| **Post-12.0.0**: Main package + one platform package | ~30-40 MB |

Users only download:
- The main `rescript` package (~5 MB)
- The `@rescript/runtime` package (~2 MB)
- One platform-specific package (~25-35 MB)

This represents a 60-70% reduction in download size for typical installations.

Sources: [CHANGELOG.md:621](), [package.json:80-89]()

## Supported Platforms

The current platform support matrix:

| Operating System | Architecture | Package | Minimum Node Version |
|-----------------|-------------|---------|---------------------|
| macOS | ARM64 (Apple Silicon) | `@rescript/darwin-arm64` | 20.11.0 |
| macOS | x86_64 (Intel) | `@rescript/darwin-x64` | 20.11.0 |
| Linux | ARM64 | `@rescript/linux-arm64` | 20.11.0 |
| Linux | x86_64 | `@rescript/linux-x64` | 20.11.0 |
| Windows | x86_64 | `@rescript/win32-x64` | 20.11.0 |

All packages require Node.js version 20.11.0 or higher, as specified in the `engines` field.

Sources: [packages/@rescript/darwin-arm64/package.json:42-50](), [packages/@rescript/linux-x64/package.json:42-50](), [package.json:41-43]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [rewatch/CompilerConfigurationSpec.md](rewatch/CompilerConfigurationSpec.md)
- [rewatch/src/build.rs](rewatch/src/build.rs)
- [rewatch/src/build/build_types.rs](rewatch/src/build/build_types.rs)
- [rewatch/src/build/clean.rs](rewatch/src/build/clean.rs)
- [rewatch/src/build/compile.rs](rewatch/src/build/compile.rs)
- [rewatch/src/build/deps.rs](rewatch/src/build/deps.rs)
- [rewatch/src/build/packages.rs](rewatch/src/build/packages.rs)
- [rewatch/src/build/parse.rs](rewatch/src/build/parse.rs)
- [rewatch/src/build/read_compile_state.rs](rewatch/src/build/read_compile_state.rs)
- [rewatch/src/cli.rs](rewatch/src/cli.rs)
- [rewatch/src/config.rs](rewatch/src/config.rs)
- [rewatch/src/helpers.rs](rewatch/src/helpers.rs)
- [rewatch/src/main.rs](rewatch/src/main.rs)
- [rewatch/src/project_context.rs](rewatch/src/project_context.rs)
- [rewatch/src/sourcedirs.rs](rewatch/src/sourcedirs.rs)
- [rewatch/src/watcher.rs](rewatch/src/watcher.rs)
- [rewatch/testrepo/package.json](rewatch/testrepo/package.json)
- [rewatch/testrepo/yarn.lock](rewatch/testrepo/yarn.lock)
- [rewatch/tests/compile.sh](rewatch/tests/compile.sh)
- [rewatch/tests/experimental.sh](rewatch/tests/experimental.sh)
- [rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt](rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt)
- [rewatch/tests/snapshots/dependency-cycle.txt](rewatch/tests/snapshots/dependency-cycle.txt)
- [rewatch/tests/snapshots/remove-file.txt](rewatch/tests/snapshots/remove-file.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt](rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep.txt](rewatch/tests/snapshots/rename-file-internal-dep.txt)
- [rewatch/tests/snapshots/rename-file-with-interface.txt](rewatch/tests/snapshots/rename-file-with-interface.txt)
- [rewatch/tests/snapshots/rename-file.txt](rewatch/tests/snapshots/rename-file.txt)
- [rewatch/tests/snapshots/rename-interface-file.txt](rewatch/tests/snapshots/rename-interface-file.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



## Purpose and Scope

This page provides a high-level overview of the ReScript compiler repository's architecture, showing how the major components interact to transform ReScript source code into JavaScript. This overview focuses on the structural organization and data flow between components.

For details on package distribution mechanisms, see [Package Distribution](#1.1). For in-depth documentation of individual components, see [ReScript Toolchain](#2).

## System Components

ReScript is implemented as a multi-language system with distinct layers of responsibility. The system is organized around three primary execution contexts:

```mermaid
graph TB
    subgraph "User Entry Points"
        rescript["rescript CLI<br/>(Node.js wrapper)"]
        rescript_legacy["rescript-legacy CLI"]
        rescript_tools["rescript-tools CLI"]
    end
    
    subgraph "Build Orchestration Layer (Rust)"
        rewatch_main["rewatch::main<br/>(rescript binary)"]
        build_mod["build module"]
        BuildCommandState["BuildCommandState"]
        ProjectContext["ProjectContext"]
        Package["Package"]
        Module["Module"]
    end
    
    subgraph "Compiler Layer (OCaml)"
        bsc["bsc executable<br/>(OCaml compiler)"]
        res_parser["Res_parser"]
        res_printer["Res_printer"]
    end
    
    subgraph "Runtime Layer (ReScript)"
        runtime["@rescript/runtime<br/>(JavaScript runtime)"]
    end
    
    subgraph "Tooling Layer"
        editor_analysis["rescript-editor-analysis<br/>(LSP server)"]
        reanalyze["reanalyze<br/>(static analysis)"]
        gentype["gentype<br/>(TypeScript generation)"]
    end
    
    rescript --> rewatch_main
    rescript_legacy --> bsc
    rescript_tools --> editor_analysis
    rescript_tools --> reanalyze
    
    rewatch_main --> build_mod
    build_mod --> BuildCommandState
    build_mod --> ProjectContext
    BuildCommandState --> Package
    BuildCommandState --> Module
    
    build_mod --> bsc
    bsc --> res_parser
    bsc --> res_printer
    bsc --> runtime
    
    editor_analysis --> bsc
    gentype --> bsc
```

**Sources:** [package.json:44-49](), [rewatch/src/main.rs:1-179](), [rewatch/src/build.rs:1-551](), [rewatch/src/build/build_types.rs:1-200]()

## Compilation Pipeline

The compilation process flows through multiple stages, each with specific responsibilities:

```mermaid
graph LR
    subgraph "Source Files"
        res_files[".res / .resi files"]
        rescript_json["rescript.json"]
    end
    
    subgraph "Parse Stage (Rust → OCaml)"
        parse_generate_asts["parse::generate_asts()"]
        bsc_parse["bsc -bs-syntax-only"]
        ast_files[".ast / .iast files"]
    end
    
    subgraph "Dependency Analysis (Rust)"
        deps_get_deps["deps::get_deps()"]
        DepGraph["Dependency graph in<br/>BuildCommandState"]
    end
    
    subgraph "Compilation Stage (Rust → OCaml)"
        compile_compile["compile::compile()"]
        bsc_compile["bsc -c"]
        cmi_files[".cmi / .cmt / .cmj files"]
    end
    
    subgraph "Code Generation (OCaml)"
        backend["bsc backend"]
        js_files[".js / .mjs files"]
    end
    
    res_files --> parse_generate_asts
    rescript_json --> parse_generate_asts
    parse_generate_asts --> bsc_parse
    bsc_parse --> ast_files
    
    ast_files --> deps_get_deps
    deps_get_deps --> DepGraph
    
    DepGraph --> compile_compile
    compile_compile --> bsc_compile
    bsc_compile --> cmi_files
    bsc_compile --> backend
    backend --> js_files
```

**Sources:** [rewatch/src/build.rs:232-414](), [rewatch/src/build/parse.rs:16-150](), [rewatch/src/build/deps.rs:1-180](), [rewatch/src/build/compile.rs:51-350]()

The pipeline is coordinated by the `BuildCommandState` type which maintains:

| Field | Purpose |
|-------|---------|
| `modules: AHashMap<String, Module>` | All modules in the dependency graph |
| `packages: AHashMap<String, Package>` | All packages being built |
| `build_state: BuildState` | Compilation state tracking |
| `project_context: ProjectContext` | Configuration and paths |

**Sources:** [rewatch/src/build/build_types.rs:140-180]()

## Build System Architecture

ReScript v12 introduced `rewatch`, a Rust-based build system that replaces the legacy Ninja-based system:

```mermaid
graph TB
    subgraph "Build Entry Point"
        cli_build["cli::Command::Build"]
        cli_watch["cli::Command::Watch"]
    end
    
    subgraph "Build Initialization"
        initialize_build["build::initialize_build()"]
        ProjectContext_new["ProjectContext::new()"]
        packages_make["packages::make()"]
        read_compile_state["read_compile_state::read()"]
    end
    
    subgraph "Incremental Build Loop"
        incremental_build["build::incremental_build()"]
        parse_stage["Parse: generate_asts()"]
        deps_stage["Dependencies: get_deps()"]
        compile_stage["Compile: compile::compile()"]
    end
    
    subgraph "Watch Mode (Async)"
        watcher["watcher::start()"]
        notify_watcher["notify::RecommendedWatcher"]
        event_queue["FifoQueue<Event>"]
    end
    
    subgraph "Parallel Execution"
        rayon["rayon thread pool"]
        parallel_parse["Par. AST generation"]
        parallel_compile["Par. compilation"]
    end
    
    cli_build --> initialize_build
    cli_watch --> watcher
    
    initialize_build --> ProjectContext_new
    initialize_build --> packages_make
    initialize_build --> read_compile_state
    
    initialize_build --> incremental_build
    incremental_build --> parse_stage
    parse_stage --> deps_stage
    deps_stage --> compile_stage
    
    watcher --> notify_watcher
    notify_watcher --> event_queue
    event_queue --> incremental_build
    
    parse_stage --> rayon
    compile_stage --> rayon
    rayon --> parallel_parse
    rayon --> parallel_compile
```

**Sources:** [rewatch/src/main.rs:48-88](), [rewatch/src/build.rs:129-186](), [rewatch/src/build.rs:232-414](), [rewatch/src/watcher.rs:71-160]()

Key build system components:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `build::initialize_build()` | [rewatch/src/build.rs:129-186]() | Set up build state, scan packages |
| `build::incremental_build()` | [rewatch/src/build.rs:232-414]() | Execute parse → deps → compile stages |
| `packages::make()` | [rewatch/src/build/packages.rs:470-550]() | Discover and configure packages |
| `compile::compile()` | [rewatch/src/build/compile.rs:51-220]() | Parallel module compilation |
| `watcher::start()` | [rewatch/src/watcher.rs:71-160]() | File system watching for incremental rebuilds |

**Sources:** [rewatch/src/build.rs:1-551](), [rewatch/src/build/packages.rs:1-800](), [rewatch/src/build/compile.rs:1-600]()

## Configuration and Project Structure

The build system discovers and processes projects based on `rescript.json` configuration files:

```mermaid
graph TD
    subgraph "Configuration Discovery"
        rescript_json["rescript.json"]
        Config["Config struct"]
        sources["sources field"]
        dependencies["dependencies field"]
        package_specs["package-specs field"]
    end
    
    subgraph "Project Context"
        ProjectContext["ProjectContext"]
        current_config["current_config: Config"]
        monorepo_context["monorepo_context: Option"]
        std_lib_path["std_lib_path"]
    end
    
    subgraph "Package Discovery"
        read_dependencies["read_dependencies()"]
        flatten_dependencies["flatten_dependencies()"]
        packages_map["AHashMap<String, Package>"]
    end
    
    subgraph "Source Discovery"
        read_folders["read_folders()"]
        source_files["AHashMap<PathBuf, SourceFileMeta>"]
    end
    
    rescript_json --> Config
    Config --> sources
    Config --> dependencies
    Config --> package_specs
    
    Config --> ProjectContext
    ProjectContext --> current_config
    ProjectContext --> monorepo_context
    ProjectContext --> std_lib_path
    
    dependencies --> read_dependencies
    read_dependencies --> flatten_dependencies
    flatten_dependencies --> packages_map
    
    sources --> read_folders
    read_folders --> source_files
```

**Sources:** [rewatch/src/config.rs:273-331](), [rewatch/src/project_context.rs:1-300](), [rewatch/src/build/packages.rs:150-280]()

The `Config` struct deserializes from `rescript.json` and provides:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Package name |
| `sources` | `Option<OneOrMore<Source>>` | Source directory configuration |
| `dependencies` | `Option<Vec<String>>` | Package dependencies |
| `package_specs` | `Option<OneOrMore<PackageSpec>>` | Output format (ES6/CommonJS) |
| `jsx` | `Option<JsxSpecs>` | JSX transformation settings |
| `warnings` | `Option<Warnings>` | Compiler warning configuration |

**Sources:** [rewatch/src/config.rs:273-331]()

## Module and Dependency Tracking

The build system tracks modules and their dependencies using a graph-based model:

```mermaid
graph TB
    subgraph "Module Representation"
        Module["Module struct"]
        module_name["module_name: String"]
        package_name["package_name: String"]
        source_type["source_type: SourceType"]
        deps["deps: AHashSet<String>"]
        dependents["dependents: AHashSet<String>"]
        compile_dirty["compile_dirty: bool"]
        parse_dirty["parse_dirty: bool"]
    end
    
    subgraph "Source Types"
        SourceFile["SourceFile"]
        Implementation["Implementation<br/>(path, parse_dirty)"]
        Interface["Option<Interface>"]
        MlMap["MlMap<br/>(namespace .mlmap)"]
    end
    
    subgraph "Dependency Graph"
        deps_get_deps["deps::get_deps()"]
        extract_deps["extract_dependencies_from_ast()"]
        build_dep_graph["Build bidirectional graph"]
    end
    
    Module --> module_name
    Module --> package_name
    Module --> source_type
    Module --> deps
    Module --> dependents
    Module --> compile_dirty
    Module --> parse_dirty
    
    source_type --> SourceFile
    source_type --> MlMap
    SourceFile --> Implementation
    SourceFile --> Interface
    
    deps_get_deps --> extract_deps
    extract_deps --> build_dep_graph
    build_dep_graph --> deps
    build_dep_graph --> dependents
```

**Sources:** [rewatch/src/build/build_types.rs:50-115](), [rewatch/src/build/deps.rs:1-180]()

Dependency resolution follows this process:
1. Parse AST files to extract module references
2. Resolve references to module names using namespace mapping
3. Build bidirectional dependency graph (deps and dependents)
4. Use graph for topological compilation ordering

**Sources:** [rewatch/src/build/deps.rs:40-150]()

## Platform Distribution

ReScript distributes as a main package with platform-specific binary packages:

```mermaid
graph TB
    subgraph "Main Package"
        rescript_pkg["rescript npm package"]
        cli_scripts["CLI wrapper scripts<br/>(cli/*.js)"]
        runtime_dep["dependency:<br/>@rescript/runtime"]
    end
    
    subgraph "Optional Platform Packages"
        linux_x64["@rescript/linux-x64"]
        linux_arm64["@rescript/linux-arm64"]
        darwin_x64["@rescript/darwin-x64"]
        darwin_arm64["@rescript/darwin-arm64"]
        win32_x64["@rescript/win32-x64"]
    end
    
    subgraph "Platform Package Contents"
        bin_dir["bin/ directory"]
        bsc_exe["bsc.exe"]
        rescript_exe["rescript.exe (rewatch)"]
        ninja_exe["ninja.exe"]
        rescript_legacy_exe["rescript-legacy.exe"]
        editor_analysis_exe["rescript-editor-analysis.exe"]
        rescript_tools_exe["rescript-tools.exe"]
    end
    
    rescript_pkg --> cli_scripts
    rescript_pkg --> runtime_dep
    
    rescript_pkg -.optionalDependencies.-> linux_x64
    rescript_pkg -.optionalDependencies.-> linux_arm64
    rescript_pkg -.optionalDependencies.-> darwin_x64
    rescript_pkg -.optionalDependencies.-> darwin_arm64
    rescript_pkg -.optionalDependencies.-> win32_x64
    
    linux_x64 --> bin_dir
    linux_arm64 --> bin_dir
    darwin_x64 --> bin_dir
    darwin_arm64 --> bin_dir
    win32_x64 --> bin_dir
    
    bin_dir --> bsc_exe
    bin_dir --> rescript_exe
    bin_dir --> ninja_exe
    bin_dir --> rescript_legacy_exe
    bin_dir --> editor_analysis_exe
    bin_dir --> rescript_tools_exe
```

**Sources:** [package.json:1-112](), [packages/@rescript/linux-x64/package.json:1-59](), [packages/@rescript/darwin-arm64/package.json:1-59]()

The distribution strategy:
- Main `rescript` package contains only Node.js wrapper scripts and configuration
- Platform-specific packages marked as `optionalDependencies`
- npm automatically installs the correct platform package based on OS/architecture
- Each platform package contains native executables for that platform
- Reduces download size: users only download binaries for their platform

**Sources:** [package.json:80-89](), [CHANGELOG.md:621]()

## Version Management

All components maintain version consistency through centralized management:

| Component | Version File | Enforcement |
|-----------|--------------|-------------|
| OCaml compiler (`bsc`) | [compiler/common/bs_version.ml:24]() | `yarn.config.cjs` constraint |
| Rust build system (`rewatch`) | [rewatch/Cargo.toml:3]() | `yarn.config.cjs` constraint |
| Main package | [package.json:3]() | Yarn workspaces |
| Platform packages | [packages/@rescript/*/package.json]() | `yarn.config.cjs` constraint |

**Sources:** [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:1-36](), [yarn.config.cjs:13-95]()

The `yarn.config.cjs` constraint system ensures:
- All workspace packages have matching versions
- OCaml compiler version matches package version
- Rust crate version matches package version
- Enforced at CI time and can be auto-fixed with `yarn constraints --fix`

**Sources:** [yarn.config.cjs:16-95]()

---

# Page: ReScript Toolchain

# ReScript Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This document describes the complete ReScript toolchain, including the core compiler, build systems, command-line interfaces, and distribution infrastructure. The toolchain provides everything needed to compile ReScript code to JavaScript and manage the build process.

For detailed information about specific components:
- For compiler internals and compilation pipeline, see [ReScript Compiler (bsc)](#2.1)
- For build system details, see [Build Systems](#2.2)
- For CLI command reference, see [Command-Line Interface](#2.3)
- For standard library information, see [Standard Library](#2.4)
- For project configuration, see [Project Configuration](#5)

---

## Toolchain Architecture

The ReScript toolchain consists of multiple components working together to transform ReScript source code into JavaScript output:

```mermaid
graph TB
    subgraph "Distribution Layer"
        MainPkg["rescript package<br/>package.json"]
        Runtime["@rescript/runtime<br/>Standard library"]
        PlatformPkgs["Platform packages<br/>@rescript/linux-x64<br/>@rescript/darwin-arm64<br/>etc."]
    end
    
    subgraph "Command-Line Interface"
        RescriptCLI["rescript<br/>cli/rescript.js"]
        LegacyCLI["rescript-legacy<br/>cli/rescript-legacy.js"]
        ToolsCLI["rescript-tools<br/>cli/rescript-tools.js"]
        BscCLI["bsc<br/>cli/bsc.js"]
        BstracingCLI["bstracing<br/>cli/bstracing.js"]
    end
    
    subgraph "Build Orchestration"
        Rewatch["rewatch<br/>Rust build system<br/>DEFAULT since v12"]
        Ninja["Ninja-based<br/>legacy build system"]
    end
    
    subgraph "Core Compilation"
        BscCompiler["bsc.exe<br/>OCaml compiler binary"]
        EditorAnalysis["rescript-editor-analysis.exe<br/>LSP server"]
        RescriptTools["rescript-tools.exe<br/>Analysis tools"]
        BsbHelper["bsb_helper.exe<br/>Build utilities"]
        NinjaExe["ninja.exe<br/>Build executor"]
    end
    
    subgraph "Configuration"
        RescriptJson["rescript.json<br/>Build configuration"]
        PackageJson["package.json<br/>npm metadata"]
    end
    
    MainPkg --> RescriptCLI
    MainPkg --> LegacyCLI
    MainPkg --> ToolsCLI
    MainPkg --> BscCLI
    MainPkg --> BstracingCLI
    
    RescriptCLI --> Rewatch
    LegacyCLI --> Ninja
    
    Rewatch --> BscCompiler
    Ninja --> NinjaExe
    Ninja --> BscCompiler
    
    BscCLI --> BscCompiler
    ToolsCLI --> RescriptTools
    
    RescriptJson --> Rewatch
    RescriptJson --> Ninja
    PackageJson --> MainPkg
    
    PlatformPkgs --> BscCompiler
    PlatformPkgs --> EditorAnalysis
    PlatformPkgs --> RescriptTools
    PlatformPkgs --> BsbHelper
    PlatformPkgs --> NinjaExe
    
    Runtime --> BscCompiler
    
    style Rewatch fill:#f9f9f9
    style Ninja fill:#f9f9f9
    style BscCompiler fill:#e8e8e8
```

**Toolchain Component Mapping**

This diagram shows how the distributed packages relate to the executable binaries and CLI entry points in the codebase.

Sources: [package.json:1-112](), [packages/@rescript/linux-x64/package.json:1-59]()

---

## Core Components

### Compiler Binary (bsc)

The `bsc.exe` binary is the core OCaml-based compiler that transforms ReScript source code into JavaScript. It is built from the OCaml source in the `compiler/` directory and distributed via platform-specific packages.

**Key characteristics:**
- Written in OCaml
- Processes `.res` and `.resi` files
- Generates JavaScript (ES6 or CommonJS) and `.cmi` interface files
- Version defined in [compiler/common/bs_version.ml:24]()
- Invoked by both build systems (Rewatch and Ninja)

Sources: [compiler/common/bs_version.ml:1-26](), [packages/@rescript/linux-x64/package.json:33-40]()

### Build Systems

ReScript provides two build system implementations:

| Build System | Status | Implementation | Entry Point | Default Since |
|--------------|--------|----------------|-------------|---------------|
| Rewatch | Current | Rust | `rescript` command | v12.0.0 |
| Ninja-based | Legacy | OCaml + Ninja | `rescript-legacy` command | Pre-v12 |

#### Rewatch Build System

Rewatch is the modern Rust-based build system that became the default in version 12.0.0:

```mermaid
graph LR
    subgraph "rewatch/ Directory"
        CargoToml["Cargo.toml<br/>Rust package manifest"]
        SrcMain["src/main.rs<br/>Entry point"]
    end
    
    subgraph "Rust Dependencies"
        Notify["notify crate<br/>File watching"]
        Rayon["rayon crate<br/>Parallel execution"]
        Serde["serde crate<br/>JSON config parsing"]
        Clap["clap crate<br/>CLI argument parsing"]
    end
    
    subgraph "Build Process"
        FileWatcher["File watcher<br/>Detects changes"]
        DepGraph["Dependency graph<br/>Module resolution"]
        Parallel["Parallel compiler<br/>Invokes bsc.exe"]
    end
    
    CargoToml --> SrcMain
    SrcMain --> Notify
    SrcMain --> Rayon
    SrcMain --> Serde
    SrcMain --> Clap
    
    Notify --> FileWatcher
    Rayon --> Parallel
    Serde --> DepGraph
    
    FileWatcher --> Parallel
    DepGraph --> Parallel
    
    Parallel --> BscExe["bsc.exe<br/>Compiler binary"]
```

**Rewatch Features:**
- Incremental compilation with file watching
- Parallel compilation using Rayon
- Dependency graph analysis
- Support for `--dev` flag to compile dev dependencies
- `--create-sourcedirs` for editor integration (enabled by default since v12.1.0)

Sources: [rewatch/Cargo.toml:1-36](), [CHANGELOG.md:500-502]()

#### Legacy Ninja Build System

The Ninja-based build system was the original ReScript build system, now accessible via `rescript-legacy`:

- Generates `build.ninja` files from configuration
- Uses the `ninja.exe` binary for build execution
- Still supported but deprecated
- Accessible via `rescript-legacy` command

Sources: [CHANGELOG.md:174](), [packages/@rescript/linux-x64/package.json:36]()

---

## Command-Line Interface

The ReScript toolchain provides five CLI binaries distributed through the main `rescript` package:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        RescriptJS["cli/rescript.js"]
        LegacyJS["cli/rescript-legacy.js"]
        ToolsJS["cli/rescript-tools.js"]
        BscJS["cli/bsc.js"]
        BstracingJS["cli/bstracing.js"]
    end
    
    subgraph "Platform Binaries"
        RescriptExe["rescript.exe<br/>Rewatch wrapper"]
        LegacyExe["rescript-legacy.exe<br/>Ninja wrapper"]
        ToolsExe["rescript-tools.exe<br/>Analysis tools"]
        BscExe["bsc.exe<br/>Compiler"]
        EditorExe["rescript-editor-analysis.exe<br/>LSP server"]
    end
    
    subgraph "Commands"
        Build["build<br/>Compile project"]
        Clean["clean<br/>Remove artifacts"]
        Format["format<br/>Format code"]
        Watch["build -w<br/>Watch mode"]
        CompilerArgs["compiler-args<br/>Pass to bsc"]
    end
    
    RescriptJS --> RescriptExe
    LegacyJS --> LegacyExe
    ToolsJS --> ToolsExe
    BscJS --> BscExe
    
    RescriptExe --> Build
    RescriptExe --> Clean
    RescriptExe --> Format
    RescriptExe --> Watch
    RescriptExe --> CompilerArgs
    
    LegacyExe --> Build
    LegacyExe --> Clean
    
    ToolsExe --> Reanalyze["reanalyze<br/>Static analysis"]
    ToolsExe --> Doc["doc<br/>Documentation"]
```

**CLI Binary Mapping:**

| npm bin | JavaScript Entry | Native Binary | Purpose |
|---------|------------------|---------------|---------|
| `rescript` | [cli/rescript.js]() | `rescript.exe` | Main CLI using Rewatch |
| `rescript-legacy` | [cli/rescript-legacy.js]() | `rescript-legacy.exe` | Ninja-based build |
| `rescript-tools` | [cli/rescript-tools.js]() | `rescript-tools.exe` | Analysis and docs |
| `bsc` | [cli/bsc.js]() | `bsc.exe` | Direct compiler access |
| `bstracing` | [cli/bstracing.js]() | N/A | Performance tracing |

Sources: [package.json:44-50](), [CHANGELOG.md:174]()

---

## Distribution Model

ReScript uses a split distribution model to reduce download sizes:

```mermaid
graph TB
    subgraph "Main Package"
        RescriptPkg["rescript<br/>npm package<br/>~7MB CLI code"]
        RuntimeDep["@rescript/runtime<br/>dependency<br/>Standard library"]
    end
    
    subgraph "Optional Platform Packages"
        LinuxX64["@rescript/linux-x64<br/>optionalDependency"]
        LinuxArm64["@rescript/linux-arm64<br/>optionalDependency"]
        DarwinX64["@rescript/darwin-x64<br/>optionalDependency"]
        DarwinArm64["@rescript/darwin-arm64<br/>optionalDependency"]
        Win32X64["@rescript/win32-x64<br/>optionalDependency"]
    end
    
    subgraph "Platform Binary Contents"
        Executables["bin/<br/>bsc.exe<br/>rescript.exe<br/>rescript-legacy.exe<br/>rescript-tools.exe<br/>rescript-editor-analysis.exe<br/>ninja.exe<br/>bsb_helper.exe"]
    end
    
    RescriptPkg --> RuntimeDep
    RescriptPkg -.-> LinuxX64
    RescriptPkg -.-> LinuxArm64
    RescriptPkg -.-> DarwinX64
    RescriptPkg -.-> DarwinArm64
    RescriptPkg -.-> Win32X64
    
    LinuxX64 --> Executables
    LinuxArm64 --> Executables
    DarwinX64 --> Executables
    DarwinArm64 --> Executables
    Win32X64 --> Executables
```

**Distribution Strategy:**

1. **Main Package (`rescript`)**: Contains CLI JavaScript wrappers, documentation, and build schemas
2. **Runtime Package (`@rescript/runtime`)**: ReScript standard library (required dependency)
3. **Platform Packages**: Native binaries for specific OS/architecture combinations (optional dependencies)

When installed, npm automatically downloads only the platform package matching the user's system, significantly reducing the download size.

**Platform Package Constraints:**

Each platform package specifies:
- `os`: Operating system restriction (e.g., `["linux"]`, `["darwin"]`, `["win32"]`)
- `cpu`: CPU architecture restriction (e.g., `["x64"]`, `["arm64"]`)
- `executableFiles`: List of binaries to mark as executable

Sources: [package.json:80-89](), [packages/@rescript/linux-x64/package.json:45-50](), [CHANGELOG.md:621]()

---

## Version Management

All ReScript packages and binaries share a unified version number, enforced by the Yarn constraints system:

**Version Synchronization Points:**
1. [package.json:3]() - Main package version
2. [compiler/common/bs_version.ml:24]() - Compiler version constant
3. [rewatch/Cargo.toml:3]() - Rust build system version
4. All platform package versions

The version constraint system is defined in [yarn.config.cjs:16-96](), which automatically enforces version consistency across all packages during development.

Sources: [yarn.config.cjs:1-103](), [compiler/common/bs_version.ml:24](), [package.json:3]()

---

## Toolchain Execution Flow

The following diagram shows how a typical build command flows through the toolchain:

```mermaid
graph TD
    UserCmd["User executes:<br/>$ rescript build"]
    
    RescriptJS["cli/rescript.js<br/>Node.js entry point"]
    
    RescriptExe["rescript.exe<br/>Rewatch binary<br/>from platform package"]
    
    ConfigParse["Parse rescript.json<br/>Read build config"]
    
    DepGraph["Build dependency graph<br/>Resolve module deps"]
    
    ParallelComp["Parallel compilation<br/>rayon worker pool"]
    
    BscInvoke["Invoke bsc.exe<br/>for each module"]
    
    JSOutput["Generate .js files<br/>lib/js/ or lib/es6/"]
    
    CMIOutput["Generate .cmi files<br/>Compiled interfaces"]
    
    UserCmd --> RescriptJS
    RescriptJS --> RescriptExe
    RescriptExe --> ConfigParse
    ConfigParse --> DepGraph
    DepGraph --> ParallelComp
    ParallelComp --> BscInvoke
    BscInvoke --> JSOutput
    BscInvoke --> CMIOutput
```

**Build Process Steps:**

1. User invokes `rescript build` command
2. Node.js wrapper ([cli/rescript.js]()) resolves platform binary
3. Rewatch binary parses [rescript.json]() configuration
4. Dependency graph constructed from source files
5. Modules compiled in parallel using worker pool
6. Each module compiled by invoking `bsc.exe`
7. JavaScript and interface files generated

Sources: [rewatch/Cargo.toml:20-30](), [package.json:44-50]()

---

## Integration Points

The toolchain integrates with several external systems:

**Editor Integration:**
- `rescript-editor-analysis.exe`: LSP server for editor features
- `.sourcedirs.json`: Generated by Rewatch for editor tooling
- Provides hover, completion, and diagnostics

**Testing Infrastructure:**
- Test scripts in [package.json:52-55]()
- Mocha-based test suite
- Syntax tests, runtime tests, build tests

**CI/CD Pipeline:**
- GitHub Actions workflows build all platform binaries
- Artifacts uploaded and distributed via platform packages
- Preview releases via `pkg.pr.new`

Sources: [package.json:52-60](), [packages/@rescript/linux-x64/package.json:37-38]()

---

# Page: ReScript Compiler (bsc)

# ReScript Compiler (bsc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CREDITS.md](CREDITS.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)
- [yarn.config.cjs](yarn.config.cjs)

</details>



## Purpose and Scope

This document describes the ReScript compiler (`bsc`), the core OCaml-based compiler that transforms ReScript source code (`.res` and `.resi` files) into JavaScript output. The compiler handles parsing, type checking, AST transformations, and code generation.

For information about build orchestration and project compilation, see [Build Systems](#2.2). For command-line interface details, see [Command-Line Interface](#2.3). For syntax parsing specifics, see [Syntax Parser](#3.1).

## Compiler Architecture Overview

The `bsc` compiler is implemented in OCaml and inherits from the OCaml compiler infrastructure. It processes ReScript source code through a multi-stage pipeline, applying language-specific transformations before generating JavaScript.

### Compiler Pipeline

```mermaid
graph LR
    Source[".res/.resi<br/>Source Files"]
    Scanner["res_scanner<br/>Tokenization"]
    Parser["res_parser<br/>Grammar Application"]
    AST["Parsetree<br/>OCaml AST"]
    Transform["Frontend<br/>Transformations"]
    Backend["Backend<br/>Code Generation"]
    Output["JavaScript<br/>.js/.mjs"]
    CMI[".cmi<br/>Interface Files"]
    
    Source --> Scanner
    Scanner --> Parser
    Parser --> AST
    AST --> Transform
    Transform --> Backend
    Backend --> Output
    Backend --> CMI
```

**Key Compilation Stages:**
1. **Tokenization**: Source text → token stream via `Res_scanner`
2. **Parsing**: Token stream → AST via `Res_parser`
3. **Transformation**: AST modifications (JSX, externals, derives)
4. **Code Generation**: AST → JavaScript output

Sources: [compiler/syntax/src/res_core.ml:1-9](), [CHANGELOG.md]()

### OCaml Heritage

The ReScript compiler builds directly on OCaml's compiler infrastructure, reusing and extending several core components:

- **Parsetree**: OCaml's standard AST representation ([compiler/syntax/src/res_core.ml:3]())
- **Type System**: OCaml's robust type checker
- **Lambda IR**: Intermediate representation for optimizations
- **Pattern Matching**: OCaml's pattern match compilation

ReScript-specific optimizations are implemented in:
- [compiler/core/lam_pass_exits.ml]() - Exit optimization
- [compiler/core/lam_pass_lets_dce.ml]() - Dead code elimination

Sources: [CREDITS.md:18-28](), [compiler/syntax/src/res_core.ml:1-9]()

## Compilation Pipeline Stages

### Tokenization (Scanning)

The `Res_scanner` module converts source text into a stream of tokens. It operates in different modes to handle various syntactic contexts:

```mermaid
graph TD
    Source["Source Text"]
    Scanner["Res_scanner"]
    Tokens["Token Stream"]
    
    Scanner -->|"Comments"| CommentTable["CommentTable"]
    Scanner -->|"Tokens"| Tokens
    
    Source --> Scanner
    
    Modes["Scanner Modes"]
    Modes -->|"Normal"| Scanner
    Modes -->|"JSX"| Scanner
    Modes -->|"Diamond (<>)"| Scanner
```

**Token Types:**
- Keywords: `let`, `type`, `module`, etc.
- Identifiers: `Lident` (lowercase), `Uident` (uppercase)
- Literals: strings, integers, floats
- Operators: `+`, `->`, `|>`, etc.
- Delimiters: `(`, `)`, `{`, `}`, `[`, `]`

Sources: [compiler/syntax/src/res_core.ml:7](), [compiler/syntax/src/res_printer.ml:4]()

### Parsing

The `Res_parser` module applies ReScript's grammar rules to construct an Abstract Syntax Tree (AST):

```mermaid
graph LR
    Tokens["Token Stream"]
    Parser["Res_parser"]
    Grammar["Res_grammar<br/>Grammar Rules"]
    AST["Parsetree<br/>OCaml AST"]
    Diagnostics["Res_diagnostics<br/>Error Messages"]
    Recovery["Error Recovery"]
    
    Tokens --> Parser
    Grammar --> Parser
    Parser --> AST
    Parser -->|"On Error"| Recovery
    Recovery --> Diagnostics
    Recovery --> AST
```

**Key Parser Features:**
- **Error Recovery**: Continues parsing after errors to report multiple issues ([compiler/syntax/src/res_core.ml:31-66]())
- **Location Tracking**: Maintains precise source locations for error messages
- **Comment Preservation**: Stores comments in `CommentTable` for formatting

**Parser Entry Points:**
- `parse_implementation`: Parses `.res` files
- `parse_interface`: Parses `.resi` files

Sources: [compiler/syntax/src/res_core.ml:8](), [compiler/syntax/src/res_core.ml:31-66]()

### AST Representation (Parsetree)

The compiler uses OCaml's `Parsetree` as its AST representation, extended with ReScript-specific attributes:

```mermaid
graph TD
    Parsetree["Parsetree"]
    
    Parsetree --> Structure["Structure<br/>(implementation)"]
    Parsetree --> Signature["Signature<br/>(interface)"]
    
    Structure --> Expr["expression"]
    Structure --> Pattern["pattern"]
    Structure --> Type["core_type"]
    Structure --> Module["module_expr"]
    
    Expr --> Attrs["Attributes"]
    Pattern --> Attrs
    Type --> Attrs
    
    Attrs -->|"res.braces"| Braces["Brace Syntax"]
    Attrs -->|"res.ternary"| Ternary["Ternary Expression"]
    Attrs -->|"res.await"| Await["Await Expression"]
    Attrs -->|"res.template"| Template["Template Literal"]
```

**Core AST Node Types:**

| Node Type | Purpose | Example |
|-----------|---------|---------|
| `expression` | Value expressions | `x + 1`, `foo(bar)` |
| `pattern` | Pattern matching | `Some(x)`, `[a, ...rest]` |
| `core_type` | Type annotations | `int`, `option<string>` |
| `structure_item` | Top-level declarations | `let`, `type`, `module` |
| `signature_item` | Interface declarations | Type signatures |

Sources: [compiler/syntax/src/res_core.ml:20-24](), [compiler/syntax/src/res_parsetree_viewer.ml:1-7]()

### Frontend Transformations

The frontend applies multiple transformation passes to the AST before code generation:

```mermaid
graph TD
    AST["Initial AST"]
    
    AST --> JSX["JSX Transformation<br/>jsx_v4.ml"]
    JSX --> External["External Processing<br/>ast_external_process.ml"]
    External --> Derive["Derive Macros<br/>ast_derive_*.ml"]
    Derive --> Uncurried["Uncurry Transform<br/>ast_uncurried.ml"]
    Uncurried --> Final["Transformed AST"]
    
    JSX -->|"React.element"| ReactTypes["React Type Gen"]
    External -->|"FFI Bindings"| ExternalSpecs["External Specs"]
    Derive -->|"@deriving"| Generated["Generated Code"]
```

**Major Transformation Modules:**

**1. JSX Transformation** ([compiler/syntax/src/jsx_v4.ml]())
- Transforms JSX syntax into function calls
- Handles React component props
- Generates prop type definitions
- Processes `@react.component` attribute

**2. External Declaration Processing** ([compiler/frontend/ast_external_process.ml]())
- Processes `external` declarations for FFI
- Handles attributes: `@val`, `@module`, `@scope`, `@get`, `@set`
- Generates appropriate JavaScript bindings
- Validates external declaration correctness

**3. Derive Functionality** ([compiler/frontend/ast_derive_projector.ml](), [compiler/frontend/ast_derive_js_mapper.ml](), [compiler/frontend/ast_derive_abstract.ml]())
- `@deriving(accessors)`: Generates field accessor functions
- `@deriving(jsConverter)`: Creates JS conversion functions
- `@deriving(abstract)`: Implements abstract record types

**4. Uncurried Application** ([compiler/ml/ast_uncurried.ml]())
- Transforms function definitions with explicit arity
- Optimizes function application patterns
- Handles uncurried function types

Sources: [compiler/syntax/src/jsx_v4.ml:1-10](), [compiler/frontend/ast_external_process.ml:1-24](), [compiler/frontend/ast_derive_projector.ml:1-15]()

#### JSX Transformation Details

The JSX v4 transformation converts JSX elements into standard function calls:

```mermaid
graph LR
    JSXElement["<Component<br/>prop=value />"]
    
    JSXElement --> PropType["Generate props<'a> type"]
    JSXElement --> MakeCall["Call Component.make"]
    
    PropType --> TypeDecl["type props<'prop>"]
    MakeCall --> FuncCall["Component.make({ prop: value })"]
```

**Key Functions:**
- `make_props_record_type`: Generates prop type declarations ([compiler/syntax/src/jsx_v4.ml:221-233]())
- `recursively_transform_named_args_for_make`: Processes component parameters ([compiler/syntax/src/jsx_v4.ml:248-343]())

Sources: [compiler/syntax/src/jsx_v4.ml:1-100](), [compiler/syntax/src/jsx_v4.ml:221-343]()

#### External Processing Details

External declarations bridge ReScript and JavaScript:

```mermaid
graph TD
    External["external declaration"]
    
    External --> Attrs["Analyze Attributes"]
    Attrs --> ValName["@val<br/>Global Value"]
    Attrs --> Module["@module<br/>Import"]
    Attrs --> Scope["@scope<br/>Nested Access"]
    Attrs --> GetSet["@get/@set<br/>Property Access"]
    
    ValName --> FFI["FFI Specification"]
    Module --> FFI
    Scope --> FFI
    GetSet --> FFI
    
    FFI --> Codegen["JavaScript Generation"]
```

**Attribute Processing:**
- `@val`: Binds to global JavaScript value
- `@module`: Imports from ES6/CommonJS module
- `@scope`: Accesses nested properties
- `@get`/`@set`: Property getters/setters
- `@as`: Renames in output

Sources: [compiler/frontend/ast_external_process.ml:148-189](), [compiler/frontend/ast_external_process.ml:25-135]()

### Code Generation (Backend)

The backend converts the transformed AST into JavaScript output:

```mermaid
graph LR
    AST["Transformed AST"]
    Lambda["Lambda IR"]
    Optimize["Optimizations"]
    JSGen["JS Generation"]
    Output["JavaScript Output"]
    
    AST --> Lambda
    Lambda --> Optimize
    Optimize --> JSGen
    JSGen --> Output
    
    Optimize -->|"DCE"| DeadCode["Dead Code Elimination"]
    Optimize -->|"Inline"| Inline["Inlining"]
    Optimize -->|"Constant"| ConstFold["Constant Folding"]
```

**Backend Responsibilities:**
- Lambda IR generation from Parsetree
- Optimization passes (DCE, inlining, etc.)
- JavaScript code emission
- Source map generation
- Module format handling (ES6/CommonJS)

Sources: [compiler/core/lam_pass_exits.ml](), [compiler/core/lam_pass_lets_dce.ml]()

## Key Compiler Modules

### Syntax Processing Core

The `res_core` module serves as the main entry point for syntax operations:

```mermaid
graph TD
    ResCore["Res_core"]
    
    ResCore --> Doc["Res_doc<br/>Pretty Print Documents"]
    ResCore --> Grammar["Res_grammar<br/>Grammar Rules"]
    ResCore --> Token["Res_token<br/>Token Definitions"]
    ResCore --> Diagnostics["Res_diagnostics<br/>Error Messages"]
    ResCore --> Comments["Res_comments_table<br/>Comment Storage"]
    ResCore --> Printer["Res_printer<br/>Code Formatter"]
    ResCore --> Scanner["Res_scanner<br/>Lexer"]
    ResCore --> Parser["Res_parser<br/>Parser"]
```

**Module Responsibilities:**

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `Res_scanner` | Tokenization | Token stream generation |
| `Res_parser` | Parsing | AST construction |
| `Res_grammar` | Grammar | Syntax rules |
| `Res_printer` | Formatting | Pretty printing |
| `Res_parsetree_viewer` | AST Analysis | AST pattern detection |
| `Res_diagnostics` | Errors | Error message formatting |
| `Res_comments_table` | Comments | Comment preservation |

Sources: [compiler/syntax/src/res_core.ml:1-9]()

### AST Viewing and Analysis

The `Res_parsetree_viewer` module provides utilities for analyzing AST structures:

**Key Analysis Functions:**

```mermaid
graph LR
    Viewer["Res_parsetree_viewer"]
    
    Viewer --> ArrowType["arrow_type<br/>Extract function args"]
    Viewer --> FunExpr["fun_expr<br/>Decompose functions"]
    Viewer --> Binary["is_binary_expression<br/>Detect operators"]
    Viewer --> Ternary["is_ternary_expr<br/>Detect ternary"]
    Viewer --> Collect["collect_*<br/>Gather nodes"]
    
    ArrowType --> TypeInfo["Type Information"]
    FunExpr --> FuncInfo["Function Details"]
    Binary --> ExprInfo["Expression Type"]
    Ternary --> ExprInfo
    Collect --> Sequences["Node Sequences"]
```

**Analysis Categories:**
- **Type Analysis**: `arrow_type`, `functor_type` ([compiler/syntax/src/res_parsetree_viewer.ml:3-55]())
- **Expression Analysis**: `is_binary_expression`, `is_ternary_expr` ([compiler/syntax/src/res_parsetree_viewer.ml:315-329]())
- **Collection**: `collect_list_expressions`, `collect_array_expressions` ([compiler/syntax/src/res_parsetree_viewer.ml:89-105]())
- **Function Decomposition**: `fun_expr` extracts parameters and body ([compiler/syntax/src/res_parsetree_viewer.ml:203-237]())

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:1-100](), [compiler/syntax/src/res_parsetree_viewer.mli:1-50]()

### Pretty Printer

The `Res_printer` module implements code formatting:

```mermaid
graph TD
    Printer["Res_printer"]
    
    Printer --> Doc["Doc Combinators"]
    Printer --> Comments["Comment Handling"]
    Printer --> Layout["Layout Algorithm"]
    
    Doc --> Concat["concat"]
    Doc --> Group["group"]
    Doc --> Indent["indent"]
    Doc --> Line["line/hard_line"]
    
    Comments --> Leading["Leading Comments"]
    Comments --> Trailing["Trailing Comments"]
    Comments --> Inside["Inside Comments"]
    
    Layout --> Width["Print Width<br/>(100 chars)"]
    Layout --> Breaking["Line Breaking"]
```

**Printing Strategy:**
- Uses the **Doc combinator** pattern for layout-independent document construction
- Default print width: 100 characters ([compiler/syntax/src/res_printer.ml:8]())
- Preserves comments with position-aware placement ([compiler/syntax/src/res_printer.ml:50-320]())

**Key Functions:**
- `print_comments`: Attaches comments to AST nodes ([compiler/syntax/src/res_printer.ml:318-320]())
- `print_leading_comment`: Formats leading comments ([compiler/syntax/src/res_printer.ml:179-210]())
- `print_trailing_comment`: Formats trailing comments ([compiler/syntax/src/res_printer.ml:149-177]())

Sources: [compiler/syntax/src/res_printer.ml:1-100](), [compiler/syntax/src/res_printer.ml:318-350]()

### Type System Utilities

The `Ast_core_type` module provides type manipulation functions:

**Core Type Operations:**

| Function | Purpose |
|----------|---------|
| `lift_option_type` | Wraps type in `option<_>` |
| `is_unit` | Checks for unit type |
| `is_user_option` | Detects option types |
| `get_uncurry_arity` | Computes function arity |
| `list_of_arrow` | Decomposes arrow types |

**Arity Computation:**
- `get_uncurry_arity`: Returns arity of arrow types ([compiler/frontend/ast_core_type.ml:122-125]())
- Used for uncurried function optimization
- Handles polymorphic type wrappers

Sources: [compiler/frontend/ast_core_type.ml:1-50](), [compiler/frontend/ast_core_type.ml:111-150]()

## Compiler Invocation

The `bsc` compiler is invoked through various interfaces:

### Direct Invocation

```mermaid
graph LR
    CLI["cli/bsc.js"]
    Wrapper["Node.js Wrapper"]
    Binary["bsc.exe<br/>(Native Binary)"]
    Platform["Platform Package<br/>@rescript/linux-x64"]
    
    CLI --> Wrapper
    Wrapper --> Platform
    Platform --> Binary
    
    Binary --> Output["Compilation Output"]
```

**Binary Locations:**
- Platform-specific binaries in `@rescript/[platform]-[arch]` packages
- Example: `@rescript/linux-x64`, `@rescript/darwin-arm64`
- Executables: `bsc.exe`, `bsb_helper.exe`, `ninja.exe`

Sources: [package.json:44-49](), [packages/@rescript/linux-x64/package.json:32-40]()

### Build System Integration

The compiler is invoked by build systems:

```mermaid
graph TD
    Rewatch["rewatch<br/>(Rust)"]
    Legacy["rescript-legacy<br/>(Ninja)"]
    
    Rewatch --> BSC["bsc Compiler"]
    Legacy --> BSC
    
    BSC --> Files["Source Files"]
    BSC --> Flags["Compiler Flags"]
    
    Flags --> JSX["-jsx-version 4"]
    Flags --> RuntimePath["-runtime-path"]
    Flags --> Warnings["-w +a-4"]
    Flags --> PPX["-ppx"]
```

**Key Compiler Flags:**
- `-jsx-version`: JSX transformation version (default: 4)
- `-runtime-path`: Location of `@rescript/runtime` ([CHANGELOG.md:256]())
- `-w`: Warning configuration
- `-ppx`: PPX preprocessor path
- `-bs-g`: Debug mode for untagged variants ([CHANGELOG.md:512]())

Sources: [CHANGELOG.md:256](), [compiler/syntax/src/res_core.ml]()

## Output Artifacts

The compiler produces multiple output files:

### JavaScript Output

```mermaid
graph LR
    Source[".res file"]
    Compiler["bsc"]
    
    Compiler --> JS[".js file<br/>(CommonJS)"]
    Compiler --> MJS[".mjs file<br/>(ES6 Module)"]
    Compiler --> CMI[".cmi file<br/>(Interface)"]
    Compiler --> CMT[".cmt file<br/>(Typed AST)"]
    Compiler --> CMTI[".cmti file<br/>(Interface Typed AST)"]
```

**Output File Types:**

| Extension | Purpose | Content |
|-----------|---------|---------|
| `.js` | JavaScript (CommonJS) | Executable JavaScript code |
| `.mjs` | JavaScript (ES6) | ES6 module JavaScript |
| `.cmi` | Compiled interface | Binary interface for type checking |
| `.cmt` | Compiled module types | Typed AST for tooling |
| `.cmti` | Interface types | Typed interface for tooling |

**JavaScript Output Characteristics:**
- Header comment: `// Generated by ReScript, PLEASE EDIT WITH CARE` ([compiler/common/bs_version.ml:25]())
- Clean, readable JavaScript
- Preserves type information in `.cmt` files for editor tooling

Sources: [compiler/common/bs_version.ml:24-25](), [packages/@rescript/linux-x64/package.json]()

### Module Format Configuration

Output format is controlled via `rescript.json`:

```
{
  "package-specs": {
    "module": "es6",        // or "commonjs"
    "in-source": true
  }
}
```

**Module Formats:**
- `es6`: Generates `.mjs` with ES6 imports/exports
- `commonjs`: Generates `.js` with `require`/`module.exports`
- `es6-global`: ES6 with global namespace (deprecated, [CHANGELOG.md:44]())

Sources: [CHANGELOG.md:44]()

## Compiler Version Management

Version information is centrally managed:

```mermaid
graph TD
    Version["Version: 13.0.0-alpha.1"]
    
    Version --> Compiler["compiler/common/bs_version.ml"]
    Version --> Package["package.json"]
    Version --> Cargo["rewatch/Cargo.toml"]
    Version --> Yarn["yarn.config.cjs"]
    
    Yarn -->|"Enforces"| Compiler
    Yarn -->|"Enforces"| Package
    Yarn -->|"Enforces"| Cargo
```

**Version Synchronization:**
- Primary source: [compiler/common/bs_version.ml:24]()
- Enforced by: [yarn.config.cjs:17-95]()
- Checked in CI via `yarn constraints`

The `yarn.config.cjs` constraint system ensures all package versions stay synchronized across the monorepo.

Sources: [compiler/common/bs_version.ml:24](), [yarn.config.cjs:16-95](), [package.json:3](), [rewatch/Cargo.toml:3]()

---

# Page: Build Systems

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [rewatch/CompilerConfigurationSpec.md](rewatch/CompilerConfigurationSpec.md)
- [rewatch/src/build.rs](rewatch/src/build.rs)
- [rewatch/src/build/build_types.rs](rewatch/src/build/build_types.rs)
- [rewatch/src/build/clean.rs](rewatch/src/build/clean.rs)
- [rewatch/src/build/compile.rs](rewatch/src/build/compile.rs)
- [rewatch/src/build/deps.rs](rewatch/src/build/deps.rs)
- [rewatch/src/build/packages.rs](rewatch/src/build/packages.rs)
- [rewatch/src/build/parse.rs](rewatch/src/build/parse.rs)
- [rewatch/src/build/read_compile_state.rs](rewatch/src/build/read_compile_state.rs)
- [rewatch/src/cli.rs](rewatch/src/cli.rs)
- [rewatch/src/config.rs](rewatch/src/config.rs)
- [rewatch/src/helpers.rs](rewatch/src/helpers.rs)
- [rewatch/src/main.rs](rewatch/src/main.rs)
- [rewatch/src/project_context.rs](rewatch/src/project_context.rs)
- [rewatch/src/sourcedirs.rs](rewatch/src/sourcedirs.rs)
- [rewatch/src/watcher.rs](rewatch/src/watcher.rs)
- [rewatch/testrepo/package.json](rewatch/testrepo/package.json)
- [rewatch/testrepo/yarn.lock](rewatch/testrepo/yarn.lock)
- [rewatch/tests/compile.sh](rewatch/tests/compile.sh)
- [rewatch/tests/experimental.sh](rewatch/tests/experimental.sh)
- [rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt](rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt)
- [rewatch/tests/snapshots/dependency-cycle.txt](rewatch/tests/snapshots/dependency-cycle.txt)
- [rewatch/tests/snapshots/remove-file.txt](rewatch/tests/snapshots/remove-file.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt](rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep.txt](rewatch/tests/snapshots/rename-file-internal-dep.txt)
- [rewatch/tests/snapshots/rename-file-with-interface.txt](rewatch/tests/snapshots/rename-file-with-interface.txt)
- [rewatch/tests/snapshots/rename-file.txt](rewatch/tests/snapshots/rename-file.txt)
- [rewatch/tests/snapshots/rename-interface-file.txt](rewatch/tests/snapshots/rename-interface-file.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



This document covers ReScript's build system architecture, focusing on the evolution from the legacy ninja-based system to the modern Rust-based `rewatch` system. It explains how both systems coexist, their components, and the platform-specific distribution strategy.

For information about the CLI tools themselves, see [Command-Line Interface](#2.3). For details about project configuration, see [Build Configuration Schema](#5.1).

## Evolution and Dual System Architecture

ReScript underwent a major build system evolution in version 12.0.0-alpha.15, transitioning from a ninja-based build system to a Rust-based `rewatch` system while maintaining backward compatibility through a legacy fallback.

### Build System Routing

```mermaid
graph TD
    A[rescript CLI] --> B{"Build System Router"}
    B --> C["rewatch Build System<br/>(Default v12+)"]
    B --> D["rescript legacy<br/>(Ninja-based Fallback)"]
    
    C --> E["rescript.exe<br/>(Rust Binary)"]
    D --> F["bsb + ninja.exe<br/>(Legacy Binaries)"]
    
    E --> G["File Watching<br/>Incremental Compilation"]
    F --> H["ninja.exe<br/>bsb_helper.exe"]
    
    G --> I["bsc.exe<br/>(Core Compiler)"]
    H --> I
    
    I --> J["JavaScript Output<br/>TypeScript Definitions"]
```

The routing logic determines which build system to use based on user commands and project configuration. The `rescript` command defaults to the new system, while `rescript legacy` explicitly uses the ninja-based system.

Sources: [CHANGELOG.md:152-155](), [package.json:40-45]()

### Component Architecture

```mermaid
graph TB
    subgraph "Modern Architecture (v12+)"
        A1["rewatch/src/main.rs<br/>Entry Point"] --> A2["Rust Build Engine<br/>File Watching"]
        A2 --> A3["Incremental Compilation<br/>Dependency Tracking"]
        A3 --> A4["bsc.exe Invocation<br/>OCaml Compiler"]
    end
    
    subgraph "Legacy Architecture (Fallback)"
        B1["rescript-legacy.exe<br/>bsb Entry Point"] --> B2["ninja Build System<br/>Parallel Execution"]
        B2 --> B3["bsb_helper.exe<br/>Build Coordination"]
        B3 --> B4["bsc.exe Invocation<br/>OCaml Compiler"]
    end
    
    subgraph "Shared Components"
        C1["bsc.exe<br/>Core ReScript Compiler"]
        C2["rescript-tools.exe<br/>Analysis Tools"]
        C3["rescript-editor-analysis.exe<br/>Editor Support"]
    end
    
    A4 --> C1
    B4 --> C1
    C1 --> D1["JavaScript Output<br/>.js/.mjs/.cjs files"]
    C1 --> D2["TypeScript Definitions<br/>.d.ts files"]
```

Both build systems share the same core compiler (`bsc.exe`) but differ in their build orchestration and dependency management approaches.

Sources: [rewatch/Cargo.toml:1-6](), [packages/@rescript/linux-x64/package.json:31-39]()

## Platform Distribution Architecture

### Package Structure

```mermaid
graph TB
    A["rescript<br/>Main Package"] --> B["Platform Detection<br/>optionalDependencies"]
    
    B --> C1["@rescript/darwin-arm64<br/>macOS ARM64"]
    B --> C2["@rescript/darwin-x64<br/>macOS Intel"]
    B --> C3["@rescript/linux-arm64<br/>Linux ARM64"] 
    B --> C4["@rescript/linux-x64<br/>Linux x64"]
    B --> C5["@rescript/win32-x64<br/>Windows x64"]
    
    subgraph "Binary Distribution"
        D1["bsc.exe<br/>Core Compiler"]
        D2["rescript.exe<br/>Rewatch Binary"]
        D3["rescript-legacy.exe<br/>Legacy BSB"]
        D4["ninja.exe<br/>Build System"]
        D5["bsb_helper.exe<br/>Build Helper"]
        D6["rescript-tools.exe<br/>Analysis Tools"]
        D7["rescript-editor-analysis.exe<br/>Editor Support"]
    end
    
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4
    C1 --> D5
    C1 --> D6
    C1 --> D7
```

The main `rescript` package uses optional dependencies to efficiently distribute platform-specific binaries, avoiding unnecessary downloads for unsupported platforms.

Sources: [package.json:78-84](), [packages/@rescript/darwin-arm64/package.json:31-39]()

### Binary Distribution Matrix

| Binary | Purpose | Build System |
|--------|---------|--------------|
| `bsc.exe` | Core ReScript compiler (OCaml) | Both |
| `rescript.exe` | Rewatch build system (Rust) | Modern |
| `rescript-legacy.exe` | Legacy BSB system | Legacy |
| `ninja.exe` | Parallel build executor | Legacy |
| `bsb_helper.exe` | Build coordination helper | Legacy |
| `rescript-tools.exe` | Analysis and utility tools | Both |
| `rescript-editor-analysis.exe` | Editor language server | Both |

Sources: [packages/@rescript/linux-x64/package.json:31-39]()

## Build Configuration System

### Configuration Schema Integration

```mermaid
graph LR
    A["rescript.json<br/>Project Config"] --> B["JSON Schema Validation<br/>build-schema.json"]
    B --> C["Build System Router"]
    
    C --> D1["Rewatch Config<br/>Rust Parsing"]
    C --> D2["BSB Config<br/>OCaml Parsing"]
    
    D1 --> E["Source Discovery<br/>Dependency Resolution"]
    D2 --> E
    
    E --> F1["package-specs<br/>Module Format"]
    E --> F2["jsx<br/>Transform Config"]
    E --> F3["compiler-flags<br/>bsc Options"]
    E --> F4["dependencies<br/>Library Resolution"]
```

Both build systems parse the same `rescript.json` configuration but handle it through different implementation paths.

Sources: [docs/docson/build-schema.json:366-490]()

### Configuration Fields

The build configuration supports both modern and legacy field names:

| Modern Field | Legacy Field | Purpose |
|--------------|--------------|---------|
| `dependencies` | `bs-dependencies` | ReScript package dependencies |
| `dev-dependencies` | `bs-dev-dependencies` | Development-only dependencies |
| `compiler-flags` | `bsc-flags` | Compiler options |

Sources: [CHANGELOG.md:77-78](), [docs/docson/build-schema.json:393-426]()

## Version Synchronization System

### Multi-Component Version Management

```mermaid
graph TD
    A["yarn.config.cjs<br/>Version Enforcement"] --> B["EXPECTED_VERSION<br/>12.0.0-beta.5"]
    
    B --> C1["package.json<br/>npm Version"]
    B --> C2["compiler/common/bs_version.ml<br/>OCaml Version"]
    B --> C3["rewatch/Cargo.toml<br/>Rust Version"]
    B --> C4["Platform Packages<br/>@rescript/* Versions"]
    
    C1 --> D["yarn constraints<br/>Validation"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E{"Constraint Check"}
    E -->|Pass| F["Build Proceeds"]
    E -->|Fail| G["Version Mismatch Error"]
```

The version synchronization system ensures all components (npm packages, OCaml compiler, Rust binaries) maintain version consistency across the entire toolchain.

Sources: [yarn.config.cjs:16-96](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3]()

### Constraint Enforcement

The constraint system validates version consistency across:

- Main `rescript` package version
- All platform-specific `@rescript/*` package versions  
- OCaml compiler version in `bs_version.ml`
- Rust binary version in `Cargo.toml`
- Workspace package metadata synchronization

Sources: [yarn.config.cjs:50-95]()

## Build System Coexistence

### Command Routing

| Command | Target System | Binary |
|---------|---------------|--------|
| `rescript build` | Rewatch (default) | `rescript.exe` |
| `rescript legacy build` | Ninja-based | `rescript-legacy.exe` + `ninja.exe` |
| `rescript clean` | Rewatch | `rescript.exe` |
| `rescript legacy clean` | Ninja-based | `rescript-legacy.exe` |

The dual system architecture allows gradual migration while maintaining compatibility with existing workflows and tooling that depend on the ninja-based system.

Sources: [CHANGELOG.md:152-155](), [package.json:40-45]()

### Incremental Compilation Differences

The rewatch system implements file watching and incremental compilation natively in Rust, while the legacy system relies on ninja's dependency tracking and parallel execution capabilities. Both systems ultimately invoke the same `bsc.exe` compiler but differ in their dependency analysis and build orchestration strategies.

Sources: [CHANGELOG.md:152](), [rewatch/Cargo.toml:7-28]()

---

# Page: Rewatch Build System

# Rewatch Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [rewatch/CompilerConfigurationSpec.md](rewatch/CompilerConfigurationSpec.md)
- [rewatch/src/build.rs](rewatch/src/build.rs)
- [rewatch/src/build/build_types.rs](rewatch/src/build/build_types.rs)
- [rewatch/src/build/clean.rs](rewatch/src/build/clean.rs)
- [rewatch/src/build/compile.rs](rewatch/src/build/compile.rs)
- [rewatch/src/build/deps.rs](rewatch/src/build/deps.rs)
- [rewatch/src/build/packages.rs](rewatch/src/build/packages.rs)
- [rewatch/src/build/parse.rs](rewatch/src/build/parse.rs)
- [rewatch/src/build/read_compile_state.rs](rewatch/src/build/read_compile_state.rs)
- [rewatch/src/cli.rs](rewatch/src/cli.rs)
- [rewatch/src/config.rs](rewatch/src/config.rs)
- [rewatch/src/helpers.rs](rewatch/src/helpers.rs)
- [rewatch/src/main.rs](rewatch/src/main.rs)
- [rewatch/src/project_context.rs](rewatch/src/project_context.rs)
- [rewatch/src/sourcedirs.rs](rewatch/src/sourcedirs.rs)
- [rewatch/src/watcher.rs](rewatch/src/watcher.rs)
- [rewatch/testrepo/package.json](rewatch/testrepo/package.json)
- [rewatch/testrepo/yarn.lock](rewatch/testrepo/yarn.lock)
- [rewatch/tests/compile.sh](rewatch/tests/compile.sh)
- [rewatch/tests/experimental.sh](rewatch/tests/experimental.sh)
- [rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt](rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt)
- [rewatch/tests/snapshots/dependency-cycle.txt](rewatch/tests/snapshots/dependency-cycle.txt)
- [rewatch/tests/snapshots/remove-file.txt](rewatch/tests/snapshots/remove-file.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt](rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep.txt](rewatch/tests/snapshots/rename-file-internal-dep.txt)
- [rewatch/tests/snapshots/rename-file-with-interface.txt](rewatch/tests/snapshots/rename-file-with-interface.txt)
- [rewatch/tests/snapshots/rename-file.txt](rewatch/tests/snapshots/rename-file.txt)
- [rewatch/tests/snapshots/rename-interface-file.txt](rewatch/tests/snapshots/rename-interface-file.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



The Rewatch Build System is a Rust-based build system that became the default build system for ReScript in version 12. It provides file watching, incremental compilation, and serves as the primary interface for the `rescript` command. This document covers the architecture, implementation, and integration of the rewatch system within the ReScript toolchain.

For information about the legacy ninja-based build system that rewatch replaced, see [Legacy Build System (bsb/ninja)](#2.2.2). For details about the core ReScript compiler that rewatch orchestrates, see [ReScript Compiler (bsc)](#2.1).

## System Overview

The rewatch build system represents a major architectural shift in ReScript's build infrastructure, moving from a ninja-based system (`bsb`) to a Rust-based implementation that provides enhanced file watching capabilities and improved performance.

### Rewatch vs Legacy Build System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        A["`rescript` command"] --> B["Build System Router"]
        C["`rescript legacy` command"] --> B
    end
    
    subgraph "Build Systems"
        B --> D["rewatch (Default v12+)"]
        B --> E["bsb/ninja (Legacy)"]
        
        D --> F["rescript.exe (Rust binary)"]
        E --> G["rescript-legacy.exe"]
        E --> H["ninja.exe"]
        E --> I["bsb_helper.exe"]
    end
    
    subgraph "Core Compilation"
        F --> J["bsc.exe"]
        G --> J
        H --> J
        I --> J
    end
    
    subgraph "File System"
        K["ReScript Source Files"] --> D
        K --> E
        L["rescript.json Config"] --> D
        L --> E
    end
    
    style F fill:#e1f5fe
    style D fill:#e1f5fe
```

Sources: [CHANGELOG.md:150-155](), [package.json:40-45](), [Makefile:18-20]()

### Core Components

The rewatch system consists of several key components working together:

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `rescript.exe` | Rust Binary | Main rewatch executable | `rewatch/src/` |
| File Watcher | Rust Module | Monitors source file changes | Built into rewatch |
| Dependency Graph | Internal | Tracks module dependencies | Built into rewatch |
| Compiler Interface | Process Spawning | Invokes `bsc.exe` for compilation | Built into rewatch |

Sources: [rewatch/Cargo.toml:1-34](), [scripts/copyExes.js:48-50]()

## Architecture and Implementation

### Rust-Based Core Architecture

```mermaid
graph LR
    subgraph "rewatch Binary Structure"
        A["main.rs"] --> B["File Watcher"]
        A --> C["Dependency Tracker"]  
        A --> D["Compiler Interface"]
        A --> E["CLI Handler"]
        
        B --> F["notify crate"]
        C --> G["Dependency Graph"]
        D --> H["bsc.exe Process"]
        E --> I["clap Arguments"]
    end
    
    subgraph "External Dependencies"
        J["Source Files (.res/.resi)"] --> B
        K["rescript.json"] --> E
        L["File System Events"] --> F
    end
    
    subgraph "Compilation Output"
        H --> M["JavaScript Files"]
        H --> N["Type Definition Files"]
        H --> O["Build Artifacts"]
    end
```

Sources: [rewatch/Cargo.toml:7-29](), [.github/workflows/ci.yml:130-150]()

The rewatch system leverages several Rust crates for its functionality:

- **notify**: File system watching (`notify = "5.1.0"`)
- **futures**: Async runtime management (`futures = "0.3.25"`)
- **clap**: Command-line argument parsing (`clap = { version = "4.3", features = ["derive"] }`)
- **rayon**: Parallel processing (`rayon = "1.6.1"`)

### Build Process Flow

```mermaid
sequenceDiagram
    participant User
    participant rewatch["rescript.exe"]
    participant FileWatcher["File Watcher"]
    participant DepTracker["Dependency Tracker"]
    participant bsc["bsc.exe"]
    
    User->>rewatch: "rescript build"
    rewatch->>FileWatcher: Initialize watching
    rewatch->>DepTracker: Build dependency graph
    
    loop Incremental Compilation
        FileWatcher->>rewatch: File change detected
        rewatch->>DepTracker: Update affected modules
        DepTracker->>rewatch: Return compilation order
        rewatch->>bsc: Compile changed modules
        bsc->>rewatch: Return compilation results
        rewatch->>User: Display build status
    end
```

Sources: [CHANGELOG.md:150-155](), [rewatch/Cargo.toml:21]()

## File Watching and Incremental Compilation

The rewatch system provides sophisticated file watching capabilities that enable efficient incremental compilation:

### File System Integration

```mermaid
graph TB
    subgraph "File System Layer"
        A["Source Directory"] --> B[".res files"]
        A --> C[".resi files"] 
        A --> D["rescript.json"]
    end
    
    subgraph "Watch System"
        E["notify Watcher"] --> F["Event Queue"]
        F --> G["Change Detection"]
        G --> H["Dependency Analysis"]
    end
    
    subgraph "Compilation Pipeline"
        H --> I["Module Ordering"]
        I --> J["Incremental Build"]
        J --> K["bsc.exe Invocation"]
    end
    
    B --> E
    C --> E
    D --> E
    
    style E fill:#fff3e0
    style H fill:#e8f5e8
```

Sources: [rewatch/Cargo.toml:21](), [CHANGELOG.md:69-70]()

The file watching system supports:
- **Real-time monitoring** of source file changes
- **Dependency-aware rebuilding** that only recompiles affected modules
- **Cross-platform compatibility** across Linux, macOS, and Windows
- **Performance optimization** through parallel compilation

## Version Management and Distribution

### Platform-Specific Distribution

The rewatch binary is distributed through platform-specific npm packages:

| Platform Package | Architecture | Binary Location |
|------------------|--------------|-----------------|
| `@rescript/darwin-arm64` | macOS ARM64 | `bin/rescript.exe` |
| `@rescript/darwin-x64` | macOS Intel | `bin/rescript.exe` |
| `@rescript/linux-arm64` | Linux ARM64 | `bin/rescript.exe` |
| `@rescript/linux-x64` | Linux x64 | `bin/rescript.exe` |
| `@rescript/win32-x64` | Windows x64 | `bin/rescript.exe` |

Sources: [packages/@rescript/darwin-arm64/package.json:31-39](), [packages/@rescript/linux-x64/package.json:31-39]()

### Version Synchronization

```mermaid
graph LR
    A["yarn.config.cjs"] --> B["EXPECTED_VERSION"]
    B --> C["bs_version.ml"]
    B --> D["Cargo.toml"]
    B --> E["package.json files"]
    
    F["yarn constraints"] --> G["Version Validation"]
    G --> H["CI/CD Enforcement"]
    
    C --> F
    D --> F  
    E --> F
    
    style B fill:#fff3e0
```

Sources: [yarn.config.cjs:17-96](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3]()

## Integration with CI/CD Pipeline

### Build and Test Infrastructure

The rewatch system is integrated into the comprehensive CI/CD pipeline:

```mermaid
graph TB
    subgraph "CI Build Process"
        A["GitHub Actions"] --> B["Rust Toolchain Setup"]
        B --> C["Cargo Build"]
        C --> D["Binary Artifact"]
        
        D --> E["Platform Distribution"]
        E --> F["Integration Tests"]
        F --> G["NPM Publication"]
    end
    
    subgraph "Testing Layers"
        H["Unit Tests"] --> I["cargo test"]
        J["Integration Tests"] --> K["rewatch/tests/suite-ci.sh"]
        L["Installation Tests"] --> M["pkg.pr.new validation"]
    end
    
    C --> H
    D --> J
    G --> L
    
    style C fill:#f3e5f5
    style K fill:#e1f5fe
```

Sources: [.github/workflows/ci.yml:123-144](), [.github/workflows/ci.yml:377-379]()

### Cross-Platform Compilation

The CI system builds rewatch for multiple targets:

- **Linux**: `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl`
- **macOS**: `x86_64-apple-darwin`, `aarch64-apple-darwin`  
- **Windows**: `x86_64-pc-windows-gnu`

Each platform target produces a statically-linked binary for distribution in the corresponding platform package.

Sources: [.github/workflows/ci.yml:35-59](), [scripts/copyExes.js:48-50]()

## Testing and Validation

### Test Suite Organization

The rewatch system includes comprehensive testing at multiple levels:

| Test Type | Location | Purpose |
|-----------|----------|---------|
| Rust Unit Tests | `cargo test` | Core functionality validation |
| Integration Tests | `rewatch/tests/suite-ci.sh` | End-to-end build testing |
| Installation Tests | CI pipeline | Package installation validation |
| Syntax Tests | `scripts/test_syntax.sh` | Parser integration testing |

Sources: [.github/workflows/ci.yml:140-143](), [scripts/test_syntax.sh:1-122](), [Makefile:46-47]()

### Compatibility Testing

The system maintains backward compatibility through:
- **Legacy fallback**: `rescript legacy` command for ninja-based builds
- **Configuration compatibility**: Existing `rescript.json` files work unchanged
- **API stability**: Consistent command-line interface across versions

Sources: [CHANGELOG.md:150-155](), [package.json:44]()

---

# Page: Legacy Build System (Ninja)

# Legacy Build System (Ninja)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [docs/docson/build-schema.json](docs/docson/build-schema.json)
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



## Purpose and Scope

This document covers the legacy Ninja-based build system for ReScript, which was the default build system prior to ReScript v12. As of v12, the modern Rust-based Rewatch system became the default, and the Ninja-based system is now accessed through the `rescript-legacy` binary.

The legacy system uses the Ninja build tool to orchestrate compilation, generating a `build.ninja` file that tracks dependencies and determines which files need recompilation. This system remains available for backward compatibility and as a fallback option.

For information about the modern Rust-based build system that became the default in ReScript v12, see [Rewatch Build System](#2.2.1).

Sources: [CHANGELOG.md:500-502](), [package.json:44-49]()

## Architecture Overview

The legacy Ninja build system consists of components that work together to generate and execute build rules through the Ninja build tool:

```mermaid
graph TB
    A["rescript-legacy binary"] --> B["rescript-legacy.exe"]
    B --> C["Build Configuration Parser"]
    C --> D["build.ninja Generator"]
    
    E["rescript.json"] --> C
    F["Source Files (.res/.resi)"] --> C
    
    D --> G["build.ninja file"]
    G --> H["ninja.exe"]
    
    H --> I["bsc.exe invocations"]
    I --> J["JavaScript Output (.js/.mjs)"]
    I --> K["Compiled Interfaces (.cmi)"]
    I --> L["Type Definitions (.d.ts)"]
    
    M["bsb_helper.exe"] --> C
    M --> D
    
    subgraph "Build Orchestration"
        G
        H
    end
    
    subgraph "Binary Distribution"
        B
        H
        M
        I
    end
```

This diagram shows the key executables in the system: **Architecture: Legacy Ninja Build System Components**

| Binary | Location | Purpose |
|--------|----------|---------|
| `rescript-legacy.exe` | Platform packages bin/ | Legacy build system entry point |
| `ninja.exe` | Platform packages bin/ | Ninja build tool executable |
| `bsb_helper.exe` | Platform packages bin/ | Build coordination helper |
| `bsc.exe` | Platform packages bin/ | ReScript compiler |

Sources: [packages/@rescript/linux-x64/package.json:32-40](), [package.json:48](), [CHANGELOG.md:174]()

## Accessing the Legacy System

Since ReScript v12.0.0-beta.14, the legacy Ninja-based build system is accessed through a separate `rescript-legacy` binary rather than through the main `rescript` command:

**Using rescript-legacy Binary**
```bash
# Use the legacy build system
rescript-legacy build

# Clean using legacy system
rescript-legacy clean

# Watch mode with legacy system
rescript-legacy build -w
```

**Command Comparison**

| Command | Default (Rewatch) | Legacy (Ninja) |
|---------|-------------------|----------------|
| Build | `rescript build` | `rescript-legacy build` |
| Clean | `rescript clean` | `rescript-legacy clean` |
| Watch | `rescript build -w` | `rescript-legacy build -w` |

The `rescript-legacy` command is available alongside the main `rescript` command in the same npm package installation.

Sources: [CHANGELOG.md:174](), [package.json:48]()

## Core Components

### ninja.exe
The Ninja build tool (version included with ReScript) serves as the core build orchestrator. Ninja executes build rules defined in the `build.ninja` file, providing fast incremental builds through precise dependency tracking. Ninja only rebuilds files whose dependencies have changed, making subsequent builds very fast.

### build.ninja File
The `build.ninja` file is generated by the legacy build system and contains:
- Build rules for compiling `.res` and `.resi` files
- Dependency relationships between modules
- Compiler invocation commands with appropriate flags
- Build edges connecting sources to outputs

### bsb_helper.exe
A helper utility that coordinates aspects of the build process including:
- Source file discovery based on `rescript.json` configuration
- Dependency analysis across modules
- Generation of build rules for the `build.ninja` file
- Module interface resolution

### rescript-legacy.exe
The entry point binary that orchestrates the legacy build process:
- Parses `rescript.json` configuration
- Invokes `bsb_helper.exe` for build coordination
- Generates `build.ninja` file
- Executes `ninja.exe` to perform the actual compilation

Sources: [packages/@rescript/linux-x64/package.json:32-40](), [CREDITS.md:47-49]()

## Build.ninja Generation

The legacy build system generates a `build.ninja` file based on the project configuration. This process involves several steps:

**Build.ninja Generation Flow**
```mermaid
graph TD
    A["rescript.json"] --> B["Configuration Parser"]
    B --> C["Source Discovery"]
    C --> D["Dependency Analysis"]
    
    D --> E["Build Rule Generation"]
    E --> F["Module Compilation Rules"]
    E --> G["Interface Compilation Rules"]
    E --> H["Dependency Edges"]
    
    F --> I["build.ninja"]
    G --> I
    H --> I
    
    I --> J["ninja.exe Execution"]
    J --> K["Parallel Compilation"]
    K --> L["bsc.exe for each module"]
```

**Build.ninja Structure**

The generated `build.ninja` file contains:
- **Build rules**: Templates for compiler invocations
- **Build statements**: Specific compilation tasks for each module
- **Dependencies**: Explicit and implicit dependency declarations
- **Variables**: Compiler paths, flags, and output directories

Sources: [CREDITS.md:47-49]()

## Configuration Schema

The legacy build system uses the same `rescript.json` configuration file as the modern system, with comprehensive schema validation and build options:

### Core Configuration Options

| Configuration | Type | Description |
|---------------|------|-------------|
| `name` | string | Package name (required) |
| `sources` | array/object | Source code locations (required) |
| `bs-dependencies` | array | ReScript dependencies |
| `package-specs` | array/object | Output module formats |
| `bsc-flags` | array/object | Compiler flags |

### Source Configuration
The `sources` configuration supports flexible source discovery patterns that the legacy build system uses to generate compilation rules:

**Source Configuration Structure**
```mermaid
graph TD
    A["sources"] --> B["Array of sourceItem"]
    A --> C["Single sourceItem"]
    
    B --> D["String: dir path"]
    B --> E["Object: detailed config"]
    
    E --> F["dir: string"]
    E --> G["files: array or pattern"]
    E --> H["public: array or 'all'"]
    E --> I["subdirs: boolean or sources"]
    E --> J["type: 'dev' for dev-only"]
    
    G --> K["Explicit file list"]
    G --> L["slow-re: regex pattern"]
    L --> M["excludes: array"]
    
    I --> N["true: traverse all"]
    I --> O["sources config: nested"]
```

Each source configuration results in corresponding build rules in `build.ninja` for the discovered files.

Sources: [docs/docson/build-schema.json:158-292]()

### Package Specifications
The build system supports multiple output formats through `package-specs`:

```mermaid
graph TB
    A["package-specs"] --> B["Module Format"]
    A --> C["Format Object"]
    
    B --> D["commonjs"]
    B --> E["esmodule"] 
    B --> F["es6 (deprecated)"]
    B --> G["es6-global (deprecated)"]
    
    C --> H["module: Format Type"]
    C --> I["in-source: Boolean"]
    C --> J["suffix: File Extension"]
    
    J --> K[".js (default)"]
    J --> L[".mjs"]
    J --> M[".cjs"]
```

Sources: [docs/docson/build-schema.json:4-36](), [docs/docson/build-schema.json:462-465]()

## Build Process Workflow

The legacy build system follows a structured workflow from configuration to compilation:

**Complete Build Workflow**
```mermaid
graph TD
    A["rescript-legacy build"] --> B["Parse rescript.json"]
    B --> C["Validate build-schema.json"]
    C --> D["Discover source files"]
    
    D --> E["Resolve bs-dependencies"]
    D --> F["Resolve dev-dependencies"]
    
    E --> G["Analyze module dependencies"]
    F --> G
    
    G --> H["Generate build.ninja"]
    H --> I["Write ninja rules"]
    I --> J["Write build edges"]
    J --> K["Write dependency declarations"]
    
    K --> L["Execute ninja.exe"]
    L --> M["Ninja schedules tasks"]
    M --> N["Parallel bsc.exe invocations"]
    
    N --> O["Compile .res to .js"]
    N --> P["Compile .resi to .cmi"]
    N --> Q["Generate .d.ts if gentype"]
    
    R["Watch mode (-w)"] --> S["Monitor file changes"]
    S --> T["Regenerate build.ninja"]
    T --> L
```

The workflow shows how configuration flows through parsing, validation, and dependency resolution before generating the `build.ninja` file that Ninja uses to execute parallel compilation tasks.

**Incremental Build Optimization**

Ninja tracks file modification times and only recompiles modules whose source files or dependencies have changed. This is implemented through:
- Timestamp checking in `build.ninja` rules
- Dependency declarations between modules
- Interface file (`.cmi`) tracking

Sources: [docs/docson/build-schema.json:379-393](), [docs/docson/build-schema.json:117-122]()

## Ninja Build Rules

The `build.ninja` file generated by the legacy system contains several types of build rules:

**Build Rule Types**

| Rule Type | Purpose | Output |
|-----------|---------|--------|
| Interface compilation | Compile `.resi` files | `.cmi` files |
| Implementation compilation | Compile `.res` files | `.js`, `.cmi` files |
| Dependency rules | Track module dependencies | Build edges |

**Example Build Rule Structure**

A typical build rule in `build.ninja` specifies:
```
rule compile_res
  command = bsc.exe [flags] -impl $in -o $out
  description = Compiling $in

build lib/js/src/Module.js: compile_res src/Module.res | dependencies
```

Sources: [CREDITS.md:47-49]()

## Advanced Build Features

### Generators and Build Rules
The legacy system supports custom build generators through `rescript.json`:

**Generator Types**

| Generator Type | Field | Purpose |
|----------------|-------|---------|
| Rule Generator | `generators` | Custom shell commands for build-time code generation |
| Build Generator | `generators[].edge` | Dependency edge definitions for generated files |

**Rule Generator Example Configuration**
```json
{
  "generators": [
    {
      "name": "ocamllex",
      "command": "ocamllex.opt $in -o $out"
    }
  ]
}
```

These generators are incorporated into the `build.ninja` file as custom build rules.

Sources: [docs/docson/build-schema.json:131-142](), [docs/docson/build-schema.json:394-400]()

### PPX Integration
PPX preprocessors are integrated through the `ppx-flags` configuration and invoked before `bsc.exe` compilation:

**PPX Processing Flow**
```mermaid
graph LR
    A["ppx-flags config"] --> B["Resolve PPX binary"]
    B --> C["node_modules lookup"]
    C --> D["PPX preprocessor.exe"]
    
    E[".res source"] --> D
    D --> F["Transformed AST"]
    F --> G["bsc.exe compilation"]
    G --> H[".js output"]
```

The PPX execution is embedded in the `build.ninja` compilation rules, running as a preprocessing step.

Sources: [docs/docson/build-schema.json:94-108](), [docs/docson/build-schema.json:447-453]()

### Post-Build Hooks
The `js-post-build` configuration enables custom JavaScript post-processing:

**Post-Build Hook Execution**
```mermaid
graph TD
    A["bsc.exe compilation"] --> B[".js file generated"]
    B --> C["js-post-build.cmd"]
    C --> D["Execute with $file argument"]
    D --> E["Custom processing"]
    E --> F["Final output"]
```

The hook command receives the generated file path and can perform transformations, validations, or other post-processing steps.

Sources: [docs/docson/build-schema.json:123-130](), [docs/docson/build-schema.json:455-461]()

## Compiler Integration

The legacy build system interfaces with `bsc.exe` through command-line invocations specified in `build.ninja` rules:

**Compiler Invocation Flow**
```mermaid
graph TD
    A["build.ninja rule"] --> B["ninja.exe scheduler"]
    B --> C["bsc.exe invocation"]
    
    D["bsc-flags config"] --> E["Command line flags"]
    F["warnings config"] --> E
    G["ppx-flags config"] --> E
    
    E --> C
    
    C --> H["Parse .res/.resi"]
    H --> I["Type checking"]
    I --> J["Code generation"]
    J --> K[".js output"]
    J --> L[".cmi output"]
```

### Compiler Flags Management

**Configuration Fields Affecting bsc.exe**

| Configuration Field | Deprecated Alternative | Purpose |
|---------------------|------------------------|---------|
| `compiler-flags` | `bsc-flags` | Direct flags passed to bsc.exe |
| `warnings.number` | - | Warning number configuration (+/-) |
| `warnings.error` | - | Promote warnings to errors |
| `ppx-flags` | - | PPX preprocessor flags |
| `bs-external-includes` | - | Additional include directories (-I) |

The `bsc-flags` field is deprecated in favor of `compiler-flags` as of ReScript v12.

Sources: [docs/docson/build-schema.json:417-424](), [docs/docson/build-schema.json:425-446](), [CHANGELOG.md:425]()

### Output Generation

The build system coordinates multiple output types through `bsc.exe`:

**Output File Types**

| Output Type | Extension | Purpose |
|-------------|-----------|---------|
| JavaScript | `.js`, `.mjs`, `.cjs` | Executable code |
| Compiled interface | `.cmi` | Module interface for type checking |
| TypeScript definitions | `.d.ts` | TypeScript interop (with gentype) |

The output format and suffix are controlled by the `package-specs` configuration field.

Sources: [docs/docson/build-schema.json:4-36](), [docs/docson/build-schema.json:459-465]()

## Legacy System Advantages

The ninja-based build system provides several key benefits that justify its continued maintenance as a fallback:

1. **Proven Reliability**: Battle-tested build orchestration with robust dependency tracking
2. **Platform Independence**: Works across all supported ReScript platforms without Rust dependencies
3. **Incremental Builds**: Efficient rebuild optimization through ninja's dependency analysis
4. **Extensibility**: Support for custom generators and build rules

The legacy system ensures ReScript builds remain functional even in environments where the modern rewatch system cannot operate, maintaining the reliability and accessibility of the ReScript toolchain.

Sources: [CREDITS.md:47-49]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



## Purpose and Scope

This document describes the command-line interface provided by the ReScript toolchain, including the main `rescript` command, the `rescript-legacy` and `rescript-tools` binaries, and their various subcommands and flags. For information about the underlying build systems these CLIs orchestrate, see [Build Systems](#2.2). For configuration options that control CLI behavior, see [Build Configuration Schema](#5.1).

---

## CLI Binary Distribution

The ReScript toolchain exposes five primary command-line binaries distributed through npm:

| Binary | Purpose | Implementation |
|--------|---------|----------------|
| `rescript` | Main CLI entry point using Rewatch build system (default since v12) | Node.js wrapper invoking Rust-based `rescript.exe` |
| `rescript-legacy` | CLI entry point using legacy Ninja-based build system | Node.js wrapper invoking OCaml-based `rescript-legacy.exe` |
| `rescript-tools` | Static analysis and tooling commands (reanalyze, doc extraction) | Node.js wrapper invoking `rescript-tools.exe` |
| `bsc` | Direct access to the ReScript compiler | Node.js wrapper invoking OCaml-based `bsc.exe` |
| `bstracing` | Build tracing and profiling utility | Node.js wrapper invoking tracing tools |

Sources: [package.json:44-50](), [CHANGELOG.md:174]()

### CLI Binary Architecture

```mermaid
graph TB
    User["Developer"]
    
    subgraph "Main Package (rescript)"
        RescriptCLI["rescript<br/>cli/rescript.js"]
        LegacyCLI["rescript-legacy<br/>cli/rescript-legacy.js"]
        ToolsCLI["rescript-tools<br/>cli/rescript-tools.js"]
        BscCLI["bsc<br/>cli/bsc.js"]
        TracingCLI["bstracing<br/>cli/bstracing.js"]
    end
    
    subgraph "Platform Packages"
        PlatformBins["@rescript/linux-x64<br/>@rescript/darwin-arm64<br/>@rescript/win32-x64<br/>etc."]
    end
    
    subgraph "Native Executables"
        RescriptExe["rescript.exe<br/>Rust binary"]
        LegacyExe["rescript-legacy.exe<br/>OCaml binary"]
        ToolsExe["rescript-tools.exe<br/>OCaml binary"]
        BscExe["bsc.exe<br/>OCaml compiler"]
        NinjaExe["ninja.exe<br/>Build tool"]
        EditorExe["rescript-editor-analysis.exe<br/>LSP server"]
        HelperExe["bsb_helper.exe<br/>Build utilities"]
    end
    
    User --> RescriptCLI
    User --> LegacyCLI
    User --> ToolsCLI
    User --> BscCLI
    User --> TracingCLI
    
    RescriptCLI --> PlatformBins
    LegacyCLI --> PlatformBins
    ToolsCLI --> PlatformBins
    BscCLI --> PlatformBins
    TracingCLI --> PlatformBins
    
    PlatformBins --> RescriptExe
    PlatformBins --> LegacyExe
    PlatformBins --> ToolsExe
    PlatformBins --> BscExe
    PlatformBins --> NinjaExe
    PlatformBins --> EditorExe
    PlatformBins --> HelperExe
```

The Node.js wrapper scripts in the `cli/` directory resolve platform-specific binaries from optional dependencies and spawn them with the appropriate arguments. Platform-specific packages contain only the native executables for their target OS and architecture, reducing download size.

Sources: [package.json:44-50](), [package.json:83-89](), [packages/@rescript/linux-x64/package.json:32-40]()

---

## Main CLI Commands

### `rescript` Command

The default CLI command using the Rewatch build system (since v12.0.0). This Rust-based implementation provides file watching, parallel compilation, and improved build performance.

#### Subcommands

**`rescript build`**

Compiles the project according to `rescript.json` configuration.

Flags:
- `-w`, `--watch` - Watch mode with automatic recompilation on file changes
- `--warn-error <list>` - Treat specified warnings as errors (e.g., `+A-3-44`)
- `--create-sourcedirs` - Generate `.sourcedirs.json` for editor tooling (deprecated, now enabled by default)
- `--dev` - Compile dev-dependencies in addition to main dependencies

Sources: [CHANGELOG.md:206-207](), [CHANGELOG.md:49](), [CHANGELOG.md:176-177](), [CHANGELOG.md:456]()

**`rescript clean`**

Removes compilation artifacts from the project.

Flags:
- `--dev` - Also clean dev-dependencies

Behavior: Cleans individual project artifacts when run in a project directory. Logs multiple `in-source` extensions if present.

Sources: [CHANGELOG.md:357-359](), [CHANGELOG.md:456]()

**`rescript format`**

Formats ReScript source files using the Rust-based formatter implementation.

Flags:
- `--check` - Check formatting without modifying files (exits non-zero if formatting needed)
- `--stdin` - Read input from stdin instead of files
- `--dev` - Format dev-dependencies (similar to `clean --dev`)

Default behavior: Formats all non-dev files in the current project (as specified in `rescript.json`). The `--all` flag was removed in v12.0.0-beta.6.

Sources: [CHANGELOG.md:344-359](), [CHANGELOG.md:446-447]()

**`rescript compiler-args`**

Previously available as `--compiler-args` flag, this subcommand passes arguments directly to the underlying `bsc` compiler. Useful for advanced compilation scenarios not exposed through standard flags.

Sources: [CHANGELOG.md:503]()

Sources: [CHANGELOG.md:500-502](), [CHANGELOG.md:478]()

### `rescript-legacy` Command

Provides access to the older Ninja-based build system. Originally accessible via `rescript legacy` subcommand, it was moved to a separate binary in v12.0.0-beta.14.

The legacy system generates `build.ninja` files and uses the Ninja build tool for orchestration. While deprecated, it remains available for compatibility and projects requiring specific Ninja features.

Flags mirror the main `rescript` command where applicable, though implementation details differ due to the underlying Ninja architecture.

Sources: [CHANGELOG.md:174](), [CHANGELOG.md:500-502](), [package.json:48]()

### `rescript-tools` Command

Provides access to static analysis tools and utilities.

**`rescript-tools reanalyze`**

Runs the Reanalyze static analysis tool with various analysis modes:

Analysis Modes:
- Dead Code Elimination (DCE) - Identifies unused code
- Exception Analysis - Tracks uncaught exceptions
- Termination Analysis - Detects potential infinite loops

Flags:
- `-json` - Output results in JSON format
- `-reactive` - Enable reactive incremental analysis
- `-runs <n>` - Number of analysis iterations
- `-churn` - Show analysis churn metrics
- `-mermaid` - Generate Mermaid pipeline diagrams

The tool supports a long-lived server mode (`reanalyze-server`) for improved performance with transparent delegation when using `-json` flag.

Sources: [CHANGELOG.md:36-37](), [CHANGELOG.md:186]()

**`rescript-tools doc`**

Extracts documentation from ReScript source files. Does not include shadowed bindings in output.

Sources: [CHANGELOG.md:577]()

**Experimental: Markdown Code Block Processing**

- Extract ReScript code blocks from markdown files or docstrings
- Format ReScript code blocks in markdown

Sources: [CHANGELOG.md:450-451](), [CHANGELOG.md:485-486]()

Sources: [package.json:49](), [CHANGELOG.md:36-37]()

### `bsc` Command

Direct access to the ReScript compiler binary. Accepts low-level compiler flags not exposed through higher-level CLI commands.

Key flags:
- `-bs-jsx-preserve` - Enable JSX preservation mode (requires `"jsx": { "version": 4 }`)
- `-runtime-path <path>` - Specify location of `@rescript/runtime`
- `-editor-mode` - Enable optimizations for editor tooling
- `-bs-g` - Generate debug information

The `bsc` command is typically invoked by build systems rather than directly by developers, but remains available for advanced use cases and debugging.

Sources: [CHANGELOG.md:624](), [CHANGELOG.md:256-257](), [CHANGELOG.md:607](), [package.json:45]()

### `bstracing` Command

Build tracing utility for performance analysis and debugging compilation issues. Location was fixed in recent versions to ensure proper CLI accessibility.

Sources: [CHANGELOG.md:629](), [package.json:46]()

---

## Command Execution Flow

```mermaid
graph LR
    subgraph "User Commands"
        BuildCmd["rescript build"]
        WatchCmd["rescript build -w"]
        CleanCmd["rescript clean"]
        FormatCmd["rescript format"]
        LegacyCmd["rescript-legacy build"]
        ToolsCmd["rescript-tools reanalyze"]
    end
    
    subgraph "Node.js Wrapper Layer"
        RescriptJS["cli/rescript.js"]
        LegacyJS["cli/rescript-legacy.js"]
        ToolsJS["cli/rescript-tools.js"]
    end
    
    subgraph "Native Binary Resolution"
        PlatformDetect["Detect OS/Arch"]
        BinResolve["Resolve from<br/>@rescript/platform-arch"]
    end
    
    subgraph "Native Executables"
        RewatchExe["rescript.exe<br/>Rewatch (Rust)"]
        LegacyExe["rescript-legacy.exe<br/>Ninja orchestrator"]
        ToolsExe["rescript-tools.exe<br/>Analysis tools"]
        BscExe["bsc.exe<br/>Compiler"]
    end
    
    subgraph "Build Systems"
        Rewatch["Rewatch Build System<br/>File watching<br/>Parallel compilation"]
        Ninja["Ninja Build System<br/>build.ninja generation"]
    end
    
    subgraph "Output"
        Artifacts["Compiled JS<br/>.cmi files<br/>.sourcedirs.json"]
    end
    
    BuildCmd --> RescriptJS
    WatchCmd --> RescriptJS
    CleanCmd --> RescriptJS
    FormatCmd --> RescriptJS
    LegacyCmd --> LegacyJS
    ToolsCmd --> ToolsJS
    
    RescriptJS --> PlatformDetect
    LegacyJS --> PlatformDetect
    ToolsJS --> PlatformDetect
    
    PlatformDetect --> BinResolve
    
    BinResolve --> RewatchExe
    BinResolve --> LegacyExe
    BinResolve --> ToolsExe
    
    RewatchExe --> Rewatch
    LegacyExe --> Ninja
    
    Rewatch --> BscExe
    Ninja --> BscExe
    
    BscExe --> Artifacts
    ToolsExe --> Artifacts
```

Sources: [package.json:44-50](), [CHANGELOG.md:500-502](), [CHANGELOG.md:174]()

---

## Flag Processing and Compilation Pipeline

```mermaid
graph TD
    subgraph "CLI Argument Parsing"
        Args["Command Line Args"]
        ParseCmd["Parse Command<br/>build/clean/format"]
        ParseFlags["Parse Flags<br/>--watch, --dev, etc."]
    end
    
    subgraph "Configuration Loading"
        LoadConfig["Load rescript.json"]
        MergeConfig["Merge CLI flags<br/>with config"]
        ValidateConfig["Validate configuration<br/>warn on unknown fields"]
    end
    
    subgraph "Build Orchestration"
        DepGraph["Build Dependency Graph"]
        FileWatch["Setup File Watcher<br/>(if --watch)"]
        DevDeps["Include dev-dependencies<br/>(if --dev)"]
        ParallelComp["Schedule Parallel<br/>Compilation"]
    end
    
    subgraph "Compiler Invocation"
        GenCompilerArgs["Generate bsc arguments<br/>-runtime-path, jsx, warnings"]
        InvokeBsc["Invoke bsc.exe<br/>for each module"]
        CollectArtifacts["Collect .cmi, .js outputs"]
    end
    
    subgraph "Post-Build"
        GenSourceDirs["Generate .sourcedirs.json"]
        RunPostBuild["Run js-post-build hooks"]
        LogErrors["Log to stderr<br/>compilation errors"]
    end
    
    Args --> ParseCmd
    Args --> ParseFlags
    ParseCmd --> LoadConfig
    ParseFlags --> LoadConfig
    
    LoadConfig --> MergeConfig
    MergeConfig --> ValidateConfig
    
    ValidateConfig --> DepGraph
    ValidateConfig --> FileWatch
    ValidateConfig --> DevDeps
    
    DepGraph --> ParallelComp
    DevDeps --> ParallelComp
    
    ParallelComp --> GenCompilerArgs
    GenCompilerArgs --> InvokeBsc
    InvokeBsc --> CollectArtifacts
    
    CollectArtifacts --> GenSourceDirs
    CollectArtifacts --> RunPostBuild
    InvokeBsc --> LogErrors
    
    FileWatch -.->|"on change"| DepGraph
```

Sources: [CHANGELOG.md:79](), [CHANGELOG.md:206-207](), [CHANGELOG.md:38](), [CHANGELOG.md:43-44]()

---

## Flag Reference Tables

### Build Command Flags

| Flag | Type | Default | Description | Version Added |
|------|------|---------|-------------|---------------|
| `-w`, `--watch` | boolean | false | Enable watch mode for automatic recompilation | v12.0.0 |
| `--warn-error` | string | - | Treat warnings as errors (e.g., `+A-3-44`) | v12.0.0-beta.13 |
| `--create-sourcedirs` | boolean | true | Generate `.sourcedirs.json` (deprecated flag, always enabled) | v12.1.0 |
| `--dev` | boolean | true (local) | Compile dev-dependencies (always true for local packages since beta.14) | v12.0.0-beta.14 |

Sources: [CHANGELOG.md:206-207](), [CHANGELOG.md:49](), [CHANGELOG.md:176-177]()

### Format Command Flags

| Flag | Type | Default | Description | Version Changed |
|------|------|---------|-------------|-----------------|
| `--check` | boolean | false | Verify formatting without modifying files | v12.0.0-beta.2 |
| `--stdin` | boolean | false | Read from stdin instead of files | v12.0.0-beta.2 |
| `--dev` | boolean | false | Format dev-dependencies | v12.0.0-beta.6 |

Note: `--all` flag was removed in v12.0.0-beta.6; all non-dev files are now formatted by default.

Sources: [CHANGELOG.md:344-359](), [CHANGELOG.md:446-447]()

### Clean Command Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--dev` | boolean | false | Clean dev-dependencies in addition to main dependencies |

Sources: [CHANGELOG.md:456]()

### Reanalyze Flags

| Flag | Type | Description |
|------|------|-------------|
| `-json` | boolean | Output analysis results in JSON format |
| `-reactive` | boolean | Enable reactive incremental analysis |
| `-runs` | integer | Number of analysis iterations for convergence |
| `-churn` | boolean | Show analysis churn metrics |
| `-mermaid` | boolean | Generate Mermaid pipeline visualization diagrams |

Sources: [CHANGELOG.md:36-37]()

---

## Watch Mode Behavior

When using `rescript build -w` or `rescript build --watch`, the Rewatch build system:

1. Performs initial full build
2. Sets up file system watcher using the `notify` Rust crate
3. Monitors source directories specified in `rescript.json`
4. On file change:
   - Identifies affected modules via dependency graph
   - Recompiles only changed modules and their dependents
   - Uses incremental compilation to minimize rebuild time
5. Handles signals properly for clean shutdown (via `ctrlc` signal handling)

Watch mode outputs build progress in three phases (reduced from seven in earlier versions for cleaner logging). Non-TTY environments receive plain output without progress indicators.

Sources: [CHANGELOG.md:135-137](), [CHANGELOG.md:277-278](), [rewatch/Cargo.toml:11](), [rewatch/Cargo.toml:21]()

---

## Error and Warning Output

### Error Reporting

Both Rewatch and legacy build systems output errors and warnings to `stderr` to allow proper separation from build artifacts and other stdout content. This enables better integration with CI/CD pipelines and build tools.

Sources: [CHANGELOG.md:43-44]()

### Warning Configuration

The `--warn-error` flag accepts OCaml-style warning specifications:

Format: `<action><warning-numbers>`

Actions:
- `+` - Enable warnings as errors
- `-` - Disable warnings as errors
- `@` - Enable warnings

Examples:
- `--warn-error +A` - All warnings become errors
- `--warn-error +A-3-44` - All warnings except 3 and 44 become errors
- `--warn-error +3+44` - Only warnings 3 and 44 become errors

Sources: [CHANGELOG.md:206-207]()

---

## Configuration Field Deprecation

Recent versions deprecated several `rescript.json` fields in favor of more consistent naming:

| Deprecated | Current | Since |
|------------|---------|-------|
| `bs-dependencies` | `dependencies` | v12.0.0-beta.3 |
| `bs-dev-dependencies` | `dev-dependencies` | v12.0.0-beta.3 |
| `bsc-flags` | `compiler-flags` | v12.0.0-beta.3 |

The CLI shows deprecation warnings for local dependencies only to avoid noise from external packages.

Sources: [CHANGELOG.md:425-426](), [CHANGELOG.md:398-399]()

---

## Exit Codes and Signal Handling

The Node.js wrapper scripts pass through exit codes from the native executables, enabling proper CI/CD integration. Watch mode handles `SIGINT` and `SIGTERM` signals for clean shutdown, releasing file locks and flushing buffers.

The CLI refactored signal handling using spawn for improved reliability in v12.0.0-beta.10.

Sources: [CHANGELOG.md:509](), [CHANGELOG.md:277-278]()

---

## Compatibility Notes

### Node.js Version Requirement

All CLI commands require Node.js >=20.11.0. The CLI checks the minimum required Node version and exits with an error message if unsupported.

Sources: [CHANGELOG.md:399](), [package.json:41-43]()

### Platform Support

The CLI automatically detects the operating system and architecture, loading the appropriate platform-specific binary from optional dependencies:

- `@rescript/linux-x64`
- `@rescript/linux-arm64`
- `@rescript/darwin-x64`
- `@rescript/darwin-arm64`
- `@rescript/win32-x64`

If the platform-specific package is not found, the CLI shows an improved error message suggesting installation or platform mismatch.

Sources: [package.json:83-89](), [CHANGELOG.md:426-427]()

### Package Name Validation

The CLI warns if the `name` field in `package.json` does not match the `name` field in `rescript.json`, as mismatches can cause module resolution issues.

Sources: [CHANGELOG.md:490-491]()

---

## Performance Considerations

### Parallel Compilation

The Rewatch build system uses the `rayon` Rust crate for parallel compilation across CPU cores. The number of parallel jobs is determined by `num_cpus` detection.

Sources: [rewatch/Cargo.toml:22](), [rewatch/Cargo.toml:23]()

### Incremental Analysis

Reanalyze supports reactive incremental analysis modes (`-reactive`, `-runs`) that avoid full reanalysis on every change, significantly improving performance in large codebases.

Sources: [CHANGELOG.md:36-37]()

### File Watching Efficiency

The `notify` crate used for file watching provides efficient OS-specific implementations (inotify on Linux, FSEvents on macOS, ReadDirectoryChangesW on Windows).

Sources: [rewatch/Cargo.toml:21]()

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



The ReScript Standard Library provides essential functionality for ReScript programming, including core data types, common data structures, algorithms, and JavaScript bindings. It serves as the foundation for ReScript applications, offering a consistent, type-safe interface while enabling seamless JavaScript interoperability.

This page provides an overview of the Standard Library architecture and its main components. For more detailed information about specific parts, see [Core Modules](#3.1), [Belt Data Structures](#3.2), and [JavaScript Bindings](#3.3).

## Organization and Structure

The ReScript Standard Library is distributed as part of the main `rescript` package and can also be used separately via the `@rescript/std` package. It's organized into three main components:

```mermaid
graph TD
    subgraph "ReScript Standard Library (@rescript/std)"
        StdLib["Standard Library"]
        StdLib --> Core["Core (Stdlib_*)"]
        StdLib --> Belt["Belt"]
        StdLib --> Js["JavaScript Bindings"]
    end
    
    Core --> CoreTypes["Fundamental Types\nString, Int, Float, Array, etc."]
    Core --> CoreFunctions["Core Functions\nIteration, Conversion, etc."]
    
    Belt --> DataStructures["Data Structures\nMap, Set, HashMap, etc."]
    Belt --> Algorithms["Algorithms\nSorting, Searching, etc."]
    
    Js --> DOM["DOM API"]
    Js --> NodeJS["Node.js API"]
    Js --> BrowserAPI["Browser API"]
    
    ReScriptCode["ReScript Code"] --> StdLib
    StdLib --> JavaScript["JavaScript Output"]
```

Sources:
- [packages/std/package.json:1-40]()
- [package.json:58-83]()

## Core Modules (Stdlib_*)

The Core modules provide essential types and functions for common programming tasks. These modules are prefixed with `Stdlib_` and represent the modern approach to standard library functionality in ReScript.

```mermaid
graph TD
    subgraph "Core Modules"
        Stdlib["Stdlib\nMain entry module"]
        Stdlib --> PrimitiveTypes["Primitive Types"]
        Stdlib --> DataTypes["Data Types"]
        Stdlib --> Utilities["Utilities"]
        Stdlib --> JSInterop["JS Interoperation"]
    end
    
    PrimitiveTypes --> Stdlib_Int["Stdlib_Int"]
    PrimitiveTypes --> Stdlib_Float["Stdlib_Float"]
    PrimitiveTypes --> Stdlib_BigInt["Stdlib_BigInt"]
    PrimitiveTypes --> Stdlib_String["Stdlib_String"]
    PrimitiveTypes --> Stdlib_Bool["Stdlib_Bool"]
    
    DataTypes --> Stdlib_Array["Stdlib_Array"]
    DataTypes --> Stdlib_List["Stdlib_List"]
    DataTypes --> Stdlib_Dict["Stdlib_Dict"]
    DataTypes --> Stdlib_Map["Stdlib_Map"]
    DataTypes --> Stdlib_Set["Stdlib_Set"]
    DataTypes --> Stdlib_Option["Stdlib_Option"]
    DataTypes --> Stdlib_Result["Stdlib_Result"]
    
    Utilities --> Stdlib_Math["Stdlib_Math"]
    Utilities --> Stdlib_Date["Stdlib_Date"]
    Utilities --> Stdlib_JSON["Stdlib_JSON"]
    Utilities --> Stdlib_RegExp["Stdlib_RegExp"]
    Utilities --> Stdlib_Promise["Stdlib_Promise"]
    
    JSInterop --> Stdlib_Global["Stdlib_Global"]
    JSInterop --> Stdlib_Nullable["Stdlib_Nullable"]
    JSInterop --> Stdlib_Null["Stdlib_Null"]
    JSInterop --> Stdlib_Type["Stdlib_Type"]
```

Sources:
- [CHANGELOG.md:203-217]()
- [CHANGELOG.md:537-538]()
- [CHANGELOG.md:156-157]()

The Core modules provide a modern, JavaScript-aligned API that's designed to be intuitive for developers coming from both functional programming and JavaScript backgrounds.

## Belt Data Structures

Belt is a comprehensive set of data structures and utility functions that predates the newer Stdlib modules. It provides immutable data structures, mutable alternatives, and specialized containers optimized for different use cases.

```mermaid
graph TD
    subgraph "Belt Library"
        Belt["Belt\nMain entry module"]
        Belt --> Collections["Collections"]
        Belt --> Utilities["Utilities"]
        Belt --> Specialized["Specialized Collections"]
    end
    
    Collections --> Belt_Array["Belt_Array"]
    Collections --> Belt_List["Belt_List"]
    Collections --> Belt_Map["Belt_Map"]
    Collections --> Belt_Set["Belt_Set"]
    Collections --> Belt_MutableMap["Belt_MutableMap"]
    Collections --> Belt_MutableSet["Belt_MutableSet"]
    Collections --> Belt_MutableQueue["Belt_MutableQueue"]
    Collections --> Belt_MutableStack["Belt_MutableStack"]
    
    Utilities --> Belt_Option["Belt_Option"]
    Utilities --> Belt_Result["Belt_Result"]
    Utilities --> Belt_Int["Belt_Int"]
    Utilities --> Belt_Float["Belt_Float"]
    Utilities --> Belt_Range["Belt_Range"]
    
    Specialized --> Belt_MapString["Belt_MapString"]
    Specialized --> Belt_MapInt["Belt_MapInt"]
    Specialized --> Belt_SetString["Belt_SetString"]
    Specialized --> Belt_SetInt["Belt_SetInt"]
    Specialized --> Belt_HashMap["Belt_HashMap"]
    Specialized --> Belt_HashSet["Belt_HashSet"]
    Specialized --> Belt_HashMapString["Belt_HashMapString"]
    Specialized --> Belt_HashSetString["Belt_HashSetString"]
```

Sources:
- [CHANGELOG.md:178-191]()
- [CHANGELOG.md:52]()

## JavaScript Bindings

ReScript provides comprehensive bindings to JavaScript APIs through its Js module namespace. These modules facilitate seamless interoperation with JavaScript libraries and browser/Node.js APIs.

```mermaid
flowchart LR
    subgraph "JavaScript Bindings"
        Js["Js\nMain entry module"]
        Js --> CoreBindings["Core Bindings"]
        Js --> APIBindings["API Bindings"]
        Js --> TypeConversions["Type Conversions"]
    end
    
    CoreBindings --> Js_Dict["Js_Dict"]
    CoreBindings --> Js_Array["Js_Array/Js_Array2"]
    CoreBindings --> Js_String["Js_String/Js_String2"]
    CoreBindings --> Js_Math["Js_Math"]
    CoreBindings --> Js_Date["Js_Date"]
    CoreBindings --> Js_Promise["Js_Promise/Js_Promise2"]
    CoreBindings --> Js_Global["Js_Global"]
    
    APIBindings --> DOM["DOM"]
    APIBindings --> Js_TypedArray["Js_TypedArray"]
    APIBindings --> Js_Json["Js_Json"]
    APIBindings --> Js_Re["Js_Re"]
    
    TypeConversions --> Js_Null["Js_Null"]
    TypeConversions --> Js_Undefined["Js_Undefined"]
    TypeConversions --> Js_Nullable["Js_Null_Undefined"]
    TypeConversions --> Js_Option["Js_Option"]
```

Sources:
- [CHANGELOG.md:65]()
- [CHANGELOG.md:311-312]()
- [CHANGELOG.md:221-225]()

## Transition to Stdlib

ReScript is in the process of transitioning from the older Belt and Js modules to the newer Stdlib modules. This transition is aimed at providing a more consistent and JavaScript-aligned API.

The following table shows some key module correspondences:

| Legacy Module | Modern Equivalent | Description |
|---------------|-------------------|-------------|
| `Belt.Array` | `Stdlib.Array` | Array operations |
| `Belt.List` | `Stdlib.List` | List operations |
| `Belt.Map` | `Stdlib.Map` | Immutable maps |
| `Belt.Set` | `Stdlib.Set` | Immutable sets |
| `Belt.Option` | `Stdlib.Option` | Option utilities |
| `Belt.Result` | `Stdlib.Result` | Result utilities |
| `Js.Dict` | `Stdlib.Dict` | JavaScript object as dictionary |
| `Js.Json` | `Stdlib.JSON` | JSON handling |
| `Js.Promise` | `Stdlib.Promise` | Promise handling |
| `Js.Date` | `Stdlib.Date` | Date operations |
| `Js.String` | `Stdlib.String` | String operations |
| `Js.Math` | `Stdlib.Math` | Mathematical operations |

Sources:
- [CHANGELOG.md:537-538]()
- [CHANGELOG.md:203-217]()
- [CHANGELOG.md:323-324]()

## Importing and Using the Standard Library

All standard library modules are automatically available in your ReScript code without explicit imports. The compiler resolves references to these modules at compile time.

You can use the modules in the following ways:

```rescript
// Using Core modules
let array = Stdlib.Array.make(5, 0)
let sum = Stdlib.Int.addMany([1, 2, 3])

// Using Belt modules
let map = Belt.Map.String.fromArray([("key", "value")])
let filtered = Belt.Array.keep([1, 2, 3, 4], x => x > 2)

// Using JavaScript bindings
let date = Js.Date.make()
let json = Js.Json.parseExn(`{"key": "value"}`)
```

## Integration with JavaScript Ecosystem

The Standard Library is designed to integrate seamlessly with the JavaScript ecosystem. It compiles to clean, readable JavaScript code while maintaining type safety.

```mermaid
flowchart TD
    subgraph "ReScript System"
        ReScript["ReScript Source"]
        StdLib["Standard Library (@rescript/std)"]
        Compiler["ReScript Compiler"]
    end
    
    ReScript --> |"Uses"| StdLib
    ReScript --> |"Compiled by"| Compiler
    StdLib --> |"Compiled by"| Compiler
    
    Compiler --> JavaScript["JavaScript Output"]
    
    subgraph "JavaScript Ecosystem"
        JavaScript --> |"Runs in"| Browsers["Web Browsers"]
        JavaScript --> |"Runs in"| Node["Node.js"]
        JavaScript --> |"Runs in"| Deno["Deno"]
        JavaScript --> |"Runs in"| Other["Other JS Runtimes"]
    end
```

Sources:
- [package.json:1-107]()
- [packages/std/package.json:1-40]()
- [CHANGELOG.md:537-538]()

## Recent Developments and Unified Operations

Recent versions of ReScript have introduced unified operators for arithmetic, comparison, and bitwise operations. These operators work consistently across different numeric types (int, float, bigint).

| Operation | Operator | Applicable Types |
|-----------|----------|------------------|
| Addition | `+` | int, float, bigint |
| Subtraction | `-` | int, float, bigint |
| Multiplication | `*` | int, float, bigint |
| Division | `/` | int, float, bigint |
| Remainder | `%` | int, float, bigint |
| Exponentiation | `**` | int, float, bigint |
| Bitwise AND | `&` | int, bigint |
| Bitwise OR | `|` | int, bigint |
| Bitwise XOR | `^` | int, bigint |
| Bitwise Shift Left | `<<` | int, bigint |
| Bitwise Shift Right | `>>` | int, bigint |
| Bitwise Zero-fill Shift Right | `>>>` | int, bigint |

Sources:
- [CHANGELOG.md:501-503]()
- [CHANGELOG.md:270-272]()
- [CHANGELOG.md:355-357]()

## Runtime Environment

The Standard Library is designed to work in all JavaScript runtime environments, including browsers, Node.js, and other JavaScript runtimes. It uses native JavaScript features where available and provides polyfills when necessary.

For specialized environments, the library provides dedicated modules:

- Browser-specific functionality: DOM, DOM_storage, JsxDOM
- Node.js-specific functionality: Node.js API bindings
- Cross-environment utilities: Core and Belt modules

Sources:
- [packages/artifacts.txt:79-112]()
- [packages/artifacts.txt:633-643]()
- [packages/artifacts.txt:800-811]()

---

# Page: Core Modules and Data Structures

# Core Modules and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This document describes the core standard library modules provided by ReScript, including fundamental data structures like `Array`, `String`, `Dict`, `Option`, `Result`, `List`, and collection types like `Set`, `Map`, `WeakSet`, and `WeakMap`. These modules form the foundation of ReScript's standard library and provide type-safe wrappers around JavaScript primitives and built-in objects.

For information about JavaScript interop bindings (Console, DataView, RegExp), see [JavaScript Bindings](#2.4.2). For Belt data structures (functional data structures), see [Belt Data Structures](#2.4.3). For general standard library architecture, see [Standard Library](#2.4).

## Standard Library Module Organization

The ReScript standard library is distributed through the `@rescript/runtime` package. The core modules are organized into two output formats:

| Module Type | Purpose | Example Modules |
|-------------|---------|-----------------|
| Core Data Structures | Fundamental types and operations | `Array`, `String`, `Dict`, `Option`, `Result`, `List` |
| Collection Types | ES6+ collection wrappers | `Set`, `Map`, `WeakSet`, `WeakMap` |
| Type Helpers | Type manipulation utilities | `Null`, `Nullable`, `TypedArray` |
| Specialized Modules | Domain-specific functionality | `Iterator`, `BigInt`, `Bool`, `Float`, `Int` |

```mermaid
graph TB
    subgraph Runtime["@rescript/runtime Package"]
        StdlibCore["Stdlib Core Modules"]
        StdlibCollections["Collection Types"]
        StdlibHelpers["Type Helpers"]
        StdlibSpecial["Specialized Modules"]
    end
    
    subgraph CoreModules["Core Data Structures"]
        Array["Stdlib.Array"]
        String["Stdlib.String"]
        Dict["Stdlib.Dict"]
        Option["Stdlib.Option"]
        Result["Stdlib.Result"]
        List["Stdlib.List"]
    end
    
    subgraph Collections["Collection Types"]
        Set["Stdlib.Set"]
        Map["Stdlib.Map"]
        WeakSet["Stdlib.WeakSet"]
        WeakMap["Stdlib.WeakMap"]
    end
    
    subgraph TypeHelpers["Type Helpers"]
        Null["Stdlib.Null"]
        Nullable["Stdlib.Nullable"]
        TypedArray["Stdlib.TypedArray"]
    end
    
    subgraph Specialized["Specialized"]
        Iterator["Stdlib.Iterator"]
        BigInt["Stdlib.BigInt"]
        Bool["Stdlib.Bool"]
        Float["Stdlib.Float"]
        Int["Stdlib.Int"]
    end
    
    StdlibCore --> CoreModules
    StdlibCollections --> Collections
    StdlibHelpers --> TypeHelpers
    StdlibSpecial --> Specialized
    
    CoreModules --> JSOutput["JavaScript Output<br/>ES6 or CommonJS"]
    Collections --> JSOutput
    TypeHelpers --> JSOutput
    Specialized --> JSOutput
```

**Module Organization Diagram**

Sources: [package.json:81](), [CHANGELOG.md:285-286]()

## Array Module

The `Array` module provides operations for working with JavaScript arrays in a type-safe manner. All operations maintain immutability where appropriate and provide both safe and unsafe variants.

### Key Array Functions

| Category | Functions | Added/Changed |
|----------|-----------|---------------|
| Element Access | `get`, `getOrThrow`, `set`, `setOrThrow` | `getOrThrow`, `setOrThrow` added in v12.0.0-alpha.15 |
| Search | `findLast`, `findLastWithIndex`, `findLastIndex`, `findLastIndexWithIndex`, `findLastIndexOpt` | Added in v12.0.0-alpha.14 |
| Transformation | `filterMapWithIndex` | Added in v12.0.0-beta.11 |
| Predicates | `isEmpty` | Added in v12.0.0-beta.6 |

### Array Operation Pattern

```mermaid
graph LR
    Input["Array Input<br/>array&lt;'a&gt;"]
    
    subgraph Operations["Array Operations"]
        Safe["Safe Functions<br/>get, find, etc.<br/>Returns option&lt;'a&gt;"]
        Unsafe["OrThrow Functions<br/>getOrThrow, etc.<br/>Throws on error"]
        Transform["Transformations<br/>map, filter, etc.<br/>Returns array&lt;'b&gt;"]
    end
    
    SafeOutput["option&lt;'a&gt;"]
    UnsafeOutput["'a or throws"]
    TransformOutput["array&lt;'b&gt;"]
    
    Input --> Safe
    Input --> Unsafe
    Input --> Transform
    
    Safe --> SafeOutput
    Unsafe --> UnsafeOutput
    Transform --> TransformOutput
```

**Array Operation Pattern Diagram**

Sources: [CHANGELOG.md:238-239](), [CHANGELOG.md:348](), [CHANGELOG.md:526-532](), [CHANGELOG.md:570]()

## String Module

The `String` module provides string manipulation functions with careful attention to Unicode handling and JavaScript string semantics.

### String Module Changes

| Function | Behavior | Version |
|----------|----------|---------|
| `charCodeAt` | Returns `option<int>` instead of throwing | v12.0.0-beta.11 |
| `charCodeAtUnsafe` | Unsafe variant that may throw | v12.0.0-beta.11 |
| `capitalize` | Capitalizes first character | v12.0.0-beta.6 |
| `isEmpty` | Checks if string is empty | v12.0.0-beta.6 |
| `getSymbol`, `getSymbolUnsafe`, `setSymbol` | Removed from standard library | v12.0.0-alpha.15 |

Sources: [CHANGELOG.md:233-234](), [CHANGELOG.md:348](), [CHANGELOG.md:486](), [CHANGELOG.md:504]()

## Dict Module

The `Dict` module provides type-safe operations for working with JavaScript objects as dictionaries (key-value maps).

### Dict Operations

| Function | Purpose | Version Added |
|----------|---------|---------------|
| `size` | Returns number of keys | v12.0.0-beta.6 |
| `isEmpty` | Checks if dictionary has no keys | v12.0.0-beta.6 |

Sources: [CHANGELOG.md:348]()

## Option and Result Types

The `Option` and `Result` types are fundamental to ReScript's error handling and null safety strategy.

### Naming Convention Change: Exn → OrThrow

Starting in v12.0.0-alpha.14, functions ending with `Exn` were renamed to end with `OrThrow` to better reflect their behavior:

```mermaid
graph LR
    subgraph OldNaming["Old Naming (Deprecated)"]
        OptionGetExn["Option.getExn"]
        ResultGetExn["Result.getExn"]
        ListGetExn["List.getExn"]
        NullGetExn["Null.getExn"]
        NullableGetExn["Nullable.getExn"]
    end
    
    subgraph NewNaming["New Naming (v12.0.0+)"]
        OptionGetOrThrow["Option.getOrThrow"]
        ResultGetOrThrow["Result.getOrThrow"]
        ListGetOrThrow["List.getOrThrow"]
        NullGetOrThrow["Null.getOrThrow"]
        NullableGetOrThrow["Nullable.getOrThrow"]
    end
    
    OptionGetExn -.->|"Deprecated"| OptionGetOrThrow
    ResultGetExn -.->|"Deprecated"| ResultGetOrThrow
    ListGetExn -.->|"Deprecated"| ListGetOrThrow
    NullGetExn -.->|"Deprecated"| NullGetOrThrow
    NullableGetExn -.->|"Deprecated"| NullableGetOrThrow
```

**Exn to OrThrow Migration Diagram**

Sources: [CHANGELOG.md:551-565](), [CHANGELOG.md:550-565]()

### Option Module

The `Option` module provides operations for working with optional values (`option<'a>`), which represent values that may or may not be present.

| Function | Purpose |
|----------|---------|
| `getOrThrow` (formerly `getExn`) | Extracts value or throws error |

Sources: [CHANGELOG.md:558]()

### Result Module

The `Result` module provides operations for working with `result<'ok, 'error>` types, representing computations that may succeed or fail.

| Function | Purpose | Version |
|----------|---------|---------|
| `getOrThrow` | Extracts Ok value or throws JS error | Changed in v12.0.0-beta.3 |
| `equal` | Compares results with error comparison function | v12.0.0-beta.14 |
| `compare` | Compares results with error comparison function | v12.0.0-beta.14 |
| `mapOkAsync` | Maps Ok value asynchronously | v12.0.0-beta.12 |
| `mapErrorAsync` | Maps Error value asynchronously | v12.0.0-beta.12 |
| `flatMapOkAsync` | Flat maps Ok value asynchronously | v12.0.0-beta.12 |
| `flatMapErrorAsync` | Flat maps Error value asynchronously | v12.0.0-beta.12 |

**Breaking Change in v12.0.0-beta.3**: `Result.getOrThrow` now throws a JavaScript error instead of a ReScript `Not_found` exception. An optional `message` argument can be provided to customize the error message.

Sources: [CHANGELOG.md:407-408](), [CHANGELOG.md:412](), [CHANGELOG.md:175-176](), [CHANGELOG.md:217]()

### Result Async Operations

```mermaid
graph TB
    Result["result&lt;'ok, 'error&gt;"]
    
    subgraph AsyncOps["Async Result Operations"]
        MapOkAsync["mapOkAsync<br/>('ok => promise&lt;'b&gt;)"]
        MapErrorAsync["mapErrorAsync<br/>('error => promise&lt;'e&gt;)"]
        FlatMapOkAsync["flatMapOkAsync<br/>('ok => promise&lt;result&lt;'b, 'error&gt;&gt;)"]
        FlatMapErrorAsync["flatMapErrorAsync<br/>('error => promise&lt;result&lt;'ok, 'e&gt;&gt;)"]
    end
    
    Result --> MapOkAsync
    Result --> MapErrorAsync
    Result --> FlatMapOkAsync
    Result --> FlatMapErrorAsync
    
    MapOkAsync --> ResultB["promise&lt;result&lt;'b, 'error&gt;&gt;"]
    MapErrorAsync --> ResultE["promise&lt;result&lt;'ok, 'e&gt;&gt;"]
    FlatMapOkAsync --> ResultB
    FlatMapErrorAsync --> ResultE
```

**Result Async Operations Diagram**

Sources: [CHANGELOG.md:217]()

## List Module

The `List` module provides operations for immutable linked lists.

### List Functions

| Function | Purpose |
|----------|---------|
| `getOrThrow` (formerly `getExn`) | Gets element at index or throws |
| `tailOrThrow` (formerly `tailExn`) | Gets tail of list or throws |
| `headOrThrow` (formerly `headExn`) | Gets head of list or throws |

Sources: [CHANGELOG.md:561-563]()

## Collection Types: Set, Map, WeakSet, WeakMap

ReScript v12.1.0 added support for ES6 collection types with `@unboxed` attribute support, enabling efficient JavaScript interop.

```mermaid
graph TB
    subgraph StrongCollections["Strong Reference Collections"]
        Set["Stdlib.Set<br/>ES6 Set wrapper"]
        Map["Stdlib.Map<br/>ES6 Map wrapper"]
    end
    
    subgraph WeakCollections["Weak Reference Collections"]
        WeakSet["Stdlib.WeakSet<br/>ES6 WeakSet wrapper"]
        WeakMap["Stdlib.WeakMap<br/>ES6 WeakMap wrapper"]
    end
    
    subgraph Operations["Common Operations"]
        IsEmpty["isEmpty()<br/>Check if empty"]
        Size["size()<br/>Get count"]
        Add["add/set()<br/>Insert element"]
        Has["has()<br/>Check membership"]
        Delete["delete()<br/>Remove element"]
    end
    
    Set --> IsEmpty
    Map --> IsEmpty
    Set --> Size
    Map --> Size
    Set --> Add
    Map --> Add
    Set --> Has
    Map --> Has
    WeakSet --> Has
    WeakMap --> Has
    Set --> Delete
    Map --> Delete
    WeakSet --> Delete
    WeakMap --> Delete
    
    JSSet["JavaScript Set"]
    JSMap["JavaScript Map"]
    JSWeakSet["JavaScript WeakSet"]
    JSWeakMap["JavaScript WeakMap"]
    
    Set -.->|"Compiles to"| JSSet
    Map -.->|"Compiles to"| JSMap
    WeakSet -.->|"Compiles to"| JSWeakSet
    WeakMap -.->|"Compiles to"| JSWeakMap
```

**Collection Types Module Diagram**

### Set and Map Module

| Function | Purpose | Version |
|----------|---------|---------|
| `isEmpty` | Checks if collection has no elements | v12.0.0-beta.6 |

### Unboxed Support

The `@unboxed` attribute allows these collection types to be represented directly as JavaScript values without wrapper objects, improving performance and interop:

Sources: [CHANGELOG.md:35](), [CHANGELOG.md:348]()

## Type Helper Modules

### Null and Nullable Modules

These modules provide safe handling of JavaScript `null` and `undefined` values.

| Module | Type | Functions |
|--------|------|-----------|
| `Null` | `Stdlib.null<'a>` | `getOrThrow` (formerly `getExn`) |
| `Nullable` | `Stdlib.nullable<'a>` | `getOrThrow` (formerly `getExn`) |

Sources: [CHANGELOG.md:559-560]()

### TypedArray Module

The `TypedArray` module provides bindings for JavaScript typed arrays with `@unboxed` support for `ArrayBuffer` and typed array types (added in v12.0.0-beta.9).

Sources: [CHANGELOG.md:290]()

## Specialized Numeric and Boolean Modules

### Int Module

The `Int` module provides operations on integer values.

**Breaking Change in v13.0.0-alpha.1**: `Int.fromString` now uses stricter number parsing without explicit radix argument, but supports hexadecimal, binary, and exponential notation parsing.

Sources: [CHANGELOG.md:17]()

### Float Module

The `Float` module provides operations on floating-point values.

**Breaking Change in v13.0.0-alpha.1**: `Float.fromString` uses stricter number parsing.

| Function | Purpose | Version |
|----------|---------|---------|
| `isNaN` | Uses `Number.isNaN` instead of global `isNaN` | v12.0.0-beta.11 |

Sources: [CHANGELOG.md:17](), [CHANGELOG.md:250]()

### BigInt Module

The `BigInt` module provides operations for arbitrary-precision integers.

| Function | Behavior | Version |
|----------|----------|---------|
| `fromStringOrThrow` (formerly `fromStringExn`) | Parses string or throws | v12.0.0-alpha.14 |
| `fromFloat` | Returns `option<bigint>` instead of throwing | v12.0.0-alpha.13 |
| `fromFloatOrThrow` | New function that throws on decimal values | v12.0.0-alpha.13 |

Sources: [CHANGELOG.md:553](), [CHANGELOG.md:556](), [CHANGELOG.md:614]()

### Bool Module

| Function | Behavior |
|----------|----------|
| `fromStringOrThrow` (formerly `fromStringExn`) | Parses string or throws |

Sources: [CHANGELOG.md:552]()

## Bitwise Operators

ReScript v12.0.0-alpha.13 added native bitwise operators for `int` and `bigint` types:

| Operator | Purpose | Version |
|----------|---------|---------|
| `<<`, `>>`, `>>>` | Shift operators | v12.0.0-alpha.13 |
| `&&&` (formerly `&`) | Bitwise AND | v12.0.0-alpha.13, syntax changed v12.0.0-rc.2 |
| `~~~` (formerly `~`) | Bitwise NOT | v12.0.0-alpha.13, syntax changed v12.0.0-rc.2 |
| `^^^` | Bitwise XOR | v12.0.0-rc.2 |
| `|||` | Bitwise OR | v12.0.0-rc.2 |

**Breaking Change in v12.0.0-rc.2**: Binary operators replaced with F#-style operators (`~~~`, `^^^`, `&&&`, `|||`).

Sources: [CHANGELOG.md:618-620](), [CHANGELOG.md:147]()

## Iterator Module

The `Iterator` module provides bindings to ES6 iterator protocol and `Iterator.prototype` methods.

**Breaking Change in v12.0.0-alpha.14**: `Iterator.forEach` now emits `Iterator.prototype.forEach` call.

Sources: [CHANGELOG.md:550](), [CHANGELOG.md:573]()

## Belt Compatibility

For Belt module users, `OrThrow` aliases have been added for functions ending with `Exn`:

| Belt Module | Aliases Added | Version |
|-------------|---------------|---------|
| `Belt.Array` | `getOrThrow`, `setOrThrow` | v12.0.0-alpha.15 |
| `Belt.Map` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.MutableMap` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.Set` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.MutableSet` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.List` | `getOrThrow`, `tailOrThrow`, `headOrThrow` | v12.0.0-alpha.15 |
| `Belt.MutableQueue` | `peekOrThrow`, `popOrThrow` | v12.0.0-alpha.15 |
| `Belt.Option` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.Result` | `getOrThrow` | v12.0.0-alpha.15 |

Sources: [CHANGELOG.md:526-540]()

## Runtime Package Structure

```mermaid
graph TB
    MainPackage["rescript package"]
    RuntimePackage["@rescript/runtime package"]
    
    subgraph RuntimeContents["Runtime Package Contents"]
        ES6Output["lib/es6/<br/>ES6 module output"]
        JSOutput["lib/js/<br/>CommonJS output"]
    end
    
    subgraph StdlibModules["Standard Library Modules"]
        CoreMods["Core Modules<br/>(Array, String, Dict, etc.)"]
        Collections["Collections<br/>(Set, Map, etc.)"]
        TypeHelpers["Type Helpers<br/>(Null, Nullable, etc.)"]
        Specialized["Specialized<br/>(Int, Float, BigInt, etc.)"]
    end
    
    MainPackage -->|"depends on"| RuntimePackage
    RuntimePackage --> RuntimeContents
    
    CoreMods --> ES6Output
    CoreMods --> JSOutput
    Collections --> ES6Output
    Collections --> JSOutput
    TypeHelpers --> ES6Output
    TypeHelpers --> JSOutput
    Specialized --> ES6Output
    Specialized --> JSOutput
```

**Runtime Package Structure Diagram**

The standard library is distributed via the `@rescript/runtime` package, which is a dependency of the main `rescript` package. JavaScript output is generated in both ES6 (`lib/es6/`) and CommonJS (`lib/js/`) formats.

Sources: [package.json:81](), [package.json:72-74](), [CHANGELOG.md:285-286]()

---

# Page: JavaScript Bindings

# JavaScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



## Purpose and Scope

This document covers the ReScript standard library modules that provide type-safe bindings to JavaScript's built-in objects and APIs. These bindings enable ReScript code to interface with native JavaScript functionality while maintaining type safety.

This page focuses specifically on bindings to JavaScript runtime APIs such as `Console`, `DataView`, `RegExp`, and the built-in `in` operator. For information about ReScript's own data structures (Array, String, Dict, etc.), see [Core Modules and Data Structures](#2.4.1). For documentation on how external declarations and FFI attributes work, see [External Declarations and JS Interop](#3.5).

## Architecture Overview

JavaScript bindings in ReScript are implemented as standard library modules that declare external functions with appropriate type signatures. These modules bridge the gap between ReScript's type system and JavaScript's runtime APIs.

### Binding Strategy

```mermaid
graph LR
    subgraph "ReScript Code"
        UserCode["User Application Code"]
        StdlibModule["Stdlib Module<br/>(e.g., RegExp, Console)"]
    end
    
    subgraph "Type System"
        TypeDef["Type Definitions<br/>(e.g., RegExp.t)"]
        ExtDecl["External Declarations<br/>(@val, @send, @new)"]
    end
    
    subgraph "JavaScript Runtime"
        JSGlobal["Global Objects<br/>(RegExp, console, etc.)"]
        JSConstructor["Constructors & Methods"]
    end
    
    UserCode --> StdlibModule
    StdlibModule --> TypeDef
    StdlibModule --> ExtDecl
    ExtDecl --> JSGlobal
    ExtDecl --> JSConstructor
```

**Relationship Between Bindings and JavaScript Runtime**

Sources: Based on standard library architecture patterns and [CHANGELOG.md:216](), [CHANGELOG.md:413](), [CHANGELOG.md:569]()

The bindings leverage ReScript's external declaration system to map ReScript function calls directly to JavaScript API calls. The compiler generates JavaScript code that invokes the native APIs without runtime overhead.

## Console Module

The `Console` module provides bindings to JavaScript's global `console` object, enabling logging and debugging functionality.

### Core Console Functions

The module exposes standard console methods as external functions:

| Function | JavaScript Equivalent | Description |
|----------|----------------------|-------------|
| `Console.log` | `console.log()` | Output general information |
| `Console.error` | `console.error()` | Output error messages |
| `Console.warn` | `console.warn()` | Output warning messages |
| `Console.info` | `console.info()` | Output informational messages |
| `Console.debug` | `console.debug()` | Output debug-level messages |
| `Console.trace` | `console.trace()` | Output stack trace |

### Enhanced Console Features

The `Console.dir` function received an enhancement to accept an options argument:

```mermaid
graph TB
    ConsoleDir["Console.dir"]
    Options["options argument"]
    JSDir["console.dir(obj, options)"]
    
    ConsoleDir --> Options
    ConsoleDir --> JSDir
    Options --> Depth["depth: int"]
    Options --> Colors["colors: bool"]
    Options --> ShowHidden["showHidden: bool"]
```

**Console.dir Options Structure**

This enhancement allows developers to control the formatting of console output by passing configuration options such as depth, colors, and visibility of hidden properties.

Sources: [CHANGELOG.md:571]()

## DataView Module

The `DataView` module provides bindings to JavaScript's `DataView` object, which allows low-level access to binary data in `ArrayBuffer` instances.

### DataView Operations

```mermaid
graph LR
    subgraph "DataView Module"
        DVType["DataView.t<br/>abstract type"]
        Constructor["DataView constructor"]
        Getters["Getter methods<br/>(getInt8, getUint16, etc.)"]
        Setters["Setter methods<br/>(setInt8, setUint16, etc.)"]
    end
    
    subgraph "JavaScript API"
        JSDataView["DataView"]
        JSArrayBuffer["ArrayBuffer"]
        JSMethods["Native methods"]
    end
    
    Constructor --> JSDataView
    Getters --> JSMethods
    Setters --> JSMethods
    DVType --> JSDataView
    JSDataView --> JSArrayBuffer
```

**DataView Binding Structure**

### Endianness Support

The `DataView` module includes support for the `littleEndian` parameter, which controls byte order when reading or writing multi-byte values:

| Operation Type | littleEndian Parameter | Behavior |
|---------------|------------------------|----------|
| Read operations | `true` | Interpret bytes as little-endian |
| Read operations | `false` (default) | Interpret bytes as big-endian |
| Write operations | `true` | Store bytes in little-endian order |
| Write operations | `false` (default) | Store bytes in big-endian order |

The `littleEndian` feature enables platform-specific binary data handling, which is essential for working with binary protocols or file formats that specify byte order.

Sources: [CHANGELOG.md:216]()

## RegExp Module

The `RegExp` module provides comprehensive bindings to JavaScript's regular expression functionality, including pattern matching, searching, and manipulation.

### RegExp Type and Constructor

The module defines an abstract type `RegExp.t` that represents JavaScript's `RegExp` object. Regular expressions can be created through external constructors or by using ReScript's native regex literal syntax.

### RegExp Properties

```mermaid
graph TB
    RegExpT["RegExp.t"]
    
    RegExpT --> Source["source: string<br/>Pattern text"]
    RegExpT --> Flags["flags: string<br/>Flag combination"]
    RegExpT --> Global["global: bool<br/>'g' flag"]
    RegExpT --> IgnoreCase["ignoreCase: bool<br/>'i' flag"]
    RegExpT --> Multiline["multiline: bool<br/>'m' flag"]
    RegExpT --> Sticky["sticky: bool<br/>'y' flag"]
    RegExpT --> Unicode["unicode: bool<br/>'u' flag"]
    RegExpT --> LastIndex["lastIndex: int<br/>Search start position"]
```

**RegExp Object Properties**

### Core RegExp Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `RegExp.test` | `bool` | Tests if pattern matches string |
| `RegExp.exec` | `option<RegExp.Result.t>` | Executes search, returns match details |

### RegExp Flags Support

The `flags` property was added to provide access to all flags set on a regular expression as a single string:

```mermaid
graph LR
    FlagsProperty["RegExp.flags"]
    FlagString["string"]
    Composition["Concatenation of:<br/>g, i, m, s, u, y"]
    
    FlagsProperty --> FlagString
    FlagString --> Composition
    
    Example1["Example: 'gi'<br/>global + ignoreCase"]
    Example2["Example: 'mu'<br/>multiline + unicode"]
    
    Composition -.-> Example1
    Composition -.-> Example2
```

**RegExp Flags Property Structure**

Sources: [CHANGELOG.md:569]()

### RegExp.escape Function

The `RegExp.escape` binding provides access to the proposed JavaScript `RegExp.escape` static method, which escapes special characters in strings to be used as literal patterns in regular expressions:

```mermaid
graph LR
    UserString["User Input String<br/>(may contain regex metacharacters)"]
    EscapeFunc["RegExp.escape"]
    EscapedString["Escaped String<br/>(safe for regex pattern)"]
    RegExpConstructor["RegExp constructor"]
    SafeRegExp["RegExp instance<br/>(matches literal string)"]
    
    UserString --> EscapeFunc
    EscapeFunc --> EscapedString
    EscapedString --> RegExpConstructor
    RegExpConstructor --> SafeRegExp
```

**RegExp.escape Usage Flow**

This function is particularly useful when incorporating user input into regular expression patterns, as it ensures special characters like `*`, `+`, `?`, `[`, `]`, `(`, `)`, `{`, `}`, `^`, `$`, `|`, `\`, `.` are treated as literals rather than regex metacharacters.

Sources: [CHANGELOG.md:413]()

### Autocomplete Integration

The editor support provides autocomplete from the `RegExp` stdlib module when working with regex values:

```mermaid
graph TB
    RegexLiteral["Regex Literal<br/>%re('/pattern/')"]
    RegexValue["Value of type RegExp.t"]
    EditorAnalysis["rescript-editor-analysis"]
    Autocomplete["Autocomplete Suggestions"]
    
    RegexLiteral --> RegexValue
    RegexValue --> EditorAnalysis
    EditorAnalysis --> Autocomplete
    Autocomplete --> TestMethod["RegExp.test"]
    Autocomplete --> ExecMethod["RegExp.exec"]
    Autocomplete --> FlagsProperty["RegExp.flags"]
    Autocomplete --> SourceProperty["RegExp.source"]
```

**Editor Autocomplete for RegExp Methods**

Sources: [CHANGELOG.md:589]()

## Built-in 'in' Operator Support

ReScript provides support for JavaScript's `in` operator, which tests whether a property exists in an object. This is exposed through specific binding patterns in the standard library.

### Operator Binding Mechanism

```mermaid
graph LR
    subgraph "ReScript Syntax"
        InOperator["'in' operator usage"]
        PropertyCheck["Property existence check"]
    end
    
    subgraph "JavaScript Output"
        JSInOperator["'prop' in obj"]
        JSBoolean["boolean result"]
    end
    
    InOperator --> PropertyCheck
    PropertyCheck --> JSInOperator
    JSInOperator --> JSBoolean
```

**'in' Operator Translation**

The `in` operator is particularly useful when working with JavaScript objects where property existence needs to be tested before access, such as when interfacing with untyped JavaScript libraries or working with dynamic property access patterns.

Sources: Based on standard library architecture

## Additional JavaScript Bindings

Beyond the core bindings documented above, the standard library includes several other JavaScript API bindings:

### Intl Module

The `Intl` module provides bindings to JavaScript's internationalization API, including:

- `Intl.Collator` - Language-sensitive string comparison
- `Intl.DateTimeFormat` - Language-sensitive date/time formatting
- `Intl.ListFormat` - Language-sensitive list formatting
- `Intl.NumberFormat` - Language-sensitive number formatting
- `Intl.PluralRules` - Plural-sensitive formatting
- `Intl.RelativeTimeFormat` - Relative time formatting
- `Intl.Segmenter` - Locale-sensitive text segmentation

### Intl Binding Corrections

Several `Intl` bindings were corrected to return `array<string>` instead of their main type `t` for the `supportedLocalesOf` static methods across all Intl modules.

Sources: [CHANGELOG.md:110]()

### Iterator Module

The `Iterator` module provides bindings to JavaScript's `Iterator.prototype` methods:

```mermaid
graph TB
    IteratorModule["Iterator Module<br/>Stdlib_Iterator.res"]
    
    IteratorModule --> ForEach["Iterator.forEach"]
    IteratorModule --> Map["Iterator.map"]
    IteratorModule --> Filter["Iterator.filter"]
    IteratorModule --> Reduce["Iterator.reduce"]
    IteratorModule --> Find["Iterator.find"]
    IteratorModule --> Every["Iterator.every"]
    IteratorModule --> Some["Iterator.some"]
    
    ForEach --> JSProto["Iterator.prototype.forEach"]
    Map --> JSProto
    Filter --> JSProto
```

**Iterator Prototype Bindings**

The `Iterator.forEach` binding was updated to emit `Iterator.prototype.forEach` calls directly, aligning with the JavaScript specification.

Sources: [CHANGELOG.md:550](), [CHANGELOG.md:573]()

### TypedArray Support

The standard library includes support for `ArrayBuffer` and typed arrays with `@unboxed` attribute support:

| TypedArray Type | Element Type | Bytes per Element |
|-----------------|--------------|-------------------|
| `Int8Array` | 8-bit signed integer | 1 |
| `Uint8Array` | 8-bit unsigned integer | 1 |
| `Int16Array` | 16-bit signed integer | 2 |
| `Uint16Array` | 16-bit unsigned integer | 2 |
| `Int32Array` | 32-bit signed integer | 4 |
| `Uint32Array` | 32-bit unsigned integer | 4 |
| `Float32Array` | 32-bit floating point | 4 |
| `Float64Array` | 64-bit floating point | 8 |

These bindings enable efficient manipulation of binary data and interoperability with WebGL, Canvas, and other APIs that work with typed arrays.

Sources: [CHANGELOG.md:290]()

## Binding Implementation Patterns

### External Declaration Attributes

JavaScript bindings utilize several FFI attributes to map ReScript functions to JavaScript APIs:

```mermaid
graph TB
    Attributes["External Attributes"]
    
    Attributes --> Val["@val<br/>Global values/functions"]
    Attributes --> Send["@send<br/>Method calls"]
    Attributes --> New["@new<br/>Constructor calls"]
    Attributes --> Get["@get<br/>Property getters"]
    Attributes --> Set["@set<br/>Property setters"]
    Attributes --> Scope["@scope<br/>Namespace access"]
    
    Val --> Example1["@val external log: 'a => unit = 'console.log'"]
    Send --> Example2["@send external test: (RegExp.t, string) => bool"]
    New --> Example3["@new external make: string => RegExp.t = 'RegExp'"]
```

**External Attribute Usage in Bindings**

These attributes instruct the compiler on how to generate the corresponding JavaScript code. The binding modules are typically located in the runtime package and compiled alongside user code.

### Type Safety Guarantees

The bindings maintain type safety by:

1. **Abstract Types** - Using abstract types (e.g., `RegExp.t`, `DataView.t`) to prevent direct construction or manipulation
2. **Explicit External Declarations** - All JavaScript API access goes through explicitly typed external declarations
3. **Option Types** - Using `option<'a>` for operations that may fail or return null/undefined
4. **Phantom Types** - Leveraging phantom type parameters for additional compile-time constraints

Sources: Based on external declaration patterns from [CHANGELOG.md:60](), [CHANGELOG.md:61]()

## Usage Patterns

### Importing Bindings

JavaScript binding modules are part of the standard library and can be used directly without explicit imports:

```
// Console usage
Console.log("Hello, World!")
Console.error("An error occurred")

// RegExp usage
let pattern = %re("/\d+/g")
let result = RegExp.test(pattern, "test123")

// DataView usage
let buffer = ArrayBuffer.make(8)
let view = DataView.make(buffer)
```

### Shadowing Prevention

The compiler includes safeguards against shadowing global JavaScript values. When `@val` or `@scope` bindings shadow global identifiers, the compiler rewrites them using `globalThis` to ensure correct behavior.

Sources: [CHANGELOG.md:60](), [CHANGELOG.md:61]()

## Runtime Location

JavaScript bindings are implemented in ReScript source files located in the `@rescript/runtime` package. The runtime package is distributed separately from the main `rescript` package to optimize download sizes and enable sharing between projects.

```mermaid
graph TB
    MainPackage["rescript package"]
    RuntimePackage["@rescript/runtime package"]
    
    RuntimePackage --> CoreTypes["Core type definitions"]
    RuntimePackage --> JSBindings["JavaScript bindings<br/>(Console, RegExp, etc.)"]
    RuntimePackage --> Helpers["Runtime helper functions"]
    
    MainPackage --> Dependency["depends on"]
    Dependency --> RuntimePackage
    
    UserProject["User Project"]
    UserProject --> MainPackage
    UserProject --> RuntimePackage
```

**Runtime Package Structure**

The runtime package contains compiled JavaScript modules in both ES6 and CommonJS formats, located in `lib/es6/` and `lib/js/` directories respectively.

Sources: [package.json:81](), [CHANGELOG.md:285-286]()

---

# Page: Belt Data Structures

# Belt Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This document covers the Belt standard library modules for functional data structures in ReScript. Belt provides immutable and mutable collection types with consistent APIs and comparator-based customization.

For information about core standard library modules, see page 2.4.1. For JavaScript interoperability bindings, see page 2.4.2.

## Overview of Belt

Belt is a namespace within the ReScript standard library that provides functional data structures and utilities. The library includes tree-based collections (`Belt.Map`, `Belt.Set`), hash-based collections (`Belt.HashMap`, `Belt.HashSet`), linked lists (`Belt.List`), mutable queues and stacks, and utility modules for working with options and results.

The Belt namespace organizes the following categories of modules:

1. **Immutable Collections**: `Belt.Map`, `Belt.Set`, `Belt.HashMap`, `Belt.HashSet`, `Belt.List`
2. **Mutable Collections**: `Belt.MutableMap`, `Belt.MutableSet`, `Belt.MutableQueue`, `Belt.MutableStack`
3. **Array Utilities**: `Belt.Array`
4. **Option/Result Utilities**: `Belt.Option`, `Belt.Result`
5. **Comparator System**: `Belt.Id` for custom ordering

Sources: [CHANGELOG.md:526-540]()

## Belt Module Organization

The following diagram shows the structure of Belt modules within the ReScript standard library:

```mermaid
graph TD
    Belt["Belt Namespace"] --> ImmutableColl["Immutable Collections"]
    Belt --> MutableColl["Mutable Collections"]
    Belt --> Utilities["Utility Modules"]
    
    ImmutableColl --> BeltMap["Belt.Map<br/>(tree-based)"]
    ImmutableColl --> BeltSet["Belt.Set<br/>(tree-based)"]
    ImmutableColl --> BeltHashMap["Belt.HashMap<br/>(hash-based)"]
    ImmutableColl --> BeltHashSet["Belt.HashSet<br/>(hash-based)"]
    ImmutableColl --> BeltList["Belt.List<br/>(linked list)"]
    
    MutableColl --> BeltMutableMap["Belt.MutableMap"]
    MutableColl --> BeltMutableSet["Belt.MutableSet"]
    MutableColl --> BeltMutableQueue["Belt.MutableQueue"]
    MutableColl --> BeltMutableStack["Belt.MutableStack"]
    
    Utilities --> BeltArray["Belt.Array"]
    Utilities --> BeltOption["Belt.Option"]
    Utilities --> BeltResult["Belt.Result"]
    Utilities --> BeltId["Belt.Id<br/>(comparator system)"]
```

Sources: [CHANGELOG.md:526-540]()

## Belt and the Standard Library in ReScript 12

In ReScript 12, the standard library was reorganized, extracting runtime files to the separate `@rescript/runtime` package. Belt remains available as a namespace for functional data structures with comparator-based collections, while the core standard library provides simpler data structures in the `Stdlib` namespace (like `Array`, `Dict`, `Option`, `Result`).

The relationship between Belt and the core standard library:

```mermaid
graph TD
    RuntimePkg["@rescript/runtime<br/>(extracted in v12)"]
    StdlibCore["Core Stdlib Modules<br/>(Array, Dict, Option, Result)"]
    BeltNamespace["Belt Namespace<br/>(functional data structures)"]
    
    RuntimePkg --> StdlibCore
    RuntimePkg --> BeltNamespace
    
    StdlibCore --> SimpleCollections["Simple collections<br/>without comparators"]
    BeltNamespace --> AdvancedCollections["Tree/hash collections<br/>with comparators"]
```

Key distinction: Core `Stdlib` modules like `Array` and `Dict` provide simpler APIs without requiring comparators, while Belt modules like `Belt.Map` and `Belt.Set` use the `Belt.Id` comparator system for custom ordering.

Sources: [CHANGELOG.md:285-287](), [package.json:81-82]()

## Belt Data Structure Modules

### Tree-Based Collections

Belt provides tree-based map and set implementations with comparator-based ordering:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.Map` | Immutable tree-based map | `make`, `set`, `get`, `remove`, `has`, `isEmpty` |
| `Belt.MutableMap` | Mutable tree-based map | `make`, `set`, `get`, `remove`, `has`, `isEmpty`, `clear` |
| `Belt.Set` | Immutable tree-based set | `make`, `add`, `remove`, `has`, `isEmpty`, `union`, `intersect` |
| `Belt.MutableSet` | Mutable tree-based set | `make`, `add`, `remove`, `has`, `isEmpty`, `clear` |

All tree-based collections require a comparator module (see Belt.Id below). Common specialized modules include `Belt.Map.String`, `Belt.Map.Int`, `Belt.Set.String`, and `Belt.Set.Int`.

Sources: [CHANGELOG.md:526-540]()

### Hash-Based Collections

Hash-based collections use hashing for O(1) average-case operations:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.HashMap` | Immutable hash-based map | `make`, `set`, `get`, `remove`, `has` |
| `Belt.HashSet` | Immutable hash-based set | `make`, `add`, `remove`, `has`, `isEmpty` |

Hash-based collections require both a hash function and equality function via the `Belt.Id` system.

Sources: [CHANGELOG.md:526-540]()

### List Operations

`Belt.List` provides operations on immutable singly-linked lists:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.List` | Immutable linked list | `head`, `tail`, `add`, `concat`, `map`, `reduce`, `reverse` |

Notable functions: `headOrThrow`, `tailOrThrow`, `getOrThrow` (throw instead of returning option).

Sources: [CHANGELOG.md:526-540](), [CHANGELOG.md:561-563]()

### Array Utilities

`Belt.Array` provides functional operations on JavaScript arrays:

| Module | Type | Notable Functions |
|--------|------|-------------------|
| `Belt.Array` | Array utilities | `getOrThrow`, `setOrThrow`, `map`, `reduce`, `concat`, `slice`, `reverse` |

These operate on standard JavaScript arrays but provide a functional API with options and error handling.

Sources: [CHANGELOG.md:526-540](), [CHANGELOG.md:527-528]()

### Mutable Collections

Belt provides mutable queue and stack implementations:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.MutableQueue` | Mutable FIFO queue | `make`, `add`, `popOrThrow`, `peekOrThrow`, `isEmpty`, `clear` |
| `Belt.MutableStack` | Mutable LIFO stack | `make`, `push`, `pop`, `top`, `isEmpty`, `clear` |

These are efficient mutable data structures for imperative algorithms.

Sources: [CHANGELOG.md:526-540](), [CHANGELOG.md:535-537]()

## API Evolution: Exn to OrThrow Renaming

Starting in ReScript 12.0.0-alpha.14, Belt functions that throw exceptions were renamed from the `Exn` suffix to `OrThrow` for clearer intent. The old names remain available but are deprecated.

### Function Renaming Table

The following table documents the renamed functions across Belt modules:

| Module | Old Function Name | New Function Name | Status |
|--------|-------------------|-------------------|--------|
| `Belt.Array` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.Array` | `setExn` | `setOrThrow` | Deprecated → Active |
| `Belt.Map` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.MutableMap` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.Set` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.MutableSet` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.List` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.List` | `tailExn` | `tailOrThrow` | Deprecated → Active |
| `Belt.List` | `headExn` | `headOrThrow` | Deprecated → Active |
| `Belt.MutableQueue` | `peekExn` | `peekOrThrow` | Deprecated → Active |
| `Belt.MutableQueue` | `popExn` | `popOrThrow` | Deprecated → Active |
| `Belt.Option` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.Result` | `getExn` | `getOrThrow` | Deprecated → Active |

These changes were introduced in version 12.0.0-alpha.14 and documented in the changelog. The deprecated functions remain functional but should be migrated to the new names.

Sources: [CHANGELOG.md:551-565](), [CHANGELOG.md:526-540]()

## Belt.Id Comparator System

The `Belt.Id` module provides the comparator system for Belt's tree-based and hash-based collections. Comparators define how to order and compare elements, enabling custom sorting and equality semantics.

### Comparator Interface and Built-in Implementations

The following diagram shows how comparators work within Belt collections:

```mermaid
graph TD
    BeltId["Belt.Id module"] --> Comparable["Belt.Id.Comparable<br/>interface"]
    BeltId --> Hashable["Belt.Id.Hashable<br/>interface"]
    
    Comparable --> CmpFn["cmp function<br/>(a, b) => int"]
    Hashable --> HashFn["hash function<br/>(a) => int"]
    Hashable --> EqFn["eq function<br/>(a, b) => bool"]
    
    BuiltIn["Built-in comparators"] --> StringCmp["Belt.Id.String"]
    BuiltIn --> IntCmp["Belt.Id.Int"]
    BuiltIn --> FloatCmp["Belt.Id.Float"]
    
    StringCmp --> Comparable
    IntCmp --> Comparable
    FloatCmp --> Comparable
    
    Usage["Collection Creation"] --> MapMake["Belt.Map.make(~id=...)"]
    Usage --> SetMake["Belt.Set.make(~id=...)"]
    Usage --> HashMapMake["Belt.HashMap.make(~hintSize, ~id=...)"]
    
    MapMake --> Comparable
    SetMake --> Comparable
    HashMapMake --> Hashable
```

### Specialized Collection Modules

Belt provides specialized modules for common types that pre-apply comparators:

| Module | Comparator | Description |
|--------|------------|-------------|
| `Belt.Map.String` | `Belt.Id.String` | Map with string keys |
| `Belt.Map.Int` | `Belt.Id.Int` | Map with integer keys |
| `Belt.Set.String` | `Belt.Id.String` | Set with string elements |
| `Belt.Set.Int` | `Belt.Id.Int` | Set with integer elements |

These modules avoid the need to explicitly pass comparators when using common types.

Sources: [CHANGELOG.md:526-540]()

## Belt.Option and Belt.Result Utilities

The `Belt.Option` and `Belt.Result` modules provide functional utilities for working with optional values and error handling.

### Belt.Option Module

The `Belt.Option` module operates on the `option<'a>` type (representing `Some(value)` or `None`):

| Function | Type Signature | Description |
|----------|----------------|-------------|
| `getOrThrow` | `option<'a> => 'a` | Extract value or throw exception |
| `getWithDefault` | `(option<'a>, 'a) => 'a` | Extract value or return default |
| `map` | `(option<'a>, 'a => 'b) => option<'b>` | Transform value inside option |
| `flatMap` | `(option<'a>, 'a => option<'b>) => option<'b>` | Chain option-returning functions |
| `isSome` | `option<'a> => bool` | Check if value is present |
| `isNone` | `option<'a> => bool` | Check if value is absent |

The `getOrThrow` function was renamed from `getExn` in ReScript 12.0.0-alpha.14.

Sources: [CHANGELOG.md:557-558]()

### Belt.Result Module

The `Belt.Result` module operates on the `result<'a, 'e>` type (representing `Ok(value)` or `Error(error)`):

| Function | Type Signature | Description |
|----------|----------------|-------------|
| `getOrThrow` | `result<'a, 'e> => 'a` | Extract Ok value or throw Error |
| `getWithDefault` | `(result<'a, 'e>, 'a) => 'a` | Extract Ok value or return default |
| `map` | `(result<'a, 'e>, 'a => 'b) => result<'b, 'e>` | Transform Ok value |
| `mapError` | `(result<'a, 'e>, 'e => 'f) => result<'a, 'f>` | Transform Error value |
| `flatMap` | `(result<'a, 'e>, 'a => result<'b, 'e>) => result<'b, 'e>` | Chain result-returning functions |
| `isOk` | `result<'a, 'e> => bool` | Check if result is Ok |
| `isError` | `result<'a, 'e> => bool` | Check if result is Error |

The `getOrThrow` function was renamed from `getExn` in ReScript 12.0.0-alpha.14. In ReScript 12.0.0-beta.3, the behavior changed to throw a JavaScript error instead of a ReScript exception.

Sources: [CHANGELOG.md:539-540](), [CHANGELOG.md:407-408]()

## Performance Characteristics

Belt data structures provide different performance trade-offs based on their underlying implementation:

| Data Structure | Implementation | Lookup | Insertion | Deletion | Use Case |
|----------------|----------------|--------|-----------|----------|----------|
| `Belt.Map` | Balanced tree | O(log n) | O(log n) | O(log n) | Ordered keys, range queries |
| `Belt.HashMap` | Hash table | O(1) avg | O(1) avg | O(1) avg | Fast lookup, no ordering |
| `Belt.Set` | Balanced tree | O(log n) | O(log n) | O(log n) | Ordered elements, set operations |
| `Belt.HashSet` | Hash table | O(1) avg | O(1) avg | O(1) avg | Fast membership tests |
| `Belt.Array` | JavaScript array | O(1) | O(n) worst | O(n) worst | Random access, index-based |
| `Belt.List` | Linked list | O(n) | O(1) head | O(1) head | Immutable prepend, recursion |
| `Belt.MutableQueue` | Circular buffer | O(1) | O(1) | O(1) | FIFO operations |
| `Belt.MutableStack` | Array-based | O(1) | O(1) amortized | O(1) | LIFO operations |

Tree-based structures maintain elements in sorted order and support efficient range queries. Hash-based structures provide faster average-case performance but require good hash functions.

Sources: [CHANGELOG.md:526-540]()

## Belt Collections in Code

### Tree-Based Map Operations

Belt maps require a comparator to be provided at creation. The specialized `Belt.Map.String` and `Belt.Map.Int` modules have pre-configured comparators:

```text
// Using Belt.Map.String (pre-configured for string keys)
let map = Belt.Map.String.empty
let map = map->Belt.Map.String.set("key1", "value1")
let map = map->Belt.Map.String.set("key2", "value2")

// Safe access returns option<'a>
switch map->Belt.Map.String.get("key1") {
| Some(value) => Console.log(value)
| None => Console.log("Key not found")
}

// Direct access throws on missing key
let value = map->Belt.Map.String.getOrThrow("key1")
```

For custom types, create a comparator module and use `Belt.Map.make`:

```text
module MyComparator = Belt.Id.MakeComparable({
  type t = myCustomType
  let cmp = (a, b) => // custom comparison logic
})

let customMap = Belt.Map.make(~id=module(MyComparator))
```

Sources: [CHANGELOG.md:526-540]()

### Hash-Based Collections

Hash-based collections use the `Belt.Id.Hashable` interface:

```text
let hashMap = Belt.HashMap.make(~hintSize=10, ~id=module(Belt.Id.String))
hashMap->Belt.HashMap.set("key", "value")

let value = hashMap->Belt.HashMap.get("key") // option<string>
```

### List Operations

`Belt.List` provides immutable linked list operations:

```text
let list = Belt.List.fromArray([1, 2, 3, 4, 5])

// Head and tail operations (throw if empty)
let first = list->Belt.List.headOrThrow
let rest = list->Belt.List.tailOrThrow

// Safe head access
let maybeFirst = list->Belt.List.head // option<int>

// Common list operations
let doubled = list->Belt.List.map(x => x * 2)
let sum = list->Belt.List.reduce(0, (acc, x) => acc + x)
```

Sources: [CHANGELOG.md:561-563]()

### Mutable Queue Operations

`Belt.MutableQueue` provides FIFO queue operations:

```text
let queue = Belt.MutableQueue.make()
queue->Belt.MutableQueue.add(1)
queue->Belt.MutableQueue.add(2)

let first = queue->Belt.MutableQueue.popOrThrow // 1
let next = queue->Belt.MutableQueue.peekOrThrow // 2 (doesn't remove)
```

Sources: [CHANGELOG.md:535-537]()

## Integration with the Standard Library

In ReScript 12, Belt is now part of the unified standard library. This means that many Belt functions are available directly from the core modules, and Belt itself is maintained for backward compatibility.

```mermaid
graph TD
    subgraph "ReScript 12 Standard Library"
        A["@rescript/std"] --> B["Core Modules"]
        A --> C["Belt (Compatibility)"]
        A --> D["Js (JavaScript Bindings)"]
    end
    
    subgraph "Core Modules"
        B --> E["Array"]
        B --> F["Dict"]
        B --> G["Option"]
        B --> H["Result"]
        B --> I["Map/Set"]
    end
    
    subgraph "Belt Modules"
        C --> J["Belt.Array"]
        C --> K["Belt.Map/Belt.Set"]
        C --> L["Belt.Option/Belt.Result"]
        C --> M["Belt.List"]
        C --> N["Belt.MutableQueue/Belt.MutableStack"]
    end
    
    J -.-> E
    K -.-> I
    L -.-> G
    L -.-> H
```

Sources: CHANGELOG.md, packages/std/package.json

## Conclusion

Belt data structures provide a comprehensive set of tools for functional programming in ReScript. With the unification of the standard library in ReScript 12, these data structures are now more tightly integrated with the core language, while maintaining backward compatibility through the Belt namespace.

The library offers both immutable and mutable variants of common data structures, with a focus on type safety and performance. The recent renaming of functions from `Exn` to `OrThrow` reflects the project's commitment to aligning with JavaScript conventions while maintaining the functional programming paradigm that ReScript is known for.

---

# Page: Playground Compiler

# Playground Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)
- [yarn.config.cjs](yarn.config.cjs)

</details>



The Playground Compiler is a JavaScript version of the ReScript compiler built using `js_of_ocaml` (JSOO), enabling browser-based compilation without server infrastructure. The compiler is distributed as `compiler.js` along with compiled module interface files (`cmij.js`) for the standard library and third-party dependencies.

For the native compiler, see [ReScript Compiler (bsc)](#2.1). For build orchestration, see [Build Systems](#2.2).

## Compilation to JavaScript

The playground compiler compiles OCaml bytecode to JavaScript using `js_of_ocaml`. The entry point is [compiler/jsoo/jsoo_playground_main.ml]() which exposes the ReScript compiler API to the browser via `window.rescript_compiler`.

```mermaid
graph TD
    subgraph "Source Files"
        A["jsoo_playground_main.ml"]
        B["compiler/core"]
        C["compiler/syntax"]
    end
    
    subgraph "Build Process"
        D["dune build --profile browser"]
        E["OCaml bytecode compilation"]
        F["js_of_ocaml"]
    end
    
    subgraph "Output Artifacts"
        G["compiler.js"]
        H["window.rescript_compiler"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Diagram: JSOO Compilation Pipeline**

The build uses the `browser` profile in [compiler/jsoo/dune]() to produce bytecode, then `js_of_ocaml` converts it to `packages/playground/compiler.js`.

Sources: [Makefile:209-215](), [CONTRIBUTING.md:304-314]()

## JavaScript API

The compiler exposes a JavaScript API through `window.rescript_compiler.make()` which returns a `rescript` object with compilation methods.

| API Method | Input | Output | Description |
|-----------|-------|--------|-------------|
| `compile(source)` | ReScript source string | `{js_code, warnings, errors}` | Compiles ReScript to JavaScript |
| `version` | - | string | ReScript compiler version |

The API configuration options are defined in `BundleConfig`:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `module_system` | `Ext_module_system.t` | `Commonjs` | Output module format (nodejs/es6/es6_global) |
| `filename` | `string option` | `None` | Source filename for error reporting |
| `warn_flags` | `string` | `Bsc_warnings.defaults_w` | Warning configuration string |
| `open_modules` | `string list` | `[]` | Modules to open implicitly |

Sources: [compiler/jsoo/jsoo_playground_main.ml]()

## Build Targets

The playground is built using three make targets:

```mermaid
graph TD
    subgraph "Make Targets"
        A["make playground"]
        B["make playground-cmijs"]
        C["make playground-release"]
    end
    
    subgraph "Compiler Build"
        D["dune build --profile browser"]
        E["jsoo_playground_main.bc.js"]
        F["packages/playground/compiler.js"]
    end
    
    subgraph "Runtime Build"
        G["yarn workspace playground build"]
        H["packages/compiler-builtins/cmij.js"]
        I["packages/*/cmij.js"]
    end
    
    subgraph "Distribution"
        J["yarn workspace playground test"]
        K["yarn workspace playground upload-bundle"]
        L["Cloudflare R2"]
    end
    
    A --> D
    D --> E
    E --> F
    B --> G
    G --> H
    G --> I
    C --> J
    J --> K
    K --> L
```

**Diagram: Playground Build Pipeline**

- `make playground`: Compiles the compiler using JSOO
- `make playground-cmijs`: Generates cmij files for stdlib and dependencies
- `make playground-release`: Runs tests and uploads to CDN

Sources: [Makefile:207-229](), [CONTRIBUTING.md:307-373]()

## Artifacts

The build produces several artifacts in `packages/playground/`:

| File | Description |
|------|-------------|
| `compiler.js` | Main compiler bundle exposed as `window.rescript_compiler` |
| `packages/compiler-builtins/cmij.js` | Core stdlib modules (Belt, Js, Stdlib) |
| `packages/<dep>/cmij.js` | Third-party package modules (e.g., @rescript/react) |

The cmij.js files contain compiled module interface information needed for the compiler to resolve imports.

Sources: [CONTRIBUTING.md:318-322](), [Makefile:218-221]()

## Third-Party Dependencies

Third-party packages are compiled to cmij.js files based on dependencies in [packages/playground/package.json](). The build reads this file to determine which packages to compile.

```mermaid
graph LR
    subgraph "Configuration"
        A["packages/playground/package.json"]
        B["dependencies field"]
    end
    
    subgraph "Build Process"
        C["yarn workspace playground build"]
        D["rescript build for each package"]
        E["cmij generation"]
    end
    
    subgraph "Output"
        F["packages/<package>/cmij.js"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Diagram: Third-Party Package Compilation**

To add a new third-party package to the playground, add it to [packages/playground/package.json]() dependencies and run `make playground-cmijs`.

Sources: [CONTRIBUTING.md:315-316](), [Makefile:218-221]()

## Testing

Testing is performed via `yarn workspace playground test`, which verifies:

- The `compiler.js` bundle loads successfully
- Core compilation functions work
- cmij.js files are properly generated
- Standard library modules are accessible

The test suite is run before CDN deployment to ensure bundle integrity.

Sources: [Makefile:223-224](), [CONTRIBUTING.md:335-337]()

## Distribution and CDN Integration

The playground compiler is distributed through Cloudflare R2 CDN with automated deployment triggered by version tags. The distribution includes both the core compiler and runtime dependencies organized for efficient loading.

The CI system automatically builds and uploads playground bundles on tagged releases, ensuring consistent availability of compiler versions across different ReScript releases. The upload process is handled through the `yarn workspace playground upload-bundle` command, which manages CDN synchronization and version organization.

Sources: [.github/workflows/ci.yml:425-442](), [CONTRIBUTING.md:301-313](), [Makefile:74-76]()

---

# Page: Language Processing

# Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)

</details>



This document covers the ReScript frontend language processing pipeline, which transforms ReScript source code through parsing, AST manipulation, and pretty-printing phases. This system handles the conversion from raw source text to abstract syntax trees (AST) and back to formatted source code, including specialized processing for JSX syntax and comment preservation.

For information about the build system orchestration that invokes these language processing components, see [Build System Architecture](#2.2). For details about the standard library and language bindings, see [Standard Library](#4).

## Overview

The ReScript language processing pipeline consists of several interconnected phases that transform source code through various representations:

```mermaid
graph LR
    A["ReScript Source (.res)"] --> B["res_scanner.ml<br/>Tokenizer"]
    B --> C["res_parser.ml<br/>Parser"]
    C --> D["Parsetree<br/>(AST)"]
    D --> E["res_parsetree_viewer.ml<br/>AST Analysis"]
    D --> F["jsx_v4.ml<br/>JSX Transform"]
    E --> G["res_printer.ml<br/>Pretty Printer"]
    F --> G
    G --> H["Formatted Output"]
    
    I["res_comments_table.ml<br/>Comment Tracking"] --> G
    J["res_parens.ml<br/>Parentheses Logic"] --> G
```

**Language Processing Pipeline Flow**

Sources: [compiler/syntax/src/res_core.ml:1-10](), [compiler/syntax/src/res_printer.ml:1-10]()

## Core Components

### Parser and Lexer System

The parsing system is centered around `res_core.ml`, which provides the main interface for converting ReScript source code into abstract syntax trees. The system uses a scanner-parser architecture:

```mermaid
graph TD
    A["res_scanner.ml"] --> B["res_parser.ml"]
    B --> C["res_core.ml<br/>Main Interface"]
    C --> D["Parsetree<br/>AST Structure"]
    
    E["res_grammar.ml<br/>Grammar Rules"] --> B
    F["res_token.ml<br/>Token Definitions"] --> A
    G["res_diagnostics.ml<br/>Error Reporting"] --> C
```

**Parser System Components**

The `Res_core` module provides key data structures and utilities:

- `inline_types_context` - Tracks inline type definitions during parsing [compiler/syntax/src/res_core.ml:13-17]()
- `Recover` module - Provides default AST nodes for error recovery [compiler/syntax/src/res_core.ml:19-54]()
- `ErrorMessages` module - Contains user-friendly error messages [compiler/syntax/src/res_core.ml:56-153]()

Sources: [compiler/syntax/src/res_core.ml:1-867](), [compiler/syntax/src/res_scanner.ml](), [compiler/syntax/src/res_parser.ml]()

### AST Structure and Transformations

The ReScript AST is defined in `Parsetree` and manipulated through various viewer and mapper utilities:

```mermaid
graph TB
    A["parsetree.ml<br/>Core AST Definitions"] --> B["res_parsetree_viewer.ml<br/>AST Analysis"]
    A --> C["ast_mapper.ml<br/>AST Transformations"]
    B --> D["res_printer.ml<br/>Pretty Printing"]
    C --> E["jsx_v4.ml<br/>JSX Processing"]
    E --> D
    
    F["ast_helper.ml<br/>AST Construction"] --> A
    G["ast_uncurried.ml<br/>Uncurried Functions"] --> A
```

**AST Processing Components**

The `Res_parsetree_viewer` module provides essential utilities for analyzing AST structures:

- `arrow_type` - Restructures nested arrow types into arguments and return type [compiler/syntax/src/res_parsetree_viewer.ml:3-42]()
- `fun_expr` - Extracts function parameters and body [compiler/syntax/src/res_parsetree_viewer.ml:153-187]()
- `collect_if_expressions` - Flattens nested if-else chains [compiler/syntax/src/res_parsetree_viewer.ml:408-443]()

Sources: [compiler/ml/parsetree.ml:1-500](), [compiler/syntax/src/res_parsetree_viewer.ml:1-693](), [compiler/ml/ast_mapper.ml:1-900]()

### Pretty Printer Architecture

The pretty printer in `res_printer.ml` is responsible for converting AST back to formatted ReScript source code. It uses a sophisticated document-based formatting system:

```mermaid
graph LR
    A["Parsetree AST"] --> B["res_printer.ml<br/>Main Printer"]
    B --> C["res_doc.ml<br/>Document System"]
    B --> D["res_comments_table.ml<br/>Comment Handling"]
    B --> E["res_parens.ml<br/>Parentheses Logic"]
    
    F["callback_style<br/>Formatting Rules"] --> B
    G["State<br/>Custom Layout"] --> B
    
    C --> H["Formatted Output"]
    D --> H
    E --> H
```

**Pretty Printer System**

The printer defines several key types and functions:

- `callback_style` - Determines how callback functions should be formatted [compiler/syntax/src/res_printer.ml:10-19]()
- `State` module - Manages custom layout decisions [compiler/syntax/src/res_printer.ml:566-576]()
- `print_structure` - Main entry point for printing program structures [compiler/syntax/src/res_printer.ml:578-586]()

Sources: [compiler/syntax/src/res_printer.ml:1-100](), [compiler/syntax/src/res_doc.ml](), [compiler/syntax/src/res_parens.ml:1-50]()

## Comment Processing System

ReScript preserves comments through a sophisticated tracking system that associates comments with AST nodes based on their locations:

```mermaid
graph TD
    A["res_comments_table.ml"] --> B["leading: Location -> Comment list"]
    A --> C["inside: Location -> Comment list"]
    A --> D["trailing: Location -> Comment list"]
    
    E["res_comment.ml<br/>Comment Types"] --> A
    F["res_printer.ml<br/>Comment Printing"] --> A
    
    B --> G["print_leading_comments"]
    C --> H["print_comments_inside"]
    D --> I["print_trailing_comments"]
    
    G --> J["Formatted Output"]
    H --> J
    I --> J
```

**Comment Association System**

The comment table maintains three types of associations:

- **Leading comments** - Comments that appear before an AST node
- **Inside comments** - Comments that appear within empty constructs (e.g., empty blocks)
- **Trailing comments** - Comments that appear after an AST node

Key functions for comment processing:

- `attach_comments_to_locations` - Associates parsed comments with AST locations [compiler/syntax/src/res_comments_table.ml:80-300]()
- `print_leading_comment` - Formats leading comments with proper spacing [compiler/syntax/src/res_printer.ml:179-210]()
- `print_trailing_comment` - Handles trailing comments and line breaks [compiler/syntax/src/res_printer.ml:149-177]()

Sources: [compiler/syntax/src/res_comments_table.ml:1-200](), [compiler/syntax/src/res_comment.ml](), [compiler/syntax/src/res_printer.ml:149-320]()

## JSX Processing

JSX syntax receives special handling through the `jsx_v4.ml` transformation system, which converts JSX elements into standard ReScript function calls:

```mermaid
graph LR
    A["JSX Syntax<br/><Comp prop={value} />"] --> B["jsx_v4.ml<br/>Transform"]
    B --> C["Function Call<br/>React.createElement"]
    
    D["jsx_common.ml<br/>Shared Utilities"] --> B
    E["ast_mapper.ml<br/>AST Transformation"] --> B
    
    F["JSX Props"] --> G["Labeled Arguments"]
    H["JSX Children"] --> I["Children Array"]
    
    G --> C
    I --> C
```

**JSX Transformation Pipeline**

The JSX transformation handles several aspects:

- **Component naming** - Converts JSX tag names to module references [compiler/syntax/src/jsx_v4.ml:96-108]()
- **Props processing** - Transforms JSX props into labeled function arguments [compiler/syntax/src/jsx_v4.ml:220-245]()
- **Children handling** - Converts JSX children into appropriate data structures [compiler/ml/ast_mapper_from0.ml:313-330]()

Key transformation functions:

- `modified_binding` - Processes React component bindings [compiler/syntax/src/jsx_v4.ml:415-498]()
- `recursively_transform_named_args_for_make` - Extracts component props [compiler/syntax/src/jsx_v4.ml:247-342]()
- `make_props_record_type` - Generates prop type definitions [compiler/syntax/src/jsx_v4.ml:220-231]()

Sources: [compiler/syntax/src/jsx_v4.ml:1-100](), [compiler/syntax/src/jsx_common.ml](), [compiler/ml/ast_mapper_from0.ml:313-370]()

## Parentheses and Precedence Logic

The `res_parens.ml` module determines when parentheses are needed to maintain correct precedence and readability:

```mermaid
graph TB
    A["Expression AST"] --> B["res_parens.ml"]
    B --> C["Precedence Analysis"]
    B --> D["Context Analysis"]
    
    C --> E["operator_precedence"]
    D --> F["Context Types<br/>(call, binary, unary)"]
    
    E --> G["Parenthesization Decision"]
    F --> G
    
    G --> H["Parenthesized | Braced | Nothing"]
```

**Parentheses Logic System**

The system defines different parenthesization contexts:

- `call_expr` - Determines parentheses for function call arguments [compiler/syntax/src/res_parens.ml:28-60]()
- `binary_expr_operand` - Handles binary expression operands [compiler/syntax/src/res_parens.ml:113-137]()
- `unary_expr_operand` - Manages unary expression operands [compiler/syntax/src/res_parens.ml:79-111]()

The precedence system uses integer values to determine operator precedence:

- Assignment (`:=`) - precedence 1
- Logical OR (`||`) - precedence 2  
- Logical AND (`&&`) - precedence 3
- Arithmetic operators - precedences 8-9
- Access operators (`#`, `##`, `->`) - precedence 11

Sources: [compiler/syntax/src/res_parens.ml:1-400](), [compiler/syntax/src/res_parsetree_viewer.ml:265-278]()

## Key Data Structures

The language processing system uses several important data structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `Parsetree.expression` | Core expression AST nodes | [compiler/ml/parsetree.ml:210-290]() |
| `Parsetree.core_type` | Type expression representations | [compiler/ml/parsetree.ml:70-129]() |
| `CommentTable.t` | Comment-to-location associations | [compiler/syntax/src/res_comments_table.ml:5-16]() |
| `fun_param_kind` | Function parameter classifications | [compiler/syntax/src/res_parsetree_viewer.ml:144-151]() |
| `callback_style` | Function formatting styles | [compiler/syntax/src/res_printer.ml:10-19]() |

### Processing Flow Control

The language processing pipeline uses several control mechanisms:

- **Error recovery** - `Recover` module provides default AST nodes when parsing fails [compiler/syntax/src/res_core.ml:19-54]()
- **State management** - Pretty printer maintains formatting state [compiler/syntax/src/res_printer.ml:566-576]()
- **Breadcrumb tracking** - Parser maintains context for error reporting [compiler/syntax/src/res_core.ml:45-53]()

Sources: [compiler/ml/parsetree.ml:1-500](), [compiler/syntax/src/res_comments_table.ml:1-50](), [compiler/syntax/src/res_printer.ml:566-586]()

---

# Page: Syntax Parser

# Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)

</details>



This document covers the ReScript frontend language processing pipeline, including the parser implementation, Abstract Syntax Tree (Parsetree) structure, AST transformation systems, and pretty-printing functionality. The system transforms ReScript source code into a structured AST representation that can be processed by subsequent compiler phases.

For information about the pretty-printing system specifically, see [Pretty Printer](#3.2). For details about the overall compilation pipeline, see [Architecture Overview](#1.2).

## Parser Architecture

The ReScript parser is implemented in [compiler/syntax/src/res_core.ml]() and provides the main entry points for parsing ReScript source code into an Abstract Syntax Tree (AST). The parser works in conjunction with a lexer/scanner and produces a `Parsetree` structure.

```mermaid
graph TD
    Source["ReScript Source (.res)"] --> Scanner["res_scanner.ml"]
    Scanner --> Parser["res_parser.ml"]
    Parser --> Core["res_core.ml"]
    Core --> Recovery["Recover module"]
    Core --> Parsetree["Parsetree AST"]
    
    Core --> ErrorMessages["ErrorMessages module"]
    Core --> Constants["parse_constant()"]
    Core --> Identifiers["parse_lident()"]
    Core --> Values["parse_value_path()"]
    Core --> JSXIdents["parse_jsx_ident()"]
    
    Recovery --> DefaultExpr["default_expr()"]
    Recovery --> DefaultType["default_type()"]
    Recovery --> DefaultPattern["default_pattern()"]
```

The parser includes several key components:

### Core Parsing Functions

The main parsing functions handle different language constructs:

- `parse_lident()` - Parses lowercase identifiers with error recovery
- `parse_value_path()` - Parses qualified value paths like `Module.SubModule.value`
- `parse_constant()` - Parses literal constants (integers, floats, strings, characters)
- `parse_jsx_ident()` - Special handling for JSX identifiers with hyphens
- `parse_template_constant()` - Parses template literals with interpolation

### Error Recovery

The `Recover` module provides fallback AST nodes for error situations:

- `default_expr()` - Creates placeholder expressions using `rescript.exprhole` extension
- `default_type()` - Creates placeholder types using `rescript.typehole` extension  
- `default_pattern()` - Creates placeholder patterns using `rescript.patternhole` extension

Sources: [compiler/syntax/src/res_core.ml:19-54]()

## AST Structure (Parsetree)

The ReScript AST is defined in [compiler/ml/parsetree.ml]() and represents the structured form of parsed source code. The AST uses a hierarchical structure with location information and attributes attached to most nodes.

```mermaid
graph TD
    Parsetree["Parsetree Module"] --> CoreTypes["Core Types"]
    Parsetree --> Expressions["Expressions"]
    Parsetree --> Patterns["Patterns"]
    Parsetree --> Modules["Modules"]
    
    CoreTypes --> ptyp_desc["ptyp_desc"]
    CoreTypes --> ptyp_loc["ptyp_loc"]
    CoreTypes --> ptyp_attributes["ptyp_attributes"]
    
    Expressions --> pexp_desc["pexp_desc"]
    Expressions --> pexp_loc["pexp_loc"] 
    Expressions --> pexp_attributes["pexp_attributes"]
    
    Patterns --> ppat_desc["ppat_desc"]
    Patterns --> ppat_loc["ppat_loc"]
    Patterns --> ppat_attributes["ppat_attributes"]
    
    ptyp_desc --> Ptyp_any["Ptyp_any"]
    ptyp_desc --> Ptyp_var["Ptyp_var"]
    ptyp_desc --> Ptyp_arrow["Ptyp_arrow"]
    ptyp_desc --> Ptyp_tuple["Ptyp_tuple"]
    ptyp_desc --> Ptyp_constr["Ptyp_constr"]
    
    pexp_desc --> Pexp_ident["Pexp_ident"]
    pexp_desc --> Pexp_constant["Pexp_constant"]
    pexp_desc --> Pexp_let["Pexp_let"]
    pexp_desc --> Pexp_fun["Pexp_fun"]
    pexp_desc --> Pexp_apply["Pexp_apply"]
    pexp_desc --> Pexp_jsx_element["Pexp_jsx_element"]
    
    ppat_desc --> Ppat_any["Ppat_any"]
    ppat_desc --> Ppat_var["Ppat_var"]
    ppat_desc --> Ppat_constant["Ppat_constant"]
    ppat_desc --> Ppat_construct["Ppat_construct"]
```

### Key AST Node Types

**Core Types** (`core_type`):
- `Ptyp_arrow` - Function types with arity information
- `Ptyp_tuple` - Tuple types
- `Ptyp_constr` - Type constructors with parameters

**Expressions** (`expression`):
- `Pexp_ident` - Identifiers and qualified names
- `Pexp_fun` - Function expressions with async and arity support
- `Pexp_apply` - Function application with JSX transformation tracking
- `Pexp_jsx_element` - JSX elements (ReScript-specific)

**Patterns** (`pattern`):
- `Ppat_var` - Variable bindings
- `Ppat_construct` - Constructor patterns
- `Ppat_record` - Record patterns with optional fields

### Attributes and Extensions

The AST supports metadata through attributes and extensions:

- `attribute` - Metadata like `[@react.component]` or `[@live]`
- `extension` - Language extensions like `[%raw "..."]`
- `payload` - Content of attributes/extensions (structures, signatures, types, patterns)

Sources: [compiler/ml/parsetree.ml:20-418]()

## AST Transformations

The AST transformation system processes the parsed AST to handle language features like JSX, apply syntax sugar transformations, and prepare the AST for subsequent compilation phases.

```mermaid
graph LR
    ParsedAST["Parsed AST"] --> JSXTransform["jsx_v4.ml"]
    ParsedAST --> ASTMapper["ast_mapper.ml"]
    ParsedAST --> AST0Mapper["ast_mapper_from0.ml"]
    
    JSXTransform --> ComponentTransform["React Component Transform"]
    JSXTransform --> PropBinding["Prop Binding"]
    JSXTransform --> ElementCreation["Element Creation"]
    
    ASTMapper --> StructureMapping["Structure Mapping"]
    ASTMapper --> ExpressionMapping["Expression Mapping"]
    ASTMapper --> TypeMapping["Type Mapping"]
    
    AST0Mapper --> Parsetree0["Parsetree0 Conversion"]
    
    ComponentTransform --> TransformedAST["Transformed AST"]
    StructureMapping --> TransformedAST
    Parsetree0 --> TransformedAST
```

### JSX Transformation

The JSX transformation system in [compiler/syntax/src/jsx_v4.ml]() handles React component syntax and transforms it into standard ReScript function calls.

**Key transformation functions:**
- `map_binding()` - Transforms component bindings with `[@react.component]`
- `modified_binding()` - Extracts and processes component function signatures
- `recursively_transform_named_args_for_make()` - Processes component prop arguments
- `make_props_record_type()` - Generates prop type definitions

**Component Processing:**
1. Detects `[@react.component]` attributes
2. Extracts component name and parameters
3. Generates props type record
4. Creates wrapper function for React integration
5. Handles forwardRef pattern for ref props

### AST Mapping

The AST mapper system provides generic transformation capabilities:

- `ast_mapper.ml` - Main mapper for current Parsetree format
- `ast_mapper_from0.ml` - Converts from Parsetree0 to current format  
- `ast_mapper_to0.ml` - Converts to Parsetree0 format

**Mapper Structure:**
Each mapper contains functions for transforming different AST node types:
- `expr` - Expression transformation
- `typ` - Type transformation  
- `pat` - Pattern transformation
- `structure_item` - Top-level item transformation

Sources: [compiler/syntax/src/jsx_v4.ml:1-100](), [compiler/ml/ast_mapper.ml:27-70]()

## Pretty Printing System

The pretty printing system converts AST structures back to formatted ReScript source code, handling comments, whitespace, and code layout.

```mermaid
graph TD
    AST["AST + Comments"] --> ResPrinter["res_printer.ml"]
    CommentTable["res_comments_table.ml"] --> ResPrinter
    
    ResPrinter --> DocSystem["Doc System"]
    ResPrinter --> CommentHandling["Comment Handling"]
    ResPrinter --> LayoutLogic["Layout Logic"]
    
    DocSystem --> print_structure["print_structure()"]
    DocSystem --> print_expression["print_expression()"]
    DocSystem --> print_pattern["print_pattern()"]
    DocSystem --> print_type["print_type()"]
    
    CommentHandling --> print_comments["print_comments()"]
    CommentHandling --> print_leading_comments["print_leading_comments()"]
    CommentHandling --> print_trailing_comments["print_trailing_comments()"]
    
    LayoutLogic --> add_parens["add_parens()"]
    LayoutLogic --> add_braces["add_braces()"]
    LayoutLogic --> CallbackStyle["callback_style"]
    
    print_structure --> FormattedCode["Formatted ReScript Code"]
    print_comments --> FormattedCode
    LayoutLogic --> FormattedCode
```

### Comment Management

The comment system preserves and correctly positions comments during pretty printing:

**Comment Types:**
- Leading comments - Before AST nodes
- Trailing comments - After AST nodes  
- Inside comments - Within empty blocks

**Comment Processing Functions:**
- `print_leading_comment()` - Formats leading comments with proper spacing
- `print_trailing_comment()` - Handles trailing comments with line breaks
- `print_comments_inside()` - Processes comments in empty constructs

### Layout and Formatting

The printer uses a sophisticated layout system:

**Parenthesization Logic:**
- `add_parens()` - Adds parentheses when needed for precedence
- `add_braces()` - Adds braces for statement-like expressions
- Callback style detection for function argument formatting

**Print Functions:**
- `print_structure()` - Top-level structure items
- `print_expression_with_comments()` - Expressions with comment handling
- `print_longident()` - Qualified identifiers and paths

Sources: [compiler/syntax/src/res_printer.ml:1-100](), [compiler/syntax/src/res_comments_table.ml:1-50]()

## AST Utilities

Several utility modules provide convenient ways to analyze and work with AST structures.

```mermaid
graph TD
    AST["Parsetree AST"] --> ParsetreeViewer["res_parsetree_viewer.ml"]
    AST --> ResParens["res_parens.ml"]
    AST --> ASTDebugger["res_ast_debugger.ml"]
    
    ParsetreeViewer --> Analyzers["AST Analyzers"]
    ParsetreeViewer --> Collectors["AST Collectors"]
    ParsetreeViewer --> Predicates["AST Predicates"]
    
    Analyzers --> arrow_type["arrow_type()"]
    Analyzers --> fun_expr["fun_expr()"]
    Analyzers --> operator_precedence["operator_precedence()"]
    
    Collectors --> collect_if_expressions["collect_if_expressions()"]
    Collectors --> collect_array_expressions["collect_array_expressions()"]
    Collectors --> collect_list_expressions["collect_list_expressions()"]
    
    Predicates --> is_binary_expression["is_binary_expression()"]
    Predicates --> is_huggable_expression["is_huggable_expression()"]
    Predicates --> is_template_literal["is_template_literal()"]
    
    ResParens --> ParenRules["Parentheses Rules"]
    ParenRules --> expr["expr()"]
    ParenRules --> call_expr["call_expr()"]
    ParenRules --> binary_expr_operand["binary_expr_operand()"]
    
    ASTDebugger --> SexpOutput["S-expression Output"]
    ASTDebugger --> DebugPrinter["Debug Printer"]
```

### ParsetreeViewer

The `res_parsetree_viewer.ml` module provides analysis functions for common AST patterns:

**Type Analysis:**
- `arrow_type()` - Restructures nested arrow types into arguments and return type
- `functor_type()` - Analyzes module functor types

**Expression Analysis:**
- `fun_expr()` - Extracts function parameters and body
- `collect_if_expressions()` - Flattens nested if-else chains
- `is_binary_expression()` - Identifies binary operator expressions

**Pattern Recognition:**
- `is_huggable_expression()` - Determines if expressions should "hug" parentheses
- `is_template_literal()` - Identifies template string literals
- `has_attributes()` - Checks for printable attributes

### Parentheses Logic

The `res_parens.ml` module determines when parentheses are needed for correct parsing and readability:

**Parentheses Rules:**
- `expr()` - Basic expression parenthesization
- `call_expr()` - Function call argument parentheses
- `binary_expr_operand()` - Binary operator precedence handling
- `ternary_operand()` - Ternary expression formatting

**Context-Aware Logic:**
- Operator precedence comparison
- Attribute-based formatting decisions
- Braces vs parentheses selection based on context

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:1-50](), [compiler/syntax/src/res_parens.ml:1-50]()

---

# Page: AST Processing and Transformation

# AST Processing and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)

</details>



## Purpose and Scope

This document covers the intermediate layer between parsing and code generation in the ReScript compiler. After the parser produces an OCaml Parsetree AST from ReScript source code (see [Syntax Parser](#3.1)), various utilities analyze and transform this AST before it reaches the backend compiler or pretty printer (see [Pretty Printer](#3.3)).

The AST processing layer provides:
- **Viewer utilities** that restructure AST nodes into convenient forms for analysis
- **Transformation passes** that rewrite AST patterns (e.g., underscore application syntax, ternary operators)
- **Type analysis helpers** that examine and manipulate type annotations
- **Error recovery mechanisms** that produce valid AST nodes even from malformed input

For specific transformations like JSX processing, see [JSX Transformation](#3.4). For external declaration processing, see [External Declarations and JS Interop](#3.5).

## AST Processing Architecture

```mermaid
graph TB
    Parser["Parser<br/>(res_parser.ml)"]
    Parsetree["OCaml Parsetree<br/>(Parsetree module)"]
    Viewer["Parsetree Viewer<br/>(res_parsetree_viewer.ml)"]
    Transform["AST Transformations"]
    Printer["Pretty Printer<br/>(res_printer.ml)"]
    Backend["Backend Compiler<br/>(bsc)"]
    
    Parser --> Parsetree
    Parsetree --> Viewer
    Viewer --> Transform
    Transform --> Parsetree
    Parsetree --> Printer
    Parsetree --> Backend
    
    subgraph "Transformation Passes"
        UnderscoreApp["Underscore Application<br/>rewrite_underscore_apply"]
        Ternary["Ternary Operator<br/>collect_ternary_parts"]
        IfLet["If-Let Expression<br/>collect_if_expressions"]
        ListPattern["List Pattern<br/>make_list_pattern"]
    end
    
    Transform --> UnderscoreApp
    Transform --> Ternary
    Transform --> IfLet
    Transform --> ListPattern
```

**AST Processing Flow**

Sources: [compiler/syntax/src/res_core.ml:1-100](), [compiler/syntax/src/res_parsetree_viewer.ml:1-50](), [compiler/syntax/src/res_printer.ml:1-30]()

## Parsetree Viewer Utilities

The `Res_parsetree_viewer` module provides functions that restructure nested AST patterns into flattened, convenient forms for processing. This separation allows the rest of the compiler to work with simpler representations.

### Core Viewer Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `arrow_type` | `core_type` | `(attributes * arg list * core_type)` | Flattens `a => b => c` into `([a, b], c)` |
| `fun_expr` | `expression` | `(bool * fun_param_kind list * expression)` | Collects function parameters and body |
| `collect_if_expressions` | `expression` | `((loc * condition * expr) list * expr option)` | Flattens `if...else if...else` chains |
| `collect_list_expressions` | `expression` | `(expression list * expression option)` | Collects `[x, y, z]` or `list{x, y, z}` elements |
| `collect_ternary_parts` | `expression` | `((expr * expr) list * expr)` | Flattens ternary chains |
| `collect_patterns_from_list_construct` | `pattern` | `(pattern list * pattern)` | Extracts patterns from list construct |

Sources: [compiler/syntax/src/res_parsetree_viewer.mli:1-169]()

### Arrow Type Processing

```mermaid
graph LR
    Input["Arrow Type<br/>a => b => c => d"]
    Process["arrow_type function"]
    Output["Structured Form<br/>args: [a, b, c]<br/>return: d"]
    
    Input --> Process
    Process --> Output
    
    subgraph "Implementation Details"
        MaxArity["max_arity parameter<br/>limits processing depth"]
        Attrs["Extracts attributes<br/>from type"]
        Labels["Processes labeled args<br/>(~x:, ~y:=?)"]
    end
    
    Process --> MaxArity
    Process --> Attrs
    Process --> Labels
```

**Arrow Type Flattening**

The `arrow_type` function recursively processes nested arrow types:

```ocaml
let arrow_type ?(max_arity = max_int) ct =
  let rec process attrs_before acc typ max_arity =
    match typ with
    | {ptyp_desc = Ptyp_arrow {arg; ret}} ->
        process attrs_before (arg :: acc) ret (max_arity - 1)
    | typ -> (attrs_before, List.rev acc, typ)
```

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:3-42]()

### Function Expression Analysis

The `fun_expr` function decomposes function expressions into parameters and body:

```mermaid
graph TB
    FunExpr["Function Expression<br/>(x, ~y, ~z=?) => body"]
    Async["Check async attribute"]
    Collect["Collect parameters"]
    NewTypes["Extract type parameters<br/>(type t, type u)"]
    Result["Result<br/>async: bool<br/>params: fun_param_kind list<br/>body: expression"]
    
    FunExpr --> Async
    FunExpr --> Collect
    Collect --> NewTypes
    Async --> Result
    NewTypes --> Result
```

**Function Parameter Kinds**

The viewer distinguishes two kinds of parameters:
- **`Parameter`** - Term-level parameters with label, default value, and pattern
- **`NewTypes`** - Type-level parameters (`type t, type u`)

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:194-237]()

### Conditional Expression Flattening

The `collect_if_expressions` function transforms nested if-else chains into a flat list:

```mermaid
graph TB
    Nested["Nested AST<br/>if a then x<br/>else if b then y<br/>else if c then z<br/>else w"]
    Flatten["collect_if_expressions"]
    Flat["Flat representation<br/>[(a, x), (b, y), (c, z)]<br/>else: Some(w)"]
    
    Nested --> Flatten
    Flatten --> Flat
    
    subgraph "Condition Types"
        IfCond["If(expr)<br/>regular condition"]
        IfLetCond["IfLet(pattern, expr)<br/>pattern matching condition"]
    end
    
    Flatten --> IfCond
    Flatten --> IfLetCond
```

**If-Let Expression Support**

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:445-484]()

## AST Transformation Passes

### Underscore Application Rewriting

The underscore (`_`) placeholder syntax allows partial application. The compiler rewrites these placeholders into lambda functions:

```mermaid
graph LR
    Input["f(a, _, c)"]
    Check["Identify underscore args"]
    Transform["Wrap in lambda"]
    Output["__x => f(a, __x, c)"]
    
    Input --> Check
    Check --> Transform
    Transform --> Output
    
    subgraph "Implementation"
        ScanArgs["Scan arguments for _"]
        CreateVar["Create __x variable"]
        ReplaceArg["Replace _ with __x"]
        WrapFun["Wrap expression in fun"]
    end
    
    Check --> ScanArgs
    Transform --> CreateVar
    Transform --> ReplaceArg
    Transform --> WrapFun
```

**Underscore Application Transformation**

The transformation occurs in two functions:
- **`process_underscore_application`** in `res_core.ml` - Creates the lambda wrapper during parsing
- **`rewrite_underscore_apply`** in `res_parsetree_viewer.ml` - Normalizes the representation for printing

```ocaml
let process_underscore_application args =
  let exp_question = ref None in
  let hidden_var = "__x" in
  let check_arg ((lab, exp) as arg) =
    match exp.pexp_desc with
    | Pexp_ident ({txt = Lident "_"}) ->
        let new_exp = Ast_helper.Exp.ident (Lident hidden_var) in
        exp_question := Some new_exp;
        (lab, new_exp)
    | _ -> arg
  in
  let args = List.map check_arg args in
  let wrap exp_apply =
    match !exp_question with
    | Some _ -> Exp.fun_ Nolabel None (Pat.var hidden_var) exp_apply
    | None -> exp_apply
  in
  (args, wrap)
```

Sources: [compiler/syntax/src/res_core.ml:588-617](), [compiler/syntax/src/res_parsetree_viewer.ml:106-192]()

### Ternary Operator Processing

Ternary expressions (`condition ? consequent : alternate`) are represented as nested if-then-else with special attributes:

```mermaid
graph TB
    Source["condition ? a : b ? c : d"]
    Parse["Parser adds @res.ternary"]
    Collect["collect_ternary_parts"]
    Parts["Parts:<br/>[(condition, a), (b, c)]<br/>final: d"]
    
    Source --> Parse
    Parse --> Collect
    Collect --> Parts
    
    subgraph "Attribute Handling"
        TernaryAttr["@res.ternary attribute<br/>marks ternary expressions"]
        Filter["filter_ternary_attributes<br/>removes for printing"]
    end
    
    Collect --> TernaryAttr
    Parts --> Filter
```

**Ternary Detection**

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:486-510](), [compiler/syntax/src/res_core.ml:216-217]()

### List Pattern Construction

The `make_list_pattern` function builds list patterns from element patterns:

```mermaid
graph LR
    Elements["Pattern elements<br/>[p1, p2, p3]"]
    Extension["Optional extension<br/>...rest"]
    Build["make_list_pattern"]
    Pattern["Nested :: pattern<br/>p1 :: p2 :: p3 :: []"]
    
    Elements --> Build
    Extension --> Build
    Build --> Pattern
    
    subgraph "Construction Process"
        BaseCase["Base: [] or extension"]
        Prepend["Prepend each element<br/>with :: constructor"]
        Tuple["Create (hd, tl) tuple"]
    end
    
    Build --> BaseCase
    Build --> Prepend
    Build --> Tuple
```

**Pattern Construction Algorithm**

Sources: [compiler/syntax/src/res_core.ml:533-554]()

## Type Processing

### Core Type Utilities

The `Ast_core_type` module provides utilities for analyzing and manipulating type annotations:

```mermaid
graph TB
    CoreType["Core Type Analysis"]
    
    subgraph "Type Predicates"
        IsUnit["is_unit<br/>checks for unit type"]
        IsOption["is_user_option<br/>checks for option<'a>"]
        IsBuiltin["is_builtin_rank0_type<br/>int, char, float, etc."]
    end
    
    subgraph "Type Construction"
        LiftOption["lift_option_type<br/>wraps in option<_>"]
        FromLabels["from_labels<br/>creates labeled object type"]
        MakeObj["make_obj<br/>creates object type"]
    end
    
    subgraph "Type Deconstruction"
        GetArity["get_uncurry_arity<br/>extracts function arity"]
        ListOfArrow["list_of_arrow<br/>flattens arrow type"]
    end
    
    CoreType --> IsUnit
    CoreType --> IsOption
    CoreType --> IsBuiltin
    CoreType --> LiftOption
    CoreType --> FromLabels
    CoreType --> MakeObj
    CoreType --> GetArity
    CoreType --> ListOfArrow
```

**Type Analysis Functions**

Key type utilities:

| Function | Purpose | Example |
|----------|---------|---------|
| `is_unit` | Checks if type is `unit` | `unit => bool` → `true` |
| `is_user_option` | Checks if type is `option<'a>` | `option<int>` → `true` |
| `get_uncurry_arity` | Gets function arity | `(int, int) => int` → `Some 2` |
| `list_of_arrow` | Flattens arrow type | `int => int => int` → `([int, int], int)` |

Sources: [compiler/frontend/ast_core_type.ml:1-151](), [compiler/frontend/ast_core_type.mli:1-56]()

### Uncurried Type Processing

The `Ast_uncurried` module handles uncurried function types and expressions:

```mermaid
graph LR
    Curried["Curried function<br/>(a, b, c) => d"]
    AddArity["uncurried_type/fun<br/>add arity annotation"]
    Uncurried["Uncurried function<br/>arity: Some(3)"]
    
    Curried --> AddArity
    AddArity --> Uncurried
    
    subgraph "AST Modifications"
        TypeArity["Ptyp_arrow with arity field"]
        ExprArity["Pexp_fun with arity field"]
        AsyncFlag["Optional async flag"]
    end
    
    AddArity --> TypeArity
    AddArity --> ExprArity
    AddArity --> AsyncFlag
```

**Arity Annotation**

Sources: [compiler/ml/ast_uncurried.ml:1-22]()

## Error Recovery and AST Repair

### Recovery Mechanisms

The `Recover` module in `res_core.ml` provides default AST nodes for error recovery:

```mermaid
graph TB
    ParseError["Parse Error"]
    Recovery["Recovery Module"]
    
    subgraph "Default Nodes"
        ExprHole["default_expr<br/>rescript.exprhole extension"]
        TypeHole["default_type<br/>rescript.typehole extension"]
        PatHole["default_pattern<br/>rescript.patternhole extension"]
        ModExpr["default_module_expr<br/>empty structure"]
        ModType["default_module_type<br/>empty signature"]
        SigItem["default_signature_item<br/>rescript.sigitemhole extension"]
    end
    
    ParseError --> Recovery
    Recovery --> ExprHole
    Recovery --> TypeHole
    Recovery --> PatHole
    Recovery --> ModExpr
    Recovery --> ModType
    Recovery --> SigItem
```

**Error Recovery Strategy**

When the parser encounters an error and cannot produce a valid AST node, it uses these default nodes marked with special extension points. This allows compilation to continue and report additional errors rather than stopping at the first error.

Sources: [compiler/syntax/src/res_core.ml:31-65]()

### Abort Conditions

The parser checks whether to abort list parsing:

```ocaml
let should_abort_list_parse p =
  let rec check breadcrumbs =
    match breadcrumbs with
    | [] -> false
    | (grammar, _) :: rest ->
        if Grammar.is_part_of_list grammar p.Parser.token then true
        else check rest
  in
  check p.breadcrumbs
```

This prevents the parser from consuming tokens that belong to outer grammatical constructs.

Sources: [compiler/syntax/src/res_core.ml:57-65]()

## Parenthesization Logic

The `Res_parens` module determines when parentheses are required for correct parsing and readability:

```mermaid
graph TB
    Expr["Expression"]
    Context["Context"]
    Check["Parenthesization Check"]
    Result["Parenthesized | Braced | Nothing"]
    
    Expr --> Check
    Context --> Check
    Check --> Result
    
    subgraph "Context Types"
        Call["call_expr<br/>in function call position"]
        Binary["binary_expr_operand<br/>in binary operation"]
        Unary["unary_expr_operand<br/>in unary operation"]
        Field["field_expr<br/>in field access"]
        Ternary["ternary_operand<br/>in ternary expression"]
        JSXProp["jsx_prop_expr<br/>in JSX prop"]
    end
    
    Check --> Call
    Check --> Binary
    Check --> Unary
    Check --> Field
    Check --> Ternary
    Check --> JSXProp
    
    subgraph "Decision Factors"
        BracesAttr["@res.braces attribute"]
        ExprType["Expression type<br/>(fun, constraint, etc.)"]
        Precedence["Operator precedence"]
        Attrs["Has attributes"]
    end
    
    Check --> BracesAttr
    Check --> ExprType
    Check --> Precedence
    Check --> Attrs
```

**Parenthesization Contexts**

Different contexts have different parenthesization rules:

| Context | Requires Parens | Example |
|---------|----------------|---------|
| Binary operand (equality) | Different precedence | `(a + b) == c` |
| Function call | Fun/constraint/match | `f((x) => x)` |
| Field access | Binary/unary/fun | `(a + b).field` |
| JSX prop | Most expressions | `<div x={(a + b)} />` |
| Unary operand | Binary/fun/constraint | `-(a + b)` |

Sources: [compiler/syntax/src/res_parens.ml:1-400]()

### Binary Operator Precedence

Precedence determines when sub-expressions need parentheses:

```ocaml
let operator_precedence operator =
  match operator with
  | ":=" -> 1
  | "||" -> 2
  | "&&" -> 3
  | "|||" -> 4
  | "^^^" -> 5
  | "&&&" -> 6
  | "==" | "===" | "<" | ">" | "!=" | "<>" | "!==" | "<=" | ">=" -> 7
  | "<<" | ">>" | ">>>" -> 8
  | "+" | "+." | "-" | "-." | "++" -> 9
  | "*" | "*." | "/" | "/." | "%" -> 10
  | "**" -> 11
  | "#" | "##" | "->" -> 12
  | _ -> 0
```

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:315-329]()

## Attribute Processing

### Filtering and Partitioning

The viewer provides functions to filter attributes based on their purpose:

```mermaid
graph TB
    Attrs["Attribute List"]
    
    subgraph "Filtering Functions"
        FilterParsing["filter_parsing_attrs<br/>removes internal attrs"]
        FilterPrintable["filter_printable_attributes<br/>keeps user-visible attrs"]
        PartitionPrintable["partition_printable_attributes<br/>separates printable/internal"]
        PartitionDoc["partition_doc_comment_attributes<br/>separates @res.doc"]
    end
    
    Attrs --> FilterParsing
    Attrs --> FilterPrintable
    Attrs --> PartitionPrintable
    Attrs --> PartitionDoc
    
    subgraph "Internal Attributes"
        ResIfLet["@res.iflet"]
        ResBraces["@res.braces"]
        ResAwait["@res.await"]
        ResTemplate["@res.template"]
        ResTernary["@res.ternary"]
    end
    
    FilterParsing -.removes.-> ResIfLet
    FilterParsing -.removes.-> ResBraces
    FilterParsing -.removes.-> ResAwait
    FilterParsing -.removes.-> ResTemplate
    FilterParsing -.removes.-> ResTernary
```

**Internal Attributes**

The compiler uses internal attributes to track parsing decisions:
- `@res.braces` - Marks expressions that had explicit braces
- `@res.ternary` - Marks ternary expressions
- `@res.iflet` - Marks if-let expressions
- `@res.await` - Marks await expressions
- `@res.template` - Marks template literals

These are stripped before code generation or pretty printing.

Sources: [compiler/syntax/src/res_parsetree_viewer.ml:245-259](), [compiler/syntax/src/res_parsetree_viewer.ml:582-599]()

## Locally Abstract Types

The `make_newtypes` and `wrap_type_annotation` functions handle locally abstract type syntax:

```mermaid
graph LR
    Syntax["let f: type t u. t => u => ..."]
    Transform["wrap_type_annotation"]
    Internal["let f = (type t u. x: t) => ..."]
    
    Syntax --> Transform
    Transform --> Internal
    
    subgraph "Transformation Steps"
        ExtractTypes["Extract type variables<br/>[t, u]"]
        CreateNewtypes["Create Pexp_newtype nodes"]
        AddConstraint["Add type constraint<br/>Pexp_constraint"]
        WrapPoly["Wrap in Ptyp_poly"]
    end
    
    Transform --> ExtractTypes
    Transform --> CreateNewtypes
    Transform --> AddConstraint
    Transform --> WrapPoly
```

**Locally Abstract Type Transformation**

The syntax `let f: type t. = (x: t) => ...` is transformed to:
1. Extract type variables `[t]`
2. Create nested `Pexp_newtype` nodes for each type variable
3. Add a type constraint on the body expression
4. Wrap the result type in `Ptyp_poly` with the type variables

Sources: [compiler/syntax/src/res_core.ml:562-585]()

## Integration with Printer

The parsetree viewer and transformation passes integrate tightly with the pretty printer:

```mermaid
graph TB
    AST["Parsed AST"]
    Viewer["Parsetree Viewer<br/>Analyze structure"]
    Decision["Printer Decision"]
    
    subgraph "Viewer Queries"
        IsHuggable["is_huggable_expression<br/>can fit on one line?"]
        IsBinary["is_binary_expression<br/>needs precedence handling?"]
        HasAttrs["has_printable_attributes<br/>needs attribute printing?"]
        NeedsParens["Res_parens checks<br/>needs parentheses?"]
    end
    
    subgraph "Printer Actions"
        Format["Format expression"]
        AddParens["Add parentheses"]
        AddBreaks["Add line breaks"]
        PrintAttrs["Print attributes"]
    end
    
    AST --> Viewer
    Viewer --> IsHuggable
    Viewer --> IsBinary
    Viewer --> HasAttrs
    Viewer --> NeedsParens
    
    IsHuggable --> Decision
    IsBinary --> Decision
    HasAttrs --> Decision
    NeedsParens --> Decision
    
    Decision --> Format
    Decision --> AddParens
    Decision --> AddBreaks
    Decision --> PrintAttrs
```

**Printer Integration Points**

Sources: [compiler/syntax/src/res_printer.ml:1-100](), [compiler/syntax/src/res_parsetree_viewer.ml:286-314]()

---

# Page: Pretty Printer

# Pretty Printer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)
- [yarn.config.cjs](yarn.config.cjs)

</details>



## Purpose and Scope

The Pretty Printer is the ReScript formatter that transforms parsed Abstract Syntax Trees (AST) back into formatted source code. It is responsible for producing well-formatted, readable ReScript code with consistent style, proper indentation, comment preservation, and intelligent line breaking. The pretty printer operates on the Parsetree representation produced by the parser and outputs formatted text.

This document covers the formatting engine itself. For information about the parsing stage that produces the AST, see [Syntax Parser](#3.1). For AST transformation logic, see [AST Processing and Transformation](#3.2).

## Architecture Overview

```mermaid
graph TB
    subgraph "Input"
        AST["Parsetree AST<br/>(from res_parser)"]
        CommentTbl["CommentTable<br/>(comment locations)"]
    end
    
    subgraph "Pretty Printer Core"
        ResPrinter["Res_printer<br/>Main formatting logic"]
        ResDoc["Res_doc<br/>Document model"]
        ResParens["Res_parens<br/>Parenthesization rules"]
        ResParsetreeViewer["Res_parsetree_viewer<br/>AST analysis"]
    end
    
    subgraph "Support Modules"
        ResComment["Res_comment<br/>Comment utilities"]
        ResToken["Res_token<br/>Token representation"]
    end
    
    subgraph "Output"
        FormattedCode["Formatted<br/>ReScript Source"]
    end
    
    AST --> ResPrinter
    CommentTbl --> ResPrinter
    ResPrinter --> ResDoc
    ResPrinter --> ResParens
    ResPrinter --> ResParsetreeViewer
    ResPrinter --> ResComment
    ResPrinter --> ResToken
    ResDoc --> FormattedCode
```

**Sources:** [compiler/syntax/src/res_printer.ml:1-8](), [compiler/syntax/src/res_core.ml:1-9]()

## Core Components

### Main Printer Module

The `Res_printer` module ([compiler/syntax/src/res_printer.ml]()) is the primary formatting engine. It exports functions to print various AST node types and manages the overall formatting process.

| Component | Purpose |
|-----------|---------|
| `default_print_width` | Default line width of 100 characters |
| `print_comments` | Attaches leading and trailing comments to nodes |
| `print_list` / `print_listi` | Formats lists of AST elements with spacing |
| `print_structure` | Formats module-level structure items |
| `print_signature` | Formats interface signature items |
| `print_expression` | Formats expression nodes |
| `print_pattern` | Formats pattern nodes |
| `print_type` | Formats type expressions |

The printer uses a callback style classification system for formatting function calls:

```mermaid
graph LR
    CallbackStyle["callback_style type"]
    
    CallbackStyle --> NoCallback["NoCallback<br/>Regular arrow function"]
    CallbackStyle --> FitsOnOneLine["FitsOnOneLine<br/>Single-line callback"]
    CallbackStyle --> ArgumentsFitOnOneLine["ArgumentsFitOnOneLine<br/>Multi-line callback body"]
```

**Sources:** [compiler/syntax/src/res_printer.ml:8-19](), [compiler/syntax/src/res_printer.ml:10-19]()

### Document Model

The `Res_doc` module provides an intermediate representation for formatted code. Instead of directly producing strings, the printer builds a document structure that can be laid out with intelligent line breaking and indentation.

**Document primitives** used by the printer:
- `Doc.concat` - Combines documents
- `Doc.group` - Allows breaking at soft lines
- `Doc.indent` - Increases indentation
- `Doc.line` / `Doc.soft_line` / `Doc.hard_line` - Line breaking with different policies
- `Doc.if_breaks` - Conditional formatting based on breaking
- `Doc.line_suffix` - Appends content at line end (used for trailing comments)

**Sources:** [compiler/syntax/src/res_printer.ml:1]()

### Comment Handling

The pretty printer preserves all comments from the original source using a `CommentTable` that maps AST locations to comment lists. Comments are categorized as:

| Category | Description |
|----------|-------------|
| **Leading** | Comments before a node |
| **Trailing** | Comments after a node on the same or following lines |
| **Inside** | Comments within empty constructs (empty blocks, files) |

```mermaid
graph TD
    CommentTable["CommentTable<br/>Hashtbl of loc to comments"]
    
    CommentTable --> Leading["Leading comments<br/>printed before node"]
    CommentTable --> Trailing["Trailing comments<br/>printed after node"]
    CommentTable --> Inside["Inside comments<br/>for empty constructs"]
    
    Leading --> SingleLine["Single-line '//'<br/>always on own line"]
    Leading --> MultiLine["Multi-line '/* */'<br/>may inline"]
    
    Trailing --> TrailingSingle["Single-line<br/>line_suffix"]
    Trailing --> TrailingMulti["Multi-line<br/>may inline with space"]
```

Key comment printing functions:
- `print_leading_comment` ([compiler/syntax/src/res_printer.ml:179-210]()) - Formats leading comments with appropriate spacing
- `print_trailing_comment` ([compiler/syntax/src/res_printer.ml:149-177]()) - Formats trailing comments using line suffixes
- `print_comments_inside` ([compiler/syntax/src/res_printer.ml:213-243]()) - Handles comments in empty blocks
- `print_multiline_comment_content` ([compiler/syntax/src/res_printer.ml:96-147]()) - Formats multi-line comment text with star alignment

**Sources:** [compiler/syntax/src/res_printer.ml:50-95](), [compiler/syntax/src/res_printer.ml:96-243]()

### Parenthesization Rules

The `Res_parens` module ([compiler/syntax/src/res_parens.ml]()) determines when parentheses or braces are required around expressions. It defines a `kind` type with three variants:

```ocaml
type kind = Parenthesized | Braced of Location.t | Nothing
```

Different contexts require different parenthesization rules:

| Function | Context | Purpose |
|----------|---------|---------|
| `expr` | General expression | Basic constraint and pack checking |
| `call_expr` | Function call argument | Wraps complex expressions like unary/binary ops |
| `structure_expr` | Module structure item | Handles attributes and constraints |
| `unary_expr_operand` | Unary operator operand | Prevents ambiguous parsing |
| `binary_expr_operand` | Binary operator operand | Handles precedence with `~is_lhs` flag |

The module also contains operator precedence logic to determine when sub-expressions need parentheses in binary operations.

**Sources:** [compiler/syntax/src/res_parens.ml:1-164]()

### AST Viewer Utilities

The `Res_parsetree_viewer` module ([compiler/syntax/src/res_parsetree_viewer.ml]()) provides helper functions to analyze and decompose AST nodes for formatting purposes:

**Key utilities:**
- `arrow_type` - Decomposes arrow types into arguments and return type
- `fun_expr` - Extracts function parameters and body
- `is_huggable_expression` - Determines if expression should "hug" delimiters
- `is_binary_expression` / `is_unary_expression` - Expression classification
- `operator_precedence` - Returns precedence level for operators
- `collect_if_expressions` - Flattens nested if-else chains
- `collect_list_expressions` / `collect_array_expressions` - Extracts list/array elements

**Sources:** [compiler/syntax/src/res_parsetree_viewer.ml:1-43](), [compiler/syntax/src/res_parsetree_viewer.ml:203-237]()

## Formatting Pipeline

The formatting process flows through several stages:

```mermaid
graph TB
    Start["Input: Parsetree AST<br/>+ CommentTable"]
    
    Start --> Analysis["AST Analysis<br/>res_parsetree_viewer"]
    Analysis --> Structure["Determine Structure<br/>lists, sequences, nesting"]
    
    Structure --> NodeFormat["Format Each Node<br/>res_printer"]
    NodeFormat --> Parens["Apply Parenthesization<br/>res_parens"]
    Parens --> Comments["Attach Comments<br/>print_comments"]
    
    Comments --> DocBuild["Build Document<br/>Res_doc primitives"]
    DocBuild --> Layout["Layout Algorithm<br/>line breaking, indentation"]
    
    Layout --> Output["Output: Formatted<br/>String (width=100)"]
    
    style Analysis fill:#e1f5ff
    style DocBuild fill:#e1f5ff
    style Output fill:#fff4e1
```

**Typical formatting sequence for an expression:**

1. **Node Analysis** - Determine expression type and structure using `Res_parsetree_viewer`
2. **Comment Lookup** - Find leading/trailing comments in `CommentTable` for the node's location
3. **Parenthesis Decision** - Use `Res_parens` to determine if wrapping is needed
4. **Document Construction** - Build `Doc.t` structure with proper grouping and indentation
5. **Comment Attachment** - Use `print_comments` to add comment documents
6. **Recursive Formatting** - Recursively format child nodes
7. **Layout** - Convert document to string with intelligent line breaking

**Sources:** [compiler/syntax/src/res_printer.ml:318-383]()

## CLI Integration

The pretty printer is exposed through the Rust-based formatter implementation:

```mermaid
graph LR
    CLI["rescript format<br/>CLI command"]
    RustWrapper["Rust formatter<br/>rewatch/src/format.rs"]
    ResPrinterExec["res_parser executable<br/>calls Res_printer"]
    Output["Formatted files"]
    
    CLI --> RustWrapper
    RustWrapper --> ResPrinterExec
    ResPrinterExec --> Output
```

**Command-line options:**
- `--all` - Format all non-dev files in project (deprecated, now default)
- `--check` - Check if files are formatted without writing
- `--stdin` - Format from standard input
- `--dev` - Include dev-dependencies files

The Rust wrapper was introduced in version 12.0.0-beta.2 and replaced the previous OCaml implementation. The actual formatting logic remains in the OCaml `Res_printer` module.

**Sources:** [CHANGELOG.md:445-446](), [package.json:44-49]()

## Key Implementation Details

### Print Width Configuration

The formatter uses a default print width of 100 characters:

[compiler/syntax/src/res_printer.ml:8]()

This width guides line-breaking decisions throughout the formatting process. The document model attempts to keep lines under this width when possible, breaking at soft line points when necessary.

### Callback Style Classification

Function calls with callback arguments receive special formatting based on the `callback_style` type:

| Style | Description | Example Format |
|-------|-------------|----------------|
| `NoCallback` | Regular function, no special treatment | `let f = x => x + 1` |
| `FitsOnOneLine` | Callback fits on one line | `map(foo, (a, b) => toList(a))` |
| `ArgumentsFitOnOneLine` | Args on one line, body breaks | `map(longArg, (a) =>`<br/>`  expression`<br/>`)` |

**Sources:** [compiler/syntax/src/res_printer.ml:10-19]()

### Comment Preservation Strategy

Comments are preserved by:

1. **Collection Phase** - Parser populates `CommentTable` with all comment locations
2. **Association** - Comments linked to nearest AST node via leading/trailing/inside categories
3. **Formatting Phase** - `print_comments` wraps each node's document with comment documents
4. **Removal from Table** - Comments removed after printing to prevent duplication

Single-line comments (`//`) always force line breaks, while multi-line comments (`/* */`) may inline if space permits.

**Sources:** [compiler/syntax/src/res_printer.ml:50-317]()

### Special Cases

**JSX Formatting:**
The printer handles JSX elements with special logic for:
- Self-closing tags vs. tags with children
- Attribute formatting and breaking
- Proper indentation of nested elements
- Fragment syntax

**Attribute Filtering:**
The printer filters out internal parsing attributes that shouldn't appear in output:
- `res.braces` - Marks braced expressions
- `res.ternary` - Marks ternary expressions
- `res.await` - Marks await expressions
- `res.template` - Marks template literals

These are removed via `filter_parsing_attrs` before printing.

**Sources:** [compiler/syntax/src/res_parsetree_viewer.ml:245-259]()

### Identifier Escaping

The printer handles exotic identifiers (keywords, special characters) by escaping them:

| Classification | Syntax |
|----------------|--------|
| `NormalIdent` | No escaping: `myValue` |
| `ExoticIdent` | Escaped: `\\"value-name\\"` |
| `UppercaseExoticIdent` | Uppercase exotic: `\\"Type\\"` |

Polymorphic variant identifiers have lighter escaping rules, using quotes directly: `#"ease-in"` for exotic cases, `#644` for numeric variants.

**Sources:** [compiler/syntax/src/res_printer.ml:397-467]()

### Roundtrip Testing

The formatter includes roundtrip tests to ensure idempotency - formatting already-formatted code should produce no changes. Test infrastructure:

- Tests located in `tests/syntax_tests/data/idempotency/` and `tests/syntax_tests/data/printer/`
- Script `scripts/test_syntax.sh` runs three-pass tests
- Pass 1: Original → AST1 + Text1
- Pass 2: Text1 → AST2 + Text2  
- Pass 3: Text2 → AST3
- Validates AST2 = AST3 (idempotency) and Text1 = Text2 (text stability)

**Sources:** [scripts/test_syntax.sh:73-124](), [CHANGELOG.md:45]()

---

# Page: JSX Transformation

# JSX Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)
- [yarn.config.cjs](yarn.config.cjs)

</details>



## Purpose and Scope

This document describes the JSX transformation system in the ReScript compiler, which converts JSX syntax into function calls and generates type-safe props interfaces. The transformation is implemented in the frontend processing layer and operates on the Abstract Syntax Tree (AST) after parsing.

For information about syntax parsing, see [Syntax Parser](#3.1). For AST manipulation utilities, see [AST Processing and Transformation](#3.2).

## System Architecture

The JSX transformation system operates as part of the compiler's frontend pipeline, processing JSX expressions and component declarations after the parser produces the AST but before code generation.

```mermaid
graph TB
    subgraph "Input"
        JSXSource["JSX Source Code<br/>Component definitions<br/>JSX elements"]
    end
    
    subgraph "Parsing"
        Parser["res_parser<br/>Parses JSX syntax"]
        AST["Parsetree<br/>AST with JSX nodes"]
    end
    
    subgraph "JSX Transformation"
        ComponentDetect["Component Detection<br/>@react.component attribute"]
        PropsGen["Props Type Generation<br/>make_props_record_type"]
        FuncTransform["Function Transformation<br/>recursively_transform_named_args_for_make"]
        JSXElemTransform["JSX Element Transformation<br/>Transform to function calls"]
        PreserveMode["JSX Preserve Mode<br/>-bs-jsx-preserve flag"]
    end
    
    subgraph "Output"
        TransformedAST["Transformed AST<br/>Function calls + types"]
        JSOutput["JavaScript Output<br/>React.createElement calls"]
    end
    
    JSXSource --> Parser
    Parser --> AST
    AST --> ComponentDetect
    ComponentDetect --> PropsGen
    ComponentDetect --> FuncTransform
    AST --> JSXElemTransform
    PropsGen --> TransformedAST
    FuncTransform --> TransformedAST
    JSXElemTransform --> TransformedAST
    PreserveMode -.-> JSXElemTransform
    TransformedAST --> JSOutput
```

**Diagram: JSX Transformation Pipeline**

Sources: [compiler/syntax/src/jsx_v4.ml:1-680](), [CHANGELOG.md:624]()

## Component Detection and Processing

Components are identified by the `@react.component` attribute on function bindings. The transformation extracts function parameters, generates props types, and restructures the component definition.

```mermaid
graph LR
    subgraph "Component Input"
        AttrCheck["Check for @react.component<br/>or @jsx.component attribute"]
        FnBinding["Function Binding<br/>let make = ..."]
    end
    
    subgraph "Parameter Extraction"
        ExtractParams["recursively_transform_named_args_for_make<br/>Extract labeled parameters"]
        TypeParams["Collect type parameters<br/>newtype declarations"]
        OptionalCheck["Identify optional parameters<br/>Optional label"]
    end
    
    subgraph "Props Type Generation"
        PropsName["Generate props name<br/>make_module_name"]
        LabelDecls["Create label declarations<br/>make_label_decls"]
        TypeDecl["Generate type declaration<br/>type props<'a,'b> = {...}"]
    end
    
    subgraph "Function Transformation"
        NewBinding["Create new binding<br/>make_new_binding"]
        ComponentWrapper["Wrap with component logic"]
    end
    
    AttrCheck --> FnBinding
    FnBinding --> ExtractParams
    ExtractParams --> TypeParams
    ExtractParams --> OptionalCheck
    OptionalCheck --> PropsName
    PropsName --> LabelDecls
    LabelDecls --> TypeDecl
    TypeDecl --> NewBinding
    NewBinding --> ComponentWrapper
```

**Diagram: Component Detection and Transformation Flow**

The transformation uses specific functions to process component declarations:

| Function | Purpose | Location |
|----------|---------|----------|
| `other_attrs_pure` | Filters component attributes | [compiler/syntax/src/jsx_v4.ml:53-58]() |
| `get_fn_name` | Extracts function name from binding | [compiler/syntax/src/jsx_v4.ml:61-67]() |
| `recursively_transform_named_args_for_make` | Extracts function parameters | [compiler/syntax/src/jsx_v4.ml:248-343]() |
| `make_module_name` | Constructs component module name | [compiler/syntax/src/jsx_v4.ml:98-109]() |

Sources: [compiler/syntax/src/jsx_v4.ml:52-109](), [compiler/syntax/src/jsx_v4.ml:248-343]()

## Props Type Generation

The JSX transformation generates a typed props record for each component, including handling optional parameters, type variables, and special props like `key` and `ref`.

```mermaid
graph TB
    subgraph "Parameter Analysis"
        ParamList["List of function parameters<br/>named_type_list"]
        OptionalFlag["is_optional flag"]
        Label["Parameter label"]
        InteriorType["Parameter type"]
    end
    
    subgraph "Type Parameter Processing"
        TVarGen["make_props_type_params_tvar<br/>Generate type variables"]
        OptionStrip["strip_option<br/>Remove explicit option type"]
        NullableStrip["strip_js_nullable<br/>Handle Js.Nullable.t"]
    end
    
    subgraph "Record Field Generation"
        LabelDecl["make_label_decls<br/>Create record fields"]
        DupCheck["check_duplicated_label<br/>Validate uniqueness"]
        FieldAttrs["Preserve field attributes"]
    end
    
    subgraph "Type Declaration"
        TypeDecl["make_type_decls<br/>Generate type props<...>"]
        Params["Type parameters<br/>'id, 'className, ..."]
        RecordKind["Ptype_record<br/>Record type kind"]
    end
    
    ParamList --> OptionalFlag
    ParamList --> Label
    ParamList --> InteriorType
    OptionalFlag --> TVarGen
    InteriorType --> OptionStrip
    InteriorType --> NullableStrip
    TVarGen --> Params
    Label --> LabelDecl
    LabelDecl --> DupCheck
    DupCheck --> FieldAttrs
    FieldAttrs --> RecordKind
    Params --> TypeDecl
    RecordKind --> TypeDecl
```

**Diagram: Props Type Generation Process**

### Type Parameter Handling

Type parameters are generated for each non-`key` prop using the `safe_type_from_value` function, which creates type variables like `'id`, `'name`, etc.

```mermaid
graph LR
    Input["Parameter label<br/>~name, ~id, ~children"]
    
    SafeType["safe_type_from_value<br/>Generate 'name, 'id, 'children"]
    
    KeyFilter["Filter out key<br/>key is not a type param"]
    
    RefHandling["Handle ref specially<br/>Use 'ref or explicit type"]
    
    OptionalHandling["Handle optional<br/>Strip explicit option if needed"]
    
    Output["Type parameters<br/>('name, 'id, 'children)"]
    
    Input --> KeyFilter
    KeyFilter --> SafeType
    SafeType --> RefHandling
    RefHandling --> OptionalHandling
    OptionalHandling --> Output
```

**Diagram: Type Parameter Generation**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `make_props_type_params_tvar` | Generate type variable names | `named_type_list` | `core_type list` |
| `make_props_type_params` | Generate actual type parameters | `named_type_list` | `core_type list` |
| `safe_type_from_value` | Convert label to type var name | `arg_label` | `string` |
| `strip_option` | Remove explicit option wrapper | `core_type` | `core_type option` |
| `strip_js_nullable` | Remove Js.Nullable.t wrapper | `core_type` | `core_type option` |

Sources: [compiler/syntax/src/jsx_v4.ml:37-40](), [compiler/syntax/src/jsx_v4.ml:113-164](), [compiler/syntax/src/jsx_v4.ml:166-208]()

## Special Props Handling

The JSX transformation handles `key`, `ref`, and `children` props with special logic.

### Key Prop

The `key` prop is filtered out during type generation and not included in the props type parameters or record fields, as it's handled separately by React.

### Ref Prop

The `ref` prop receives special treatment:
- In `forwardRef` components, it's made optional
- Type is `Js.Nullable.t<'ref>` or an explicit annotation
- Can be stripped of `Js.Nullable.t` wrapper in certain contexts

```mermaid
graph TB
    RefParam["ref parameter detected"]
    
    CheckContext{"Is forwardRef?"}
    
    MakeOptional["Convert to Optional label<br/>Optional {txt='ref'}"]
    
    CheckType{"Has explicit type?"}
    
    UseExplicit["Use explicit type annotation"]
    
    UseRefTypeVar["Use ref_type_var<br/>Typ.var ~loc 'ref'"]
    
    StripNullable{"Strip Js.Nullable.t?<br/>if strip_explicit_js_nullable_of_ref"}
    
    Output["Final ref type"]
    
    RefParam --> CheckContext
    CheckContext -->|Yes| MakeOptional
    CheckContext -->|No| CheckType
    MakeOptional --> CheckType
    CheckType -->|Yes| UseExplicit
    CheckType -->|No| UseRefTypeVar
    UseExplicit --> StripNullable
    UseRefTypeVar --> StripNullable
    StripNullable --> Output
```

**Diagram: Ref Prop Handling Logic**

Sources: [compiler/syntax/src/jsx_v4.ml:42-47](), [compiler/syntax/src/jsx_v4.ml:316-331](), [compiler/syntax/src/jsx_v4.ml:148-159]()

### Children Handling

The `children` prop is no longer supported as a spread operation:

```mermaid
graph LR
    ChildrenSpread["Children spread syntax<br/>...children"]
    
    Error["Error: Spreading JSX children<br/>is no longer supported"]
    
    Alternative["Use explicit children prop<br/>~children"]
    
    ChildrenSpread --> Error
    Error -.Suggestion.-> Alternative
```

**Diagram: Children Spread Deprecation**

Sources: [CHANGELOG.md:234](), [compiler/syntax/src/res_core.ml:208-209]()

## JSX Element Transformation

JSX elements `<Component prop={value} />` are transformed into function calls with props objects or direct calls depending on the configuration.

```mermaid
graph TB
    subgraph "JSX Element"
        Element["<Component<br/>  prop1={v1}<br/>  prop2={v2}<br/>/>"]
        SelfClosing["Self-closing or<br/>with children"]
    end
    
    subgraph "Transformation Decision"
        PreserveCheck{"jsx.preserve mode?"}
        KeepJSX["Keep JSX syntax<br/>for external tooling"]
        Transform["Transform to<br/>function call"]
    end
    
    subgraph "Function Call Generation"
        ComponentRef["Component identifier<br/>Module.make"]
        PropsObject["Props object<br/>{prop1: v1, prop2: v2}"]
        DirectCall["Direct function call<br/>Module.make({prop1: v1})"]
    end
    
    subgraph "Output"
        JSXPreserved["Preserved JSX<br/>for React JSX transform"]
        TransformedCall["Transformed call<br/>Component.make(props)"]
    end
    
    Element --> SelfClosing
    SelfClosing --> PreserveCheck
    PreserveCheck -->|Yes| KeepJSX
    PreserveCheck -->|No| Transform
    KeepJSX --> JSXPreserved
    Transform --> ComponentRef
    Transform --> PropsObject
    ComponentRef --> DirectCall
    PropsObject --> DirectCall
    DirectCall --> TransformedCall
```

**Diagram: JSX Element to Function Call Transformation**

Sources: [compiler/syntax/src/jsx_v4.ml:1-680](), [CHANGELOG.md:624]()

## JSX Preserve Mode

JSX preserve mode (`-bs-jsx-preserve` flag) prevents transformation of JSX elements, allowing external tools to handle JSX transformation.

```mermaid
graph LR
    subgraph "Configuration"
        Config["rescript.json<br/>jsx: { version: 4 }"]
        Flag["bsc-flags:<br/>-bs-jsx-preserve"]
    end
    
    subgraph "Processing"
        Parser["res_parser<br/>Parse JSX syntax"]
        JSXNode["Pexp_jsx_element<br/>AST node"]
        PreserveCheck{"Preserve mode?"}
        Transform["jsx_v4<br/>Transform to calls"]
        KeepJSX["Keep JSX in AST"]
    end
    
    subgraph "Output"
        JSXOutput["JSX preserved in output<br/>for external transform"]
        CallOutput["Function call output<br/>React.createElement"]
    end
    
    Config --> Flag
    Flag --> Parser
    Parser --> JSXNode
    JSXNode --> PreserveCheck
    PreserveCheck -->|No| Transform
    PreserveCheck -->|Yes| KeepJSX
    Transform --> CallOutput
    KeepJSX --> JSXOutput
```

**Diagram: JSX Preserve Mode Flow**

The preserve mode is enabled by adding `"-bs-jsx-preserve"` to `bsc-flags` in `rescript.json`. This requires `"jsx": { "version": 4 }` configuration.

Sources: [CHANGELOG.md:624](), [compiler/syntax/src/jsx_v4.ml:1-15]()

## Component Signature Generation

The transformation also handles signature files (`.resi`) by generating appropriate type declarations for components.

```mermaid
graph TB
    subgraph "Signature Input"
        SigItem["Signature item<br/>val make: ..."]
        ComponentAttr["@react.component<br/>attribute"]
    end
    
    subgraph "Type Analysis"
        ExtractParams["Extract parameter types<br/>from function type"]
        AnalyzeOptional["Identify optional parameters"]
        ExtractConstraints["Extract type constraints"]
    end
    
    subgraph "Props Type for Sig"
        PropsTypeSig["make_props_record_type_sig<br/>Generate props type"]
        TypeParams["Type parameters<br/>for props<'a,'b>"]
        RecordFields["Record field declarations"]
    end
    
    subgraph "Signature Output"
        PropsTypeDecl["type props<...> = {...}"]
        MakeDecl["val make:<br/>React.componentLike<props<...>>"]
    end
    
    SigItem --> ComponentAttr
    ComponentAttr --> ExtractParams
    ExtractParams --> AnalyzeOptional
    ExtractParams --> ExtractConstraints
    AnalyzeOptional --> PropsTypeSig
    ExtractConstraints --> TypeParams
    PropsTypeSig --> PropsTypeDecl
    PropsTypeDecl --> MakeDecl
    TypeParams --> RecordFields
    RecordFields --> PropsTypeDecl
```

**Diagram: Component Signature Generation**

Sources: [compiler/syntax/src/jsx_v4.ml:235-246]()

## External Component Declaration

External components use `external` declarations with `@react.component` to bind to JavaScript React components.

```mermaid
graph TB
    subgraph "External Declaration"
        ExternalDecl["external make:<br/>~prop: type => element"]
        ModuleAttr["@module attribute<br/>Specify JS module"]
        ComponentAttr["@react.component attribute"]
    end
    
    subgraph "Processing"
        ExternalFlag["external_ = true"]
        PropsGen["Generate props type<br/>with @live attribute"]
        TypeGen["Generate componentLike type"]
    end
    
    subgraph "Output"
        LivePropsType["@live type props<...><br/>Prevent dead code elimination"]
        ExternalBinding["External binding<br/>to JS module"]
    end
    
    ExternalDecl --> ModuleAttr
    ExternalDecl --> ComponentAttr
    ComponentAttr --> ExternalFlag
    ExternalFlag --> PropsGen
    ModuleAttr --> TypeGen
    PropsGen --> LivePropsType
    TypeGen --> ExternalBinding
    LivePropsType --> ExternalBinding
```

**Diagram: External Component Processing**

External components receive a `@live` attribute on their props type to prevent dead code elimination warnings, since props are typically constructed by the JSX transformation.

Sources: [compiler/syntax/src/jsx_v4.ml:216-218](), [compiler/syntax/src/jsx_v4.ml:223-232]()

## Module Name Construction

Component module names are constructed from the file name, nested modules, and function name using a specific naming convention.

```mermaid
graph LR
    subgraph "Input Components"
        FileName["File name<br/>MyComponent.res"]
        NestedModules["Nested modules<br/>[Utils, Helpers]"]
        FnName["Function name<br/>make"]
    end
    
    subgraph "Name Construction"
        Capitalize["String.capitalize_ascii<br/>Capitalize file name"]
        Reverse["List.rev<br/>Reverse nested modules"]
        Concatenate["String.concat $<br/>Join with $ separator"]
    end
    
    subgraph "Output"
        ModuleName["Module name<br/>MyComponent$Helpers$Utils$make"]
        SimpleName["Or simplified<br/>MyComponent$Helpers$Utils"]
    end
    
    FileName --> Capitalize
    NestedModules --> Reverse
    FnName -.-> Concatenate
    Capitalize --> Concatenate
    Reverse --> Concatenate
    Concatenate --> ModuleName
    Concatenate --> SimpleName
```

**Diagram: Module Name Construction Logic**

The `make_module_name` function constructs fully qualified component names by combining:
1. File name (capitalized)
2. Nested module path (reversed)
3. Function name (if not "make")

Components are separated by `$` characters: `FileName$Module2$Module1$functionName`

Sources: [compiler/syntax/src/jsx_v4.ml:98-109]()

## Integration with Parser and Printer

The JSX transformation integrates with the parser and printer to maintain round-trip correctness.

```mermaid
graph TB
    subgraph "Parser Integration"
        ResParser["res_parser<br/>Parse JSX syntax"]
        JSXAttr["Detect @react.component"]
        ParseJSX["Parse JSX elements<br/>Pexp_jsx_element"]
    end
    
    subgraph "JSX Transformation"
        ComponentTransform["Transform components<br/>jsx_v4.ml"]
        ElementTransform["Transform elements<br/>to function calls"]
    end
    
    subgraph "Printer Integration"
        ResPrinter["res_printer<br/>Print transformed AST"]
        JSXPrint["Print JSX elements<br/>or function calls"]
    end
    
    subgraph "AST Viewer"
        ParsetreeViewer["res_parsetree_viewer<br/>Analyze AST structure"]
        ProcessBraces["process_braces_attr<br/>Handle braces"]
    end
    
    ResParser --> JSXAttr
    ResParser --> ParseJSX
    JSXAttr --> ComponentTransform
    ParseJSX --> ElementTransform
    ComponentTransform --> ResPrinter
    ElementTransform --> ResPrinter
    ResPrinter --> JSXPrint
    ParsetreeViewer --> JSXPrint
    ParsetreeViewer --> ProcessBraces
```

**Diagram: JSX Integration with Parser and Printer**

The transformation maintains bidirectional compatibility:
- Parser creates JSX AST nodes from source
- Transformation converts JSX to function calls
- Printer can output either JSX syntax or function calls
- AST viewer utilities help analyze JSX structure

Sources: [compiler/syntax/src/res_core.ml:1-9](), [compiler/syntax/src/res_printer.ml:1-8](), [compiler/syntax/src/res_parsetree_viewer.ml:1-20]()

## Configuration and Flags

JSX transformation behavior is controlled through configuration in `rescript.json` and compiler flags.

| Configuration | Purpose | Values |
|---------------|---------|--------|
| `jsx.version` | JSX transform version | `4` (current) |
| `jsx.module` | Module for JSX runtime | Default: `"React"` |
| `-bs-jsx-preserve` | Preserve JSX syntax | Flag presence enables |
| `@react.component` | Mark component | Attribute on binding |
| `@jsx.component` | Alternative marker | Attribute on binding |

The JSX module can be customized to use different React-like libraries by changing the `module` field in the JSX configuration.

```mermaid
graph LR
    Config["rescript.json"]
    
    JSXConfig["jsx: {<br/>  version: 4,<br/>  module: 'React'<br/>}"]
    
    BSCFlags["bsc-flags:<br/>[-bs-jsx-preserve]"]
    
    ModuleAccess["module_access_name<br/>Generate Qualified.Name"]
    
    ElementType["jsx_element_type<br/>React.element"]
    
    Config --> JSXConfig
    Config --> BSCFlags
    JSXConfig --> ModuleAccess
    ModuleAccess --> ElementType
```

**Diagram: JSX Configuration Flow**

Sources: [compiler/syntax/src/jsx_v4.ml:7-10](), [compiler/syntax/src/jsx_v4.ml:49-50](), [CHANGELOG.md:624]()

---

# Page: External Declarations and JS Interop

# External Declarations and JS Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/core/lam_compile_external_call.ml](compiler/core/lam_compile_external_call.ml)
- [compiler/frontend/ast_core_type.ml](compiler/frontend/ast_core_type.ml)
- [compiler/frontend/ast_core_type.mli](compiler/frontend/ast_core_type.mli)
- [compiler/frontend/ast_derive_abstract.ml](compiler/frontend/ast_derive_abstract.ml)
- [compiler/frontend/ast_derive_js_mapper.ml](compiler/frontend/ast_derive_js_mapper.ml)
- [compiler/frontend/ast_derive_projector.ml](compiler/frontend/ast_derive_projector.ml)
- [compiler/frontend/ast_exp_handle_external.ml](compiler/frontend/ast_exp_handle_external.ml)
- [compiler/frontend/ast_external_process.ml](compiler/frontend/ast_external_process.ml)
- [compiler/frontend/ast_typ_uncurry.ml](compiler/frontend/ast_typ_uncurry.ml)
- [compiler/ml/ast_uncurried.ml](compiler/ml/ast_uncurried.ml)
- [compiler/syntax/src/jsx_v4.ml](compiler/syntax/src/jsx_v4.ml)
- [compiler/syntax/src/res_core.ml](compiler/syntax/src/res_core.ml)
- [compiler/syntax/src/res_parens.ml](compiler/syntax/src/res_parens.ml)
- [compiler/syntax/src/res_parsetree_viewer.ml](compiler/syntax/src/res_parsetree_viewer.ml)
- [compiler/syntax/src/res_parsetree_viewer.mli](compiler/syntax/src/res_parsetree_viewer.mli)
- [compiler/syntax/src/res_printer.ml](compiler/syntax/src/res_printer.ml)
- [scripts/test_syntax.sh](scripts/test_syntax.sh)
- [tests/build_tests/super_errors/expected/get_unit_arg.res.expected](tests/build_tests/super_errors/expected/get_unit_arg.res.expected)
- [tests/build_tests/super_errors/fixtures/get_unit_arg.res](tests/build_tests/super_errors/fixtures/get_unit_arg.res)
- [tests/syntax_tests/data/printer/expr/expected/callback.res.txt](tests/syntax_tests/data/printer/expr/expected/callback.res.txt)
- [tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt](tests/syntax_tests/data/printer/expr/expected/underscoreApply.res.txt)
- [tests/syntax_tests/data/printer/expr/underscoreApply.res](tests/syntax_tests/data/printer/expr/underscoreApply.res)
- [tests/tests/src/AsInUncurriedExternals.mjs](tests/tests/src/AsInUncurriedExternals.mjs)
- [tests/tests/src/AsInUncurriedExternals.res](tests/tests/src/AsInUncurriedExternals.res)

</details>



## Purpose and Scope

This document describes the system that processes external declarations in ReScript, which provide the Foreign Function Interface (FFI) mechanism for interoperating with JavaScript code. External declarations allow ReScript code to bind to JavaScript functions, values, modules, and APIs using special attributes that control how the bindings are generated.

This covers:
- The `ast_external_process` module that processes FFI attributes
- Parsing and validation of external declarations
- Type refinement for arguments and return values
- Attribute-based configuration of JavaScript interop patterns

For information about JSX transformation (which also involves external JavaScript interop), see [JSX Transformation](#3.4). For general AST processing, see [AST Processing and Transformation](#3.2).

## External Declaration Processing Overview

External declarations are processed through several stages during compilation, transforming ReScript's type-safe external declarations into JavaScript FFI calls.

```mermaid
graph TB
    Source["ReScript Source<br/><code>external foo: int => string = &quot;myFn&quot;</code>"]
    Parse["res_parser<br/>Parse external declaration"]
    Extract["ast_external_process<br/>parse_external_attributes"]
    Refine["refine_arg_type<br/>Process argument types"]
    Validate["Attribute Validation<br/>check constraints"]
    Generate["Lam_compile_external_call<br/>Generate JS FFI code"]
    Output["JavaScript Output<br/><code>myFn(arg)</code>"]
    
    Source --> Parse
    Parse --> Extract
    Extract --> Refine
    Refine --> Validate
    Validate --> Generate
    Generate --> Output
    
    Extract -.->|"reads"| Attrs["FFI Attributes<br/>@val, @module, @send, etc."]
    Refine -.->|"uses"| TypeSpec["External_arg_spec<br/>attribute specifications"]
```

**External Declaration Processing Pipeline**

Sources: [compiler/frontend/ast_external_process.ml:1-400](), [compiler/syntax/src/res_core.ml:212-214]()

## Core External Descriptor Structure

The `external_desc` record encapsulates all FFI configuration extracted from attributes on an external declaration.

```mermaid
graph LR
    subgraph external_desc_structure["external_desc Record"]
        direction TB
        ValName["val_name<br/>Direct value binding"]
        ModName["external_module_name<br/>Import from module"]
        ModAsVal["module_as_val<br/>Module as value"]
        Send["val_send<br/>Method call"]
        Index["get_index / set_index<br/>Array/object indexing"]
        Obj["mk_obj<br/>Object creation"]
        RetWrap["return_wrapper<br/>Return value handling"]
    end
    
    Parsing["parse_external_attributes"] -->|"builds"| external_desc_structure
    external_desc_structure -->|"used by"| CodeGen["Code Generation"]
```

**External Descriptor Data Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `val_name` | `bundle_source option` | Name for direct value binding (`@val`) |
| `external_module_name` | `external_module_name option` | Module to import from (`@module`) |
| `module_as_val` | `external_module_name option` | Treat entire module as value |
| `val_send` | `bundle_source option` | Method name for send pattern (`@send`) |
| `splice` | `bool` | Variadic/spread arguments |
| `scopes` | `string list` | Nested property access (`@scope`) |
| `set_index` / `get_index` | `bool` | Array/object indexing operations |
| `new_name` | `bundle_source option` | Constructor call (`@new`) |
| `call_name` | `bundle_source option` | Function call with args |
| `set_name` / `get_name` | `bundle_source option` | Property setter/getter |
| `mk_obj` | `bool` | Object literal creation (`@obj`) |
| `return_wrapper` | `return_wrapper` | Return value transformation |
| `tagged_template` | `bool` | Tagged template literal |

Sources: [compiler/frontend/ast_external_process.ml:152-189]()

## FFI Attribute Processing

The `parse_external_attributes` function extracts and validates FFI attributes from external declarations, building the `external_desc` configuration.

```mermaid
graph TB
    Input["External Declaration<br/>with attributes"]
    Parse["parse_external_attributes"]
    
    subgraph attribute_handlers["Attribute Handlers"]
        direction TB
        Val["@val → val_name"]
        Module["@module → external_module_name"]
        Scope["@scope → scopes list"]
        Send["@send → val_send"]
        Get["@get → get_name"]
        Set["@set → set_name"]
        New["@new → new_name"]
        GetIdx["@get_index → get_index"]
        SetIdx["@set_index → set_index"]
        Obj["@obj → mk_obj"]
        Return["@return → return_wrapper"]
        Variadic["@variadic → splice"]
        TaggedTmpl["@taggedTemplate → tagged_template"]
    end
    
    Input --> Parse
    Parse --> attribute_handlers
    attribute_handlers --> Output["external_desc record"]
    
    Parse -->|"validates"| Constraints["Attribute Constraints<br/>- empty name for @get_index/@set_index<br/>- valid @return modes<br/>- module import format"]
```

**FFI Attribute Processing**

Sources: [compiler/frontend/ast_external_process.ml:200-389]()

### Major FFI Attributes

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `@val` | Bind to global JavaScript value | `external setTimeout: (unit => unit, int) => unit = "setTimeout"` |
| `@module` | Import from JavaScript module | `@module("path") external resolve: string => string = "resolve"` |
| `@scope` | Access nested properties | `@scope("Math") @val external floor: float => int = "floor"` |
| `@send` | Call method on object | `@send external push: (array<'a>, 'a) => unit = "push"` |
| `@get` / `@set` | Property getter/setter | `@get external length: array<'a> => int = "length"` |
| `@new` | Constructor call | `@new external makeDate: unit => date = "Date"` |
| `@obj` | Create object literal | `@obj external point: (~x: int, ~y: int) => point = ""` |
| `@get_index` / `@set_index` | Array/object indexing | `@get_index external get: (dict<'a>, string) => 'a = ""` |
| `@return` | Transform return value | `@return(nullable) external querySelector: string => option<element> = "querySelector"` |
| `@variadic` | Variadic arguments | `@variadic external max: array<int> => int = "Math.max"` |

Sources: [compiler/frontend/ast_external_process.ml:239-384]()

## Argument Type Processing

External arguments can have special attributes that control their runtime representation and validation.

```mermaid
graph TB
    ArgType["Argument Type<br/>Parsetree.core_type"]
    
    subgraph type_processing["Type Processing"]
        direction TB
        CheckAny["Check for Ptyp_any"]
        CheckAttr["Check type attributes"]
        
        subgraph special_attrs["Special Type Attributes"]
            String["@string<br/>Polyvar to string"]
            Int["@int<br/>Polyvar to int"]
            Unwrap["@unwrap<br/>Unwrap single-constructor variants"]
            As["@as<br/>Constant argument"]
        end
    end
    
    Result["External_arg_spec.attr<br/>- String / Int<br/>- Unwrap<br/>- Arg_cst<br/>- Ignore<br/>- Nothing"]
    
    ArgType --> type_processing
    CheckAny --> CheckAttr
    CheckAttr --> special_attrs
    type_processing --> Result
    
    RefineArg["refine_arg_type"] -->|"calls"| type_processing
    RefineObj["refine_obj_arg_type"] -->|"calls"| type_processing
```

**Argument Type Refinement Pipeline**

The type refinement functions transform ReScript type annotations into runtime specifications:

- **`refine_arg_type`**: Processes regular function arguments, converting polymorphic variants with `@string` or `@int` into appropriate runtime representations
- **`refine_obj_arg_type`**: Processes arguments in `@obj` declarations, requiring explicit `@as` for `_` types
- **`get_opt_arg_type`**: Handles optional arguments, disallowing `_` types

Sources: [compiler/frontend/ast_external_process.ml:39-134]()

### Type Attribute Examples

```mermaid
graph LR
    subgraph polyvar_string["Polymorphic Variant with @string"]
        PolyDef["type color =<br/>| #red<br/>| #green<br/>| #blue"]
        PolyExt["external setColor:<br/>[#red | #green | #blue] @string<br/>=> unit = &quot;setColor&quot;"]
        PolyGen["Generated:<br/>String mapping"]
    end
    
    subgraph as_constant["@as Constant"]
        AsExt["external makeOpts:<br/>~mode: @as(json`true`) _<br/>=> opts = &quot;&quot;"]
        AsGen["Generated:<br/>Constant value injected"]
    end
    
    PolyDef --> PolyExt
    PolyExt --> PolyGen
    AsExt --> AsGen
```

**Type Attribute Usage Patterns**

Sources: [compiler/frontend/ast_external_process.ml:46-93](), [tests/tests/src/AsInUncurriedExternals.res:1-21]()

## Module Import and Scoping

External declarations can import from JavaScript modules with sophisticated import control including import attributes.

```mermaid
graph TB
    subgraph module_import["Module Import Structure"]
        direction TB
        Basic["Basic Import<br/>@module(&quot;lodash&quot;)"]
        WithBind["Import with Binding<br/>@module(&quot;react&quot;, &quot;useState&quot;)"]
        WithAttrs["Import with Attributes<br/>@module({from: &quot;data.json&quot;, with: {type_: &quot;json&quot;}})"]
        Scope["Scoped Access<br/>@scope(&quot;Math&quot;) @scope(&quot;Random&quot;)"]
    end
    
    Parser["parse_external_attributes"]
    
    subgraph external_module_name_struct["external_module_name"]
        Bundle["bundle: string<br/>Module path"]
        BindName["module_bind_name<br/>Binding name hint"]
        ImportAttrs["import_attributes<br/>Key-value pairs"]
    end
    
    module_import --> Parser
    Parser --> external_module_name_struct
    external_module_name_struct -->|"used by"| CodeGen["lam_compile_external_call<br/>external_var"]
```

**Module Import Configuration**

### Import Attributes for JSON/CSS Modules

Import attributes (formerly "assertions") allow specifying metadata about imports:

```
@module({from: "data.json", with: {type_: "json"}})
external data: dataType = "default"
```

The `with` field creates a hashtable of import attributes that are passed through to the JavaScript module system.

Sources: [compiler/frontend/ast_external_process.ml:249-312](), [compiler/core/lam_compile_external_call.ml:40-47]()

## Return Value Handling

The `@return` attribute controls how return values from JavaScript are transformed into ReScript types.

```mermaid
graph LR
    subgraph return_modes["Return Wrapper Modes"]
        direction TB
        Unset["Return_unset<br/>Default"]
        Identity["Return_identity<br/>@return(identity)<br/>No transformation"]
        NullOpt["Return_null_to_opt<br/>@return(null_to_opt)<br/>null → None"]
        NullUndefOpt["Return_null_undefined_to_opt<br/>@return(nullable)<br/>null|undefined → None"]
        UnitReplace["Return_replaced_with_unit<br/>Auto for unit return"]
    end
    
    RetAttr["@return attribute"] --> Parse["parse_external_attributes"]
    Parse --> return_modes
    return_modes --> Check["check_return_wrapper<br/>Validate against result type"]
    Check --> CodeGen["Code generation<br/>Apply transformation"]
```

**Return Value Wrapper Types**

The return wrapper is validated against the actual return type to ensure correctness:

- `Return_null_to_opt` and `Return_null_undefined_to_opt` require the return type to be `option<'a>`
- `Return_replaced_with_unit` is automatically applied when return type is `unit`

Sources: [compiler/frontend/ast_external_process.ml:191-196](), [compiler/frontend/ast_external_process.ml:390-399]()

## Object Creation Pattern (@obj)

The `@obj` attribute enables type-safe JavaScript object literal creation with labeled arguments transformed into object properties.

```mermaid
graph TB
    ObjExt["@obj external makePoint:<br/>  (~x: int, ~y: int, unit)<br/>  => point = &quot;&quot;"]
    
    subgraph obj_processing["@obj Processing"]
        direction TB
        Parse["parse_external_attributes<br/>sets mk_obj = true"]
        ArgProcess["Process labeled arguments"]
        AsAttr["Extract @as attributes<br/>for property names"]
        ObjType["Construct object type"]
    end
    
    Result["Generated Code:<br/>{x: value, y: value}"]
    
    ObjExt --> obj_processing
    obj_processing --> Result
    
    Note["Note: @obj externals have<br/>empty primitive string"]
```

**@obj Pattern Processing**

Key characteristics:
- The primitive name must be an empty string
- All arguments become object properties
- Label names become property names (or use `@as` for different names)
- Optional arguments become optional properties
- Trailing `unit` argument for optional fields

Sources: [compiler/frontend/ast_external_process.ml:378](), [tests/tests/src/AsInUncurriedExternals.res:3-9]()

## Special Indexing Operations

Get/set index operations provide type-safe array and object property access.

```mermaid
graph LR
    subgraph get_index_pattern["@get_index Pattern"]
        GetExt["@get_index<br/>external get:<br/>  (dict&lt;'a&gt;, string)<br/>  => 'a = &quot;&quot;"]
        GetValid["Validation:<br/>- Empty prim name required<br/>- Exact arity"]
        GetGen["Generated:<br/>obj[key] access"]
    end
    
    subgraph set_index_pattern["@set_index Pattern"]
        SetExt["@set_index<br/>external set:<br/>  (dict&lt;'a&gt;, string, 'a)<br/>  => unit = &quot;&quot;"]
        SetValid["Validation:<br/>- Empty prim name required<br/>- Exact arity"]
        SetGen["Generated:<br/>obj[key] = value"]
    end
    
    GetExt --> GetValid
    GetValid --> GetGen
    SetExt --> SetValid
    SetValid --> SetGen
```

**Indexing Operation Patterns**

Both `@get_index` and `@set_index` require:
- The primitive name (external name) to be an empty string
- Specific arity checking

Sources: [compiler/frontend/ast_external_process.ml:366-377]()

## Variadic and Tagged Template Patterns

Special patterns for JavaScript's variadic functions and tagged template literals.

```mermaid
graph TB
    subgraph variadic_pattern["@variadic Pattern"]
        VarExt["@variadic<br/>external max:<br/>  array&lt;int&gt; => int"]
        VarProc["Sets splice = true"]
        VarGen["Generated:<br/>fn(...array)"]
    end
    
    subgraph tagged_template_pattern["@taggedTemplate Pattern"]
        TagExt["@taggedTemplate<br/>external styled:<br/>  (array&lt;string&gt;, array&lt;'a&gt;)<br/>  => element"]
        TagProc["Sets:<br/>- splice = true<br/>- tagged_template = true"]
        TagGen["Generated:<br/>fn`template${values}`"]
    end
    
    VarExt --> VarProc
    VarProc --> VarGen
    TagExt --> TagProc
    TagProc --> TagGen
```

**Special Argument Patterns**

The `splice` flag indicates that arguments should be spread:
- `@variadic` for regular spread: `fn(...args)`
- `@taggedTemplate` for tagged templates: `fn\`template\``

Sources: [compiler/frontend/ast_external_process.ml:356-357]()

## Validation and Error Handling

The external processing system includes extensive validation to catch common mistakes at compile time.

```mermaid
graph TB
    subgraph validation_checks["Validation Checks"]
        direction TB
        EmptyName["Empty name check<br/>@get_index/@set_index"]
        ReturnType["Return type compatibility<br/>@return(nullable) requires option"]
        UnitArg["Unit argument validation<br/>Not allowed with @get"]
        UnderscoreType["Underscore type in @obj<br/>Requires @as attribute"]
        AttrCombination["Attribute combination<br/>Conflicting attributes"]
        ModuleFormat["Module import format<br/>Valid strings or record"]
    end
    
    External["external declaration"] --> validation_checks
    validation_checks -->|"pass"| Accept["Accept and process"]
    validation_checks -->|"fail"| Error["Bs_syntaxerr.err<br/>Location.raise_errorf"]
    
    Error --> UserError["Compile-time error<br/>with location info"]
```

**Validation Points in Processing**

Key validation errors:
- `@get_index`/`@set_index` require empty placeholder name: [compiler/frontend/ast_external_process.ml:367-376]()
- `@return(nullable)` requires `option` return type: [compiler/frontend/ast_external_process.ml:390-399]()
- Underscore types in `@obj` require `@as`: [compiler/frontend/ast_external_process.ml:130-132]()
- Invalid `@return` directive: [compiler/frontend/ast_external_process.ml:196]()

Sources: [compiler/frontend/ast_external_process.ml:196](), [compiler/frontend/ast_external_process.ml:367-377](), [compiler/frontend/ast_external_process.ml:390-399](), [tests/build_tests/super_errors/fixtures/get_unit_arg.res:1-6]()

## Integration with Code Generation

The processed external descriptor flows into the lambda compilation stage where actual JavaScript FFI calls are generated.

```mermaid
graph TB
    ExtDesc["external_desc<br/>from ast_external_process"]
    
    subgraph code_gen["Lam_compile_external_call"]
        direction TB
        ExternalVar["external_var<br/>Create module reference"]
        CallPattern["Determine call pattern<br/>- Direct call<br/>- Method send<br/>- Property access<br/>- Constructor"]
        GenCall["Generate J.E.call/<br/>J.E.method_call/etc"]
    end
    
    JSOutput["JavaScript FFI call"]
    
    ExtDesc --> code_gen
    code_gen --> JSOutput
    
    ModuleEnv["Lam_compile_env<br/>add_js_module"] -.->|"tracks"| ExternalVar
```

**Code Generation Integration**

The `external_desc` configuration determines:
- Which JavaScript expression to generate (function call, method, property access, constructor)
- How to handle arguments (spread, constant injection, type conversion)
- How to transform the return value

Sources: [compiler/core/lam_compile_external_call.ml:40-47](), [compiler/core/lam_compile_external_call.ml:1-56]()

## Tracking External Declaration Context

The compiler tracks whether it's currently inside an external declaration to enable context-specific behavior.

```mermaid
graph LR
    Parser["res_parser<br/>Parsing external"] -->|"sets"| Status["InExternal.status = true"]
    Status -->|"enables"| ContextBehavior["Context-specific validation<br/>and processing"]
    ContextBehavior -->|"after parsing"| Reset["InExternal.status = false"]
```

**External Context Tracking**

The `InExternal` module maintains a global flag indicating when parsing is inside an external declaration, allowing different validation rules to apply.

Sources: [compiler/syntax/src/res_core.ml:212-214]()

---

# Page: Static Analysis and Tooling

# Static Analysis and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md](analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md)
- [analysis/reanalyze/src/Arnold.ml](analysis/reanalyze/src/Arnold.ml)
- [analysis/reanalyze/src/CollectAnnotations.ml](analysis/reanalyze/src/CollectAnnotations.ml)
- [analysis/reanalyze/src/CollectAnnotations.mli](analysis/reanalyze/src/CollectAnnotations.mli)
- [analysis/reanalyze/src/CrossFileItems.ml](analysis/reanalyze/src/CrossFileItems.ml)
- [analysis/reanalyze/src/CrossFileItems.mli](analysis/reanalyze/src/CrossFileItems.mli)
- [analysis/reanalyze/src/DceConfig.ml](analysis/reanalyze/src/DceConfig.ml)
- [analysis/reanalyze/src/DceFileProcessing.ml](analysis/reanalyze/src/DceFileProcessing.ml)
- [analysis/reanalyze/src/DceFileProcessing.mli](analysis/reanalyze/src/DceFileProcessing.mli)
- [analysis/reanalyze/src/DeadCode.ml](analysis/reanalyze/src/DeadCode.ml)
- [analysis/reanalyze/src/DeadCommon.ml](analysis/reanalyze/src/DeadCommon.ml)
- [analysis/reanalyze/src/DeadException.ml](analysis/reanalyze/src/DeadException.ml)
- [analysis/reanalyze/src/DeadModules.ml](analysis/reanalyze/src/DeadModules.ml)
- [analysis/reanalyze/src/DeadOptionalArgs.ml](analysis/reanalyze/src/DeadOptionalArgs.ml)
- [analysis/reanalyze/src/DeadType.ml](analysis/reanalyze/src/DeadType.ml)
- [analysis/reanalyze/src/DeadValue.ml](analysis/reanalyze/src/DeadValue.ml)
- [analysis/reanalyze/src/Declarations.ml](analysis/reanalyze/src/Declarations.ml)
- [analysis/reanalyze/src/Declarations.mli](analysis/reanalyze/src/Declarations.mli)
- [analysis/reanalyze/src/Exception.ml](analysis/reanalyze/src/Exception.ml)
- [analysis/reanalyze/src/Log_.ml](analysis/reanalyze/src/Log_.ml)
- [analysis/reanalyze/src/Reanalyze.ml](analysis/reanalyze/src/Reanalyze.ml)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [tests/analysis_tests/tests-reanalyze/deadcode/expected/deadcode.txt](tests/analysis_tests/tests-reanalyze/deadcode/expected/deadcode.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



This document describes the static analysis tools and editor integration features provided by the ReScript compiler toolchain. These tools analyze compiled ReScript code to detect issues, generate type definitions, and provide IDE features.

For information about the build process that produces the `.cmt` files these tools consume, see [Build Systems](#2.2). For configuration options, see [Configuration Options Reference](#5.2).

## Tooling Ecosystem Architecture

The ReScript toolchain provides three main categories of static analysis and tooling:

```mermaid
graph TB
    subgraph "Input"
        CMT[".cmt/.cmti files<br/>(Compiled Module Types)"]
        Config["rescript.json<br/>Configuration"]
    end
    
    subgraph "Reanalyze Static Analysis"
        DCE["Dead Code Elimination<br/>DeadCommon, DeadValue, DeadType"]
        Exception["Exception Analysis<br/>DeadException, Exception"]
        Termination["Termination Analysis<br/>Arnold"]
    end
    
    subgraph "Editor Integration"
        LSP["rescript-editor-analysis.exe<br/>LSP Server"]
        Hover["Hover Information"]
        Completion["Code Completion"]
        CodeActions["Code Actions"]
        Diagnostics["Real-time Diagnostics"]
    end
    
    subgraph "Code Generation"
        GenType["gentype<br/>TypeScript Definitions"]
        Formatter["rescript format<br/>Rust-based Formatter"]
    end
    
    CMT --> DCE
    CMT --> Exception
    CMT --> Termination
    CMT --> LSP
    CMT --> GenType
    
    Config --> DCE
    Config --> Exception
    Config --> Termination
    Config --> LSP
    
    LSP --> Hover
    LSP --> Completion
    LSP --> CodeActions
    LSP --> Diagnostics
    
    subgraph "Output"
        Issues["Analysis Issues<br/>Warnings & Errors"]
        TypeDefs["TypeScript .d.ts Files"]
        FormattedCode["Formatted ReScript Code"]
    end
    
    DCE --> Issues
    Exception --> Issues
    Termination --> Issues
    LSP --> Diagnostics
    GenType --> TypeDefs
    Formatter --> FormattedCode
```

**Diagram: Static Analysis and Tooling Architecture**

Sources: [CHANGELOG.md:36-37](), [package.json:46-49](), [packages/@rescript/linux-x64/package.json:32-40]()

## Reanalyze Static Analysis Tool

Reanalyze is a comprehensive static analysis tool that performs dead code elimination, exception analysis, and termination checking. It is invoked via the `rescript-tools` command:

```bash
rescript-tools reanalyze [options]
```

### Input and Processing Model

Reanalyze processes compiled `.cmt` and `.cmti` files produced by the ReScript compiler. These files contain the typed abstract syntax tree (AST) and module type information.

```mermaid
graph LR
    subgraph "Phase 1: Map"
        Files[".cmt/.cmti Files"]
        Process["DceFileProcessing.process_cmt_file<br/>Per-file AST Processing"]
        Builders["Mutable Builders<br/>FileAnnotations.builder<br/>Declarations.builder<br/>References.builder<br/>CrossFileItems.builder"]
        Files --> Process
        Process --> Builders
    end
    
    subgraph "Phase 2: Merge"
        MergeOp["Merge Operations<br/>FileAnnotations.merge_all<br/>Declarations.merge_all<br/>References.freeze_builder"]
        Immutable["Immutable Data Structures<br/>FileAnnotations.t<br/>Declarations.t<br/>References.t"]
        Builders --> MergeOp
        MergeOp --> Immutable
    end
    
    subgraph "Phase 3: Analysis"
        Solver["DeadCommon.solveDead<br/>Liveness Computation"]
        LivenessCheck["Liveness.compute_forward<br/>Forward Propagation"]
        Immutable --> Solver
        Solver --> LivenessCheck
    end
    
    subgraph "Phase 4: Report"
        Issues["Issue.t list<br/>Dead Code Warnings<br/>Exception Warnings"]
        LivenessCheck --> Issues
    end
```

**Diagram: Reanalyze Processing Pipeline**

Sources: [analysis/reanalyze/src/Reanalyze.ml:9-69](), [analysis/reanalyze/src/DceFileProcessing.ml:39-86](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:16-62]()

### Dead Code Elimination (DCE)

The DCE analysis identifies unused values, types, record labels, and variant cases. It uses a forward propagation liveness solver that marks declarations as live starting from entry points.

**Key Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `DeadCommon` | [analysis/reanalyze/src/DeadCommon.ml]() | Core analysis utilities, liveness solver |
| `DeadValue` | [analysis/reanalyze/src/DeadValue.ml]() | Value binding and reference collection |
| `DeadType` | [analysis/reanalyze/src/DeadType.ml]() | Type declaration and reference analysis |
| `DeadOptionalArgs` | [analysis/reanalyze/src/DeadOptionalArgs.ml]() | Optional argument usage analysis |
| `Declarations` | [analysis/reanalyze/src/Declarations.ml]() | Declaration storage and merging |
| `References` | [analysis/reanalyze/src/References.ml]() | Reference graph construction |
| `Liveness` | [analysis/reanalyze/src/Liveness.ml]() | Forward liveness propagation |

**Entry Points:**

The liveness solver starts from these entry points:
- Module toplevel expressions (side effects)
- Exports (declarations annotated with `@genType`)
- Values/types annotated with `@live`
- Values/types matching configured `live-names` or `live-paths`

Sources: [analysis/reanalyze/src/DeadCommon.ml:245-371](), [analysis/reanalyze/src/CollectAnnotations.ml:8-37]()

**Configuration:**

DCE is configured via the `reanalyze` field in `rescript.json`:

```json
{
  "reanalyze": {
    "dce": {
      "transitive": true
    },
    "liveNames": ["keepThisAlive"],
    "livePaths": ["src/public"]
  }
}
```

Sources: [analysis/reanalyze/src/DceConfig.ml:1-33]()

### Exception Analysis

Exception analysis tracks which exceptions can be raised by functions and checks for:
- Uncaught exceptions
- Functions annotated with `@throws` that don't throw
- Functions annotated with `@doesNotThrow` that do throw

```mermaid
graph TB
    subgraph "Collection Phase"
        AST["Typedtree.structure<br/>AST Traversal"]
        Events["Exception Events<br/>Throws, Catches, Calls"]
        ValuesBuilder["values_builder<br/>Exception signatures per function"]
        
        AST --> Events
        Events --> ValuesBuilder
    end
    
    subgraph "Merge Phase"
        ValuesTable["values_table<br/>Merged exception signatures"]
        ValuesBuilder --> ValuesTable
    end
    
    subgraph "Analysis Phase"
        Combine["Event.combine<br/>Compute exceptions per expression"]
        Checks["Exception.runChecks<br/>Verify @throws/@doesNotThrow"]
        
        ValuesTable --> Combine
        Combine --> Checks
    end
    
    subgraph "Output"
        ExceptionIssues["Exception Analysis Issues<br/>Uncaught exceptions<br/>Annotation mismatches"]
        Checks --> ExceptionIssues
    end
```

**Diagram: Exception Analysis Flow**

**Exception Event Types:**

| Event | Description |
|-------|-------------|
| `Throws` | Explicit `raise` or `throw` expression |
| `Call` | Function call that may throw |
| `Catches` | Try-catch block handling exceptions |
| `DoesNotThrow` | Expression annotated with `@doesNotThrow` |

Sources: [analysis/reanalyze/src/Exception.ml:67-105](), [analysis/reanalyze/src/DeadException.ml:1-48]()

**Annotations:**

```rescript
// Function that throws
@throws(Not_found)
let findUser = id => ...

// Function that doesn't throw
@doesNotThrow
let safeOperation = () => ...
```

Sources: [CHANGELOG.md:186]()

### Termination Analysis

Termination analysis (code-named "Arnold") detects infinite loops by analyzing recursive function calls and ensuring each recursion makes progress toward a base case.

**Key Concepts:**

| Concept | Description |
|---------|-------------|
| `FunctionCall` | Representation of a function call with arguments |
| `FunctionArgs` | Substitutions for function arguments |
| `CallGraph` | Graph of function calls for cycle detection |
| `Hygiene` | Check that recursive calls use smaller arguments |

**Detection Algorithm:**

1. Build call graph from function calls
2. Find strongly connected components (SCCs) representing recursive groups
3. For each SCC, check hygiene: recursive calls must use structurally smaller arguments
4. Report infinite loops where hygiene check fails

Sources: [analysis/reanalyze/src/Arnold.ml:1-500]()

### Architecture: Pure Pipeline Design

Reanalyze uses a functional pipeline architecture to enable incremental and parallel analysis:

**Phase 1: Map (Per-File Processing)**

Each `.cmt` file is processed independently using local mutable builders:

```mermaid
graph LR
    CMT[".cmt File"]
    Process["DceFileProcessing.process_cmt_file"]
    Builders["file_data<br/>annotations: builder<br/>decls: builder<br/>refs: builder<br/>cross_file: builder<br/>file_deps: builder"]
    
    CMT --> Process
    Process --> Builders
```

Sources: [analysis/reanalyze/src/DceFileProcessing.ml:41-86]()

**Phase 2: Merge**

Builders from all files are combined into immutable data structures:

| Builder Type | Merge Function | Immutable Result |
|--------------|----------------|------------------|
| `FileAnnotations.builder` | `FileAnnotations.merge_all` | `FileAnnotations.t` |
| `Declarations.builder` | `Declarations.merge_all` | `Declarations.t` |
| `References.builder` | `References.freeze_builder` | `References.t` |
| `CrossFileItems.builder` | `CrossFileItems.merge_all` | `CrossFileItems.t` |
| `FileDeps.builder` | `FileDeps.merge_all` | `FileDeps.t` |

Sources: [analysis/reanalyze/src/Reanalyze.ml:248-341](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:118-212]()

**Phase 3: Analysis**

The solver works on immutable data structures using forward propagation:

```mermaid
graph TB
    Immutable["Immutable Data<br/>Declarations.t<br/>References.t<br/>FileAnnotations.t"]
    
    Liveness["Liveness.compute_forward<br/>Forward Propagation<br/>Mark declarations live from roots"]
    
    Process["Process Declarations<br/>Check each decl against liveness<br/>Generate issues for dead decls"]
    
    OptArgs["Optional Args Analysis<br/>Check usage patterns<br/>Unused/always-supplied warnings"]
    
    Issues["AnalysisResult.t<br/>List of Issue.t"]
    
    Immutable --> Liveness
    Liveness --> Process
    Process --> OptArgs
    OptArgs --> Issues
```

**Diagram: Analysis Phase with Forward Liveness**

Sources: [analysis/reanalyze/src/DeadCommon.ml:245-371](), [analysis/reanalyze/src/Liveness.ml]()

**Phase 4: Report**

Issues are converted to warnings and output to the console or JSON:

Sources: [analysis/reanalyze/src/Reanalyze.ml:444-456](), [analysis/reanalyze/src/Log_.ml:61-148]()

### Reactive Incremental Analysis

Reanalyze supports reactive incremental analysis for faster iteration during development:

```bash
rescript-tools reanalyze -reactive
```

**Key Features:**

| Feature | Description |
|---------|-------------|
| File caching | Results cached per `.cmt` file by content hash |
| Incremental merge | Only re-merge changed files |
| Reactive solver | Maintains live/dead state across runs |
| Server mode | Long-lived `reanalyze-server` process |

**Reactive Components:**

| Component | Purpose |
|-----------|---------|
| `ReactiveAnalysis` | Per-file caching and incremental processing |
| `ReactiveMerge` | Incremental merge of reactive builders |
| `ReactiveLiveness` | Reactive liveness computation |
| `ReactiveSolver` | Maintains live/dead state across runs |
| `Reactive` | Base reactive graph infrastructure |

Sources: [CHANGELOG.md:36-37](), [analysis/reanalyze/src/ReactiveAnalysis.ml](), [analysis/reanalyze/src/Reanalyze.ml:194-209]()

## Editor Support (LSP)

The `rescript-editor-analysis.exe` binary implements a Language Server Protocol (LSP) server providing IDE features.

**LSP Server Binary:**

| Binary | Platform Packages | Invocation |
|--------|------------------|------------|
| `rescript-editor-analysis.exe` | All platform packages | VS Code extension, Vim plugins |

Sources: [packages/@rescript/linux-x64/package.json:37](), [CHANGELOG.md:103]()

**Supported Features:**

```mermaid
graph TB
    LSP["rescript-editor-analysis.exe<br/>LSP Server"]
    
    Hover["Hover Information<br/>Type signatures<br/>Documentation comments<br/>Source locations"]
    
    Completion["Code Completion<br/>Module members<br/>Record fields<br/>Variant constructors<br/>Function arguments"]
    
    CodeActions["Code Actions<br/>Create interface<br/>Extract to function<br/>Inline binding"]
    
    Diagnostics["Diagnostics<br/>Real-time errors<br/>Warnings<br/>Syntax errors"]
    
    SemanticTokens["Semantic Tokens<br/>Syntax highlighting"]
    
    Rename["Rename<br/>prepareRename<br/>Symbol renaming"]
    
    LSP --> Hover
    LSP --> Completion
    LSP --> CodeActions
    LSP --> Diagnostics
    LSP --> SemanticTokens
    LSP --> Rename
```

**Diagram: LSP Server Features**

Sources: [CHANGELOG.md:267-279](), [CHANGELOG.md:323-326](), [CHANGELOG.md:371]()

**Key Features from Changelog:**

- **Hover**: Shows type signatures with docstrings, module types, and inline record types
- **Completion**: Autocompletes module members, record fields, variant cases, first-class module unpacks
- **Code Actions**: Generates interfaces, extracts functions, provides various refactorings
- **Diagnostics**: Real-time error and warning display
- **Semantic Tokens**: Accurate syntax highlighting based on semantic analysis

Sources: [CHANGELOG.md:323-331](), [CHANGELOG.md:371](), [CHANGELOG.md:579]()

**Configuration:**

Editor features are configured via the `editor` field in `rescript.json`:

Sources: [CHANGELOG.md:59]()

## GenType - TypeScript Generation

GenType automatically generates TypeScript type definitions (`.d.ts` files) from ReScript code, enabling seamless interop with TypeScript codebases.

**Invocation:**

GenType runs automatically during compilation when the `@genType` annotation is used:

```rescript
@genType
let add = (x, y) => x + y

@genType
type user = {name: string, age: int}
```

**Type Mapping:**

| ReScript Type | TypeScript Type |
|---------------|-----------------|
| `int`, `float` | `number` |
| `string` | `string` |
| `bool` | `boolean` |
| `option<'a>` | `'a \| undefined` |
| `result<'ok, 'err>` | Mapped automatically |
| Records | Object types |
| Variants | Discriminated unions |
| Tuples | Tuple types |

Sources: [CHANGELOG.md:262](), [CHANGELOG.md:66]()

**Advanced Mapping:**

Standard library types are automatically mapped without requiring shims:

Sources: [CHANGELOG.md:262]()

## Formatter

The `rescript format` command provides code formatting, implemented in Rust for performance.

**Invocation:**

```bash
# Format all files in project
rescript format

# Check formatting without modifying
rescript format --check

# Format from stdin
echo "let x=1" | rescript format --stdin
```

Sources: [CHANGELOG.md:344](), [CHANGELOG.md:446]()

**Formatting Behavior:**

- Formats all non-dev files by default
- `--dev` flag includes dev-dependencies
- Respects `.gitignore` patterns
- Preserves doc comments and JSX formatting
- Handles multiline records and function signatures

Sources: [CHANGELOG.md:344-359](), [CHANGELOG.md:68](), [CHANGELOG.md:309]()

## Command-Line Interface

All static analysis and tooling features are accessible via CLI commands:

**Reanalyze:**

```bash
# Run all analyses
rescript-tools reanalyze

# Dead code elimination only
rescript-tools reanalyze -dce

# Exception analysis only
rescript-tools reanalyze -exception

# Termination analysis only
rescript-tools reanalyze -termination

# Reactive incremental mode
rescript-tools reanalyze -reactive

# JSON output
rescript-tools reanalyze -json
```

**Editor Analysis:**

```bash
# Start LSP server
rescript-editor-analysis

# Specific commands
rescript-editor-analysis hover <file> <line> <col>
rescript-editor-analysis completion <file> <line> <col>
rescript-editor-analysis codeAction <file> <startLine> <startCol> <endLine> <endCol>
rescript-editor-analysis semanticTokens <file>
```

**Formatter:**

```bash
# Format all files
rescript format

# Format with dev dependencies
rescript format --dev

# Check formatting
rescript format --check
```

Sources: [package.json:44-49](), [CHANGELOG.md:344]()

## Configuration Reference

Static analysis and tooling features are configured in `rescript.json`:

```json
{
  "reanalyze": {
    "dce": {
      "transitive": true
    },
    "exception": true,
    "termination": true,
    "liveNames": ["keepThisAlive"],
    "livePaths": ["src/public"],
    "excludePaths": ["src/generated"]
  },
  "editor": {
    // Editor-specific settings
  }
}
```

**DCE Configuration Options:**

| Option | Type | Description |
|--------|------|-------------|
| `dce.transitive` | `bool` | Enable transitive dead code detection |
| `liveNames` | `string[]` | Names to keep alive |
| `livePaths` | `string[]` | Paths to keep alive |
| `excludePaths` | `string[]` | Paths to exclude from analysis |

Sources: [analysis/reanalyze/src/DceConfig.ml:5-33](), [CHANGELOG.md:14]()

---

# Page: Reanalyze Tool

# Reanalyze Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md](analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md)
- [analysis/reanalyze/src/Arnold.ml](analysis/reanalyze/src/Arnold.ml)
- [analysis/reanalyze/src/CollectAnnotations.ml](analysis/reanalyze/src/CollectAnnotations.ml)
- [analysis/reanalyze/src/CollectAnnotations.mli](analysis/reanalyze/src/CollectAnnotations.mli)
- [analysis/reanalyze/src/CrossFileItems.ml](analysis/reanalyze/src/CrossFileItems.ml)
- [analysis/reanalyze/src/CrossFileItems.mli](analysis/reanalyze/src/CrossFileItems.mli)
- [analysis/reanalyze/src/DceConfig.ml](analysis/reanalyze/src/DceConfig.ml)
- [analysis/reanalyze/src/DceFileProcessing.ml](analysis/reanalyze/src/DceFileProcessing.ml)
- [analysis/reanalyze/src/DceFileProcessing.mli](analysis/reanalyze/src/DceFileProcessing.mli)
- [analysis/reanalyze/src/DeadCode.ml](analysis/reanalyze/src/DeadCode.ml)
- [analysis/reanalyze/src/DeadCommon.ml](analysis/reanalyze/src/DeadCommon.ml)
- [analysis/reanalyze/src/DeadException.ml](analysis/reanalyze/src/DeadException.ml)
- [analysis/reanalyze/src/DeadModules.ml](analysis/reanalyze/src/DeadModules.ml)
- [analysis/reanalyze/src/DeadOptionalArgs.ml](analysis/reanalyze/src/DeadOptionalArgs.ml)
- [analysis/reanalyze/src/DeadType.ml](analysis/reanalyze/src/DeadType.ml)
- [analysis/reanalyze/src/DeadValue.ml](analysis/reanalyze/src/DeadValue.ml)
- [analysis/reanalyze/src/Declarations.ml](analysis/reanalyze/src/Declarations.ml)
- [analysis/reanalyze/src/Declarations.mli](analysis/reanalyze/src/Declarations.mli)
- [analysis/reanalyze/src/Exception.ml](analysis/reanalyze/src/Exception.ml)
- [analysis/reanalyze/src/Log_.ml](analysis/reanalyze/src/Log_.ml)
- [analysis/reanalyze/src/Reanalyze.ml](analysis/reanalyze/src/Reanalyze.ml)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [tests/analysis_tests/tests-reanalyze/deadcode/expected/deadcode.txt](tests/analysis_tests/tests-reanalyze/deadcode/expected/deadcode.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



The Reanalyze tool is a static analysis system that performs dead code elimination, exception analysis, and termination checking on ReScript codebases. It operates on compiled `.cmt` and `.cmti` files produced by the `bsc` compiler, analyzing the typed AST to identify unused code, uncaught exceptions, and potential infinite loops.

For information about the editor integration and LSP server, see [Editor Support and LSP](#4.2). For compiler configuration that affects reanalyze behavior, see [Configuration Options Reference](#5.2).

## Overview

Reanalyze is invoked via the `rescript-tools` CLI command:

```bash
rescript-tools reanalyze [options]
```

The tool provides three main analysis capabilities:

| Analysis Type | Purpose | Configuration Field |
|--------------|---------|-------------------|
| **Dead Code Elimination (DCE)** | Identifies unused values, types, exceptions, and optional arguments | `dce` in `rescript.json` |
| **Exception Analysis** | Tracks exception propagation and detects uncaught exceptions | `exception` in `rescript.json` |
| **Termination Analysis** | Detects potentially infinite loops and recursive calls | `termination` in `rescript.json` |

Sources: [analysis/reanalyze/src/Reanalyze.ml:1-456](), [CHANGELOG.md:36-37](), [package.json:49]()

## Architecture

Reanalyze follows a pure pipeline architecture where analysis is decomposed into distinct phases with clear data boundaries:

```mermaid
graph TB
    subgraph "Input"
        CMT["CMT Files<br/>.cmt, .cmti"]
        Config["Configuration<br/>DceConfig.t"]
    end
    
    subgraph "Phase 1: File Loading"
        LoadFiles["loadCmtFile<br/>per file"]
        FileData["file_data<br/>(builders)"]
    end
    
    subgraph "Phase 2: Merging"
        MergeBuilders["merge_all<br/>(annotations, decls, refs, cross_file)"]
        ImmutableData["Immutable Stores<br/>(AnnotationStore, DeclarationStore,<br/>ReferenceStore, CrossFileItemsStore)"]
    end
    
    subgraph "Phase 3: Analysis"
        Liveness["Liveness.compute_forward<br/>(forward propagation)"]
        Solver["solveDeadForward<br/>(DCE solver)"]
        ExceptionCheck["Exception.runChecks"]
        TerminationCheck["Arnold.processCmt"]
    end
    
    subgraph "Phase 4: Reporting"
        Issues["Issue.t list"]
        Output["Log_.warning<br/>(stderr)"]
    end
    
    CMT --> LoadFiles
    Config --> LoadFiles
    LoadFiles --> FileData
    FileData --> MergeBuilders
    MergeBuilders --> ImmutableData
    ImmutableData --> Liveness
    Liveness --> Solver
    ImmutableData --> ExceptionCheck
    ImmutableData --> TerminationCheck
    Solver --> Issues
    ExceptionCheck --> Issues
    TerminationCheck --> Issues
    Issues --> Output
```

**Phase Characteristics**

The architecture enforces immutability boundaries to enable incremental and parallelizable analysis:

| Phase | Mutability | Parallelizable | Key Modules |
|-------|-----------|----------------|-------------|
| **File Loading** | Local mutable builders | Per-file yes | `DceFileProcessing`, `DeadCode`, `DeadValue` |
| **Merging** | None (pure) | Yes | `FileAnnotations`, `Declarations`, `References`, `CrossFileItems` |
| **Analysis** | None (pure) | Yes | `Liveness`, `DeadCommon.solveDeadForward` |
| **Reporting** | I/O side effects | N/A | `Log_`, `Issue` |

Sources: [analysis/reanalyze/src/Reanalyze.ml:162-209](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:1-456]()

## File Processing Pipeline

Each `.cmt` file undergoes local mutable AST processing that returns immutable builders:

```mermaid
graph LR
    subgraph "AST Processing (per file)"
        CMT["cmt_infos"]
        ProcessCmt["DceFileProcessing.process_cmt_file"]
        
        subgraph "Local Builders (mutable)"
            Annotations["FileAnnotations.builder"]
            Decls["Declarations.builder"]
            Refs["References.builder"]
            CrossFile["CrossFileItems.builder"]
            FileDeps["FileDeps.builder"]
        end
        
        FileData["file_data<br/>{annotations, decls, refs,<br/>cross_file, file_deps}"]
    end
    
    CMT --> ProcessCmt
    ProcessCmt --> Annotations
    ProcessCmt --> Decls
    ProcessCmt --> Refs
    ProcessCmt --> CrossFile
    ProcessCmt --> FileDeps
    Annotations --> FileData
    Decls --> FileData
    Refs --> FileData
    CrossFile --> FileData
    FileDeps --> FileData
```

**Builder Pattern**

Each data type follows the builder pattern with two representations:

```
type builder  (* mutable - for AST processing *)
type t        (* immutable - for solver *)
```

Functions for AST processing use `builder`, while analysis functions receive immutable `t`. The `merge_all : builder list -> t` function combines all per-file builders into a single immutable result.

Sources: [analysis/reanalyze/src/DceFileProcessing.ml:1-87](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:262-325]()

## Dead Code Elimination

### Core Concepts

DCE identifies dead declarations through liveness propagation:

```mermaid
graph TB
    subgraph "Declaration Types"
        Value["Value<br/>(functions, let bindings)"]
        RecordLabel["RecordLabel<br/>(record fields)"]
        VariantCase["VariantCase<br/>(constructors)"]
        Exception["Exception<br/>(exception declarations)"]
    end
    
    subgraph "Liveness Roots"
        Exported["Exported from<br/>.resi files"]
        Annotated["@live annotations"]
        SideEffects["Side effects"]
        LiveNames["--live-names flag"]
    end
    
    subgraph "Propagation"
        Forward["Forward Solver<br/>Liveness.compute_forward"]
        RefGraph["Reference Graph<br/>References.t"]
    end
    
    Exported --> Forward
    Annotated --> Forward
    SideEffects --> Forward
    LiveNames --> Forward
    Forward --> RefGraph
    RefGraph --> Value
    RefGraph --> RecordLabel
    RefGraph --> VariantCase
    RefGraph --> Exception
```

**Liveness Rules**

1. **Root declarations** are always live (exported values, `@live` annotations, side effects)
2. **Forward propagation** marks declarations live if referenced by live code
3. **Type dependencies** link record labels and variant cases to their uses
4. **Cross-file references** are resolved after all files are processed

Sources: [analysis/reanalyze/src/DeadCommon.ml:245-395](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:1-68]()

### Declaration Storage

Declarations are stored in a position-indexed hashtable:

```mermaid
graph LR
    subgraph "Declaration Store"
        Builder["Declarations.builder<br/>(mutable hashtbl)"]
        Frozen["Declarations.t<br/>(immutable hashtbl)"]
    end
    
    subgraph "Declaration Record"
        Decl["Decl.t"]
        Fields["declKind: Kind.t<br/>path: DcePath.t<br/>pos: Lexing.position<br/>posEnd: Lexing.position<br/>resolvedDead: bool option<br/>report: bool"]
    end
    
    AST["AST Traversal"] --> Builder
    Builder -->|"merge_all"| Frozen
    Frozen -->|"find_opt"| Decl
    Decl --> Fields
```

Key operations:

| Function | Purpose | Used By |
|----------|---------|---------|
| `Declarations.add builder pos decl` | Add declaration during AST processing | `DeadValue`, `DeadType` |
| `Declarations.merge_all builders` | Combine all builders into immutable store | `Reanalyze.runAnalysis` |
| `Declarations.find_opt t pos` | Look up declaration in solver | `DeadCommon.solveDeadForward` |

Sources: [analysis/reanalyze/src/Declarations.ml:1-47](), [analysis/reanalyze/src/Declarations.mli:1-43]()

### Reference Tracking

References between declarations are tracked in two directions:

```mermaid
graph TB
    subgraph "Reference Types"
        ValueRef["Value References<br/>(function calls, variable uses)"]
        TypeRef["Type References<br/>(record access, variant construction)"]
    end
    
    subgraph "Reference Store"
        RefsFrom["refs_from<br/>pos -> PosSet.t"]
        RefsTo["refs_to<br/>pos -> PosSet.t"]
    end
    
    ValueRef --> RefsFrom
    TypeRef --> RefsFrom
    RefsFrom -->|"used by solver"| RefsTo
```

**addValueReference** [analysis/reanalyze/src/DeadCommon.ml:65-81]():
- Records `posFrom -> posTo` edge
- Adds file dependency if crossing file boundaries
- Used during AST traversal to track all uses

**compute_forward** [analysis/reanalyze/src/Liveness.ml]():
- Propagates liveness from roots through reference graph
- Iterates over `refs_from` to find reachable declarations
- Returns `live : unit PosHash.t` with all live positions

Sources: [analysis/reanalyze/src/References.ml](), [analysis/reanalyze/src/DeadCommon.ml:65-81]()

### Optional Arguments Analysis

DCE includes specialized analysis for detecting unused or always-supplied optional arguments:

```mermaid
graph TB
    subgraph "Optional Args State"
        Initial["From type signature<br/>OptionalArgs.fromTypeExpr"]
        Calls["Track call sites<br/>CrossFileItems.optional_arg_calls"]
        Combined["Combine across references<br/>OptionalArgs.combine"]
        Final["OptionalArgsState.t<br/>(per declaration)"]
    end
    
    subgraph "Issues"
        Unused["WarningUnusedArgument<br/>(never supplied)"]
        Redundant["WarningRedundantOptionalArgument<br/>(always supplied)"]
    end
    
    Initial --> Calls
    Calls --> Combined
    Combined --> Final
    Final --> Unused
    Final --> Redundant
```

**Liveness-Aware Analysis**

Optional arguments are only checked for declarations reachable from live code. This prevents false positives when a function is only called from dead code:

- [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:58]() - "make optional args analysis liveness-aware"
- [analysis/reanalyze/src/DeadOptionalArgs.ml:62-127]() - `check` function uses `optional_args_state`

Sources: [analysis/reanalyze/src/DeadOptionalArgs.ml:1-128](), [CHANGELOG.md:58]()

## Exception Analysis

Exception analysis tracks which exceptions can be thrown by each function and detects uncaught exceptions:

```mermaid
graph TB
    subgraph "Exception Events"
        Throws["Event.Throws<br/>(raise E)"]
        Call["Event.Call<br/>(foo() may throw)"]
        Catches["Event.Catches<br/>(try/catch blocks)"]
        DoesNotThrow["Event.DoesNotThrow<br/>(@doesNotThrow annotation)"]
    end
    
    subgraph "Exception Propagation"
        ValuesTable["Values.table<br/>(module -> exceptions)"]
        Combine["Event.combine<br/>(compute escaping set)"]
    end
    
    subgraph "Checks"
        UncaughtCheck["Check uncaught exceptions"]
        RedundantAnnotation["Check redundant @doesNotThrow"]
    end
    
    Throws --> Combine
    Call --> ValuesTable
    ValuesTable --> Combine
    Catches --> Combine
    DoesNotThrow --> Combine
    Combine --> UncaughtCheck
    Combine --> RedundantAnnotation
```

**Exception Attributes**

- `@throws(ExceptionName)` - Documents which exceptions a function throws (deprecated syntax: `@raises`)
- `@doesNotThrow` - Asserts that expression does not throw exceptions

**Processing Flow**

1. **AST traversal** collects exception events per function [analysis/reanalyze/src/Exception.ml:219-367]()
2. **Event combining** computes escaping exception set [analysis/reanalyze/src/Exception.ml:106-172]()
3. **Cross-file resolution** looks up exceptions from called functions [analysis/reanalyze/src/Exception.ml:24-65]()
4. **Check execution** reports uncaught exceptions [analysis/reanalyze/src/Exception.ml:400-446]()

Sources: [analysis/reanalyze/src/Exception.ml:1-446](), [CHANGELOG.md:186]()

## Termination Analysis (Arnold)

Termination analysis (codename "Arnold") detects potentially infinite loops by analyzing recursive function calls:

```mermaid
graph TB
    subgraph "Function Analysis"
        FunctionName["FunctionName.t<br/>(qualified path)"]
        FunctionArgs["FunctionArgs.t<br/>(parameter substitution)"]
        FunctionCall["FunctionCall.t<br/>{functionName, functionArgs}"]
    end
    
    subgraph "Call Analysis"
        RecursiveBlock["Recursive block detection"]
        ArgDecreasing["Decreasing argument check"]
        InfiniteLoop["Infinite loop detection"]
    end
    
    subgraph "Results"
        Stats["Arnold.Stats<br/>(nInfiniteLoops, nRecursiveBlocks)"]
        Issues["Log infinite loop warnings"]
    end
    
    FunctionName --> FunctionCall
    FunctionArgs --> FunctionCall
    FunctionCall --> RecursiveBlock
    RecursiveBlock --> ArgDecreasing
    ArgDecreasing --> InfiniteLoop
    InfiniteLoop --> Stats
    InfiniteLoop --> Issues
```

**Hygiene Checks**

Arnold performs hygiene checks on recursive functions:
- Ensures parameter shadowing is detected [analysis/reanalyze/src/Arnold.ml:82-100]()
- Tracks which arguments decrease in recursive calls
- Warns if no argument is decreasing (potential infinite loop)

**Statistics Collected**

| Metric | Description |
|--------|-------------|
| `nFiles` | Number of files analyzed |
| `nRecursiveBlocks` | Recursive function groups found |
| `nFunctions` | Total functions analyzed |
| `nInfiniteLoops` | Potential infinite loops detected |
| `nHygieneErrors` | Hygiene violations (shadowing, etc) |
| `nCacheHits` | Cache hit rate for memoization |

Sources: [analysis/reanalyze/src/Arnold.ml:1-800](), [analysis/reanalyze/src/Arnold.ml:82-100]()

## Configuration

Reanalyze is configured through the `rescript.json` file and CLI flags:

**rescript.json Configuration**

```json
{
  "reanalyze": {
    "dce": true,
    "exception": true, 
    "termination": true,
    "transitive": false
  }
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `dce` | boolean | false | Enable dead code elimination |
| `exception` | boolean | false | Enable exception analysis |
| `termination` | boolean | false | Enable termination analysis |
| `transitive` | boolean | false | Report all dead code (not just direct references) |

**CLI Flags** [analysis/reanalyze/src/Cli.ml]()

| Flag | Purpose |
|------|---------|
| `--debug` | Enable verbose debug output |
| `--ci` | CI mode (relative paths in output) |
| `--json` | Output results as JSON |
| `--live-names <name>` | Mark specific names as live |
| `--live-paths <path>` | Mark all code in paths as live |
| `--exclude-paths <path>` | Skip analysis for paths |
| `-reactive` | Enable reactive incremental analysis |
| `-mermaid` | Dump reactive pipeline as Mermaid diagram |

Sources: [analysis/reanalyze/src/DceConfig.ml:1-33](), [CHANGELOG.md:36-37]()

## Reactive Analysis

Reanalyze v12+ includes reactive incremental analysis that only reprocesses changed files:

```mermaid
graph TB
    subgraph "Reactive Collection"
        Cache["File cache<br/>(path -> file_data)"]
        Hashes["Content hashes<br/>(path -> blake3)"]
    end
    
    subgraph "Incremental Update"
        Changed["Changed files"]
        Reprocess["Reprocess changed only"]
        Merge["Merge with cached data"]
    end
    
    subgraph "Reactive Solver"
        LiveNodes["Live nodes<br/>(PosHash.t)"]
        DeadNodes["Dead nodes<br/>(PosHash.t)"]
        Incremental["Update propagation"]
    end
    
    Cache --> Changed
    Hashes --> Changed
    Changed --> Reprocess
    Reprocess --> Merge
    Cache --> Merge
    Merge --> LiveNodes
    Merge --> DeadNodes
    LiveNodes --> Incremental
    DeadNodes --> Incremental
```

**Reactive Features** [CHANGELOG.md:36-37]()

- **File-level caching**: Unchanged files reuse previous `file_data`
- **Content-based hashing**: Uses blake3 for file change detection  
- **Transparent delegation**: `reanalyze-server` provides long-lived process for faster analysis
- **Order independence**: Refactored to pure pipeline architecture [CHANGELOG.md:72]()

**Processing Statistics**

```ocaml
type processing_stats = {
  mutable total_files: int;
  mutable processed: int;
  mutable from_cache: int;
}
```

Tracks cache hit rate during reactive analysis [analysis/reanalyze/src/Reanalyze.ml:196-203]().

Sources: [CHANGELOG.md:36-37](), [CHANGELOG.md:72](), [analysis/reanalyze/src/Reanalyze.ml:183-209]()

## Key Modules

### Core Analysis Modules

| Module | Purpose | Key Types |
|--------|---------|-----------|
| `Reanalyze` | Main entry point, orchestrates analysis | `cmt_file_result`, `all_files_result` |
| `DceFileProcessing` | Per-file AST processing coordination | `file_data`, `file_context` |
| `DeadCommon` | DCE utilities, liveness solver | `FileContext.t`, `solveDeadForward` |
| `DeadValue` | Value declaration and reference analysis | `collectExpr`, `collectValueBinding` |
| `DeadType` | Type declaration and label dependencies | `addDeclaration`, `process_type_label_dependencies` |
| `Exception` | Exception propagation tracking | `Event.t`, `values_table` |
| `Arnold` | Termination analysis (infinite loops) | `FunctionCall.t`, `Stats` |

### Data Structure Modules

| Module | Purpose | Mutable/Immutable |
|--------|---------|-------------------|
| `Declarations` | Declaration storage (value, type, exception) | builder/t pattern |
| `References` | Value and type reference graphs | builder/t pattern |
| `FileAnnotations` | Source annotations (@dead, @live, @genType) | builder/t pattern |
| `CrossFileItems` | Cross-file references (exceptions, optional args) | builder/t pattern |
| `FileDeps` | File dependency graph | builder/t pattern |
| `OptionalArgsState` | Computed optional argument usage state | PosHash.t |

### Configuration Modules

| Module | Purpose |
|--------|---------|
| `DceConfig` | Configuration capture from RunConfig and CLI | 
| `RunConfig` | Global run configuration |
| `Cli` | Command-line flag parsing |

Sources: [analysis/reanalyze/src/Reanalyze.ml:1-456](), [analysis/reanalyze/src/DceFileProcessing.ml:1-87](), [analysis/reanalyze/src/DeadCommon.ml:1-484]()

## Issue Reporting

All analysis results are represented as `Issue.t` values:

```mermaid
graph LR
    subgraph "Issue Types"
        DeadCode["Issue.Dead<br/>(WarningDeadValue,<br/>WarningDeadType,<br/>WarningDeadException)"]
        DeadOptional["Issue.DeadOptional<br/>(WarningUnusedArgument,<br/>WarningRedundantOptionalArgument)"]
        ExceptionAnalysis["Issue.ExceptionAnalysis<br/>(uncaught exception messages)"]
    end
    
    subgraph "Output Formats"
        Warnings["Log_.warning<br/>(colored stderr)"]
        JSON["JSON output<br/>(--json flag)"]
    end
    
    DeadCode --> Warnings
    DeadOptional --> Warnings
    ExceptionAnalysis --> Warnings
    DeadCode --> JSON
    DeadOptional --> JSON
    ExceptionAnalysis --> JSON
```

**Issue Structure**

```ocaml
type t = {
  name: string;
  severity: severity;  (* Warning | Error *)
  loc: Location.t;
  description: description;
}
```

Issues are collected during analysis and emitted in the reporting phase [analysis/reanalyze/src/Reanalyze.ml:445-455]().

Sources: [analysis/reanalyze/src/Issue.ml](), [analysis/reanalyze/src/Log_.ml:1-143]()

---

# Page: Editor Support and LSP

# Editor Support and LSP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



## Purpose and Scope

This document describes the ReScript Language Server Protocol (LSP) implementation, provided by the `rescript-editor-analysis` binary. This LSP server enables rich editor features including code completion, hover information, diagnostics, and code actions. For information about static analysis of code quality issues like dead code, see [Reanalyze Tool](#4.1). For TypeScript type definition generation, see [GenType](#4.3).

## Architecture Overview

The ReScript LSP server operates as a separate process that communicates with code editors via the Language Server Protocol. It reads compiled type information from `.cmt` and `.cmti` files to provide accurate type-based features.

**LSP Server Architecture**

```mermaid
graph TB
    subgraph "Source Files"
        ResSrc[".res/.resi files"]
        Config["rescript.json<br/>(editor field)"]
    end
    
    subgraph "Compilation Output"
        CMT[".cmt files<br/>Compiled module types"]
        CMTI[".cmti files<br/>Interface types"]
    end
    
    subgraph "LSP Server Process"
        EditorAnalysis["rescript-editor-analysis.exe"]
        Commands["LSP Commands:<br/>hover, completion,<br/>codeAction, semanticTokens,<br/>diagnostics, prepareRename"]
    end
    
    subgraph "Editor Integration"
        VSCode["VS Code Extension"]
        Vim["Vim/Neovim Plugin"]
        OtherIDE["Other LSP Clients"]
    end
    
    ResSrc --> CMT
    ResSrc --> CMTI
    Config --> EditorAnalysis
    CMT --> EditorAnalysis
    CMTI --> EditorAnalysis
    
    EditorAnalysis --> Commands
    
    Commands --> VSCode
    Commands --> Vim
    Commands --> OtherIDE
    
    VSCode --> |"LSP Protocol<br/>JSON-RPC"| EditorAnalysis
    Vim --> |"LSP Protocol<br/>JSON-RPC"| EditorAnalysis
    OtherIDE --> |"LSP Protocol<br/>JSON-RPC"| EditorAnalysis
```

Sources: [CHANGELOG.md:59](), [CHANGELOG.md:103](), [CHANGELOG.md:279](), [CHANGELOG.md:371](), [CHANGELOG.md:391]()

## Core Binary: rescript-editor-analysis

The `rescript-editor-analysis.exe` executable is the main LSP server implementation, distributed in all platform-specific packages. It is built from OCaml source code and provides a command-line interface for various LSP operations.

**Platform Distribution**

The binary is included in all platform packages:
- `@rescript/linux-x64`
- `@rescript/linux-arm64`
- `@rescript/darwin-arm64`
- `@rescript/darwin-x64`
- `@rescript/win32-x64`

Each package lists `rescript-editor-analysis.exe` as an executable file in its `publishConfig.executableFiles` array.

Sources: [packages/@rescript/linux-x64/package.json:37](), [packages/@rescript/linux-arm64/package.json:37](), [packages/@rescript/darwin-arm64/package.json:37](), [packages/@rescript/darwin-x64/package.json:37](), [packages/@rescript/win32-x64/package.json:37]()

## LSP Features

The LSP server provides the following features through dedicated commands:

### Hover Information

Displays type information, documentation strings, and type expansions when hovering over identifiers.

**Recent Enhancements:**
- Markdown divider between module doc and module type [CHANGELOG.md:323]()
- Docstrings shown before type expansions [CHANGELOG.md:324]()
- Variant constructor inline record types on hover [CHANGELOG.md:572]()
- No duplicate type definitions for recursive types [CHANGELOG.md:580]()

### Code Completion

Provides context-aware autocomplete suggestions for identifiers, module members, and language constructs.

**Completion Sources:**
- Module members and included modules [CHANGELOG.md:606]()
- First-class module unpacks [CHANGELOG.md:325]()
- Inline records [CHANGELOG.md:525]()
- Standard library completions (e.g., `Stdlib.TypedArray` for typed arrays) [CHANGELOG.md:266]()
- Standard library completions for `Stdlib.Null` and `Stdlib.Nullable` [CHANGELOG.md:267]()
- RegExp stdlib module for regexes [CHANGELOG.md:589]()
- JSX attributes including `@react.componentWithProps` [CHANGELOG.md:306]()

### Code Actions

Provides quick fixes and refactoring actions.

**Known Issues Fixed:**
- Hang prevention when saving files [CHANGELOG.md:391]()
- Index out of bounds exception in rare cases [CHANGELOG.md:579]()

### Semantic Tokens

Enables accurate syntax highlighting based on semantic analysis rather than regex patterns.

**Fixed Issues:**
- Semantic highlighting for array spreads, array access, and dict literals [CHANGELOG.md:329]()
- Invalid JSON output in certain cases [CHANGELOG.md:371]()

### Diagnostics

Real-time error and warning reporting as code is edited.

**Integration:**
- Circular dependency errors surface in editor tooling [CHANGELOG.md:163]()
- Real-time diagnostics from compilation [CHANGELOG.md:284]()

### Rename Support

The `prepareRename` command enables faster symbol renaming operations.

Sources: [CHANGELOG.md:279]()

## LSP Command-Line Interface

The `rescript-editor-analysis` binary exposes several commands for LSP operations:

```mermaid
graph LR
    Binary["rescript-editor-analysis.exe"]
    
    Binary --> Hover["hover<br/>(show type info)"]
    Binary --> Completion["completion<br/>(autocomplete)"]
    Binary --> CodeAction["codeAction<br/>(quick fixes)"]
    Binary --> SemanticTokens["semanticTokens<br/>(syntax highlighting)"]
    Binary --> Diagnostics["diagnostics<br/>(errors/warnings)"]
    Binary --> PrepareRename["prepareRename<br/>(rename support)"]
```

Each command operates in LSP mode, reading JSON-RPC requests and producing responses according to the Language Server Protocol specification.

Sources: [CHANGELOG.md:279](), [CHANGELOG.md:371](), [CHANGELOG.md:391](), [CHANGELOG.md:579]()

## Configuration

### Editor Field in rescript.json

The LSP server reads configuration from the `"editor"` field in `rescript.json`. The compiler does not warn about this field.

Sources: [CHANGELOG.md:59]()

### Environment Variables

**RESCRIPT_RUNTIME**

The LSP server uses the `RESCRIPT_RUNTIME` environment variable to resolve the `@rescript/runtime` package location. This is set by the editor integration layer.

Sources: [CHANGELOG.md:103]()

### Editor-Specific Flags

The compiler includes an `-editor-mode` flag for special optimizations relevant only to editor tooling, enabling faster response times for LSP operations.

Sources: [CHANGELOG.md:607]()

## Data Flow: Source to Editor Features

```mermaid
graph TB
    subgraph "Development"
        Dev["Developer edits<br/>.res file"]
    end
    
    subgraph "Compilation"
        Compiler["bsc compiler"]
        CMTGen["Generate .cmt/.cmti<br/>type information"]
    end
    
    subgraph "LSP Analysis"
        EditorAnalysis["rescript-editor-analysis.exe"]
        TypeInfo["Extract type info<br/>from CMT files"]
        Features["Generate LSP<br/>responses"]
    end
    
    subgraph "Editor Display"
        VSCodeUI["Editor UI<br/>(VS Code, Vim, etc.)"]
        Display["Display hover/completion/<br/>diagnostics to user"]
    end
    
    Dev --> Compiler
    Compiler --> CMTGen
    CMTGen --> EditorAnalysis
    EditorAnalysis --> TypeInfo
    TypeInfo --> Features
    Features --> VSCodeUI
    VSCodeUI --> Display
```

Sources: [CHANGELOG.md:266](), [CHANGELOG.md:267](), [CHANGELOG.md:279]()

## Integration with Build Systems

The LSP server relies on up-to-date `.cmt` files generated during compilation. Both the Rewatch and legacy Ninja build systems produce these files.

**Build System Integration:**

| Build System | CMT Generation | LSP Support |
|-------------|----------------|-------------|
| Rewatch (default since v12) | Automatic during compilation | Full support |
| Ninja (legacy) | Automatic during compilation | Full support |

The LSP server reads from the `lib/` directory where compiled artifacts are stored. For detailed information about build systems, see [Build Systems](#2.2).

Sources: [CHANGELOG.md:500](), [CHANGELOG.md:174]()

## Error Handling and Stability

**Fixed Issues:**

- **JSON escaping**: JSON output from code actions now properly escapes special characters [CHANGELOG.md:632]()
- **Hang prevention**: The `codeAction` command no longer hangs during file saves [CHANGELOG.md:391]()
- **Invalid JSON**: The `semanticTokens` command no longer returns invalid JSON in certain cases [CHANGELOG.md:371]()
- **Index bounds**: Prevented index out of bounds exceptions in rare cases [CHANGELOG.md:579]()

## Version Management

The LSP server binary version is synchronized with the main ReScript compiler version through the version management system described in [Version Management](#6.5). The current version is defined in:

- [compiler/common/bs_version.ml:24]()
- [rewatch/Cargo.toml:3]()
- [package.json:3]()

All platform-specific packages share the same version number enforced by [yarn.config.cjs:17]().

Sources: [compiler/common/bs_version.ml:24](), [yarn.config.cjs:17]()

## Related Tooling

The LSP server works alongside other ReScript tooling components:

- **Formatter**: The Rust-based `rescript format` command provides code formatting (see [Pretty Printer](#3.3))
- **Reanalyze**: Static analysis for dead code elimination and exception analysis (see [Reanalyze Tool](#4.1))
- **GenType**: TypeScript definition generation (see [GenType](#4.3))

These tools are invoked separately but can be integrated into editor workflows through appropriate plugins.

---

# Page: GenType - TypeScript Generation

# GenType - TypeScript Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



## Purpose and Scope

This document describes the GenType tool, which automatically generates TypeScript type definition files (`.d.ts`) from ReScript source code. GenType enables seamless TypeScript interoperability by creating accurate type definitions that match the JavaScript code emitted by the ReScript compiler.

For information about other static analysis capabilities, see [Reanalyze Tool](#4.1). For editor integration features, see [Editor Support and LSP](#4.2).

## Overview

GenType is a static analysis tool that processes compiled ReScript modules and generates corresponding TypeScript type definitions. This enables TypeScript projects to consume ReScript code with full type safety and autocompletion support.

**Key capabilities:**
- Generates `.d.ts` files from `.res` and `.resi` source files
- Maps ReScript types to TypeScript equivalents
- Handles standard library types automatically without requiring shims
- Supports exotic identifiers and escaped field names
- Maintains type accuracy across the JavaScript interop boundary

Sources: [CHANGELOG.md:66](), [CHANGELOG.md:262]()

## System Integration

```mermaid
graph TB
    subgraph "Compilation Pipeline"
        ReScript[".res/.resi files"]
        Compiler["bsc Compiler"]
        AST["Parsetree AST"]
        Backend["Code Generation"]
    end
    
    subgraph "GenType Processing"
        CMT[".cmt/.cmti files<br/>Compiled module types"]
        GenType["gentype Tool"]
        Analysis["Type Analysis"]
    end
    
    subgraph "Output Artifacts"
        JS["JavaScript Output<br/>.js/.mjs files"]
        TypeDefs["TypeScript Definitions<br/>.d.ts files"]
    end
    
    ReScript --> Compiler
    Compiler --> AST
    AST --> Backend
    Backend --> JS
    Backend --> CMT
    
    CMT --> GenType
    GenType --> Analysis
    Analysis --> TypeDefs
    
    TypeDefs -.-> |consumed by| TSProject["TypeScript Projects"]
    JS -.-> |runtime code| TSProject
```

GenType operates on the compiled module type files (`.cmt` and `.cmti`) produced by the ReScript compiler. These files contain complete type information that GenType analyzes to generate accurate TypeScript definitions.

Sources: System architecture diagrams, [CHANGELOG.md:66](), [CHANGELOG.md:262]()

## Type Mapping Strategy

GenType maps ReScript types to their TypeScript equivalents following these principles:

### Standard Library Types

Recent improvements enable automatic mapping of standard library types without requiring manual shims:

**Automatically Mapped Types:**
- Core types: `option<'a>`, `result<'ok, 'error>`
- Collections: `array<'a>`, `dict<'a>`
- Specialized types: `null<'a>`, `nullable<'a>`
- Data structures: `Set.t<'a>`, `Map.t<'k, 'v>`, `WeakSet.t<'a>`, `WeakMap.t<'k, 'v>`

These types are mapped to their TypeScript equivalents automatically, eliminating the need for custom shim files in most cases.

Sources: [CHANGELOG.md:262]()

### Field Name Handling

GenType handles exotic and escaped identifiers correctly:

```mermaid
graph LR
    subgraph "ReScript Code"
        RecordField["Record field:<br/>'exotic-name'<br/>'123numeric'<br/>'special@char'"]
    end
    
    subgraph "GenType Processing"
        Escape["Identifier Escaping"]
        Validation["Syntax Validation"]
    end
    
    subgraph "TypeScript Output"
        ValidTS["Valid TS syntax:<br/>['exotic-name']<br/>['123numeric']<br/>['special@char']"]
    end
    
    RecordField --> Escape
    Escape --> Validation
    Validation --> ValidTS
```

The tool ensures that exotic record field names and type names are properly escaped in the generated TypeScript definitions, preventing syntax errors.

Sources: [CHANGELOG.md:66]()

## Compilation Workflow

```mermaid
graph TB
    subgraph "Build Process"
        Start["rescript build"]
        Rewatch["Rewatch/Ninja<br/>Build System"]
    end
    
    subgraph "Compiler Invocation"
        BSC["bsc Compiler"]
        Flags["Compiler Flags<br/>gentype-related"]
    end
    
    subgraph "Artifact Generation"
        JSGen["JavaScript Generation"]
        CMTGen["CMT Generation"]
        GenTypeRun["GenType Execution"]
    end
    
    subgraph "Output"
        JSFile[".js files"]
        CMTFile[".cmt/.cmti files"]
        DTSFile[".d.ts files"]
    end
    
    Start --> Rewatch
    Rewatch --> BSC
    BSC --> Flags
    Flags --> JSGen
    Flags --> CMTGen
    
    JSGen --> JSFile
    CMTGen --> CMTFile
    CMTFile --> GenTypeRun
    GenTypeRun --> DTSFile
```

GenType runs as part of the compilation pipeline, processing the type information generated by the compiler to produce TypeScript definitions alongside the JavaScript output.

Sources: System architecture diagrams, [CHANGELOG.md:66](), [CHANGELOG.md:262]()

## Configuration and Usage

GenType is typically configured through the `rescript.json` build configuration file. The tool integrates with both the Rewatch and legacy Ninja build systems.

**Relevant configuration fields:**
- `gentype` settings in build configuration
- JSX version configuration affects component type generation
- Package specification settings determine output format

Sources: System architecture diagrams, [package.json:1-112]()

## Recent Improvements

### Version 12.0.2

**Bug Fix:** Corrected generation of invalid TypeScript syntax for exotic and escaped record field names and type names. This fix ensures that ReScript code using non-standard identifiers generates valid TypeScript definitions.

Sources: [CHANGELOG.md:66]()

### Version 12.0.0-beta.10

**New Feature:** Added automatic mapping for standard library types to TypeScript equivalents without requiring shims. This significantly reduces the manual configuration needed for TypeScript interoperability.

**Supported types include:**
- Option and result types
- Collections (arrays, dictionaries)
- Null and nullable types
- New data structures (Set, Map, WeakSet, WeakMap)

Sources: [CHANGELOG.md:262]()

## Integration Points

| Component | Interaction with GenType | Purpose |
|-----------|--------------------------|---------|
| `bsc` Compiler | Produces `.cmt`/`.cmti` files | Provides type information for analysis |
| Rewatch Build System | Orchestrates GenType invocation | Ensures definitions are generated during build |
| Ninja Build System | Legacy orchestration | Supports older build configurations |
| TypeScript Projects | Consumes `.d.ts` files | Enables type-safe usage of ReScript code |

GenType operates as a post-compilation tool that reads type information from the compiler's output and generates corresponding TypeScript definitions. This approach ensures that the TypeScript definitions accurately reflect the types used in the compiled JavaScript code.

Sources: System architecture diagrams, [CHANGELOG.md:66](), [CHANGELOG.md:262](), [package.json:1-112]()

## Build System Support

```mermaid
graph LR
    subgraph "Build Systems"
        Rewatch["Rewatch<br/>(default v12+)"]
        Ninja["Ninja<br/>(legacy)"]
    end
    
    subgraph "GenType Integration"
        Config["rescript.json<br/>gentype config"]
        Invoke["GenType Invocation"]
    end
    
    subgraph "Artifacts"
        Types["TypeScript Definitions"]
    end
    
    Rewatch --> Config
    Ninja --> Config
    Config --> Invoke
    Invoke --> Types
```

Both the modern Rewatch build system and the legacy Ninja-based build system support GenType integration. The configuration remains consistent across both systems, ensuring that TypeScript definition generation works regardless of which build system is in use.

Sources: System architecture diagrams, [package.json:1-112](), [rewatch/Cargo.toml:1-36]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docson/build-schema.json](docs/docson/build-schema.json)

</details>



This document describes the ReScript project configuration system, which is defined in the `rescript.json` file (previously known as `bsconfig.json`). This configuration file controls how the ReScript compiler and build system process your project, including source file locations, output formats, compiler options, and integration with other tools.

For information about the build system architecture that uses this configuration, see [Build System Architecture](#2.2).

## Configuration Overview

The ReScript configuration system uses a JSON schema to define valid configuration options. The schema is defined in [docs/docson/build-schema.json]() and enforces the structure and valid values for all configuration options.

```mermaid
graph TD
    A["rescript.json"] --> B["ReScript Build System"]
    B --> C["rewatch"]
    B --> D["legacy bsb/ninja"]
    C --> E["bsc.exe"]
    D --> E
    E --> F["JavaScript Output"]
    E --> G["TypeScript Definitions"]
    
    A --> H["Configuration Options"]
    H --> I["sources"]
    H --> J["package-specs"]
    H --> K["jsx"]
    H --> L["bs-dependencies"]
    H --> M["warnings"]
    H --> N["bsc-flags"]
    H --> O["ppx-flags"]
```

Sources: [docs/docson/build-schema.json:366-491]()

## Required Configuration Fields

The ReScript configuration requires at minimum two fields:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | The name of your project |
| `sources` | string, array, or object | Source file locations |

Example of minimal configuration:

```json
{
  "name": "my-rescript-project",
  "sources": ["src"]
}
```

Sources: [docs/docson/build-schema.json:489-491]()

## Source Configuration

The `sources` field defines where ReScript should look for source files. It can be configured in several ways:

1. A single directory string: `"src"`
2. An array of directories: `["src", "test"]`
3. A complex configuration with subdirectories and file specifications

```mermaid
graph TD
    A["sources Configuration"] --> B["Simple String"]
    A --> C["Array of Strings"]
    A --> D["Complex Object"]
    
    D --> E["dir: Directory path"]
    D --> F["files: File specifications"]
    D --> G["subdirs: Subdirectory handling"]
    D --> H["public: Module visibility"]
    
    F --> I["Explicit file list"]
    F --> J["Regex pattern matching"]
    
    G --> K["Boolean (true = all subdirs)"]
    G --> L["Nested sources configuration"]
```

Sources: [docs/docson/build-schema.json:158-292]()

### Complex Source Configuration Example

For more complex projects, you can specify detailed source configurations:

```json
{
  "sources": [
    {
      "dir": "src",
      "subdirs": true,
      "public": ["ModuleA", "ModuleB"]
    },
    {
      "dir": "test",
      "type": "dev",
      "files": {
        "slow-re": ".*_test\\.res",
        "excludes": ["helper.res"]
      }
    }
  ]
}
```

This configuration:
- Includes all files in `src` and its subdirectories
- Only exposes `ModuleA` and `ModuleB` as public modules
- Includes test files matching the pattern `*_test.res` in the `test` directory
- Excludes `helper.res` from the test files

Sources: [docs/docson/build-schema.json:158-276]()

## Output Configuration

The `package-specs` field controls how ReScript generates JavaScript output files.

### Module Format

ReScript supports multiple JavaScript module formats:

| Format | Description |
|--------|-------------|
| `commonjs` | Default format, compatible with Node.js |
| `esmodule` | ES6 modules with import/export syntax |
| `es6` | Deprecated, use `esmodule` instead |
| `es6-global` | Deprecated, use `esmodule` instead |

Sources: [docs/docson/build-schema.json:4-7]()

### Output Location and File Extensions

You can configure where output files are generated and what extensions they use:

```json
{
  "package-specs": {
    "module": "esmodule",
    "in-source": true,
    "suffix": ".mjs"
  }
}
```

This configuration:
- Generates ES modules
- Places output files alongside source files (`in-source: true`)
- Uses `.mjs` file extension for output files

You can also specify multiple output configurations:

```json
{
  "package-specs": [
    {
      "module": "commonjs",
      "in-source": false
    },
    {
      "module": "esmodule",
      "in-source": true,
      "suffix": ".mjs"
    }
  ]
}
```

Sources: [docs/docson/build-schema.json:12-36](), [docs/docson/build-schema.json:50-62]()

## Dependencies

ReScript projects can depend on other ReScript packages using the `bs-dependencies` field:

```json
{
  "bs-dependencies": [
    "@rescript/core",
    "@rescript/react",
    "rescript-webapi"
  ]
}
```

For development-only dependencies, use `bs-dev-dependencies`:

```json
{
  "bs-dev-dependencies": [
    "@glennsl/bs-jest"
  ]
}
```

Sources: [docs/docson/build-schema.json:394-400]()

## JSX Configuration

ReScript supports JSX syntax for React and other frameworks. Configure JSX processing with the `jsx` field:

```mermaid
graph TD
    A["jsx Configuration"] --> B["version: 4"]
    A --> C["module: React module name"]
    A --> D["preserve: Boolean"]
    
    C --> E["react (default)"]
    C --> F["custom module name"]
    
    D --> G["true: Keep JSX in output"]
    D --> H["false: Transform to function calls"]
```

Example configuration:

```json
{
  "jsx": {
    "version": 4,
    "module": "react"
  }
}
```

For non-React JSX (since v11.1):

```json
{
  "jsx": {
    "version": 4,
    "module": "Preact"
  }
}
```

To preserve JSX in the output (for frameworks that process JSX at runtime):

```json
{
  "jsx": {
    "version": 4,
    "module": "react",
    "preserve": true
  }
}
```

Sources: [docs/docson/build-schema.json:302-320]()

## Compiler Options

### Warning Configuration

Control compiler warnings with the `warnings` field:

```json
{
  "warnings": {
    "number": "+a-4-9-20-41-50-102",
    "error": true
  }
}
```

This configuration:
- Enables all warnings (`+a`)
- Disables specific warnings (`-4-9-20-41-50-102`)
- Treats warnings as errors (`error: true`)

Sources: [docs/docson/build-schema.json:428-449]()

### Compiler Flags

Pass additional flags to the ReScript compiler with the `bsc-flags` field:

```json
{
  "bsc-flags": ["-open Belt", "-w -3-6"]
}
```

Sources: [docs/docson/build-schema.json:321-346]()

## Namespacing

The `namespace` field controls how modules are namespaced to avoid naming conflicts:

```json
{
  "namespace": true
}
```

This uses the package name as a namespace prefix for all modules.

You can also specify a custom namespace:

```json
{
  "namespace": "MyApp"
}
```

Sources: [docs/docson/build-schema.json:38-49]()

## Tool Integration

### PPX Macros

Configure PPX (PreProcessor eXtensions) with the `ppx-flags` field:

```json
{
  "ppx-flags": [
    "rescript-relay/ppx",
    ["my-custom-ppx/ppx", "--flag1", "--flag2"]
  ]
}
```

Sources: [docs/docson/build-schema.json:94-109](), [docs/docson/build-schema.json:452-457]()

### GenType

Configure [GenType](https://github.com/cristianoc/genType) for TypeScript integration:

```json
{
  "gentypeconfig": {
    "path": "gentypeconfig.json"
  }
}
```

Sources: [docs/docson/build-schema.json:293-301](), [docs/docson/build-schema.json:420-423]()

### Reanalyze

Configure the [Reanalyze](https://github.com/rescript-association/reanalyze) static analysis tool:

```json
{
  "reanalyze": {
    "analysis": ["dce", "exception"],
    "suppress": ["src/bindings"],
    "unsuppress": ["src/bindings/ImportantBinding.res"],
    "transitive": false
  }
}
```

This configuration:
- Enables dead code elimination and exception analysis
- Suppresses analysis for the `src/bindings` directory
- Re-enables analysis for a specific file
- Disables transitive dead code reporting

Sources: [docs/docson/build-schema.json:63-93](), [docs/docson/build-schema.json:480-483]()

## Editor Integration

Configure editor features with the `editor` field:

```json
{
  "editor": {
    "autocomplete": {
      "int": ["IntUtils", "IntExt"],
      "string": ["StringUtils"]
    }
  }
}
```

This extends autocompletion for specific types with values from the specified modules.

Sources: [docs/docson/build-schema.json:347-364](), [docs/docson/build-schema.json:484-487]()

## Advanced Configuration

### Uncurried Mode

Enable uncurried function calling convention (introduced in ReScript 10):

```json
{
  "uncurried": true
}
```

Sources: [docs/docson/build-schema.json:416-419]()

### External Standard Library

Use an external standard library instead of the one bundled with ReScript:

```json
{
  "external-stdlib": "@rescript/std"
}
```

Sources: [docs/docson/build-schema.json:466-469]()

### Post-Build Processing

Run commands after successful builds:

```json
{
  "js-post-build": {
    "cmd": "node ./scripts/post-process.js"
  }
}
```

Sources: [docs/docson/build-schema.json:123-130](), [docs/docson/build-schema.json:458-461]()

## Configuration Schema Evolution

The ReScript configuration schema has evolved over time, with notable changes:

1. Renamed from `bsconfig.json` to `rescript.json` (backward compatibility maintained)
2. Added support for uncurried mode in ReScript 10
3. Added support for custom JSX modules in ReScript 11.1
4. Enhanced editor integration features

The schema is defined using JSON Schema Draft-04 and includes detailed descriptions for each option.

Sources: [docs/docson/build-schema.json:1-3]()

---

# Page: Build Configuration Schema

# Build Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docson/build-schema.json](docs/docson/build-schema.json)

</details>



This document provides a comprehensive reference for the ReScript build configuration schema, which defines the structure and options available in the `rescript.json` file (previously `bsconfig.json`). This schema controls how the ReScript compiler processes your project, including source file locations, output formats, compiler flags, and tool integrations.

For information about the build system architecture that uses this configuration, see [Build System Architecture](#2.2).

## Overview

The ReScript build configuration is a JSON file that follows a specific schema defined in [docs/docson/build-schema.json](). This schema validates the structure and options available in your project's `rescript.json` file, which is the central configuration file for ReScript projects.

```mermaid
graph TD
    A["rescript.json"] --> B["ReScript Build System"]
    B --> C["Compiler (bsc.exe)"]
    B --> D["File Watcher"]
    B --> E["Dependency Resolution"]
    C --> F["JavaScript Output"]
    C --> G["TypeScript Definitions"]
```

Sources: [docs/docson/build-schema.json:366-373]()

## Required Fields

Every valid ReScript configuration must include at least these fields:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | The name of your package |
| `sources` | string \| array \| object | Source code location(s) |

Sources: [docs/docson/build-schema.json:489-491]()

## Configuration Structure

The configuration schema supports the following top-level fields:

```mermaid
graph TD
    A["rescript.json"] --> B["Core Configuration"]
    A --> C["Source Configuration"]
    A --> D["Dependency Management"]
    A --> E["Compiler Options"]
    A --> F["Tool Integration"]
    
    B --> B1["name"]
    B --> B2["version"]
    B --> B3["namespace"]
    
    C --> C1["sources"]
    C --> C2["ignored-dirs"]
    C --> C3["package-specs"]
    C --> C4["suffix"]
    
    D --> D1["bs-dependencies"]
    D --> D2["bs-dev-dependencies"]
    D --> D3["bs-external-includes"]
    D --> D4["external-stdlib"]
    
    E --> E1["bsc-flags"]
    E --> E2["warnings"]
    E --> E3["uncurried"]
    E --> E4["jsx"]
    E --> E5["ppx-flags"]
    E --> E6["pp-flags"]
    
    F --> F1["gentypeconfig"]
    F --> F2["reanalyze"]
    F --> F3["js-post-build"]
    F --> F4["editor"]
```

Sources: [docs/docson/build-schema.json:369-488]()

## Core Configuration

### Name and Version

```json
{
  "name": "my-rescript-project",
  "version": "1.0.0"
}
```

- `name` (required): Package name
- `version`: Semantic version of the ReScript library

Sources: [docs/docson/build-schema.json:374-377]()

### Namespace

The `namespace` field controls how modules are namespaced to avoid naming conflicts:

```json
{
  "namespace": true  // Use package name as namespace
}
```

Or with a custom namespace:

```json
{
  "namespace": "MyCustomNamespace"
}
```

Sources: [docs/docson/build-schema.json:378-381](), [docs/docson/build-schema.json:38-49]()

## Source Configuration

### Sources

The `sources` field defines where your ReScript source files are located. It can be specified in several ways:

1. A single directory string:
   ```json
   {
     "sources": "src"
   }
   ```

2. An array of directories:
   ```json
   {
     "sources": ["src", "test"]
   }
   ```

3. A complex configuration with subdirectories:
   ```json
   {
     "sources": [
       {
         "dir": "src",
         "subdirs": true
       },
       {
         "dir": "test",
         "type": "dev"
       }
     ]
   }
   ```

Sources: [docs/docson/build-schema.json:382-385](), [docs/docson/build-schema.json:158-292]()

### Source Item Configuration

Each source item can have the following properties:

| Property | Type | Description |
|----------|------|-------------|
| `dir` | string | Directory name |
| `type` | enum | Can be "dev" for development-only code |
| `files` | array \| object | Explicit file list or pattern matching |
| `subdirs` | boolean \| object | Whether to include subdirectories |
| `public` | array \| "all" | Which modules to expose (default: "all") |
| `resources` | array | Non-ReScript files to include |
| `group` | string \| object | Unique name for internal dependencies |

Sources: [docs/docson/build-schema.json:158-276]()

### Package Specifications

The `package-specs` field defines the JavaScript module format for output files:

```json
{
  "package-specs": {
    "module": "commonjs",
    "in-source": false
  }
}
```

Or multiple output formats:

```json
{
  "package-specs": [
    {
      "module": "commonjs",
      "in-source": false
    },
    {
      "module": "esmodule",
      "in-source": true
    }
  ]
}
```

Available module formats:
- `commonjs` (default)
- `esmodule`
- `es6` (deprecated)
- `es6-global` (deprecated)

The `in-source` option determines whether output files are generated alongside source files or in a separate output directory.

Sources: [docs/docson/build-schema.json:462-465](), [docs/docson/build-schema.json:4-61]()

### Output File Suffix

The `suffix` field specifies the extension for generated JavaScript files:

```json
{
  "suffix": ".mjs"
}
```

Default is `.js`. May contain letters, digits, "-", "_", and "." and must end with .js, .mjs, or .cjs.

Sources: [docs/docson/build-schema.json:477-479](), [docs/docson/build-schema.json:8-11]()

## Dependency Management

### ReScript Dependencies

```json
{
  "bs-dependencies": ["@rescript/core", "rescript-react"],
  "bs-dev-dependencies": ["@rescript/test"]
}
```

- `bs-dependencies`: ReScript dependencies of the library (like in package.json)
- `bs-dev-dependencies`: ReScript dev dependencies

Both fields search for packages in `node_modules`.

Sources: [docs/docson/build-schema.json:394-400](), [docs/docson/build-schema.json:113-122]()

### External Includes and Stdlib

```json
{
  "bs-external-includes": ["vendor/includes"],
  "external-stdlib": "@rescript/std"
}
```

- `bs-external-includes`: External include directories (rarely needed)
- `external-stdlib`: Use an external stdlib library instead of the one shipped with the compiler

Sources: [docs/docson/build-schema.json:466-476]()

## Compiler Options

### Compiler Flags

The `bsc-flags` field passes flags directly to the ReScript compiler:

```json
{
  "bsc-flags": ["-open Belt", "-w -9"]
}
```

Default: `["-no-alias-deps"]`

Sources: [docs/docson/build-schema.json:424-427](), [docs/docson/build-schema.json:321-346]()

### Warnings Configuration

```json
{
  "warnings": {
    "number": "+a-4-9-20-41-50-102",
    "error": true
  }
}
```

- `number`: Warning flags (default: "+a-4-9-20-41-50-102")
- `error`: Whether to treat warnings as errors (default: true)

Sources: [docs/docson/build-schema.json:428-449]()

### Uncurried Mode

```json
{
  "uncurried": true
}
```

Enables the uncurried function calling convention.

Sources: [docs/docson/build-schema.json:416-419]()

### JSX Configuration

```json
{
  "jsx": {
    "version": 4,
    "module": "react",
    "preserve": false
  }
}
```

- `version`: JSX version (currently only 4 is supported)
- `module`: JSX module name ("react" or any valid module name for generic JSX transform)
- `preserve`: Whether to preserve JSX in the output

Sources: [docs/docson/build-schema.json:412-415](), [docs/docson/build-schema.json:302-320]()

### PPX and Preprocessor Flags

```json
{
  "ppx-flags": ["rescript-relay/ppx"],
  "pp-flags": "pp/syntax.exe"
}
```

- `ppx-flags`: PPX macros to pass to the compiler
- `pp-flags`: Preprocessors to pass to the compiler

Both search for binaries in `node_modules`.

Sources: [docs/docson/build-schema.json:450-457](), [docs/docson/build-schema.json:94-112]()

## Tool Integration

### GenType Configuration

```json
{
  "gentypeconfig": {
    "path": "node_modules/gentype"
  }
}
```

Configures [genType](https://github.com/cristianoc/genType), a tool for generating TypeScript type definitions from ReScript code.

Sources: [docs/docson/build-schema.json:420-423](), [docs/docson/build-schema.json:293-301]()

### Reanalyze Configuration

```json
{
  "reanalyze": {
    "analysis": ["dce", "exception"],
    "suppress": ["src/bindings"],
    "unsuppress": ["src/bindings/SomeBinding.res"],
    "transitive": false
  }
}
```

Configures [reanalyze](https://github.com/rescript-association/reanalyze), a static code analysis tool for ReScript:

- `analysis`: Types of analysis to activate ("dce", "exception", "termination")
- `suppress`: Paths to exclude from analysis
- `unsuppress`: Specific paths inside suppressed folders to include
- `transitive`: Whether to report transitively dead items

Sources: [docs/docson/build-schema.json:480-483](), [docs/docson/build-schema.json:63-93]()

### Post-Build Hook

```json
{
  "js-post-build": {
    "cmd": "node ./scripts/post-process.js"
  }
}
```

Experimental post-processing hook. The build system will invoke `cmd ${file}` whenever a file changes.

Sources: [docs/docson/build-schema.json:458-461](), [docs/docson/build-schema.json:123-130]()

### Editor Configuration

```json
{
  "editor": {
    "autocomplete": {
      "int": ["IntUtils", "IntExt"]
    }
  }
}
```

Configures editor functionality, such as extending autocompletion for built-in types with additional modules.

Sources: [docs/docson/build-schema.json:484-487](), [docs/docson/build-schema.json:347-364]()

## Advanced Configuration

### Ignored Directories

```json
{
  "ignored-dirs": ["node_modules", "build"]
}
```

Directories that the build system will not look into.

Sources: [docs/docson/build-schema.json:386-392]()

### Rule Generators

```json
{
  "generators": [
    {
      "name": "ocamllex",
      "command": "ocamllex.opt $in -o $out"
    }
  ],
  "cut-generators": false
}
```

- `generators`: Pre-defined rules for generating code during development
- `cut-generators`: Whether to ignore generators and cut dependency on generator tools

Sources: [docs/docson/build-schema.json:401-411](), [docs/docson/build-schema.json:131-157]()

## Schema Validation

The ReScript build configuration schema follows the JSON Schema Draft-04 specification. All paths in the configuration must be in Unix format (foo/bar), as the build system normalizes them for other platforms internally.

Sources: [docs/docson/build-schema.json:1-2](), [docs/docson/build-schema.json:366-368]()

## Configuration Resolution

```mermaid
graph TD
    A["Project Root"] --> B["rescript.json"]
    A --> C["package.json"]
    B --> D["ReScript Build System"]
    C --> E["node_modules/.bin/rescript"]
    E --> D
    D --> F["Compiler (bsc.exe)"]
    D --> G["File Watcher"]
    F --> H["JavaScript Output"]
    F --> I["TypeScript Definitions"]
    
    subgraph "Configuration Resolution"
        J["1. Load rescript.json"]
        K["2. Resolve dependencies"]
        L["3. Apply compiler options"]
        M["4. Configure tool integrations"]
        N["5. Set up build targets"]
    end
    
    D --> J
    J --> K
    K --> L
    L --> M
    M --> N
```

Sources: [docs/docson/build-schema.json:366-491]()

---

# Page: Configuration Options Reference

# Configuration Options Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docson/build-schema.json](docs/docson/build-schema.json)
- [rewatch/CompilerConfigurationSpec.md](rewatch/CompilerConfigurationSpec.md)
- [rewatch/src/build.rs](rewatch/src/build.rs)
- [rewatch/src/build/build_types.rs](rewatch/src/build/build_types.rs)
- [rewatch/src/build/clean.rs](rewatch/src/build/clean.rs)
- [rewatch/src/build/compile.rs](rewatch/src/build/compile.rs)
- [rewatch/src/build/deps.rs](rewatch/src/build/deps.rs)
- [rewatch/src/build/packages.rs](rewatch/src/build/packages.rs)
- [rewatch/src/build/parse.rs](rewatch/src/build/parse.rs)
- [rewatch/src/build/read_compile_state.rs](rewatch/src/build/read_compile_state.rs)
- [rewatch/src/cli.rs](rewatch/src/cli.rs)
- [rewatch/src/config.rs](rewatch/src/config.rs)
- [rewatch/src/helpers.rs](rewatch/src/helpers.rs)
- [rewatch/src/main.rs](rewatch/src/main.rs)
- [rewatch/src/project_context.rs](rewatch/src/project_context.rs)
- [rewatch/src/sourcedirs.rs](rewatch/src/sourcedirs.rs)
- [rewatch/src/watcher.rs](rewatch/src/watcher.rs)
- [rewatch/testrepo/package.json](rewatch/testrepo/package.json)
- [rewatch/testrepo/yarn.lock](rewatch/testrepo/yarn.lock)
- [rewatch/tests/compile.sh](rewatch/tests/compile.sh)
- [rewatch/tests/experimental.sh](rewatch/tests/experimental.sh)
- [rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt](rewatch/tests/snapshots/bs-dev-dependency-used-by-non-dev-source.txt)
- [rewatch/tests/snapshots/dependency-cycle.txt](rewatch/tests/snapshots/dependency-cycle.txt)
- [rewatch/tests/snapshots/remove-file.txt](rewatch/tests/snapshots/remove-file.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt](rewatch/tests/snapshots/rename-file-internal-dep-namespace.txt)
- [rewatch/tests/snapshots/rename-file-internal-dep.txt](rewatch/tests/snapshots/rename-file-internal-dep.txt)
- [rewatch/tests/snapshots/rename-file-with-interface.txt](rewatch/tests/snapshots/rename-file-with-interface.txt)
- [rewatch/tests/snapshots/rename-file.txt](rewatch/tests/snapshots/rename-file.txt)
- [rewatch/tests/snapshots/rename-interface-file.txt](rewatch/tests/snapshots/rename-interface-file.txt)

</details>



This page provides a comprehensive reference for all configuration options available in `rescript.json` (or `bsconfig.json`). It covers individual fields, their types, valid values, and how they affect compilation behavior.

For an overview of the configuration schema structure and how to organize sources, see [Build Configuration Schema](#5.1).

## Purpose and Scope

This reference documents:
- All `rescript.json` configuration fields and their effects
- Compiler flags and warning configuration
- JSX transformation options
- PPX and preprocessor configuration
- Experimental features
- Command-line overrides
- Deprecated fields and migration paths

## Configuration Processing Flow

```mermaid
graph TB
    ConfigFile["rescript.json<br/>or bsconfig.json"]
    Parse["Config::new()<br/>config.rs:447-452"]
    Deserialize["serde deserialization<br/>with deprecation tracking<br/>config.rs:455-475"]
    Validate["handle_deprecations()<br/>config.rs:726-795"]
    
    subgraph "Runtime Processing"
        CompilerArgs["get_compiler_args<br/>config.rs:518-633"]
        WarningArgs["get_warning_args<br/>config.rs:598-633"]
        JsxArgs["get_jsx_args<br/>config.rs:518-529"]
        PpxFlags["flatten_ppx_flags<br/>config.rs:357-414"]
    end
    
    subgraph "CLI Overrides"
        WarnError["--warn-error flag<br/>cli.rs:214-219"]
        Filter["--filter flag<br/>cli.rs:183-188"]
    end
    
    ConfigFile --> Parse
    Parse --> Deserialize
    Deserialize --> Validate
    
    Validate --> CompilerArgs
    Validate --> WarningArgs
    Validate --> JsxArgs
    Validate --> PpxFlags
    
    WarnError --> WarningArgs
    Filter --> CompilerArgs
    
    CompilerArgs --> BSC["bsc.exe invocation"]
    WarningArgs --> BSC
    JsxArgs --> BSC
    PpxFlags --> BSC
```

**Sources:** [rewatch/src/config.rs:445-795](), [rewatch/src/cli.rs:213-219](), [rewatch/src/build/compile.rs:448-535]()

## Core Configuration Fields

### name (required)

```json
{
  "name": "my-package"
}
```

**Type:** string  
**Required:** Yes  
**Description:** Package name used for namespace generation and dependency resolution. Must match the `name` field in `package.json` for proper dependency resolution.

**Warning:** Mismatches between `package.json` and `rescript.json` names will emit warnings during build.

**Sources:** [docs/docson/build-schema.json:359-362](), [rewatch/src/build/packages.rs:451-461]()

### version

```json
{
  "version": "1.0.0"
}
```

**Type:** string  
**Description:** Semantic version of the ReScript library. Informational only.

**Sources:** [docs/docson/build-schema.json:355-358]()

### namespace

```json
{
  "namespace": true,
  // OR
  "namespace": "CustomNamespace",
  // OR
  "namespace": false
}
```

**Type:** boolean | string  
**Default:** `false`  
**Description:** Controls module namespacing to prevent naming collisions.

- `false`: No namespace (modules accessible directly)
- `true`: Auto-generated namespace from package name (converted to PascalCase)
- `"CustomNamespace"`: Explicit namespace name (must be UPPERCASE or PascalCase)

**Implementation:** [rewatch/src/config.rs:482-516]()

The namespace is converted using the `namespace_from_package_name` function:

```mermaid
graph LR
    Input["Package name<br/>e.g. 'my-lib'"]
    Transform["namespace_from_package_name<br/>config.rs:416-443"]
    Output["Namespace<br/>e.g. 'MyLib'"]
    
    Input --> Transform
    Transform --> Output
    
    Rules["Rules:<br/>- Convert '-' and '/' to capitals<br/>- Filter invalid chars<br/>- Start with capital"]
    Transform -.-> Rules
```

**Sources:** [docs/docson/build-schema.json:363-366](), [rewatch/src/config.rs:416-516]()

### sources (required)

```json
{
  "sources": "src",
  // OR
  "sources": ["src", "test"],
  // OR
  "sources": {
    "dir": "src",
    "subdirs": true,
    "type": "dev"
  }
}
```

**Type:** string | array | object  
**Required:** Yes  
**Description:** Source directories to compile. See [Build Configuration Schema](#5.1) for detailed structure.

**Sources:** [docs/docson/build-schema.json:367-370](), [rewatch/src/config.rs:277-291]()

## Module Output Configuration

### package-specs

```json
{
  "package-specs": {
    "module": "esmodule",
    "in-source": true,
    "suffix": ".mjs"
  },
  // OR multiple outputs
  "package-specs": [
    {"module": "commonjs", "in-source": false},
    {"module": "esmodule", "in-source": true, "suffix": ".mjs"}
  ]
}
```

**Type:** object | array  
**Default:** `{"module": "commonjs", "in-source": true, "suffix": ".js"}`

**Fields:**
- `module`: Output format - `"commonjs"` | `"esmodule"` | `"es6"` (deprecated) | `"es6-global"` (deprecated)
- `in-source`: If `true`, generates JS alongside source files; if `false`, outputs to `lib/js/` or `lib/es6/`
- `suffix`: File extension for generated JS (must end with `.js`, `.mjs`, or `.cjs`)

**Deprecation warnings:** Using `"es6"` or `"es6-global"` will emit warnings suggesting `"esmodule"` instead.

**Sources:** [docs/docson/build-schema.json:4-62, 459-462](), [rewatch/src/config.rs:148-172, 635-645](), [rewatch/src/build.rs:431-436]()

### suffix

```json
{
  "suffix": ".mjs"
}
```

**Type:** string  
**Default:** `.js`  
**Description:** Global suffix for generated JavaScript files. Can be overridden per `package-specs` entry. Must contain only letters, digits, `-`, `_`, `.` and end with `.js`, `.mjs`, or `.cjs`.

**Sources:** [docs/docson/build-schema.json:8-11, 474-476](), [rewatch/src/config.rs:284]()

## Dependencies Configuration

```mermaid
graph TB
    subgraph "Configuration Fields"
        Deps["dependencies<br/>array of string"]
        DevDeps["dev-dependencies<br/>array of string"]
        BsDeps["bs-dependencies<br/>(deprecated)"]
        BsDevDeps["bs-dev-dependencies<br/>(deprecated)"]
    end
    
    subgraph "Processing"
        Read["read_dependencies<br/>packages.rs:287-383"]
        Resolve["try_package_path<br/>helpers.rs:158-246"]
        NodeModules["node_modules/<br/>resolution"]
    end
    
    subgraph "Build Behavior"
        LocalDep["is_local_dep flag<br/>affects warning compilation"]
        DevBuild["Dev dependencies only<br/>built if is_local_dep=true<br/>packages.rs:296-299"]
    end
    
    Deps --> Read
    DevDeps --> Read
    BsDeps -.->|"emits warning"| Deps
    BsDevDeps -.->|"emits warning"| DevDeps
    
    Read --> Resolve
    Resolve --> NodeModules
    
    Read --> LocalDep
    Read --> DevBuild
```

### dependencies

```json
{
  "dependencies": [
    "@rescript/core",
    "rescript-relay"
  ]
}
```

**Type:** array of string  
**Description:** ReScript packages this project depends on. Searched in `node_modules/`.

**Sources:** [docs/docson/build-schema.json:386-389](), [rewatch/src/config.rs:285-286]()

### dev-dependencies

```json
{
  "dev-dependencies": [
    "@rescript/webapi"
  ]
}
```

**Type:** array of string  
**Description:** ReScript packages used only in development (e.g., for test files marked with `"type": "dev"`). Only built if the package is a local dependency.

**Sources:** [docs/docson/build-schema.json:390-393](), [rewatch/src/config.rs:287](), [rewatch/src/build/packages.rs:296-299]()

### bs-dependencies (deprecated)

**Type:** array of string  
**Status:** Deprecated - use `dependencies` instead  
**Description:** Legacy field that overwrites `dependencies`. Emits deprecation warning during build.

**Sources:** [docs/docson/build-schema.json:378-381](), [rewatch/src/config.rs:289-290](), [rewatch/src/build.rs:422-424]()

### bs-dev-dependencies (deprecated)

**Type:** array of string  
**Status:** Deprecated - use `dev-dependencies` instead  
**Description:** Legacy field that overwrites `dev-dependencies`. Emits deprecation warning during build.

**Sources:** [docs/docson/build-schema.json:382-385](), [rewatch/src/config.rs:292-293](), [rewatch/src/build.rs:425-427]()

## Compilation Flags

### compiler-flags

```json
{
  "compiler-flags": [
    "-no-alias-deps",
    "-bs-no-version-header"
  ]
}
```

**Type:** array of string | array of array  
**Default:** `["-no-alias-deps"]`  
**Description:** Flags passed directly to `bsc.exe`. Can be specified as strings or nested arrays. Strings are split on spaces.

**Flattening behavior:**
```json
// These are equivalent:
["flag1 flag2"]
[["flag1", "flag2"]]
["flag1", "flag2"]
```

**Sources:** [docs/docson/build-schema.json:321-331, 417-424](), [rewatch/src/config.rs:297-298, 337-353]()

### bsc-flags (deprecated)

**Type:** array of string | array of array  
**Status:** Deprecated - use `compiler-flags` instead  
**Description:** Legacy field that overwrites `compiler-flags`. Emits deprecation warning.

**Sources:** [docs/docson/build-schema.json:417-420](), [rewatch/src/config.rs:300-301](), [rewatch/src/build.rs:428-430]()

### warnings

```json
{
  "warnings": {
    "number": "+A-4-9-20-41-50-102",
    "error": true,
    // OR
    "error": "+3+8+11"
  }
}
```

**Type:** object  
**Fields:**
- `number`: Warning flags string (default: `"+a-4-9-20-41-50-102"`)
- `error`: `true` (all warnings as errors) | `false` | string (specific warnings as errors)

**Warning Flag Reference:**

| Flag | Description |
|------|-------------|
| `A` or `a` | All warnings |
| `+N` | Enable warning N |
| `-N` | Disable warning N |
| `+a-4-9` | All warnings except 4 and 9 |

Common warning numbers: 4 (fragile pattern), 9 (missing fields), 20 (unused function), 41 (ambiguous name), 50 (unexpected documentation), 102 (deprecated feature).

**Command-line override:** The `--warn-error` flag takes precedence over `warnings.error`.

**Sources:** [docs/docson/build-schema.json:425-446](), [rewatch/src/config.rs:182-186, 598-633](), [rewatch/src/cli.rs:214-219]()

### Warning Resolution Hierarchy

```mermaid
graph TB
    CLI["--warn-error CLI flag<br/>cli.rs:214-219"]
    ConfigError["warnings.error<br/>in rescript.json"]
    ConfigNumber["warnings.number<br/>in rescript.json"]
    Default["Default warnings<br/>+a-4-9-20-41-50-102"]
    
    Check1{{"CLI flag present?"}}
    Check2{{"warnings.error present?"}}
    Check3{{"warnings.number present?"}}
    
    BSC["bsc.exe args:<br/>-w &lt;number&gt;<br/>-warn-error &lt;error&gt;"]
    
    CLI --> Check1
    Check1 -->|Yes| Use1["Use CLI flag<br/>for -warn-error"]
    Check1 -->|No| Check2
    
    Check2 -->|Yes| ConfigError
    Check2 -->|No| NoError["No -warn-error flag"]
    
    ConfigError --> Use2["Add -warn-error &lt;value&gt;"]
    
    Check3 -->|Yes| ConfigNumber
    Check3 -->|No| Default
    
    ConfigNumber --> Use3["Add -w &lt;number&gt;"]
    Default --> Use3
    
    Use1 --> BSC
    Use2 --> BSC
    NoError --> BSC
    Use3 --> BSC
    
    Note["Note: Only applies to<br/>local dependencies<br/>(is_local_dep=true)"]
    
    Check1 -.-> Note
```

**Sources:** [rewatch/src/config.rs:598-633](), [rewatch/src/build/parse.rs:298](), [rewatch/src/cli.rs:214-219]()

### ppx-flags

```json
{
  "ppx-flags": [
    "rescript-relay/ppx",
    ["sury-ppx/ppx", "--config", "sury.json"]
  ]
}
```

**Type:** array of (string | array)  
**Description:** PPX preprocessors to apply. Each entry can be:
- A string: package path to PPX binary (e.g., `"pkg/ppx"`)
- An array: `[ppx_path, ...args]` for PPX with arguments

**Resolution:**
- Paths starting with `.` are resolved relative to the current package
- Other paths are resolved via `node_modules/`
- Each entry generates `-ppx <path> [args]` flags

**Sources:** [docs/docson/build-schema.json:94-109, 447-450](), [rewatch/src/config.rs:294-295, 357-414]()

### pp-flags

```json
{
  "pp-flags": "package/preprocessor"
}
```

**Type:** string  
**Status:** Not supported in rewatch  
**Description:** Preprocessor command. Generates `-pp` flag for `bsc.exe`.

**Sources:** [docs/docson/build-schema.json:110-112, 451-454]()

## JSX Configuration

```json
{
  "jsx": {
    "version": 4,
    "module": "react",
    "mode": "automatic",
    "preserve": false
  }
}
```

### jsx.version

**Type:** number  
**Valid values:** `4`  
**Description:** JSX transformation version. Version 3 is no longer supported; only version 4 is valid.

**Sources:** [docs/docson/build-schema.json:305-309](), [rewatch/src/config.rs:211, 518-529]()

### jsx.module

**Type:** string  
**Valid values:** `"react"` | any valid module name  
**Default:** `"react"`  
**Description:** Module providing JSX runtime. Since v11.1, can be any module name for generic JSX transforms.

**Generated flags:** `-bs-jsx-module <module>`

**Sources:** [docs/docson/build-schema.json:310-313](), [rewatch/src/config.rs:212, 547-560]()

### jsx.mode

**Type:** string  
**Valid values:** `"classic"` | `"automatic"`  
**Description:** JSX transformation mode:
- `"classic"`: Requires explicit React import, uses `React.createElement`
- `"automatic"`: Auto-imports JSX runtime, uses `jsx()` function

**Generated flags:** `-bs-jsx-mode <mode>`

**Sources:** [docs/docson/build-schema.json:213](), [rewatch/src/config.rs:196-199, 531-545]()

### jsx.preserve

**Type:** boolean  
**Default:** `false`  
**Description:** If `true`, preserves JSX syntax in output (does not transform to function calls). Requires `version` to be set.

**Generated flags:** `-bs-jsx-preserve` (when `true`)

**Sources:** [docs/docson/build-schema.json:314-317](), [rewatch/src/config.rs:216, 562-570]()

### JSX Flag Generation

```mermaid
graph TB
    JSXConfig["jsx config in<br/>rescript.json"]
    
    subgraph "Field Processing"
        Version["version: 4<br/>→ -bs-jsx 4"]
        Module["module: 'react'<br/>→ -bs-jsx-module react"]
        Mode["mode: 'automatic'<br/>→ -bs-jsx-mode automatic"]
        Preserve["preserve: true<br/>→ -bs-jsx-preserve"]
    end
    
    subgraph "Methods in Config"
        GetJsx["get_jsx_args()<br/>config.rs:518-529"]
        GetModule["get_jsx_module_args()<br/>config.rs:547-560"]
        GetMode["get_jsx_mode_args()<br/>config.rs:531-545"]
        GetPreserve["get_jsx_preserve_args()<br/>config.rs:562-570"]
    end
    
    Combine["Combined in<br/>parser_args()<br/>parse.rs:292-314"]
    
    BSC["bsc.exe flags"]
    
    JSXConfig --> Version
    JSXConfig --> Module
    JSXConfig --> Mode
    JSXConfig --> Preserve
    
    Version --> GetJsx
    Module --> GetModule
    Mode --> GetMode
    Preserve --> GetPreserve
    
    GetJsx --> Combine
    GetModule --> Combine
    GetMode --> Combine
    GetPreserve --> Combine
    
    Combine --> BSC
```

**Sources:** [rewatch/src/config.rs:518-570](), [rewatch/src/build/parse.rs:292-314]()

## Experimental Features

```json
{
  "experimental-features": {
    "LetUnwrap": true
  }
}
```

**Type:** object with feature keys  
**Valid features:** `"LetUnwrap"`  
**Description:** Enables experimental compiler features. Each feature is a boolean flag.

### LetUnwrap

Enables the `let?` syntax for unwrapping options/results:

```rescript
// Instead of:
let value = switch maybeValue {
| Some(v) => v
| None => /* ... */
}

// Use:
let? value = maybeValue
```

**Generated flags:** `-enable-experimental LetUnwrap` (repeated flag pattern)

**Validation:** Unknown feature names cause parse errors with helpful messages listing available features.

**Sources:** [docs/docson/build-schema.json:485-495](), [rewatch/src/config.rs:238-271, 572-589]()

## Reanalyze Configuration

```json
{
  "reanalyze": {
    "analysis": ["dce", "exception", "termination"],
    "suppress": ["src/bindings"],
    "unsuppress": ["src/bindings/Important.res"],
    "transitive": false
  }
}
```

**Type:** object  
**Status:** Configuration supported but tool execution not integrated in rewatch  
**Description:** Configures the Reanalyze static analysis tool.

### reanalyze.analysis

**Type:** array of string  
**Valid values:** `"dce"` | `"exception"` | `"termination"`  
**Description:** Types of analysis to perform:
- `"dce"`: Dead code elimination analysis
- `"exception"`: Uncaught exception analysis  
- `"termination"`: Infinite loop detection

### reanalyze.suppress

**Type:** array of string  
**Description:** Paths to exclude from analysis (e.g., `["src/bindings"]`). Useful for third-party code.

### reanalyze.unsuppress

**Type:** array of string  
**Description:** Specific files inside suppressed folders to re-include in analysis.

### reanalyze.transitive

**Type:** boolean  
**Default:** `false`  
**Description:** Whether to report transitively dead items.

**Sources:** [docs/docson/build-schema.json:63-93, 477-480]()

## Editor Configuration

```json
{
  "editor": {
    "autocomplete": {
      "int": ["IntUtils", "IntExt"],
      "string": ["StringHelpers"]
    }
  }
}
```

**Type:** object  
**Description:** Configuration for editor tooling (VS Code extension). Ignored by rewatch build system but used by `rescript-editor-analysis`.

### editor.autocomplete

**Type:** object mapping type names to module arrays  
**Description:** Extends autocompletion for built-in types by including additional modules. For example, mapping `"int"` to `["IntUtils"]` will show `IntUtils` functions in autocomplete for `int` values.

**Sources:** [docs/docson/build-schema.json:332-349, 481-484](), [rewatch/src/config.rs:312-313]()

## Command-Line Overrides

Several configuration options can be overridden via command-line flags:

### --warn-error

```bash
rescript build --warn-error "+3+8+11+12+26"
```

**Purpose:** Override `warnings.error` configuration  
**Precedence:** Takes priority over `rescript.json` setting  
**Applies to:** Local dependencies only (not `node_modules`)

**Sources:** [rewatch/src/cli.rs:214-219](), [rewatch/src/config.rs:598-633](), [rewatch/src/build.rs:503-518]()

### --filter

```bash
rescript build --filter "^(?!.*Test)"
```

**Purpose:** Filter source files by regex pattern  
**Use case:** Exclude test files during development  
**Type:** Regex pattern (Rust regex syntax)

**Sources:** [rewatch/src/cli.rs:183-188](), [rewatch/src/build/packages.rs:143-148]()

### --after-build

```bash
rescript build --after-build "npm test"
```

**Purpose:** Run command after successful compilation  
**Use cases:** Run tests, play sound, trigger deployment

**Sources:** [rewatch/src/cli.rs:191-196](), [rewatch/src/build.rs:82-84]()

### Command-Line Flag Processing

```mermaid
graph LR
    subgraph "CLI Parsing"
        Args["Command-line args"]
        ParseDefault["parse_with_default()<br/>cli.rs:64-84"]
        BuildArgs["BuildArgs struct<br/>cli.rs:221-248"]
    end
    
    subgraph "Build Initialization"
        InitBuild["initialize_build()<br/>build.rs:129-186"]
        State["BuildCommandState<br/>with overrides"]
    end
    
    subgraph "Override Application"
        WarnOverride["warn_error_override<br/>in BuildState"]
        FilterPackages["Filter in<br/>packages::make()"]
        AfterBuild["After successful<br/>compile"]
    end
    
    Args --> ParseDefault
    ParseDefault --> BuildArgs
    
    BuildArgs --> InitBuild
    InitBuild --> State
    
    State --> WarnOverride
    State --> FilterPackages
    State --> AfterBuild
    
    WarnOverride --> Parser["Applied in<br/>parser_args()<br/>parse.rs:276-314"]
    FilterPackages --> Match["matches_filter()<br/>packages.rs:143-148"]
```

**Sources:** [rewatch/src/cli.rs:64-248](), [rewatch/src/build.rs:129-186](), [rewatch/src/build/parse.rs:276-314]()

## Deprecated and Unsupported Fields

### Deprecated Fields (emit warnings)

| Field | Replacement | Behavior |
|-------|-------------|----------|
| `bs-dependencies` | `dependencies` | Overwrites new field, warns |
| `bs-dev-dependencies` | `dev-dependencies` | Overwrites new field, warns |
| `bsc-flags` | `compiler-flags` | Overwrites new field, warns |
| Package spec: `"es6"` | `"esmodule"` | Works but warns |
| Package spec: `"es6-global"` | `"esmodule"` | Works but warns |

**Warning emission:** [rewatch/src/build.rs:416-466]()

### Unsupported Fields (ignored in rewatch)

The following fields from legacy `bsconfig.json` are not supported by ReScript 12's rewatch build system:

| Field | Status |
|-------|--------|
| `ignored-dirs` | Ignored with warning |
| `generators` | Not implemented |
| `cut-generators` | Not implemented |
| `pp-flags` | Not implemented |
| `entries` | Not implemented |
| `use-stdlib` | Not implemented |
| `external-stdlib` | Not implemented |
| `bs-external-includes` | Not implemented |

**Detection:** Unknown and unsupported fields are tracked during deserialization and reported separately.

**Sources:** [rewatch/src/config.rs:697-724](), [rewatch/src/build.rs:468-480]()

### Field Validation

```mermaid
graph TB
    Deserialize["Config deserialization<br/>with serde_ignored<br/>config.rs:455-475"]
    
    subgraph "Field Tracking"
        Unknown["unknown_fields vec<br/>config.rs:327, 459-461"]
        Deprecated["deprecation_warnings vec<br/>config.rs:322-323"]
    end
    
    HandleDep["handle_deprecations()<br/>config.rs:726-795"]
    
    subgraph "Field Classification"
        IsUnsupported["is_unsupported_field()<br/>config.rs:713-724"]
        GetUnknown["get_unknown_fields()<br/>config.rs:697-703"]
        GetUnsupported["get_unsupported_fields()<br/>config.rs:705-711"]
    end
    
    subgraph "Warning Output"
        LogDep["log_deprecated_config_field<br/>build.rs:455-461"]
        LogUnsup["log_unsupported_config_field<br/>build.rs:468-473"]
        LogUnk["log_unknown_config_field<br/>build.rs:475-480"]
    end
    
    Deserialize --> Unknown
    Deserialize --> Deprecated
    
    Unknown --> HandleDep
    HandleDep --> IsUnsupported
    
    IsUnsupported --> GetUnknown
    IsUnsupported --> GetUnsupported
    
    GetUnknown --> LogUnk
    GetUnsupported --> LogUnsup
    Deprecated --> LogDep
    
    LogDep --> Console["stderr output"]
    LogUnsup --> Console
    LogUnk --> Console
```

**Sources:** [rewatch/src/config.rs:455-795](), [rewatch/src/build.rs:416-480]()

## JS Post-Build Hook

```json
{
  "js-post-build": {
    "cmd": "node scripts/post-process.js"
  }
}
```

**Type:** object  
**Description:** Command executed after each JavaScript file is compiled.

**Behavior difference from legacy bsb:**
- Legacy: Passes relative paths to the command
- Rewatch: Passes **absolute paths** for clarity

**Implementation:** The command is invoked as `cmd <absolute_path_to_js_file>` using shell on Unix or `cmd /C` on Windows.

**Sources:** [docs/docson/build-schema.json:223-228, 455-458](), [rewatch/src/config.rs:309-310](), [rewatch/src/build/compile.rs:24-49]()

## GenType Configuration

```json
{
  "gentypeconfig": {
    "path": "gentype",
    // ... other gentype settings
  }
}
```

**Type:** object (opaque JSON value)  
**Description:** Configuration for the gentype TypeScript definition generator. The structure is not validated by rewatch; it's passed to `bsc` which loads the gentype tool.

**Effect:** When present, adds `-bs-gentype` flag to compiler invocation.

**Sources:** [docs/docson/build-schema.json:219-221, 413-416](), [rewatch/src/config.rs:307-308, 591-596]()

## Configuration Schema Summary

| Category | Fields | Status |
|----------|--------|--------|
| **Required** | `name`, `sources` | Mandatory |
| **Core** | `version`, `namespace` | Optional |
| **Output** | `package-specs`, `suffix` | Optional (has defaults) |
| **Dependencies** | `dependencies`, `dev-dependencies` | Optional |
| **Flags** | `compiler-flags`, `warnings`, `ppx-flags` | Optional |
| **Transforms** | `jsx`, `experimental-features` | Optional |
| **Tools** | `gentypeconfig`, `reanalyze`, `editor` | Optional |
| **Hooks** | `js-post-build` | Optional |
| **Deprecated** | `bs-dependencies`, `bs-dev-dependencies`, `bsc-flags` | Migration warnings |
| **Unsupported** | `generators`, `pp-flags`, `ignored-dirs`, etc. | Ignored in v12 |

**Sources:** [docs/docson/build-schema.json:1-499](), [rewatch/src/config.rs:273-331]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)

</details>



## Purpose and Scope

This page provides an overview of the complete development workflow for the ReScript compiler, from setting up a local development environment to building, testing, and releasing the compiler. It covers the high-level process and key tools used by contributors and maintainers.

For detailed information on specific aspects:
- CI/CD pipeline configuration and jobs: see [CI/CD Pipeline](#6.1)
- Local build instructions and dependencies: see [Building from Source](#6.2)
- Test suite architecture and running tests: see [Testing Infrastructure](#6.3)
- Release procedures and tagging: see [Release Process](#6.4)
- Version constraint system: see [Version Management](#6.5)

## Development Lifecycle Overview

The ReScript compiler development workflow follows a standard open-source model with automated CI/CD integration. The workflow progresses through local development, automated testing, artifact generation, and release distribution.

```mermaid
graph TB
    LocalDev["Local Development"]
    PushPR["Push/PR to GitHub"]
    CIBuild["CI Build Job<br/>.github/workflows/ci.yml"]
    Tests["Test Jobs<br/>test-syntax, test-analysis, etc"]
    ArtifactGen["Artifact Generation<br/>artifacts.json"]
    PkgPrNew["pkg-pr-new Preview<br/>NPM preview packages"]
    TagBuild["Tag Build<br/>v*.*.* tags"]
    NPMPublish["NPM Publish<br/>rescript package"]
    CDNUpload["CDN Upload<br/>Cloudflare R2"]
    
    LocalDev --> PushPR
    PushPR --> CIBuild
    CIBuild --> Tests
    CIBuild --> ArtifactGen
    Tests --> PkgPrNew
    ArtifactGen --> PkgPrNew
    
    PushPR --> TagBuild
    TagBuild --> NPMPublish
    TagBuild --> CDNUpload
    
    style CIBuild fill:#f9f9f9
    style Tests fill:#f9f9f9
    style TagBuild fill:#f9f9f9
```

**Development Lifecycle Flow**

Sources: [.github/workflows/ci.yml:1-724](), [CONTRIBUTING.md:471-488]()

## Development Environment

ReScript is a multi-language project requiring several toolchains:

| Component | Language | Build Tool | Purpose |
|-----------|----------|------------|---------|
| Compiler (`bsc`) | OCaml | `dune` | Core compilation engine |
| Build System (`rewatch`) | Rust | `cargo` | File watching and orchestration |
| Legacy Build (`ninja`) | C++ | Python bootstrap | Legacy build system |
| Runtime/Stdlib | ReScript | `rescript` (self-hosted) | Standard library |
| Scripts | JavaScript/Node.js | N/A | Build automation |

The primary dependencies are:
- Node.js v22+ and Yarn
- OCaml 5.0+ (managed via `opam`)
- Rust toolchain (version specified in `rewatch/Cargo.toml`)
- C++ compiler toolchain
- Python ≤ 3.11 (for ninja build)

Sources: [CONTRIBUTING.md:13-24](), [CONTRIBUTING.md:39-94]()

## Build System Architecture

The project uses GNU Make as the top-level build orchestrator, coordinating builds across multiple toolchains.

```mermaid
graph TB
    Makefile["Makefile<br/>Top-level orchestrator"]
    
    subgraph "Build Targets"
        CompilerTarget["compiler target<br/>dune build"]
        RewatchTarget["rewatch target<br/>cargo build"]
        NinjaTarget["ninja target<br/>python configure.py"]
        LibTarget["lib target<br/>yarn workspace build"]
    end
    
    subgraph "Build Tools"
        Dune["dune<br/>OCaml build"]
        Cargo["cargo<br/>Rust build"]
        PythonBootstrap["python configure.py<br/>ninja bootstrap"]
        YarnWorkspace["yarn workspace<br/>ReScript build"]
    end
    
    subgraph "Executables"
        BscExe["bsc.exe<br/>compiler binary"]
        RescriptExe["rescript.exe<br/>rewatch binary"]
        NinjaExe["ninja.exe<br/>legacy build"]
    end
    
    subgraph "Scripts"
        CopyExes["scripts/copyExes.js<br/>Copy to platform bin"]
        BuildNinja["scripts/buildNinjaBinary.js<br/>Build ninja"]
        UpdateArtifacts["scripts/updateArtifactList.js<br/>Update artifact list"]
    end
    
    Makefile --> CompilerTarget
    Makefile --> RewatchTarget
    Makefile --> NinjaTarget
    Makefile --> LibTarget
    
    CompilerTarget --> Dune
    RewatchTarget --> Cargo
    NinjaTarget --> PythonBootstrap
    LibTarget --> YarnWorkspace
    
    Dune --> BscExe
    Cargo --> RescriptExe
    PythonBootstrap --> NinjaExe
    
    BscExe --> CopyExes
    RescriptExe --> CopyExes
    NinjaExe --> CopyExes
    
    CopyExes --> UpdateArtifacts
    NinjaTarget -.-> BuildNinja
```

**Build System Component Relationships**

### Key Make Targets

The `Makefile` defines several high-level targets:

| Target | Dependencies | Description |
|--------|--------------|-------------|
| `build` | `compiler`, `rewatch`, `ninja` | Build all toolchain components |
| `compiler` | OCaml sources | Build OCaml compiler binaries via `dune` |
| `rewatch` | Rust sources | Build rewatch via `cargo` |
| `ninja` | C++ sources | Build ninja via Python bootstrap |
| `lib` | runtime sources, compiler | Build standard library |
| `test` | `lib`, `ninja` | Run all test suites |
| `artifacts` | `lib` | Update artifact list |

Build stamps are used to track incremental builds:
- `COMPILER_BUILD_STAMP = _build/log` - Dune build log
- `RUNTIME_BUILD_STAMP = packages/@rescript/runtime/.buildstamp` - Runtime build stamp
- `YARN_INSTALL_STAMP = .yarn/install-state.gz` - Yarn install state

Sources: [Makefile:1-255](), [Makefile:46-58](), [Makefile:62-162]()

### Platform-Specific Binary Handling

Executables are built for each platform and copied to platform-specific directories:

```mermaid
graph LR
    subgraph "Source Binaries"
        DuneBin["_build/install/default/bin/<br/>bsc, rescript-legacy, etc"]
        RewatchBin["rewatch/target/release/<br/>rescript"]
        NinjaBin["ninja/ninja"]
    end
    
    subgraph "Platform Directories"
        LinuxX64["packages/@rescript/linux-x64/bin/"]
        LinuxArm["packages/@rescript/linux-arm64/bin/"]
        DarwinX64["packages/@rescript/darwin-x64/bin/"]
        DarwinArm["packages/@rescript/darwin-arm64/bin/"]
        Win32["packages/@rescript/win32-x64/bin/"]
    end
    
    DuneBin --> CopyExesScript["scripts/copyExes.js<br/>--compiler"]
    RewatchBin --> CopyExesScript2["scripts/copyExes.js<br/>--rewatch"]
    NinjaBin --> CopyExesScript3["scripts/copyExes.js<br/>--ninja"]
    
    CopyExesScript --> LinuxX64
    CopyExesScript --> LinuxArm
    CopyExesScript --> DarwinX64
    CopyExesScript --> DarwinArm
    CopyExesScript --> Win32
```

**Platform Binary Distribution**

The `copyExes.js` script handles copying and stripping binaries to the appropriate platform directory based on the current OS and architecture.

Sources: [scripts/copyExes.js:1-82](), [Makefile:14-32](), [Makefile:126-142]()

## Testing Workflow

The project includes multiple test suites targeting different components:

| Test Suite | Command | Location | Purpose |
|------------|---------|----------|---------|
| Syntax Tests | `make test-syntax` | `tests/syntax_tests/` | Parser and printer tests |
| Mocha Tests | `node scripts/test.js -mocha` | `tests/tests/` | Runtime and stdlib tests |
| Build Tests | `node scripts/test.js -bsb` | `tests/build_tests/` | Build system integration |
| OUnit Tests | `node scripts/test.js -ounit` | `tests/ounit_tests/` | Compiler unit tests |
| Analysis Tests | `make test-analysis` | `tests/analysis_tests/` | Static analysis tools |
| GenType Tests | `make test-gentype` | `tests/gentype_tests/` | TypeScript generation |
| Rewatch Tests | `make test-rewatch` | `rewatch/tests/` | Rewatch integration |

All tests can be run with `make test-all`.

Sources: [CONTRIBUTING.md:213-246](), [Makefile:165-198]()

## Continuous Integration

The CI pipeline is defined in `.github/workflows/ci.yml` and runs on GitHub Actions. It uses a matrix build strategy to compile and test across multiple platforms and architectures.

### Build Matrix

The `build-compiler` job builds on:
- Ubuntu 24.04 x64 (Linux x64, with static linking)
- Ubuntu 24.04 ARM (Linux ARM64, builds playground)
- macOS 15 Intel (Darwin x64)
- macOS 15 ARM (Darwin ARM64)
- Windows 2025 (Win32 x64)

Each matrix configuration specifies:
- `ocaml_compiler` - OCaml version and compiler options
- `node-target` - npm package platform identifier
- `rust-target` - Rust target triple
- Flags for artifact uploads and special builds (playground, benchmarks)

Sources: [.github/workflows/ci.yml:24-63]()

### CI Job Flow

```mermaid
graph TB
    subgraph "build-compiler Job"
        Checkout["Checkout code"]
        SetupNode["Setup Node.js"]
        YarnInstall["yarn install"]
        BuildRewatch["Build rewatch<br/>cargo build"]
        SetupOCAML["Setup OCaml<br/>opam install"]
        BuildCompiler["Build compiler<br/>dune build"]
        BuildNinja["Build ninja<br/>python configure.py"]
        SyntaxTests["Syntax tests<br/>./scripts/test_syntax.sh"]
        BuildRuntime["Build runtime<br/>yarn workspace build"]
        RunTests["Run tests<br/>node scripts/test.js"]
        UploadArtifacts["Upload artifacts<br/>actions/upload-artifact"]
    end
    
    subgraph "Dependent Jobs"
        PkgPrNew["pkg-pr-new<br/>Preview packages"]
        TestInstall["test-installation-*<br/>Installation tests"]
        TestRewatch["test-integration-rewatch<br/>Integration tests"]
        Publish["publish<br/>NPM release (tags only)"]
        ApiDocs["api-docs<br/>Doc generation"]
    end
    
    Checkout --> SetupNode
    SetupNode --> YarnInstall
    YarnInstall --> BuildRewatch
    BuildRewatch --> SetupOCAML
    SetupOCAML --> BuildCompiler
    BuildCompiler --> BuildNinja
    BuildNinja --> SyntaxTests
    SyntaxTests --> BuildRuntime
    BuildRuntime --> RunTests
    RunTests --> UploadArtifacts
    
    UploadArtifacts --> PkgPrNew
    UploadArtifacts --> ApiDocs
    PkgPrNew --> TestInstall
    PkgPrNew --> TestRewatch
    TestInstall --> Publish
    TestRewatch --> Publish
```

**CI Pipeline Job Dependencies**

### Caching Strategy

The CI uses aggressive caching to speed up builds:

1. **OPAM Environment Cache** (`opam-env-v8-*`) - Caches OCaml compiler and OPAM packages
2. **Rewatch Build Cache** (`rewatch-build-v3-*`) - Caches Rust compilation artifacts
3. **Compiler Build State** (`compiler-build-state-v1-*`) - Caches dune build directory
4. **Ninja Build Cache** (`ninja-build-v2-*`) - Caches ninja binary

Cache keys include hashes of relevant source files and dependencies to ensure correctness.

Sources: [.github/workflows/ci.yml:108-147](), [.github/workflows/ci.yml:162-210](), [.github/workflows/ci.yml:255-294](), [.github/workflows/ci.yml:299-305]()

## Artifact Management

Build artifacts are tracked and validated to ensure consistent package contents across releases.

### Artifact List

The `packages/artifacts.json` file maintains a manifest of all files included in the `rescript` and `@rescript/runtime` npm packages. This list is automatically generated by `scripts/updateArtifactList.js` which uses `yarn pack --dry-run` to determine which files would be included.

Key artifact categories:

| Category | Examples | Package |
|----------|----------|---------|
| CLI Scripts | `cli/bsc.js`, `cli/rescript.js` | `rescript` |
| Binaries | Platform-specific executables (via optionalDependencies) | `@rescript/*-*` |
| Runtime JS | `lib/js/*.js`, `lib/es6/*.js` | `@rescript/runtime` |
| Compiled Modules | `lib/ocaml/*.cmi`, `lib/ocaml/*.cmj` | `@rescript/runtime` |
| Source Files | `lib/ocaml/*.res`, `lib/ocaml/*.resi` | `@rescript/runtime` |
| Configuration | `docs/docson/build-schema.json` | `rescript` |

The CI validates this list to catch inadvertent file additions or removals:

```bash
node ./scripts/updateArtifactList.js
git diff --exit-code packages/artifacts.json
```

Sources: [packages/artifacts.json:1-1050](), [scripts/updateArtifactList.js:1-66](), [.github/workflows/ci.yml:494-497](), [CONTRIBUTING.md:154-159]()

## Release Distribution

### Preview Releases (pkg.pr.new)

For every PR and push, the CI generates preview packages via `pkg.pr.new`. After the `build-compiler` job completes and uploads artifacts, the `pkg-pr-new` job:

1. Downloads all platform artifacts
2. Moves them into the appropriate package directories using `.github/workflows/moveArtifacts.sh`
3. Validates the artifact list
4. Publishes to pkg.pr.new

Preview packages can be installed with:
```bash
npm i "https://pkg.pr.new/rescript-lang/rescript@<commit-sha>"
```

Sources: [.github/workflows/ci.yml:471-502](), [CONTRIBUTING.md:489-509]()

### Production Releases (npm)

When a version tag (e.g., `v12.0.0`) is pushed:

1. The same build and test pipeline runs
2. Playground bundle is uploaded to Cloudflare R2 CDN
3. All platform-specific packages and the main `rescript` package are published to npm with tag `ci`
4. Manual step: Tag packages as `latest` or `next` using `./scripts/npmRelease.js`
5. Website playground is updated via webhook

The release artifacts include:
- Main package: `rescript@x.y.z`
- Platform packages: `@rescript/linux-x64@x.y.z`, etc.
- Playground compiler: Uploaded to Cloudflare R2

Sources: [.github/workflows/ci.yml:687-724](), [CONTRIBUTING.md:472-488]()

### API Documentation

When `generate_api_docs: true` (currently on Ubuntu ARM runner), the CI:

1. Generates API docs via `yarn apidocs:generate`
2. Uploads to artifacts
3. Separate `api-docs` job downloads and commits to `rescript-lang/rescript-lang.org` repo

This keeps the documentation website in sync with the latest compiler release.

Sources: [.github/workflows/ci.yml:459-469](), [.github/workflows/ci.yml:503-550]()

## Key Scripts and Tools

### Build Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `scripts/copyExes.js` | Copy binaries to platform directories | `node scripts/copyExes.js --compiler` |
| `scripts/buildNinjaBinary.js` | Build ninja via Python bootstrap | Called by `make ninja` |
| `scripts/updateArtifactList.js` | Update artifact manifest | `make artifacts` |

### Test Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `scripts/test.js` | Run compiler and runtime tests | `node scripts/test.js -all` |
| `scripts/test_syntax.sh` | Run syntax parser tests | `./scripts/test_syntax.sh` |

### Configuration Files

| File | Purpose |
|------|---------|
| `yarn.config.cjs` | Yarn constraints for version management |
| `.nvmrc` | Node.js version requirement |
| `rewatch/rust-toolchain.toml` | Rust toolchain version |
| `rewatch/Cargo.toml` | Rust dependencies and metadata |
| `dune-project` | OCaml build configuration |

Sources: [scripts/copyExes.js:1-82](), [scripts/buildNinjaBinary.js:1-20](), [scripts/updateArtifactList.js:1-66](), [Makefile:1-255]()

## Development Tips

### Building Locally

The standard workflow for local development:

```bash
# Full build
make build        # Build compiler, rewatch, ninja
make lib          # Build runtime/stdlib
make test         # Run all tests

# Incremental builds
make compiler     # Rebuild compiler only
make rewatch      # Rebuild rewatch only
```

### Testing Changes

```bash
# Test a single file
make lib
./cli/bsc.js myTestFile.res

# Link local build to test project
make artifacts
npm link
cd myProject && npm link rescript
```

### Using Custom Compiler

Set `RESCRIPT_BSC_EXE` to test local compiler with existing ReScript installation:

```bash
export RESCRIPT_BSC_EXE=/path/to/rescript/packages/@rescript/darwin-arm64/bin/bsc.exe
npx rescript build
```

Sources: [CONTRIBUTING.md:104-212]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the ReScript project. It covers how the ReScript compiler, standard library, and related tools are automatically built, tested, packaged, and published using GitHub Actions.

For information about building ReScript from source locally, see [Building from Source](#5.2). For details on the release process, see [Release Process](#5.3).

## Overview of the CI/CD Pipeline

The ReScript CI/CD pipeline is implemented using GitHub Actions and consists of several distinct jobs that ensure code quality and automate the release process. The pipeline uses `pkg.pr.new` for continuous releases and comprehensive multi-platform testing.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PR["Pull Request"]
        MasterPush["Push to master/11.0_release"]
        TagPush["Push version tag v*.*.*"]
    end

    subgraph "Main Build Job"
        BuildCompiler["build-compiler"]
        MultiPlatform["Multi-platform matrix build"]
        BuildRewatch["Build rewatch (Rust)"]
        BuildOCaml["Build compiler (OCaml)"]
        BuildNinja["Build ninja (Python/C++)"]
        RunTests["Run test suites"]
        BuildPlayground["Build playground compiler"]
        UploadArtifacts["Upload artifacts"]
    end

    subgraph "Continuous Release"
        PkgPrNew["pkg-pr-new"]
        ApiDocs["api-docs"]
    end

    subgraph "Installation Testing"
        TestNPM["test-installation-npm"]
        TestPNPM["test-installation-pnpm"] 
        TestRewatch["test-integration-rewatch"]
    end

    subgraph "Production Release"
        Publish["publish"]
        UpdatePlayground["Update playground CDN"]
    end

    PR --> BuildCompiler
    MasterPush --> BuildCompiler
    TagPush --> BuildCompiler

    BuildCompiler --> MultiPlatform
    MultiPlatform --> BuildRewatch
    MultiPlatform --> BuildOCaml
    MultiPlatform --> BuildNinja
    BuildRewatch --> RunTests
    BuildOCaml --> RunTests
    BuildNinja --> RunTests
    RunTests --> BuildPlayground
    BuildPlayground --> UploadArtifacts
    
    UploadArtifacts --> PkgPrNew
    UploadArtifacts --> ApiDocs
    
    PkgPrNew --> TestNPM
    PkgPrNew --> TestPNPM
    PkgPrNew --> TestRewatch
    
    TestNPM --> Publish
    TestPNPM --> Publish
    TestRewatch --> Publish
    
    Publish --> UpdatePlayground

    classDef default stroke-width:2px;
```

Sources: [.github/workflows/ci.yml:1-720](), [CONTRIBUTING.md:415-433]()

## Trigger Events

The CI/CD pipeline can be triggered by the following events:

1. **Pull Requests**: Triggered when a pull request is opened or updated against the `master` or `11.0_release` branches
2. **Push to Protected Branches**: Triggered when code is pushed to the `master` or `11.0_release` branches
3. **Version Tags**: Triggered when a version tag (e.g., `v10.0.0` or `v10.0.0-beta.1`) is pushed

The workflow uses concurrency control to avoid running multiple builds simultaneously for the same reference and will cancel in-progress builds for pull requests when new changes are pushed.

```mermaid
flowchart LR
    subgraph "GitHub Events"
        PR["Pull Request to master/11.0_release"]
        Push["Push to master/11.0_release"]
        Tag["Push tag v*.*.* or v*.*.*-*"]
    end
    
    subgraph "CI/CD Actions"
        BuildTest["Build & Test"]
        Package["Package"]
        Publish["Publish to npm"]
    end
    
    PR --> BuildTest
    PR --> Package
    
    Push --> BuildTest
    Push --> Package
    
    Tag --> BuildTest
    Tag --> Package
    Tag --> Publish

    classDef default stroke-width:2px;
```

Sources: [.github/workflows/ci.yml:3-17]()

## Main Build Job

The CI/CD pipeline centers around a single comprehensive `build-compiler` job that uses a matrix strategy to build across multiple platforms and OCaml versions.

### Multi-Platform Matrix Build Strategy

The `build-compiler` job builds on the following matrix configuration:

| Platform | Architecture | OCaml Compiler | Upload Binaries | Special Features |
|----------|-------------|----------------|-----------------|------------------|
| ubuntu-24.04 | x64 | 5.3.0+static | ✓ | Upload libs |
| ubuntu-24.04-arm | ARM64 | 5.3.0+static | ✓ | Playground, API docs, benchmarks |
| macos-13 | x64 | 5.3.0 | ✓ | |
| macos-14 | ARM64 | 5.3.0 | ✓ | |
| windows-latest | x64 | 5.3.0 | ✓ | |
| ubuntu-24.04 | x64 | 5.2.1+static | | Compatibility test |
| ubuntu-24.04 | x64 | 5.0.0+static | | Compatibility test |
| ubuntu-24.04 | x64 | 4.14.2+static | | Compatibility test |

### Complete Build Process

The `build-compiler` job performs all build steps in sequence:

```mermaid
flowchart TD
    Setup[SetupEnvironment] --> CacheRewatch["Restore rewatch build cache"]
    CacheRewatch --> BuildRewatch["Build rewatch (Rust)"]
    BuildRewatch --> CopyRewatch["Copy rewatch binary"]
    
    CopyRewatch --> CacheOPAM["Restore OPAM environment"]
    CacheOPAM --> SetupOCaml["Setup OCaml compiler"]
    SetupOCaml --> BuildCompiler["Build compiler with dune"]
    BuildCompiler --> CopyCompilerExes["Copy compiler exes"]
    
    CopyCompilerExes --> CacheNinja["Restore ninja build cache"]
    CacheNinja --> BuildNinja["Build ninja (Python/C++)"]
    BuildNinja --> CopyNinjaExe["Copy ninja exe"]
    
    CopyNinjaExe --> TestSyntax["Run syntax tests"]
    TestSyntax --> BuildRuntime["Build runtime/stdlib"]
    BuildRuntime --> VersionCheck["Version constraints check"]
    VersionCheck --> RunTests["Run test suites"]
    
    RunTests --> RunBenchmarks["Run syntax benchmarks"]
    RunBenchmarks --> BuildPlayground["Build playground compiler"]
    BuildPlayground --> GenerateAPIDocs["Generate API docs"]
    GenerateAPIDocs --> UploadArtifacts["Upload artifacts"]
    
    classDef default stroke-width:2px;
```

### Rust Build Process (rewatch)

The rewatch file watcher is built using the Rust toolchain:

1. **Cache Strategy**: Uses `actions/cache@v4` with key based on target and source hash
2. **Build Command**: `cargo build --target ${{ matrix.rust-target }} --release`
3. **Lint**: `cargo clippy` for code quality
4. **Test**: `cargo test` for unit tests
5. **Copy**: Uses `scripts/copyExes.js --rewatch` to move binary to platform directories

### OCaml Build Process (compiler)

The ReScript compiler and tools are built using the OCaml ecosystem:

1. **OPAM Setup**: Uses `ocaml/setup-ocaml@v3.3.2` with caching
2. **Build Profile**: `release` for most platforms, `static` for Linux
3. **Build Command**: `dune build --profile release` or `dune build --profile static`
4. **Copy**: Uses `scripts/copyExes.js --compiler` to move binaries

### Native Build Process (ninja)

The ninja build system is compiled from source:

1. **Python Setup**: Uses Python 3.13 for the build process
2. **MSVC Setup**: Windows builds use `TheMrMilchmann/setup-msvc-dev@v3`
3. **Build**: Uses `scripts/buildNinjaBinary.js`
4. **Static Linking**: Linux builds use `LDFLAGS=-static` for static binaries

Sources: [.github/workflows/ci.yml:23-468](), [scripts/copyExes.js:14-81](), [Makefile:18-26]()

## Tests in the CI Pipeline

The CI pipeline runs multiple types of tests to ensure code quality:

1. **Syntax Tests**: Verifies that the ReScript parser and printer work correctly
2. **Roundtrip Tests**: Ensures that code parsed and then printed back matches the original
3. **Runtime Tests**: Tests the runtime functionality
4. **Integration Tests**: Tests the build system
5. **Analysis/Tools Tests**: Tests for editor tools and analysis
6. **Gentype Tests**: Tests for TypeScript generation

```mermaid
flowchart LR
    subgraph "Test Types"
        Syntax["Syntax Tests"]
        Runtime["Runtime Tests"]
        Analysis["Analysis/Tools Tests"]
        Gentype["Gentype Tests"]
        Benchmarks["Syntax Benchmarks"]
    end
    
    subgraph "Test Runner"
        TestScript["scripts/test.js"]
    end
    
    Syntax --> TestScript
    Runtime --> TestScript
    Analysis --> TestScript
    Gentype --> TestScript
    Benchmarks --> TestScript
    
    classDef default stroke-width:2px;
```

Sources: [.github/workflows/ci.yml:341-372](), [Makefile:29-49](), [scripts/test_syntax.sh:1-120](), [tests/syntax_benchmarks/Benchmark.ml:1-232]()

## Continuous Release Process (pkg.pr.new)

The `pkg-pr-new` job publishes packages to `pkg.pr.new` for immediate testing of pull requests and commits:

### pkg.pr.new Job Process

```mermaid
flowchart TD
    Start["pkg-pr-new job starts"] --> Checkout["Checkout repository"]
    Checkout --> SetupNode["Setup Node.js"]
    SetupNode --> DownloadArtifacts["Download artifacts"]
    DownloadArtifacts --> MoveArtifacts["Run .github/workflows/moveArtifacts.sh"]
    MoveArtifacts --> CheckArtifacts["Run scripts/npmPack.js"]
    CheckArtifacts --> PublishPkgPrNew["yarn dlx pkg-pr-new publish"]
    
    classDef default stroke-width:2px;
```

### Artifact Organization

The `moveArtifacts.sh` script organizes build artifacts into the correct package structure:

1. **Binary Distribution**: Moves platform-specific binaries to `packages/@rescript/{platform}/bin/`
2. **Library Files**: Moves OCaml library files to `lib/ocaml`
3. **Verification**: Ensures all expected artifacts are present

| Artifact Pattern | Destination |
|------------------|-------------|
| `binaries-darwin-arm64/` | `packages/@rescript/darwin-arm64/bin/` |
| `binaries-darwin-x64/` | `packages/@rescript/darwin-x64/bin/` |
| `binaries-linux-arm64/` | `packages/@rescript/linux-arm64/bin/` |
| `binaries-linux-x64/` | `packages/@rescript/linux-x64/bin/` |
| `binaries-win32-x64/` | `packages/@rescript/win32-x64/bin/` |
| `lib-ocaml/` | `lib/ocaml/` |

### Package Publishing

The job publishes both the main `rescript` package and platform-specific packages:

- Main package: `rescript` (with `optionalDependencies` for platform packages)
- Platform packages: `@rescript/darwin-arm64`, `@rescript/darwin-x64`, `@rescript/linux-arm64`, `@rescript/linux-x64`, `@rescript/win32-x64`

Sources: [.github/workflows/ci.yml:470-498](), [.github/workflows/moveArtifacts.sh:1-41](), [scripts/npmPack.js:1-94]()

## Installation Testing

The CI/CD pipeline includes comprehensive installation testing across multiple package managers and platforms to ensure the published packages work correctly.

### Multi-Package Manager Testing

The pipeline runs three parallel installation test jobs:

```mermaid
flowchart TD
    PkgPrNewComplete["pkg-pr-new job completes"] --> TestNPM["test-installation-npm"]
    PkgPrNewComplete --> TestPNPM["test-installation-pnpm"]
    PkgPrNewComplete --> TestRewatch["test-integration-rewatch"]
    
    subgraph "NPM Installation Test"
        NPMInstall["npm install from pkg.pr.new"]
        NPMTest["npx rescript -h && npx rescript legacy build"]
    end
    
    subgraph "PNPM Installation Test"  
        PNPMInstall["pnpm install from pkg.pr.new"]
        PNPMTest["pnpm rescript -h && pnpm rescript legacy build"]
    end
    
    subgraph "Rewatch Integration Test"
        RewatchInstall["yarn add rescript from pkg.pr.new"]
        RewatchTest["./rewatch/tests/suite-ci.sh node_modules/.bin/rescript"]
    end
    
    TestNPM --> NPMInstall
    NPMInstall --> NPMTest
    
    TestPNPM --> PNPMInstall
    PNPMInstall --> PNPMTest
    
    TestRewatch --> RewatchInstall
    RewatchInstall --> RewatchTest
    
    classDef default stroke-width:2px;
```

### Platform Coverage

Each installation test runs on all supported platforms:

| Platform | Architecture | OS Runner |
|----------|-------------|-----------|
| macOS | Intel x64 | `macos-13` |
| macOS | Apple Silicon | `macos-14` |
| Ubuntu | x64 | `ubuntu-24.04` |
| Ubuntu | ARM64 | `ubuntu-24.04-arm` |
| Windows | x64 | `windows-latest` |

### Test Process Details

Each installation test follows this pattern:

1. **Environment Setup**: Uses Node.js 20 (oldest supported version)
2. **Test Directory Creation**: Creates temporary directory with cross-platform compatibility
3. **Package Installation**: Installs from `pkg.pr.new` using commit SHA
4. **Functionality Test**: Verifies ReScript commands work and can compile test files

The installation URL pattern used is:
```
https://pkg.pr.new/rescript-lang/rescript@${COMMIT_SHA::7}
```

### Integration Test Specifics

The `test-integration-rewatch` job specifically tests the rewatch build system:

- Uses the `rewatch/testrepo` test project
- Installs ReScript from pkg.pr.new 
- Runs comprehensive rewatch test suite via `rewatch/tests/suite-ci.sh`
- Tests file watching and incremental compilation features

Sources: [.github/workflows/ci.yml:542-682](), [tests/package_tests/installation_test/1-41]()

## Production Publication Process

The `publish` job handles production releases to npm when triggered by version tags:

### Publication Conditions and Process

```mermaid
flowchart TD
    TagTrigger["Version tag pushed (v*.*.*)"] --> AllTestsPass["All installation tests pass"]
    AllTestsPass --> PublishJob["publish job starts"]
    
    subgraph "Publication Steps"
        Checkout["Checkout repository"]
        SetupNode["Setup Node.js with npm registry"]
        DownloadArtifacts["Download build artifacts"]
        MoveArtifacts["Organize artifacts"]
        PublishNPM["Publish packages with 'ci' tag"]
        UpdatePlayground["Trigger playground update"]
    end
    
    PublishJob --> Checkout
    Checkout --> SetupNode
    SetupNode --> DownloadArtifacts
    DownloadArtifacts --> MoveArtifacts
    MoveArtifacts --> PublishNPM
    PublishNPM --> UpdatePlayground
    
    classDef default stroke-width:2px;
```

### Package Publication Details

The publish job publishes all packages using yarn workspaces:

```bash
yarn workspaces foreach -W --no-private npm publish --tolerate-republish --tag ci
```

This publishes:
- `rescript` - Main package with platform detection
- `@rescript/darwin-arm64` - macOS ARM64 binaries
- `@rescript/darwin-x64` - macOS Intel binaries  
- `@rescript/linux-arm64` - Linux ARM64 binaries
- `@rescript/linux-x64` - Linux x64 binaries
- `@rescript/win32-x64` - Windows x64 binaries

### Playground Bundle Upload

For version tags, the playground compiler is automatically uploaded to Cloudflare R2:

1. **Rclone Setup**: Configures Cloudflare R2 remote using environment variables
2. **Bundle Upload**: Runs `yarn workspace playground upload-bundle`
3. **Website Update**: Triggers Cloudflare Pages deployment hook to update website

The playground bundle includes:
- `compiler.js` - ReScript compiler compiled to JavaScript via JSOO
- Runtime `.cmij` files for browser execution
- Third-party package support files

### Post-Publication Manual Steps

After the CI publishes with the "ci" tag, manual steps are required:

1. **Verification**: Check packages appear on npm with "ci" tag
2. **Testing**: Test the published version
3. **Tag Update**: Change npm tag from "ci" to "latest" or "next":
   ```bash
   npm dist-tag add rescript@<version> <tag>
   npm dist-tag add @rescript/std@<version> <tag>
   ```
4. **GitHub Release**: Create release entry on GitHub
5. **Next Version**: Prepare repository for next development cycle

Sources: [.github/workflows/ci.yml:684-720](), [CONTRIBUTING.md:396-413](), [compiler/jsoo/jsoo_playground_main.ml:53-683]()

## Binary Artifacts and Platform Distribution

The CI/CD pipeline builds and distributes binaries for multiple platforms through a sophisticated platform-specific package system.

### Platform-Specific Build Matrix

| Platform | Architecture | OCaml Target | Rust Target | Static Linking |
|----------|-------------|--------------|-------------|----------------|
| macOS Intel | x64 | `5.3.0` | `x86_64-apple-darwin` | No |
| macOS ARM | ARM64 | `5.3.0` | `aarch64-apple-darwin` | No |
| Linux Intel | x64 | `5.3.0+static` | `x86_64-unknown-linux-musl` | Yes |
| Linux ARM | ARM64 | `5.3.0+static` | `aarch64-unknown-linux-musl` | Yes |
| Windows | x64 | `5.3.0` | `x86_64-pc-windows-gnu` | No |

### Binary Distribution Strategy

The ReScript toolchain consists of multiple executables built from different source languages:

```mermaid
flowchart TD
    subgraph "OCaml Compiled Binaries"
        BSC["bsc.exe - Core compiler"]
        BSBHelper["bsb_helper.exe - Build system helper"]
        EditorAnalysis["rescript-editor-analysis.exe - LSP server"]
        RescriptTools["rescript-tools.exe - Additional tools"]
        RescriptLegacy["rescript-legacy.exe - Legacy CLI"]
    end
    
    subgraph "Rust Compiled Binaries"
        Rewatch["rescript.exe - Modern build system"]
    end
    
    subgraph "Native Compiled Binaries"
        Ninja["ninja.exe - Build engine"]
    end
    
    subgraph "Platform Packages"
        DarwinARM64["@rescript/darwin-arm64"]
        DarwinX64["@rescript/darwin-x64"]
        LinuxARM64["@rescript/linux-arm64"]
        LinuxX64["@rescript/linux-x64"]
        Win32X64["@rescript/win32-x64"]
    end
    
    BSC --> DarwinARM64
    BSBHelper --> DarwinARM64
    EditorAnalysis --> DarwinARM64
    RescriptTools --> DarwinARM64
    RescriptLegacy --> DarwinARM64
    Rewatch --> DarwinARM64
    Ninja --> DarwinARM64
    
    BSC --> DarwinX64
    BSC --> LinuxARM64
    BSC --> LinuxX64
    BSC --> Win32X64
    
    classDef default stroke-width:2px;
```

### Binary Processing Pipeline

The `scripts/copyExes.js` script handles binary organization:

```mermaid
flowchart LR
    subgraph "Build Locations"
        DuneBin["_build/install/default/bin/"]
        RewatchTarget["rewatch/target/{rust-target}/release/"]
        NinjaDir["ninja/ninja.exe"]
    end
    
    subgraph "Platform Directories"
        PlatformBin["packages/@rescript/{node-target}/bin/"]
    end
    
    subgraph "Copy Operations"
        CopyCompiler["--compiler: Copy OCaml binaries"]
        CopyRewatch["--rewatch: Copy Rust binary"]  
        CopyNinja["--ninja: Copy ninja binary"]
    end
    
    DuneBin --> CopyCompiler
    RewatchTarget --> CopyRewatch
    NinjaDir --> CopyNinja
    
    CopyCompiler --> PlatformBin
    CopyRewatch --> PlatformBin
    CopyNinja --> PlatformBin
    
    classDef default stroke-width:2px;
```

### Static Linking for Linux

Linux builds use static linking for maximum compatibility:

- **OCaml**: Uses `ocaml-variants.5.3.0+options,ocaml-option-static`
- **Dune Profile**: `--profile static` instead of `--profile release`  
- **Ninja**: Uses `LDFLAGS=-static` environment variable
- **musl libc**: Targets `musl` instead of `glibc` for broader compatibility

### Binary Post-Processing

The CI pipeline includes several binary optimization steps:

1. **Strip Symbols**: Linux/macOS binaries are stripped using `strip` command
2. **Permission Setting**: Executables get `0o755` permissions  
3. **Windows Compatibility**: Special handling for Windows file operations
4. **Verification**: Artifact list verification via `scripts/npmPack.js`

Sources: [.github/workflows/ci.yml:26-59](), [.github/workflows/ci.yml:444-456](), [scripts/copyExes.js:14-81](), [.github/workflows/moveArtifacts.sh:1-41]()

## Asset Verification

The CI process includes verification steps to ensure package integrity:

1. **Artifact List Verification**: Ensures that all expected files are included in the package
2. **Binary Verification**: Checks that Linux binaries are statically linked
3. **Git Diff Verification**: Ensures no unexpected changes in lib folder and tests folder

```mermaid
flowchart LR
    subgraph "Verification Steps"
        ArtifactList["Artifact List Verification"]
        BinaryLink["Binary Link Verification"]
        GitDiff["Git Diff Verification"]
    end
    
    ArtifactList --> Success["Successful Build"]
    BinaryLink --> Success
    GitDiff --> Success
    
    classDef default stroke-width:2px;
```

Sources: [.github/workflows/ci.yml:352-363](), [scripts/moveArtifacts.sh:4-26](), [scripts/npmPack.js:65-67]()

## Playground Compiler System

The ReScript Playground allows running the ReScript compiler in the browser using JavaScript compilation via `js_of_ocaml` (JSOO).

### Build Process Architecture

```mermaid
flowchart TD
    subgraph "Compiler Sources"
        CompilerML["ReScript Compiler (OCaml)"]
        JSOOMain["jsoo_playground_main.ml"]
    end
    
    subgraph "JSOO Compilation"
        BrowserProfile["dune build --profile browser"]
        JSOOCompile["js_of_ocaml compilation"]
        PlaygroundJS["packages/playground/compiler.js"]
    end
    
    subgraph "Runtime CMIJs"
        RuntimeSrc["runtime/ sources"]  
        StdlibSrc["stdlib sources"]
        CMIJBuild["yarn workspace playground build"]
        CMIJFiles["packages/*/cmij.js files"]
    end
    
    subgraph "CDN Distribution"
        CloudflareR2["Cloudflare R2 Storage"]
        RcloneUpload["rclone upload via yarn workspace playground upload-bundle"]
        WebsitePlayground["rescript-lang.org playground"]
    end
    
    CompilerML --> BrowserProfile
    JSOOMain --> BrowserProfile
    BrowserProfile --> JSOOCompile
    JSOOCompile --> PlaygroundJS
    
    RuntimeSrc --> CMIJBuild
    StdlibSrc --> CMIJBuild
    CMIJBuild --> CMIJFiles
    
    PlaygroundJS --> RcloneUpload
    CMIJFiles --> RcloneUpload
    RcloneUpload --> CloudflareR2
    CloudflareR2 --> WebsitePlayground
    
    classDef default stroke-width:2px;
```

### JSOO Playground Main Entry Point

The `jsoo_playground_main.ml` file provides the browser API with:

- **API Version**: Currently version "5" with breaking change tracking
- **Language Support**: ReScript (`.res` files)
- **Bundle Configuration**: Module system, filename, warning flags, open modules
- **Compilation Functions**: `compile()` method for source transformation
- **Error Handling**: Structured error reporting with location information
- **Type Hints**: Hover information for expressions, bindings, and type declarations

### Build Targets and Commands

The playground build process uses specific make targets:

| Target | Command | Purpose |
|--------|---------|---------|
| `playground` | `dune build --profile browser` | Compile OCaml to JavaScript |
| `playground-cmijs` | `yarn workspace playground build` | Generate runtime `.cmij` files |
| `playground-release` | Combined build + test + upload | Full release process |

### CDN Upload Process

For version tag releases, the playground bundle is uploaded to Cloudflare R2:

1. **Rclone Configuration**: Uses `cometkim/rclone-actions` with S3-compatible Cloudflare provider
2. **Upload Trigger**: Only runs on version tags (`startsWith(github.ref, 'refs/tags/v')`)
3. **Bundle Structure**: 
   - Main compiler: `compiler.js`
   - Core runtime: `packages/compiler-builtins/cmij.js`
   - Third-party packages: `packages/*/cmij.js`

### Browser API Usage

The compiled playground provides a browser-compatible API:

```javascript
let { rescript_compiler } = require("./compiler.js");
require("./packages/compiler-builtins/cmij.js")
let { rescript } = rescript_compiler.make()
let result = rescript.compile(`Console.log("Hello")`);
eval(result.js_code);
```

Sources: [.github/workflows/ci.yml:425-442](), [compiler/jsoo/jsoo_playground_main.ml:1-683](), [compiler/jsoo/dune:3-10](), [Makefile:63-76](), [CONTRIBUTING.md:251-312]()

## Release Process Integration

The CI/CD pipeline is a key part of the release process:

1. **Preparation**:
   - Update CHANGELOG.md, removing "(Unreleased)" for the version
   - Create a PR for the CHANGELOG update
   - When merged, tag the commit with the version number (e.g., "v10.0.0")

2. **Automated Steps** (via CI/CD):
   - CI triggered by tag push
   - Build, test, package process runs
   - Playground bundle uploaded to KeyCDN
   - Packages published to npm with tag "ci"

3. **Manual Steps**:
   - Verify packages on npm
   - Test the new version
   - Change npm tag from "ci" to "latest" or "next"
   - Create a GitHub Release
   - Prepare for next version (increment version number)

```mermaid
flowchart TD
    UpdateChangelog["Update CHANGELOG.md"] --> MergePR["Merge PR"]
    MergePR --> TagCommit["Tag commit with version"]
    TagCommit --> CITriggered["CI triggered by tag"]
    
    CITriggered --> BuildTest["Build & Test"]
    BuildTest --> Package["Package"]
    Package --> PublishCI["Publish with 'ci' tag"]
    
    PublishCI --> VerifyPackages["Verify packages"]
    VerifyPackages --> Test["Test version"]
    Test --> UpdateTags["Update npm tags"]
    UpdateTags --> CreateRelease["Create GitHub Release"]
    CreateRelease --> PrepareNext["Prepare for next version"]
    
    classDef default stroke-width:2px;
```

Sources: [CONTRIBUTING.md:375-394]()

## Continuous Integration Environment

The CI/CD pipeline runs on GitHub Actions with the following environments:

| Environment | Usage |
|-------------|-------|
| ubuntu-24.04 (x64) | Primary Linux build, static linking |
| ubuntu-24.04-arm | ARM Linux build, benchmarks, playground |
| macos-13 (x64) | macOS x64 build |
| macos-14 (ARM) | macOS ARM build |
| windows-latest | Windows build |

The entire CI/CD pipeline is optimized for speed and reliability with:
- Caching of OPAM environments and Rust dependencies
- Parallel jobs for different platforms
- Specific job dependencies to ensure correct workflow
- Consistent environment variables across jobs

Sources: [.github/workflows/ci.yml:19-22](), [.github/workflows/ci.yml:26-37](), [.github/workflows/ci.yml:93-120]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CREDITS.md](CREDITS.md)
- [Makefile](Makefile)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)

</details>



This document provides detailed instructions for building the ReScript toolchain from source code. This is primarily intended for contributors who want to modify the compiler, runtime, or other core components of ReScript. If you're just looking to use ReScript for your projects, you should install the npm package instead.

## Overview of the Build Process

Building ReScript from source involves several distinct steps to compile different components written in OCaml, Rust, and other languages. The key components that need to be built are:

1. The compiler (written in OCaml)
2. The file watcher (written in Rust)
3. The Ninja build tool
4. The standard library and runtime

```mermaid
flowchart TD
    Clone["1. Clone Repository"] --> Setup["2. Setup Environment"]
    Setup --> BuildComponents["3. Build Components"]
    BuildComponents --> TestVerify["4. Test & Verify"]
    
    subgraph "2. Setup Environment"
        OpamInit["opam init"] --> OpamSwitch["opam switch create 5.3.0"]
        OpamSwitch --> OpamInstall["opam install . --deps-only --with-test"]
        OpamInstall --> YarnInstall["yarn install"]
    end
    
    subgraph "3. Build Components"
        BuildNinja["Build ninja"]
        BuildRewatch["Build rewatch"]
        BuildCompiler["Build compiler"]
        BuildLib["Build runtime & stdlib"]
    end
    
    subgraph "4. Test & Verify"
        RunTests["node scripts/test.js -all"]
    end
```

Sources: [CONTRIBUTING.md:72-107](), [Makefile:5-56]()

## Prerequisites

To build ReScript from source, you'll need the following tools installed on your system:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | v20.x | For npm scripts and CLI tools |
| Yarn CLI | - | Package management |
| C compiler toolchain | - | Building native code |
| Python | ≤ 3.11 | Required to build ninja |
| Rust toolchain | - | Required to build rewatch |
| opam | v2.2.0 | OCaml Package Manager |
| VSCode | - | Recommended editor |
| OCaml Platform Extension | - | For OCaml development in VSCode |

Sources: [CONTRIBUTING.md:15-23]()

## Component Relationships

The ReScript toolchain consists of several interconnected components:

```mermaid
flowchart TD
    subgraph "Compiler Binaries"
        Bsc["bsc.exe: OCaml-based compiler"]
        BsbHelper["bsb_helper.exe: Build helper"]
        RescriptCLI["rescript.exe: CLI frontend"]
        EditorAnalysis["rescript-editor-analysis.exe: IDE support"]
        RescriptTools["rescript-tools.exe: Developer tools"]
    end
    
    subgraph "Build System"
        Ninja["ninja.exe: Build orchestration"]
        Rewatch["rewatch.exe: File watcher"]
    end
    
    subgraph "Standard Library"
        LibJs["lib/js: CommonJS modules"]
        LibEs6["lib/es6: ES6 modules"]
    end
    
    DuneBuild["OCaml Build (dune)"] --> Bsc
    DuneBuild --> BsbHelper
    DuneBuild --> RescriptCLI
    DuneBuild --> EditorAnalysis
    DuneBuild --> RescriptTools
    
    RustBuild["Rust Build (cargo)"] --> Rewatch
    
    PythonBuild["Python Build (ninja)"] --> Ninja
    
    BuildRuntime["scripts/buildRuntime.sh"] --> LibJs
    BuildRuntime --> LibEs6
    
    RescriptCLI --> Bsc
    RescriptCLI --> Ninja
    RescriptCLI --> Rewatch
```

Sources: [CONTRIBUTING.md:72-107](), [.github/workflows/ci.yml:23-111](), [scripts/copyExes.js:45-59]()

## Cloning the Repository

The ReScript repository is quite large due to build artifacts that were checked in prior to ReScript 11. For a full clone:

```bash
git clone https://github.com/rescript-lang/rescript.git
```

If you're only interested in the latest master commit, you can do a shallow clone to save bandwidth and disk space:

```bash
git clone --depth 1 https://github.com/rescript-lang/rescript.git
```

Sources: [CONTRIBUTING.md:25-36]()

## Setting Up the Development Environment

### OCaml Environment Setup

ReScript is primarily written in OCaml, so you need to set up the OCaml environment first:

1. Initialize opam if you haven't already:
   ```bash
   opam init
   ```

2. Create an OCaml 5.3.0 switch (or use an existing one):
   ```bash
   opam switch create 5.3.0
   ```
   
   If you get an error about no compiler matching '5.3.0', run:
   ```bash
   opam update && opam upgrade
   ```

3. Install development dependencies:
   ```bash
   opam install . --deps-only --with-test --with-dev-setup -y
   ```

### Node.js Dependencies

Install the required npm packages:

```bash
yarn install
```

Sources: [CONTRIBUTING.md:39-62](), [rescript.opam:1-42](), [rescript.opam.template:1-20]()

## Building the Components

### Building with Make

The easiest way to build everything is to use the provided Makefile:

```bash
make           # Build compiler, rewatch, and ninja
make lib       # Build the runtime and standard library
make test      # Run tests
```

Sources: [Makefile:5-56](), [CONTRIBUTING.md:72-107]()

### Manual Building Process

If you need more control over the build process, you can build each component separately:

#### 1. Build the Compiler

```bash
dune build             # One-time build
dune build -w          # Watch mode for development
```

After building, copy the executables to the platform directory:

```bash
./scripts/copyExes.js -compiler
```

Sources: [CONTRIBUTING.md:72-83](), [scripts/copyExes.js:45-51]()

#### 2. Build the Rewatch File Watcher

```bash
cargo build --manifest-path rewatch/Cargo.toml
cp rewatch/target/debug/rewatch rewatch
./scripts/copyExes.js -rewatch
```

Sources: [Makefile:18-22](), [CONTRIBUTING.md:86](), [scripts/copyExes.js:57-59](), [.github/workflows/ci.yml:23-88]()

#### 3. Build the Ninja Build Tool

```bash
./scripts/buildNinjaBinary.js
./scripts/copyExes.js -ninja
```

Sources: [Makefile:23-28](), [scripts/copyExes.js:53-55](), [.github/workflows/ci.yml:313-339]()

#### 4. Build the Runtime and Standard Library

```bash
./scripts/buildRuntime.sh
./scripts/prebuilt.js
```

Sources: [Makefile:54-56](), [scripts/prebuilt.js:1-42](), [.github/workflows/ci.yml:349-357]()

### Build Environments and Profiles

The ReScript build system supports different build profiles through Dune:

```mermaid
flowchart LR
    DuneBuild["dune build"] --> DefaultProfile
    DuneBuild --> ReleaseProfile["--profile release"]
    DuneBuild --> StaticProfile["--profile static"]
    DuneBuild --> BrowserProfile["--profile browser"]
    
    DefaultProfile --> DevOutput["Development build"]
    ReleaseProfile --> OptimizedOutput["Optimized build"]
    StaticProfile --> StaticOutput["Static linking"]
    BrowserProfile --> BrowserOutput["JS/WASM output"]
```

These profiles enable different compiler optimizations and linking options:

- Default: Development build with debugging information
- Release: Optimized build with `-O3` and `-unbox-closures`
- Static: Similar to release, but with static linking (used for Linux builds)
- Browser: Used for building browser-compatible JavaScript with js_of_ocaml

Sources: [compiler/dune:19-37](), [.github/workflows/ci.yml:277-278](), [compiler/jsoo/dune:1-12]()

## Platform-Specific Binaries

ReScript builds platform-specific binaries for several operating systems and architectures:

| Platform | Architecture | Location |
|----------|--------------|----------|
| macOS | x64 | darwin/ |
| macOS | ARM64 | darwinarm64/ |
| Linux | x64 | linux/ |
| Linux | ARM64 | linuxarm64/ |
| Windows | x64 | win32/ |

These binaries include:
- bsc.exe (compiler)
- bsb_helper.exe
- rescript.exe (CLI)
- rescript-editor-analysis.exe
- rescript-tools.exe
- ninja.exe
- rewatch.exe

Sources: [.github/workflows/ci.yml:89-111](), [scripts/moveArtifacts.sh:1-42](), [scripts/npmPack.js:69-91]()

## Testing

After building, you should run tests to ensure everything works correctly:

```bash
# Run all tests
make test

# Run specific test suites
node scripts/test.js -mocha  # Mocha tests for runtime code
node scripts/test.js -bsb    # Build system tests
node scripts/test.js -ounit  # OCaml unit tests

# Run syntax tests
make test-syntax
make test-syntax-roundtrip
```

For syntax roundtrip tests, the system verifies that parsing and printing code preserves the same AST.

Sources: [CONTRIBUTING.md:151-183](), [Makefile:29-49](), [scripts/test_syntax.sh:1-120]()

## Compiler Performance Benchmarks

ReScript includes benchmarks to measure compiler performance:

```bash
make bench  # Run syntax benchmarks
```

This runs benchmarks in `tests/syntax_benchmarks/` to measure parse and print times for various files.

Sources: [Makefile:12-13](), [tests/syntax_benchmarks/Benchmark.ml:1-232]()

## Building the Playground Bundle

If you want to build the browser-based ReScript playground:

```bash
make playground        # Build the core playground bundle
make playground-cmijs  # Build required CMIJ files
make playground-release # Build and release to CDN
```

The playground bundle is a JavaScript version of the ReScript compiler that can run in a browser.

Sources: [CONTRIBUTING.md:229-293](), [Makefile:61-75](), [compiler/jsoo/jsoo_playground_main.ml:1-683](), [.github/workflows/ci.yml:407-421]()

## Troubleshooting and Common Issues

### Common Build Issues

1. **OCaml Version Errors**: If you get "No compiler matching '5.3.0' found", run `opam update && opam upgrade` first.

2. **Missing Artifacts**: If `make artifacts` fails, make sure you've run `make lib` first.

3. **Static Linking Issues**: For Linux builds, ensure you have the necessary static libraries installed.

4. **Windows-Specific Issues**: On Windows, you might need to configure symlinks with:
   ```bash
   git config --system core.autocrlf false
   git config --system core.eol lf
   git config --system core.longpaths true
   ```

Sources: [CONTRIBUTING.md:131-140](), [.github/workflows/ci.yml:131-252]()

## CI/CD Pipeline

The CI pipeline for ReScript builds the components in this order:

1. Build rewatch for all platforms
2. Build the compiler for all platforms
3. Package everything together
4. Test installation on various platforms
5. Publish to npm (for release tags)

For CI builds, Linux-built executables are statically linked to ensure portability.

Sources: [.github/workflows/ci.yml:1-579](), [scripts/moveArtifacts.sh:4-26]()

## Adding New Files to the npm Package

When adding new files to the repository that should be included in the npm package:

1. Add the file to the repository
2. Run `make artifacts`
3. Verify the changes to `packages/artifacts.txt`

This ensures that all files are correctly listed in the artifact list that's verified during builds.

Sources: [CONTRIBUTING.md:114-119](), [scripts/npmPack.js:1-91]()

## Summary

Building ReScript from source involves setting up OCaml and Rust development environments, building several components (compiler, rewatch, ninja), and building the standard library. The process is well-documented and automated through the Makefile and CI pipeline.

For users who just want to contribute to specific parts of the system, the modular build process allows focusing on just those components they're interested in.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)

</details>



## Purpose and Scope

This document describes the testing infrastructure for the ReScript compiler, including the various test suites, how they are organized, and how they are executed both locally and in CI/CD pipelines. This covers unit tests, integration tests, syntax tests, and build system tests that validate the compiler, runtime, and tooling.

For information about the CI/CD pipeline configuration and release process, see [CI/CD Pipeline](#6.1) and [Release Process](#6.4). For building the compiler from source, see [Building from Source](#6.2).

## Test Suite Organization

The ReScript testing infrastructure consists of multiple specialized test suites that validate different layers of the compiler toolchain:

```mermaid
graph TB
    subgraph "Test Suites"
        SyntaxTests["Syntax Tests<br/>./scripts/test_syntax.sh"]
        MochaTests["Mocha Tests<br/>tests/tests/"]
        BuildTests["Build System Tests<br/>tests/build_tests/"]
        OunitTests["Ounit Tests<br/>tests/ounit_tests/"]
        AnalysisTests["Analysis Tests<br/>tests/analysis_tests/"]
        ToolsTests["Tools Tests<br/>tests/tools_tests/"]
        GentypeTests["Gentype Tests<br/>tests/gentype_tests/"]
        RewatchTests["Rewatch Tests<br/>rewatch/tests/"]
        PlaygroundTests["Playground Tests<br/>packages/playground/"]
    end
    
    subgraph "Test Entry Points"
        TestJS["node scripts/test.js"]
        TestSyntaxSH["./scripts/test_syntax.sh"]
        MakeTest["make test"]
        MakeTestAll["make test-all"]
    end
    
    subgraph "Test Targets by Component"
        CompilerLayer["Compiler:<br/>Syntax, Ounit"]
        RuntimeLayer["Runtime:<br/>Mocha"]
        BuildLayer["Build System:<br/>Build Tests, Rewatch"]
        ToolingLayer["Tooling:<br/>Analysis, Tools, Gentype"]
        PlaygroundLayer["Playground:<br/>Playground Tests"]
    end
    
    MakeTest --> TestJS
    TestJS --> MochaTests
    TestJS --> BuildTests
    TestJS --> OunitTests
    
    MakeTestAll --> TestJS
    MakeTestAll --> GentypeTests
    MakeTestAll --> AnalysisTests
    MakeTestAll --> ToolsTests
    MakeTestAll --> RewatchTests
    
    TestSyntaxSH --> SyntaxTests
    
    SyntaxTests --> CompilerLayer
    OunitTests --> CompilerLayer
    MochaTests --> RuntimeLayer
    BuildTests --> BuildLayer
    RewatchTests --> BuildLayer
    AnalysisTests --> ToolingLayer
    ToolsTests --> ToolingLayer
    GentypeTests --> ToolingLayer
    PlaygroundTests --> PlaygroundLayer
```

**Sources:** [.github/workflows/ci.yml:336-421](), [Makefile:164-198](), [CONTRIBUTING.md:213-246]()

### Test Suite Descriptions

| Test Suite | Location | Purpose | Test Runner |
|------------|----------|---------|-------------|
| **Syntax Tests** | `tests/syntax/` | Parser and printer correctness, roundtrip testing | Shell script |
| **Mocha Tests** | `tests/tests/` | Runtime library behavior, JavaScript output validation | Mocha (Node.js) |
| **Build System Tests** | `tests/build_tests/` | Build configuration, dependency resolution, incremental builds | Custom runner |
| **Ounit Tests** | `tests/ounit_tests/` | Compiler internals, OCaml module unit tests | OUnit (OCaml) |
| **Analysis Tests** | `tests/analysis_tests/` | LSP server, editor integration, code analysis | Make-based |
| **Tools Tests** | `tests/tools_tests/` | CLI tools and utilities | Make-based |
| **Gentype Tests** | `tests/gentype_tests/` | TypeScript generation, interop | Make-based |
| **Rewatch Tests** | `rewatch/tests/` | Rewatch build system, file watching, incremental compilation | Shell script |
| **Playground Tests** | `packages/playground/` | Browser compiler bundle, JSOO output | Yarn workspace |

**Sources:** [CONTRIBUTING.md:213-246](), [Makefile:164-198](), [lib_dev/paths.js:41-101]()

## Test Directory Structure

```mermaid
graph TB
    TestsRoot["tests/"]
    
    TestsRoot --> TestsTests["tests/<br/>Mocha runtime tests"]
    TestsRoot --> BuildTests["build_tests/<br/>Build system tests"]
    TestsRoot --> OunitTests["ounit_tests/<br/>Compiler unit tests"]
    TestsRoot --> AnalysisTests["analysis_tests/<br/>LSP and analysis"]
    TestsRoot --> ToolsTests["tools_tests/<br/>CLI tools tests"]
    TestsRoot --> GentypeTests["gentype_tests/<br/>TypeScript generation"]
    TestsRoot --> DocstringTests["docstring_tests/<br/>API doc tests"]
    TestsRoot --> PackageTests["package_tests/<br/>Installation tests"]
    TestsRoot --> SyntaxTests["syntax/<br/>Parser tests"]
    
    TestsTests --> MtRes["mt.res<br/>Mocha test utilities"]
    TestsTests --> TestUtilsRes["test_utils.res<br/>Test helpers"]
    TestsTests --> TestFiles["*_test.res<br/>Test files"]
    
    BuildTests --> BuildTestDirs["individual test dirs<br/>Each with rescript.json"]
    
    GentypeTests --> TSReactExample["typescript-react-example/<br/>Integration test project"]
    
    PackageTests --> InstallTest["installation_test/<br/>npm install validation"]
```

**Sources:** [lib_dev/paths.js:41-101](), [CONTRIBUTING.md:265-299]()

## Local Test Execution

### Primary Test Commands

The test infrastructure provides several Make targets and scripts for running tests locally:

```mermaid
graph LR
    subgraph "Make Targets"
        MakeTest["make test"]
        MakeTestAll["make test-all"]
        MakeTestSyntax["make test-syntax"]
        MakeTestAnalysis["make test-analysis"]
        MakeTestGentype["make test-gentype"]
        MakeTestRewatch["make test-rewatch"]
    end
    
    subgraph "Direct Script Execution"
        TestJSAll["node scripts/test.js -all"]
        TestJSMocha["node scripts/test.js -mocha"]
        TestJSBsb["node scripts/test.js -bsb"]
        TestJSOunit["node scripts/test.js -ounit"]
        TestSyntaxSH["./scripts/test_syntax.sh"]
    end
    
    MakeTest --> TestJSAll
    TestJSAll --> TestJSMocha
    TestJSAll --> TestJSBsb
    TestJSAll --> TestJSOunit
    
    MakeTestSyntax --> TestSyntaxSH
```

**Sources:** [Makefile:164-198](), [CONTRIBUTING.md:217-245]()

### Test Execution Requirements

Before running tests, the compiler and runtime must be built:

1. **Build Compiler**: `make compiler` or `dune build`
2. **Build Runtime**: `make lib` or `yarn workspace @rescript/runtime build`
3. **Build Ninja**: `make ninja`
4. **Build Rewatch**: `make rewatch`

The Makefile manages dependencies between these components and test targets via build stamps:

- [`COMPILER_BUILD_STAMP`](.github/workflows/ci.yml:54)() - `_build/log` updated by dune builds
- [`RUNTIME_BUILD_STAMP`](.github/workflows/ci.yml:58)() - `packages/@rescript/runtime/.buildstamp`
- [`NINJA_EXE`](.github/workflows/ci.yml:78)() - Built ninja binary
- [`RESCRIPT_EXE`](.github/workflows/ci.yml:97)() - Built rewatch binary

**Sources:** [Makefile:40-58](), [Makefile:119-157](), [CONTRIBUTING.md:104-147]()

### Test Execution Flags and Options

The `scripts/test.js` runner supports multiple flags:

| Flag | Description | Test Suite |
|------|-------------|------------|
| `-all` | Run all core tests (mocha, build system, ounit) | Combined |
| `-mocha` | Run Mocha runtime tests only | `tests/tests/` |
| `-bsb` | Run build system integration tests | `tests/build_tests/` |
| `-ounit` | Run OCaml unit tests | `tests/ounit_tests/` |

**Sources:** [CONTRIBUTING.md:217-245](), [.github/workflows/ci.yml:354]()

## Syntax Test Infrastructure

Syntax tests validate the parser and pretty-printer through roundtrip testing:

```mermaid
graph LR
    ResFile[".res Source File"]
    Parse["Parse with res_parser"]
    AST["Parsetree AST"]
    Print["Print with res_printer"]
    OutputRes["Output .res"]
    Compare["Compare with Original"]
    
    ResFile --> Parse
    Parse --> AST
    AST --> Print
    Print --> OutputRes
    OutputRes --> Compare
    ResFile --> Compare
    
    Compare -->|Match| Pass["Test Pass"]
    Compare -->|Differ| Fail["Test Fail"]
```

The syntax test script at [scripts/test_syntax.sh]() executes:

1. Parses ReScript files with `res_parser`
2. Pretty-prints the AST back to ReScript
3. Compares output with original (when `ROUNDTRIP_TEST=1`)
4. Validates parser error recovery

**Roundtrip Testing**: When enabled via environment variable `ROUNDTRIP_TEST=1`, the script ensures that:
```
parse(file) -> AST -> print(AST) == file
```

This validates that the parser and printer are exact inverses.

**Sources:** [.github/workflows/ci.yml:336-340](), [Makefile:185-189](), [CONTRIBUTING.md:169-185]()

## Mocha Test Infrastructure

Mocha tests validate runtime library behavior and JavaScript output correctness. Test files follow specific conventions:

### Test File Structure

Test files in `tests/tests/src/` must:
- End with `_test.res` suffix
- Use Mocha bindings from `mt.res`
- Import test utilities from `test_utils.res`

**Example test file structure** (from CONTRIBUTING.md):

```rescript
open Mocha
open Test_utils

describe(__MODULE__, () => {
  test("test_name", () => {
    eq(__LOC__, expectedValue, actualValue)
  })
})
```

**Sources:** [CONTRIBUTING.md:265-289]()

### Mocha Test Types

The infrastructure supports two types of Mocha tests:

1. **Executable Tests**: Run JavaScript code and assert results
   - Compiled to `.js` files
   - Executed by Mocha test runner
   - Validate runtime behavior

2. **Expectation Tests**: Verify JavaScript output
   - Plain `.res` files without test functions
   - Compiled to `.js` files
   - Checked into version control as golden files
   - Diffs indicate regressions

Both types are built with `node scripts/test.js -mocha` and checked into git for regression tracking.

**Sources:** [CONTRIBUTING.md:257-299](), [.github/workflows/ci.yml:353-357]()

## Build System Test Infrastructure

Build system tests validate the `rescript-legacy` and `rewatch` build orchestrators:

```mermaid
graph TB
    subgraph "Build Test Execution"
        TestRunner["node scripts/test.js -bsb"]
        
        TestRunner --> TestProjects["Individual Test Projects"]
        
        TestProjects --> Project1["test_project_1/<br/>rescript.json"]
        TestProjects --> Project2["test_project_2/<br/>rescript.json"]
        TestProjects --> ProjectN["test_project_N/<br/>rescript.json"]
        
        Project1 --> BuildProject1["Build with rescript-legacy"]
        Project2 --> BuildProject2["Build with rescript-legacy"]
        ProjectN --> BuildProjectN["Build with rescript-legacy"]
        
        BuildProject1 --> ValidateOutput1["Validate Output"]
        BuildProject2 --> ValidateOutput2["Validate Output"]
        BuildProjectN --> ValidateOutputN["Validate Output"]
    end
    
    subgraph "Test Scenarios"
        ValidateOutput1 --> Incremental["Incremental builds"]
        ValidateOutput2 --> Dependencies["Dependency resolution"]
        ValidateOutputN --> Configuration["Build configuration"]
    end
```

Each test project in `tests/build_tests/` contains:
- `rescript.json` - Build configuration
- Source files to compile
- Expected output files

The test runner:
1. Builds each project
2. Validates generated JavaScript
3. Tests incremental rebuild behavior
4. Verifies dependency tracking

**Sources:** [CONTRIBUTING.md:231-237](), [lib_dev/paths.js:51-53]()

## Rewatch Test Infrastructure

Rewatch tests validate the Rust-based build system:

```mermaid
graph TB
    TestScript["rewatch/tests/suite.sh"]
    RescriptExe["rescript executable"]
    
    TestScript --> TestRepo["rewatch/testrepo/"]
    TestScript --> RescriptExe
    
    TestRepo --> TestFiles["Test .res files"]
    TestRepo --> Config["rescript.json"]
    
    TestScript --> FileWatching["File watching tests"]
    TestScript --> ParallelCompilation["Parallel compilation tests"]
    TestScript --> IncrementalBuilds["Incremental build tests"]
    TestScript --> DepGraph["Dependency graph tests"]
    
    FileWatching --> ModifyFiles["Modify files"]
    FileWatching --> VerifyRebuild["Verify automatic rebuild"]
    
    ParallelCompilation --> MultipleFiles["Compile multiple files"]
    ParallelCompilation --> VerifyParallel["Verify parallel execution"]
    
    IncrementalBuilds --> TouchFile["Touch single file"]
    IncrementalBuilds --> VerifyMinimal["Verify minimal recompilation"]
```

The rewatch test suite [rewatch/tests/suite.sh]() executes:

1. **Functional Tests**: Basic compilation scenarios
2. **Watch Mode Tests**: File monitoring and automatic rebuilds
3. **Incremental Tests**: Minimal recompilation verification
4. **Dependency Tests**: Transitive dependency handling

Tests are run with: `./rewatch/tests/suite.sh rewatch/target/release/rescript`

**Sources:** [.github/workflows/ci.yml:375-377](), [Makefile:195-196](), [CONTRIBUTING.md:370-377]()

## CI/CD Test Execution Pipeline

The GitHub Actions workflow executes comprehensive testing across multiple platforms:

```mermaid
graph TB
    subgraph "build-compiler Job"
        BuildMatrix["Build Matrix<br/>5 OS × Architecture"]
        
        BuildMatrix --> BuildLinuxX64["ubuntu-24.04<br/>x64"]
        BuildMatrix --> BuildLinuxArm["ubuntu-24.04-arm<br/>ARM64"]
        BuildMatrix --> BuildMacX64["macos-15-intel<br/>x64"]
        BuildMatrix --> BuildMacArm["macos-15<br/>ARM64"]
        BuildMatrix --> BuildWindows["windows-2025<br/>x64"]
        
        BuildLinuxX64 --> CompilerTests["Compiler Tests"]
        BuildLinuxArm --> CompilerTests
        
        CompilerTests --> SyntaxTest["Syntax Tests<br/>./scripts/test_syntax.sh"]
        CompilerTests --> RuntimeBuild["Build @rescript/runtime"]
        CompilerTests --> VersionCheck["Version Check<br/>yarn constraints"]
        CompilerTests --> AllTests["All Tests<br/>node scripts/test.js -all"]
        CompilerTests --> AnalysisToolsTests["Analysis/Tools Tests<br/>make -C tests/..."]
        CompilerTests --> GentypeTest["Gentype Tests"]
        CompilerTests --> RewatchTest["Rewatch Tests"]
        
        AllTests --> CheckDiffs["Check for diffs<br/>git diff --exit-code"]
    end
    
    subgraph "Integration Tests"
        CompilerTests --> PkgPrNew["pkg-pr-new Job"]
        PkgPrNew --> InstallNpm["test-installation-npm"]
        PkgPrNew --> InstallPnpm["test-installation-pnpm"]
        PkgPrNew --> IntegRewatch["test-integration-rewatch"]
        
        InstallNpm --> Matrix5["5 OS Tests"]
        InstallPnpm --> Matrix5
        IntegRewatch --> Matrix5
    end
    
    subgraph "Release Tests"
        PkgPrNew --> PublishJob["publish Job<br/>(on tags only)"]
    end
```

**Sources:** [.github/workflows/ci.yml:24-724]()

### CI Test Matrix Strategy

The CI pipeline uses a matrix strategy to test across platforms:

| OS | Architecture | OCaml Version | Special Tests |
|---|---|---|---|
| ubuntu-24.04 | x64 | 5.3.0+static | Uploads binaries, libs |
| ubuntu-24.04-arm | ARM64 | 5.3.0+static | Playground build, benchmarks |
| macos-15-intel | x64 | 5.3.0 | Uploads binaries |
| macos-15 | ARM64 | 5.3.0 | Uploads binaries |
| windows-2025 | x64 | 5.3.0 | Uploads binaries |
| ubuntu-24.04 | x64 | 5.0.0+static | Minimum OCaml version check |

**Sources:** [.github/workflows/ci.yml:28-69]()

### CI Test Execution Order

Within each matrix job, tests execute in this order:

1. **Setup** (lines 76-247):
   - Checkout code
   - Install Node.js and dependencies
   - Setup OCaml and OPAM
   - Build compiler, rewatch, ninja

2. **Syntax Tests** (lines 336-340):
   - `./scripts/test_syntax.sh`
   - Roundtrip tests on non-Windows

3. **Runtime Build** (lines 342-348):
   - `yarn workspace @rescript/runtime build`
   - Check for uncommitted changes

4. **Version Validation** (lines 350-351):
   - `yarn constraints`

5. **Core Tests** (lines 353-357):
   - `node scripts/test.js -all`
   - Check for test output diffs

6. **Platform-Specific Tests** (lines 359-377):
   - Analysis tests (non-Windows, non-Linux)
   - Gentype tests (non-Windows)
   - Rewatch tests (all platforms)

**Sources:** [.github/workflows/ci.yml:76-377]()

## Integration Testing

### Installation Testing

The CI pipeline validates package installation across package managers:

```mermaid
graph TB
    PkgPrNew["pkg-pr-new publish"]
    
    PkgPrNew --> NpmTest["test-installation-npm"]
    PkgPrNew --> PnpmTest["test-installation-pnpm"]
    PkgPrNew --> RewatchInteg["test-integration-rewatch"]
    
    NpmTest --> NpmInstall["npm install from pkg.pr.new"]
    PnpmTest --> PnpmInstall["pnpm install from pkg.pr.new"]
    
    NpmInstall --> VerifyNpm["Verify installation:<br/>npx rescript -h<br/>npx rescript-legacy build"]
    PnpmInstall --> VerifyPnpm["Verify installation:<br/>pnpm rescript -h<br/>pnpm rescript-legacy build"]
    
    RewatchInteg --> RewatchInstall["Install in testrepo"]
    RewatchInstall --> RunSuite["./rewatch/tests/suite.sh"]
```

Installation tests run on all platforms and verify:
- Package can be installed via npm/pnpm
- CLI binaries are accessible
- Basic compilation works
- Rewatch integration functions correctly

**Test Location**: `tests/package_tests/installation_test/`

**Sources:** [.github/workflows/ci.yml:551-686]()

### Playground Testing

Playground tests validate the browser-based compiler bundle:

1. **Build Playground** (line 415-417):
   - `opam exec -- make playground`
   - Creates JSOO-compiled `compiler.js`

2. **Test Playground** (line 419-421):
   - `yarn workspace playground test`
   - Validates bundle loads and compiles code

3. **CDN Upload** (line 438-440, tags only):
   - `yarn workspace playground upload-bundle`
   - Uploads to Cloudflare R2

**Sources:** [.github/workflows/ci.yml:415-441](), [Makefile:200-229]()

## Artifact Validation

The CI pipeline verifies that no unexpected files are added to npm packages:

```mermaid
graph LR
    BuildArtifacts["Build Artifacts"]
    ArtifactList["packages/artifacts.json"]
    
    BuildArtifacts --> UpdateScript["node ./scripts/updateArtifactList.js"]
    UpdateScript --> GeneratedList["Generated artifact list"]
    
    ArtifactList --> GitDiff["git diff --exit-code"]
    GeneratedList --> GitDiff
    
    GitDiff -->|No changes| Pass["Artifacts unchanged"]
    GitDiff -->|Changes detected| Fail["Update required:<br/>make artifacts"]
```

The artifact validation:
1. Runs `yarn pack --dry-run` for each package
2. Generates list of files that would be published
3. Compares against checked-in `packages/artifacts.json`
4. Fails CI if discrepancies exist

**To update artifacts locally**: `make artifacts`

**Sources:** [.github/workflows/ci.yml:494-497](), [scripts/updateArtifactList.js:1-66](), [Makefile:160-162]()

## Test Output and Validation

### Compiler Test Output Checking

The test infrastructure validates that tests don't produce unexpected changes:

```mermaid
graph TB
    RunTests["node scripts/test.js -all"]
    
    RunTests --> GenerateJS["Generate .js output files"]
    RunTests --> ModifyCMI["Update .cmi/.cmj files"]
    
    GenerateJS --> CheckTests["git diff --ignore-cr-at-eol<br/>--exit-code tests"]
    
    CheckTests -->|Clean| Success["Tests pass"]
    CheckTests -->|Diffs found| Failure["Unexpected changes:<br/>Review and commit"]
```

After test execution, the CI checks for changes in the `tests/` directory:
- `.js` files generated by compilation
- Test output files
- Any modified expectations

**Purpose**: Ensures test output matches checked-in golden files, catching unintended regressions in compiler output.

**Sources:** [.github/workflows/ci.yml:356-357]()

### Runtime Build Validation

Similarly, runtime builds are validated for uncommitted changes:

```mermaid
graph LR
    BuildRuntime["yarn workspace<br/>@rescript/runtime build"]
    
    BuildRuntime --> GenerateJS["Generate lib/js/ and lib/es6/"]
    
    GenerateJS --> CheckLib["git diff --exit-code<br/>lib/js lib/es6"]
    
    CheckLib -->|Clean| Pass["Runtime unchanged"]
    CheckLib -->|Diffs| Fail["Runtime changes detected"]
```

**Sources:** [.github/workflows/ci.yml:346-348]()

## Platform-Specific Test Considerations

### Windows Testing

Windows tests have special requirements:

1. **Git Configuration** (lines 77-82):
   - Disables autocrlf to prevent line ending issues
   - Sets longpaths to handle deep directory structures

2. **Bash Environment** (lines 370-373):
   - Adjusts PATH to use Git Bash instead of Cygwin
   - Required for rewatch test execution

3. **Roundtrip Tests Disabled** (line 338):
   - `ROUNDTRIP_TEST=0` on Windows
   - Line ending differences cause false failures

**Sources:** [.github/workflows/ci.yml:77-82](), [.github/workflows/ci.yml:370-373]()

### Linux Static Compilation

Linux builds use static linking for portability:

```bash
# Compiler
opam exec -- dune build --display quiet --profile static

# Ninja
LDFLAGS=-static node scripts/buildNinjaBinary.js
```

Static binaries can run on any Linux distribution without dependency issues.

**Sources:** [.github/workflows/ci.yml:270-272](), [.github/workflows/ci.yml:322-326]()

## Test Caching Strategy

The CI pipeline uses aggressive caching to speed up builds:

```mermaid
graph TB
    subgraph "Cache Layers"
        OPAMCache["OPAM Environment Cache<br/>~/.opam, _opam"]
        RewatchCache["Rewatch Build Cache<br/>rewatch/target"]
        NinjaCache["Ninja Build Cache<br/>ninja/ninja"]
        CompilerCache["Compiler Build Cache<br/>_build"]
        YarnCache["Yarn Dependencies<br/>.yarn/cache"]
    end
    
    subgraph "Cache Keys"
        OPAMKey["OS + OCaml version + *.opam hash"]
        RewatchKey["Rust target + Cargo.lock hash"]
        NinjaKey["OS + ninja/src/** hash"]
        CompilerKey["OS + OCaml + *.opam hash"]
        YarnKey["yarn.lock hash"]
    end
    
    OPAMCache --- OPAMKey
    RewatchCache --- RewatchKey
    NinjaCache --- NinjaKey
    CompilerCache --- CompilerKey
    YarnCache --- YarnKey
```

**Cache Invalidation**: Caches are invalidated when:
- Dependencies change (lock files, opam files)
- Source files change (for specific components)
- Platform or compiler version changes

**Sources:** [.github/workflows/ci.yml:108-209](), [.github/workflows/ci.yml:248-294](), [.github/workflows/ci.yml:299-331]()

## Developer Workflow for Testing

### Running Tests Locally

**Basic workflow**:

```bash
# Initial setup
make                    # Build compiler, rewatch, ninja
make lib               # Build runtime library

# Run all tests
make test              # Core tests only
make test-all          # All tests including gentype, analysis, tools

# Run specific test suites
make test-syntax       # Syntax tests
make test-gentype      # Gentype integration tests
make test-rewatch      # Rewatch tests
make test-analysis     # Analysis/LSP tests

# Direct script execution
node scripts/test.js -mocha    # Runtime tests only
node scripts/test.js -bsb      # Build system tests only
node scripts/test.js -ounit    # Compiler unit tests only
```

**Sources:** [Makefile:164-198](), [CONTRIBUTING.md:160-221]()

### Writing New Tests

**Mocha test files** (`tests/tests/src/*_test.res`):

1. Create file ending with `_test.res`
2. Import test utilities: `open Mocha` and `open Test_utils`
3. Write test suite using `describe` and `test` functions
4. Build with `node scripts/test.js -mocha`
5. Check in both `.res` and generated `.js` files

**Expectation test files**:

1. Create `.res` file in `tests/tests/src/`
2. Write code to test compilation output
3. Build with `node scripts/test.js -mocha`
4. Review generated `.js` file
5. Check in both `.res` and `.js` files as golden files

**Sources:** [CONTRIBUTING.md:264-299]()

### Updating Test Snapshots

When compiler changes intentionally modify output:

1. Run tests to generate new output
2. Review changes with `git diff tests/`
3. Verify changes are expected
4. Commit updated test files

For runtime changes:
```bash
make lib
git diff packages/@rescript/runtime/lib/
# Review and commit if expected
```

**Sources:** [CONTRIBUTING.md:295-299](), [.github/workflows/ci.yml:346-357]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)
- [yarn.config.cjs](yarn.config.cjs)

</details>



This document explains the versioning and release process for ReScript packages, providing a detailed guide for maintainers to create and publish new releases of the ReScript compiler, standard library, and related tools.

## Overview

The ReScript release process involves preparing code changes, updating version information, triggering automated builds, publishing npm packages, and preparing for the next development cycle. The process ensures that all binaries for different platforms (macOS, Linux, Windows - both x64 and ARM64) are properly built, packaged, and tested before releasing.

```mermaid
flowchart TD
    subgraph "Release Process Stages"
        direction TB
        A["Prepare Release"] --> B["Create Release Tag"] 
        B --> C["CI Build Process"]
        C --> D["Verify Artifacts"]
        D --> E["Publish to npm"]
        E --> F["Update Documentation"]
        F --> G["Prepare for Next Version"]
    end

    subgraph "Key Actors"
        Dev["Maintainer"]
        CI["GitHub Actions"]
        NPM["npm Registry"]
        Users["End Users"]
    end

    Dev --> A
    Dev --> B
    CI --> C
    Dev --> D
    CI --> E
    Dev --> F
    Dev --> G
    NPM --> Users
```

Sources: [CONTRIBUTING.md:395-414](), [.github/workflows/ci.yml:1-48]()

## Release Preparation

The release preparation phase includes verifying the version number, updating the changelog, and ensuring all necessary changes are included.

### Version Verification

Before creating a release, verify that the version number is already set correctly. After each release, the version number should be incremented in preparation for the next release.

The version is stored in multiple files that need to be kept in sync:
- `package.json` (main package)
- `compiler/common/bs_version.ml` (compiler version)
- `rewatch/Cargo.toml` (Rust-based build system)
- Platform-specific packages (e.g., `@rescript/darwin-arm64/package.json`)

The version synchronization is enforced through Yarn constraints defined in `yarn.config.cjs`.

### Changelog Update

1. Create a pull request to update `CHANGELOG.md`.
2. Remove the "(Unreleased)" designation for the version to be released.
3. Merge the PR and ensure that the build completes successfully.

Sources: [CONTRIBUTING.md:397-401](), [yarn.config.cjs:16-96](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:1-4]()

## Release Build Process

The release build process is largely automated through GitHub Actions CI/CD.

```mermaid
flowchart TD
    Start["Push Tag (e.g., v12.0.0)"] --> TriggerCI["Trigger GitHub Actions"]
    
    subgraph "GitHub Actions CI"
        direction TB
        BuildRewatch["Build Rewatch\nFor all platforms"] --> |"Upload artifacts"| CollectArtifacts
        BuildCompiler["Build Compiler\nFor all platforms"] --> |"Upload artifacts"| CollectArtifacts
        BuildPlayground["Build Playground\n(for CDN)"] --> UploadBundle["Upload to Cloudflare R2"]
        GenerateApiDocs["Generate API Docs"] --> UploadApiDocs["Upload API Docs"]
        
        CollectArtifacts["pkg-pr-new Job:\nCollect & Organize Artifacts"] --> CreatePackage["Create npm packages:\n- rescript\n- @rescript/*"]
        CreatePackage --> Test["Installation Test\nOn all platforms"]
        Test --> Publish["Publish packages\nwith 'ci' tag"]
        
        UploadApiDocs --> UpdateWebsite["Update API docs\non rescript-lang.org"]
    end
    
    TriggerCI --> BuildRewatch
    TriggerCI --> BuildCompiler
    TriggerCI --> BuildPlayground
    TriggerCI --> GenerateApiDocs
    
    Publish --> VerifyRelease["Manual Verification"]
    VerifyRelease --> UpdateTags["Update npm tags\n(latest or next)"]
    UpdateTags --> CreateRelease["Create GitHub Release"]
    CreateRelease --> NextVersion["Increment version\nfor next development"]
    
    subgraph "Manual Steps"
        direction TB
        VerifyRelease
        UpdateTags
        CreateRelease
        NextVersion
    end
```

Sources: [.github/workflows/ci.yml:22-720](), [CONTRIBUTING.md:402-414]()

### Triggering the Release

1. Tag the commit with the version number (e.g., "v12.0.0" or "v12.0.0-beta.1") and push the tag.
2. This triggers a tag build in GitHub Actions that will:
   - Build compiler and rewatch components for all supported platforms
   - Package the artifacts
   - Run installation tests
   - Upload the playground bundle to Cloudflare R2
   - Update API documentation on the website
   - Publish the npm packages with the "ci" tag

Sources: [CONTRIBUTING.md:402-403](), [.github/workflows/ci.yml:3-12](), [.github/workflows/ci.yml:684-720]()

### Build Matrix

The CI builds ReScript components for multiple platforms and OCaml versions:

```mermaid
flowchart LR
    Build["build-compiler Job"] --> Platforms

    subgraph "Platforms"
        direction TB
        MacOSX64["macOS x64\n(macos-13)"]
        MacOSARM["macOS ARM64\n(macos-14)"]
        LinuxX64["Linux x64\n(ubuntu-24.04)"]
        LinuxARM["Linux ARM64\n(ubuntu-24.04-arm)"]
        Windows["Windows x64\n(windows-latest)"]
    end

    subgraph "OCaml Versions"
        direction TB
        OCaml53["OCaml 5.3.0\n(Primary)"]
        OCaml52["OCaml 5.2.1\n(Compatibility)"]
        OCaml50["OCaml 5.0.0\n(Compatibility)"]
        OCaml414["OCaml 4.14.2\n(Compatibility)"]
    end

    subgraph "Components"
        direction TB
        Compiler["Compiler (bsc.exe)"]
        Tools["Tools (rescript-tools.exe)"]
        Helper["BSB Helper (bsb_helper.exe)"]
        Analysis["Editor Analysis\n(rescript-editor-analysis.exe)"]
        Rewatch["File Watcher (rescript.exe)"]
        Legacy["Legacy Build System\n(rescript-legacy.exe)"]
        Ninja["Ninja Build System (ninja.exe)"]
    end

    Platforms --> OCaml53
    OCaml53 --> Components
```

Sources: [.github/workflows/ci.yml:23-73](), [.github/workflows/ci.yml:89-112](), [scripts/copyExes.js:36-50](), [packages/@rescript/linux-arm64/package.json:31-39]()

### Packaging Process

1. The `pkg-pr-new` job in CI collects artifacts from all platform builds.
2. The `moveArtifacts.sh` script organizes binaries by platform.
3. The `npmPack.js` script creates the npm packages and checks the artifact list.
4. For Linux builds, the script verifies that all executables are statically linked.
5. The packages are published to the `pkg.pr.new` service for testing.

```mermaid
flowchart TD
    subgraph "Package Distribution Architecture"
        direction TB
        MainPkg["rescript\n(Main Package)"]
        
        MainPkg --> |"optionalDependencies"| PlatformPkgs["Platform-Specific Packages"]
        
        subgraph "PlatformPkgs"
            DarwinArm["@rescript/darwin-arm64\n(macOS ARM64)"]
            DarwinX64["@rescript/darwin-x64\n(macOS Intel)"]
            LinuxArm["@rescript/linux-arm64\n(Linux ARM64)"]
            LinuxX64["@rescript/linux-x64\n(Linux x64)"]
            Win32X64["@rescript/win32-x64\n(Windows x64)"]
        end
        
        MainPkg --> |"includes"| Stdlib["Standard Library\n(lib/es6, lib/js)"]
        MainPkg --> |"includes"| CLI["CLI Scripts\n(rescript, bsc, etc.)"]
    end
```

Sources: [.github/workflows/ci.yml:470-499](), [.github/workflows/moveArtifacts.sh:1-41](), [scripts/npmPack.js:1-91](), [package.json:78-84]()

## Publishing and Verification

After the CI build completes:

1. Verify that the playground bundle is available on the Cloudflare R2 storage.
2. Verify the new version on npm with `npm info rescript`.
3. Test the new version thoroughly.
4. Tag the packages appropriately on npm:
   ```
   npm dist-tag add rescript@<version> <tag>
   npm dist-tag add @rescript/std@<version> <tag>
   ```
   Where `<tag>` is either `latest` or `next` depending on the release type.

Sources: [CONTRIBUTING.md:404-408](), [.github/workflows/ci.yml:684-720]()

### Installation Testing

The CI process includes jobs to test installation of the packages on all supported platforms with both npm and pnpm:

```mermaid
flowchart TD
    Package["pkg-pr-new Job"] --> |"Upload packages"| TestNpm["test-installation-npm"]
    Package --> |"Upload packages"| TestPnpm["test-installation-pnpm"]
    Package --> |"Upload packages"| TestRewatch["test-integration-rewatch"]
    
    subgraph "Installation Tests"
        direction TB
        subgraph "NPM Test"
            TestNpm --> MakeTempDir1["Make test directory"]
            MakeTempDir1 --> InstallNpm["npm install from pkg.pr.new"]
            InstallNpm --> RunTestNpm["Test: npx rescript build"]
        end
        
        subgraph "PNPM Test"
            TestPnpm --> MakeTempDir2["Make test directory"]
            MakeTempDir2 --> InstallPnpm["pnpm install from pkg.pr.new"]
            InstallPnpm --> RunTestPnpm["Test: pnpm rescript build"]
        end
        
        subgraph "Rewatch Integration Test"
            TestRewatch --> InstallRewatch["Install in rewatch/testrepo"]
            InstallRewatch --> RunRewatch["Run rewatch integration tests"]
        end
    end
    
    TestNpm --> |"All platforms pass"| Publish["publish Job"]
    TestPnpm --> |"All platforms pass"| Publish
    TestRewatch --> |"All platforms pass"| Publish
```

Sources: [.github/workflows/ci.yml:542-683]()

## Post-Release Steps

After successfully publishing the release:

1. Create a release entry on GitHub Releases, copying the changes from `CHANGELOG.md`.
2. Create a PR with the following changes for the next version:
   - Increment the `EXPECTED_VERSION` number in `yarn.config.cjs` for the next version
   - Run `yarn constraints --fix` to propagate the version to other files
   - Update `CHANGELOG.md` with an entry for the next version (e.g., "12.0.0-beta.6 (Unreleased)")
3. Coordinate any forum/blog posts to announce the release.

Sources: [CONTRIBUTING.md:409-414](), [yarn.config.cjs:16-17]()

## CI Implementation Details

The GitHub Actions workflow is defined in `.github/workflows/ci.yml` and consists of several jobs:

1. `build-compiler`: Builds the compiler components for all platforms (includes rewatch)
2. `pkg-pr-new`: Collects artifacts and creates npm packages for testing
3. `api-docs`: Updates API documentation on the website
4. `test-installation-npm`: Tests package installation with npm
5. `test-installation-pnpm`: Tests package installation with pnpm
6. `test-integration-rewatch`: Tests rewatch integration
7. `publish`: Publishes the packages to npm (only runs on tags)

The workflow uses caching extensively to speed up the build process, including:
- OPAM environment caching
- Rust build caching (for rewatch)
- Compiler build state caching
- Ninja build caching

For publishing, the CI uploads the packages with a tag "ci" initially, allowing for verification before promoting to "latest" or "next" manually.

Sources: [.github/workflows/ci.yml:22-720]()

## Static Linking Requirements

For Linux builds, all executables must be statically linked to ensure they work across different Linux distributions. The CI pipeline builds Linux executables with the static profile and includes a check to verify static linking:

```bash
check_statically_linked() {
    local dir=$1
    local all_statically_linked=true

    for file in "$dir"/*; do
        if [ -f "$file" ]; then
            if file "$file" | grep -Eq "statically linked|static-pie linked"; then
                echo "$file is statically linked."
            else
                echo "$file is NOT statically linked."
                all_statically_linked=false
            fi
        fi
    done

    if $all_statically_linked; then
        echo "All files in $dir are statically linked executables."
    else
        echo "Error: Not all files in $dir are statically linked executables."
        exit 1
    fi
}
```

The OCaml compiler is built with static linking options for Linux:
```
opam exec -- dune build --display quiet --profile static
```

Sources: [.github/workflows/moveArtifacts.sh:4-26](), [.github/workflows/moveArtifacts.sh:40-41](), [.github/workflows/ci.yml:272-273]()

## Version Management

The version number is stored in multiple files that need to be kept in sync:

1. `yarn.config.cjs` (defines `EXPECTED_VERSION`)
2. `package.json` (main package)
3. `packages/std/package.json` (@rescript/std package)
4. `packages/@rescript/*/package.json` (platform-specific packages)
5. `compiler/common/bs_version.ml` (used by the compiler)
6. `rewatch/Cargo.toml` (Rust-based build system)

The version synchronization is enforced through Yarn constraints. When preparing for a new version, you update the `EXPECTED_VERSION` in `yarn.config.cjs` and run `yarn constraints --fix` to propagate the changes to all other files.

```mermaid
flowchart TD
    YarnConfig["yarn.config.cjs\nEXPECTED_VERSION"] --> |"yarn constraints --fix"| AllPackages
    
    subgraph "AllPackages"
        direction TB
        MainPackage["package.json"]
        StdPackage["packages/std/package.json"]
        PlatformPackages["packages/@rescript/*/package.json"]
        CompilerVersion["compiler/common/bs_version.ml"]
        RewatchVersion["rewatch/Cargo.toml"]
    end
```

Sources: [yarn.config.cjs:16-96](), [CONTRIBUTING.md:411-413](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:1-4]()

## Troubleshooting Releases

If issues arise during the release process, you can debug the CI builds by downloading specific artifacts:

1. Go to the GitHub Actions page for the master branch or specific branch.
2. Select a specific run.
3. Download the `npm-packages` artifact.
4. Install the packages locally with:
   ```bash
   npm i <path_to_download>npm-packages/rescript-*.tgz
   ```
5. Test the build in your repository.

Sources: [CONTRIBUTING.md:396-411]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This document describes the version management system that ensures version consistency across all ReScript packages and components. ReScript uses a centralized constraint system implemented in Yarn to maintain synchronized version numbers across the main package, platform-specific binaries, the OCaml compiler, and the Rust build system.

For information about the release process and npm publishing, see [Release Process](#6.4).

## Overview

ReScript maintains version consistency across multiple independent components that must all share the same version number:

- The main `rescript` npm package
- Five platform-specific binary packages (`@rescript/linux-x64`, `@rescript/darwin-arm64`, etc.)
- The `@rescript/runtime` package
- The OCaml compiler source code
- The Rust rewatch build system

All version numbers are synchronized through a Yarn constraints system that validates and optionally fixes version mismatches during development.

**Current Version Schema**

All packages use semantic versioning with support for pre-release tags. As of this writing, the version is `13.0.0-alpha.1`, defined as the single source of truth in [yarn.config.cjs:17]().

```mermaid
graph TB
    YarnConfig["yarn.config.cjs<br/>EXPECTED_VERSION"]
    
    MainPackage["package.json<br/>rescript"]
    Runtime["packages/@rescript/runtime/package.json"]
    PlatformLinuxX64["packages/@rescript/linux-x64/package.json"]
    PlatformLinuxArm64["packages/@rescript/linux-arm64/package.json"]
    PlatformDarwinX64["packages/@rescript/darwin-x64/package.json"]
    PlatformDarwinArm64["packages/@rescript/darwin-arm64/package.json"]
    PlatformWin32["packages/@rescript/win32-x64/package.json"]
    
    CompilerVersion["compiler/common/bs_version.ml"]
    RewatchCargo["rewatch/Cargo.toml"]
    
    YarnConfig -->|"enforces version"| MainPackage
    YarnConfig -->|"enforces version"| Runtime
    YarnConfig -->|"enforces version"| PlatformLinuxX64
    YarnConfig -->|"enforces version"| PlatformLinuxArm64
    YarnConfig -->|"enforces version"| PlatformDarwinX64
    YarnConfig -->|"enforces version"| PlatformDarwinArm64
    YarnConfig -->|"enforces version"| PlatformWin32
    YarnConfig -->|"enforces version"| CompilerVersion
    YarnConfig -->|"enforces version"| RewatchCargo
```

**Diagram: Version Synchronization Architecture**

Sources: [yarn.config.cjs:1-102](), [package.json:1-112]()

## Constraint System

The version management system is implemented through Yarn's constraint mechanism, defined in [yarn.config.cjs]() using the `@yarnpkg/types` API.

### enforceCompilerMeta Function

The core constraint function `enforceCompilerMeta` performs three key operations:

1. **Workspace Package Metadata Enforcement** - Sets version and metadata for all `rescript` and `@rescript/*` packages
2. **Compiler Version File Validation** - Ensures `bs_version.ml` matches the expected version
3. **Rewatch Cargo File Validation** - Ensures `Cargo.toml` matches the expected version

```mermaid
graph TB
    Constraints["yarn constraints<br/>yarn.config.cjs"]
    
    subgraph "Enforcement Actions"
        CheckMode["Check Mode<br/>yarn constraints"]
        FixMode["Fix Mode<br/>yarn constraints --fix"]
    end
    
    subgraph "Validated Components"
        Workspaces["All @rescript/* workspaces<br/>version + metadata"]
        CompilerML["compiler/common/bs_version.ml<br/>let version = ..."]
        CargoToml["rewatch/Cargo.toml<br/>version = ..."]
    end
    
    Constraints --> CheckMode
    Constraints --> FixMode
    
    CheckMode -->|"validate only"| Workspaces
    CheckMode -->|"validate only"| CompilerML
    CheckMode -->|"validate only"| CargoToml
    
    FixMode -->|"set version"| Workspaces
    FixMode -->|"write file"| CompilerML
    FixMode -->|"write file + cargo check"| CargoToml
```

**Diagram: Constraint System Operation**

Sources: [yarn.config.cjs:16-96]()

### Package Metadata Enforcement

For each workspace matching the pattern `rescript` or `@rescript/*`, the constraint system enforces:

| Field | Value |
|-------|-------|
| `version` | `EXPECTED_VERSION` constant |
| `homepage` | `https://rescript-lang.org` |
| `bugs` | `https://github.com/rescript-lang/rescript/issues` |
| `repository.type` | `git` |
| `repository.url` | `git+https://github.com/rescript-lang/rescript.git` |
| `author.name` | `Hongbo Zhang` |
| `author.email` | `bobzhang1988@gmail.com` |
| `maintainers` | Array of 11 maintainers |
| `preferUnplugged` | `true` |

This ensures consistent package metadata across all published packages without manual synchronization.

Sources: [yarn.config.cjs:19-48](), [package.json:20-36]()

### OCaml Compiler Version Validation

The constraint system validates and optionally updates [compiler/common/bs_version.ml:24](), which contains:

```ocaml
let version = "13.0.0-alpha.1"
```

The validation uses a regular expression pattern `/^let version = "(?<version>[^"]+)"$/m` to extract and compare the version string.

In check mode, version mismatches produce an error:
```
compiler/common/bs_version.ml file need to be fixed; expected 13.0.0-alpha.1, found <actual_version>
```

In fix mode (`yarn constraints --fix`), the file is rewritten with the correct version.

Sources: [yarn.config.cjs:50-70](), [compiler/common/bs_version.ml:24]()

### Rust Rewatch Version Validation

The constraint system validates and optionally updates [rewatch/Cargo.toml:3](), which contains:

```toml
version = "13.0.0-alpha.1"
```

Similar to the OCaml validation, a pattern `/^version = "(?<version>[^"]+)"$/m` extracts the version.

In fix mode, after updating the version, the system automatically runs `cargo check` in the `rewatch/` directory to update the `Cargo.lock` file with the new version metadata. This ensures the Rust ecosystem remains consistent.

Sources: [yarn.config.cjs:72-95](), [rewatch/Cargo.toml:1-36]()

## Version Locations

The version number appears in multiple locations across the codebase:

| File | Format | Purpose |
|------|--------|---------|
| [yarn.config.cjs:17]() | JavaScript constant | Single source of truth |
| [package.json:3]() | JSON string | Main package version |
| [packages/@rescript/runtime/package.json]() | JSON string | Runtime package version |
| [packages/@rescript/linux-x64/package.json:3]() | JSON string | Linux x64 binaries |
| [packages/@rescript/linux-arm64/package.json:3]() | JSON string | Linux ARM64 binaries |
| [packages/@rescript/darwin-x64/package.json:3]() | JSON string | macOS x64 binaries |
| [packages/@rescript/darwin-arm64/package.json:3]() | JSON string | macOS ARM64 binaries |
| [packages/@rescript/win32-x64/package.json:3]() | JSON string | Windows x64 binaries |
| [compiler/common/bs_version.ml:24]() | OCaml string | Compiler version used in generated JS headers |
| [rewatch/Cargo.toml:3]() | TOML string | Rust build system version |
| [rewatch/Cargo.lock:771]() | TOML string | Rust dependency lock file |

```mermaid
flowchart LR
    Source["EXPECTED_VERSION<br/>in yarn.config.cjs"]
    
    subgraph NPM["npm Packages"]
        Main["rescript"]
        Runtime["@rescript/runtime"]
        Linux64["@rescript/linux-x64"]
        LinuxArm["@rescript/linux-arm64"]
        Mac64["@rescript/darwin-x64"]
        MacArm["@rescript/darwin-arm64"]
        Win["@rescript/win32-x64"]
    end
    
    subgraph Source_Code["Source Code"]
        OCaml["bs_version.ml<br/>OCaml"]
        Cargo["Cargo.toml<br/>Rust"]
        Lock["Cargo.lock<br/>Generated"]
    end
    
    Source -->|"workspace.set"| Main
    Source -->|"workspace.set"| Runtime
    Source -->|"workspace.set"| Linux64
    Source -->|"workspace.set"| LinuxArm
    Source -->|"workspace.set"| Mac64
    Source -->|"workspace.set"| MacArm
    Source -->|"workspace.set"| Win
    
    Source -->|"regex replace"| OCaml
    Source -->|"regex replace"| Cargo
    Cargo -->|"cargo check"| Lock
```

**Diagram: Version Propagation Flow**

Sources: [yarn.config.cjs:16-96]()

## Updating Versions

To update the version number across the entire codebase:

### Manual Update Process

1. **Edit the source of truth** in [yarn.config.cjs:17]():
   ```javascript
   const EXPECTED_VERSION = "13.0.0-alpha.2"; // Update this
   ```

2. **Run constraints in fix mode**:
   ```bash
   yarn constraints --fix
   ```

3. **Verify the changes**:
   - All workspace `package.json` files updated
   - [compiler/common/bs_version.ml:24]() updated
   - [rewatch/Cargo.toml:3]() and [rewatch/Cargo.lock]() updated

4. **Commit all changes**:
   ```bash
   git add .
   git commit -m "Bump version to 13.0.0-alpha.2"
   ```

### Validation Process

During development, the constraint system runs automatically with `yarn install` or can be invoked manually:

```bash
# Check constraints without fixing
yarn constraints

# Check and fix all violations
yarn constraints --fix
```

If version mismatches are detected, Yarn will report errors indicating which files need updating.

Sources: [yarn.config.cjs:54-84]()

## Header Generation

The version string from [compiler/common/bs_version.ml]() is used to generate JavaScript file headers. The module exports two values:

```ocaml
let version = "13.0.0-alpha.1"
let header = "// Generated by ReScript, PLEASE EDIT WITH CARE"
```

The `version` value is embedded in compiled JavaScript output and used for compiler version checks. The `header` appears at the top of all generated `.js` files.

Sources: [compiler/common/bs_version.ml:24-25]()

## Package Metadata Consistency

Beyond version numbers, the constraint system enforces consistent metadata across all packages:

### Repository Information

All packages point to the same GitHub repository, ensuring users can find the source code regardless of which package they're using:

```json
{
  "repository": {
    "type": "git",
    "url": "git+https://github.com/rescript-lang/rescript.git"
  }
}
```

### Maintainer List

The constraint system maintains a synchronized list of 11 maintainers across all packages, referenced by their GitHub profiles. This ensures proper credit and contact information is available on npm.

### Platform-Specific Configuration

While version and metadata are synchronized, platform-specific packages maintain unique configuration:

| Package | OS Constraint | CPU Constraint |
|---------|---------------|----------------|
| `@rescript/linux-x64` | `linux` | `x64` |
| `@rescript/linux-arm64` | `linux` | `arm64` |
| `@rescript/darwin-x64` | `darwin` | `x64` |
| `@rescript/darwin-arm64` | `darwin` | `arm64` |
| `@rescript/win32-x64` | `win32` | `x64` |

These constraints ensure npm only installs the appropriate binary package for the user's platform.

Sources: [packages/@rescript/linux-x64/package.json:1-58](), [packages/@rescript/linux-arm64/package.json:1-58](), [packages/@rescript/darwin-arm64/package.json:1-58](), [packages/@rescript/darwin-x64/package.json:1-58](), [packages/@rescript/win32-x64/package.json:1-58]()

## Integration with Release Process

The version management system integrates with the release workflow:

1. **Pre-release**: Version is updated in `yarn.config.cjs` and constraints are fixed
2. **CI Build**: GitHub Actions builds artifacts with the version embedded
3. **Publishing**: npm publishes all packages with synchronized version numbers
4. **Verification**: Users can verify all packages share the same version

This ensures that a user installing `rescript@13.0.0-alpha.1` will always get compatible binaries from `@rescript/linux-x64@13.0.0-alpha.1` and runtime from `@rescript/runtime@13.0.0-alpha.1`.

Sources: [yarn.config.cjs:1-102](), [package.json:1-112]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This document describes ReScript's multi-platform architecture and distribution strategy. ReScript supports multiple operating systems and CPU architectures through a sophisticated package distribution system.

## Overview

ReScript is designed to run on multiple platforms including macOS (Intel and ARM), Linux (x64 and ARM64), and Windows. The compiler toolchain is distributed through a main package with platform-specific binaries delivered via optional dependencies.

```mermaid
graph TB
    subgraph "Main Package"
        A["rescript npm package"]
        A --> B["Platform Detection<br/>optionalDependencies"]
    end
    
    subgraph "Platform-Specific Packages"
        B --> C["@rescript/darwin-arm64<br/>macOS ARM64"]
        B --> D["@rescript/darwin-x64<br/>macOS Intel"]
        B --> E["@rescript/linux-arm64<br/>Linux ARM64"]
        B --> F["@rescript/linux-x64<br/>Linux x64"]
        B --> G["@rescript/win32-x64<br/>Windows x64"]
    end
    
    subgraph "Binary Distribution"
        C --> H["Binaries<br/>bsc.exe, rescript.exe<br/>rescript-tools.exe<br/>ninja.exe, etc."]
        D --> H
        E --> H
        F --> H
        G --> H
    end
```

Sources: [package.json:78-84](), [packages/@rescript/darwin-arm64/package.json](), [packages/@rescript/darwin-x64/package.json](), [packages/@rescript/linux-arm64/package.json](), [packages/@rescript/linux-x64/package.json](), [packages/@rescript/win32-x64/package.json]()

## Platform-Specific Packages

ReScript uses a modern npm distribution approach with platform-specific packages. Instead of bundling all platform binaries in a single package (which would result in large download sizes), ReScript uses npm's `optionalDependencies` feature to automatically download only the binaries needed for the user's platform.

### Supported Platforms

ReScript officially supports the following platforms:

| Package Name | Operating System | Architecture | npm Package |
|--------------|------------------|--------------|-------------|
| darwin-arm64 | macOS | ARM64 (Apple Silicon) | @rescript/darwin-arm64 |
| darwin-x64 | macOS | x86_64 (Intel) | @rescript/darwin-x64 |
| linux-arm64 | Linux | ARM64 | @rescript/linux-arm64 |
| linux-x64 | Linux | x86_64 | @rescript/linux-x64 |
| win32-x64 | Windows | x86_64 | @rescript/win32-x64 |

Sources: [package.json:78-84](), [packages/@rescript/darwin-arm64/package.json:44-49](), [packages/@rescript/darwin-x64/package.json:44-49](), [packages/@rescript/linux-arm64/package.json:44-49](), [packages/@rescript/linux-x64/package.json:44-49](), [packages/@rescript/win32-x64/package.json:44-49]()

### Package Structure

Each platform-specific package follows the same structure:

```mermaid
graph TD
    A["@rescript/{platform}-{arch}"] --> B["bin.js<br/>Entry point"]
    A --> C["bin.d.ts<br/>TypeScript definitions"]
    A --> D["bin/<br/>Directory containing binaries"]
    D --> E["bsc.exe<br/>Core compiler"]
    D --> F["rescript.exe<br/>CLI tool"]
    D --> G["rescript-tools.exe<br/>Developer tools"]
    D --> H["rescript-editor-analysis.exe<br/>Editor integration"]
    D --> I["ninja.exe<br/>Build system"]
    D --> J["rescript-legacy.exe<br/>Legacy build system"]
    D --> K["bsb_helper.exe<br/>Build system helper"]
```

Sources: [packages/@rescript/darwin-arm64/package.json:31-39](), [packages/@rescript/darwin-arm64/package.json:50-54]()

## Installation and Platform Detection

When a user installs the `rescript` npm package, npm automatically detects the user's platform and installs the appropriate platform-specific package as an optional dependency. This approach significantly reduces download size since users only download binaries for their specific platform.

### Platform Detection Flow

```mermaid
sequenceDiagram
    participant User
    participant npm
    participant rescript
    participant PlatformPackage
    
    User->>npm: npm install rescript
    npm->>rescript: Install main package
    npm->>npm: Detect platform/architecture
    alt macOS ARM64
        npm->>PlatformPackage: Install @rescript/darwin-arm64
    else macOS Intel
        npm->>PlatformPackage: Install @rescript/darwin-x64
    else Linux ARM64
        npm->>PlatformPackage: Install @rescript/linux-arm64
    else Linux x64
        npm->>PlatformPackage: Install @rescript/linux-x64
    else Windows x64
        npm->>PlatformPackage: Install @rescript/win32-x64
    end
    PlatformPackage->>User: Platform-specific binaries available
```

Sources: [package.json:78-84]()

## Version Synchronization

All platform-specific packages are versioned in sync with the main `rescript` package. This ensures compatibility between the main package and the platform-specific binaries.

```mermaid
graph TD
    A["yarn.config.cjs<br/>Version enforcement"] --> B["package.json<br/>Main package version"]
    A --> C["compiler/common/bs_version.ml<br/>OCaml compiler version"]
    A --> D["rewatch/Cargo.toml<br/>Rust build system version"]
    A --> E["Platform packages<br/>@rescript/*/package.json"]
    
    B --> F["CI/CD Validation"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Release Process"]
```

Sources: [yarn.config.cjs:16-95](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3]()

## System Requirements

ReScript has the following system requirements:

| Requirement | Minimum Version |
|-------------|----------------|
| Node.js | 20.11.0 or later |
| Operating System | macOS, Linux, or Windows |
| Architecture | x86_64 or ARM64 (platform dependent) |

Sources: [package.json:37-39](), [packages/@rescript/darwin-arm64/package.json:41-43]()

## Building from Source

For information about building ReScript from source for different platforms, see [Development and Building](#6).

## Troubleshooting Platform Issues

If you encounter issues with platform-specific binaries, check the following:

1. Ensure you're using a supported platform and architecture
2. Verify that Node.js meets the minimum version requirement (20.11.0+)
3. Check that the appropriate platform package was installed correctly

If the platform package is missing, you may see an error message indicating that the platform binaries could not be found. This can happen if:

- You're using an unsupported platform
- npm failed to detect your platform correctly
- The platform package failed to download or install

Sources: [CHANGELOG.md:78-80]()

## Platform-Specific Considerations

### macOS

- Both Intel (x64) and Apple Silicon (arm64) are supported
- Native performance on Apple Silicon requires the arm64 package

### Linux

- Both x64 and arm64 architectures are supported
- Requires glibc compatibility

### Windows

- Only x64 architecture is currently supported
- Uses Windows-specific executable extensions

Sources: [packages/@rescript/darwin-arm64/package.json](), [packages/@rescript/darwin-x64/package.json](), [packages/@rescript/linux-arm64/package.json](), [packages/@rescript/linux-x64/package.json](), [packages/@rescript/win32-x64/package.json]()

## Package Distribution Architecture

The platform-specific package approach was introduced to significantly reduce download sizes. Previously, all platform binaries were included in a single package, resulting in unnecessarily large downloads.

```mermaid
graph TB
    subgraph "Before v12"
        A1["rescript npm package"] --> B1["All platform binaries<br/>bundled together"]
        B1 --> C1["Large download size<br/>Unused binaries"]
    end
    
    subgraph "After v12"
        A2["rescript npm package"] --> B2["Platform detection<br/>optionalDependencies"]
        B2 --> C2["Only required binaries<br/>downloaded"]
        C2 --> D["Smaller download size"]
        C2 --> E["Faster installation"]
    end
```

Sources: [CHANGELOG.md:273-274]()

## Conclusion

ReScript's platform support strategy ensures efficient distribution of binaries while supporting multiple operating systems and architectures. The use of platform-specific packages as optional dependencies allows for smaller downloads and faster installation, while maintaining compatibility across all supported platforms.

---

# Page: Platform-Specific Packages

# Platform-Specific Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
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



This document explains ReScript's platform-specific package distribution system, which enables efficient delivery of native binaries for different operating systems and CPU architectures. The system uses npm's optional dependencies mechanism to automatically download only the binaries needed for the user's platform.

## Overview

ReScript's compiler toolchain includes native binaries that need to be compiled specifically for each supported platform. Rather than shipping all binaries to all users (which would result in large package sizes), ReScript uses a sophisticated multi-platform distribution strategy.

```mermaid
graph TB
    subgraph "Main Package"
        A["rescript npm package<br/>Main distribution"]
        A --> B["Platform Detection<br/>optionalDependencies"]
    end
    
    subgraph "Platform-Specific Packages"
        B --> C["@rescript/darwin-arm64<br/>macOS ARM64"]
        B --> D["@rescript/darwin-x64<br/>macOS Intel"]
        B --> E["@rescript/linux-arm64<br/>Linux ARM64"]
        B --> F["@rescript/linux-x64<br/>Linux x64"]
        B --> G["@rescript/win32-x64<br/>Windows x64"]
    end
    
    subgraph "Binary Distribution"
        C --> H["Binaries<br/>bsc.exe, rescript.exe<br/>rescript-tools.exe<br/>ninja.exe, etc."]
        D --> H
        E --> H
        F --> H
        G --> H
    end
```

Sources: [package.json:78-84](), [packages/@rescript/darwin-arm64/package.json](), [packages/@rescript/darwin-x64/package.json](), [packages/@rescript/linux-arm64/package.json](), [packages/@rescript/linux-x64/package.json](), [packages/@rescript/win32-x64/package.json]()

## Platform-Specific Package Structure

Each platform-specific package follows a consistent structure:

```mermaid
graph LR
    subgraph "@rescript/[platform]-[arch]"
        A["package.json"] --> B["OS/CPU Constraints"]
        A --> C["Binary Files"]
        C --> D["bin/bsc.exe"]
        C --> E["bin/rescript.exe"]
        C --> F["bin/rescript-tools.exe"]
        C --> G["bin/rescript-editor-analysis.exe"]
        C --> H["bin/ninja.exe"]
        C --> I["bin/bsb_helper.exe"]
        C --> J["bin/rescript-legacy.exe"]
        A --> K["bin.js<br/>Export Module"]
    end
```

Sources: [packages/@rescript/darwin-arm64/package.json:31-39](), [packages/@rescript/linux-x64/package.json:31-39](), [packages/@rescript/win32-x64/package.json:31-39]()

Each platform-specific package:

1. Declares its supported OS and CPU architecture
2. Contains the compiled binaries for that platform
3. Exports a JavaScript module that provides paths to the binaries

## How Optional Dependencies Work

The main `rescript` package uses npm's `optionalDependencies` field to specify platform-specific packages. When a user installs ReScript, npm will:

1. Detect the user's operating system and CPU architecture
2. Attempt to install only the platform-specific package that matches the user's system
3. Skip other platform packages without generating errors

This approach significantly reduces download size and installation time.

```mermaid
sequenceDiagram
    participant User as "User"
    participant NPM as "npm/yarn/pnpm"
    participant Main as "rescript package"
    participant Platform as "Platform-specific package"
    
    User->>NPM: npm install rescript
    NPM->>Main: Install main package
    NPM->>NPM: Detect platform (OS/CPU)
    
    alt macOS ARM64
        NPM->>Platform: Install @rescript/darwin-arm64
    else macOS Intel
        NPM->>Platform: Install @rescript/darwin-x64
    else Linux ARM64
        NPM->>Platform: Install @rescript/linux-arm64
    else Linux x64
        NPM->>Platform: Install @rescript/linux-x64
    else Windows x64
        NPM->>Platform: Install @rescript/win32-x64
    end
    
    Platform->>Main: Provide binary paths
    Main->>User: Ready to use
```

Sources: [package.json:78-84]()

## Supported Platforms

ReScript currently supports the following platforms:

| Package Name | Operating System | CPU Architecture |
|--------------|------------------|------------------|
| @rescript/darwin-arm64 | macOS | ARM64 (Apple Silicon) |
| @rescript/darwin-x64 | macOS | x64 (Intel) |
| @rescript/linux-arm64 | Linux | ARM64 |
| @rescript/linux-x64 | Linux | x64 |
| @rescript/win32-x64 | Windows | x64 |

Sources: [packages/@rescript/darwin-arm64/package.json:44-49](), [packages/@rescript/darwin-x64/package.json:44-49](), [packages/@rescript/linux-arm64/package.json:44-49](), [packages/@rescript/linux-x64/package.json:44-49](), [packages/@rescript/win32-x64/package.json:44-49]()

## Implementation Details

### Main Package Configuration

The main `rescript` package declares platform-specific packages as optional dependencies:

```
"optionalDependencies": {
  "@rescript/darwin-arm64": "workspace:packages/@rescript/darwin-arm64",
  "@rescript/darwin-x64": "workspace:packages/@rescript/darwin-x64",
  "@rescript/linux-arm64": "workspace:packages/@rescript/linux-arm64",
  "@rescript/linux-x64": "workspace:packages/@rescript/linux-x64",
  "@rescript/win32-x64": "workspace:packages/@rescript/win32-x64"
}
```

Sources: [package.json:78-84]()

### Platform Package Configuration

Each platform package specifies its OS and CPU constraints in its `package.json`:

```
"os": [
  "darwin"  // or "linux" or "win32"
],
"cpu": [
  "arm64"  // or "x64"
]
```

Sources: [packages/@rescript/darwin-arm64/package.json:44-49](), [packages/@rescript/linux-x64/package.json:44-49](), [packages/@rescript/win32-x64/package.json:44-49]()

### Executable Files

Each platform package marks its binaries as executable:

```
"publishConfig": {
  "access": "public",
  "executableFiles": [
    "./bin/bsb_helper.exe",
    "./bin/bsc.exe",
    "./bin/ninja.exe",
    "./bin/rescript-legacy.exe",
    "./bin/rescript-editor-analysis.exe",
    "./bin/rescript-tools.exe",
    "./bin/rescript.exe"
  ]
}
```

Sources: [packages/@rescript/darwin-arm64/package.json:29-40](), [packages/@rescript/linux-x64/package.json:29-40](), [packages/@rescript/win32-x64/package.json:29-40]()

## Version Synchronization

All platform-specific packages must maintain version synchronization with the main ReScript package. This is enforced through the project's build system:

```mermaid
graph TD
    subgraph "Version Sources"
        A["CHANGELOG.md<br/>Release History"] --> B["Version Enforcement<br/>yarn.config.cjs"]
        B --> C["OCaml Version<br/>compiler/common/bs_version.ml"]
        B --> D["Rust Version<br/>rewatch/Cargo.toml"]
        B --> E["Package Versions<br/>package.json"]
        B --> F["Platform Packages<br/>@rescript/*/package.json"]
    end
    
    subgraph "Validation"
        G["yarn constraints"] --> H["Version Validation"]
        H --> I["CI/CD Checks"]
    end
    
    C --> G
    D --> G
    E --> G
    F --> G
```

Sources: [yarn.config.cjs:16-95](), [compiler/common/bs_version.ml:24](), [rewatch/Cargo.toml:3](), [package.json:3](), [packages/@rescript/darwin-arm64/package.json:3]()

The version synchronization is managed through Yarn constraints in `yarn.config.cjs`, which ensures that all packages have the same version number.

## Benefits of Platform-Specific Packages

1. **Reduced Download Size**: Users only download binaries for their specific platform
2. **Faster Installation**: Less data to download and extract
3. **Simplified Maintenance**: Each platform package can be updated independently if needed
4. **Better User Experience**: No need for post-install scripts to detect platform and extract binaries

Sources: [CHANGELOG.md:273-274]()

## Conclusion

ReScript's platform-specific package system provides an efficient way to distribute native binaries to users across different operating systems and CPU architectures. By leveraging npm's optional dependencies mechanism, ReScript ensures that users only download the binaries they need, resulting in faster installations and a better developer experience.

---

# Page: Build Artifacts and Executables

# Build Artifacts and Executables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CREDITS.md](CREDITS.md)
- [Makefile](Makefile)
- [lib_dev/paths.js](lib_dev/paths.js)
- [ninja/configure.py](ninja/configure.py)
- [packages/@rescript/runtime/.gitignore](packages/@rescript/runtime/.gitignore)
- [packages/@rescript/runtime/Stdlib_DataView.res](packages/@rescript/runtime/Stdlib_DataView.res)
- [packages/@rescript/runtime/Stdlib_DataView.resi](packages/@rescript/runtime/Stdlib_DataView.resi)
- [packages/@rescript/runtime/lib/.npmignore](packages/@rescript/runtime/lib/.npmignore)
- [packages/artifacts.json](packages/artifacts.json)
- [rewatch/.gitignore](rewatch/.gitignore)
- [scripts/buildNinjaBinary.js](scripts/buildNinjaBinary.js)
- [scripts/copyExes.js](scripts/copyExes.js)
- [scripts/updateArtifactList.js](scripts/updateArtifactList.js)

</details>



This document describes the build artifacts produced by the ReScript compilation and build process, including executable binaries, runtime libraries, and intermediate compilation artifacts. It covers their organization within the repository and how they are distributed.

For information about platform-specific npm packages that contain these artifacts, see [Platform-Specific Packages](#7.1). For information about the build systems that produce these artifacts, see [Build Systems](#2.2).

## Overview

The ReScript build process produces three main categories of artifacts:

1. **Executable binaries** - The compiler and build tools
2. **Runtime libraries** - JavaScript output and OCaml compiled modules
3. **Distribution artifacts** - Files packaged for npm distribution

These artifacts are generated from multiple build systems (OCaml/dune for the compiler, Rust/cargo for rewatch, Python/C++ for ninja) and organized into platform-specific directories for distribution.

Sources: [Makefile:1-254](), [.github/workflows/ci.yml:1-724]()

## Executable Binaries

### Core Executables

The ReScript toolchain consists of seven primary executable binaries:

| Executable | Purpose | Build System | Source Location |
|------------|---------|--------------|-----------------|
| `bsc.exe` | Core compiler binary | OCaml/dune | `compiler/` |
| `bsb_helper.exe` | Build helper utility | OCaml/dune | `compiler/` |
| `rescript-legacy.exe` | Legacy Ninja-based build CLI | OCaml/dune | `compiler/` |
| `rescript-editor-analysis.exe` | LSP server for editor support | OCaml/dune | `analysis/` |
| `rescript-tools.exe` | Analysis and tooling utilities | OCaml/dune | `tools/` |
| `ninja.exe` | Ninja build tool | Python/C++ | `ninja/` |
| `rescript.exe` | Rewatch build orchestrator | Rust/cargo | `rewatch/` |

Sources: [Makefile:122-124](), [scripts/copyExes.js:36-50]()

### Build Flow

```mermaid
graph TB
    subgraph "Source Code"
        CompilerSrc["compiler/<br/>OCaml source"]
        RewatchSrc["rewatch/src/<br/>Rust source"]
        NinjaSrc["ninja/src/<br/>C++ source"]
    end
    
    subgraph "Build Systems"
        Dune["dune build<br/>(OCaml compiler)"]
        Cargo["cargo build<br/>(Rust compiler)"]
        Python["python3 configure.py<br/>(ninja build)"]
    end
    
    subgraph "Intermediate Locations"
        DuneBin["_build/install/default/bin/<br/>bsc, bsb_helper,<br/>rescript-legacy,<br/>rescript-editor-analysis,<br/>rescript-tools"]
        CargoTarget["rewatch/target/release/<br/>rescript"]
        NinjaBin["ninja/ninja"]
    end
    
    subgraph "Platform Bin Directory"
        PlatformBin["packages/@rescript/<br/>${RESCRIPT_PLATFORM}/bin/<br/>*.exe"]
    end
    
    CompilerSrc --> Dune
    RewatchSrc --> Cargo
    NinjaSrc --> Python
    
    Dune --> DuneBin
    Cargo --> CargoTarget
    Python --> NinjaBin
    
    DuneBin --> PlatformBin
    CargoTarget --> PlatformBin
    NinjaBin --> PlatformBin
```

Sources: [Makefile:119-145](), [scripts/copyExes.js:1-82]()

### Executable Organization

All executables are copied to a platform-specific bin directory using the `copyExes.js` script:

**Platform Directory Path:**
```
packages/@rescript/${RESCRIPT_PLATFORM}/bin/
```

Where `RESCRIPT_PLATFORM` is one of:
- `linux-x64`
- `linux-arm64`
- `darwin-x64`
- `darwin-arm64`
- `win32-x64`

The copy process includes:
1. Copying the binary from its build location
2. Setting executable permissions (Unix/macOS: `0755`)
3. Stripping debug symbols on Unix/macOS platforms (`strip` command)
4. Adding `.exe` extension for Windows compatibility

Sources: [scripts/copyExes.js:52-81](), [Makefile:14-42]()

## Runtime and Library Artifacts

### JavaScript Runtime Output

The ReScript standard library is compiled to JavaScript and distributed in two module formats:

**CommonJS Output** (`lib/js/`):
- Used for Node.js and CommonJS environments
- Files: `Belt_*.js`, `Js_*.js`, `Stdlib_*.js`, `Primitive_*.js`, etc.

**ES6 Module Output** (`lib/es6/`):
- Used for modern JavaScript module systems
- Same module names as CommonJS but with ES6 import/export syntax

Sources: [packages/artifacts.json:26-200](), [packages/@rescript/runtime/lib/.npmignore:1-6]()

### OCaml Compiled Modules

The `lib/ocaml/` directory contains OCaml compiler artifacts used during compilation:

| Extension | Purpose |
|-----------|---------|
| `.cmi` | Compiled interface file (module signature) |
| `.cmj` | ReScript compiled module (JavaScript generation) |
| `.cmt` | Typed abstract syntax tree |
| `.cmti` | Typed interface AST |
| `.res` | ReScript source file |
| `.resi` | ReScript interface file |

These files are required for type checking and compiling user code that depends on the standard library.

Sources: [packages/artifacts.json:375-1178](), [packages/@rescript/runtime/lib/.npmignore:1-6]()

### Artifact Directory Structure

```mermaid
graph TB
    subgraph "packages/@rescript/runtime/"
        Runtime["runtime/"]
        LibRoot["lib/"]
        
        LibRoot --> LibJS["js/<br/>CommonJS runtime"]
        LibRoot --> LibES6["es6/<br/>ES6 module runtime"]
        LibRoot --> LibOcaml["ocaml/<br/>Compiled modules"]
        
        LibJS --> JSFiles["Belt_*.js<br/>Js_*.js<br/>Stdlib_*.js<br/>Primitive_*.js"]
        
        LibES6 --> ES6Files["Belt_*.js<br/>Js_*.js<br/>Stdlib_*.js<br/>Primitive_*.js"]
        
        LibOcaml --> OcamlFiles["*.cmi<br/>*.cmj<br/>*.cmt<br/>*.res"]
    end
    
    subgraph "packages/@rescript/${PLATFORM}/"
        PlatformPkg["Platform Package"]
        
        PlatformPkg --> BinDir["bin/<br/>Executables"]
        
        BinDir --> Exes["bsc.exe<br/>ninja.exe<br/>rescript.exe<br/>rescript-legacy.exe<br/>rescript-editor-analysis.exe<br/>rescript-tools.exe<br/>bsb_helper.exe"]
    end
```

Sources: [packages/artifacts.json:1-1178](), [Makefile:40-44]()

## Build Process Artifacts

### Intermediate Build Directories

The build process creates several intermediate directories that are excluded from version control:

| Directory | Purpose | Build System |
|-----------|---------|--------------|
| `_build/` | OCaml/dune build artifacts | dune |
| `_build_playground/` | Playground compiler build | dune (browser profile) |
| `rewatch/target/` | Rust compilation artifacts | cargo |
| `ninja/build/` | Ninja build intermediates | Python configure script |
| `.ninja_log` | Ninja build log | ninja |
| `.bsdeps`, `.bsbuild` | Legacy build state files | Legacy build system |

Sources: [.gitignore:2-90](), [Makefile:202-216]()

### Build Stamps

The Makefile uses stamp files to track build state and avoid unnecessary rebuilds:

```
YARN_INSTALL_STAMP := .yarn/install-state.gz
COMPILER_BUILD_STAMP := _build/log
RUNTIME_BUILD_STAMP := packages/@rescript/runtime/.buildstamp
```

- `YARN_INSTALL_STAMP`: Created by yarn when dependencies are installed
- `COMPILER_BUILD_STAMP`: Updated by dune on every compiler build
- `RUNTIME_BUILD_STAMP`: Touched after runtime library compilation

Sources: [Makefile:46-58]()

### CI Build Artifacts

The CI pipeline produces artifacts that are uploaded to GitHub Actions:

**Binaries Artifacts:**
```yaml
name: binaries-${node-target}
path: packages/@rescript/${node-target}/bin
```

**Library Artifacts:**
```yaml
name: lib-ocaml
path: packages/@rescript/runtime/lib/ocaml
```

**API Documentation Artifacts:**
```yaml
name: api
path: scripts/res/apiDocs/
```

Sources: [.github/workflows/ci.yml:442-469]()

## Distribution Artifacts

### NPM Package Contents

The `artifacts.json` file defines exactly which files are included in each npm package:

**Main `rescript` Package:**
- CLI scripts: `cli/bsc.js`, `cli/rescript.js`, `cli/rescript-legacy.js`, `cli/rescript-tools.js`
- Documentation: `CHANGELOG.md`, `LICENSE`, `README.md`, `CREDITS.md`
- Build schema: `docs/docson/build-schema.json`
- Ninja license: `ninja/COPYING`

**Runtime `@rescript/runtime` Package:**
- JavaScript modules: `lib/js/`, `lib/es6/`
- OCaml compiled modules: `lib/ocaml/`
- Package configuration: `lib/es6/package.json`, `lib/js/package.json`

The artifact list is maintained by running `make artifacts`, which executes the `updateArtifactList.js` script. This ensures no files are inadvertently added to or removed from the npm packages.

Sources: [packages/artifacts.json:1-1178](), [scripts/updateArtifactList.js:1-66](), [Makefile:159-162]()

### Artifact Verification

During CI builds, the artifact list is verified to ensure consistency:

```bash
node ./scripts/updateArtifactList.js
git diff --exit-code packages/artifacts.json
```

This check fails if the actual package contents don't match the expected artifact list, preventing accidental changes to the distributed packages.

Sources: [.github/workflows/ci.yml:494-497]()

### Ignored Artifacts

Certain build artifacts are explicitly excluded from version control and distribution:

**Binary Files (`.gitignore`):**
- `*.exe` - All executables
- `*.o`, `*.obj` - Object files
- `*.a`, `*.cmxa` - Static libraries
- `*.so` - Shared libraries

**Runtime Ignored Files (`.npmignore` in lib/):**
- `bs/` - Legacy build directory
- `*.ast`, `*.iast` - AST dump files
- `rescript.lock` - Lock file
- `.compiler.log` - Compiler log

Sources: [.gitignore:1-106](), [packages/@rescript/runtime/lib/.npmignore:1-6]()

## Build System Integration

### Makefile Targets

The Makefile provides targets for building specific artifact categories:

```makefile
build: compiler rewatch ninja      # Build all executables
compiler: $(COMPILER_EXES)         # Build OCaml compiler executables
rewatch: $(RESCRIPT_EXE)          # Build Rust rewatch binary
ninja: $(NINJA_EXE)               # Build ninja binary
lib: $(RUNTIME_BUILD_STAMP)       # Build runtime libraries
artifacts: lib                     # Update artifact list
```

Sources: [Makefile:60-162]()

### Copy Mechanism

The `copyExes.js` script implements the copy mechanism with platform-specific handling:

```javascript
function copyExe(dir, exe, renamed) {
  const ext = process.platform === "win32" ? ".exe" : "";
  const src = path.join(dir, exe + ext);
  const dest = path.join(binDir, `${renamed ?? exe}.exe`);
  
  // Copy, set permissions, strip symbols on Unix/macOS
}
```

The script supports:
- `--all`: Copy all executables
- `--compiler`: Copy only compiler executables
- `--ninja`: Copy only ninja
- `--rewatch`: Copy only rewatch binary

Sources: [scripts/copyExes.js:14-81]()

### Platform Detection

Platform detection determines the target directory for artifacts:

```makefile
ifeq ($(OS),Windows_NT)
    RESCRIPT_PLATFORM := win32-x64
else ifeq ($(UNAME_S),Darwin)
    ifeq ($(UNAME_M),arm64)
        RESCRIPT_PLATFORM := darwin-arm64
    else
        RESCRIPT_PLATFORM := darwin-x64
    endif
else ifeq ($(UNAME_S),Linux)
    ifeq ($(UNAME_M),aarch64)
        RESCRIPT_PLATFORM := linux-arm64
    else
        RESCRIPT_PLATFORM := linux-x64
    endif
endif
```

Sources: [Makefile:3-32]()