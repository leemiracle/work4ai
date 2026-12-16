<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 4 Build System · fetched 2026-11-17 -->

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

