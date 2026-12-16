<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 5 Wasmer CLI · fetched 2026-11-16 -->

# Wasmer CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/src/backend.rs](lib/cli/src/backend.rs)
- [lib/cli/src/c_gen/mod.rs](lib/cli/src/c_gen/mod.rs)
- [lib/cli/src/c_gen/staticlib_header.rs](lib/cli/src/c_gen/staticlib_header.rs)
- [lib/cli/src/commands/create_exe.rs](lib/cli/src/commands/create_exe.rs)
- [lib/cli/src/commands/create_obj.rs](lib/cli/src/commands/create_obj.rs)
- [lib/cli/src/commands/gen_c_header.rs](lib/cli/src/commands/gen_c_header.rs)
- [lib/cli/src/commands/run/mod.rs](lib/cli/src/commands/run/mod.rs)
- [lib/cli/src/commands/run/wasi.rs](lib/cli/src/commands/run/wasi.rs)
- [lib/cli/src/commands/wasmer_create_exe_main.c](lib/cli/src/commands/wasmer_create_exe_main.c)
- [lib/wasix/src/bin_factory/exec.rs](lib/wasix/src/bin_factory/exec.rs)
- [lib/wasix/src/journal/effector/thread_state.rs](lib/wasix/src/journal/effector/thread_state.rs)
- [lib/wasix/src/lib.rs](lib/wasix/src/lib.rs)
- [lib/wasix/src/os/task/process.rs](lib/wasix/src/os/task/process.rs)
- [lib/wasix/src/os/task/thread.rs](lib/wasix/src/os/task/thread.rs)
- [lib/wasix/src/rewind.rs](lib/wasix/src/rewind.rs)
- [lib/wasix/src/runners/wasi.rs](lib/wasix/src/runners/wasi.rs)
- [lib/wasix/src/runners/wasi_common.rs](lib/wasix/src/runners/wasi_common.rs)
- [lib/wasix/src/runners/wcgi/runner.rs](lib/wasix/src/runners/wcgi/runner.rs)
- [lib/wasix/src/runtime/task_manager/mod.rs](lib/wasix/src/runtime/task_manager/mod.rs)
- [lib/wasix/src/runtime/task_manager/tokio.rs](lib/wasix/src/runtime/task_manager/tokio.rs)
- [lib/wasix/src/state/builder.rs](lib/wasix/src/state/builder.rs)
- [lib/wasix/src/state/env.rs](lib/wasix/src/state/env.rs)
- [lib/wasix/src/state/func_env.rs](lib/wasix/src/state/func_env.rs)
- [lib/wasix/src/syscalls/mod.rs](lib/wasix/src/syscalls/mod.rs)
- [lib/wasix/src/syscalls/wasi/proc_exit.rs](lib/wasix/src/syscalls/wasi/proc_exit.rs)
- [lib/wasix/src/syscalls/wasi/thread_spawn.rs](lib/wasix/src/syscalls/wasi/thread_spawn.rs)
- [lib/wasix/src/syscalls/wasix/mod.rs](lib/wasix/src/syscalls/wasix/mod.rs)
- [lib/wasix/src/syscalls/wasix/proc_exec3.rs](lib/wasix/src/syscalls/wasix/proc_exec3.rs)
- [lib/wasix/src/syscalls/wasix/proc_exit2.rs](lib/wasix/src/syscalls/wasix/proc_exit2.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork.rs](lib/wasix/src/syscalls/wasix/proc_fork.rs)
- [lib/wasix/src/syscalls/wasix/proc_fork_env.rs](lib/wasix/src/syscalls/wasix/proc_fork_env.rs)
- [lib/wasix/src/syscalls/wasix/thread_spawn.rs](lib/wasix/src/syscalls/wasix/thread_spawn.rs)
- [tests/integration/cli/src/lib.rs](tests/integration/cli/src/lib.rs)
- [tests/integration/cli/src/link_code.rs](tests/integration/cli/src/link_code.rs)
- [tests/integration/cli/src/util.rs](tests/integration/cli/src/util.rs)
- [tests/integration/cli/tests/create_exe.rs](tests/integration/cli/tests/create_exe.rs)
- [tests/integration/cli/tests/gen_c_header.rs](tests/integration/cli/tests/gen_c_header.rs)
- [tests/integration/cli/tests/run.rs](tests/integration/cli/tests/run.rs)

