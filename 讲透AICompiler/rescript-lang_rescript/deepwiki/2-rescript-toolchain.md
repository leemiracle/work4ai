<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 2 ReScript Toolchain · fetched 2026-11-17 -->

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

