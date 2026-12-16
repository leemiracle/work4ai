# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/optimization.md](docs/optimization.md)
- [docs/zh-CN/architecture.md](docs/zh-CN/architecture.md)
- [docs/zh-CN/optimization.md](docs/zh-CN/optimization.md)

</details>



`ddc` is a high-performance Android DEX-to-Java decompiler and progressive query command-line interface written in Rust. It is designed to decompile real-world, large-scale APKs rapidly while guaranteeing that its output compiles cleanly under `javac` with zero syntax errors. Beyond full decompilation, `ddc` functions as a progressive analysis tool, enabling developers to inspect APK metadata, resources, manifests, and cross-references in milliseconds without running a full decompile pass.

For installation instructions, basic invocations, output modes, localization via `DDC_LANG`, and exit codes, see [Getting Started and Usage](#1.1). For details on Cargo workspace members, the internal dependency graph, release profiles, and native dependencies like `mimalloc`, see [Workspace and Build Configuration](#1.2).

Sources: [`README.md:1-12`](), [`README.md:40-43`]()

---

## Workspace Layout and Crate Architecture

The `ddc` codebase is structured as a Cargo workspace containing three primary crates, coupled with [`jdc-core`](https://crates.io/crates/jdc-core) as its machine-neutral back-end library. 

```mermaid
graph TD
    CLI["ddc-cli (crates/ddc-cli)"] -->|Loads APK/ZIP & Routes| DEX["ddc-dex (crates/ddc-dex)"]
    CLI -->|Invokes Decompiler| DEC["ddc-dec (crates/ddc-dec)"]
    DEX -->|Provides Parsed DexFile & insn| DEC
    DEC -->|Uses Machine-Neutral Core| CORE["jdc-core (external crate)"]
    
    subgraph "Code Entity Space"
      CLI_Ent["main.rs / browse.rs / inputs.rs"]
      DEX_Ent["file.rs / insn.rs / code.rs"]
      DEC_Ent["lift.rs / method.rs / passes.rs / classdec.rs"]
    end
```
*Figure 1: Workspace component layout bridging system-level crates to internal modules.*

Sources: [`docs/architecture.md:5-19`](), [`README.zh-CN.md:35-37`]()

---

## Decompilation and Processing Pipeline

The core decompilation flow processes raw DEX byte arrays through fault-tolerant parsing, instruction decoding, register-to-IR lifting, fixpoint control-flow structuring, and Java source emission.

```mermaid
graph LR
    Bytes["Raw DEX Bytes"] -->|Parsed via file.rs| DexFile["ddc-dex::DexFile"]
    DexFile -->|Decoded via insn.rs| CFG["Method CFG & insns"]
    CFG -->|Lifted via lift.rs| IR["Register IR / Pending Views"]
    IR -->|Refined via passes.rs| Struct["Structured Blocks (jdc-core)"]
    Struct -->|Emitted via classdec.rs| Java["Java Source Files"]
```
*Figure 2: Data pipeline mapping input bytecode bytes through file parsing, lifting, refinement, and final emission.*

Sources: [`docs/architecture.md:14-19`](), [`docs/architecture.md:36-66`]()

---

## Key Features

* **Real-World Speed & Scale:** Parallel multi-dex loading and dynamic work queues enable large APKs (such as the 226 MB `weibo` app containing 98,000 classes) to decompile in approximately 6 seconds. Pathological methods are isolated on monitored threads with strict deadlines.
* **`javac` Verified Output:** Full multi-APK verification corpora demonstrate that hundreds of thousands of emitted files compile under `javac` without syntax errors. Case-variant class name pairs (e.g., `X/Cua` vs `X/cua`) are safely preserved as distinct files.
* **Progressive Query Engine:** Over 20 subcommands allow quick inspection of strings, method references, hierarchies, manifests, and individual class/method bodies without full disk writes.
* **DEX Version Support:** Full parsing support for versions `035` through `041`, including `invoke-custom`, `LambdaMetafactory`, `StringConcatFactory` folding, and multi-dex container handling.
* **Bilingual Localization:** Automatic message resolution via `DDC_LANG=zh|en` with an English fallback.

Sources: [`README.md:13-43`](), [`docs/architecture.md:76-90`]()

---

## Documentation Map

| Documentation Section | Scope and Focus |
|---|---|
| [Architecture](docs/architecture.md) | Crates, lift/structure/emit pipeline, DEX versions, and `invoke-custom` handling. |
| [CLI Reference](docs/cli.md) | Comprehensive catalog of options, flags, and subcommand behaviors. |
| [Subcommands](docs/subcommands.md) | Progressive analysis operations and query performance notes. |
| [Validation & Benchmarks](docs/validation.md) | Real-world APK corpus metrics, `javac` parse gates, and historical performance optimizations. |

Sources: [`README.md:146-152`]()

---

# Page: Getting Started and Usage

# Getting Started and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli.md](docs/cli.md)
- [docs/zh-CN/cli.md](docs/zh-CN/cli.md)

</details>



## 1. Purpose and Scope

This document details the installation procedures, invocation modes, input container handling, output targets, localization mechanisms (`DDC_LANG`), and exit code semantics for `ddc`. It serves as the primary operational reference for configuring and executing both full-decompilation runs and progressive query subcommands.

Sources: [docs/cli.md:1-15](), [README.md:1-43]()

---

## 2. Installation and Build Procedures

`ddc` can be installed via prebuilt package managers, cargo binary installation, or compiled directly from source using the Rust toolchain.

### Installation Methods
* **macOS (Homebrew)**: `brew install ejfkdev/tap/ddc` [README.md:46-50]()
* **Windows (Scoop)**: `scoop install ejfkdev/scoop-bucket/ddc` [README.md:52-56]()
* **cargo-binstall** (Universal cross-platform binary fetch): `cargo binstall ddc-cli` [README.md:58-63]()
* **From Source** (Rust stable toolchain):
  ```bash
  git clone https://github.com/ejfkdev/ddc && cd ddc
  cargo build --release
  ```
  [README.md:70-75]()

Binaries are provided raw (unarchived) for `linux-amd64`, `linux-arm64`, `windows-amd64`, `windows-arm64`, `macos-amd64`, and `macos-arm64`, with non-macOS builds compressed via UPX [README.md:65-68]().

Sources: [README.md:44-76]()

---

## 3. CLI Invocation Modes and Architecture

The CLI supports two primary operational modes: full decompile runs and progressive query subcommands [docs/cli.md:9-15]().

### Diagram: CLI Invocation Routing Flow
```mermaid
graph TD
    UserInput["User CLI Input"] --> ArgRouting["Argument Parser"]
    ArgRouting -->|"--help / -V"| HelpVersion["Print Help / Version"]
    ArgRouting -->|"[OPTIONS] <INPUT>... [OUTPUT]"| FullDecompile["Full Decompile Pipeline"]
    ArgRouting -->|"<SUBCOMMAND> [ARGS...]"| ProgressiveQuery["Progressive Query Subcommands"]
    
    FullDecompile --> LiftStructureEmit["Lift -> Structure -> Emit Pipeline"]
    ProgressiveQuery --> MetadataWalk["Zero-Render Metadata Walk"]
```
Sources: [docs/cli.md:5-15](), [README.md:77-90]()

Sources: [docs/cli.md:5-15](), [README.md:77-90]()

---

## 4. Input Handling and Container Resolution

Inputs passed to `ddc` are scanned, parsed, and merged into a unified class pool. Multiple input files are processed in sequence, where duplicate classes resolve using a first-definition-wins policy [docs/cli.md:31-33]().

### Table: Input File Formats and Resolution Rules
| Extension / Type | Resolution Behavior |
|------------------|---------------------|
| `.dex` (035–041) | Direct Dalvik executable parsing [docs/cli.md:35]() |
| `.apk` / `.jar` / `.zip` | Extracts all `classes.dex`, `classes2.dex`, etc., merged in numeric order [docs/cli.md:36-37]() |
| `.xapk` / `.apks` / `.apkm` | Unpacks zip of APKs, extracting inner APK dexes (base first). Labels use three-level format: `container!base.apk!classes.dex` [docs/cli.md:38-40]() |
| Directory | Recursively scanned for all supported dex-bearing formats [docs/cli.md:41]() |

### Diagram: Container Unpacking and Pool Merging
```mermaid
graph TD
    Container["Container File (.xapk/.apks/.apkm/.apk/.zip)"] --> Extract["Container Extractor"]
    Extract --> BaseAPK["Base APK Dexes"]
    Extract --> SplitAPKs["Split APK Dexes"]
    BaseAPK --> MergePool["Unified Class Pool (First-Definition-Wins)"]
    SplitAPKs --> MergePool
    DirectoryInput["Directory Input"] --> RecursiveScan["Recursive File Scanner"]
    RecursiveScan --> MergePool
```
Sources: [docs/cli.md:31-42]()

Sources: [docs/cli.md:31-42]()

---

## 5. Output Modes and Provenance Headers

Output targets are determined by the final positional argument or the `-o` / `--output` flag [docs/cli.md:43]()/.

### Output Target Types
* **Directory (`<dir>`)**: Root output directory preserving the Java package structure. Defaults to `<input-stem>-out/` adjacent to the input file [docs/cli.md:45-46]().
* **Single File (`<file.java>`)**: Single-class output (used with single-class inputs or `-c`) [docs/cli.md:47]().
* **Standard Output (`-`)**: Emits classes to `stdout`, separated by `// ===== class =====` delimiters in pool order (forces single-threaded execution) [docs/cli.md:48-49]().

### Provenance Headers
Unless suppressed via `--no-comments`, every emitted Java file includes a provenance header [docs/cli.md:63,70]/:
```java
// Decompiled by https://github.com/ejfkdev/ddc 1.2.3
// From: app!classes3.dex (DEX 038)
// Source file: Foo.java
```
[docs/cli.md:72-76]()

Headers omit timestamps to ensure clean diffs between runs [docs/cli.md:80-81]().

Sources: [docs/cli.md:43-88]()

---

## 6. Localization via `DDC_LANG`

Messages, help screens, error descriptions, and table headers localize automatically based on environmental and explicit configuration variables [docs/cli.md:16-18]().

### Resolution Precedence
1. `DDC_LANG` (explicit `zh` or `en`) [docs/cli.md:19]()
2. `LC_ALL` [docs/cli.md:19]()
3. `LC_MESSAGES` [docs/cli.md:19]()
4. `LANG` [docs/cli.md:19]()

Any value matching `zh*` selects Chinese output; all other values fall back to English [docs/cli.md:20]().

```bash
DDC_LANG=zh ddc --help    # Forces Chinese help
LANG=zh_CN.UTF-8 ddc -V   # Selects Chinese via LANG
DDC_LANG=en ddc -V        # Forces English regardless of locale
```
[docs/cli.md:22-25]()

Sources: [docs/cli.md:16-27]()

---

## 7. Exit Codes and Error Handling

`ddc` returns standard process exit codes to signal execution status to automated build systems and shell scripts.

### Exit Code Definitions
* **`0`**: Success [docs/cli.md:84]()
* **`1`**: Partial failure (e.g., one or more classes failed via pathological-CFG timeout) [docs/cli.md:84-85]()
* **`2`**: Usage error (prints error details followed by full command help) [docs/cli.md:85-86]()

Upon completion of a full decompile run, a one-line summary is printed to `stderr`:
```text
ddc: wrote 98348 file(s) to out/, 1 failed in 6.13s
```
[docs/cli.md:86-87]()

Sources: [docs/cli.md:84-88]()

---

# Page: Workspace and Build Configuration

# Workspace and Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/ddc-cli/Cargo.toml](crates/ddc-cli/Cargo.toml)
- [crates/ddc-dec/Cargo.toml](crates/ddc-dec/Cargo.toml)
- [crates/ddc-dex/Cargo.toml](crates/ddc-dex/Cargo.toml)

</details>



## Purpose and Scope

This page documents the Cargo workspace configuration, crate-level dependency topology, release profiles, and native dependency integration (`mimalloc` and `flate2`/`zlib-ng`) for the `ddc` codebase. It outlines how the workspace partitions concerns across its three core crates (`ddc-dex`, `ddc-dec`, and `ddc-cli`) and specifies optimization settings targeting high-throughput DEX parsing and decompilation performance.

Sources: `Cargo.toml`, `Cargo.lock`

---

## Workspace Layout and Members

The project is structured as a Cargo workspace using Cargo's modern feature resolver (`resolver = "2"`). The workspace root defines common package settings and shared dependency versions, while isolating functionality into discrete crates under the `crates/` directory.

### Workspace Members Table

| Crate Name | Path | Role / Description |
| :--- | :--- | :--- |
| `ddc-cli` | `crates/ddc-cli` | Command-line interface, argument routing, progressive queries, container loading (`Cargo.toml:3`) |
| `crates/ddc-dec` | `crates/ddc-dec` | DEX-to-Java decompiler front-end over `jdc-core` (`Cargo.toml:3`) |
| `crates/ddc-dex` | `crates/ddc-dex` | Zero-copy DEX parser and Dalvik instruction decoder (`Cargo.toml:3`) |

Sources: `Cargo.toml`, `crates/ddc-cli/Cargo.toml`, `crates/ddc-dex/Cargo.toml`, `crates/ddc-dec/Cargo.toml`

---

## Dependency Graph and Architecture

The workspace crates form a strict, acyclic dependency hierarchy. `ddc-cli` depends on both `ddc-dec` and `ddc-dex`. `ddc-dec` depends on `ddc-dex` and the external `jdc-core` library. `ddc-dex` maintains zero external dependencies to ensure fast parsing performance and embeddability.

### Diagram: Workspace Crate Topology (Code Entity Space)

```mermaid
graph TD
    subgraph "Workspace Crates"
        CLI["ddc-cli (crates/ddc-cli)"]
        DEC["ddc-dec (crates/ddc-dec)"]
        DEX["ddc-dex (crates/ddc-dex)"]
    end

    subgraph "External Dependencies"
        JDC["jdc-core"]
        MIMALLOC["mimalloc"]
        FLATE2["flate2"]
        MEMMAP["memmap2"]
        ANYHOW["anyhow"]
    end

    CLI -->|workspace=true| DEC
    CLI -->|workspace=true| DEX
    CLI -->|depends on| MIMALLOC
    CLI -->|depends on| FLATE2
    CLI -->|depends on| MEMMAP
    CLI -->|depends on| ANYHOW

    DEC -->|workspace=true| DEX
    DEC -->|depends on| JDC
    DEC -->|depends on| ANYHOW
    
    DEX -->|zero external deps| DEX_INTERNAL["parse.rs / file.rs / insn.rs"]
```

Sources: `Cargo.lock`, `Cargo.toml`, `crates/ddc-cli/Cargo.toml`, `crates/ddc-dex/Cargo.toml`, `crates/ddc-dec/Cargo.toml`

---

## Release Profile and Optimization Settings

To achieve high throughput when processing large DEX files and APK archives, the workspace enforces a highly optimized release profile.

```toml
[profile.release]
debug = true
lto = "fat"
codegen-units = 1
```

* `debug = true`: Retains debug symbols in release builds, enabling meaningful stack traces and profiling integration without sacrificing optimization levels.
* `lto = "fat"`: Enables Link-Time Optimization across all workspace crates, allowing cross-crate inlining of parser primitives and AST lowering routines.
* `codegen-units = 1`: Forces the compiler to optimize the entire crate as a single codegen unit, maximizing optimization opportunities at the cost of compilation time.

Sources: `Cargo.toml`

---

## Native Dependencies and Build Integration

`ddc-cli` integrates native allocators and optimized compression libraries via foreign function interfaces (FFI) managed through Cargo build scripts.

### 1. Memory Allocator (`mimalloc`)
`ddc-cli` uses Microsoft's `mimalloc` allocator (`mimalloc = "0.1.52"`) via `libmimalloc-sys` (`Cargo.lock:144-150`). This replaces the standard allocator to improve allocation throughput during intensive CFG construction and AST traversal phases.

### 2. Compression (`flate2` with `zlib-ng`)
For high-performance APK and ZIP archive inspection, `flate2` is compiled using the `zlib-ng` backend (`flate2 = { version = "1", default-features = false, features = ["zlib-ng"] }`) [crates/ddc-cli/Cargo.toml:24](). This utilizes `libz-ng-sys` which invokes a `cmake` build script to compile optimized SIMD-accelerated deflate/inflate routines [Cargo.lock:119-126].

### Diagram: Native Dependency Build Flow (Code Entity Space)

```mermaid
graph TD
    subgraph "ddc-cli build"
        BUILD_RS["ddc-cli Cargo.toml build-dependencies"]
        FLATE2_DEP["flate2 (zlib-ng feature)"]
    end

    subgraph "System Build SYS Crates"
        LIBZ_SYS["libz-ng-sys"]
        LIBMIMALLOC_SYS["libmimalloc-sys"]
    end

    subgraph "Native Compilers & Tools"
        CMAKE["cmake (CMakeLists.txt)"]
        CC["cc build script"]
    end

    BUILD_RS -->|enables zlib-ng| FLATE2_DEP
    FLATE2_DEP -->|depends on| LIBZ_SYS
    LIBZ_SYS -->|invokes| CMAKE
    
    MIMALLOC_DEP["mimalloc"] -->|depends on| LIBMIMALLOC_SYS
    LIBMIMALLOC_SYS -->|invokes| CC
```

Sources: `Cargo.lock`, `crates/ddc-cli/Cargo.toml`

---

# Page: CLI Layer (ddc-cli)

# CLI Layer (ddc-cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/main.rs](crates/ddc-cli/src/main.rs)

</details>



The `ddc-cli` crate is the command-line interface and coordination layer for the `ddc` workspace [crates/ddc-cli/src/main.rs:1-8]. It acts as the primary driver for both batch de-compilation tasks and fast, database-like progressive queries over Android application artifacts. The crate handles argument routing, input file discovery, container extraction (APK, XAPK, APKS, APKM), resource/manifest decoding, multi-threaded worker pools, and localized message formatting.

```mermaid
graph TD
    A["User Command"] --> B["main()crates/ddc-cli/src/main.rs"]
    B --> C{"Command Type"}
    C -->|"--help / --version"| D["print_help() / print_version()"]
    C -->|"<SUBCOMMAND>"| E["browse::run_subcommand()crates/ddc-cli/src/browse.rs"]
    C -->|"<INPUT>... [OUTPUT]"| F["run_full_decompile()crates/ddc-cli/src/main.rs"]
    
    E --> G["info / listclasses / strings"]
    E --> H["findrefs / callers / members"]
    E --> I["hierarchy / largest / disasm"]
    E --> J["manifest / mainactivity / res"]

    F --> K["collect_images()crates/ddc-cli/src/inputs.rs"]
    F --> L["DexPool::from_files()ddc-dec"]
    F --> M["WriteQueue / Rayon Worker Pool"]
```
Sources: `crates/ddc-cli/src/main.rs`, `crates/ddc-cli/src/browse.rs`, `crates/ddc-cli/src/inputs.rs`

---

## 2.1. Entrypoint, Argument Routing and Decompile Pipeline

The application entrypoint [crates/ddc-cli/src/main.rs:1-35] initializes global resources—notably the `mimalloc` high-performance memory allocator to support intensive expression-tree allocations—and evaluates the invocation arguments. If a progressive query subcommand is detected, execution is delegated to the query handler. Otherwise, it triggers the full multi-threaded decompile pipeline.

For details, see [Entrypoint, Argument Routing and Decompile Pipeline](#2.1).

Sources: `crates/ddc-cli/src/main.rs`

---

## 2.2. Input Handling: APK/ZIP/Container Loading

Inputs can be raw DEX files, legacy multi-dex APKs, Java archives, or complex split-APK containers (`.xapk`, `.apks`, `.apkm`). The input discovery layer recursively scans directories, unpacks nested ZIP containers, orders split configurations with the base APK prioritized, and memory-maps the extracted DEX byte arrays for zero-copy parsing.

For details, see [Input Handling: APK/ZIP/Container Loading](#2.2).

Sources: `crates/ddc-cli/src/inputs.rs`

---

## 2.3. Progressive Query Subcommands

Rather than executing a full decompile, `ddc-cli` supports lightweight metadata queries that load structural indexes in under a second. Subcommands include package summary introspection (`info`), class listing (`listclasses`), string searches (`strings`), reference lookups (`findrefs`), caller analysis (`callers`), member exploration (`members`), type hierarchies (`hierarchy`), code-size ranking (`largest`), and raw bytecode disassembly (`disasm`).

```mermaid
graph TD
    A["ddc Subcommand"] --> B["browse.rs::run_subcommand()"]
    B --> C["findrefs.rs::run_findrefs()"]
    B --> D["arsc.rs::parse_arsc()"]
    B --> E["manifest.rs::parse_manifest()"]
    C --> F["Pipelined Producer/Consumer"]
    D --> G["App Label & Resources"]
    E --> H["Component Extraction"]
```
Sources: `crates/ddc-cli/src/browse.rs`, `crates/ddc-cli/src/findrefs.rs`, `crates/ddc-cli/src/arsc.rs`, `crates/ddc-cli/src/manifest.rs`

### 2.3.1. Cross-Reference Search (findrefs)

The `findrefs` subcommand provides pipelined producer-consumer scanning across DEX method bodies, string tables, type descriptors, and field references. It uses prefix deciders to filter search spaces efficiently across string, type, method, and field kinds.

For details, see [Progressive Query Subcommands](#2.3).

Sources: `crates/ddc-cli/src/browse.rs`, `crates/ddc-cli/src/findrefs.rs`

---

## 2.4. Android Resource and Manifest Decoding

To interpret package metadata without a full decompile, the CLI includes specialized parsers for Android packaging formats:
- `axml.rs`: A binary XML decoder for `AndroidManifest.xml` and compiled layout resources.
- `arsc.rs`: A resource table (`resources.arsc`) reader for application labels, themes, and string pools.
- `manifest.rs`: A component extraction module supporting the `manifest`, `mainactivity`, and `res` commands to surface activities, services, receivers, and providers.

For details, see [Android Resource and Manifest Decoding](#2.4).

Sources: `crates/ddc-cli/src/axml.rs`, `crates/ddc-cli/src/arsc.rs`, `crates/ddc-cli/src/manifest.rs`

---

## 2.5. Localization (lang.rs)

The `lang.rs` module manages user-facing string tables and dynamic language resolution. It inspects environment variables (`DDC_LANG`, `LC_ALL`, `LANG`) to determine whether to render output in Chinese (`zh`) or English (`en`), defaulting to English if no matching locale is found.

For details, see [Localization (lang.rs)](#2.5).

Sources: `crates/ddc-cli/src/lang.rs`

---

# Page: Entrypoint, Argument Routing and Decompile Pipeline

# Entrypoint, Argument Routing and Decompile Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/main.rs](crates/ddc-cli/src/main.rs)

</details>



## Purpose and Scope

This section details the top-level execution flow of the `ddc` command-line interface (CLI) crate (`ddc-cli`), starting from the binary entrypoint (`main`) and global allocator configuration, through argument routing and localization, up to the concurrent decompile pipeline, writer queues (`WriteQueue`), sink management, case-variant path locking, and deadline monitoring.

---

## Binary Entrypoint and Global Allocator

The binary execution begins at the `main` function [crates/ddc-cli/src/main.rs:1-37](). Because DEX expression-tree decompilation involves billions of small, transient allocations across multiple worker threads, the default system allocator can cause severe lock contention on cross-thread frees. To eliminate this bottleneck, `ddc` configures `mimalloc` as its global memory allocator [crates/ddc-cli/src/main.rs:32-33] via the `GLOBAL` static item:

```rust
#[global_allocator]
static GLOBAL: mimalloc::MiMalloc = mimalloc::MiMalloc;
```

This per-thread heap architecture ensures a flat thread-scaling curve during heavy parsing and AST lowering workloads [crates/ddc-cli/src/main.rs:29-33]().

Sources: [crates/ddc-cli/src/main.rs:1-37]()

Title: Allocator and Entrypoint Architecture
```mermaid
graph TD
    A["main()"] --> B["GLOBAL (mimalloc::MiMalloc)"]
    B --> C["Per-Thread Heaps"]
    C --> D["Parallel Decompilation & AST Lowering"]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
Sources: [crates/ddc-cli/src/main.rs:1-37]()

---

## Argument Routing and Localization

Following initialization, arguments are inspected to determine whether the user is requesting version information (`print_version`), help screens (`print_help`), a progressive analysis subcommand (`info`, `listclasses`, `manifest`, `findrefs`, etc.), or a full-scale decompile run [crates/ddc-cli/src/main.rs:38-133]().

Localization is automatically resolved via environment variables (`DDC_LANG`, `LC_ALL`, `LANG`), supporting English and Chinese outputs through `lang::lang()` [crates/ddc-cli/src/main.rs:39-58](). Input containers (such as `.apk`, `.jar`, `.zip`, `.xapk`, `.apks`, `.apkm`, or raw `.dex` files) are expanded, parsed, and merged into a unified class pool [crates/ddc-cli/src/main.rs:69-74]().

Sources: [crates/ddc-cli/src/main.rs:38-133]()

Title: Argument Routing and Dispatch Flow
```mermaid
graph TD
    E["main()"] --> F["lang::lang()"]
    F --> G{"CLI Argument Match"}
    G -->|"version / -V"| H["print_version()"]
    G -->|"help / -h"| I["print_help()"]
    G -->|"Progressive Subcommand"| J["browse.rs / findrefs.rs / manifest.rs"]
    G -->|"Full Decompile / Default"| K["run() Pipeline"]
    
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
```
Sources: [crates/ddc-cli/src/main.rs:38-133]()

---

## Concurrency, Thread Pools, and Write Queues

When executing a full decompile pipeline (`run()`), `ddc` leverages multithreading controlled by the `-t` or `--threads` argument [crates/ddc-cli/src/main.rs:85-86](). By default, worker count aligns with the available logical CPU cores. However, when output is directed to standard output (`-`), thread concurrency is forcibly constrained to a single thread to guarantee deterministic class and pool ordering [crates/ddc-cli/src/main.rs:85-86]().

To decouple CPU-bound decompilation tasks from I/O-bound disk writes, `ddc` utilizes dedicated `WriteQueue` writer threads. As worker threads complete class decompilation, they push formatted Java source payloads into bounded channels. Background writer threads drain these queues and stream the results to disk or standard output.

Sources: [crates/ddc-cli/src/main.rs:85-86]()

Title: Concurrent Decompilation and Write Queue Pipeline
```mermaid
graph TD
    L["run()"] --> M["ThreadPool Workers"]
    M --> N["Decompile AST & Emit Java"]
    N --> O["WriteQueue Channels"]
    O --> P["Background Writer Threads"]
    P --> Q["Disk Sinks / Stdout"]
    
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style Q fill:none,stroke:#000,stroke-width:1px
```
Sources: [crates/ddc-cli/src/main.rs:85-86]()

---

## Sinks, Case-Variant Path Locks, and Deadline Monitors

The output destination (sink) is defined via positional arguments or the `-o` / `--output` flag [crates/ddc-cli/src/main.rs:75-82](). Supported sink types include:
- **Directory**: Output root preserving package structure [crates/ddc-cli/src/main.rs:76]().
- **Single File**: A specific `.java` file when targeting a single class or single-class input [crates/ddc-cli/src/main.rs:77]().
- **Standard Output**: Represented by `-`, utilizing `// ===== class =====` separators [crates/ddc-cli/src/main.rs:78]().
- **Default Sibling**: `<input-stem>-out/` located next to the input file [crates/ddc-cli/src/main.rs:79]().

On case-insensitive filesystems (such as macOS APFS or Windows NTFS), package names or nested class structures can cause file collisions (e.g., `Foo` vs `FOO`). `ddc` incorporates case-variant path locking mechanisms to detect and prevent cross-thread file overwrite race conditions. Additionally, deadline monitors guard against runaway analysis jobs or malformed bytecode inputs by bounding execution time.

Sources: [crates/ddc-cli/src/main.rs:75-82]()

Title: Sink Routing and Safety Protections
```mermaid
graph TD
    R["run() Output Resolution"] --> S{"Sink Type"}
    S -->|"Directory"| T["Case-Variant Path Locks"]
    S -->|"Single File .java"| U["Single-File Target Buffer"]
    S -->|"Stdout (-)"| V["Forced Single-Threaded Stream"]
    S -->|"Default Sibling"| W["<input-stem>-out/ Sibling Dir"]
    
    T --> X["Deadline Monitors & Disk Write"]
    U --> X
    V --> X
    W --> X
    
    style R fill:none,stroke:#000,stroke-width:1px
    style S fill:none,stroke:#000,stroke-width:1px
    style T fill:none,stroke:#000,stroke-width:1px
    style U fill:none,stroke:#000,stroke-width:1px
    style V fill:none,stroke:#000,stroke-width:1px
    style W fill:none,stroke:#000,stroke-width:1px
    style X fill:none,stroke:#000,stroke-width:1px
```
Sources: [crates/ddc-cli/src/main.rs:75-82]()

---

# Page: Input Handling: APK/ZIP/Container Loading

# Input Handling: APK/ZIP/Container Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/inputs.rs](crates/ddc-cli/src/inputs.rs)
- [crates/ddc-cli/src/lang.rs](crates/ddc-cli/src/lang.rs)
- [crates/ddc-cli/tests/xapk.rs](crates/ddc-cli/tests/xapk.rs)

</details>



## Purpose and Scope

The input handling subsystem, located in `crates/ddc-cli/src/inputs.rs`, is responsible for ingesting, validating, memory-mapping, and expanding various input formats supported by the `ddc` CLI. This includes single DEX files, traditional archives (`.zip`, `.apk`, `.jar`), and complex split container packages (`.xapk`, `.apks`, `.apkm`). It provides a zero-copy slicing abstraction (`Source` and `Image`) to prevent redundant memory allocations when dealing with multi-hundred-megabyte Android applications.

Sources: `crates/ddc-cli/src/inputs.rs:1-3`

---

## Source Abstraction and Memory-Mapped I/O

To avoid the performance penalties and RSS inflation associated with reading large APKs entirely into heap memory (e.g., copying a 353MB APK via standard heap reads), `ddc` implements a dual-mode source abstraction using `Source` [crates/ddc-cli/src/inputs.rs:11-17] and `map_source` [crates/ddc-cli/src/inputs.rs:166-184].

```rust
pub enum Source {
    Map(memmap2::Mmap),
    Heap(Vec<u8>),
}
```[crates/ddc-cli/src/inputs.rs:14-17]

* **`Source::Map`**: Utilizes `memmap2::Mmap` for files larger than or equal to 1MB (`1 << 20`) [crates/ddc-cli/src/inputs.rs:173]. Pages are faulted in lazily as the Central Directory (CD) and ZIP entries are accessed.
* **`Source::Heap`**: Used for files under 1MB or for inner compressed container payloads (such as APKs extracted from an XAPK container) where heap storage is simpler or necessary [crates/ddc-cli/src/inputs.rs:132].

The `Source::bytes` helper provides a unified byte slice view regardless of the underlying storage mechanism [crates/ddc-cli/src/inputs.rs:20-26].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Input Ingestion System"]
        File[Input File Path] --> MapCheck{"File Size >= 1MB?"}
        MapCheck -- Yes --> Mmap[("memmap2::Mmap")]
        MapCheck -- No --> Heap["Heap Vec<u8>"]
        Mmap --> SourceEnum["Source::Map"]
        Heap --> SourceHeap["Source::Heap"]
        SourceEnum --> UnifiedBytes["Source::bytes()"]
        SourceHeap --> UnifiedBytes
    end
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Bridge between Natural Language input paths and code entity `Source` variants.*

Sources: `crates/ddc-cli/src/inputs.rs:11-26`, `crates/ddc-cli/src/inputs.rs:166-184`

---

## Raw Image Management and Slicing

Once a file or container is opened, its constituent DEX files are exposed as `Image` structures rather than duplicated byte buffers [crates/ddc-cli/src/inputs.rs:28-37].

```rust
pub struct Image {
    pub label: String,
    pub data: std::sync::Arc<Source>,
    pub range: std::ops::Range<usize>,
    pub method: ZipMethod,
}
```[crates/ddc-cli/src/inputs.rs:32-37]

By wrapping the underlying `Source` in an `std::sync::Arc`, multiple `Image` entries pointing to different byte ranges within the same archive share a single memory mapping or heap buffer. This eliminates redundant memory duplication before inflation or parsing takes place [crates/ddc-cli/src/inputs.rs:28-31].

Sources: `crates/ddc-cli/src/inputs.rs:28-37`

---

## Container Formats and Multi-Dex Resolution

Container formats like `.xapk`, `.apks`, and `.apkm` encapsulate multiple inner APKs (such as a base APK and various configuration splits like architecture-specific or density-specific splits) [crates/ddc-cli/tests/xapk.rs:1-3]. These containers are processed by `nested_apk_images` [crates/ddc-cli/src/inputs.rs:107-164].

### APK Sorting and Precedence

To ensure duplicate class definitions resolve correctly (utilizing the dex pool's "first-wins" semantics), inner APKs within a container are sorted deterministically [crates/ddc-cli/src/inputs.rs:116-121]:
1. The **base APK** (`base.apk`, matches the stem name, or starts with `split_base`) is prioritized and placed first [crates/ddc-cli/src/inputs.rs:116-121].
2. Configuration and split APKs follow in lexicographical order [crates/ddc-cli/src/inputs.rs:116-121].

```mermaid
graph TD
    subgraph CodeSpace["Container Processing Pipeline"]
        OuterZip["collect_images()"] --> NestedCheck["nested_apk_images()"]
        NestedCheck --> FilterAPK["Filter *.apk entries"]
        FilterAPK --> SortAPK["Sort: base.apk first, then splits"]
        SortAPK --> ExtractAPK["Extract via ZipMethod::Stored / Deflate"]
        ExtractAPK --> InnerZip["zip_entries() for inner APK"]
        InnerZip --> ExtractDex["Filter & Sort classes*.dex"]
        ExtractDex --> MkImage["Build Image with Arc<Source> & Range"]
    end
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Container extraction and sorting workflow utilizing `nested_apk_images` and `collect_images`.*

Sources: `crates/ddc-cli/src/inputs.rs:98-164`, `crates/ddc-cli/tests/xapk.rs:113-135`

---

## Input Expansion and Traversal

CLI inputs can be specified as individual files or directories. The `expand_inputs` function validates and normalizes these paths [crates/ddc-cli/src/inputs.rs:39-65]:

* **Directories**: Walked recursively via `walk_dex_files`, with directory entries sorted by filename to guarantee deterministic execution order [crates/ddc-cli/src/inputs.rs:67-79].
* **File Extensions**: Filtered using `is_dex_ext`, which accepts files ending in `.dex`, `.apk`, `.jar`, `.zip`, `.xapk`, `.apks`, and `.apkm` (case-insensitively) [crates/ddc-cli/src/inputs.rs:81-89].

| Extension | Category | Processing Route |
| :--- | :--- | :--- |
| `.dex` | Raw DEX | Direct image collection |
| `.apk`, `.zip`, `.jar` | Standard Archive | ZIP central directory scan for `*.dex` entries |
| `.xapk`, `.apks`, `.apkm` | Split Container | Recursive inner APK extraction (`nested_apk_images`) |

Sources: `crates/ddc-cli/src/inputs.rs:39-96`

---

# Page: Progressive Query Subcommands

# Progressive Query Subcommands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/browse.rs](crates/ddc-cli/src/browse.rs)
- [docs/subcommands.md](docs/subcommands.md)
- [docs/zh-CN/subcommands.md](docs/zh-CN/subcommands.md)

</details>



## Purpose and Scope

The progressive query subcommands provide a database-like inspection interface over DEX and APK artifacts without paying the performance cost of a full decompile pipeline. By operating directly on raw DEX images and header tables using zero-materialization paths, metadata loading and pattern matching execute rapidly. 

This page covers the architectural design and subcommand routing implemented in `crates/ddc-cli/src/browse.rs`. For detailed implementation of cross-reference scans, see [Cross-Reference Search (findrefs)](#2.3.1).

---

## Subcommand Architecture and `browse.rs`

The module `crates/ddc-cli/src/browse.rs` serves as the entry point for quick-lookup and browsing utilities such as `strings`, `members`, `hierarchy`, `largest`, `disasm`, `getmethod`, and `pkg`. 

Progressive commands avoid holding all DEX images in memory concurrently. Instead, `for_each_image` expands inputs, filters images by DEX targets, inflates them in bounded waves, and applies a folding closure `f` before dropping the image bytes [crates/ddc-cli/src/browse.py:17-33] (noting path `crates/ddc-cli/src/browse.rs`).

```mermaid
graph TD
    subcode["CLI Argument Routing"] --> common["parse_common()"]
    common --> inputs["expand_inputs() / filter_images_by_dex()"]
    inputs --> wave["for_each_image() WAVE=8"]
    wave --> inflate["inflate_images()"]
    inflate --> fold["RawDex::parse() & Query Matcher"]
    
    style subcode fill:none,stroke:#000,stroke-width:2px
    style fold fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Progressive query execution and memory-bounded wave processing.*

Sources: `crates/ddc-cli/src/browse.rs:17-75`

---

## Shared Argument Handling and Image Filtering

Most progressive queries share a common argument prelude consisting of an input path and optional `--dex` filters. This is parsed by `parse_common`, which extracts positional arguments and repeating `-d` / `--dex` flags [crates/ddc-cli/src/browse.rs:38-75]().

The `--dex` filter mechanism restricts processing to specific image entries (supporting substring matching against archive entry names). This pruning happens before DEX headers are parsed, significantly accelerating targeted queries like single-class inspections [docs/subcommands.md:37-44]().

```mermaid
graph TB
    CLI["CLI Command Input"] --> ParseCommon["browse::parse_common()"]
    ParseCommon --> Collect["inputs::collect_images()"]
    Collect --> Filter["inputs::filter_images_by_dex()"]
    Filter --> RawParse["RawDex::parse()"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style RawParse fill:none,stroke:#000,stroke-width:2px
```
*Finding and filtering images across container formats.*

Sources: `crates/ddc-cli/src/browse.rs:38-75`, `docs/subcommands.md:37-44`

---

## Subcommand Catalog

The query suite exposes specialized diagnostic tools that inspect metadata, tables, and bytecode directly:

* **`info`**: Extracts application context (label via ARSC, package name, version, launcher, SDK, size, MD5) and per-image DEX counts [docs/subcommands.md:18]().
* **`listclasses`**: Enumerates class names across DEX images with optional fuzzy pattern filtering [docs/subcommands.md:19]().
* **`strings`**: Scans the DEX string pool, supporting substring filters (`--filter`) and instruction usage mapping (`--with-locations`) [crates/ddc-cli/src/browse.rs:79-181]().
* **`members`**: Searches method and field names with optional class scoping [docs/subcommands.md:26]().
* **`hierarchy`**: Displays type lineage, including `extends`/`implements` relationships and reverse subclass/implementor indexes [docs/subcommands.md:27]().
* **`largest`**: Identifies top-N methods ordered by Dalvik instruction count [docs/subcommands.md:28]().
* **`disasm`**: Outputs raw bytecode instructions and program counters for a target class or method [docs/subcommands.md:29]().
* **`getmethod`**: Extracts and slices a single target method and its overloads while preserving provenance headers [docs/subcommands.md:31]().
* **`pkg`**: Executes targeted whole-package decompilation through the full decompiler pipeline for a specified package scope [docs/subcommands.md:32]().

Sources: `docs/subcommands.md:15-35`, `crates/ddc-cli/src/browse.rs:79-181`

---

## Cross-Reference Search (findrefs)

Cross-reference scanning is handled by pipelined producer/consumer workers defined in `findrefs.rs`. It provides high-speed lookups for string literals, type usages, method invocation sites, and field read/write operations.

For complete details on producer/consumer thread pools, prefix deciders, and aggregation kinds, see [Cross-Reference Search (findrefs)](#2.3.1).

Sources: `docs/subcommands.md:21-24`

---

# Page: Cross-Reference Search (findrefs)

# Cross-Reference Search (findrefs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/findrefs.rs](crates/ddc-cli/src/findrefs.rs)

</details>



## Purpose and Scope

The cross-reference search subsystem, implemented in `crates/ddc-cli/src/findrefs.rs`, provides high-performance reference scanning over raw DEX images without requiring full DEX file parsing, instruction lifting, or method decompilation [crates/ddc-cli/src/findrefs.rs:1-10]. By operating directly on byte-level MUTF-8 strings and validating table ranges lazily, `findrefs` enables grep-like queries across multiple DEX files in large Android packages [crates/ddc-cli/src/findrefs.rs:3-9].

Sources: `crates/ddc-cli/src/findrefs.rs:1-10`

---

## Query Types and Data Structures

User queries are modeled by the `FindQuery` enum, which categorizes searches into strings, type references, methods, and fields [crates/ddc-cli/src/findrefs.rs:19-36]. When a match is discovered, a `Hit` struct records the source DEX, owner class, owner method, instruction type, and the list of matched target strings or member descriptors [crates/ddc-cli/src/findrefs.rs:50-62].

| Enum Variant / Struct | Fields | Role |
| :--- | :--- | :--- |
| `FindQuery::String` | `String` | Substring match against string literals [crates/ddc-cli/src/findrefs.rs:21-22] |
| `FindQuery::Type` | `String` | Substring match against normalized type names [crates/ddc-cli/src/findrefs.rs:23-25] |
| `FindQuery::Method` | `class: Option<String>`, `name: String`, `fuzzy_class: bool` | Method reference matching [crates/ddc-cli/src/findrefs.rs:26-30] |
| `FindQuery::Field` | `class: Option<String>`, `name: String`, `fuzzy_class: bool` | Field reference matching [crates/ddc-cli/src/findrefs.rs:31-35] |
| `Hit` | `dex`, `class`, `method`, `insn`, `targets` | Represents a single reference match in a method [crates/ddc-cli/src/findrefs.rs:50-62] |

Sources: `crates/ddc-cli/src/findrefs.rs:19-62`

---

## Zero-Copy DEX Image Scanning (`RawDex`)

To avoid the overhead of full materialization, `RawDex` parses only the DEX file header and validates table offsets and bounds [crates/ddc-cli/src/findrefs.rs:99-151]. 

```rust
pub(crate) struct RawDex<'a> {
    pub(crate) d: &'a [u8],
    pub(crate) str_n: usize,
    pub(crate) str_off: usize,
    pub(crate) type_n: usize,
    pub(crate) type_off: usize,
    pub(crate) proto_off: usize,
    pub(crate) field_n: usize,
    pub(crate) field_off: usize,
    pub(crate) method_n: usize,
    pub(crate) method_off: usize,
    pub(crate) cls_n: usize,
    pub(crate) cls_off: usize,
}
```

Methods on `RawDex` perform zero-copy lookups into the underlying byte slice:
- `RawDex::parse`: Validates the `dex\n` magic header and ensures string, type, field, method, and class definition offsets do not exceed buffer bounds [crates/ddc-cli/src/findrefs.rs:117-151].
- `RawDex::string_bytes`: Locates raw MUTF-8 bytes for a string index, skipping variable-length ULEB128 headers [crates/ddc-cli/src/findrefs.rs:158-176].
- `RawDex::type_bytes` and `RawDex::class_name`: Resolve type descriptors (e.g., `Lcom/foo/Bar;`) to internal class names [crates/ddc-cli/src/findrefs.rs:183-203].

Sources: `crates/ddc-cli/src/findrefs.rs:99-203`

---

## Opcode Classification and Prefiltering

To quickly dismiss methods that cannot possibly reference a target, `findrefs` classifies every Dalvik opcode using bitmasks [crates/ddc-cli/src/findrefs.rs:64-85]. The four reference-carrying opcode families are represented as single-bit flags:

```rust
const K_STRING: u8 = 1;
const K_TYPE: u8 = 2;
const K_FIELD: u8 = 4;
const K_METHOD: u8 = 8;
```

A static lookup array `OPCODE_KINDS` maps each of the 256 possible opcode bytes to a combined bitmask via `opcode_kinds` [crates/ddc-cli/src/findrefs.rs:70-97]. This enables single-array-load filtering during instruction scanning [crates/ddc-cli/src/findrefs.rs:87-97].

Sources: `crates/ddc-cli/src/findrefs.rs:64-97`

---

## Pipelined Scanning Architecture

The following diagram illustrates the data flow and execution pipeline of the cross-reference search from raw binary input to rendered `Hit` results.

```mermaid
graph TD
    RawInput["Raw DEX Byte Slice (d: &[u8])"] --> ParseRaw["RawDex::parse(d)"]
    ParseRaw --> ValidateBounds["Table Range & Magic Validation"]
    ValidateBounds --> QueryTarget["FindQuery Resolution"]
    QueryTarget --> Prefilter["Raw-Code Prefilter (memmem / memchr)"]
    Prefilter --> ScanInsn["scan_instructions()"]
    ScanInsn --> CheckOpcode["OPCODE_KINDS[op] Bitmask Lookup"]
    CheckOpcode --> MatchFound{"Match Found?"}
    MatchFound -- Yes --> DecodeMethod["Lazy Method & Class Name Decoding"]
    MatchFound -- No --> Skip["Skip Method"]
    DecodeMethod --> EmitHit["Hit Struct Emitted"]

    subicon1["findrefs.rs:RawDex"]
    subicon2["findrefs.rs:FindQuery"]
    subicon3["findrefs.rs:Hit"]
```

Sources: `crates/ddc-cli/src/findrefs.rs:1-210`, `crates/ddc-dex/src/insn.rs:1-1`

---

## Natural Language Space to Code Entity Space

This diagram maps high-level reference search concepts to their corresponding Rust structs, functions, and modules within the codebase.

```mermaid
graph LR
    UserQuery["User Search Query"] --> FindQueryEnum["FindQuery (crates/ddc-cli/src/findrefs.rs)"]
    ZeroCopyView["Zero-Copy DEX Header View"] --> RawDexStruct["RawDex (crates/ddc-cli/src/findrefs.rs)"]
    OpcodeClassification["Opcode Reference Family"] --> OpcodeTable["OPCODE_KINDS (crates/ddc-cli/src/findrefs.rs)"]
    InstructionScanning["Dalvik Instruction Stream"] --> ScanFn["scan_instructions (crates/ddc-dex/src/insn.rs)"]
    SearchResult["Reference Hit Record"] --> HitStruct["Hit (crates/ddc-cli/src/findrefs.rs)"]

    FindQueryEnum --> RawDexStruct
    RawDexStruct --> ScanFn
    OpcodeTable --> ScanFn
    ScanFn --> HitStruct
```

Sources: `crates/ddc-cli/src/findrefs.rs:1-210`, `crates/ddc-dex/src/insn.rs:1-1`

---

# Page: Android Resource and Manifest Decoding

# Android Resource and Manifest Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/arsc.rs](crates/ddc-cli/src/arsc.rs)
- [crates/ddc-cli/src/axml.rs](crates/ddc-cli/src/axml.rs)
- [crates/ddc-cli/src/manifest.rs](crates/ddc-cli/src/manifest.rs)
- [crates/ddc-cli/tests/fixtures/AndroidManifest.bin.xml](crates/ddc-cli/tests/fixtures/AndroidManifest.bin.xml)
- [crates/ddc-dec/src/cfg.rs](crates/ddc-dec/src/cfg.rs)
- [crates/ddc-dex/src/annotations.rs](crates/ddc-dex/src/annotations.rs)

</details>



## Purpose and Scope
This page details the implementation of Android-specific binary format parsers and manifest analyzers within the `ddc-cli` crate. Specifically, it covers the binary XML (`axml`) parser (`crates/ddc-cli/src/axml.rs`), the resource table (`arsc`) reader (`crates/ddc-cli/src/arsc.rs`), and the component extraction pipeline (`crates/ddc-cli/src/manifest.rs`). These modules enable `ddc` to decode `AndroidManifest.xml` from raw files, APKs, or nested container formats (such as XAPK and APKS), resolve AAPT-compiled resource references (`@0x...`), and support progressive query commands like `mainactivity` and `res`.

Sources: `crates/ddc-cli/src/manifest.rs:1-173()`, `crates/ddc-cli/src/axml.rs:1-111()`, `crates/ddc-cli/src/arsc.rs:1-163()`

---

## 1. Binary XML Parsing (`axml.rs`)
Android packages compile readable XML files (like `AndroidManifest.xml`) into a compact binary format known as AXML. The `crates/ddc-cli/src/axml.rs` module provides a zero-allocation-heavy, chunk-based parser that translates binary XML byte slices into standard indented text XML via `axml_to_xml()`.

### Chunk Layout and Parsing Logic
The AXML format consists of a leading file header followed by a sequence of typed chunks:
- **String Pool (`0x0001`)**: Decoded via `parse_string_pool()` [crates/ddc-cli/src/axml.rs:158-180()], supporting both UTF-16 (default) and UTF-8 (when flag `0x100` is set).
- **Namespaces (`0x0100`, `0x0101`)**: Handled and skipped during structural traversal [crates/ddc-cli/src/axml.rs:40()].
- **Start Element (`0x0102`)**: Parses element names, attributes via `Attr` structs [crates/ddc-cli/src/axml.rs:150-155()], data types, and raw values.
- **End Element (`0x0103`)**: Manages closing tags and decrements the indentation depth [crates/ddc-cli/src/axml.rs:86-102()].
- **CDATA (`0x0104`)**: Accumulates text content inside nodes [crates/ddc-cli/src/axml.rs:103-105()].

```mermaid
graph TD
    A["Input Bytes"] --> B["axml_to_xml"]
    B --> C{{"Chunk Type Match"}}
    C -->|"0x0001"| D["parse_string_pool"]
    C -->|"0x0102"| E["Start Element & Attr Extraction"]
    C -->|"0x0103"| F["End Element & Indentation"]
    C -->|"0x0104"| G["CDATA / Text Accumulation"]
    D --> H["UTF-8 / UTF-16 String Table"]
    E --> I["Formatted Text XML Output"]
    F --> I
    G --> I
```
Sources: `crates/ddc-cli/src/axml.rs:1-111()`

---

## 2. Resource Table Resolution (`arsc.rs`)
When AAPT2 compiles Android applications, literal strings in the manifest (such as application labels) are frequently replaced by resource identifiers (e.g., `@0x7f010000`). The `crates/ddc-cli/src/arsc.rs` module implements a minimal reader to traverse `resources.arsc` and resolve these references back to global strings.

### Resolution Mechanics
The function `resolve_in_arsc()` [crates/ddc-cli/src/arsc.rs:75-162()] unpacks the target resource ID into its three components:
1. **Package ID** (`res_id >> 24`) [crates/ddc-cli/src/arsc.rs:82()]
2. **Type ID** (`(res_id >> 16) & 0xff`) [crates/ddc-cli/src/arsc.rs:83()]
3. **Entry ID** (`res_id & 0xffff`) [crates/ddc-cli/src/arsc.rs:84()]

It walks the global string pool, package chunks (`0x0200`), and type chunks (`0x0201`), handling both standard and sparse entries to retrieve the target `Res_value` [crates/ddc-cli/src/arsc.rs:115-138()]. If the data type corresponds to a string (`dtype == 0x03`), it indexes into the global string pool and returns the resolved text [crates/ddc-cli/src/arsc.rs:149-152()].

```mermaid
graph TD
    A["res_id (@0x...)"] --> B["resolve_in_arsc"]
    B --> C["Extract pkg_id, type_id, entry_id"]
    C --> D["Walk RES_TABLE_TYPE & Global String Pool"]
    D --> E["Locate RES_TABLE_PACKAGE_TYPE (0x0200)"]
    E --> F["Locate RES_TABLE_TYPE_TYPE (0x0201)"]
    F --> G{{"Sparse or Direct Entry?"}}
    G -->|"Sparse"| H["Scan Sparse Index Table"]
    G -->|"Direct"| I["Direct Offset Calculation"]
    H --> J["Read Res_value (DataType == 0x03)"]
    I --> J
    J --> K["Resolved String Value"]
```
Sources: `crates/ddc-cli/src/arsc.rs:1-162()`

---

## 3. Component Extraction and Manifest Facts (`manifest.rs`)
The `crates/ddc-cli/src/manifest.rs` module extracts `AndroidManifest.xml` from standalone APKs or complex container structures (such as XAPK and APKS files containing split APKs) and parses essential deployment facts [crates/ddc-cli/src/manifest.rs:14-69()].

### Container Loading and Fact Parsing
- `manifest_bytes()` inspects the input path [crates/ddc-cli/src/manifest.rs:14()]. If the file lacks a ZIP magic header (`PK`), it treats it as a raw `.axml` file [crates/ddc-cli/src/manifest.rs:17-26()]. Otherwise, it queries the ZIP central directory for `AndroidManifest.xml`, falling back to split or base APKs inside container archives [crates/ddc-cli/src/manifest.rs:28-60()].
- `parse_facts()` performs a line-level walk over the decoded XML text, populating the `ManifestFacts` struct with properties like `package`, `application`, `version_name`, `version_code`, `min_sdk`, `target_sdk`, and identifying the `launcher` activity via intent filters [crates/ddc-cli/src/manifest.rs:87-166()].
- `resolve_name()` resolves relative component names (e.g., `.MainActivity`) against the root package namespace [crates/ddc-cli/src/manifest.rs:171-175()].

```mermaid
graph TD
    A["Input Path (.apk / .xapk / .axml)"] --> B["manifest_bytes"]
    B --> C{{"Is ZIP Container?"}}
    C -->|"No (Raw AXML)"| D["Read Raw Bytes"]
    C -->|"Yes"| E["Scan ZIP Directory"]
    E --> F{{"AndroidManifest.xml Found?"}}
    F -->|"Yes"| G["Extract Entry Bytes"]
    F -->|"No"| H["Sort & Search Nested APKs (Base/Splits)"]
    H --> G
    D --> I["manifest_xml"]
    G --> I
    I --> J["axml_to_xml"]
    J --> K["parse_facts"]
    K --> L["ManifestFacts (Package, Launcher, SDKs)"]
```
Sources: `crates/ddc-cli/src/manifest.rs:1-173()`

---

## 4. High-Level Integration: `mainactivity` and `res` Commands
The parsing primitives defined in `axml.rs`, `arsc.rs`, and `manifest.rs` are exposed via top-level CLI workflows in `ddc-cli`.
- The `mainactivity` command utilizes `manifest_xml()` and `parse_facts()` to identify the primary entry point activity for an application package.
- The `res` command coordinates resource table resolution with manifest attributes to dump or query localized application strings and metadata.

Sources: `crates/ddc-cli/src/manifest.rs:80-85()`, `crates/ddc-cli/src/arsc.rs:75-78()`

---

# Page: Localization (lang.rs)

# Localization (lang.rs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/lang.rs](crates/ddc-cli/src/lang.rs)
- [crates/ddc-cli/tests/xapk.rs](crates/ddc-cli/tests/xapk.rs)
- [docs/zh-CN/cli.md](docs/zh-CN/cli.md)

</details>



## Purpose and Scope

The localization layer, implemented in `crates/ddc-cli/src/lang.rs`, provides lightweight bilingual message support for the `ddc` command-line interface. It handles environment variable inspection to determine whether the user prefers Chinese (`Lang::Zh`) or English (`Lang::En`), caches the decision process process-wide using `OnceLock`, and exposes macros (`bi!` and `bif!`) for clean static string selection and formatted message generation [crates/ddc-cli/src/lang.rs:1-71]().

Sources:
- `crates/ddc-cli/src/lang.rs` [crates/ddc-cli/src/lang.rs:1-71]()

---

## Environment Variable Resolution Logic (`Lang::detect`)

The language resolution algorithm inspects environment variables in a strict hierarchical order. The function `Lang::detect()` iterates through the following environment variables [crates/ddc-cli/src/lang.rs:15-29]():

1. `DDC_LANG` (explicit user override)
2. `LC_ALL`
3. `LC_MESSAGES`
4. `LANG`

For each variable present in the environment, its value is converted to lowercase ASCII [crates/ddc-cli/src/lang.rs:18](). 
- If the value begins with `zh` (e.g., `zh`, `zh_CN`, `zh_TW`), language detection immediately returns `Lang::Zh` [crates/ddc-cli/src/lang.rs:19-21]().
- If the variable being evaluated is `DDC_LANG` and its value starts with `en`, it acts as an explicit override, short-circuiting to `Lang::En` even if subsequent variables like `LANG` specify Chinese [crates/ddc-cli/src/lang.rs:22-26]().
- If no matching environment variables are found, the system defaults to `Lang::En` [crates/ddc-cli/src/lang.rs:28]().

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["DDC_LANG=zh"]
        B["LC_ALL=zh_CN.UTF-8"]
        C["LANG=en_US.UTF-8"]
        D["DDC_LANG=en"]
    end

    subgraph "Code Entity Space"
        E[Lang::detect]
        F[Lang::Zh]
        G[Lang::En]
    end

    A -->|"std::env::var"| E
    B -->|"std::env::var"| E
    C -->|"std::env::var"| E
    D -->|"std::env::var"| E

    E -->|"v.starts_with('zh')"| F
    E -->|"DDC_LANG=en starts_with('en')"| G
    E -->|"Fallback default"| G
```

Sources:
- `crates/ddc-cli/src/lang.rs` [crates/ddc-cli/src/lang.rs:15-30]()
- `docs/zh-CN/cli.md` [docs/zh-CN/cli.md:15-25]()

---

## Process-Wide Caching and Accessors (`lang()` and `pick()`)

To avoid redundant environment lookups across CLI execution, the resolved `Lang` value is cached via a process-wide `OnceLock` inside the `lang()` function [crates/ddc-cli/src/lang.rs:32-36]().

```rust
pub(crate) fn lang() -> Lang {
    static LANG: OnceLock<Lang> = OnceLock::new();
    *LANG.get_or_init(Lang::detect)
}
```

The `pick()` helper function accepts an English `&'static str` and a Chinese `&'static str`, returning the correct reference based on the active `Lang` state [crates/ddc-cli/src/lang.rs:38-44]():

```rust
pub(crate) fn pick(en: &'static str, zh: &'static str) -> &'static str {
    match lang() {
        Lang::En => en,
        Lang::Zh => zh,
    }
}
```

### Data Flow for Message Resolution

```mermaid
graph TD
    subgraph "Execution Flow"
        H[cli_entrypoint] -->|"Calls"| I[lang::lang]
        I -->|"OnceLock get_or_init"| J[Lang::detect]
        J -->|"Evaluates env vars"| K{Lang Variant}
        K -->|Lang::En| L[Lang::pick]
        K -->|Lang::Zh| L[Lang::pick]
        L -->|"Returns static str"| M[Formatted Output]
    end
```

Sources:
- `crates/ddc-cli/src/lang.rs` [crates/ddc-cli/src/lang.rs:32-44]()

---

## Bilingual Macros (`bi!` and `bif!`)

To keep call sites concise, `lang.rs` defines two macro wrappers:

- `bi!`: Selects between two literal strings without formatting [crates/ddc-cli/src/lang.rs:47-51]().
- `bif!`: Performs runtime formatting (`format!`) using either the English or Chinese format string template depending on the resolved language [crates/ddc-cli/src/lang.rs:58-68]().

```rust
macro_rules! bi {
    ($en:expr, $zh:expr) => {
        $crate::lang::pick($en, $zh)
    };
}
```

When argument orders differ between English and Chinese sentences, positional arguments (such as `{0}` and `{1}`) can be utilized within the format strings passed to `bif!` [crates/ddc-cli/src/lang.rs:54-55]().

Sources:
- `crates/ddc-cli/src/lang.rs` [crates/ddc-cli/src/lang.rs:46-71]()

---

# Page: DEX Parsing Layer (ddc-dex)

# DEX Parsing Layer (ddc-dex)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/ctx.rs](crates/ddc-dec/src/ctx.rs)
- [crates/ddc-dex/src/file.rs](crates/ddc-dex/src/file.rs)
- [crates/ddc-dex/src/lib.rs](crates/ddc-dex/src/lib.rs)

</details>



## Purpose and Scope
The `ddc-dex` crate provides a pure, allocation-light, read-only parsing layer for Dalvik Executable (`.dex`) files [crates/ddc-dex/src/lib.rs:1-11](). It transforms raw binary images into structured index tables, class definitions, and decoded instruction streams without panicking on malformed inputs, degrading gracefully to sentinels like `NO_INDEX` or `None` [crates/ddc-dex/src/file.rs:9-11,74-78]() [crates/ddc-dex/src/lib.rs:9-11]().

As a parent page, this section outlines the high-level architecture of `ddc-dex`. Detailed technical specifications for individual subsystems are maintained in the child pages.

Sources: `crates/ddc-dex/src/lib.rs:1-25`, `crates/ddc-dex/src/file.rs:9-11,74-78`

---

## DEX Parsing Architecture

The following diagram bridges the high-level parsing concepts of the DEX format to their concrete implementations within the codebase modules and structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Header["DEX Header & Validation"]
        StringPool["String & Type Pools"]
        MethodField["Method & Field Identifiers"]
        ClassDefs["Class Definitions & Data"]
        CodeStreams["Dalvik Bytecode & Try-Catch"]
    end

    subgraph "Code Entity Space"
        Parser["DexFile::parse() \n crates/ddc-dex/src/file.rs"]
        StrStorage["Vec<Arc<str>> \n crates/ddc-dex/src/file.rs"]
        IdTables["ProtoId, FieldId, MethodId \n crates/ddc-dex/src/file.rs"]
        ClassStruct["ClassDef, ClassData \n crates/ddc-dex/src/file.rs"]
        Decoder["insn::decode() & CodeItem \n crates/ddc-dex/src/code.rs"]
    end

    Header --> Parser
    StringPool --> StrStorage
    MethodField --> IdTables
    ClassDefs --> ClassStruct
    CodeStreams --> Decoder
```
Sources: `crates/ddc-dex/src/file.rs:1-117`, `crates/ddc-dex/src/lib.rs:1-25`

---

## 3.1 DEX File Format and Pools

The `DexFile` structure parses the DEX header, validates magic numbers (supporting versions `035` and `037` through `041`), and reads identifier tables eagerly [crates/ddc-dex/src/file.rs:74-192](). To avoid repeated heap allocations and lock contention during decompiler passes, strings are interned into shared `Arc<str>` slices, method descriptors are pre-formatted, and parameter type-id lists (`proto_tys`) are resolved once at initialization [crates/ddc-dex/src/file.rs:89-106]().

For deep technical details on section offsets, pool resolution, and memory retirement policies, see [DEX File Format and Pools](#3.1).

Sources: `crates/ddc-dex/src/file.rs:74-192`

---

## 3.2 Instruction Decoding and Code Items

Dalvik bytecode instructions are decoded via `insn.rs`, which handles all instruction formats and payload pseudo-instructions (such as switch and fill-array data payloads) [crates/ddc-dex/src/lib.rs:6-7](). Associated code items, register counts, and try-catch exception handler tables are parsed on-demand via `code.rs`, backed by low-level binary stream primitives in `reader.rs` [crates/ddc-dex/src/lib.rs:4,14-16]().

For detailed breakdowns of opcode formats, try-item parsing logic, and annotation parsing, see [Instruction Decoding and Code Items](#3.2).

Sources: `crates/ddc-dex/src/lib.rs:1-17`

---

## Data Flow and Execution Path

The pipeline from raw byte buffers to executable decompiler inputs flows through specific parser components and cursors.

```mermaid
graph LR
    Bytes["Vec<u8> Image"] -->|parse()| DF["DexFile \n crates/ddc-dex/src/file.rs"]
    DF -->|lazy expansion| CD["ClassData \n crates/ddc-dex/src/file.rs"]
    CD -->|code_off| CI["CodeItem \n crates/ddc-dex/src/code.rs"]
    CI -->|bytecode slice| INS["insn::decode() \n crates/ddc-dex/src/insn.rs"]
    INS -->|IR Translation| DEC["ddc-dec Lifter"]
```
Sources: `crates/ddc-dex/src/file.rs:74-88`, `crates/ddc-dex/src/lib.rs:1-17`

---

# Page: DEX File Format and Pools

# DEX File Format and Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/ctx.rs](crates/ddc-dec/src/ctx.rs)
- [crates/ddc-dex/src/file.rs](crates/ddc-dex/src/file.rs)
- [crates/ddc-dex/src/insn.rs](crates/ddc-dex/src/insn.rs)
- [crates/ddc-dex/src/reader.rs](crates/ddc-dex/src/reader.rs)

</details>



## Purpose and Scope
This page details the implementation of the DEX file parsing layer in `ddc-dex`, specifically focusing on container header validation, primitive binary reading, MUTF-8 string decoding, and the in-memory pool structures (`DexFile`, `ProtoId`, `FieldId`, `MethodId`, `ClassDef`, and associated indices). It explains how raw byte buffers are parsed eagerly into optimized index tables and shared-reference string tables while deferring expensive body materialization.

Sources: `[crates/ddc-dex/src/file.rs:1-117]()`, `[crates/ddc-dex/src/reader.rs:1-10]`

---

## DEX Header Parsing and Validation

The entry point for parsing a raw DEX byte vector is `DexFile::parse` [crates/ddc-dex/src/file.rs:151-192](). The parser first performs safety checks on the image size and verifies the magic header bytes (`dex\n000`), supported version strings (`035`, `037`, `038`, `039`, `040`, `041`), and the endianness tag (`0x12345678`) [crates/ddc-dex/src/file.rs:152-170]().

```mermaid
graph TD
    A["RawBytes(Vec<u8>)"] --> B["DexFile::parse"]
    B --> C{Size >= 0x70?}
    C -- No --> D[Err:file_too_small]
    C -- Yes --> E{Magic == dex\\n0xx?}
    E -- No --> F[Err:not_a_dex]
    E -- Yes --> G{Endian == 0x12345678?}
    G -- No --> H[Err:unexpected_endian]
    G -- Yes --> I["Extract Header Offsets & Sizes"]
    I --> J["Parse String, Type, Proto, Field, Method IDs"]
    J --> K["Build DexFile Struct"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: DEX Parsing and Validation Pipeline (`DexFile::parse`)*

Sources: `[crates/ddc-dex/src/file.rs:151-192]()`

---

## Reader Primitives and MUTF-8 String Table

Byte extraction and primitive integer parsing are handled by `Cursor<'a>` in `crates/ddc-dex/src/reader.rs` [crates/ddc-dex/src/reader.rs:3-7](). The cursor provides bounded little-endian reads for unsigned and signed integers (`u1`, `u2`, `u4`, `s4`, `u8v`) as well as LEB128 variants (`read_uleb128`, `read_sleb128`, `read_uleb128p1`) [crates/ddc-dex/src/reader.rs:31-103]().

MUTF-8 (Modified UTF-8) strings are decoded via `Cursor::read_mutf8` [crates/ddc-dex/src/reader.rs:105-190](). To optimize the performance of parsing large DEX files, `read_mutf8` includes an ASCII fast path that checks for pure-ASCII sequences terminated by a null byte, decoding them directly using `std::str::from_utf8_unchecked` [crates/ddc-dex/src/reader.rs:112-118](). Multi-byte sequences, surrogate pairs, and invalid encodings are processed via a robust fallback state machine that maps malformed sequences to replacement characters (`\u{fffd}`) rather than failing outright [crates/ddc-dex/src/reader.rs:122-189]().

```mermaid
graph TD
    A["Cursor::read_mutf8"] --> B{ASCII Fast Path Match?}
    B -- Yes --> C["std::str::from_utf8_unchecked"]
    B -- No --> D["MUTF-8 Byte State Machine"]
    D --> E{1-byte / 2-byte / 3-byte / Surrogate Pair?}
    E --> F["Push to String Buffer"]
    F --> G["Arc<str> Allocation in DexFile"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: String Table Decoding Flow (`Cursor::read_mutf8` to `Arc<str>`) *

Sources: `[crates/ddc-dex/src/reader.rs:1-190]`, `[crates/ddc-dex/src/file.rs:89-93]()`

---

## Pool and ID Structures

`DexFile` maintains pooled representations for identifiers and metadata tables. Rather than allocating heap memory for strings repeatedly across methods, the string table is stored as a vector of shared `Arc<str>` slices [crates/ddc-dex/src/file.rs:89-93](). 

Key structural items stored in `DexFile` include:
- `ProtoId`: References the shorty descriptor string index (`shorty_idx`), return type index (`return_type_idx`), and parameter type list offset (`parameters_off`) [crates/ddc-dex/src/file.rs:13-20]().
- `FieldId` and `MethodId`: Map class, type/proto, and name indices [crates/ddc-dex/src/file.rs:22-34]().
- `ClassDef`: Represents `class_def_item` entries containing access flags, superclass indices, interface offsets, and class data offsets [crates/ddc-dex/src/file.rs:36-48]().
- Precomputed `proto_tys` (boxed slices of parameter type IDs) and `proto_descs` (formatted `Arc<str>` method descriptors) to avoid repetitive parsing bottlenecks during invocation decoding [crates/ddc-dex/src/file.rs:97-106]().
- DEX 037+ extensions including `method_handles` (`MethodHandleItem`) and `call_sites` (`CallSiteInfo`) [crates/ddc-dex/src/file.rs:113-142]().

Index sentinels such as `NO_INDEX` (`0xffff_ffff`) are used to represent absent or null references [crates/ddc-dex/src/file.rs:9-10]().

Sources: `[crates/ddc-dex/src/file.rs:1-142]()`

---

# Page: Instruction Decoding and Code Items

# Instruction Decoding and Code Items

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/axml.rs](crates/ddc-cli/src/axml.rs)
- [crates/ddc-dec/src/cfg.rs](crates/ddc-dec/src/cfg.rs)
- [crates/ddc-dex/src/annotations.rs](crates/ddc-dex/src/annotations.rs)
- [crates/ddc-dex/src/code.rs](crates/ddc-dex/src/code.rs)
- [crates/ddc-dex/src/insn.rs](crates/ddc-dex/src/insn.rs)
- [crates/ddc-dex/src/reader.rs](crates/ddc-dex/src/reader.rs)

</details>



## Purpose and Scope

This page details the implementation of instruction decoding, code structure parsing, low-level binary reading primitives, and annotation processing within the `ddc-dex` crate. It covers how raw bytecode and metadata are transformed into structured Rust representations ready for control flow graph (CFG) construction and decompilation. The components described herein include `reader.rs` (binary cursor and variable-length integer decoding), `insn.rs` (Dalvik opcode semantics and payload handling), `code.rs` (`code_item` parsing, register frame sizing, and exception catch tables), and `annotations.rs` (`encoded_value` hierarchies and class nesting metadata).

Sources: `crates/ddc-dex/src/reader.rs:1-191`(), `crates/ddc-dex/src/insn.rs:1-288`(), `crates/ddc-dex/src/code.rs:1-145`(), `crates/ddc-dex/src/annotations.rs:1-197`()

---

## 1. Binary Reader Primitives (`reader.rs`)

The `Cursor<'a>` struct provides a bounds-checked, little-endian zero-copy reader operating over raw DEX byte slices (`&'a [u8]`). It handles primitive integer types (`u1`, `u2`, `u4`, `s4`, `u8v`), variable-length unsigned and signed LEB128 integers (`read_uleb128`, `read_sleb128`, `read_uleb128p1`), and modified UTF-8 (MUTF-8) string decoding.

```rust
pub struct Cursor<'a> {
    pub data: &'a [u8],
    pub pos: usize,
}
```

The MUTF-8 string decoder (`Cursor::read_mutf8`) features an ASCII fast-path that scans for NUL terminators using standard slice indexing and `str::from_utf8_unchecked` when the sequence is purely ASCII. Non-ASCII or multi-byte sequences fall back to a per-byte state machine that handles 2-byte, 3-byte, and surrogate-pair 6-byte encodings, gracefully degrading corrupt byte sequences to `U+FFFD` (`\u{fffd}`) rather than failing file parsing.

```mermaid
graph TD
    A["Cursor::read_mutf8"] --> B{{"ASCII Fast Path Check"}}
    B -- "Pure ASCII & NUL" --> C["unsafe { str::from_utf8_unchecked }"]
    B -- "Multi-byte / Non-ASCII" --> D["Byte-by-Byte State Machine"]
    D --> E{{"Match Byte Header"}}
    E -- "0x00" --> F["Terminate String"]
    E -- "0x01..=0x7f" --> G["Push ASCII Char"]
    E -- "0xc0..=0xdf" --> H["Decode 2-Byte Sequence"]
    E -- "0xe0..=0xef" --> I["Decode 3-Byte / Surrogate Pair"]
    E -- "Other" --> J["Push U+FFFD Fallback"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Binary reader pipeline mapping string decoding decisions in `crates/ddc-dex/src/reader.rs`.*

Sources: `crates/ddc-dex/src/reader.rs:3-191`()

---

## 2. Dalvik Instruction Decoding (`insn.rs`)

Dalvik instructions are decoded from 16-bit code unit streams. The `InsnKind` enum captures the complete semantic space of Dalvik bytecode—ranging from simple register moves (`Move`, `MoveResult`) and arithmetic operations (`ArithOp`, `Bin`, `BinLit`) to object allocation (`NewInstance`, `NewArray`), field/array access (`IGet`, `IPut`, `AGet`, `APut`), method invocations (`Invoke`, `InvokeKind`, `InvokeCustom`), and branch/switch control flow.

Payload pseudo-instructions (`packed-switch`, `sparse-switch`, `fill-array-data`) are parsed out-of-line into a side map (`Payload`), allowing linear instruction decoding to cleanly skip payload bodies.

```rust
pub struct Insn {
    pub pc: u32,
    pub size: u32,
    pub op: u8,
    pub kind: InsnKind,
}
```

Instructions provide metadata queries such as `is_branch()` to identify unconditional/conditional jumps and switch statements, and `is_terminator()` to flag control-flow exits (`ReturnVoid`, `Return`, `Throw`).

```mermaid
graph TD
    A["decode_all"] --> B["Iterate 16-bit Code Units"]
    B --> C{{"Is Payload Pseudo-Instruction?"}}
    C -- "Yes" --> D["Parse Payload Body into Payload Side Map"]
    C -- "No" --> E["Decode Opcode into InsnKind"]
    E --> F["Populate Insn Struct (pc, size, op, kind)"]
    F --> G["Evaluate Insn::is_branch & Insn::is_terminator"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Instruction decoding and payload separation flow in `crates/ddc-dex/src/insn.rs`.*

Sources: `crates/ddc-dex/src/insn.rs:1-288`(), `crates/ddc-dex/src/code.rs:59-59`()

---

## 3. Code Items and Exception Handling (`code.rs`)

A DEX `code_item` defines the local register frame, instruction stream, payload map, exception try regions, and catch handlers for a method. 

```rust
pub struct CodeItem {
    pub registers_size: u16,
    pub ins_size: u16,
    pub outs_size: u16,
    pub debug_info_off: u32,
    pub insns: Vec<Insn>,
    pub payloads: HashMap<u32, Payload>,
    pub tries: Vec<TryItem>,
    pub handlers: Vec<CatchHandler>,
}
```

The parsing routine (`CodeItem::parse`) reads frame parameters (`registers_size`, `ins_size`, `outs_size`), delegates bytecode stream decoding to `decode_all`, handles 4-byte alignment padding before try tables, and parses `encoded_catch_handler_list` structures. Handler offsets are resolved across different DEX writer conventions (offsets measured from the list start versus the start of handlers) to guarantee valid mapping into `CatchHandler` vectors.

Sources: `crates/ddc-dex/src/code.rs:30-119`(), `crates/ddc-dex/src/code.rs:121-139`()

---

## 4. Annotations and Encoded Values (`annotations.rs`)

Metadata structures, class attributes, static field initializers, and inner class relationships are parsed using `crates/ddc-dex/src/annotations.rs`. The `EncodedValue` enum models typed constants embedded in annotations or static arrays:

```rust
pub enum EncodedValue {
    Byte(i8),
    Short(i16),
    Char(u16),
    Int(i32),
    Long(i64),
    Float(f32),
    Double(f64),
    MethodType(u32),
    MethodHandle(u32),
    String(u32),
    Type(u32),
    Field(u32),
    Method(u32),
    Enum(u32),
    Array(Vec<EncodedValue>),
    Annotation(EncodedAnnotation),
    Null,
    Boolean(bool),
}
```

Class nesting annotations (`EnclosingClass`, `InnerClass`, `EnclosingMethod`, `MemberClasses`) are extracted via `read_class_annotations` and summarized into a `NestingInfo` struct to reconstruct class hierarchies during decompiler passes.

```mermaid
graph TD
    A["CodeItem::parse"] --> B["Cursor::at(data, off)"]
    B --> C["Read Registers and Frame Sizes"]
    C --> D["Decode Instructions & Payloads (decode_all)"]
    D --> E["Align & Parse TryItem Table"]
    E --> F["Parse encoded_catch_handler_list"]
    F --> G["Resolve Handler Byte Offsets"]
    G --> H["Construct CodeItem"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Code item parsing and exception table resolution pipeline in `crates/ddc-dex/src/code.rs`.*

Sources: `crates/ddc-dex/src/annotations.rs:1-197`(), `crates/ddc-dex/src/code.rs:46-119`()

---

# Page: Decompiler Engine (ddc-dec)

# Decompiler Engine (ddc-dec)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/lib.rs](crates/ddc-dec/src/lib.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/optimization.md](docs/optimization.md)
- [docs/zh-CN/architecture.md](docs/zh-CN/architecture.md)
- [docs/zh-CN/optimization.md](docs/zh-CN/optimization.md)

</details>



The `ddc-dec` crate serves as the core DEX-to-Java decompiler front-end, operating on top of the machine-neutral `jdc-core` structuring and emission engine [docs/architecture.md:5-7](). It translates Dalvik bytecode units into a control-flow graph (CFG), lifts instructions into an intermediate representation (IR), applies register dataflow and refinement passes, and emits structured Java source code.

```mermaid
graph TD
    sub-topic "Pipeline Flow"
    A["DexFile"] --> B["crates/ddc-dec/src/lift.rs"]
    B --> C["crates/ddc-dec/src/cfg.rs"]
    C --> D["crates/ddc-dec/src/method.rs"]
    D --> E["jdc-core"]
    E --> F["crates/ddc-dec/src/passes.rs"]
    F --> G["crates/ddc-dec/src/classdec.rs"]
```
Sources: [crates/ddc-dec/src/lib.rs:1-17](), [docs/architecture.md:5-19]()

---

## 4.1 Method Decompilation Pipeline

The method decompilation pipeline manages the translation of individual method bodies from raw Dalvik instructions into structured AST nodes. It orchestrates CFG construction, fixpoint register dataflow analysis, phi node insertion, and integration with `jdc-core`'s SESE (Single-Entry Single-Exit) region structuring. It also handles telemetry and bounded execution timeouts for pathological methods.

For details, see [Method Decompilation Pipeline](#4.1).

Sources: [docs/architecture.md:36-51](), [docs/optimization.md:40-46]()

---

## 4.2 Instruction Lifting and IR

The instruction lifter translates Dalvik opcodes into typed expressions and statements via `crates/ddc-dec/src/lift.rs`. The register file is modeled using value views such as `Live`, `Pending`, and `PendingCall`. This module also handles advanced machine idioms including constructor folding (`new-instance` combined with `invoke-direct <init>`), statement-chained `StringBuilder.append` optimization, and array filling operations, resolving type contexts via `crates/ddc-dec/src/ctx.rs`.

For details, see [Instruction Lifting and IR](#4.2).

Sources: [crates/ddc-dec/src/lib.rs:12-13](), [docs/architecture.md:38-45]()

---

## 4.3 Refinement Passes

Once the core statements are structured, a series of refinement passes defined in `crates/ddc-dec/src/passes.rs` clean up the IR. These passes handle catch-parameter binding, ternary folding, `StringBuilder` chain collapsing into binary `+` concatenations, `synchronized` block recovery from monitor patterns, copy-forward optimizations, evidence-driven type inference, and null-check elision.

For details, see [Refinement Passes](#4.3).

Sources: [crates/ddc-dec/src/lib.rs:15](), [docs/architecture.md:52-59]()

---

## 4.4 Class Emission and Java Name Sanitization

Class-level rendering is handled by `crates/ddc-dec/src/classdec.rs`, which processes class headers, modifiers, fields with static initializers, method signatures, and nested member classes. It manages anonymous, local, and lambda classes, guards against re-entrant monitors via `PendingMonitor`, and sanitizes identifiers to valid Java names using `java_ident`.

For details, see [Class Emission and Java Name Sanitization](#4.4).

Sources: [crates/ddc-dec/src/lib.rs:9](), [docs/architecture.md:63-65]()

---

## 4.5 Platform Symbols and IntDef Rendering

To improve decompiled code readability, `crates/ddc-dec/src/platform.rs` manages platform symbol tables and Android annotation mappings such as `IntDef` constants. Symbol tables are generated via scripts such as `scripts/gen-platform-symbols.sh` and can be overridden via command-line options.

For details, see [Platform Symbols and IntDef Rendering](#4.5).

Sources: [crates/ddc-dec/src/lib.rs:16]()

---

# Page: Method Decompilation Pipeline

# Method Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/src/axml.rs](crates/ddc-cli/src/axml.rs)
- [crates/ddc-dec/src/cfg.rs](crates/ddc-dec/src/cfg.rs)
- [crates/ddc-dec/src/lift.rs](crates/ddc-dec/src/lift.rs)
- [crates/ddc-dec/src/method.rs](crates/ddc-dec/src/method.rs)
- [crates/ddc-dex/src/annotations.rs](crates/ddc-dex/src/annotations.rs)

</details>



## Purpose and Scope
This page details the per-method decompilation pipeline in `ddc-dec`, which transforms raw Dalvik bytecode units into structured Java statements. The pipeline bridges low-level register-machine semantics and high-level abstract syntax trees (ASTs) via Control Flow Graph (CFG) construction, expression lifting with fixpoint register dataflow, phi-node materialization, and integration with the `jdc-core` structuring engine `[crates/ddc-dec/src/method.rs:1-42]`.

---

## 1. Method Decompilation Entrypoint and Pipeline Flow
The entrypoint for decompiling an individual method is `decompile_method`, located in `crates/ddc-dec/src/method.rs` [crates/ddc-dec/src/method.rs:38-42](). It validates whether a method is abstract or native, fetches its code item from the DEX image, initializes parameter variables, builds a control flow graph, runs a register state fixpoint analysis, and delegates high-level control-flow structuring to `jdc-core` [crates/ddc-dec/src/method.rs:44-90]().

```mermaid
graph TD
    A["decompile_method"] --> B["DexCfg::build"]
    B --> C["entry_regs"]
    C --> D["Fixpoint Worklist Loop"]
    D --> E["reverse_postorder"]
    E --> F["Structurer::structure"]
    F --> G["MethodBody"]

    subcode1["crates/ddc-dec/src/method.rs"]
    subcode2["crates/ddc-dec/src/cfg.rs"]
    subcode3["crates/ddc-dec/src/lift.rs"]
```
Sources: `crates/ddc-dec/src/method.rs:38-98](), [crates/ddc-dec/src/cfg.rs:61-117]()`

---

## 2. Control Flow Graph (CFG) Construction (`DexCfg`)
CFG construction is handled by `DexCfg::build` in `crates/ddc-dec/src/cfg.rs` [crates/ddc-dec/src/cfg.rs:61-62](). To avoid expensive deep-cloning of instructions for every basic block, the CFG takes ownership of the instruction stream (`code.insns`) via `std::mem::take`, converting blocks into lightweight index ranges (`ins_lo..ins_hi`) referencing a shared linear instruction vector [crates/ddc-dec/src/cfg.rs:61-64]().

### Leader Selection and Block Boundaries
1. **Branch Instructions**: Any instruction target or fall-through following a branch (`ins.is_branch()`) introduces a leader [crates/ddc-dec/src/cfg.rs:66-75]().
2. **Try-Catch Boundaries**: Exception table ranges (`code.tries`) mark try entry and exit pcs as basic block leaders [crates/ddc-dec/src/cfg.rs:77-111]().
3. **Handler Entries**: Catch blocks (`h.catches` and `h.catch_all`) establish entry leaders for exception-handling paths [crates/ddc-dec/src/cfg.rs:87-110]().

Sources: `crates/ddc-dec/src/cfg.rs:1-152]()`

---

## 3. Register-Machine Expression Lifting and State (`Lifter`)
Dalvik instructions are translated into `jdc-core` expressions and statements by the `Lifter` engine defined in `crates/ddc-dec/src/lift.rs` [crates/ddc-dec/src/lift.rs:1-81](). 

### Register Value Views (`Reg`)
The register file is modeled via per-register `Reg` views to track whether a register contains a materialized local variable, a deferred expression, or a pending method call [crates/ddc-dec/src/lift.rs:1-18]():

```mermaid
graph TD
    R["Reg Enum State"] --> L["Reg::Live(v)"]
    R --> P["Reg::Pending(e)"]
    R --> PC["Reg::PendingCall(e)"]
    R --> WH["Reg::WideHi"]
    R --> U["Reg::Undef"]

    subcode1["crates/ddc-dec/src/lift.rs"]
```
Sources: `crates/ddc-dec/src/lift.rs:121-130()`

- `Reg::Live(v)`: The register references local variable `v`, whose defining statement has already been emitted [crates/ddc-dec/src/lift.rs:3-6]().
- `Reg::Pending(e)`: The register holds a deferred expression `e` whose store is delayed to allow expression nesting [crates/ddc-dec/src/lift.rs:7-8]().
- `Reg::PendingCall(e)`: Holds an unconsumed invoke or `filled-new-array` result expression that must be consumed exactly once [crates/ddc-dec/src/lift.rs:9-12]().
- `Reg::WideHi`: Represents the high half of a 64-bit `long` or `double` register pair [crates/ddc-dec/src/lift.rs:13]().

### Method Feature Flags (`MethodFlags`)
To avoid full-tree traversal overhead on methods that do not use specific language constructs, `MethodFlags` tracks inexpensive bitflags (such as string builder optimizations, monitors, and comparisons) OR-merged during block lifting [crates/ddc-dec/src/lift.rs:32-66]().

Sources: `crates/ddc-dec/src/lift.rs:1-138]()`

---

## 4. Fixpoint Dataflow and Merge Phis
Because control flow merges can combine differing register states from multiple incoming basic blocks, `decompile_method` runs a worklist fixpoint algorithm [crates/ddc-dec/src/method.rs:122-172](). 

To prevent cascading re-lifts and explosive performance degradation on obfuscated inputs (such as large switch cascades or R8-merged classes), ddc uses version stamps (`ver` and `built_ver`) [crates/ddc-dec/src/method.rs:132-172](). A basic block is only rebuilt if the out-state version of its incoming predecessor blocks has changed [crates/ddc-dec/src/method.rs:166-172]().

```rust
// Version-stamped block rebuild check sketch in crates/ddc-dec/src/method.rs
let mut ver: Vec<u64> = vec![0; n];
let mut built_ver: Vec<u64> = vec![u64::MAX; n];
```
Sources: `crates/ddc-dec/src/method.rs:122-172]()`

---

## 5. Structuring, Tree Guards, and Telemetry
Once basic blocks are lifted into IR statements and block results, the pipeline builds a core control-flow representation using `reverse_postorder` and hands control to the `Structurer` engine from `jdc-core` [crates/ddc-dec/src/method.rs:86-98]().

### Safeguards and Pathological Inputs
- **Size Limits**: To protect against excessive memory and CPU consumption from heavily obfuscated or auto-generated code, methods exceeding 30,000 instructions or 8,000 basic blocks trigger an early bailout, returning a stub body containing a telemetry warning comment [crates/ddc-dec/src/method.rs:74-84]().
- **Exception Handlers**: Handler entry blocks approximate their entry register states by snapshotting and inheriting values from corresponding try-entry blocks [crates/ddc-dec/src/method.rs:102-120]().

Sources: `crates/ddc-dec/src/method.rs:38-120], [crates/ddc-dec/src/lift.rs:1-81]()`

---

# Page: Instruction Lifting and IR

# Instruction Lifting and IR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/ctx.rs](crates/ddc-dec/src/ctx.rs)
- [crates/ddc-dec/src/lift.rs](crates/ddc-dec/src/lift.rs)
- [crates/ddc-dex/src/file.rs](crates/ddc-dex/src/file.rs)

</details>



The purpose of this page is to document the translation of Dalvik register-machine instructions into the expression and statement IR of `jdc-core`, managed by `crates/ddc-dec/src/lift.rs`, along with the context resolution infrastructure implemented in `crates/ddc-dec/src/ctx.rs`.

---

## 1. Register-Machine Expression Lifting (`lift.rs`)

Dalvik bytecode operates on a flat register file (`v0`, `v1`, etc.). The decompiler lifts these register operations into structured, expression-oriented intermediate representation (IR) used by `jdc-core`. 

The register file is modeled as per-register *views* of values via the `Reg` enum [crates/ddc-dec/src/lift.rs:122-129]():
* `Reg::Live(v)` — The register equals local `v`, whose defining statement was already emitted (SSA-ish: materialization allocates a fresh variable, preventing stale references).
* `Reg::Pending(e)` — The register holds expression `e`, whose store is deferred so consumers can nest it inline (e.g., `return a + b`).
* `Reg::PendingCall(e)` — The value of a just-executed invoke or `filled-new-array` whose statement has not been emitted yet. It is consumed exactly once (as a materialization, terminator term, or discarded-value statement) and is never duplicated.
* `Reg::WideHi` — The high half of a 64-bit `J` (long) or `D` (double) register pair.
* `Reg::Undef` — Uninitialized or unassigned register state.

At block exits, terminators are constructed first (as terminators may carry pending call expressions like `return foo();`), then unconsumed calls become statements and impure pending expressions materialize [crates/ddc-dec/src/lift.rs:15-18]().

### Diagram: Lifting Architecture

Title: "Dalvik to IR Lifting Pipeline"
```mermaid
graph TD
    A["InsnKind"] -->| "src_regs" | B["lift.rs"]
    B --> C["Reg::Pending(Expr)"]
    B --> D["Reg::Live(u32)"]
    B --> E["Reg::PendingCall(Expr)"]
    C --> F["jdc-core Stmt/Expr"]
    E --> F
    D --> F
```
Sources: `crates/ddc-dec/src/lift.rs:1-185`

---

## 2. Method Environment and Feature Gating (`MethodEnv`, `MethodFlags`)

Every method translation context is anchored by a `MethodEnv` structure, which bridges raw DEX structures (`DexFile`, `CodeItem`) with high-level descriptor parsing [crates/ddc-dec/src/lift.rs:68-81]().

### Method Environment Facilities
* `MethodEnv::type_name` resolves type index lookups from the DEX file [crates/ddc-dec/src/lift.rs:84-86]().
* `MethodEnv::field_ref` unpacks field identifiers into class name, field name, and `JavaType` [crates/ddc-dec/src/lift.rs:90-97]().
* `MethodEnv::method_ref` extracts method targets and parses method descriptors using `parse_method_descriptor` [crates/ddc-dec/src/lift.rs:98-118]().

### Method Flags
To avoid expensive full-tree analysis passes during refinement, the lifter accumulates cheap per-method feature flags via `MethodFlags` [crates/ddc-dec/src/lift.rs:32-66]():
* `MethodFlags::SB` (`SB: u8 = 1`) tracks string builder operations.
* `MethodFlags::MONITOR` (`MONITOR: u8 = 2`) tracks synchronization monitor enter/exit instructions.
* `MethodFlags::CMP` (`CMP: u8 = 4`) tracks comparison operations.

```rust
// Example representation of MethodFlags bitmask operations
let flags = MethodFlags::none().with_sb().with_monitor();
if flags.has_sb() {
    // Trigger string builder folding pass
}
```

Sources: `crates/ddc-dec/src/lift.rs:32-119`

---

## 3. Front-End Context Resolution (`ctx.rs`)

The `DexCtx` struct implements the `jdc_core::Ctx` trait, answering semantic queries about class metadata using the pooled DEX class table (`DexPool` and `PoolClass`) [crates/ddc-dec/src/ctx.rs:17-21](). Because generics are absent in DEX bytecode (erased during compilation), generic-aware queries return default or unknown values, allowing the core structurer to degrade gracefully [crates/ddc-dec/src/ctx.rs:3-5]().

### Metadata Resolution Features
* **Access Flag Translation**: `DexCtx::class_access_flags` maps Dalvik access flags (`ACC_PUBLIC`, `ACC_FINAL`, `ACC_INTERFACE`, `ACC_SYNTHETIC`, etc.) to `ClassAccessFlags` [crates/ddc-dec/src/ctx.rs:36-64]().
* **Nested Class Hierarchy (`Family`)**: `DexCtx::family` builds a BFS queue over `$`-delimited class names, resolving inner classes, anonymous classes, local classes, and lambda wrappers [crates/ddc-dec/src/ctx.rs:83-134]().
* **Subtyping and Inheritance**: `DexCtx::is_subtype_of`, `DexCtx::super_name`, and `DexCtx::class_bases` query inheritance relationships via the underlying `DexPool` [crates/ddc-dec/src/ctx.rs:151-203]().

### Diagram: Context Resolution Flow

Title: "DexCtx Metadata Resolution Flow"
```mermaid
graph TD
    A["jdc-core Ctx Query"] --> B["DexCtx::class_name"]
    A --> C["DexCtx::family"]
    A --> D["DexCtx::is_subtype_of"]
    B --> E["PoolClass"]
    C --> F["DexPool::children_of"]
    D --> G["DexPool::is_subtype"]
```
Sources: `crates/ddc-dec/src/ctx.rs:1-208`

---

## Sources
- `crates/ddc-dec/src/lift.rs:1-185`
- `crates/ddc-dec/src/ctx.rs:1-208`
- `crates/ddc-dex/src/file.rs:1-192`

---

# Page: Refinement Passes

# Refinement Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/passes.rs](crates/ddc-dec/src/passes.rs)
- [crates/ddc-dec/tests/forward_test.rs](crates/ddc-dec/tests/forward_test.rs)

</details>



## Purpose and Scope

The refinement pass module (`crates/ddc-dec/src/passes.rs`) transforms raw, intermediate DEX-lifted statement trees into clean, idiomatic Java source representations. Because Dalvik bytecode operates on a register machine and relies heavily on temporaries, explicit exception bounds, synthetic monitor patterns, and erased types, the initial lift produces a verbose and structurally flattened AST. Refinement passes apply pattern matching, tree rewriting, dataflow analysis, and scope hygiene to restore high-level Java constructs such as `StringBuilder` string concatenations, ternary expressions, `synchronized` blocks, forward-substituted single-use variables, and contextual local variable naming.

Sources: `[crates/ddc-dec/src/passes.rs:1-15]()`

---

## Core Tree-Walking Infrastructure

To apply modifications across complex nested statement and expression trees, `passes.rs` implements deep visitor and rewriter utilities. These recursive functions mirror the grammar of statements (`Stmt`) and expressions (`Expr`) [crates/ddc-dec/src/passes.rs:10-12] to inspect or mutate nodes in place.

*   `rewrite_exprs`: Public entrypoint for deep expression rewriting over a statement tree [crates/ddc-dec/src/passes.rs:36-39].
*   `walk_stmt_exprs`: Recursively traverses statement variants (such as `Stmt::Block`, `Stmt::If`, `Stmt::While`, `Stmt::Try`, etc.) and applies a mutable closure `f` to embedded expressions [crates/ddc-dec/src/passes.rs:41-161].
*   `visit_exprs` and `for_each_child`: Immutable expression visitors that traverse expression children such as binary operators, method calls, array accesses, and allocations [crates/ddc-dec/src/passes.rs:163-217].

```mermaid
graph TD
    subgraph "Statement Traversal"
        StmtNode["Stmt::If / Stmt::While / Stmt::Try"] --> WalkStmt["walk_stmt_exprs()"]
        WalkStmt --> ExprTarget["Expr Mutate / Visit Closure f()"]
    end
    subgraph "Expression Traversal"
        ExprNode["Expr::Bin / Expr::Method / Expr::Field"] --> ForEachChild["for_each_child()"]
        ForEachChild --> ChildExpr["Recursive Child Visit"]
    end
    WalkStmt -->| "Extracts Expr" | ExprNode
    
    classDef default stroke:#000,fill:none;
```
Sources: `[crates/ddc-dec/src/passes.rs:36-217]()`

---

## Key Refinement Passes

### 1. Forward Substitution and Single-Use Temporaries (`forward_single_use`)

Dalvik compilation generates numerous single-assignment temporary registers. The forward-substitution pass identifies variables written once and read once, substituting their initializer expression directly into the read site to eliminate unnecessary local variables.

To prevent infinite expansion cycles caused by loop-carried register rotations or mutually referencing single-assign/single-read locals (a known issue when decompiling complex apps like WeChat's `com.tencent.mm.plugin.appbrand.widget.input.b4`), the forwarder guards against definition-reference cycles before cloning expressions into new tree locations [crates/ddc-dec/tests/forward_test.rs:120-168].

```mermaid
graph TD
    FindDef["Locate LocalDef Stmt"] --> CheckSingleUse["Verify Single-Use & Single-Assign"]
    CheckSingleUse --> HasCycle{"Contains Def-Ref Cycle?"}
    HasCycle -->|Yes| Skip["Abort Inline to Prevent Stack Exhaustion"]
    HasCycle -->|No| Inline["Substitute Initializer into Read Site"]
    Inline --> DropDef["Remove Original LocalDef"]

    classDef default stroke:#000,fill:none;
```
Sources: `[crates/ddc-dec/src/passes.rs:1-9]`, `[crates/ddc-dec/tests/forward_test.rs:1-168]()`

### 2. String Builder Folding

Chained invocations of `StringBuilder.append(...)` generated by compilers are collapsed into fluent Java string concatenation expressions (`+`), restoring the original source-level string manipulation patterns.

Sources: `[crates/ddc-dec/src/passes.rs:1-9]()`

### 3. Type Inference and Erased-Type Recovery

Dalvik's type system is less precise than Java's generics and precise object signatures. The type inference pass propagates contextual type expectations down the expression tree, recovering erased types for cast operations, method parameters, and collection accessors.

Sources: `[crates/ddc-dec/src/passes.rs:1-9]()`

### 4. Booleanize and Null-Check Elision

Integer comparisons acting as boolean flags (`cmp` opcodes followed by conditional branches) are normalized into native boolean expressions (`&&`, `||`, `!`, `==`, `!=`). Redundant explicit null-checks or boxing/unboxing conversion remnants are pruned.

Sources: `[crates/ddc-dec/src/passes.rs:1-9]()`

### 5. Synchronized Block Recovery

The `d8` and `dx` compilers lower synchronized blocks into explicit monitor enter (`MonitorEnter`) and monitor exit (`MonitorExit`) instructions coupled with try-finally exception handlers. The refinement pass detects this structural pattern and lifts it back into high-level Java `synchronized(lock) { ... }` blocks.

Sources: `[crates/ddc-dec/src/passes.rs:1-9]`, `[crates/ddc-dec/src/passes.rs:48-154]()`

### 6. Local Names and Declaration Hygiene (`apply_local_names`)

Local variables are assigned readable, semantic names based on heuristics inspired by decompilers like JADX (e.g., deriving names from defining method calls like `getName()`, intrinsic types, or enclosing class names upon naming conflicts) [crates/ddc-dec/tests/forward_test.rs:169-205].

Sources: `[crates/ddc-dec/src/passes.rs:1-9]`, `[crates/ddc-dec/tests/forward_test.rs:169-205]()`

### 7. Accessor Inlining

Synthetic bridge methods generated to allow inner classes to access private outer members (typically named `access$NNN`) are detected and inlined directly at call sites when visibility constraints permit, avoiding clutter in emitted class bodies.

Sources: `[crates/ddc-dec/src/passes.rs:1-9]()`

---

## Pass Execution Pipeline

The passes operate sequentially on the parsed method body after the initial lifting phase (`MethodEnv` / `decompile_method`).

```mermaid
graph TD
    LiftOutput["Raw Lifted Stmt Tree"] --> ForwardSub["forward_single_use()"]
    ForwardSub --> StringFold["StringBuilder Chain Folding"]
    StringFold --> SyncRecovery["Synchronized Monitor Pattern Recovery"]
    SyncRecovery --> TypeInference["Erased-Type Inference"]
    TypeInference --> Booleanize["Boolean & Null-Check Normalization"]
    Booleanize --> LocalNames["apply_local_names() & Hygiene"]
    LocalNames --> FinalAST["Refined Java Statement Tree"]

    classDef default stroke:#000,fill:none;
```
Sources: `[crates/ddc-dec/src/passes.rs:1-9]`, `[crates/ddc-dec/tests/forward_test.rs:107-163]()`

---

# Page: Class Emission and Java Name Sanitization

# Class Emission and Java Name Sanitization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/classdec.rs](crates/ddc-dec/src/classdec.rs)

</details>



## Purpose and Scope
This page documents the class-level decompilation and rendering engine implemented in `crates/ddc-dec/src/classdec.rs`. It covers how DEX classes are transformed into valid Java source files, how pathological control flow graphs (CFGs) are isolated via background monitoring (`PendingMonitor`), how nested member classes are recursively emitted, and how Java identifiers and fully qualified names are sanitized against reserved keywords and case-collision issues.

Sources: `[crates/ddc-dec/src/classdec.rs:1-40]()`

---

## 1. Class Decompilation Entrypoint and Pathological-CFG Protection
When the decompiler processes a DEX class, `decompile_class` inspects the class structure to determine if any method contains an excessively large instruction count that might trigger exponential exploration in the shared structural analysis passes.

If a class exceeds the safety threshold, it is offloaded to a monitored background worker thread, returning a deferred error while registering a `PendingMonitor` guard.

```mermaid
graph TD
    A["decompile_class"] --> B{"class_is_risky"}
    B -- "insns > 16,000" --> C["Spawn Worker Thread (64MB Stack)"]
    C --> D["decompile_class_impl"]
    D --> E["Push PendingMonitor to Mutex"]
    E --> F["Return Deferred Error"]
    B -- "Normal Size" --> G["decompile_class_impl Directly"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Flowchart of `decompile_class` dispatch logic and the `PendingMonitor` thread isolation pattern.*

Sources: `[crates/ddc-dec/src/classdec.rs:40-90]()`

- **`PendingMonitor`**: Defined as a type alias `(std::sync::mpsc::Receiver<Result<String, String>>, String, std::time::Instant)`, representing the channel receiver, class name for diagnostics, and the deadline expiration time `[crates/ddc-dec/src/classdec.rs:34-38]()`.
- **`class_is_risky`**: Scans all methods within a class for code offsets and checks instruction counts via `dex.code_stats()`. Classes with methods exceeding `16,000` instructions (such as large R8-generated `TypeAdapters` or state machines) are marked as risky to protect worker threads from hanging indefinitely `[crates/ddc-dec/src/classdec.rs:74-90]()`.

Sources: `[crates/ddc-dec/src/classdec.rs:34-90]()`

---

## 2. Class Body Emission and Recursive Member Structuring
Once a class passes risk assessment, `decompile_class_impl` constructs the file header, provenance comments, source file annotations, package declarations, and triggers `emit_class_body` to render the class structure, fields, methods, and nested member classes.

```mermaid
graph TD
    A["decompile_class_impl"] --> B["Write Provenance & Source Comments"]
    B --> C["Emit Package Declaration (sanitize_fq)"]
    C --> D["emit_class_body (depth = 0)"]
    D --> E["Apply Class Rename & Split Name"]
    E --> F["Render Class Header & Modifiers"]
    F --> G["Render Fields & Static Initializers"]
    G --> H["Render Methods & Constructors"]
    H --> I["Recursively Emit Nested Classes (depth > 0)"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Data flow and recursive call structure in `decompile_class_impl` and `emit_class_body`.*

Sources: `[crates/ddc-dec/src/classdec.rs:92-182]()`

- **Provenance Headers**: Appends comments indicating the decompiler version, source image label, and DEX version without including timestamps, ensuring byte-stable outputs for differential testing `[crates/ddc-dec/src/classdec.rs:99-115]()`.
- **Recursion Depth Handling**: At `depth == 0`, top-level classes use flat `$` naming conventions. For `depth > 0`, nested member classes extract their immediate child segment following the `$` delimiter while maintaining proper indentation and structural nesting `[crates/ddc-dec/src/classdec.rs:148-173]()`.

Sources: `[crates/ddc-dec/src/classdec.rs:92-182]()`

---

## 3. Java Name Sanitization and Restricted Identifiers
Java syntax rules and reserved keywords require strict sanitization of identifiers extracted from DEX bytecode. R8 or legacy obfuscators frequently emit classes or packages matching contextual keywords or restricted modifiers.

- **Restricted Type Names**: If a class simple name matches a restricted Java identifier (such as `var`), it is prefixed with an underscore (`_var`) to prevent parser and compiler errors `[crates/ddc-dec/src/classdec.rs:174-181]()`.
- **Package Sanitization**: Fully qualified package names are normalized by replacing slashes with dots and passing them through `sanitize_fq` to ensure syntactic correctness `[crates/ddc-dec/src/classdec.rs:122-128]()`.

Sources: `[crates/ddc-dec/src/classdec.rs:122-128](), [crates/ddc-dec/src/classdec.rs:174-181]()`

---

# Page: Platform Symbols and IntDef Rendering

# Platform Symbols and IntDef Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-dec/src/platform.rs](crates/ddc-dec/src/platform.rs)
- [docs/cli.md](docs/cli.md)
- [scripts/gen-platform-symbols.sh](scripts/gen-platform-symbols.sh)

</details>



## Purpose and Scope

The platform symbols subsystem resolves numeric magic numbers in decompiled Java method calls into their human-readable Android constant names (e.g., rewriting `view.setVisibility(8)` to `android.view.View.GONE`) [crates/ddc-dec/src/platform.rs:1-14](). This leaf page details the implementation of `PlatformSymbols`, the underlying metadata ingestion, the text-based serialization format, the `--symbols` CLI override, and the generation pipeline driven by `scripts/gen-platform-symbols.sh` [crates/ddc-dec/src/platform.rs:1-168, scripts/gen-platform-symbols.sh:1-22]().

---

## Data Structures and Architecture

The platform symbols subsystem is centered around two primary data structures: `ConstantDomain`, which tracks valid constant values for a method parameter, and `PlatformSymbols`, which maps method signatures to their per-argument constant domains [crates/ddc-dec/src/platform.rs:18-45]().

```mermaid
graph TD
    A["PlatformSymbols"] -->|HashMap| B["MethodKey_cls_name_desc"]
    B -->|Vec_Option_ConstantDomain| C["ConstantDomain"]
    C -->|Vec_members| D["ConstantMember_owner_field_value"]
```
Sources: `crates/ddc-dec/src/platform.rs:18-45`

### `ConstantDomain` and `PlatformSymbols`
* `ConstantDomain`: Contains a vector of members, where each member is represented as a tuple of `(owner, field, value)` [crates/ddc-dec/src/platform.rs:18-22](). It provides an `.exact(value)` helper that returns the matching member only if exactly one member matches the numeric literal, preventing ambiguous renames [crates/ddc-dec/src/platform.rs:24-39]().
* `PlatformSymbols`: Stores a `HashMap` keyed by `(class, method, descriptor)` mapping to a vector of optional `ConstantDomain` entries corresponding to method parameters [crates/ddc-dec/src/platform.rs:41-45]().

Sources: `crates/ddc-dec/src/platform.rs:15-46`

---

## Global State and Lookup Mechanism

Active platform symbols are managed globally using a thread-safe `OnceLock` cell initialized during driver startup [crates/ddc-dec/src/platform.rs:47-54]().

```mermaid
graph TD
    A["DecompilerPipeline"] -->|Calls| B["named_constant"]
    B -->|Checks| C["PlatformSymbols::active"]
    C -->|RetrievesDomain| D["ConstantDomain::exact"]
    D -->|Returns| E["Option_String_QualifiedName"]
```
Sources: `crates/ddc-dec/src/platform.rs:47-76`

### Key Functions
* `set_symbols(s: PlatformSymbols)`: Installs the platform symbol table into the global `OnceLock` prior to worker thread execution [crates/ddc-dec/src/platform.rs:49-54]().
* `active()`: Returns a reference to the active `PlatformSymbols` table if it contains domains [crates/ddc-dec/src/platform.rs:57-59]().
* `installed()`: Returns a boolean indicating whether a symbol table is loaded [crates/ddc-dec/src/platform.rs:61-64]().
* `named_constant(cls: &str, name: &str, desc: &str, arg: usize, value: i64)`: Resolves an argument value at a specific call site to its fully qualified constant string (`owner.field`), provided an exact match exists in the parameter's `@IntDef` or `@LongDef` domain [crates/ddc-dec/src/platform.rs:66-75]().

Sources: `crates/ddc-dec/src/platform.rs:47-76`

---

## Metadata Ingestion, Serialization, and Text Format

Platform symbols are derived from two Android SDK artifacts: `android.jar` (providing static final field constant values) and `data/annotations.zip` (providing metalava `@IntDef`/`@LongDef` metadata xml items) [crates/ddc-dec/src/platform.rs:1-10]().

* `PlatformSymbols::from_metadata(...)`: Parses `annotations.xml` byte slices and maps them against resolved constants from `android.jar`, filtering specifically for annotations containing `IntDef` or `LongDef` [crates/ddc-dec/src/platform.rs:77-115]().
* `serialize()`: Encodes the domain map into a compact, deterministic binary format using ordered `BTreeMap` serialization with little-endian byte representation [crates/ddc-dec/src/platform.rs:125-151]().
* `from_text(...)`: Parses the repository-maintained plaintext format where each line represents a domain (`cls method desc param member,member...`) [crates/ddc-dec/src/platform.rs:153-168](). Comments and empty lines are skipped [crates/ddc-dec/src/platform.rs:160-164]().

Sources: `crates/ddc-dec/src/platform.rs:77-168`

---

## Generation Script and `--symbols` Override

The repository keeps a readable plaintext representation of the platform symbols at `crates/ddc-cli/src/platform_symbols.txt`, which is compressed into the binary at compile time via `build.rs` [scripts/gen-platform-symbols.sh:1-4, crates/ddc-dec/src/platform.rs:153-156]().

```mermaid
graph TD
    A["gen-platform-symbols.sh"] -->|BuildsRelease| B["target_release_ddc"]
    B -->|InvokesDdc| C["ddc_symbols_SDK_platform"]
    C -->|ExtractsMetadata| D["android.jar_and_annotations.zip"]
    D -->|OutputsText| E["crates_ddc_cli_src_platform_symbols.txt"]
    E -->|CompiledBy| F["build.rs"]
```
Sources: `scripts/gen-platform-symbols.sh:1-22`, `crates/ddc-dec/src/platform.rs:153-156`

### `scripts/gen-platform-symbols.sh`
The shell script automates the extraction and regeneration of platform symbols from a local Android SDK installation [scripts/gen-platform-symbols.sh:1-11]().
1. Resolves the SDK platform path from `$1`, `$ANDROID_HOME`, or `~/Library/Android/sdk/platforms`, selecting the newest available `android-*` platform version [scripts/gen-platform-symbols.sh:15-17]().
2. Builds the release binary of `ddc` [scripts/gen-platform-symbols.sh:19]().
3. Invokes `ddc --symbols "$platform" --symbols-out crates/ddc-cli/src/platform_symbols.txt` to parse the SDK and dump the updated text table [scripts/gen-platform-symbols.sh:20]().

The `--symbols` command-line option allows users to supply a custom Android SDK platform directory or pre-generated symbol file override at runtime.

Sources: `scripts/gen-platform-symbols.sh:1-22`

---

# Page: Testing, Benchmarks and Release

# Testing, Benchmarks and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/tests/subcommands.rs](crates/ddc-cli/tests/subcommands.rs)
- [docs/validation.md](docs/validation.md)
- [docs/zh-CN/validation.md](docs/zh-CN/validation.md)

</details>



## Purpose and Scope

This page provides an overview of the quality assurance, testing suites, performance benchmarking, corpus validation, and continuous delivery infrastructure for `ddc`. The project maintains strict validation gates combining automated CLI subcommand integration tests, DEX instruction fixtures, multi-megabyte real-world APK corpus parsing checks, and cross-platform release automation. 

For detailed technical breakdowns, see the child pages:
- [Integration and Fixture Tests](#5.1)
- [Validation Corpus, Benchmarks and Optimization History](#5.2)
- [CI/CD and Release Pipeline](#5.3)

---

## 5.1 Integration and Fixture Tests

The testing architecture of `ddc` centers around end-to-end integration tests that execute the compiled CLI binary against representative input files and static DEX fixtures. Subcommand integration tests verify fast-path progressive analysis features like manifest decoding, class listing, symbol searching, and method reference resolution (`[crates/ddc-cli/tests/subcommands.rs:1-14]()`).

Fixtures such as `hello.dex` located under `crates/ddc-dec/tests/fixtures/` provide baseline Dalvik instruction sequences for testing instruction decoding, code item parsing, and translation correctness (`[crates/ddc-cli/tests/subcommands.rs:16-20]()`). Additionally, binary XML manifests (`[crates/ddc-cli/tests/subcommands.rs:22-26]()`) validate Android resource parsing pipelines (`axml.rs`) against production app structures.

```mermaid
graph TD
    subgraph NaturalLanguage["Test Scenarios"]
        A["CLI Subcommand Tests"] --> B["Manifest Decodes"]
        A --> C["Class Filtering & Info"]
        A --> D["Findrefs Search Kinds"]
    end
    subgraph CodeSpace["Code Entities"]
        B --> E["crates/ddc-cli/tests/subcommands.rs::manifest_decodes_real_axml"]
        C --> F["crates/ddc-cli/tests/subcommands.rs::listclasses_filters"]
        D --> G["crates/ddc-cli/tests/subcommands.rs::findrefs_all_four_kinds"]
        E --> H["crates/ddc-cli/src/axml.rs"]
    end
    style NaturalLanguage fill:none,stroke:none
    style CodeSpace fill:none,stroke:none
```
Sources: `crates/ddc-cli/tests/subcommands.rs:1-217`

For detailed information on subcommand test suites, xapk/container extraction tests, and DEX fixtures, see [Integration and Fixture Tests](#5.1).

---

## 5.2 Validation Corpus, Benchmarks and Optimization History

To ensure robustness across arbitrary third-party compiled software, `ddc` is validated against a substantial corpus of real-world production Android applications (`[docs/validation.md:1-11]()`). The corpus validation framework processes multi-megabyte APK files containing millions of classes and verifies output syntax conformity by piping emitted `.java` files through `javac`'s parse phase (`-XDshould-stop.ifNoError/ifError=PARSE`) (`[docs/validation.md:5-10]()`).

Corpus runs track wall-clock execution time and peak Resident Set Size (RSS) metrics across diverse codebases, driving iterative optimizations for identifier sanitization, keyword collision handling, and memory-mapped file loading (`[docs/validation.md:12-26]()`, `[docs/validation.md:31-70]()`).

```mermaid
graph TD
    subgraph NaturalLanguage["Corpus Validation Space"]
        W1["Real-World APK Corpus"] --> W2["Decompilation Pipeline"]
        W2 --> W3["Javac Syntax Gate"]
        W3 --> W4["Optimization Fixes"]
    end
    subgraph CodeSpace["Code Entities"]
        W1 --> C1["docs/validation.md"]
        W2 --> C2["crates/ddc-dec/src/classdec.rs"]
        W3 --> C3["javac parse phase"]
        W4 --> C4["crates/ddc-dec/src/passes.rs"]
    end
    style NaturalLanguage fill:none,stroke:none
    style CodeSpace fill:none,stroke:none
```
Sources: `docs/validation.md:1-79`, `docs/zh-CN/validation.md:1-87`

For detailed benchmarking figures, error mitigation strategies, and APK performance tallies, see [Validation Corpus, Benchmarks and Optimization History](#5.2).

---

## 5.3 CI/CD and Release Pipeline

Delivery and distribution of `ddc` are automated via GitHub Actions workflows and build helper scripts. The release infrastructure handles cross-compilation target matrices, binary stripping, and optional UPX binary compression to minimize distribution footprint. Version numbering and tag synchronization are coordinated via utility release scripts (`scripts/release.sh`).

For details on the release configuration, workflow definitions, and cross-platform compilation matrices, see [CI/CD and Release Pipeline](#5.3).

---

# Page: Integration and Fixture Tests

# Integration and Fixture Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ddc-cli/tests/cli.rs](crates/ddc-cli/tests/cli.rs)
- [crates/ddc-cli/tests/subcommands.rs](crates/ddc-cli/tests/subcommands.rs)
- [crates/ddc-dec/tests/fixtures/arrinit.dex](crates/ddc-dec/tests/fixtures/arrinit.dex)
- [crates/ddc-dec/tests/fixtures/hello.dex](crates/ddc-dec/tests/fixtures/hello.dex)
- [crates/ddc-dec/tests/fixtures/lambda_indy.dex](crates/ddc-dec/tests/fixtures/lambda_indy.dex)
- [crates/ddc-dec/tests/hello_fixture.rs](crates/ddc-dec/tests/hello_fixture.rs)
- [crates/ddc-dec/tests/lambda_indy_fixture.rs](crates/ddc-dec/tests/lambda_indy_fixture.rs)
- [crates/ddc-dex/tests/scan_parity.rs](crates/ddc-dex/tests/scan_parity.rs)

</details>



## Purpose and Scope
This section details the automated quality assurance infrastructure for `ddc`, focusing on integration tests, subcommand tests, end-to-end DEX fixture evaluations, and binary scan parity verifications. The test suite ensures robust CLI argument routing, correct binary serialization/deserialization of Android formats (`.dex`, `.apk`, binary XML), and semantic preservation across advanced decompiler lift-and-structure passes.

Sources: [crates/ddc-cli/tests/cli.rs:1-15](), [crates/ddc-dec/tests/hello_fixture.rs:1-11]()

---

## 1. CLI and Subcommand Integration Test Suite
The CLI test harness validates argument semantics, workspace output routing, environment localization handling (`DDC_LANG`), and progressive-analysis fast paths. Tests spawn the compiled binary directly via `env!("CARGO_BIN_EXE_ddc")` to mirror actual user invocation.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CLIIntegrationTest"] --> B["EnvironmentSanitization"]
        B --> C["SubcommandRouting"]
        C --> D["OutputAssertion"]
    end
    subgraph "CodeEntitySpace"
        E["crates/ddc-cli/tests/cli.rs::ddc()"] --> F["crates/ddc-cli/tests/cli.rs::run()"]
        F --> G["crates/ddc-cli/tests/subcommands.rs::manifest_decodes_real_axml()"]
        G --> H["crates/ddc-cli/tests/subcommands.rs::findrefs_all_four_kinds()"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Diagram 1: Bridging CLI Natural Language Concepts to Test Functions.*

Sources: [crates/ddc-cli/tests/cli.rs:8-15](), [crates/ddc-cli/tests/subcommands.rs:9-14]()

### Subcommand Assertions (`subcommands.rs`)
The progressive query subcommands are tested against the `hello.dex` fixture and a real binary XML manifest [crates/ddc-cli/tests/subcommands.rs:1-26]():
* `manifest`: Decodes `AndroidManifest.bin.xml` and checks for required XML nodes, package declarations, and structural balances [crates/ddc-cli/tests/subcommands.rs:48-63]().
* `listclasses`: Validates full class listing and prefix filtering (e.g., filtering for `gre` matches `Greeter` while omitting `Hello`) [crates/ddc-cli/tests/subcommands.rs:66-84]().
* `info`: Reports image totals and table metrics [crates/ddc-cli/tests/subcommands.rs:87-94]().
* `getclass`: Extracts single classes to stdout or target files using `-o` flags, ensuring unknown paths return exit code `2` [crates/ddc-cli/tests/subcommands.rs:97-124]().
* `findrefs`: Tests the four reference scopes (`string`, `method`, `field`, `type`) along with `--class` and `--dex` structural filters [crates/ddc-cli/tests/subcommands.rs:127-217]().

Sources: [crates/ddc-cli/tests/subcommands.rs:1-217]()

### CLI Routing and Output Sinks (`cli.rs`)
Core CLI option parsing handles help outputs, version printing, default sibling directories, and sink stream selection [crates/ddc-cli/tests/cli.rs:60-213]():
* **Help and Version**: Validates package metadata, homepage URLs, and usage headers [crates/ddc-cli/tests/cli.rs:61-108]().
* **Provenance Headers**: Verifies that generated Java files feature the tool provenance and origin input label [crates/ddc-cli/tests/cli.rs:148-161]().
* **Stdout Sink Mode**: Asserts separator formatting (`// =====`) and ordering invariants across streamed classes [crates/ddc-cli/tests/cli.rs:173-192]().

Sources: [crates/ddc-cli/tests/cli.rs:60-213]()

---

## 2. End-to-End Decompiler Fixture Tests
End-to-end tests load pre-compiled DEX binaries into a shared `DexPool` instance and execute the complete decompilation pipeline via `ddc_dec::classdec::decompile_class` [crates/ddc-dec/tests/hello_fixture.rs:6-24]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FixtureLoading"] --> B["ClassResolution"]
        B --> C["DecompilationPipeline"]
        C --> D["CodePatternVerification"]
    end
    subgraph "CodeEntitySpace"
        E["crates/ddc-dec/tests/hello_fixture.rs::pool()"] --> F["ddc_dec::DexPool::add_dex()"]
        F --> G["ddc_dec::classdec::decompile_class()"]
        G --> H["crates/ddc-dec/tests/hello_fixture.rs::decompiles_greeter()"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Diagram 2: Fixture Decompilation Pipeline Mapping.*

Sources: [crates/ddc-dec/tests/hello_fixture.rs:6-24](), [crates/ddc-dec/tests/lambda_indy_fixture.rs:7-12]()

### Key Fixture Assertions
* **`hello_fixture.rs`**: Decompiles the `Greeter` and `Hello` main classes, confirming StringBuilder-to-string concatenation folding, constructor nesting over temp registers, and static field increments (`counter = counter + 1;`) [crates/ddc-dec/tests/hello_fixture.rs:14-76](). It also tests sparse array multi-consume optimizations (`arrinit.dex`), verifying that `fill-array-data` payloads generate a single allocation and update locals correctly without redundant reallocations [crates/ddc-dec/tests/hello_fixture.rs:86-126]().
* **`lambda_indy_fixture.rs`**: Validates DEX version `039` structures under `--no-desugaring`, ensuring call site counts, method handles, LambdaMetafactory sites, and `StringConcatFactory` folding (`"hi " + str`) render properly [crates/ddc-dec/tests/lambda_indy_fixture.rs:14-68]().

Sources: [crates/ddc-dec/tests/hello_fixture.rs:14-126](), [crates/ddc-dec/tests/lambda_indy_fixture.rs:14-68]()

---

## 3. DEX Fixture Catalog
The test suite relies on targeted DEX binaries compiled via `d8` to exercise specific bytecode patterns and compiler versions:

| Fixture Name | Target File Path | DEX Version | Key Bytecode Features Tested |
| :--- | :--- | :--- | :--- |
| **`hello.dex`** | `crates/ddc-dec/tests/fixtures/hello.dex` | `038` | Basic class methods, constructors, `StringBuilder` concatenation, static fields. |
| **`lambda_indy.dex`** | `crates/ddc-dec/tests/fixtures/lambda_indy.dex` | `039` | `invoke-custom`, `LambdaMetafactory`, method references, `StringConcatFactory`. |
| **`arrinit.dex`** | `crates/ddc-dec/tests/fixtures/arrinit.dex` | `035` | `fill-array-data`, array multi-consume tracking, sparse array writes. |
| **`AndroidManifest.bin.xml`** | `crates/ddc-cli/tests/fixtures/AndroidManifest.bin.xml` | AXML | Binary XML chunks, attribute pools, resource ID resolution. |

Sources: [crates/ddc-cli/tests/subcommands.rs:16-26](), [crates/ddc-dec/tests/hello_fixture.rs:7-94](), [crates/ddc-dec/tests/lambda_indy_fixture.rs:8-16]()

---

## 4. Scan Parity and Differential Tests
Differential tests safeguard the instruction decoder by checking consistency between the instruction boundary-walker and full instruction decoding tables [crates/ddc-dex/tests/scan_parity.rs:1-3].

### Implementation Details (`scan_parity.rs`)
The test iterates over every direct and virtual method across all class definitions in `hello.dex` and `lambda_indy.dex` [crates/ddc-dex/tests/scan_parity.rs:14-25]():
1. **Opcode Size Agreement**: Asserts that `ddc_dex::insn::opcode_units(insn.op)` matches `insn.size` produced by `decode_one` / `decode_all` for every parsed instruction [crates/ddc-dex/tests/scan_parity.rs:32-39]().
2. **PC Sequence Verification**: Runs `ddc_dex::insn::scan_instructions` over raw bytecode and verifies that the visited program counters (`pcs`) precisely match the pre-decoded instruction offset stream [crates/ddc-dex/tests/scan_parity.rs:40-52]().

Sources: [crates/ddc-dex/tests/scan_parity.rs:1-55]()

---

# Page: Validation Corpus, Benchmarks and Optimization History

# Validation Corpus, Benchmarks and Optimization History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/optimization.md](docs/optimization.md)
- [docs/validation.md](docs/validation.md)
- [docs/zh-CN/architecture.md](docs/zh-CN/architecture.md)
- [docs/zh-CN/benchmarks.md](docs/zh-CN/benchmarks.md)
- [docs/zh-CN/optimization.md](docs/zh-CN/optimization.md)
- [docs/zh-CN/validation.md](docs/zh-CN/validation.md)

</details>



This page details the quality assurance infrastructure, real-world APK validation corpus, syntactic verification through `javac`, performance benchmarks across diverse workloads, and the multi-round performance engineering history that brought `ddc` from a multi-minute prototype to a high-throughput decompiler and progressive query CLI.

---

## 1. Validation Corpus and Javac Verification Gate

To guarantee correctness across arbitrary obfuscation patterns and compiler toolchains (such as `d8`/`R8`), `ddc` maintains a rigorous validation corpus consisting of 39 real-world Android applications totaling 6.4 GB, encompassing 5,409,658 classes and generating 4,081,503 decompiled `.java` files [docs/validation.md:1-3]().

The correctness gate relies on feeding every emitted `.java` file into the Java compiler (`javac`) using the parse-only flag configuration (`-XDshould-stop.ifNoError/ifError=PARSE`). This isolates syntactic correctness by parsing every file and stopping before semantic attribution, thereby avoiding missing-classpath noise while rigorously testing structure, signatures, and identifier validity [docs/validation.md:6-10].

### Bugs Discovered and Resolved During Validation
Initial runs against the 39-APK corpus exposed seven critical edge-case defects in emission and sanitization, all of which were resolved [docs/validation.md:12-25]:

1. **Case-Variant Class Renaming Header Desync**: When case-variant class pairs (`Y2.a` vs `y2.a`) were renamed (e.g., to `y2.a_2`), the file name and constructor updated, but `emit_class_body` omitted the updated name in the class header, causing constructors to parse as return-less methods [docs/validation.md:17-19]().
2. **Single Non-ASCII Character Identifier Collisions**: A single non-ASCII character (e.g., `支`) mapped entirely to `_` under identifier sanitization. Because bare `_` is a reserved keyword since Java 9, both declaration and reference sides in `java_ident` were updated to escape lone underscores to `__` [docs/validation.md:20-21]().
3. **Contextual Keyword Restrictions**: Classes or fields named with Java 10+ restricted contextual keywords (`var`, `yield`, `record`, `sealed`, `permits`) caused syntax violations and were added to the global keyword escape lists [docs/validation.md:22]().
4. **Digit-Start Field References**: Field names starting with digits (`1x`, `2x`) were escaped on the declaration side, but `jdc-core` reference resolution lacked the corresponding digit-start branch [docs/validation.md:23]().
5. **Segment Sanitizer Guards**: Type reference segment sanitizers (`sanitize_fq` / `sanitize_source_name`) lacked lone-underscore guards, leading to malformed package/class segments [docs/validation.md:24]().
6. **Trailing Dollar Sign Class Names**: R8-generated class names ending in `$` (`ThreadMsg$$$`) caused `rsplit('$')` to yield empty segments during qualified-new rendering; these now correctly fall back to the full simple name [docs/validation.md:25]().
7. **Malformed Asset DEX Handling**: Encountering encrypted payloads or invalid magic numbers inside `assets/` fake `.dex` files previously aborted full decompilation. `parse_images` now skips unparsable images gracefully, failing only if zero valid images are recovered [docs/validation.md:26]().

```mermaid
graph TD
    A["InputAPK"] --> B["input_handling::load_apk"]
    B --> C["DexFile::parse"]
    C --> D["DecompilerEngine::decompile_method"]
    D --> E["classdec::emit_class_body"]
    E --> F["jdc_core::Printer"]
    F --> G["JavacParseGate:-XDshould-stop.ifNoError=PARSE"]
    G --> H["ZeroSyntaxErrorsVerified"]
```
*Sources: `docs/validation.md:1-26`, `docs/architecture.md:21-66`*

Sources: `docs/validation.md:1-26`, `docs/architecture.md:21-66`

---

## 2. Performance Benchmarks

All benchmark metrics are recorded on Apple Silicon hardware (6 Performance + 12 Efficiency cores) using 3-run medians under the release profile with `target-cpu=native` [docs/benchmarks.md:5-8](). Peak Resident Set Size (RSS) is measured via `/usr/bin/time -l` [docs/benchmarks.md:15]().

### Full Decompile Performance (Seven Reference APKs)

| APK | Size | Full Decompile Wall Time | Peak RSS | Emitted Files / Status |
|---|---|---|---|---|
| reqable | 34 MB | **0.28s** | 151 MB | 5,579 files [docs/benchmarks.md:19](), [docs/validation.md:59]() |
| Telegram | 62 MB | **8.00s** | 1301 MB | 19,282 files [docs/benchmarks.md:20](), [docs/validation.md:39]() |
| WhatsApp | 139 MB | **9.0s** | 1240 MB | 99,276 files (case-variant pairs preserved) [docs/benchmarks.md:21](), [docs/validation.md:41]() |
| weibo | 226 MB | **5.98s** | 1234 MB | 98,347 files (20 dex) [docs/benchmarks.md:13,22](), [docs/validation.md:65]() |
| weixin | 268 MB | **16.5s** | 1400 MB | 239,599 files [docs/benchmarks.md:23](), [docs/validation.md:66]() |
| lark | 398 MB | **5.80s** | 1614 MB | 118,502 files (59 dex) [docs/benchmarks.md:13,24](), [docs/validation.md:53]() |
| qq | 374 MB | **18.04s** | 2312 MB | 329,101 files [docs/benchmarks.md:14,25](), [docs/validation.md:58]() |

**Compile Validation**: Compiling all 1,085,000 emitted `.java` files from these seven APKs with `javac -Xmaxerrs 500000` reports **zero syntax errors** [docs/benchmarks.md:27-30]().

### Progressive Query Subcommands
Query subcommands operate with sub-second latencies across large multi-dex APKs by utilizing streamed memory-mapped reads and bounded MPMC processing channels:

| Command | reqable | Telegram | WhatsApp | weibo | weixin | lark | qq |
|---|---|---|---|---|---|---|---|
| `info` | 0.01s / 24MB | 0.03s / 89MB | 0.04s / 268MB | 0.07s / 510MB | 0.07s / 510MB | 0.07s / 786MB | 0.14s / 1146MB [docs/benchmarks.md:42]() |
| `listclasses` | 0.02s / 17MB | 0.04s / 82MB | 0.05s / 85MB | 0.12s / 372MB | 0.15s / 424MB | 0.16s / 278MB | 0.23s / 366MB [docs/benchmarks.md:43]() |
| `manifest` | 0.00s / 4MB | 0.00s / 10MB | 0.00s / 17MB | 0.01s / 40MB | 0.00s / 28MB | 0.00s / 25MB | 0.00s / 44MB [docs/benchmarks.md:44]() |
| `findrefs-string` | 0.02s / 23MB | 0.03s / 78MB | 0.04s / 215MB | 0.06s / 400MB | 0.09s / 453MB | 0.04s / 330MB | 0.11s / 878MB [docs/benchmarks.md:49]() |
| `getclass` | 0.02s / 33MB | 0.61s / 196MB | 0.09s / 310MB | 0.16s / 646MB | 0.23s / 792MB | 0.29s / 1078MB | 0.40s / 1356MB [docs/benchmarks.md:54]() |

Sources: `docs/benchmarks.md:1-96`, `docs/validation.md:1-79`

---

## 3. Optimization History & Engineering Rounds

The `ddc` codebase underwent six major optimization phases to reduce decompiler run time on large apps like `weibo` (226 MB, 20 dex) from an initial baseline of **5 minutes down to 5.6 seconds** [docs/optimization.md:5-20]().

### Chronological Optimization Rounds

| Round | weibo Wall Time | Key Architectural Fixes |
|---|---|---|
| Baseline | 5 minutes | Initial naive AST generation and recursive traversals [docs/optimization.md:11-13]() |
| Round 1 | 110s | Exponential Pending expression materialization cap (fixing 9.8GB memory leaks), exponential tree traversal fixes, worklist fixpoint loops, double decode elimination, non-blocking timeouts [docs/optimization.md:14]() |
| Round 2 | 90s | Dynamic work queues for P/E core load balancing, single-block fast path, directory metadata caching [docs/optimization.md:15]() |
| Round 3 | 57s | Integration of **mimalloc**, signature check gating, borrowed AST sides, try-entry snapshot caching, compiler pass reduction (8→3), LTO fat + native CPU target [docs/optimization.md:16]() |
| Round 4 (`jdc-core`) | 24s | Structuring algorithm optimizations: incremental exception group merging, `sub_scope` index probes, dominator bitsets [docs/optimization.md:17,64-84]() |
| Round 5 | 19.6s | Stable variable ID assignment (`(block, reg) → var_id` reuse across rebuilds preventing worklist cascade explosions) [docs/optimization.md:18]() |
| Round 6 | **5.6s** | Front-end pipeline tuning: `Block.ins` slicing, interned exception keys, quadratic `booleanize` reduction, pass feature gating, DexPool borrowing [docs/optimization.md:19,85-116]() |

### Key Performance Bottlenecks and Solutions

1. **Exponential Pending Expression Growth**: Register `Pending` expressions carried across loops were cloned at every fixpoint merge point, causing expression trees to double in size per iteration [docs/optimization.md:23-27](). Expressions exceeding 96 nodes now automatically materialize into local variables during `write()` [docs/optimization.md:25-27]().
2. **Double Decoding and Parsing**: Image risk checks and pool initialization previously decoded all 145k methods twice [docs/optimization.md:36-37](). This was replaced by an 8-byte `code_item` header peek [docs/optimization.md:37]().
3. **Structuring & Exception Grouping (`jdc-core`)**: The O(G²) exception grouping merge loop in `jdc-core` re-allocated and re-sorted keys for every pair comparison. Precomputing keys once and maintaining them incrementally yielded a massive speedup on monster classes [docs/optimization.md:71-73]().
4. **Pass Feature Gating**: Lifter stages now populate `MethodFlags` (tracking `StringBuilder`, monitors, and comparisons) allowing methods lacking these constructs to bypass entire analysis passes (`fold_string_builders`, `fold_synchronized`) [docs/optimization.md:106-110]().

```mermaid
graph TD
    A["RawDexStream"] --> B["ddc_dex::DexFile"]
    B --> C["ddc_dec::lift::lift_method"]
    C --> D["ddc_dec::passes::refine_passes"]
    D --> E["jdc_core::structure::CfgStructurer"]
    E --> F["mimalloc::GlobalAlloc"]
    F --> G["ddc_cli::WriteQueueWriterPool"]
```
*Sources: `docs/optimization.md:1-123`, `docs/architecture.md:5-66`*

Sources: `docs/optimization.md:1-123`, `docs/architecture.md:5-66`

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [scripts/release.sh](scripts/release.sh)

</details>



## Purpose and Scope
This section details the continuous integration, cross-compilation matrix, binary optimization, version stamping mechanisms, and release automation for the `ddc` codebase. The delivery infrastructure spans GitHub Actions workflows (`.github/workflows/ci.yml`, `.github/workflows/release.yml`) and a local release orchestration script (`scripts/release.sh`), ensuring reproducible builds across Linux, Windows, and macOS targets, along with automated crate publishing and binary distribution.

Sources: [.github/workflows/ci.yml:1-28](), [.github/workflows/release.yml:1-157](), [scripts/release.sh:1-145]()

---

## Continuous Integration (`ci.yml`)

The continuous integration pipeline runs on every push to main branches and pull requests [.github/workflows/ci.yml:3-6](). It executes a build, test, and smoke-test sequence across a matrix of primary host operating systems (`ubuntu-latest`, `macos-latest`, `windows-latest`) [.github/workflows/ci.yml:13-18]().

The job utilizes `dtolnay/rust-toolchain@stable` and `Swatinem/rust-cache@v2.9.2` to cache build artifacts [.github/workflows/ci.yml:21-22](). Compilation and testing enforce release profiles with locked dependencies via `--release --locked` [.github/workflows/ci.yml:24-26](). A final smoke test executes the resulting binary with `--version` to verify basic runtime integrity [.github/workflows/ci.yml:27-28]().

```mermaid
graph TD
    PR["Push / PR\n.github/workflows/ci.yml:3-6"] --> Matrix["Matrix OS\n.github/workflows/ci.yml:13-18"]
    Matrix --> Checkout["actions/checkout@v7\n.github/workflows/ci.yml:20"]
    Checkout --> Toolchain["dtolnay/rust-toolchain@stable\n.github/workflows/ci.yml:21"]
    Toolchain --> Cache["Swatinem/rust-cache@v2.9.2\n.github/workflows/ci.yml:22"]
    Cache --> Build["cargo build --release --locked\n.github/workflows/ci.yml:24"]
    Build --> Test["cargo test --release --locked\n.github/workflows/ci.yml:25-26"]
    Test --> Smoke["cargo run --release --locked -- --version\n.github/workflows/ci.yml:27-28"]

    subgraph "Code Entity Space"
        Checkout
        Toolchain
        Cache
        Build
        Test
        Smoke
    end

    Sources: [.github/workflows/ci.yml:1-28]()
```

Sources: [.github/workflows/ci.yml:1-28]()

---

## Tag-Triggered Release Pipeline (`release.yml`)

The release pipeline executes when a tag matching `v*` is pushed [.github/workflows/release.yml:12-14](). It cross-compiles the binaries for six distinct targets using host-native runner families to avoid emulation overhead [.github/workflows/release.yml:25-53]().

### Cross-Compile Matrix and Runners
The release matrix builds the following platform targets:
- `x86_64-ubuntu-latest` (`x86_64-unknown-linux-gnu`) [.github/workflows/release.yml:30-32]()
- `aarch64-ubuntu-24.04-arm` (`aarch64-unknown-linux-gnu`) [.github/workflows/release.yml:33-35]()
- `x86_64-windows-latest` (`x86_64-pc-windows-msvc`) [.github/workflows/release.yml:38-40]()
- `aarch64-windows-latest` (`aarch64-pc-windows-msvc`) [.github/workflows/release.yml:41-43]()
- `aarch64-macos-latest` (`aarch64-apple-darwin`) [.github/workflows/release.yml:47-49]()
- `x86_64-macos-latest` (`x86_64-apple-darwin`) [.github/workflows/release.yml:50-52]()

### Version Stamping and Metadata Extraction
Before compilation, the workflow extracts the version string from `GITHUB_REF_NAME` (stripping the leading `v`) and parses the tag's annotated message subject and body while explicitly excluding GPG/SSH signatures (`%(contents:body)`) [.github/workflows/release.yml:57-75](). A Python snippet updates the root `Cargo.toml` `[workspace.package]` version so that `CARGO_PKG_VERSION` and provenance headers inherit the tag version [ecosystem.yml:77-89]().

### Binary Compression and Stripping
Binaries are compiled with `CARGO_PROFILE_RELEASE_STRIP=symbols` [.github/workflows/release.yml:21](). For Linux and Windows targets (`matrix.upx: true`), the pipeline applies UPX compression (`upx --best --lzma` with fallback to `upx --best`) [.github/workflows/release.yml:107-121](). macOS Mach-O binaries skip UPX compression since it is unsupported by UPX [.github/workflows/release.yml:44-46,118-119](). 

Staged binaries are named using their full target triple to support downstream package managers like `cargo-binstall` [ecosystem.yml:136-151](), and are uploaded directly to GitHub Releases via `softprops/action-gh-release` [.github/workflows/release.yml:153-157]().

```mermaid
graph TD
    Tag["Tag Push v*`\n.github/workflows/release.yml:12-14"] --> Extract["Extract Version & Git Tag Body\n.github/workflows/release.yml:57-75"]
    Extract --> Stamp["Python Cargo.toml Stamping\n.github/workflows/release.yml:80-89"]
    Stamp --> MatrixBuild["Matrix Cross-Compile\n.github/workflows/release.yml:26-53"]
    MatrixBuild --> CargoBuild["cargo build --release --target\n.github/workflows/release.yml:105"]
    CargoBuild --> UPX{"matrix.upx == true\n.github/workflows/release.yml:108"}
    UPX -- Yes --> Compress["UPX Compress & Verify\n.github/workflows/release.yml:110-121"]
    UPX -- No --> Skip["Skip UPX Mach-O\n.github/workflows/release.yml:44-46"]
    Compress --> Stage["Stage Binary Asset\n.github/workflows/release.yml:140-151"]
    Skip --> Stage
    Stage --> Upload["softprops/action-gh-release\n.github/workflows/release.yml:153-158"]

    subgraph "Code Entity Space"
        Extract
        Stamp
        MatrixBuild
        CargoBuild
        Compress
        Stage
        Upload
    end

    Sources: [.github/workflows/release.yml:1-157]()
```

Sources: [.github/workflows/release.yml:1-157]()

---

## Local Release Script Orchestration (`scripts/release.sh`)

The release script (`scripts/release.sh`) coordinates local sanity checks, workspace version bumping, ordered `crates.io` publishing, git tagging, and downstream formula repository dispatches [scripts/release.sh:1-145]().

### Execution Phases
1. **Sanity Checks**: Verifies a clean working tree and executes `cargo test` and `cargo clippy` in release mode [scripts/release.sh:41-49]().
2. **Version Stamping**: A Python inline script modifies root and crate-level `Cargo.toml` files to synchronize workspace and dependency version constraints [scripts/release.sh:51-67](). Changes are committed and pushed to `main` [scripts/release.sh:68-76]().
3. **Ordered Crates.io Publishing**: Publishes crates in dependency order (`ddc-dex` $\rightarrow$ `ddc-dec` $\rightarrow$ `ddc-cli`) [scripts/release.sh:108-110](). Each publication queries the crates.io REST API and polls the sparse index until the version becomes visible, ensuring dependent crates resolve correctly [scripts/release.sh:79-107]().
4. **Git Tagging**: Creates an annotated tag using the provided release notes or message file and pushes it to `origin` [scripts/release.sh:112-123]().
5. **CI Watch & Ecosystem Dispatches**: Monitors the release GitHub Actions workflow via `gh run watch` [scripts/release.sh:125-136]() and triggers update workflows in `ejfkdev/homebrew-tap` and `ejfkdev/scoop-bucket` [scripts/release.sh:139-145]().

```mermaid
graph TD
    Start["scripts/release.sh v0.1.3\nscripts/release.sh:1-34"] --> Sanity["Git Diff & Cargo Test/Clippy\nscripts/release.sh:41-49"]
    Sanity --> Stamp["Python Version Bump Cargo.toml\nscripts/release.sh:51-67"]
    Stamp --> GitCommit["Git Commit & Push\nscripts/release.sh:68-76"]
    GitCommit --> PubCrates["Ordered crates.io Publish\nddc-dex -> ddc-dec -> ddc-cli\nscripts/release.sh:79-110"]
    PubCrates --> Tag["Git Tag & Push\nscripts/release.sh:112-123"]
    Tag --> WatchCI["gh run watch release.yml\nscripts/release.sh:125-136"]
    WatchCI --> Dispatch["Dispatch Tap & Bucket Repos\nscripts/release.sh:139-145"]

    subgraph "Code Entity Space"
        Sanity
        Stamp
        GitCommit
        PubCrates
        Tag
        WatchCI
        Dispatch
    end

    Sources: [scripts/release.sh:1-145]()
```

Sources: [scripts/release.sh:1-145]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/ddc-cli/src/main.rs](crates/ddc-cli/src/main.rs)
- [crates/ddc-dec/src/method.rs](crates/ddc-dec/src/method.rs)
- [docs/cli.md](docs/cli.md)

</details>



This page provides comprehensive technical definitions of DEX and decompiler jargon, as well as `ddc`-specific architecture terms. Each entry details its role, implementation, data flow, and relevant code pointers within the workspace.

---

## 1. File Formats, Containers & Resources

### DEX (Dalvik Executable)
* **Definition**: The binary bytecode format executed by the Android Runtime (ART) and Dalvik virtual machine. `ddc` supports DEX format versions `035` through `041`, including multi-dex applications and modern features like custom invocation handles (`invoke-custom`).
* **Implementation & Role**: Parsed via `ddc-dex`, zero-copy memory maps read headers, string pools, type pools, proto pools, field pools, method pools, and class definitions into efficient Rust data structures.
* **Code Pointers**: `[README.md:8-12](), [docs/cli.md:35-37]()`
* **Sources**: `[README.md](), [docs/cli.md]()`

### AXML (Android Binary XML)
* **Definition**: A compiled, binary-encoded version of Android XML files (such as `AndroidManifest.xml` and layout resources) used to reduce size and parsing overhead on device.
* **Implementation & Role**: Decoded directly by the AXML parser module into readable text XML without requiring external tools like `apktool`.
* **Code Pointers**: `[crates/ddc-cli/src/main.rs:17](), [docs/cli.md:110-115]()`
* **Sources**: `[crates/ddc-cli/src/main.rs](), [docs/cli.md]()`

### ARSC (Android Resource Table)
* **Definition**: The binary resource table (`resources.arsc`) packaged inside Android applications that maps integer resource IDs (e.g., `0x7f040001`) to localized strings, drawables, and configuration values.
* **Implementation & Role**: Traversed during `info` and manifest resolution to resolve human-readable application labels and package metadata from resource references.
* **Code Pointers**: `[crates/ddc-cli/src/main.rs:16](), [docs/cli.md:100-103]()`
* **Sources**: `[crates/ddc-cli/src/main.rs](), [docs/cli.md]()`

### XAPK / APKS / APKM
* **Definition**: Multi-package Android application distribution containers. These are ZIP archives containing a base APK and multiple configuration split APKs (density, language, CPU architecture).
* **Implementation & Role**: Automatically unpacked and normalized by the container loading layer. Every inner APK's DEX files are merged into a unified class pool (base APK first), enabling seamless analysis of split APK bundles.
* **Code Pointers**: `[README.md:28-30](), [crates/ddc-cli/src/main.rs:70-73]()`
* **Sources**: `[README.md](), [crates/ddc-cli/src/main.rs]()`

---

## 2. Core Data Structures & Pools

### FQCN (Fully Qualified Class Name)
* **Definition**: The complete path to a Java class, including its package and nested class hierarchy, represented in either internal slashed format (`com/example/Foo$Bar`) or dotted format (`com.example.Foo.Bar`).
* **Implementation & Role**: Used uniformly across indexing, query subcommands (`--class`), and file emission to uniquely identify classes across merged DEX pools.
* **Code Pointers**: `[crates/ddc-cli/src/main.rs:83-84]()`
* **Sources**: `[crates/ddc-cli/src/main.rs]()`

### DexPool
* **Definition**: The central shared repository containing parsed types, methods, fields, and code definitions gathered from one or more DEX images or APK containers.
* **Implementation & Role**: Coordinates cross-dex references, unifies duplicate classes (first definition wins), and serves as the primary data source for both the progressive query engine and the decompiler pipeline.
* **Code Pointers**: `[crates/ddc-cli/src/main.rs:35](), [crates/ddc-dec/src/method.rs:39]()`
* **Sources**: `[crates/ddc-cli/src/main.rs](), [crates/ddc-dec/src/method.rs]()`

### PoolClass
* **Definition**: A normalized, high-level representation of a DEX class definition stored within the `DexPool`.
* **Implementation & Role**: Holds class modifiers, superclass references, interfaces, fields, methods, and nested class attributes required during class emission and hierarchy traversal.
* **Code Pointers**: `[crates/ddc-dec/src/method.rs:19-20]()`
* **Sources**: `[crates/ddc-dec/src/method.rs]()`

### jdc-core
* **Definition**: The machine-neutral core Java decompiler library shared between `ddc` and other projects (`jcdc`).
* **Implementation & Role**: Manages abstract syntax tree (AST) structures, intermediate representations (`jdc-core::ir`), variable table management (`jdc-core::var`), and high-level control-flow structuring algorithms.
* **Code Pointers**: `[README.md:40-42](), [crates/ddc-dec/src/method.rs:8-14]()`
* **Sources**: `[README.md](), [crates/ddc-dec/src/method.rs]()`

### mimalloc
* **Definition**: A high-performance general-purpose memory allocator integrated globally into `ddc-cli`.
* **Implementation & Role**: Because expression-tree heavy decompilation workloads perform billions of small allocations, `mimalloc` provides per-thread heaps that eliminate lock contention and unlock flat multi-threaded scaling curves across worker pools.
* **Code Pointers**: `[crates/ddc-cli/src/main.rs:29-33]()`
* **Sources**: `[crates/ddc-cli/src/main.rs]()`

---

## Diagram: Core Data Structures & Decompilation Flow

```mermaid
graph TD
    A["InputFiles (APK/DEX/XAPK)"] --> B["inputs::parse_images"]
    B --> C["DexPool"]
    C --> D["PoolClass"]
    C --> E["PoolMethod"]
    E --> F["decompile_method"]
    F --> G["DexCfg"]
    G --> H["Lifter"]
    H --> I["jdc-core IR & phi nodes"]
    I --> J["Structurer"]
    J --> K["MethodBody"]

    subgraph "Code Entity Space"
    C
    D
    E
    F
    G
    H
    I
    J
    K
    end
```
*Sources: `[crates/ddc-cli/src/main.rs]()`, `[crates/ddc-dec/src/method.rs]()`*

---

## 3. Decompilation Engine & IR

### Lifter
* **Definition**: The translation engine (`lift.rs`) that converts low-level Dalvik bytecode instructions (`insn.rs`) into structured intermediate representation (IR) expressions and statements.
* **Implementation & Role**: Resolves register mappings, manages local variable lifecycles, translates arithmetic/logical operations, and handles exception edges.
* **Code Pointers**: `[crates/ddc-dec/src/method.rs:17]()`
* **Sources**: `[crates/ddc-dec/src/method.rs]()`

### Structurer
* **Definition**: The control-flow reconstruction component provided by `jdc-core` (`jdc-core::structure`).
* **Implementation & Role**: Takes raw control-flow graphs (CFGs) with arbitrary jumps and reconstructs high-level structured constructs (`if-else`, `while`, `for`, `switch`, and `try-catch` blocks) using reverse postorder traversal.
* **Code Pointers**: `[crates/ddc-dec/src/method.rs:12]()`
* **Sources**: `[crates/ddc-dec/src/method.rs]()`

### phi (Phi Node)
* **Definition**: Static Single Assignment (SSA) merge nodes inserted at control-flow join points to reconcile variable versions arriving from different predecessor basic blocks.
* **Implementation & Role**: Tracked via fixpoint iterations over register states across blocks, allowing the decompiler to correctly merge diverging register values into unified local variables.
* **Code Pointers**: `[crates/ddc-dec/src/method.rs:145-146]()`
* **Sources**: `[crates/ddc-dec/src/method.rs]()`

### TREE_GUARD
* **Definition**: Safety thresholds and circuit breakers implemented in the decompiler pipeline to handle pathological inputs.
* **Implementation & Role**: Methods exceeding instruction or basic block limits (e.g., `insn_count > 30_000` or `n > 8_000`) are intercepted and stubbed out with explanatory comments to prevent memory exhaustion and infinite loops on obfuscated R8-merged code.
* **Code Pointers**: `[crates/ddc-dec/src/method.rs:74-84]()`
* **Sources**: `[crates/ddc-dec/src/method.rs]()`

### PendingMonitor
* **Definition**: Synchronization construct tracker managing monitor enter/exit instructions (`monitor-enter`, `monitor-exit`).
* **Implementation & Role**: Ensures `synchronized` blocks are correctly structured and paired, transforming low-level locking bytecodes into clean Java `synchronized` statements or method modifiers.
* **Code Pointers**: `[README.md:36]()`
* **Sources**: `[README.md]()`

### IntDef (Integer Definition Annotations)
* **Definition**: Android annotation metadata that restricts integer parameter or return values to specific constant pools (e.g., `View.VISIBLE`, `View.INVISIBLE`, `View.GONE`).
* **Implementation & Role**: Automatically resolves magic integer literals in decompiled source code back into their named constants using built-in Android domain tables or `--symbols` overrides.
* **Code Pointers**: `[README.md:33-35], [crates/ddc-cli/src/main.rs:88-90]()`
* **Sources**: `[README.md](), [crates/ddc-cli/src/main.rs]()`

### access$NNN Bridges
* **Definition**: Synthetic helper methods generated by the Java compiler (`access$000`, `access$100`) to allow outer classes to access private members of inner classes (and vice-versa).
* **Implementation & Role**: Automatically detected and inlined directly at their call sites during refinement passes, eliminating boilerplate bridge invocation noise from the decompiled output.
* **Code Pointers**: `[README.md:36]()`
* **Sources**: `[README.md]()`

---

## 4. CLI, Query & Execution Infrastructure

### Sink & WriteQueue
* **Definition**: Concurrency and output subsystems handling file system writes and stream dispatching.
* **Implementation & Role**: Decoupled worker threads perform parallel decompilation and feed output through thread-safe queues (`WriteQueue`) to ensure ordered, robust writing to disk, individual `.java` files, or `stdout` (with case-variant path locking).
* **Code Pointers**: `[README.md:21-23], [crates/ddc-cli/src/main.rs:85-86]()`
* **Sources**: `[README.md](), [crates/ddc-cli/src/main.rs]()`

### Progressive Analysis
* **Definition**: A query-driven execution model allowing users to inspect application metadata, search strings, explore class hierarchies, and query references in milliseconds without executing a full decompile run.
* **Implementation & Role**: Operates directly on parsed pool indices and metadata tables (`info`, `listclasses`, `strings`, `findrefs`, `hierarchy`, `disasm`), bypassing the lift/structure/emit pipeline entirely.
* **Code Pointers**: `[README.md:24-27], [docs/cli.md:89-95]()`
* **Sources**: `[README.md](), [docs/cli.md]()`

### Prefix Decider
* **Definition**: Pattern-matching helper logic used within query subcommands (such as `findrefs` and `members`) to normalize and filter query targets.
* **Implementation & Role**: Automatically handles normalization across dotted, slashed, and descriptor (`Lcom/foo/Bar;`) class name formats to guarantee robust symbol resolution.
* **Code Pointers**: `[docs/cli.md:134-142]()`
* **Sources**: `[docs/cli.md]()`

### Provenance Header
* **Definition**: Metadata header comment injected at the top of every emitted Java source file.
* **Implementation & Role**: Records the decompiler version, input container, source DEX file, and DEX version (`// From: app!classes3.dex (DEX 038)`) while omitting timestamps to ensure reproducible, diff-clean outputs. Can be suppressed with `--no-comments`.
* **Code Pointers**: `[crates/ddc-cli/src/main.rs:87], [docs/cli.md:70-82]()`
* **Sources**: `[crates/ddc-cli/src/main.rs](), [docs/cli.md]()`

---

## Diagram: Progressive Analysis and Query Flow

```mermaid
graph TD
    A["CLI Arguments (subcommand + query)"] --> B["ddc-cli routing"]
    B --> C["DexPool metadata index"]
    C --> D["prefix decider / pattern matching"]
    D --> E["Query Subcommand (findrefs / strings / info)"]
    E --> F["Sink / stdout / file output"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```
*Sources: `[crates/ddc-cli/src/main.rs](), [docs/cli.md]()`*