</details>



The Wasmer CLI is the command-line interface for the Wasmer WebAssembly runtime. It allows users to execute, compile, and manage WebAssembly modules through a variety of commands and options. This document describes the functionality, architecture, and usage patterns of the Wasmer CLI tool.

For information about the Wasmer Core Architecture, see [Core Architecture](#2).

## Overview

The Wasmer CLI is implemented in [lib/cli/src/]() and provides commands for working with WebAssembly modules. The main command implementations are located in [lib/cli/src/commands/]():

- **Run WebAssembly modules** - The `Run` struct ([lib/cli/src/commands/run/mod.rs:84-110]()) executes Wasm modules with WASI/WASIX support
- **Compile Wasm to native code** - `CreateExe` ([lib/cli/src/commands/create_exe.rs:36-101]()) and `CreateObj` ([lib/cli/src/commands/create_obj.rs:15-59]()) generate native executables or object files
- **Package management** - Commands for publishing and managing packages in the Wasmer Registry
- **App deployment** - Commands for deploying to Wasmer Edge cloud platform

Each command is implemented as a struct with a `Parser` derive for CLI argument parsing and an `execute` method that implements the command logic.
</old_str>

<old_str>
### Execution Flow

The execution flow is implemented in the `Run::execute_inner()` method:

**Input Parsing and Resolution**

The CLI uses `CliPackageSource::infer()` ([lib/cli/src/commands/run/package_source.rs]()) to parse the input, which can be:
- `CliPackageSource::File(PathBuf)` - Local files (.wasm, .wat, .webc, or directories)
- `CliPackageSource::Package(PackageSource)` - Registry packages (e.g., `python/python@3.13.5`)

The `resolve_target()` method ([lib/cli/src/commands/run/mod.rs:242]()) returns an `ExecutableTarget`:
- `ExecutableTarget::WebAssembly { module, module_hash, path }` - Compiled WASM module
- `ExecutableTarget::Package(BinaryPackage)` - WEBC package with metadata

**Runner Selection**

The `execute_webc()` method ([lib/cli/src/commands/run/mod.rs:355-384]()) selects a runner by checking `can_run_command()`:

1. `DcgiRunner::can_run_command()` - For distributed CGI applications
2. `DProxyRunner::can_run_command()` - For proxy applications  
3. `WcgiRunner::can_run_command()` - For WCGI web servers
4. `WasiRunner::can_run_command()` - For standard WASI modules

**Environment Configuration**

The `Wasi::prepare_runtime()` method ([lib/cli/src/commands/run/wasi.rs:554-637]()) creates a `PluggableRuntime` with:
- `TokioTaskManager` for async task management
- `LocalNetworking` or `AskingNetworking` for network access
- `BuiltinPackageLoader` for loading dependencies
- `MultiSource` for package resolution
- `FileSystemCache` for compiled module caching

**Execution**

For WASI modules, `WasiRunner::run()` ([lib/wasix/src/runners/wasi.rs:457-516]()) calls `spawn_exec()` ([lib/wasix/src/bin_factory/exec.rs:27-44]()):
1. `spawn_union_fs()` mounts package filesystems
2. `runtime.resolve_module()` compiles the module
3. `spawn_exec_module()` creates a `TaskWasm` and executes via `run_exec()` ([lib/wasix/src/bin_factory/exec.rs:179-232]())

Sources:
- [lib/cli/src/commands/run/mod.rs:119-337]()
- [lib/cli/src/commands/run/mod.rs:355-384]()
- [lib/cli/src/commands/run/wasi.rs:554-637]()
- [lib/wasix/src/runners/wasi.rs:457-516]()
- [lib/wasix/src/bin_factory/exec.rs:27-156]()
</old_str>
<new_str>
## CLI Architecture

Command Structure and Code Organization

```mermaid
graph TD
    subgraph "lib/cli/src/commands/"
        RunStruct["Run struct<br/>(run/mod.rs)"]
        CreateExeStruct["CreateExe struct<br/>(create_exe.rs)"]
        CreateObjStruct["CreateObj struct<br/>(create_obj.rs)"]
        WasiOptions["Wasi struct<br/>(run/wasi.rs)"]
    end
    
    subgraph "lib/wasix/src/runners/"
        WasiRunnerImpl["WasiRunner<br/>(wasi.rs)"]
        WcgiRunnerImpl["WcgiRunner<br/>(wcgi/runner.rs)"]
        DcgiRunnerImpl["DcgiRunner<br/>(dcgi.rs)"]
        DProxyRunnerImpl["DProxyRunner<br/>(dproxy.rs)"]
    end
    
    subgraph "Execution Flow"
        ExecuteWasm["execute_wasm()"]
        ExecuteWebc["execute_webc()"]
        RunWasi["run_wasi()"]
        RunWcgi["run_wcgi()"]
        RunDcgi["run_dcgi()"]
    end
    
    subgraph "Backend Selection"
        RuntimeOptions["RuntimeOptions<br/>(backend.rs)"]
        GetEngine["get_engine()"]
        CompilerBackends["Cranelift/LLVM/<br/>Singlepass"]
    end
    
    RunStruct --> WasiOptions
    RunStruct --> ExecuteWasm
    RunStruct --> ExecuteWebc
    
    ExecuteWebc --> RunWasi
    ExecuteWebc --> RunWcgi
    ExecuteWebc --> RunDcgi
    
    RunWasi --> WasiRunnerImpl
    RunWcgi --> WcgiRunnerImpl
    RunDcgi --> DcgiRunnerImpl
    
    CreateExeStruct --> RuntimeOptions
    CreateObjStruct --> RuntimeOptions
    RuntimeOptions --> GetEngine
    GetEngine --> CompilerBackends
    
    WasiOptions --> PrepareRuntime["prepare_runtime()"]
    PrepareRuntime --> PluggableRuntime["PluggableRuntime"]
```

Sources:
- [lib/cli/src/commands/run/mod.rs:84-110]()
- [lib/cli/src/commands/create_exe.rs:36-101]()
- [lib/cli/src/commands/run/wasi.rs:62-250]()
- [lib/wasix/src/runners/wasi.rs:23-29]()
- [lib/cli/src/backend.rs:91-102]()

## CLI Architecture

```mermaid
graph TD
    subgraph "CLI Commands"
        Run["run - Execute WebAssembly modules"]
        CreateExe["create-exe - Create native executables"]
        CreateObj["create-obj - Create object files"]
        Compile["compile - Compile Wasm modules"]
        Package["package - Manage packages"]
        App["app - Manage applications"]
        Validate["validate - Validate Wasm modules"]
        Inspect["inspect - Inspect Wasm modules"]
    end
    
    subgraph "Runtime Layer"
        WasiRunner["WASI Runner"]
        WcgiRunner["WCGI Runner"]
        DcgiRunner["DCGI Runner"]
        CompilerBackends["Compiler Backends"]
    end
    
    subgraph "System Integration"
        VirtualFS["Virtual File System"]
        VirtualNetwork["Virtual Network"]
        PackageResolver["Package Resolver"]
        Registry["Wasmer Registry"]
        Edge["Wasmer Edge"]
    end
    
    Run --> WasiRunner & WcgiRunner & DcgiRunner
    CreateExe --> CompilerBackends
    CreateObj --> CompilerBackends
    Compile --> CompilerBackends
    
    WasiRunner & WcgiRunner & DcgiRunner --> VirtualFS
    WasiRunner & WcgiRunner & DcgiRunner --> VirtualNetwork
    
    Run & Package --> PackageResolver
    PackageResolver --> Registry
    App --> Edge
    
    classDef command fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef runtime fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef integration fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Run,CreateExe,CreateObj,Compile,Package,App,Validate,Inspect command;
    class WasiRunner,WcgiRunner,DcgiRunner,CompilerBackends runtime;
    class VirtualFS,VirtualNetwork,PackageResolver,Registry,Edge integration;
```

Sources:
- [lib/cli/src/commands/run/mod.rs:68-98]()
- [lib/cli/src/commands/create_exe.rs:36-107]()
- [lib/cli/src/commands/create_obj.rs:13-58]()
- [lib/cli/src/commands/run/wasi.rs:60-221]()

## Running WebAssembly Modules

The `wasmer run` command is the primary way to execute WebAssembly modules. It supports multiple input sources, including local files, URLs, and packages from the Wasmer Registry.

```mermaid
flowchart TD
    Input["Input Source"] --> InputParser["Input Parser"]
    
    InputParser --> Local["Local Wasm File"]
    InputParser --> URL["URL to Wasm File"]
    InputParser --> Registry["Registry Package"]
    InputParser --> WebCPackage["WEBC Container"]
    
    Local & URL & Registry & WebCPackage --> Runner["Runner Selection"]
    
    Runner --> WasiRunner["WASI Runner"]
    Runner --> WcgiRunner["WCGI Runner\n(Web Server)"]
    Runner --> DcgiRunner["DCGI Runner"]
    Runner --> BasicRunner["Basic Runner\n(No imports)"]
    
    WasiRunner & WcgiRunner & DcgiRunner & BasicRunner --> ModuleExecution["Module Execution"]
    
    ModuleExecution --> StdoutOutput["Output Stream"]
```

Sources:
- [lib/cli/src/commands/run/mod.rs:201-314]()
- [lib/cli/src/commands/run/wasi.rs:222-436]()
- [lib/wasix/src/runners/wasi.rs:31-81]()
- [tests/integration/cli/tests/run.rs:50-180]()

### Run Command Options

The Wasmer CLI run command offers extensive options for configuring the execution environment:

| Option Group | Example Options | Description |
|--------------|-----------------|-------------|
| **File System** | `--dir`, `--mapdir` | Pre-open directories, map host directories to guest paths |
| **Environment** | `--env`, `--forward-host-env` | Set environment variables, forward host env vars |
| **Networking** | `--net`, `--http-client` | Enable networking with rules, allow HTTP requests |
| **Dependencies** | `--use`, `--include-webc` | Include other packages/containers as dependencies |
| **Entry Points** | `--entrypoint`, `--invoke` | Select entrypoint module and function to invoke |
| **Journaling** | `--journal`, `--snapshot-on` | Specify journal files for state capturing/restoring |

Sources:
- [lib/cli/src/commands/run/wasi.rs:60-221]()
- [lib/cli/src/commands/run/mod.rs:69-98]()
- [tests/integration/cli/tests/run.rs:50-180]()

## Creating Native Executables

The `wasmer create-exe` command compiles WebAssembly modules into standalone native executables. The compilation pipeline is implemented in `CreateExe::run()` ([lib/cli/src/commands/create_exe.rs:199-311]()).

Compilation Pipeline and Code Flow

```mermaid
flowchart TD
    Input["Input Path"] --> CheckInput["Check if pirita<br/>or WASM"]
    
    CheckInput -->|"WEBC"| CompilePirita["compile_pirita_into_directory()<br/>(create_exe.rs:362)"]
    CheckInput -->|"WASM"| CompileWasm["prepare_directory_from_single_wasm_file()<br/>(create_exe.rs:951)"]
    
    CompilePirita --> CompileAtoms["compile_atoms()<br/>(create_exe.rs:807)"]
    CompileWasm --> CompileAtoms
    
    CompileAtoms --> ArtifactGenerate["Artifact::generate_object()<br/>(wasmer_compiler)"]
    
    ArtifactGenerate --> ObjectFiles["Object files (.o)"]
    
    ObjectFiles --> CreateHeaders["create_header_files_in_dir()<br/>(create_exe.rs:1055)"]
    CreateHeaders --> HeaderFiles["static_defs_*.h headers"]
    
    HeaderFiles --> CompileC["run_c_compile()<br/>(create_exe.rs:860)"]
    CompileC --> MainObj["wasmer_main.o"]
    
    MainObj --> LinkExe["link_exe_from_dir()<br/>(create_exe.rs:286)"]
    
    LinkExe -->|"Cross-compile"| ZigLinker["Zig CC linker"]
    LinkExe -->|"Native"| SystemLinker["System linker (cc)"]
    
    ZigLinker --> NativeExe["Native Executable"]
    SystemLinker --> NativeExe
    
    subgraph "Runtime Linking"
        LibWasmer["libwasmer.a or wasmer.lib"]
        LinkExe --> LibWasmer
    end
```

**Compilation Steps**

1. **Input Processing**: `CreateExe::run()` determines if input is a WEBC container or single WASM file
2. **Directory Setup**: Creates temporary directory with `atoms/`, `include/`, and `volumes/` subdirectories
3. **Atom Compilation**: `compile_atoms()` calls `Artifact::generate_object()` for each WASM module
4. **Header Generation**: `create_header_files_in_dir()` creates C headers with symbol definitions using `ModuleMetadataSymbolRegistry`
5. **C Compilation**: `run_c_compile()` compiles `wasmer_create_exe_main.c` ([lib/cli/src/commands/wasmer_create_exe_main.c]()) with the generated headers
6. **Linking**: `link_exe_from_dir()` links object files with `libwasmer` using either Zig CC (cross-compile) or system linker

**Cross-Compilation Support**

The `CrossCompileSetup` struct ([lib/cli/src/commands/create_exe.rs:155-159]()) manages cross-compilation:
- `zig_binary_path`: Path to Zig compiler (used as linker)
- `library`: Path to target platform's `libwasmer.a`
- `target`: Target triple (e.g., `x86_64-linux-gnu`)

The `get_cross_compile_setup()` function downloads the appropriate Wasmer release tarball for the target platform if not provided via `--tarball` or `--library-path`.

Sources:
- [lib/cli/src/commands/create_exe.rs:199-311]()
- [lib/cli/src/commands/create_exe.rs:362-485]()
- [lib/cli/src/commands/create_exe.rs:807-857]()
- [lib/cli/src/commands/create_exe.rs:860-918]()
- [lib/cli/src/commands/create_exe.rs:1055-1117]()

### Create-Exe Options

The `CreateExe` struct ([lib/cli/src/commands/create_exe.rs:36-101]()) defines these options:

| Field | CLI Option | Description |
|-------|------------|-------------|
| `output` | `-o, --output` | Path where the native executable will be saved |
| `target_triple` | `--target` | `Triple` for cross-compilation (e.g., `x86_64-linux-gnu`) |
| `precompiled_atom` | `--precompiled-atom` | Vector of `ATOM:PREFIX:PATH` strings for function name prefixes |
| `use_wasmer_release` | `--use-wasmer-release` | `UrlOrVersion` for linking (defaults to latest GitHub release) |
| `debug_dir` | `--debug-dir` | Optional `PathBuf` for debugging the compilation process |
| `libraries` | `-l, --libraries` | Additional libraries to link against (e.g., `pthread`, `dl`) |
| `cross_compile` | `CrossCompile` | Cross-compilation options (library path, tarball, Zig path) |
| `compiler` | `RuntimeOptions` | Compiler backend selection (Cranelift, LLVM, Singlepass) |

**Prefix Map System**

The `PrefixMapCompilation` struct ([lib/cli/src/commands/create_exe.rs:587-747]()) manages symbol prefixes:
- `input_hashes`: SHA256 hashes of input files (default prefix)
- `manual_prefixes`: User-specified prefixes via `--precompiled-atom`
- `compilation_objects`: Cached pre-compiled object files

The prefix is used by `ModuleMetadataSymbolRegistry` to namespace symbols and avoid conflicts when linking multiple modules.

Sources:
- [lib/cli/src/commands/create_exe.rs:36-101]()
- [lib/cli/src/commands/create_exe.rs:134-152]()
- [lib/cli/src/commands/create_exe.rs:587-747]()

### Object File Generation

The `compile_atoms()` function ([lib/cli/src/commands/create_exe.rs:807-857]()) generates object files:

```rust
// For each atom (WASM module):
let engine = compiler.get_sys_compiler_engine_for_target(target)?;
let (module_info, obj, _, _) = Artifact::generate_object(
    compiler,
    data,
    Some(prefix.as_str()), // Symbol prefix
    target,
    tunables,
    features,
)?;
```

The `Artifact::generate_object()` method from `wasmer_compiler` produces:
- `module_info`: Module metadata (imports, exports, signatures)
- `obj`: Object file with compiled machine code
- Metadata symbols for runtime linking

**Symbol Registry**

The `ModuleMetadataSymbolRegistry` ([lib/cli/src/commands/create_exe.rs:1076-1078]()) generates symbols:
- `symbol_to_name(Symbol::Metadata)` - Module metadata symbol
- These symbols are referenced in generated C headers for linking

**Volume Handling**

For WEBC containers, `volume_file_block()` ([lib/cli/src/commands/create_exe.rs:494-518]()) serializes volumes to WEBC v1 format and `write_volume_obj()` ([lib/cli/src/commands/create_exe.rs:920-947]()) embeds them in object files using `emit_serialized()`.

Sources:
- [lib/cli/src/commands/create_exe.rs:807-857]()
- [lib/cli/src/commands/create_exe.rs:494-518]()
- [lib/cli/src/commands/create_exe.rs:920-947]()
- [lib/cli/src/commands/create_exe.rs:1055-1117]()

### Running Registry Packages

Package resolution uses the `MultiSource` pattern implemented in `Wasi::prepare_source()` ([lib/cli/src/commands/run/wasi.rs:689-712]()):

**Source Resolution Chain**

```rust
let mut source = MultiSource::default();

// 1. In-memory sources for --include-webc files
for path in &self.include_webcs {
    source.add_source(InMemorySource::from_webc(...));
}

// 2. File system source for local packages
source.add_source(FileSystemSource::new(...));

// 3. Web source for URLs
source.add_source(WebSource::new(...));

// 4. Registry backend (WAPM GraphQL API)
source.add_source(BackendSource::new(...));
```

**Package Loading**

The `load_injected_packages()` method ([lib/cli/src/commands/run/mod.rs:387-411]()) processes `--use` dependencies:

```rust
let pkg = runtime
    .task_manager()
    .spawn_and_block_on(async move {
        BinaryPackage::from_registry(&specifier, inner_runtime.as_ref()).await
    })?;
```

`BinaryPackage::from_registry()` queries the registry and returns a package with:
- `package_id: PackageId` - Package identifier
- `commands: Vec<BinaryPackageCommand>` - Available commands
- `webc: Container` - WEBC container with atoms and volumes
- `version: Version` - Package version

**Entrypoint Selection**

The `execute_webc()` method ([lib/cli/src/commands/run/mod.rs:360-363]()) selects the entrypoint:
- If `--entrypoint` is specified, use that command
- Otherwise, call `pkg.infer_entrypoint()` which selects the command marked as entrypoint in the manifest

**Filesystem Union**

The `spawn_union_fs()` function ([lib/wasix/src/bin_factory/exec.rs:106-121]()) merges package filesystems:
```rust
env.state.fs.conditional_union(binary).await
```

This makes package volumes available at their mount points (e.g., `/lib`, `/usr`, `/bin`).

Sources:
- [lib/cli/src/commands/run/wasi.rs:689-712]()
- [lib/cli/src/commands/run/mod.rs:387-411]()
- [lib/cli/src/commands/run/mod.rs:355-384]()
- [lib/wasix/src/bin_factory/exec.rs:106-121]()

## Package Management and Registry Integration

Wasmer CLI includes comprehensive package management capabilities, allowing users to run, publish, and deploy packages from the Wasmer Registry.

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        Run["wasmer run package_name"]
        Publish["wasmer package publish"]
        Deploy["wasmer app deploy"]
    end
    
    Run --> PackageResolver["Package Resolver"]
    
    PackageResolver --> WapmSource["WAPM Registry Source"]
    PackageResolver --> FileSource["File System Source"]
    PackageResolver --> WebSource["Web URL Source"]
    
    WapmSource & FileSource & WebSource --> Cache["Module Cache"]
    
    Publish --> PublishFlow["Package Publisher"]
    PublishFlow --> Registry["Wasmer Registry"]
    
    Deploy --> DeployFlow["App Deployer"]
    DeployFlow --> WasmerEdge["Wasmer Edge Platform"]
    
    Registry --> PackageResolver
```

Sources:
- [lib/cli/src/commands/run/mod.rs:232-261]()
- [lib/cli/src/commands/app/deploy.rs:52-152]()
- [lib/wasix/src/runners/wasi.rs:524-562]()

### Package Caching

The caching system is configured in `Wasi::prepare_runtime()` ([lib/cli/src/commands/run/wasi.rs:625-630]()):

**Module Cache**

```rust
let cache_dir = env.cache_dir().join("compiled");
let module_cache = wasmer_wasix::runtime::module_cache::in_memory()
    .with_fallback(FileSystemCache::new(cache_dir, tokio_task_manager));
rt.set_module_cache(module_cache);
```

The `FileSystemCache` ([lib/wasix/src/runtime/module_cache/filesystem.rs]()) stores compiled modules keyed by:
- Module hash (`ModuleHash`)
- Compiler ID (`deterministic_id()`)
- Target triple

**Package Loader Cache**

The `BuiltinPackageLoader` ([lib/cli/src/commands/run/wasi.rs:673-686]()) caches downloaded packages:

```rust
let loader = BuiltinPackageLoader::new()
    .with_cache_dir(checkout_dir)  // ~/.wasmer/checkouts/
    .with_shared_http_client(client)
    .with_tokens(tokens);
```

Package files are cached at `~/.wasmer/checkouts/<package-hash>/`.

**Source-Level Caching**

The `WebSource` uses a timeout-based cache ([lib/cli/src/commands/run/wasi.rs:59]()) for registry metadata:

```rust
const WAPM_SOURCE_CACHE_TIMEOUT: Duration = Duration::from_secs(10 * 60);
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:625-637]()
- [lib/cli/src/commands/run/wasi.rs:673-686]()
- [tests/integration/cli/tests/run.rs:345-381]()
- [tests/integration/cli/tests/run.rs:425-462]()

### WASI Configuration

The `Wasi` struct ([lib/cli/src/commands/run/wasi.rs:62-250]()) provides configuration options parsed via Clap:

**Environment Setup**

The `prepare()` method ([lib/cli/src/commands/run/wasi.rs:307-410]()) creates a `WasiEnvBuilder`:

```rust
let mut builder = WasiEnv::builder(program_name)
    .runtime(Arc::clone(&rt))
    .args(args)
    .envs(self.env_vars.clone())
    .uses(uses)  // --use packages
    .map_commands(map_commands);  // --map-command
```

**Filesystem Configuration**

The `build_mapped_directories()` method ([lib/cli/src/commands/run/wasi.rs:451-507]()) processes volume mappings:

```rust
for MappedDirectory { host, guest } in &self.all_volumes() {
    let resolved_host = host.canonicalize()?;
    
    if guest == "." {
        // Special handling for current directory
        builder = builder.map_dir(".", MAPPED_CURRENT_DIR_DEFAULT_PATH)?;
    } else {
        root_fs.mount(guest.into(), &fs_backing, host)?;
    }
}
```

Volume syntax:
- `--volume=/host/path:/guest/path` - Mount host directory to guest path
- `--volume=.` - Mount current directory to `/home` (WASIX) or `/` (WASI)
- `--dir=/path` - Legacy option, pre-opens directory

**Capabilities**

The `capabilities()` method ([lib/cli/src/commands/run/wasi.rs:538-552]()) configures security:

```rust
let mut caps = Capabilities::default();

if self.http_client {
    caps.http_client = HttpClientCapabilityV1::new_allow_all();
}

if let Some(enable_async_threads) = self.enable_async_threads {
    caps.threading.enable_asynchronous_threading = enable_async_threads;
}

caps.threading.enable_exponential_cpu_backoff = 
    self.enable_cpu_backoff.map(Duration::from_millis);
```

Sources:
- [lib/cli/src/commands/run/wasi.rs:62-250]()
- [lib/cli/src/commands/run/wasi.rs:307-410]()
- [lib/cli/src/commands/run/wasi.rs:451-507]()
- [lib/cli/src/commands/run/wasi.rs:538-552]()

## App Deployment and Edge Integration

The Wasmer CLI provides commands for deploying applications to Wasmer Edge, a cloud platform for WebAssembly applications.

```mermaid
flowchart TD
    AppConfig["App Configuration\n(app.yaml)"] --> DeployCmd["wasmer app deploy"]
    
    DeployCmd --> Registry["Wasmer Registry"]
    DeployCmd --> EdgePlatform["Wasmer Edge Platform"]
    
    PackageConfig["Package Manifest\n(wasmer.toml)"] --> PublishCmd["wasmer package publish"]
    PublishCmd --> Registry
    
    Registry --> EdgePlatform
    
    EdgePlatform --> Deployment["Deployed Application"]
    Deployment --> EdgeUrl["Public URL"]
```

Sources:
- [lib/cli/src/commands/app/deploy.rs:52-152]()
- [lib/cli/src/commands/app/create.rs:53-154]()
- [lib/backend-api/src/query.rs:32-167]()

### Deployment Process

The app deployment process involves:

1. **Configuration**: Define app settings in an `app.yaml` file
2. **Authentication**: Log in to the Wasmer Registry
3. **Publication**: Optionally publish the package used by the app
4. **Deployment**: Upload the app configuration to Wasmer Edge
5. **Verification**: Verify deployment and obtain the public URL

Sources:
- [lib/cli/src/commands/app/deploy.rs:228-633]()
- [lib/backend-api/src/query.rs:46-58]()

## Advanced CLI Usage

### Cross-Compilation

The Wasmer CLI supports cross-compilation to different architectures:

```
wasmer create-exe input.wasm -o output --target aarch64-linux-gnu
```

This uses the Zig toolchain internally to handle cross-compilation capabilities.

Sources:
- [lib/cli/src/commands/create_exe.rs:75-82]()
- [lib/cli/src/commands/create_exe.rs:140-158]()

### Networking Security

Network access is configured in `prepare_runtime()` ([lib/cli/src/commands/run/wasi.rs:569-596]()):

**Network Rule Processing**

```rust
let ruleset = self.networking
    .clone()
    .flatten()
    .map(|ruleset| Ruleset::from_str(&ruleset))
    .transpose()?;

let network = if let Some(ruleset) = ruleset {
    virtual_net::host::LocalNetworking::with_ruleset(ruleset)
} else {
    virtual_net::host::LocalNetworking::default()
};
```

The `Ruleset` ([lib/cli/src/commands/run/wasi.rs:120-132]()) supports:
- `dns:allow=domain:port` - Allow DNS resolution for specific domain/port
- `dns:deny=*danger.xyz:*` - Deny domain and subdomains
- `ipv4:allow=127.0.0.1:80/in` - Allow IPv4 socket on specific IP/port

**Network Capability Prompting**

If networking is not explicitly enabled, `AskingNetworking` wrapper ([lib/cli/src/commands/run/wasi.rs:590-595]()) prompts the user:

```rust
let net = super::capabilities::net::AskingNetworking::new(
    pkg_cache_path.to_path_buf(),
    Arc::new(network),
);
rt.set_networking_implementation(net);
```

This reads/writes the capability grant to a cache file at the package path.

Sources:
- [lib/cli/src/commands/run/wasi.rs:101-135]()
- [lib/cli/src/commands/run/wasi.rs:569-596]()

### Networking Security

The CLI provides network security controls through rules:

```
wasmer run server.wasm --net=dns:allow=example.com:80 --net=ipv4:deny=*:*
```

This allows precise control over what network resources the module can access.

Sources:
- [lib/cli/src/commands/run/wasi.rs:101-120]()
- [lib/cli/src/commands/run/wasi.rs:625-646]()

## Command Summary

| Command | Purpose | Example |
|---------|---------|---------|
| `run` | Execute WebAssembly modules | `wasmer run module.wasm` |
| `create-exe` | Create native executables | `wasmer create-exe module.wasm -o app` |
| `create-obj` | Create object files | `wasmer create-obj module.wasm -o module.o` |
| `compile` | Compile to cached format | `wasmer compile module.wasm -o module.wasmu` |
| `package publish` | Publish to registry | `wasmer package publish` |
| `app deploy` | Deploy to Wasmer Edge | `wasmer app deploy` |
| `validate` | Validate WebAssembly modules | `wasmer validate module.wasm` |
| `inspect` | Inspect module contents | `wasmer inspect module.wasm` |

Sources:
- [lib/cli/src/commands/run/mod.rs:69-98]()
- [lib/cli/src/commands/create_exe.rs:36-107]()
- [lib/cli/src/commands/create_obj.rs:13-58]()
- [lib/cli/src/commands/compile.rs:1-25]()

### Common Use Cases

Here are some common use cases for the Wasmer CLI:

1. **Run a local WebAssembly file**:
   ```bash
   wasmer run module.wasm --dir=. -- arg1 arg2
   ```

2. **Run a package from the registry**:
   ```bash
   wasmer run python/python --mapdir=/app:. app/script.py
   ```

3. **Create a native executable**:
   ```bash
   wasmer create-exe module.wasm -o my-app
   ```

4. **Deploy an application**:
   ```bash
   wasmer app deploy --dir ./my-app
   ```

Sources:
- [tests/integration/cli/tests/run.rs:50-180]()
- [tests/integration/cli/tests/create_exe.rs:273-313]()
- [lib/cli/src/commands/app/deploy.rs:228-633]()

## Conclusion

The Wasmer CLI provides a powerful and flexible interface for working with WebAssembly modules and the Wasmer ecosystem. It supports everything from local development and testing to production deployments, with a comprehensive set of options for configuring the runtime environment, managing packages, and deploying applications to the cloud.

For more detailed information on specific subsystems, refer to the related pages on [Module Compilation and Execution](#2.1), [Package System](#2.3), and [Deployment and Integration](#7).

---

