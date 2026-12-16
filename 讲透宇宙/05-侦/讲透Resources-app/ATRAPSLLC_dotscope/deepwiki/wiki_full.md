# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [dotscope-cli/Cargo.toml](dotscope-cli/Cargo.toml)
- [dotscope-cli/LICENSE](dotscope-cli/LICENSE)
- [dotscope-cli/NOTICE](dotscope-cli/NOTICE)
- [dotscope/Cargo.toml](dotscope/Cargo.toml)
- [dotscope/LICENSE](dotscope/LICENSE)
- [dotscope/NOTICE](dotscope/NOTICE)
- [dotscope/src/lib.rs](dotscope/src/lib.rs)

</details>



`dotscope` is a high-performance, cross-platform Rust workspace designed for parsing, statically analyzing, modifying, emulating, and deobfuscating .NET and ECMA-335 PE assemblies without requiring Windows or the .NET runtime [README.md:9](), [Cargo.toml:1-4](). This page provides a high-level architectural map of the workspace and links to detailed child pages.

Sources: [README.md:9](), [Cargo.toml:1-4]()

---

## High-Level Architecture Map

The `dotscope` workspace is divided into a core library crate (`dotscope`) and a command-line interface crate (`dotscope-cli`) [Cargo.toml:1-5](). The core library is structured around several modular subsystems that handle everything from raw binary parsing to high-level symbolic execution and assembly rewriting [dotscope/src/lib.rs:59-71]().

```mermaid
graph TD
    CLI["dotscope-cli (dotscope-cli/src/main.rs)"] --> Core[dotscope Library Workspace]
    
    subgraph Core[dotscope Library Layers]
        PE["PE & Metadata Layer (dotscope::metadata)"] --> Analysis["Static Analysis & SSA (dotscope::analysis)"]
        Analysis --> Compiler["Compiler & Code Generation (dotscope::compiler)"]
        Compiler --> Writer["Assembly Modification & PE Writer (dotscope::assembly)"]
        
        Analysis -.-> Emulation["CIL Emulation Engine (dotscope::emulation)"]
        Emulation -.-> Deobfuscation["Deobfuscation Framework (dotscope::deobfuscation)"]
        Deobfuscation --> Writer
    end

    Sources: [Cargo.toml:1-5](), [dotscope/src/lib.rs:59-71]()
```

Sources: [Cargo.toml:1-5](), [dotscope/src/lib.rs:59-71]()

---

## 1.1. Getting Started and Workspace Layout

The workspace contains two main crates: `dotscope` (the core reverse-engineering and manipulation library) and `dotscope-cli` (the command-line interface tool) [Cargo.toml:1-5](). The core library exposes several Cargo features (`emulation`, `compiler`, `x86`, `z3`, `deobfuscation`, `smart-rename`, `legacy-crypto`) that gate heavy analysis components [dotscope/Cargo.toml:94-135](). 

For detailed information on crate organization, build profiles, MSRV (`1.95`), prelude imports, and public API surface, see [Getting Started and Workspace Layout](#1.1).

Sources: [Cargo.toml:1-5](), [dotscope/Cargo.toml:94-135](), [Cargo.toml:6-8]()

---

## 1.2. Core Entrypoints: CilAssemblyView, CilObject, CilAssembly

`dotscope` provides three primary abstraction tiers for interacting with .NET assemblies, depending on whether the use case requires raw structural access, resolved semantic graphs, or mutable rebuilding [README.md:43-112](), [README.md:153-185]().

```mermaid
graph LR
    File["PE File / Bytes"] --> View["CilAssemblyView (Raw View)"]
    View --> Object["CilObject (Resolved Object Graph)"]
    View --> Assembly["CilAssembly (Mutable Assembly)"]
    Project["ProjectLoader"] --> Multi["Multi-Assembly Project Graph"]

    Sources: [README.md:43-112](), [README.md:153-185]()
```

- **`CilAssemblyView`**: Memory-mapped, zero-copy raw view over metadata heaps and tables [README.md:43-61]().
- **`CilObject`**: Fully resolved object graph providing high-level type, method, and signature inspection [README.md:65-88]().
- **`CilAssembly`**: Mutable assembly wrapper supporting method injection, heap additions, and PE regeneration [README.md:90-148]().
- **`ProjectLoader`**: Automated multi-assembly dependency solver for complex workspaces [README.md:153-185]().

For details on when to use each entrypoint and how to construct project graphs, see [Core Entrypoints: CilAssemblyView, CilObject, CilAssembly](#1.2).

Sources: [README.md:43-185]()

---

## Child Pages

- **[Getting Started and Workspace Layout](#1.1)** — Crate layout, Cargo features, MSRV, build profiles, and public prelude.
- **[Core Entrypoints: CilAssemblyView, CilObject, CilAssembly](#1.2)** — The three abstraction tiers, project loader, and usage guides.

---

# Page: Getting Started and Workspace Layout

# Getting Started and Workspace Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [dotscope-cli/Cargo.toml](dotscope-cli/Cargo.toml)
- [dotscope-cli/LICENSE](dotscope-cli/LICENSE)
- [dotscope-cli/NOTICE](dotscope-cli/NOTICE)
- [dotscope-cli/src/commands/attrs.rs](dotscope-cli/src/commands/attrs.rs)
- [dotscope/Cargo.toml](dotscope/Cargo.toml)
- [dotscope/LICENSE](dotscope/LICENSE)
- [dotscope/NOTICE](dotscope/NOTICE)
- [dotscope/src/analysis/cfg/graph.rs](dotscope/src/analysis/cfg/graph.rs)
- [dotscope/src/lib.rs](dotscope/src/lib.rs)
- [dotscope/src/prelude.rs](dotscope/src/prelude.rs)
- [dotscope/src/test/builders/methods.rs](dotscope/src/test/builders/methods.rs)
- [dotscope/tests/common/verification.rs](dotscope/tests/common/verification.rs)

</details>



## Purpose and Scope
This page outlines the workspace layout, crate structure, Cargo feature flags, Minimum Supported Rust Version (MSRV), build profiles, Makefile targets, and the public API prelude for `dotscope`. It serves as the foundational guide for developers integrating or contributing to the framework.

Sources: [Cargo.toml:1-20](), [dotscope/Cargo.toml:1-136](), [dotscope/src/lib.rs:49-95]()

---

## Workspace Layout and Crate Architecture

`dotscope` is structured as a Cargo workspace containing two primary crates: `dotscope` (the core reverse engineering, analysis, emulation, and rewriting library) and `dotscope-cli` (the command-line interface front-end).

```mermaid
graph TD
    subgraph Workspace ["Workspace root Cargo.toml"]
        WS["Workspace Members"]
    end

    subgraph CoreLibrary ["dotscope Crate"]
        LIB["dotscope/src/lib.rs"]
        META["dotscope/src/metadata"]
        ANALYSIS["dotscope/src/analysis"]
        COMPILER["dotscope/src/compiler"]
        EMULATION["dotscope/src/emulation"]
        DEOBF["dotscope/src/deobfuscation"]
    end

    subgraph CLI ["dotscope-cli Crate"]
        CLI_BIN["dotscope-cli/src/main.rs"]
    end

    WS --> CoreLibrary
    WS --> CLI
    CLI_BIN -->|Depends on| LIB
```
*Figure 1: Workspace architecture linking workspace configuration to `dotscope` core library modules and `dotscope-cli`.*

Sources: [Cargo.toml:1-5](), [dotscope/Cargo.toml:1-136](), [dotscope-cli/Cargo.toml:1-29](), [dotscope/src/lib.rs:59-83]()

---

## Cargo Features Matrix

The core `dotscope` library utilizes an extensive set of Cargo features to gate heavy dependencies, optimization engines, symbolic solvers, and LLM-powered subsystems.

| Feature Name | Description | Gated Dependencies / Subsystems |
| :--- | :--- | :--- |
| `default` | Standard feature set for analysis and deobfuscation | Enables `legacy-crypto`, `emulation`, `x86`, `deobfuscation` [dotscope/Cargo.toml:94-95]() |
| `legacy-crypto` | Legacy cryptographic algorithms for .NET compatibility | `dep:sha1`, `dep:md-5`, `dep:des` [dotscope/Cargo.toml:97-101]() |
| `emulation` | CIL bytecode interpreter and BCL stubs | `dep:imbl`, `dep:num-bigint` [dotscope/Cargo.toml:103-106]() |
| `compiler` | SSA optimization passes and code generation | None (pure-logic infrastructure) [dotscope/Cargo.toml:108-110]() |
| `x86` | Native x86/x64 instruction decoding and analysis | `dep:iced-x86` [dotscope/Cargo.toml:112-114]() |
| `z3` | Z3 symbolic constraint solver integration | `dep:z3` [dotscope/Cargo.toml:116-119]() |
| `deobfuscation`| Obfuscator detection, transforms, and rewriting | Enables `compiler`, `x86`, `emulation` [dotscope/Cargo.toml:121-125]() |
| `smart-rename` | LLM-powered semantic identifier renaming | Enables `deobfuscation`, `dep:mistralrs`, `dep:tokio` [dotscope/Cargo.toml:127-131]() |
| `skip-expensive-tests` | Bypasses slow ProjectLoader integration tests on CI | None (test execution flag) [dotscope/Cargo.toml:133-135]() |

```mermaid
graph TD
    DEFAULT["Feature: default"] --> LEGACY["legacy-crypto"]
    DEFAULT --> EMUL["emulation"]
    DEFAULT --> X86["x86"]
    DEFAULT --> DEOBF["deobfuscation"]

    DEOBF --> COMP["compiler"]
    DEOBF --> EMUL
    DEOBF --> X86

    SMART["smart-rename"] --> DEOBF
    SMART --> TOKIO["tokio"]
    SMART --> MISTRAL["mistralrs"]

    EMUL --> IMB["imbl"]
    EMUL --> BIG["num-bigint"]
    X86 --> ICED["iced-x86"]
    Z3_FEAT["z3"] --> Z3_DEP["z3-sys/z3"]
```
*Figure 2: Feature dependency graph mapping Cargo feature flags to internal crate capabilities and external crates.*

Sources: [dotscope/Cargo.toml:94-136]()

---

## MSRV, Lints, and Build Profiles

### Minimum Supported Rust Version (MSRV)
The workspace enforces an MSRV of **Rust 1.95** as declared in the workspace configuration file.

Sources: [Cargo.toml:6-8]()

### Strict Safety and Lint Policies
To ensure safe handling of adversarial inputs (such as packed or malformed malware binaries), `dotscope` enforces strict clippy lints and compiler lints at the crate root and workspace level. Unwrapping, indexing slicing, arithmetic side-effects, and panics are explicitly denied outside of test modules.

```rust
#![deny(unsafe_code)]
#![deny(rustdoc::broken_intra_doc_links)]
```
*Code reference for lint enforcement.*

Sources: [dotscope/Cargo.toml:28-42](), [dotscope/src/lib.rs:34-47]()

### Build Profiles
The workspace defines optimized release and benchmark profiles with fat LTO enabled to ensure high performance during disassembly, SSA lifting, and code generation.

```toml
[profile.bench]
debug = true
lto = "fat"
opt-level = 3

[profile.release]
lto = "fat"
opt-level = 3
```

Sources: [Cargo.toml:13-20]()

---

## Makefile Targets and Development Workflows

Development tasks are coordinated via a project `Makefile` which wraps cargo invocations with appropriate thread counts, release profiles, and fuzzing limits.

| Makefile Target | Command / Action | Description |
| :--- | :--- | :--- |
| `build` | `cargo build --workspace --all-features` | Builds workspace binaries and libraries. |
| `test` | `cargo test --workspace --release --all-features ...` | Runs non-doc unit and integration tests under release profile. |
| `test-doc` | `cargo test ... --doc -- --test-threads=8` | Concurrency-bounded documentation test runner. |
| `clippy` | `cargo clippy --workspace --all-features --all-targets -- -D warnings` | Executes strict clippy analysis. |
| `fuzz` | `cargo +nightly fuzz run ...` | Executes cargo-fuzz fuzzing harnesses against parsers. |
| `coverage` | `cargo llvm-cov --all-features --workspace --html` | Generates HTML code coverage reports. |
| `audit` | `cargo audit` | Performs vulnerability scanning on dependencies. |

Sources: [Makefile:21-137]()

---

## Prelude and Public API Surface

To facilitate ergonomic usage, the library exposes a prelude module containing primary entry points, abstraction tiers, and common error types.

### Primary Abstraction Tiers
1. **`CilAssemblyView`**: Raw memory-mapped assembly view providing direct zero-copy access to metadata tables, streams, and heaps.
2. **`CilObject`**: Resolved object graph providing high-level typed representations of modules, types, methods, fields, and signatures.
3. **`CilAssembly`**: Mutable assembly representation supporting change tracking, high-level method building, metadata injection, and PE regeneration.
4. **`ProjectLoader`**: Multi-assembly project resolution tool supporting dependency discovery and cross-assembly type lookups.

```rust
use dotscope::prelude::*;
```

Sources: [README.md:37-185](), [dotscope/src/lib.rs:74-83]()

---
Sources: [Cargo.toml:1-20](), [dotscope/Cargo.toml:1-136](), [dotscope-cli/Cargo.toml:1-29](), [Makefile:21-137](), [dotscope/src/lib.rs:34-95](), [README.md:37-185]()

---

# Page: Core Entrypoints: CilAssemblyView, CilObject, CilAssembly

# Core Entrypoints: CilAssemblyView, CilObject, CilAssembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/assembly/decoder.rs](dotscope/src/assembly/decoder.rs)
- [dotscope/src/assembly/encoder.rs](dotscope/src/assembly/encoder.rs)
- [dotscope/src/cilassembly/cleanup/compaction.rs](dotscope/src/cilassembly/cleanup/compaction.rs)
- [dotscope/src/cilassembly/mod.rs](dotscope/src/cilassembly/mod.rs)
- [dotscope/src/cilassembly/writer/generator.rs](dotscope/src/cilassembly/writer/generator.rs)
- [dotscope/src/cilassembly/writer/heaps/streaming.rs](dotscope/src/cilassembly/writer/heaps/streaming.rs)
- [dotscope/src/emulation/engine/dispatch.rs](dotscope/src/emulation/engine/dispatch.rs)
- [dotscope/src/error.rs](dotscope/src/error.rs)
- [dotscope/src/file/mod.rs](dotscope/src/file/mod.rs)
- [dotscope/src/file/parser.rs](dotscope/src/file/parser.rs)
- [dotscope/src/file/pe.rs](dotscope/src/file/pe.rs)
- [dotscope/src/metadata/cilassemblyview.rs](dotscope/src/metadata/cilassemblyview.rs)
- [dotscope/src/metadata/cilobject.rs](dotscope/src/metadata/cilobject.rs)
- [dotscope/src/metadata/cor20header.rs](dotscope/src/metadata/cor20header.rs)
- [dotscope/src/metadata/root.rs](dotscope/src/metadata/root.rs)
- [dotscope/src/metadata/tables/module/loader.rs](dotscope/src/metadata/tables/module/loader.rs)
- [dotscope/src/metadata/typesystem/encoder.rs](dotscope/src/metadata/typesystem/encoder.rs)
- [dotscope/src/project/mod.rs](dotscope/src/project/mod.rs)

</details>



## Purpose and Scope

This page details the three primary abstraction tiers provided by `dotscope` for interacting with .NET assemblies, alongside `ProjectLoader` for managing multi-assembly projects. Depending on whether an operation requires raw metadata layout preservation, high-level semantic analysis, or mutable assembly editing and binary regeneration, `dotscope` exposes distinct architectural entrypoints:

1. **`CilAssemblyView`**: A lightweight, raw, read-only view of metadata heaps and tables (`[dotscope/src/metadata/cilassemblyview.rs]()`).
2. **`CilObject`**: A resolved, high-level object graph optimized for static analysis, type resolution, and querying (`[dotscope/src/metadata/cilobject.rs]()`).
3. **`CilAssembly`**: A mutable, copy-on-write assembly wrapper equipped with change tracking and a PE writer pipeline for modification and recompilation (`[dotscope/src/cilassembly/mod.rs]()`).

---

## The Three Abstraction Tiers

`dotscope` decouples file parsing, structural analysis, and assembly writing into separate layers. The following diagram maps these conceptual tiers directly to their implementation code entities.

### Diagram: Abstraction Tiers to Code Entities

```mermaid
graph TD
    subgraph "Raw View Tier"
        A["FileAbstraction"] --> B["CilAssemblyView"]
        B --> C["CilAssemblyViewData"]
    end

    subgraph "Analysis Tier"
        A --> D["CilObject"]
        D --> E["CilObjectData"]
    end

    subgraph "Mutation Tier"
        B --> F["CilAssembly"]
        F --> G["AssemblyChanges"]
        G --> H["PeGenerator"]
    end

    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [dotscope/src/file/mod.rs:141-204](), [dotscope/src/metadata/cilassemblyview.rs:130-173](), [dotscope/src/metadata/cilobject.rs:23-38](), [dotscope/src/cilassembly/mod.rs:103-109]()*

---

## 1. Raw View (`CilAssemblyView`)

`CilAssemblyView` (`[dotscope/src/metadata/cilassemblyview.rs:23-24]()`) provides a read-only representation maintaining a 1:1 mapping with the underlying PE binary structures. Unlike `CilObject`, it performs no semantic resolution of types, method signatures, or cross-references.

### Implementation Details
- Uses the `ouroboros` self-referencing crate to bind parsed metadata streams (`#Strings`, `#US`, `#GUID`, `#Blob`) directly to the memory-mapped `File` buffer (`[dotscope/src/metadata/cilassemblyview.rs:110-173]`).
- Exposes raw metadata tables via `CilAssemblyView::tables()` (`[dotscope/src/metadata/cilassemblyview.rs:27-31]`).
- Serves as the base representation required to instantiate a mutable `CilAssembly` via `CilAssemblyView::to_owned()` (`[dotscope/src/metadata/cilassemblyview.rs:34-35]()`, `[dotscope/src/metadata/cilassemblyview.rs:70-71]`).

```rust
use dotscope::CilAssemblyView;
use std::path::Path;

let view = CilAssemblyView::from_path(Path::new("assembly.dll"))?;
if let Some(tables) = view.tables() {
    println!("Schema version: {}.{}", tables.major_version, tables.minor_version);
}
```
*Sources: [dotscope/src/metadata/cilassemblyview.rs:1-128]*

---

## 2. Resolved Object Graph (`CilObject`)

`CilObject` (`[dotscope/src/metadata/cilobject.rs:23-24]`) is the primary entrypoint for static analysis, code inspection, and querying .NET assemblies. It builds a fully resolved type system, resolves method bodies, validates structural integrity, and constructs metadata indices.

### Implementation Details
- Loaded via constructors such as `CilObject::from_path()`, `CilObject::from_mem()`, or `CilObject::from_view()` (`[dotscope/src/metadata/cilobject.rs:27-38]`).
- Accepts a `ValidationConfig` (e.g., `ValidationConfig::minimal()` or `ValidationConfig::strict()`) to control format verification during loading (`[dotscope/src/metadata/cilobject.rs:110-125]`).
- Provides high-level iterators and accessors for types (`CilObject::types()`), methods (`CilObject::methods()`), imports/exports (`CilObject::imports()`), and resources (`CilObject::resources()`) (`[dotscope/src/metadata/cilobject.rs:50-55]`).

```rust
use dotscope::CilObject;
use std::path::Path;

let assembly = CilObject::from_path(Path::new("tests/samples/mono_4.8/mscorlib.dll"))?;
let types = assembly.types();
let methods = assembly.methods();
println!("Found {} types and {} methods", types.len(), methods.len());
```
*Sources: [dotscope/src/metadata/cilobject.rs:1-170]*

---

## 3. Mutable Assembly (`CilAssembly`)

`CilAssembly` (`[dotscope/src/cilassembly/mod.rs:103]`) provides an editing and modification layer over a `CilAssemblyView`. It implements copy-on-write semantics where original metadata remains untouched, and modifications are tracked lazily.

### Change Tracking and Writing Data Flow
When modifications occur, changes are routed through `AssemblyChanges` and committed to a new PE file via `PeGenerator`.

```mermaid
graph TD
    A["CilAssembly::new(CilAssemblyView)"] --> B["CilAssembly::string_add() / add_table_row()"]
    B --> C["AssemblyChanges"]
    C --> D["mark_unreferenced_heap_entries"]
    D --> E["PeGenerator::generate"]
    E --> F["stream_strings_heap / stream_blob_heap"]
    F --> G["apply_all_fixups"]
    G --> H["Output / Disk File"]

    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [dotscope/src/cilassembly/mod.rs:60-82](), [dotscope/src/cilassembly/changes/mod.rs](), [dotscope/src/cilassembly/writer/generator.rs:1-182]()*

### Key Operations
- **Heap Additions**: Methods like `assembly.string_add()`, `assembly.blob_add()`, and `assembly.guid_add()` return tracked indices for cross-referencing (`[dotscope/src/cilassembly/mod.rs:58-70]`).
- **Compaction**: `mark_unreferenced_heap_entries` purges unreferenced strings, blobs, and GUIDs during cleanup (`[dotscope/src/cilassembly/cleanup/compaction.rs:88-107]`).
- **Persistence**: Serializes the modified assembly to disk using `assembly.to_file()` or memory via `assembly.to_memory()` (`[dotscope/src/cilassembly/mod.rs:92-95]`).

---

## Multi-Assembly Management via `ProjectLoader`

For analyzing or modifying applications spanning multiple linked assemblies (such as plugins or multi-module .NET applications), `ProjectLoader` (`[dotscope/src/project/mod.rs]`) coordinates loading dependencies and resolving cross-assembly tokens.

### Functionality
- Resolves assembly references (`AssemblyRef`) against a search path or loaded workspace context.
- Manages shared type resolution scopes across multiple `CilObject` instances.
- Enables transitive dependency analysis for call graphs and inter-assembly static analysis.

---

## Summary: When to Use Each Entrypoint

| Requirement | Recommended Entrypoint | Crate / Module Path |
| :--- | :--- | :--- |
| Zero-copy, raw binary/metadata inspection or pre-editing preparation | `CilAssemblyView` | `[dotscope/src/metadata/cilassemblyview.rs]()` |
| Static analysis, CFG/SSA conversion, querying types, methods, and opcodes | `CilObject` | `[dotscope/src/metadata/cilobject.rs]()` |
| Inserting/updating table rows, patching strings/blobs, and rewriting assemblies | `CilAssembly` | `[dotscope/src/cilassembly/mod.rs]()` |
| Managing multi-assembly workspaces and cross-reference resolution | `ProjectLoader` | `[dotscope/src/project/mod.rs]()` |

*Sources: [dotscope/src/metadata/cilassemblyview.rs](), [dotscope/src/metadata/cilobject.rs](), [dotscope/src/cilassembly/mod.rs](), [dotscope/src/project/mod.rs]()*

---

# Page: PE and Metadata Layer

# PE and Metadata Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/assembly/decoder.rs](dotscope/src/assembly/decoder.rs)
- [dotscope/src/assembly/encoder.rs](dotscope/src/assembly/encoder.rs)
- [dotscope/src/file/mod.rs](dotscope/src/file/mod.rs)
- [dotscope/src/file/parser.rs](dotscope/src/file/parser.rs)
- [dotscope/src/metadata/cilassemblyview.rs](dotscope/src/metadata/cilassemblyview.rs)
- [dotscope/src/metadata/cor20header.rs](dotscope/src/metadata/cor20header.rs)
- [dotscope/src/metadata/identity/cryptographic.rs](dotscope/src/metadata/identity/cryptographic.rs)
- [dotscope/src/metadata/method/mod.rs](dotscope/src/metadata/method/mod.rs)
- [dotscope/src/metadata/query.rs](dotscope/src/metadata/query.rs)
- [dotscope/src/metadata/resolver.rs](dotscope/src/metadata/resolver.rs)
- [dotscope/src/metadata/root.rs](dotscope/src/metadata/root.rs)
- [dotscope/src/metadata/typesystem/base.rs](dotscope/src/metadata/typesystem/base.rs)
- [dotscope/src/metadata/typesystem/builder.rs](dotscope/src/metadata/typesystem/builder.rs)
- [dotscope/src/metadata/typesystem/mod.rs](dotscope/src/metadata/typesystem/mod.rs)
- [dotscope/src/metadata/typesystem/resolver.rs](dotscope/src/metadata/typesystem/resolver.rs)
- [dotscope/src/utils/lazylist.rs](dotscope/src/utils/lazylist.rs)

</details>



## Purpose and Scope

The PE and Metadata Layer is responsible for ingesting, parsing, and resolving Portable Executable (PE) binaries containing .NET Common Language Infrastructure (CLI) assemblies in accordance with the ECMA-335 specification. It bridges raw file bytes and structured semantic analysis by managing memory-mapped file access, goblin-based PE parsing [dotscope/src/file/mod.rs:12-13], COR20 header validation [dotscope/src/metadata/cor20header.rs:10-11], metadata stream and heap discovery (`#Strings`, `#US`, `#Blob`, `#GUID`) [dotscope/src/metadata/root.rs:72-74], metadata table loading, type system resolution [dotscope/src/metadata/resolver.rs:7-10], CIL method body disassembly [dotscope/src/metadata/method/mod.rs:3-5], and structural validation.

As a parent page, this section outlines the architecture of the PE and metadata parsing pipeline. For granular implementation details, refer to the child pages:
- [File Parsing: PE, COR20 Header, Metadata Root](#2.1)
- [Streams, Heaps and Signature Parsing](#2.2)
- [Tables, Type System and Resolution](#2.3)
- [Method Bodies and Exception Regions](#2.4)
- [Validation Framework](#2.5)

```mermaid
graph TD
    subgraph "Natural Language Space"
        PE["PE Binary File"]
        CLR["CLR Header"]
        RootMeta["Metadata Root & Heaps"]
        Tables["ECMA-335 Tables"]
        Resolver["Type & Token Resolution"]
        MethodBody["Method Bodies & CIL"]
    end

    subgraph "Code Entity Space"
        FileStruct["dotscope::file::File"]
        CorHeader["dotscope::metadata::cor20header::Cor20Header"]
        RootStruct["dotscope::metadata::root::Root"]
        TablesHeader["dotscope::metadata::streams::TablesHeader"]
        TokenRes["dotscope::metadata::resolver::TokenResolver"]
        MethodStruct["dotscope::metadata::method::Method"]
    end

    PE --> FileStruct
    CLR --> CorHeader
    RootMeta --> RootStruct
    Tables --> TablesHeader
    Resolver --> TokenRes
    MethodBody --> MethodStruct
```
Sources: [dotscope/src/file/mod.rs:12-22](), [dotscope/src/metadata/cor20header.rs:21-25](), [dotscope/src/metadata/root.rs:91-97](), [dotscope/src/metadata/resolver.rs:53-56](), [dotscope/src/metadata/method/mod.rs:20-25]()

---

## 2.1 File Parsing: PE, COR20 Header, Metadata Root

The file parsing infrastructure handles memory-mapped file or in-memory buffer loading using copy-on-write abstractions (`CowFile`) [dotscope/src/file/mod.rs:29-32]. It relies on `goblin` for initial PE/COFF header extraction [dotscope/src/file/mod.rs:12-13] and implements automatic PE header repair for malformed or obfuscated binaries [dotscope/src/file/mod.rs:16-16]. Once the PE structure is mounted, the parser locates the `IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR` data directory to parse the 72-byte COR20 header (`Cor20Header`) [dotscope/src/metadata/cor20header.rs:9-11]. 

The COR20 header points directly to the metadata root (`Root`), identified by the magic signature `0x424A5342` ("BSJB") [dotscope/src/metadata/root.rs:49-50,108-109]. The metadata root exposes version strings [dotscope/src/metadata/root.rs:112-113] and the stream directory header list [dotscope/src/metadata/root.rs:115-116], which maps out physical locations for heaps and tables.

For full details on memory-mapping, goblin integration, RVA translation, and malformed PE repair, see [File Parsing: PE, COR20 Header, Metadata Root](#2.1).

```rust,no_run
use dotscope::File;
use std::path::Path;

let file = File::from_path(Path::new("tests/samples/WindowsBase.dll"))?;
if let Some((clr_rva, clr_size)) = file.clr() {
    println!("CLR header found at RVA 0x{:x}, size: {}", clr_rva, clr_size);
}
# Ok::<(), dotscope::Error>(())
```
Sources: [dotscope/src/file/mod.rs:50-62](), [dotscope/src/metadata/cor20header.rs:36-44](), [dotscope/src/metadata/root.rs:133-158]()

---

## 2.2 Streams, Heaps and Signature Parsing

Metadata streams store variable-length textual, binary, and cryptographic data referenced by metadata tables. The four primary heaps managed by `CilAssemblyViewData` include:
- **`#Strings`**: Null-terminated UTF-8 string heap for type, member, and namespace identifiers [dotscope/src/metadata/cilassemblyview.rs:161-162].
- **`#US`**: User strings heap storing UTF-16 encoded string literals referenced by `ldstr` instructions [dotscope/src/metadata/cilassemblyview.rs:164-165].
- **`#GUID`**: GUID heap containing 16-byte binary identifiers [dotscope/src/metadata/cilassemblyview.rs:167-168].
- **`#Blob`**: Binary blob heap containing signatures, custom attribute data, marshalling descriptors, and security permission sets [dotscope/src/metadata/cilassemblyview.rs:170-171].

For details on signature parsing, blob decoders, encoders, and custom attribute extraction, see [Streams, Heaps and Signature Parsing](#2.2).

Sources: [dotscope/src/metadata/cilassemblyview.rs:161-171]()

---

## 2.3 Tables, Type System and Resolution

The metadata tables stream (`#~` or `#-`) contains fixed-width records organized into standard ECMA-335 tables (e.g., `TypeDef`, `MethodDef`, `Field`, `TypeRef`, `MemberRef`). To avoid memory explosion from empty metadata fields, collections use lazily-allocated append-only lists (`LazyList`) [dotscope/src/utils/lazylist.rs:30-35].

Type resolution bridges signature-level types (`TypeRegistry`, `TypeResolver`) with token-level cross-table lookups (`TokenResolver`) [dotscope/src/metadata/resolver.rs:12-17]. `TokenResolver` normalizes cross-table indirection, translating external type references (`TypeRef`) to local definitions (`TypeDef`), and resolving `MemberRef` tokens to `MethodDef` or `FieldDef` records [dotscope/src/metadata/resolver.rs:7-10].

For details on metadata table loading, the token model, type resolution, inheritance graphs, and dependency analysis, see [Tables, Type System and Resolution](#2.3).

```rust,no_run
use dotscope::CilObject;
use dotscope::metadata::token::Token;

let assembly = CilObject::from_path("tests/samples/WindowsBase.dll")?;
let resolver = assembly.resolver();
let member_ref = Token::new(0x0A000001);
if let Some(method_def) = resolver.resolve_method(member_ref) {
    println!("Resolved MemberRef to MethodDef: 0x{:08X}", method_def.value());
}
# Ok::<(), dotscope::Error>(())
```
Sources: [dotscope/src/metadata/resolver.rs:7-34](), [dotscope/src/utils/lazylist.rs:30-35]()

---

## 2.4 Method Bodies and Exception Regions

Method bodies in .NET binaries are referenced via RVAs in the `MethodDef` table and parsed according to tiny or fat header specifications [dotscope/src/metadata/method/mod.rs:91-94]. The decoding pipeline transforms raw bytecode into basic block structures and instruction iterators while integrating CIL exception handler regions (`try`, `catch`, `finally`, `fault`) [dotscope/src/metadata/method/mod.rs:21-24,94-94].

Instruction decoding and encoding share underlying instruction metadata tables (`INSTRUCTIONS`, `INSTRUCTIONS_FE`) to maintain exact parity between disassembly and assembly operations [dotscope/src/assembly/encoder.rs:3-5,60-63].

For details on method headers, exception clauses, CIL instruction decoding, and branch label fixups, see [Method Bodies and Exception Regions](#2.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawBytes["Method Body Bytecode"]
        HeaderParser["Tiny/Fat Header Parser"]
        DecoderEngine["Basic Block Disassembler"]
        InstructionStream["Instruction Iterator"]
    end

    subgraph "Code Entity Space"
        ParserType["dotscope::file::parser::Parser"]
        MethodBodyStruct["dotscope::metadata::method::MethodBody"]
        DecoderType["dotscope::assembly::decoder::Decoder"]
        IterType["dotscope::metadata::method::InstructionIterator"]
    end

    RawBytes --> ParserType
    HeaderParser --> MethodBodyStruct
    DecoderEngine --> DecoderType
    InstructionStream --> IterType
```
Sources: [dotscope/src/metadata/method/mod.rs:12-25](), [dotscope/src/assembly/decoder.rs:1-14](), [dotscope/src/assembly/encoder.rs:1-11]()

---

## 2.5 Validation Framework

The validation framework evaluates assembly structural integrity against ECMA-335 constraints. It provides configurable validation profiles (`ValidationConfig` presets for analysis vs. strict checking) and executes checks spanning raw vs. owned table validators, token relationship validation, header constraints, and heap consistency [dotscope/src/metadata/cilassemblyview.rs:125-125]. Validation issues are aggregated into structured diagnostic reports (`ValidationResult`) [dotscope/src/metadata/cilassemblyview.rs:120-121].

For details on validators, configuration presets, constraint scanners, and diagnostic collection, see [Validation Framework](#2.5).

Sources: [dotscope/src/metadata/cilassemblyview.rs:120-127]()

---

# Page: File Parsing: PE, COR20 Header, Metadata Root

# File Parsing: PE, COR20 Header, Metadata Root

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/assembly/decoder.rs](dotscope/src/assembly/decoder.rs)
- [dotscope/src/assembly/encoder.rs](dotscope/src/assembly/encoder.rs)
- [dotscope/src/file/mod.rs](dotscope/src/file/mod.rs)
- [dotscope/src/file/parser.rs](dotscope/src/file/parser.rs)
- [dotscope/src/file/repair.rs](dotscope/src/file/repair.rs)
- [dotscope/src/metadata/cilassemblyview.rs](dotscope/src/metadata/cilassemblyview.rs)
- [dotscope/src/metadata/cor20header.rs](dotscope/src/metadata/cor20header.rs)
- [dotscope/src/metadata/root.rs](dotscope/src/metadata/root.rs)
- [dotscope/tests/deobfuscation.rs](dotscope/tests/deobfuscation.rs)

</details>



This leaf page covers the low-level file loading, Portable Executable (PE) parsing, COR20 header extraction, metadata root discovery, and automated PE repair mechanisms used by `dotscope` to ingest malformed or standard .NET assemblies.

---

## 1. Memory-Mapped File Access and the `File` Abstraction

`dotscope` unifies binary access through the `File` struct backed by copy-on-write (`CowFile`) buffers [dotscope/src/file/mod.rs:27-32](). This design permits zero-copy access when loading physical files from disk via memory mapping, as well as safe in-memory buffer analysis for dynamic payloads [dotscope/src/file/mod.rs:30-31]().

The `File` structure encapsulates the parsed PE information [dotscope/src/file/mod.rs:141-148](), exposing helper queries for image bases, section tables, and RVA-to-file-offset translations [dotscope/src/file/mod.rs:36-40]().

```rust
// Typical loading flow via File
let file = File::from_path(Path::new("tests/samples/WindowsBase.dll"))?;
let image_base = file.imagebase();
let sections = file.sections();
```

Sources: `[dotscope/src/file/mod.rs:1-41]()`, `[dotscope/src/file/mod.rs:141-152]()`

---

## 2. Goblin-Based PE Parsing and Address Translation

PE parsing is driven by the `goblin` crate (`goblin::pe::PE`) [dotscope/src/file/mod.rs:128](). `File` delegates structure decoding of DOS headers, COFF headers, optional headers, and section tables to goblin, while maintaining internal maps to resolve Virtual Addresses (RVAs) to physical file offsets [dotscope/src/file/mod.rs:36-40]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["LoadFromDiskOrMemory"] --> B["CowFile"]
        B --> C["goblin::pe::PE"]
        C --> D["dotscope::file::File"]
        D --> E["rva_to_offset"]
    end
```
*Figure 1: PE Ingestion and RVA translation pipeline bridging loading mechanisms to `dotscope::file::File`.*

Sources: `[dotscope/src/file/mod.rs:35-41](), [dotscope/src/file/mod.rs:128]()`

---

## 3. Transparent PE Repair Framework

Many real-world obfuscated or packed binaries (e.g., assemblies processed by BitMono or BitDotNet) intentionally corrupt PE headers, signatures, or .NET directories to impede analysis. `dotscope` implements an automated pre-load repair module (`dotscope::file::repair`) that inspects and patches raw byte arrays or `CowFile` overlays before standard parsing occurs [dotscope/src/file/repair.rs:1-16]().

### Supported Repair Actions (`RepairAction`)

| Corruption Pattern | Source Packer / Tool | Action Taken / Restored Values |
|-------------------|----------------------|--------------------------------|
| PE Signature Corruption | BitDotNet | Restores `0x00014550` to standard `0x00004550` (`PE_SIGNATURE`) [dotscope/src/file/repair.rs:10-11]() |
| CLR Header Zeroing | BitDotNet / BitDecompiler | Restores size (`0` $\to$ `72`) and major runtime version (`0` $\to$ `2`) [dotscope/src/file/repair.rs:11]() |
| Data Directory Count Inflation | BitMono | Corrects `NumberOfRvaAndSizes` from `0x13` to `0x10` [dotscope/src/file/repair.rs:12]() |
| .NET Directory Size Zeroing | BitMono | Restores .NET header size to `72` bytes [dotscope/src/file/repair.rs:13]() |

The entry points `repair_pe` and `repair_pe_cow` execute these updates sequentially:
1. PE signature check (mandatory for goblin parsing) [dotscope/src/file/repair.rs:111-112]()
2. Optional header and data directory count corrections [dotscope/src/file/repair.rs:113]()
3. CLR header and metadata RVA reconstruction [dotscope/src/file/repair.rs:114]()

Sources: `[dotscope/src/file/repair.rs:1-137]()`

---

## 4. COR20 Header Parsing

The Common Language Infrastructure (CLI) header—commonly referred to as the COR20 header—resides in the `IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR` data directory [dotscope/src/metadata/cor20header.rs:3-5](). It is represented by `Cor20Header` and has a fixed size of 72 bytes [dotscope/src/metadata/cor20header.rs:9, 156]().

### Key Fields and Flags

`Cor20Header` extracts runtime requirements, metadata directory locations, entry point tokens, and operational flags [dotscope/src/metadata/cor20header.rs:16-19](). Runtime characteristics are exposed via the `Cor20Flags` bitflags structure [dotscope/src/metadata/cor20header.rs:92-98]():

- `Cor20Flags::IL_ONLY` (`0x0001`) [dotscope/src/metadata/cor20header.rs:102-103]()
- `Cor20Flags::REQUIRED_32BIT` (`0x0002`) [dotscope/src/metadata/cor20header.rs:104-105]()
- `Cor20Flags::STRONG_NAME_SIGNED` (`0x0008`) [dotscope/src/metadata/cor20header.rs:108-109]()
- `Cor20Flags::PREFERRED_32BIT` (`0x0002_0000`) [dotscope/src/metadata/cor20header.rs:114-115]()

Sources: `[dotscope/src/metadata/cor20header.rs:1-116](), [dotscope/src/metadata/cor20header.rs:150-169]()`

---

## 5. Metadata Root and Stream Discovery

Parsed via `Root::read`, the metadata root acts as the container for the ECMA-335 stream directory [dotscope/src/metadata/root.rs:1-11]() and begins with the magic signature `CIL_HEADER_MAGIC` (`0x424A_5342`, corresponding to ASCII `"BSJB"`) [dotscope/src/metadata/root.rs:49-50]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        F["Cor20Header"] --> G["Root::read"]
        G --> H["CIL_HEADER_MAGIC"]
        H --> I["StreamHeader"]
        I --> J["#Strings"]
        I --> K["#Blob"]
        I --> L["#GUID"]
        I --> M["#US"]
        I --> N["#~ or #-"]
    end
```
*Figure 2: Metadata root extraction routing binary slices into heap and table stream handles via `Root` and `StreamHeader`.*

### Stream Directory Layout
The metadata root describes up to `MAX_STREAM_COUNT` (`6`) streams containing structural data [dotscope/src/metadata/root.rs:72-74]():
- `#~` or `#-`: Compressed or uncompressed metadata tables [dotscope/src/metadata/root.rs:123]()
- `#Strings`: Heap for assembly and member identifiers [dotscope/src/metadata/root.rs:124]()
- `#GUID`: 128-bit identifiers [dotscope/src/metadata/root.rs:125]()
- `#Blob`: Signatures, custom attributes, and raw binary objects [dotscope/src/metadata/root.rs:126]()
- `#US`: User string literals [dotscope/src/metadata/root.rs:127]()

Sources: `[dotscope/src/metadata/root.rs:1-128]()`

---

# Page: Streams, Heaps and Signature Parsing

# Streams, Heaps and Signature Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/runtime/bcl/text/encoding.rs](dotscope/src/emulation/runtime/bcl/text/encoding.rs)
- [dotscope/src/metadata/customattributes/encoder.rs](dotscope/src/metadata/customattributes/encoder.rs)
- [dotscope/src/metadata/customattributes/parser.rs](dotscope/src/metadata/customattributes/parser.rs)
- [dotscope/src/metadata/customattributes/types.rs](dotscope/src/metadata/customattributes/types.rs)
- [dotscope/src/metadata/security/builders.rs](dotscope/src/metadata/security/builders.rs)
- [dotscope/src/metadata/security/permissionset.rs](dotscope/src/metadata/security/permissionset.rs)
- [dotscope/src/metadata/signatures/mod.rs](dotscope/src/metadata/signatures/mod.rs)
- [dotscope/src/metadata/signatures/parser.rs](dotscope/src/metadata/signatures/parser.rs)
- [dotscope/src/metadata/signatures/types.rs](dotscope/src/metadata/signatures/types.rs)
- [dotscope/src/metadata/streams/blob.rs](dotscope/src/metadata/streams/blob.rs)
- [dotscope/src/metadata/streams/strings.rs](dotscope/src/metadata/streams/strings.rs)
- [dotscope/src/metadata/streams/userstrings.rs](dotscope/src/metadata/streams/userstrings.rs)
- [dotscope/src/metadata/typesystem/primitives.rs](dotscope/src/metadata/typesystem/primitives.rs)
- [dotscope/src/utils/io.rs](dotscope/src/utils/io.rs)

</details>



## Purpose and Scope

This page details the implementation of ECMA-335 metadata heaps (`#Strings`, `#US`, `#Blob`, and `#GUID`), the binary signature parsing engine (`SignatureParser`), custom attribute serialization and parsing, declarative security permission sets, and low-level binary reading utilities within `dotscope`. These components form the foundational layer for interpreting raw metadata byte streams into structured, type-safe data entities utilized by analysis and compilation passes.

Sources: 
- `dotscope/src/metadata/streams/strings.rs:1-50`()
- `dotscope/src/metadata/streams/userstrings.rs:1-40`()
- `dotscope/src/metadata/streams/blob.rs:1-35`()
- `dotscope/src/metadata/signatures/parser.rs:1-50`()

---

## Metadata Heaps: `#Strings`, `#US`, `#Blob`, and `#GUID`

The .NET metadata root organizes variable-length data into distinct heaps. `dotscope` provides zero-copy and safe access wrappers for each heap type to retrieve identifiers, user literals, binary signatures, and unique identifiers.

### Heap Structures and Code Entities

- **`Strings` (`#Strings`)**: Stores UTF-8 encoded identifier strings (namespace names, type names, member names). It enforces a mandatory null byte at offset `0` and contiguous null-terminated UTF-8 sequences. Accessed via `Strings::get` [dotscope/src/metadata/streams/strings.rs:1-68]().
- **`UserStrings` (`#US`)**: Stores user-defined string literals encoded in UTF-16 with length prefixes and a trailing terminal byte. Accessed via `UserStrings::get` [dotscope/src/metadata/streams/userstrings.rs:1-136]().
- **`Blob` (`#Blob`)**: Stores variable-length binary chunks prefixed with compressed integer sizes. Used for method signatures, field signatures, and custom attributes. Accessed via `Blob::get` [dotscope/src/metadata/streams/blob.rs:1-80]().

```mermaid
graph TD
    Root["MetadataRoot"] --> Strings["Strings Heap (#Strings)"]
    Root --> US["UserStrings Heap (#US)"]
    Root --> Blob["Blob Heap (#Blob)"]
    
    Strings -->| "Strings::get(offset)" | UTF8["UTF-8 Identifier"]
    US -->| "UserStrings::get(offset)" | UTF16["UTF-16 Literal"]
    Blob -->| "Blob::get(offset)" | Binary["Compressed Size + Binary Chunk"]
```
Sources: 
- `dotscope/src/metadata/streams/strings.rs:1-70`()
- `dotscope/src/metadata/streams/userstrings.rs:1-137`()
- `dotscope/src/metadata/streams/blob.rs:1-119`()

---

## Blob Signature Parser Architecture

The binary signature parsing engine processes method, field, property, local variable, and type specification signatures according to ECMA-335 Partition II, Section 23.2. 

### Core Parser Components

- **`SignatureParser`**: The core struct maintaining stream reading state, bounded recursion tracking, and safety checks [dotscope/src/metadata/signatures/parser.rs:9-21]().
- **`SIGNATURE_HEADER`**: Constants identifying signature types at the start of a blob (`FIELD`, `LOCAL_SIG`, `PROPERTY`, `GENRICINST`) [dotscope/src/metadata/signatures/parser.rs:138-147]().
- **`CALLING_CONVENTION`**: Flags for decoding method calling conventions (`DEFAULT`, `HASTHIS`, `EXPLICITTHIS`, `GENERIC`, `VARARG`) [dotscope/src/metadata/signatures/parser.rs:159-160]().

```mermaid
graph TD
    BlobData["Blob Heap Data"] --> Parser["SignatureParser"]
    Parser --> HeaderCheck{"Check Header"}
    HeaderCheck -->| "SIGNATURE_HEADER::FIELD" | ParseField["Parse SignatureField"]
    HeaderCheck -->| "SIGNATURE_HEADER::LOCAL_SIG" | ParseLocals["Parse SignatureLocalVariables"]
    HeaderCheck -->| "CALLING_CONVENTION" | ParseMethod["Parse SignatureMethod"]
    
    Parser --> DepthCheck["Nesting Depth Protection (Max 1000)"]
    DepthCheck --> TypeParser["Iterative TypeSignature Parser"]
```
Sources: 
- `dotscope/src/metadata/signatures/parser.rs:1-160`()

---

## Custom Attribute Parsing and Encoding

Custom attributes store serialized constructor arguments and named field/property assignments in the `#Blob` heap. `dotscope` provides complete bidirectional support for parsing and encoding attributes.

### Parsing Pipeline
1. **Prolog Validation**: Verifies the `0x0001` prolog marker [dotscope/src/metadata/customattributes/parser.rs:65-66]().
2. **Fixed Arguments**: Decodes constructor parameters type-safely using `CilFlavor` type mappings from constructor parameter definitions [dotscope/src/metadata/customattributes/parser.rs:15-18]().
3. **Named Arguments**: Parses field or property assignments prefixed by `SERIALIZATION_TYPE` tags using `parse_custom_attribute_blob` [dotscope/src/metadata/customattributes/parser.rs:40-52]().

### Encoding Pipeline
`encode_custom_attribute_value` serializes `CustomAttributeValue` structures back into raw ECMA-335 compliant byte vectors, ensuring round-trip fidelity [dotscope/src/metadata/customattributes/encoder.rs:108-177]().

Sources: 
- `dotscope/src/metadata/customattributes/parser.rs:1-120`()
- `dotscope/src/metadata/customattributes/encoder.rs:1-177`()

---

## Declarative Security Permission Sets

.NET assemblies utilize Code Access Security (CAS) permission sets stored in the `DeclSecurity` metadata table. 

### Key Components
- **`PermissionSet`**: Represents collections of security permissions, supporting binary legacy format, XML format, and Unicode serialized layouts [dotscope/src/metadata/security/permissionset.rs:1-75]().
- **`PermissionSetBuilder`**: Provides a fluent API for programmatically constructing permission sets and individual permissions (e.g., `SecurityPermission`, `FileIOPermission`) [dotscope/src/metadata/security/builders.rs:1-147]().
- **Encoding Formats**: Encodes built permission sets into binary or XML representations via `PermissionSetFormat` [dotscope/src/metadata/security/builders.rs:33-43]().

Sources: 
- `dotscope/src/metadata/security/permissionset.rs:1-100`()
- `dotscope/src/metadata/security/builders.rs:1-150`()

---

## Low-Level Binary Reading and Encoding Utilities

Safe reading and writing of primitive types, compressed integers, and endian-aware fields are handled through the `CilIO` trait and helper functions.

- **Endianness Support**: Provides little-endian and big-endian read/write functions (`read_le`, `read_le_at`, `write_le`, etc.) [dotscope/src/utils/io.rs:20-42]().
- **Compressed Integers**: Variable-length integer decoding for sizes and indices (1-byte, 2-byte, and 4-byte encodings) [dotscope/src/metadata/streams/blob.rs:16-21]().
- **Bounds Checking**: Prevents buffer overruns by returning `ParseFailure::OutOfBounds` on exhausted buffers [dotscope/src/utils/io.rs:145-149]().

Sources: 
- `dotscope/src/utils/io.rs:1-155`()
- `dotscope/src/metadata/streams/blob.rs:14-22`()

---

# Page: Tables, Type System and Resolution

# Tables, Type System and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/engine/dispatch.rs](dotscope/src/emulation/engine/dispatch.rs)
- [dotscope/src/error.rs](dotscope/src/error.rs)
- [dotscope/src/file/pe.rs](dotscope/src/file/pe.rs)
- [dotscope/src/metadata/cilobject.rs](dotscope/src/metadata/cilobject.rs)
- [dotscope/src/metadata/dependencies/analyzer.rs](dotscope/src/metadata/dependencies/analyzer.rs)
- [dotscope/src/metadata/dependencies/graph.rs](dotscope/src/metadata/dependencies/graph.rs)
- [dotscope/src/metadata/identity/cryptographic.rs](dotscope/src/metadata/identity/cryptographic.rs)
- [dotscope/src/metadata/loader/inheritance.rs](dotscope/src/metadata/loader/inheritance.rs)
- [dotscope/src/metadata/method/mod.rs](dotscope/src/metadata/method/mod.rs)
- [dotscope/src/metadata/query.rs](dotscope/src/metadata/query.rs)
- [dotscope/src/metadata/resolver.rs](dotscope/src/metadata/resolver.rs)
- [dotscope/src/metadata/tables/module/loader.rs](dotscope/src/metadata/tables/module/loader.rs)
- [dotscope/src/metadata/typesystem/base.rs](dotscope/src/metadata/typesystem/base.rs)
- [dotscope/src/metadata/typesystem/builder.rs](dotscope/src/metadata/typesystem/builder.rs)
- [dotscope/src/metadata/typesystem/encoder.rs](dotscope/src/metadata/typesystem/encoder.rs)
- [dotscope/src/metadata/typesystem/mod.rs](dotscope/src/metadata/typesystem/mod.rs)
- [dotscope/src/metadata/typesystem/resolver.rs](dotscope/src/metadata/typesystem/resolver.rs)
- [dotscope/src/metadata/validation/validators/owned/constraints/types.rs](dotscope/src/metadata/validation/validators/owned/constraints/types.rs)
- [dotscope/src/metadata/validation/validators/owned/relationships/circularity.rs](dotscope/src/metadata/validation/validators/owned/relationships/circularity.rs)
- [dotscope/src/metadata/validation/validators/owned/relationships/dependency.rs](dotscope/src/metadata/validation/validators/owned/relationships/dependency.rs)
- [dotscope/src/metadata/validation/validators/owned/types/dependency.rs](dotscope/src/metadata/validation/validators/owned/types/dependency.rs)
- [dotscope/src/metadata/validation/validators/owned/types/inheritance.rs](dotscope/src/metadata/validation/validators/owned/types/inheritance.rs)
- [dotscope/src/utils/lazylist.rs](dotscope/src/utils/lazylist.rs)

</details>



## Purpose and Scope
This page covers the metadata table architecture, token model, type system builder and resolver, lazy evaluation lists, metadata query mechanisms, multi-pass inheritance resolution, and assembly dependency graph analysis within `dotscope`. It details how raw ECMA-335 binary metadata tables are parsed, loaded, and transformed into high-level, thread-safe owned type and method graphs.

Sources: `[dotscope/src/metadata/cilobject.rs:1-50]`, `[dotscope/src/metadata/loader/inheritance.rs:1-28]()`

---

## Metadata Tables and Loaders
The ECMA-335 metadata schema divides binary data into fixed-layout tables (e.g., `TypeDef`, `MethodDef`, `Field`, `AssemblyRef`). `dotscope` parses these tables into typed raw structures (`TypeDefRaw`, `MethodDefRaw`, etc.) through specialized loaders orchestrated during assembly initialization.

- **Raw Table Representations**: Each table corresponds to a specific `TableId` and is backed by zero-copy views over the memory-mapped PE file.
- **Loaders**: Individual table loaders parse binary rows and populate lookup structures. Cross-table loaders like `InheritanceResolver` run in a subsequent pass once primary table populations complete.

```mermaid
graph TD
    File["File"] --> MetaHeader["MetadataHeader"]
    MetaHeader --> RawTables["MetadataTable<T>"]
    RawTables --> LoaderContext["LoaderContext"]
    LoaderContext --> InheritanceResolver["InheritanceResolver"]
    InheritanceResolver --> TypeRegistry["TypeRegistry"]

    subsch [Code Entity Space]
    end
```
Sources: `[dotscope/src/metadata/loader/inheritance.rs:27-120]()`, `[dotscope/src/file/pe.rs:160-190]()`

---

## Token Model and Cross-Table Resolution
Metadata entries reference one another via 4-byte `Token` values where the upper byte designates the table identifier (`TableId`) and the lower 24 bits designate the row index (RID).

- **`Token` Struct**: Encodes table identity and row location.
- **`TokenResolver`**: A zero-cost borrowing wrapper over `CilObject` providing cross-table lookups, translating `TypeRef` to `TypeDef`, `MemberRef` to `MethodDef`/`FieldDef`, and unrolling `MethodSpec` generic instantiations.

```mermaid
graph TD
    Token[Token] --> TokenResolver["TokenResolver<'a>"]
    TokenResolver -->|ResolveType| TypeRegistry["TypeRegistry::resolve"]
    TokenResolver -->|ResolveMethod| MethodMap["MethodMap::get"]
    TokenResolver -->|DeclaringType| TypeDef["TypeDef Lookup"]

    subsch [Code Entity Space]
    end
```
Sources: `[dotscope/src/metadata/resolver.rs:53-90]()`, `[dotscope/src/metadata/resolver.rs:144-168]()`

---

## Type System Builder and Resolver
The type system transforms flat metadata table rows into a rich object graph consisting of `CilType`, `CilTypeRc`, and `CilTypeReference`.

- **`TypeRegistry`**: Manages the collection of all defined types within an assembly, indexing them by token and full name.
- **`TypeResolver`**: Operates at the signature level, parsing type signatures from blob heaps to instantiate concrete generic parameters, modifiers, arrays, and primitive types.

Sources: `[dotscope/src/metadata/method/mod.rs:111-134]()`, `[dotscope/src/metadata/resolver.rs:1-22]()`

---

## Lazy Lists and Queries
To minimize memory overhead and defer expensive parsing operations, `dotscope` utilizes lazy evaluation primitives and query structures.

- **`LazyList`**: Wraps collections that are populated on-demand or maintained via weak references (`MethodRefList`, `MethodRef`) to prevent circular reference memory leaks.
- **Query Engine**: Provides declarative filtering and lookup capabilities over assemblies, allowing efficient searching for types, methods, attributes, and imports/exports matching specific criteria.

Sources: `[dotscope/src/metadata/method/mod.rs:136-144]`, `[dotscope/src/utils/lazylist.rs:1-50]()`, `[dotscope/src/metadata/query.rs:1-30]()`

---

## Inheritance Resolution and Circularity Detection
Inheritance relationships involve complex cross-type references and potential cyclic dependencies (e.g., malformed or obfuscated assemblies containing self-referential inheritance).

- **`InheritanceResolver`**: Processes `TypeDef` entries after initial table loading. If a type extends itself (a trivial cycle), the resolver elides the self-edge to prevent infinite loops during graph traversal while logging a warning.
- **`OwnedCircularityValidator`**: Specifically inspects raw `extends` table columns to identify elided self-references and walks resolved graphs to catch longer cycles (`A -> B -> A`).
- **`OwnedInheritanceValidator`**: Enforces base type accessibility, interface hierarchy rules, and method override consistency.

```mermaid
graph TD
    TypeDefRaw["TypeDefRaw"] --> InheritanceResolver["InheritanceResolver"]
    InheritanceResolver -->|Check Self-Reference| SelfCheck{Is Self Extending?}
    SelfCheck -->|Yes| Elide[Elide Edge & Warn]
    SelfCheck -->|No| SetBase["type_def.set_base()"]
    InheritanceResolver --> OwnedCircularityValidator["OwnedCircularityValidator"]
    OwnedCircularityValidator -->|Re-read Raw Extends| ValidateSelf["validate_self_referential_bases"]
    OwnedCircularityValidator -->|Graph Walk| ValidateCycles["validate_inheritance_cycles"]

    subsch [Code Entity Space]
    end
```
Sources: `[dotscope/src/metadata/loader/inheritance.rs:48-115]()`, `[dotscope/src/metadata/validation/validators/owned/relationships/circularity.rs:102-141]()`, `[dotscope/src/metadata/validation/validators/owned/types/inheritance.rs:103-110]()`

---

## Dependency Graph Analysis
Multi-assembly analysis requires tracking inter-assembly references, detecting circular project dependencies, and establishing optimal loading orders.

- **`AssemblyDependencyGraph`**: Maintains forward edges (`dependencies`) and reverse edges (`dependents`) using concurrent data structures (`DashMap`, `RwLock`).
- **Topological Sorting & Cycle Detection**: Leverages graph algorithms to compute valid assembly loading sequences and detect inter-assembly dependency cycles.
- **`OwnedTypeDependencyValidator`**: Verifies type dependency resolution, assembly dependency consistency, and generic parameter constraint satisfaction across assembly boundaries.

Sources: `[dotscope/src/metadata/dependencies/graph.rs:71-133]()`, `[dotscope/src/metadata/validation/validators/owned/types/dependency.rs:89-124]()`

---

# Page: Method Bodies and Exception Regions

# Method Bodies and Exception Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/formatting/helpers.rs](dotscope/src/formatting/helpers.rs)
- [dotscope/src/formatting/method_body.rs](dotscope/src/formatting/method_body.rs)
- [dotscope/src/formatting/mod.rs](dotscope/src/formatting/mod.rs)
- [dotscope/src/formatting/types.rs](dotscope/src/formatting/types.rs)
- [dotscope/src/metadata/method/body.rs](dotscope/src/metadata/method/body.rs)
- [dotscope/src/metadata/method/exceptions.rs](dotscope/src/metadata/method/exceptions.rs)

</details>



## Purpose and Scope

This page documents the parsing, data structures, and formatting logic for CIL (Common Intermediate Language) method bodies and exception handling regions within .NET assemblies. As specified by ECMA-335, method bodies contain raw bytecode headers (tiny or fat formats), local variable signature references, and optional exception handling data sections. 

The core modules responsible for these features are `dotscope::metadata::method::body` (`dotscope/src/metadata/method/body.rs:1-100` [dotscope/src/metadata/method/body.rs:1-100]()), `dotscope::metadata::method::exceptions` (`dotscope/src/metadata/method/exceptions.rs:1-164` [dotscope/src/metadata/method/exceptions.rs:1-164]()), and the formatting engine under `dotscope::formatting` (`dotscope/src/formatting/method_body.rs:1-100` [dotscope/src/formatting/method_body.rs:1-100]()).

---

## Method Body Headers: Tiny and Fat

.NET method bodies are prefixed by a header byte that determines whether the method uses a **Tiny** or **Fat** format.

### Tiny Headers
* **Size**: Exactly 1 byte.
* **Code Size**: Up to 63 bytes (encoded in the upper 6 bits of the header byte).
* **Max Stack**: Fixed at `8`.
* **Local Variables**: None supported.
* **Exception Handling**: Not supported.

### Fat Headers
* **Size**: 12 bytes minimum (`size_header`).
* **Code Size**: Up to 4GB (`size_code`).
* **Max Stack**: Configurable up to `65535` (`max_stack`).
* **Local Variables**: Supported via a signature token (`local_var_sig_token`).
* **Exception Handling**: Full support for nested and sequential handlers (`is_exception_data`).

Sources: `dotscope/src/metadata/method/body.rs:1-100` [dotscope/src/metadata/method/body.rs:1-100]()

---

## Local Variables and StandAloneSig Parsing

Methods with a fat header can declare local variables using a standalone signature token referencing the `StandAloneSig` metadata table. 

During formatting and analysis, the local variable signature blob is parsed via `parse_local_var_signature` (`dotscope/src/formatting/method_body.rs:145-156` [dotscope/src/formatting/method_body.rs:145-156]()), extracting type information, pinned modifiers (`is_pinned`), and reference modifiers (`is_byref`). Local variables are formatted into `.locals init (...)` directives with automatic `V_N` index labeling.

Sources: `dotscope/src/formatting/method_body.rs:120-177` [dotscope/src/formatting/method_body.rs:120-177]()

---

## Exception Handling Regions and Clauses

Structured Exception Handling (SEH) clauses are parsed from method body exception data sections. These sections use either small (12-byte) or fat (24-byte) handler entry formats.

### Exception Handler Types
The `ExceptionHandlerFlags` enumeration defines four primary handler types (`dotscope/src/metadata/method/exceptions.rs:166-184` [dotscope/src/metadata/method/exceptions.rs:166-184]()):
1. **Exception Handlers (`EXCEPTION`)**: Type-based exception matching using class tokens.
2. **Filter Handlers (`FILTER`)**: Custom filter expression blocks evaluated prior to catching.
3. **Finally Handlers (`FINALLY`)**: Guaranteed cleanup execution paths.
4. **Fault Handlers (`FAULT`)**: Cleanup execution invoked only when exceptions occur.

### Bounds Validation
To prevent malformed metadata exploits or out-of-bounds jumps, method body parsers run `validate_exception_handler_bounds` to verify that try and handler regions reside completely within the method's code bounds (`dotscope/src/metadata/method/body.rs:143-191` [dotscope/src/metadata/method/body.rs:143-191]()).

Sources: `dotscope/src/metadata/method/body.rs:119-191` [dotscope/src/metadata/method/body.rs:119-191](), `dotscope/src/metadata/method/exceptions.rs:1-184` [dotscope/src/metadata/method/exceptions.rs:1-184]()

---

## CIL Instruction Decoding and Formatting

Methods stream their CIL bytecode following the header. The formatting layer (`dotscope::formatting`) transforms raw instruction sequences into ILDasm-compatible text representations.

Exception blocks are interleaved with instructions by building an `ExceptionBlockLayout` mapping IL offsets to block events (`BlockEvent::TryOpen`, `BlockEvent::TryClose`, `BlockEvent::HandlerOpen`, etc.), dynamically adjusting nesting indentation (`dotscope/src/formatting/method_body.rs:56-97` [dotscope/src/formatting/method_body.rs:56-97]()).

Sources: `dotscope/src/formatting/method_body.rs:27-118` [dotscope/src/formatting/method_body.rs:27-118]()

---

## Architecture and Data Flow Diagrams

### Diagram 1: Natural Language Space to Code Entity Space
The following diagram connects conceptual method body components to their concrete Rust code representations.

```mermaid
graph TD
    sub5["CodeEntitySpace"]
    sub5_A["MethodBody (dotscope/src/metadata/method/body.rs)"]
    sub5_B["ExceptionHandler (dotscope/src/metadata/method/exceptions.rs)"]
    sub5_C["IlFormatter (dotscope/src/formatting/mod.rs)"]
    sub5_D["ExceptionBlockLayout (dotscope/src/formatting/exceptions.rs)"]
    sub5_E["StandAloneSigRaw (dotscope/src/formatting/method_body.rs)"]

    sub6["NaturalLanguageSpace"]
    sub6_A["Tiny/Fat Headers & Code Size"] --> sub5_A
    sub6_B["Try/Catch/Finally Clauses"] --> sub5_B
    sub6_C["ILDasm Disassembly Engine"] --> sub5_C
    sub6_D["Nesting & Exception Interleaving"] --> sub5_D
    sub6_E["Local Variables Signature Blob"] --> sub5_E
```
Sources: `dotscope/src/metadata/method/body.rs:1-53` [dotscope/src/metadata/method/body.rs:1-53](), `dotscope/src/metadata/method/exceptions.rs:1-65` [dotscope/src/metadata/method/exceptions.rs:1-65](), `dotscope/src/formatting/method_body.rs:27-100` [dotscope/src/formatting/method_body.rs:27-100]()

### Diagram 2: Method Body Parsing and Formatting Data Flow
This diagram illustrates the pipeline from raw assembly bytes through header parsing, local/exception resolution, and textual rendering.

```mermaid
graph TD
    Bytes["RawBytes"] --> Parse["MethodBody::from(bytes)"]
    Parse --> Check{"Is Fat Header?"}
    Check -- Yes --> Fat["Decode Fat Header, max_stack, locals token, exceptions"]
    Check -- No --> Tiny["Decode Tiny Header, max_stack=8, no locals/exceptions"]
    Fat --> Val["validate_exception_handler_bounds"]
    Tiny --> Stream["Instruction Stream Decoding"]
    Val --> Stream
    Stream --> Format["format_method_body (dotscope/src/formatting/method_body.rs)"]
    Format --> Layout["ExceptionBlockLayout::build"]
    Layout --> Emit["Emit .maxstack, .locals, and interleaved .try/.catch blocks"]
```
Sources: `dotscope/src/metadata/method/body.rs:123-191` [dotscope/src/metadata/method/body.rs:123-191](), `dotscope/src/formatting/method_body.rs:27-100` [dotscope/src/formatting/method_body.rs:27-100]()

---

# Page: Validation Framework

# Validation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/metadata/validation/config.rs](dotscope/src/metadata/validation/config.rs)
- [dotscope/src/metadata/validation/result.rs](dotscope/src/metadata/validation/result.rs)
- [dotscope/src/metadata/validation/scanner.rs](dotscope/src/metadata/validation/scanner.rs)
- [dotscope/src/metadata/validation/validators/owned/types/definition.rs](dotscope/src/metadata/validation/validators/owned/types/definition.rs)
- [dotscope/src/metadata/validation/validators/raw/constraints/generic.rs](dotscope/src/metadata/validation/validators/raw/constraints/generic.rs)
- [dotscope/src/metadata/validation/validators/raw/constraints/layout.rs](dotscope/src/metadata/validation/validators/raw/constraints/layout.rs)
- [dotscope/src/metadata/validation/validators/raw/structure/signature.rs](dotscope/src/metadata/validation/validators/raw/structure/signature.rs)
- [dotscope/src/metadata/validation/validators/raw/structure/table.rs](dotscope/src/metadata/validation/validators/raw/structure/table.rs)
- [dotscope/src/metadata/validation/validators/raw/structure/token.rs](dotscope/src/metadata/validation/validators/raw/structure/token.rs)

</details>



## Purpose and Scope

The validation framework in `dotscope` provides multi-layered validation of .NET/ECMA-335 PE assemblies across two distinct execution stages: raw metadata structural validation and resolved object graph semantic validation. Its primary purpose is to guarantee metadata integrity, verify ECMA-335 standard compliance, detect malformed or malicious structures (such as overlapping field layouts, circular constraints, and invalid token references), and aggregate errors or warnings via structured reporting types.

Sources: [`dotscope/src/metadata/validation/config.rs:1-55`](), [`dotscope/src/metadata/validation/scanner.rs:1-57`]()

---

## Raw vs. Owned Validation Stages

The validation pipeline operates in two sequential phases corresponding to the assembly loading architecture tiers:

1. **Raw Validation Stage (Stage 1)**: Operates on memory-mapped PE data and raw metadata tables via `CilAssemblyView` [dotscope/src/metadata/cilassemblyview.rs](). It validates foundational structural integrity, token bounds, table header consistency, signature blob formatting, and low-level layout/generic constraints without performing full type resolution. This stage uses a fail-fast execution model.
2. **Owned Validation Stage (Stage 2)**: Operates on fully resolved, heap-allocated metadata structures and type graphs via `CilObject` [dotscope/src/metadata/cilobject.rs](). It executes cross-table relationship checks, circularity analysis, accessibility validation, inheritance verification, and semantic rule enforcement according to ECMA-335 specifications. This stage supports collecting all errors or failing fast depending on configuration settings.

Sources: [`dotscope/src/metadata/validation/config.rs:20-50`](), [`dotscope/src/metadata/validation/result.rs:1-15`](), [`dotscope/src/metadata/validation/validators/raw/structure/token.rs:1-12`](), [`dotscope/src/metadata/validation/validators/owned/types/definition.rs:1-18`]()

---

## ValidationConfig Presets and Granular Gating

Validation behavior is controlled by `ValidationConfig` [dotscope/src/metadata/validation/config.rs](), which exposes individual toggle flags to enable or disable specific validator groups. The framework provides standard presets (such as analysis and strict modes) to balance thoroughness against performance.

### Field-to-Validator Mapping

| Configuration Field | Stage | Gated Validators | Error Category / Catches | Cost Class |
| :--- | :--- | :--- | :--- | :--- |
| `enable_raw_validation` | Meta (1) | Entire raw pipeline | Gates structural, token, and constraint validators | N/A |
| `enable_owned_validation` | Meta (2) | Entire owned pipeline | Gates cross-table, semantic, and method validators | N/A |
| `enable_structural_validation` | Raw (1) | `RawTokenValidator`, `RawTableValidator`, `RawHeapValidator` | Malformed token formats, RID overflows, table-structure breaks, heap offsets out of bounds | Cheap (linear scan) |
| `enable_token_validation` | Raw (1) | `RawSignatureValidator` | Malformed signature blobs, invalid coded-index tag values | Cheap (linear scan) |
| `enable_constraint_validation` | Raw (1) + Owned (2) | `RawGenericConstraintValidator`, `RawLayoutConstraintValidator` | Invalid constraint targets, circular constraints, layout overlap violations on explicit structs | Cheap to moderate (table walk) |
| `enable_cross_table_validation` | Owned (2) | `OwnedCircularityValidator`, `OwnedDependencyValidator`, `OwnedOwnershipValidator` | Broken cross-references, circular type hierarchies, orphaned metadata | Moderate (table walk + graph analysis) |
| `enable_semantic_validation` | Owned (2) | `OwnedFieldValidator`, `OwnedAccessibilityValidator`, `OwnedTypeDefinitionValidator`, etc. | ECMA-335 semantic rules: access breaches, SpecialName violations, abstract/sealed conflicts | Moderate to expensive (multi-pass walk) |
| `lenient` | Both | Error handling mode | When `true`, validation failures are recorded as diagnostics instead of aborting load | N/A |

```mermaid
title "ValidationConfig to Engine Execution Flow"
graph TD
    Config["ValidationConfig"] --> CheckRaw{"enable_raw_validation"}
    CheckRaw -- "true" --> RawEngine["Raw Validation Stage"]
    RawEngine --> TokenVal["RawTokenValidator"]
    RawEngine --> TableVal["RawTableValidator"]
    RawEngine --> SigVal["RawSignatureValidator"]
    
    Config --> CheckOwned{"enable_owned_validation"}
    CheckOwned -- "true" --> OwnedEngine["Owned Validation Stage"]
    OwnedEngine --> TypeDefVal["OwnedTypeDefinitionValidator"]
    OwnedEngine --> CrossTableVal["Cross-Table Validators"]
```
Sources: [`dotscope/src/metadata/validation/config.rs:24-51`](), [`dotscope/src/metadata/validation/validators/raw/structure/token.rs:1-18`](), [`dotscope/src/metadata/validation/validators/owned/types/definition.rs:1-15`]()

---

## The Reference Scanner

Before individual validators execute, the `ReferenceScanner` [dotscope/src/metadata/validation/scanner.rs:110-123]() pre-analyzes metadata tables from a `CilAssemblyView` [dotscope/src/metadata/cilassemblyview.rs]() to build lookup structures and avoid redundant analysis.

### Core Scanner Data Structures

* `forward_references`: Maps a `Token` to the set of tokens that reference it [dotscope/src/metadata/validation/scanner.rs:112-113]().
* `backward_references`: Maps a `Token` to the set of tokens it references [dotscope/src/metadata/validation/scanner.rs:114-115]().
* `valid_tokens`: A complete set of all existing `Token` entries in the assembly for O(1) existence checks [dotscope/src/metadata/validation/scanner.rs:116-117]().
* `table_row_counts`: Maps each `TableId` to its exact row count for bounds verification [dotscope/src/metadata/validation/scanner.rs:118-119]().
* `heap_sizes`: A `HeapSizes` struct tracking byte lengths for `#Strings`, `#Blob`, `#GUID`, and `#US` heaps [dotscope/src/metadata/validation/scanner.rs:120-136]().
* `nested_class_map`: Enclosing class to nested class relationship mappings [dotscope/src/metadata/validation/scanner.rs:121-123]().

Sources: [`dotscope/src/metadata/validation/scanner.rs:1-123`](), [`dotscope/src/metadata/validation/scanner.rs:138-179`]()

---

## Structural, Constraint, and Relationship Checks

Validators execute in strict priority order within their respective stages. The framework relies on specialized validator structs implementing the `RawValidator` [dotscope/src/metadata/validation/traits.rs]() or `OwnedValidator` [dotscope/src/metadata/validation/traits.rs]() traits.

```mermaid
title "Validator Execution Hierarchy and Code Entities"
graph TD
    Scanner["ReferenceScanner"] --> RawCtx["RawValidationContext"]
    RawCtx --> TokenValidator["RawTokenValidator (Priority 200)"]
    RawCtx --> TableValidator["RawTableValidator (Priority 190)"]
    RawCtx --> SigValidator["RawSignatureValidator (Priority 175)"]
    RawCtx --> GenValidator["RawGenericConstraintValidator (Priority 130)"]
    RawCtx --> LayoutValidator["RawLayoutConstraintValidator (Priority 120)"]
    
    RawValidatorCore["Raw Stage Completion"] --> OwnedCtx["OwnedValidationContext"]
    OwnedCtx --> TypeDefValidator["OwnedTypeDefinitionValidator (Priority 190)"]
```

### Key Validator Implementations

* `RawTokenValidator`: Operates with priority 200. Validates token reference table types, non-zero RIDs, 24-bit RID limits (`<= 0x00FFFFFF`), and coded index tag encodings [dotscope/src/metadata/validation/validators/raw/structure/token.rs:1-17]().
* `RawTableValidator`: Operates with priority 190. Verifies mandatory table presence (e.g., `Module` and `Assembly` tables), header consistency, and row count ceilings [dotscope/src/metadata/validation/validators/raw/structure/table.rs:1-15]().
* `RawSignatureValidator`: Operates with priority 175. Checks signature blob headers, calling convention bytes, compressed integer encodings, and blob boundary conditions for methods, fields, properties, and local variables [dotscope/src/metadata/validation/validators/raw/structure/signature.rs:1-22]().
* `RawGenericConstraintValidator`: Operates with priority 130. Validates generic parameter definitions in the `GenericParam` table and constraint bounds in `GenericParamConstraint` [dotscope/src/metadata/validation/validators/raw/constraints/generic.rs:1-15]().
* `RawLayoutConstraintValidator`: Operates with priority 120. Validates class packing sizes, total size constraints, explicit field offsets, and overlap detection in `ClassLayout` and `FieldLayout` tables [dotscope/src/metadata/validation/validators/raw/constraints/layout.rs:1-18]().
* `OwnedTypeDefinitionValidator`: Operates with priority 190 in the owned stage. Validates type structure well-formedness, attribute consistency, flavor consistency, and special constraints (`RTSpecialName` usage) [dotscope/src/metadata/validation/validators/owned/types/definition.rs:1-16]().

Sources: [`dotscope/src/metadata/validation/validators/raw/structure/token.rs:1-18`](), [`dotscope/src/metadata/validation/validators/raw/structure/table.rs:1-19`](), [`dotscope/src/metadata/validation/validators/raw/structure/signature.rs:1-22`](), [`dotscope/src/metadata/validation/validators/raw/constraints/generic.rs:1-15`](), [`dotscope/src/metadata/validation/validators/raw/constraints/layout.rs:1-18`](), [`dotscope/src/metadata/validation/validators/owned/types/definition.rs:1-18`]()

---

## ValidationResult Reporting

Validation outcomes are aggregated into structured result containers that support both fail-fast and collect-all execution semantics.

* `ValidationOutcome`: Represents the success or failure result of a single named validator, encapsulating error types when failures occur [dotscope/src/metadata/validation/result.rs:67-111]().
* `ValidationResult`: Aggregates multiple `ValidationOutcome` entries, tracking total execution duration, validator counts, and overall success status [dotscope/src/metadata/validation/result.rs:101-111](). It provides helper methods such as `from_results()` [dotscope/src/metadata/validation/result.rs:153-178]() and `from_named_results()` to inspect failures and warnings.
* `TwoStageValidationResult`: Combines results from both the raw metadata validation stage and the owned semantic validation stage into a unified reporting structure.

Sources: [`dotscope/src/metadata/validation/result.rs:1-186`]()

---

# Page: Static Analysis and SSA

# Static Analysis and SSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/mod.rs](dotscope/src/analysis/mod.rs)
- [dotscope/src/analysis/ssa/builder.rs](dotscope/src/analysis/ssa/builder.rs)
- [dotscope/src/analysis/ssa/converter.rs](dotscope/src/analysis/ssa/converter.rs)
- [dotscope/src/analysis/ssa/decompose.rs](dotscope/src/analysis/ssa/decompose.rs)
- [dotscope/src/analysis/ssa/mod.rs](dotscope/src/analysis/ssa/mod.rs)
- [dotscope/src/compiler/codegen/mod.rs](dotscope/src/compiler/codegen/mod.rs)
- [dotscope/src/compiler/passes/constants/tests.rs](dotscope/src/compiler/passes/constants/tests.rs)
- [dotscope/tests/ssa.rs](dotscope/tests/ssa.rs)

</details>



## Purpose and Scope

This section covers the program analysis infrastructure within `dotscope`, which bridges raw Common Intermediate Language (CIL) bytecode and high-level optimizations or deobfuscation passes. The analysis subsystem parses method bodies into control flow graphs (CFGs), lifts stack-based CIL instructions into Static Single Assignment (SSA) form using algorithms adapted from Cytron et al., performs symbolic evaluation, and handles native x86 assembly for mixed-mode or virtualized binaries.

As a parent page, this document provides a high-level architectural overview of the analysis pipeline. For detailed breakdowns of specific modules, refer to the child pages linked throughout this section.

Sources: `dotscope/src/analysis/mod.rs:1-121`, `dotscope/src/analysis/ssa/mod.rs:1-76`

---

## Static Analysis Pipeline Architecture

The static analysis pipeline transforms unstructured bytecode streams into queryable, optimized intermediate representations. The following diagram illustrates how natural language analysis concepts map to concrete Rust code entities within the workspace.

### Diagram: Analysis Pipeline Entity Map
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Method Bytecode"] --> B["Control Flow Graph"]
        B --> C["SSA Intermediate Form"]
        C --> D["Symbolic Evaluation"]
        C --> E["Native x86 Stubs"]
    end

    subgraph "CodeEntitySpace"
        A_CODE["MethodBodyBuilder / decode_blocks"] --> B_CODE["ControlFlowGraph"]
        B_CODE --> C_CODE["SsaConverter"]
        C_CODE --> D_CODE["SymbolicEvaluator"]
        E --> E_CODE["X86ToSsaTranslator"]
    end

    A --> A_CODE
    B --> B_CODE
    C --> C_CODE
    D --> D_CODE
    E --> E_CODE
```
Sources: `dotscope/src/analysis/mod.rs:50-70`, `dotscope/src/analysis/ssa/converter.rs:17-35`, `dotscope/src/analysis/ssa/mod.rs:126-132`

---

## 3.1 CIL to SSA Conversion

CIL is an evaluation-stack-based instruction set, whereas SSA representations require explicit variable definitions where each variable is assigned exactly once. The CIL-to-SSA conversion engine bridges this gap by executing a three-phase transformation: stack simulation to materialize implicit stack slots as explicit variables, dominance frontier computation to place `PhiNode` instructions at control flow merge points, and variable renaming via dominator tree traversal.

The conversion logic is driven by `SsaConverter` alongside instruction decomposers (`decompose_instruction`) that map raw CIL opcodes into explicit `SsaOp` variants (such as arithmetic, memory access, and branching operations). Special consideration is given to address-taken variables (`ldloca`, `ldarga`) and exception-aware flow control regions.

For detailed information on stack simulation, phi placement algorithms, and instruction decomposition, see [CIL to SSA Conversion](#3.1).

Sources: `dotscope/src/analysis/ssa/converter.rs:1-54`, `dotscope/src/analysis/ssa/decompose.rs:1-40`, `dotscope/src/analysis/ssa/mod.rs:1-35`

---

## 3.2 Control Flow Graph and Semantics

Before lifting bytecode to SSA, methods are decoded into basic blocks to construct the `ControlFlowGraph`. This structure tracks basic block boundaries, edge kinds (`CfgEdgeKind`), dominance trees via `analyssa`, and loop hierarchies (`LoopAnalyzer`, `LoopForest`, `LoopInfo`). 

Block roles are classified to assist downstream deobfuscation passes in identifying dispatcher loops, switch-based control flow flattening patterns, and opaque predicates.

For detailed information on basic block construction, dominator calculations, and loop semantics recovery, see [Control Flow Graph and Semantics](#3.2).

Sources: `dotscope/src/analysis/mod.rs:9-14`, `dotscope/src/analysis/cfg.rs:1-50`

---

## 3.3 Symbolic Evaluation and Value Analysis

Building upon the SSA representation, `dotscope` provides symbolic execution and abstract interpretation engines. The `SymbolicEvaluator` computes symbolic expressions over SSA variables, while `ConstEvaluator` and Sparse Conditional Constant Propagation (`ConstantPropagation`) resolve constant values across branches and loops.

Where complex constraints arise—such as in obfuscated constant decryptions—optional integration with the Z3 theorem prover (`Z3Solver`) is available under the `z3` feature flag. Types and method signatures are resolved using the `CilTarget` abstraction and `TypeProvider` trait implementations.

For detailed information on the symbolic solver, value lattices, and type providers, see [Symbolic Evaluation and Value Analysis](#3.3).

Sources: `dotscope/src/analysis/mod.rs:89-121`, `dotscope/src/analysis/ssa/mod.rs:129-138`

---

## 3.4 Native x86 Analysis

Certain advanced .NET protectors (such as native method virtualizers or mixed-mode obfuscators) embed native x86 machine code inside PE sections or call native stubs via P/Invoke and internal unmanaged wrappers. When the `x86` feature flag is enabled, `dotscope` decodes native functions using `iced-x86`.

The native subsystem reconstructs control flow for x86 blocks (`X86BasicBlock`), detects prologues and epilogues, and translates native instructions into SSA form via `X86ToSsaTranslator` to analyze anti-tamper logic and string decryption stubs uniformly alongside CIL.

For detailed information on the x86 decoder, native CFG construction, and native SSA lifting, see [Native x86 Analysis](#3.4).

Sources: `dotscope/src/analysis/mod.rs:37-48`, `dotscope/src/analysis/mod.rs:126-132`

---

### Diagram: SSA Intermediate Representation Structure
```mermaid
graph TD
    subgraph "SsaFunction Containers"
        F["SsaFunction"] --> B["SsaBlock"]
        B --> P["PhiNode"]
        B --> I["SsaInstruction"]
        I --> O["SsaOp"]
        F --> V["SsaVariable"]
    end
```
Sources: `dotscope/src/analysis/ssa/mod.rs:96-126`, `dotscope/src/analysis/ssa/mod.rs:139-144`

---

# Page: CIL to SSA Conversion

# CIL to SSA Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/benches/deobfuscation.rs](dotscope/benches/deobfuscation.rs)
- [dotscope/src/analysis/mod.rs](dotscope/src/analysis/mod.rs)
- [dotscope/src/analysis/ssa/builder.rs](dotscope/src/analysis/ssa/builder.rs)
- [dotscope/src/analysis/ssa/converter.rs](dotscope/src/analysis/ssa/converter.rs)
- [dotscope/src/analysis/ssa/decompose.rs](dotscope/src/analysis/ssa/decompose.rs)
- [dotscope/src/analysis/ssa/exception.rs](dotscope/src/analysis/ssa/exception.rs)
- [dotscope/src/analysis/ssa/function.rs](dotscope/src/analysis/ssa/function.rs)
- [dotscope/src/analysis/ssa/mod.rs](dotscope/src/analysis/ssa/mod.rs)
- [dotscope/src/compiler/codegen/mod.rs](dotscope/src/compiler/codegen/mod.rs)
- [dotscope/src/compiler/passes/constants/tests.rs](dotscope/src/compiler/passes/constants/tests.rs)
- [dotscope/src/deobfuscation/passes/unflattening/spill.rs](dotscope/src/deobfuscation/passes/unflattening/spill.rs)
- [dotscope/tests/ssa.rs](dotscope/tests/ssa.rs)

</details>



## Purpose and Scope

This page details the Static Single Assignment (SSA) lifting infrastructure for .NET CIL bytecode in `dotscope`. It covers the core conversion algorithm implemented in `SsaConverter`, stack-to-variable simulation, pruned phi placement via dominance frontiers, CIL instruction decomposition, programmatic construction via `SsaFunctionBuilder`, exception-aware SSA flow graphs (`EhCfg`), and CIL-specific extension traits for types, operations, and local variable optimization.

Sources: `dotscope/src/analysis/ssa/converter.rs:1-35`, `dotscope/src/analysis/ssa/mod.rs:1-30`

---

## 1. The SSA Transformation Pipeline (`SsaConverter`)

Common Intermediate Language (CIL) is a stack-based instruction set, whereas SSA form requires explicit variables where each variable is assigned exactly once. `dotscope` implements the classic SSA construction algorithm by Cytron et al. via `SsaConverter` [dotscope/src/analysis/ssa/converter.rs:3-15].

The conversion pipeline proceeds in three main phases:

1. **Stack Simulation**: Implicit evaluation stack operations (`dup`, `pop`, stack-passing between instructions) are converted into explicit variable references using `StackSimulator` and recorded in `load_origins` and `exit_stacks`.
2. **Phi Placement**: Using dominance frontiers computed over the `ControlFlowGraph`, pruned phi nodes are placed at control flow join points using `place_pruned_phis` with liveness filtering.
3. **Variable Renaming**: A dominator tree traversal renames variable definitions and uses, appending version numbers and resolving reaching definitions.

```mermaid
graph TD
    CFG["ControlFlowGraph"] --> Sim["StackSimulator"]
    Sim --> Defs["VarDef and Use Collection"]
    Defs --> Phi["place_pruned_phis"]
    Phi --> Dom["DominatorTree Traversal"]
    Dom --> Ssa["SsaFunction"]

    subgraph "Code Entity Space"
        CFG
        Sim
        Phi
        Dom
        Ssa
    end
```
*Diagram 1: CIL-to-SSA Pipeline Architecture*

Sources: `dotscope/src/analysis/ssa/converter.rs:98-178`, `dotscope/src/analysis/ssa/mod.rs:31-49`

---

## 2. Instruction Decomposition (`decompose_instruction`)

Stack-oriented CIL instructions do not explicitly encode input and output variable names within their operand structures. The decomposition pass translates raw `Instruction` objects into explicit `SsaOp` forms adhering to the `result = op(operands)` pattern [dotscope/src/analysis/ssa/decompose.rs:1-24].

The function `decompose_instruction` coordinates this translation:

```rust
pub fn decompose_instruction(
    instr: &Instruction,
    uses: &[SsaVarId],
    def: Option<SsaVarId>,
    successors: &[usize],
    assembly: Option<&CilObject>,
) -> Result<SsaOp>
```

- **Constants**: Opcodes like `ldc.i4` or `ldnull` map to `SsaOp::Const` with a `ConstValue` payload [dotscope/src/analysis/ssa/decompose.rs:82-204].
- **Arithmetic & Logic**: Binary operators like `add`, `sub`, `mul` translate to explicit binary operations holding `left`, `right`, and `dest` variable IDs [dotscope/src/analysis/ssa/decompose.rs:217-221].
- **Conversions**: Conversion opcodes (`conv.*`) map to `SsaOp::IntConv`, `SsaOp::IntToFloat`, or `SsaOp::IntToPtr` via helper logic [dotscope/src/analysis/ssa/builder.rs:48-74].

Sources: `dotscope/src/analysis/ssa/decompose.rs:42-72`, `dotscope/src/analysis/ssa/builder.rs:48-74`

---

## 3. Programmatic SSA Construction (`SsaFunctionBuilder`)

For writing unit tests, deobfuscation rewrite passes, or synthetic analysis stubs, `dotscope` provides `SsaFunctionBuilder` [dotscope/src/analysis/ssa/builder.rs:1-32]. It exposes a fluent closure-based API that abstracts over raw block management and variable ID allocations.

Key structures managed by the builder include:
- Pre-allocated argument variables (`arg_vars`) and local variables (`local_vars`).
- Dense ID generation via `FunctionVarAllocator`.
- Closure-driven block definitions mapping block IDs to `SsaBlock` instances [dotscope/src/analysis/ssa/builder.rs:97-115].

Sources: `dotscope/src/analysis/ssa/builder.rs:77-115`

---

## 4. Exception-Aware SSA (`SsaExceptionHandler`)

CIL methods frequently contain exception handling clauses (`try`, `catch`, `filter`, `finally`, `fault`). Standard control flow graphs (`SsaCfg`) omit exception edges because handlers are targets of implicit runtime dispatches rather than explicit method branch instructions.

`dotscope` bridges this gap using `EhCfg` and `SsaExceptionHandler` [dotscope/src/analysis/ssa/exception.rs:1-25]. The function `from_exception_handler` translates metadata-level exception clauses into SSA-compatible handlers, resolving the ambiguity of the dual-purpose `filter_offset` field for `EXCEPTION` vs `FILTER` clauses.

```mermaid
graph TD
    EH["ExceptionHandler"] --> Converter["from_exception_handler"]
    Converter --> SsaEH["SsaExceptionHandler"]
    SsaEH --> EhCfg["EhCfg"]
    SsaEH --> Ext["SsaExceptionHandlerCilExt::class_token"]

    subgraph "Code Entity Space"
        EH
        Converter
        SsaEH
        EhCfg
        Ext
    end
```
*Diagram 2: Exception Handler Mapping and Flow View*

Sources: `dotscope/src/analysis/ssa/exception.rs:27-74`, `dotscope/src/analysis/mod.rs:145-155`

---

## 5. SSA Types, Operations, and Local Optimization Extensions

Because `analyssa` contains generic IR primitives, CIL-specific semantics are provided via extension traits residing in `dotscope`:

- **`SsaFunctionCilExt`**: Provides `optimize_locals`, `generate_local_signature`, and `infer_local_type` [dotscope/src/analysis/ssa/function.rs:36-53]. `optimize_locals` scans variable origins, phi nodes, and local-loading instructions (`LoadLocal`, `LoadLocalAddr`), discards unused locals, and compacts indices [dotscope/src/analysis/ssa/function.rs:55-172].
- **`SsaExceptionHandlerCilExt`**: Implements CIL-specific query methods such as `class_token()` to retrieve class metadata tokens for `Catch` handlers [dotscope/src/analysis/ssa/exception.rs:61-74].
- **`ConstValueCilExt` & `SsaOpCilExt`**: Provide type conversion helpers (`convert_to`, `convert_to_checked`) mapping abstract constants across numeric types and pointer sizes [dotscope/src/compiler/passes/constants/tests.rs:41-108].

Sources: `dotscope/src/analysis/ssa/function.rs:36-172`, `dotscope/src/analysis/ssa/exception.rs:61-74`, `dotscope/src/compiler/passes/constants/tests.rs:41-108`

---

# Page: Control Flow Graph and Semantics

# Control Flow Graph and Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [Makefile](Makefile)
- [dotscope/src/analysis/cfg/graph.rs](dotscope/src/analysis/cfg/graph.rs)
- [dotscope/src/analysis/cfg/mod.rs](dotscope/src/analysis/cfg/mod.rs)
- [dotscope/src/analysis/cfg/semantics.rs](dotscope/src/analysis/cfg/semantics.rs)
- [dotscope/src/analysis/ssa/ops.rs](dotscope/src/analysis/ssa/ops.rs)
- [dotscope/src/analysis/ssa/types.rs](dotscope/src/analysis/ssa/types.rs)
- [dotscope/src/compiler/codegen/tests.rs](dotscope/src/compiler/codegen/tests.rs)
- [dotscope/src/compiler/passes/constants/mod.rs](dotscope/src/compiler/passes/constants/mod.rs)
- [dotscope/src/compiler/passes/inlining.rs](dotscope/src/compiler/passes/inlining.rs)
- [dotscope/src/utils/mod.rs](dotscope/src/utils/mod.rs)
- [dotscope/tests/bitmono.rs](dotscope/tests/bitmono.rs)
- [dotscope/tests/confuserex.rs](dotscope/tests/confuserex.rs)
- [dotscope/tests/jiejie.rs](dotscope/tests/jiejie.rs)
- [dotscope/tests/obfuscar.rs](dotscope/tests/obfuscar.rs)

</details>



This page details the Control Flow Graph (CFG) infrastructure, basic block representation, graph traversal algorithms, dominator analysis, loop detection, and semantic block/loop role classification within `dotscope`. These components bridge raw or SSA-lifted CIL instructions and high-level compiler optimizations or deobfuscation passes.

Sources: `[dotscope/src/analysis/cfg/mod.rs:1-107]`, `[dotscope/src/analysis/cfg/semantics.rs:1-197]`

---

## 1. CFG Construction and Basic Block Graph Structures

The CFG module wraps basic blocks into a directed graph structure where nodes represent basic blocks and edges represent control flow transfers (`[dotscope/src/analysis/cfg/mod.rs:1-35]()`). 

The primary graph container is `ControlFlowGraph`, located in `[dotscope/src/analysis/cfg/graph.rs]()`. It manages block indexing, adjacency lists, and edges categorized by `CfgEdgeKind`:
- **Unconditional**: Direct jumps or sequential fall-throughs (`[dotscope/src/analysis/cfg/mod.rs:25-25]()`).
- **Conditional True/False**: Branches resulting from conditional tests (`[dotscope/src/analysis/cfg/mod.rs:26-26]()`).
- **Switch**: Multi-way table or jump table dispatches (`[dotscope/src/analysis/cfg/mod.rs:27-27]()`).
- **Exception**: Edges targeting exception handlers (`[dotscope/src/analysis/cfg/mod.rs:28-28]()`).

Graph construction parses basic block boundaries, identifies control flow terminators (`[dotscope/src/analysis/ssa/ops.rs:144-170]()`), and populates `CfgEdge` collections connecting predecessors and successors.

### CFG Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Basic Block Parsing"] --> B["Control Flow Graph"]
        B --> C["Edge Classification"]
    end
    subgraph "Code Entity Space"
        D["ControlFlowGraph<br/>dotscope/src/analysis/cfg/graph.rs"] --> E["CfgEdge<br/>dotscope/src/analysis/cfg/edge.rs"]
        E --> F["CfgEdgeKind<br/>dotscope/src/analysis/cfg/edge.rs"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: CFG architecture bridging natural language concepts to `dotscope` codebase entities.*

Sources: `[dotscope/src/analysis/cfg/mod.rs:1-99]`, `[dotscope/src/analysis/ssa/ops.rs:144-170]`

---

## 2. Dominators and Graph Traversals

`ControlFlowGraph` supports standard graph traversal algorithms and dominator tree calculations. Expensive structures—such as dominator trees and dominance frontiers—are computed lazily on first access and cached using `std::sync::OnceLock` (`[dotscope/src/analysis/cfg/mod.rs:31-35]`, `[dotscope/src/analysis/cfg/mod.rs:71-80]()`).

- **Reverse Postorder (RPO)**: Used extensively for data-flow analysis, ensuring predecessors are visited before successors (except on back-edges) (`[dotscope/src/analysis/cfg/mod.rs:57-63]()`).
- **Dominators**: Determines if a block dominates another (`dominates(entry, block)`), which is vital for SSA construction and phi-node placement (`[dotscope/src/analysis/cfg/mod.rs:65-80]()`).
- **Dominance Frontiers**: Identifies where phi-functions must be inserted during SSA conversion (`[dotscope/src/analysis/cfg/mod.rs:78-80]()`).

Sources: `[dotscope/src/analysis/cfg/mod.rs:31-86]`

---

## 3. Loop Analysis and Detection

Loop analysis identifies loop structures, back-edges, loop forests, and induction variables (`[dotscope/src/analysis/cfg/mod.rs:16-17]`, `[dotscope/src/analysis/cfg/mod.rs:96-106]()`).

Loop detection relies on shared algorithms from the underlying `analyssa` crate, re-exported for CIL analysis (`[dotscope/src/analysis/cfg/mod.rs:92-106]()`):
- `LoopAnalyzer`: Evaluates strongly connected components and identifies loop headers, back-edges, and exit nodes (`[dotscope/src/analysis/cfg/mod.rs:105-106]()`).
- `LoopForest`: Represents nested loop hierarchies.
- `InductionVar`: Tracks loop counters and linear progression variables for optimization and semantic recovery (`[dotscope/src/analysis/cfg/mod.rs:96-96]()`).

Sources: `[dotscope/src/analysis/cfg/mod.rs:16-17]`, `[dotscope/src/analysis/cfg/mod.rs:92-106]`

---

## 4. Block Role Classification and Loop Semantics

While structural loop analysis identifies *which* blocks form a loop, semantic analysis (`SemanticAnalyzer`) determines *what each block does* (`[dotscope/src/analysis/cfg/semantics.rs:1-42]()`). This is critical for reversing control flow flattening and unflattening obfuscated binaries.

### Block Roles (`BlockRole`)

Basic blocks are classified into functional roles (`[dotscope/src/analysis/cfg/semantics.rs:53-73]()`):
- `BlockRole::Entry`: Function entry point (`[dotscope/src/analysis/cfg/semantics.rs:55-55]()`).
- `BlockRole::Init`: Initializing loop variables, e.g., assignment of constants (`[dotscope/src/analysis/cfg/semantics.rs:57-58]()`).
- `BlockRole::Condition`: Testing loop termination via conditional branches (`[dotscope/src/analysis/cfg/semantics.rs:59-60]()`).
- `BlockRole::Body`: Performing operations with side effects (calls, stores) (`[dotscope/src/analysis/cfg/semantics.rs:61-62]()`).
- `BlockRole::Latch`: Updating induction variables (increments/decrements) (`[dotscope/src/analysis/cfg/semantics.rs:63-64]()`).
- `BlockRole::Exit`: Exiting the loop or function (`[dotscope/src/analysis/cfg/semantics.rs:65-66]()`).
- `BlockRole::Dispatcher` / `BlockRole::StateUpdate`: State machine management typical of control flow flattening obfuscation (`[dotscope/src/analysis/cfg/semantics.rs:67-70]()`).

### Semantic Analysis Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Variable Initialization"] --> R1["Init Block"]
        N2["Comparison Check"] --> R2["Condition Block"]
        N3["Side-Effect Computation"] --> R3["Body Block"]
        N4["Counter Increment"] --> R4["Latch Block"]
    end
    subgraph "Code Entity Space"
        C1["BlockRole::Init<br/>dotscope/src/analysis/cfg/semantics.rs"]
        C2["BlockRole::Condition<br/>dotscope/src/analysis/cfg/semantics.rs"]
        C3["BlockRole::Body<br/>dotscope/src/analysis/cfg/semantics.rs"]
        C4["BlockRole::Latch<br/>dotscope/src/analysis/cfg/semantics.rs"]
    end
    R1 -.-> C1
    R2 -.-> C2
    R3 -.-> C3
    R4 -.-> C4
```
*Figure 2: Mapping functional block roles to `BlockRole` variants in the codebase.*

`BlockSemantics` stores detailed block-level properties, such as `initialized_vars`, `updated_vars`, `has_side_effects`, `has_comparison`, and a `confidence` score (`[dotscope/src/analysis/cfg/semantics.rs:90-108]()`). `LoopSemantics` aggregates these roles across loop structures to validate semantic layout and execution order (`[dotscope/src/analysis/cfg/semantics.rs:137-177]()`).

Sources: `[dotscope/src/analysis/cfg/semantics.rs:1-197]`

---

# Page: Symbolic Evaluation and Value Analysis

# Symbolic Evaluation and Value Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/ssa/symbolic/solver.rs](dotscope/src/analysis/ssa/symbolic/solver.rs)
- [dotscope/src/analysis/ssa/target.rs](dotscope/src/analysis/ssa/target.rs)
- [dotscope/src/analysis/ssa/value.rs](dotscope/src/analysis/ssa/value.rs)
- [dotscope/src/deobfuscation/passes/decryption.rs](dotscope/src/deobfuscation/passes/decryption.rs)
- [dotscope/src/deobfuscation/passes/unflattening/detection.rs](dotscope/src/deobfuscation/passes/unflattening/detection.rs)
- [dotscope/src/deobfuscation/techniques/generic/opaquefields.rs](dotscope/src/deobfuscation/techniques/generic/opaquefields.rs)

</details>



The symbolic evaluation and value analysis subsystem in `dotscope` bridges low-level ECMA-335 CIL instructions with the generic static analysis and SSA infrastructure provided by the external `analyssa` library. It defines the concrete target architecture (`CilTarget`), implements a rich constant and abstract value lattice (`ConstValue`, `AbstractValue`), and provides an optional SMT-backed constraint solver (`Z3Solver`) to evaluate complex expressions during deobfuscation and value resolution.

---

## 1. CilTarget Abstraction and Type Providers

The `CilTarget` struct serves as the primary bridge between .NET CIL semantics and the generic `analyssa::target::Target` trait [dotscope/src/analysis/ssa/target.rs:1-35](). It encapsulates pointer width configurations (32-bit vs. 64-bit) and maps associated metadata types, typesystem primitives, and exception handler categories into the analysis pipeline.

### Core Structures and Associated Types

`CilTarget` is instantiated with pointer sizing options and maps target-specific types:

- **Pointer Sizing**: `CilTarget::x64()` (8 bytes) and `CilTarget::x86()` (4 bytes) configure pointer-dependent width calculations [dotscope/src/analysis/ssa/target.rs:44-65]().
- **Symbol Reference (`NoSymbol`)**: Because CIL lacks a separate flat symbol space—every entity is referenced via a metadata token—`NoSymbol` is defined as an uninhabited enum representing an unconstructable symbol space [dotscope/src/analysis/ssa/target.rs:73-88]().
- **Associated Metadata Types**: Implements `Target` with `TypeRef`, `MethodRef`, `FieldRef`, `SigRef`, `ExceptionKind` (`ExceptionHandlerFlags`), and `Type` (`SsaType`) [dotscope/src/analysis/ssa/target.rs:90-104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Target Architecture"]
        B["Exception Classifier"]
        C["Symbol Space"]
    end

    subgraph "Code Entity Space"
        D["CilTarget (dotscope/src/analysis/ssa/target.rs)"]
        E["ExceptionHandlerFlags (dotscope/src/metadata/method.rs)"]
        F["NoSymbol (dotscope/src/analysis/ssa/target.rs)"]
    end

    A --> D
    B --> E
    C --> F

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Bridging architectural concepts to `CilTarget` code structures.*

Sources: `[dotscope/src/analysis/ssa/target.rs:34-104]()`

---

## 2. SSA Value Lattice and Constants

Values manipulated during SSA evaluation are represented via re-exported lattice types and CIL-specific extension traits in `dotscope/src/analysis/ssa/value.rs` [dotscope/src/analysis/ssa/value.rs:1-32]().

### Lattice Types and Extensions

- **`ConstValue<T>` & `AbstractValue<T>`**: Type aliases defaulting to `CilTarget`, wrapping analyssa's generic constant and abstract value representations [dotscope/src/analysis/ssa/value.rs:27-31]().
- **`ConstValueCilExt`**: An extension trait implemented for `ConstValue<CilTarget>` that supplies `ssa_type()` (mapping constant representations to `SsaType`) and `as_string_content(assembly)` (resolving `#US` user string heap indices or decrypted string buffers) [dotscope/src/analysis/ssa/value.rs:38-88]().
- **Instruction Immediate Conversion**: Provides a `TryFrom` conversion from `ConstValue<CilTarget>` to `Immediate` for re-encoding modified constant values back into CIL bytecode instructions [dotscope/src/analysis/ssa/value.rs:93-134]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Constant Lattice Value"]
        B["String Heap Resolution"]
        C["Immediate Bytecode Encoding"]
    end

    subgraph "Code Entity Space"
        D["ConstValue<CilTarget> (analyssa::ir::value)"]
        E["ConstValueCilExt::as_string_content (dotscope/src/analysis/ssa/value.rs)"]
        F["TryFrom for Immediate (dotscope/src/analysis/ssa/value.rs)"]
    end

    A --> D
    B --> E
    C --> F

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Value lattice and string resolution code mapping.*

Sources: `[dotscope/src/analysis/ssa/value.rs:27-134]()`

---

## 3. Symbolic Solver and Z3 Integration

When static control flow flattening or obfuscation predicates cannot be resolved through simple constant propagation, `dotscope` leverages `Z3Solver` (`dotscope/src/analysis/ssa/symbolic/solver.rs`) to translate symbolic expression trees (`SymbolicExpr`) into Z3 SMT solver AST nodes [dotscope/src/analysis/ssa/symbolic/solver.rs:1-55]().

### Solver Implementation Details

- **Bitvector Semantics**: All solver computations map variables and operations to 32-bit bitvectors (`z3::ast::BV`), accurately reflecting CIL's `int32` arithmetic and bitwise semantics [dotscope/src/analysis/ssa/symbolic/solver.rs:1-55]().
- **`solve_for_value`**: Translates an expression, asserts equality against a target constant, and repeatedly queries the Z3 model while adding negation constraints to enumerate unique variable assignments up to `max_solutions` [dotscope/src/analysis/ssa/symbolic/solver.rs:74-120]().
- **`solve_in_range`**: Extends solving capabilities by injecting signed lower (`bvsge`) and upper (`bvsle`) bounds on the target variable, restricting the search space for improved performance [dotscope/src/analysis/ssa/symbolic/solver.rs:141-190]().

Sources: `[dotscope/src/analysis/ssa/symbolic/solver.rs:1-190]()`

---

# Page: Native x86 Analysis

# Native x86 Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/x86/cfg.rs](dotscope/src/analysis/x86/cfg.rs)
- [dotscope/src/analysis/x86/decoder.rs](dotscope/src/analysis/x86/decoder.rs)
- [dotscope/src/analysis/x86/ssa.rs](dotscope/src/analysis/x86/ssa.rs)
- [dotscope/src/compiler/mod.rs](dotscope/src/compiler/mod.rs)
- [dotscope/src/deobfuscation/passes/neutralize.rs](dotscope/src/deobfuscation/passes/neutralize.rs)

</details>



The native x86 analysis subsystem provides capabilities for decoding, controlling-flow graphing, and lifting x86 and x64 machine code into Static Single Assignment (SSA) form. This infrastructure is used within `dotscope` to analyze and neutralize native stubs, anti-tamper routines, and mixed-mode assemblies (such as those generated by advanced obfuscators like ConfuserEx or .NET Reactor).

Sources: `dotscope/src/analysis/x86/decoder.rs:1-29()`, `dotscope/src/analysis/x86/cfg.rs:1-12()`, `dotscope/src/analysis/x86/ssa.rs:1-15()`

---

## 1. Instruction Decoding and Representation

The decoding layer acts as a thin wrapper around the `iced-x86` crate, converting raw machine code bytes into dotscope's simplified internal representation [`X86Instruction`] and [`X86DecodedInstruction`]. 

Because native stubs in mixed-mode assemblies or obfuscated binaries are often derived from attacker-controlled headers, the decoder enforces strict instruction budgets to prevent Denial of Service (DoS) attacks via unbounded loops or malformed inputs.

- **Linear Sweep Decoding**: [`x86_decode_all`] delegates to [`x86_decode_all_limited`] with a default safety budget defined by [`MAX_DECODED_INSTRUCTIONS`] (250,000 instructions).
- **Traversal-Based Decoding**: [`x86_decode_traversal`] (or recursive control-flow following) explores reachable code paths from an entry point, recording indirect targets in [`X86TraversalDecodeResult`] while remaining resilient against junk bytes and anti-disassembly tricks.

```mermaid
graph TD
    subgraph DecoderModule ["dotscope/src/analysis/x86/decoder.rs"]
        A["InputBytes"] --> B["x86_decode_all_limited"]
        B -->|Check MAX_DECODED_INSTRUCTIONS| C["iced_x86::Decoder"]
        C --> D["convert_instruction"]
        D --> E["Vec<X86DecodedInstruction>"]
    end
```
*Figure 1: Instruction decoding pipeline.*

Sources: `dotscope/src/analysis/x86/decoder.rs:11-126()`, `dotscope/src/analysis/x86/decoder.rs:151-185()`

---

## 2. Control Flow Graph (CFG) Construction

Once raw machine code is decoded into instructions, `dotscope` constructs a Control Flow Graph via [`X86Function`] and [`X86BasicBlock`]. 

The CFG construction identifies basic block boundaries by analyzing jump targets, fallthrough paths, call sites, and return instructions.

- [`X86BasicBlock`] encapsulates block indices, start/end offsets, and decoded instructions, providing helper methods such as [`X86BasicBlock::terminator`], [`X86BasicBlock::is_exit`], and [`X86BasicBlock::is_conditional_jump`].
- [`X86Function`] wraps a directed graph (`DirectedGraph`) and lazily computes dominance trees using algorithms from `analyssa::graph`.

```mermaid
graph TD
    subgraph CFGModule ["dotscope/src/analysis/x86/cfg.rs"]
        I["Vec<X86DecodedInstruction>"] --> L["Identify Leaders (BTreeSet)"]
        L --> B["Build X86BasicBlock vector"]
        B --> G["DirectedGraph<X86BasicBlock, X86EdgeKind>"]
        G --> F["X86Function"]
        F --> D["OnceLock<DominatorTree>"]
    end
```
*Figure 2: CFG construction and dominance analysis.*

Sources: `dotscope/src/analysis/x86/cfg.rs:20-85()`, `dotscope/src/analysis/x86/cfg.rs:88-184()`

---

## 3. x86 to SSA Lifting

To integrate native stubs with `dotscope`'s optimization and compiler passes, decoded x86 functions are translated into SSA form via [`X86ToSsaTranslator`].

### Register Versioning and Phi Placement
- **Register State**: [`RegisterState`] tracks the active SSA variable version for up to [`MAX_REGISTERS`] (22 GPR and segment registers) across execution paths.
- **Phi Placement**: [`PhiPlacement`] computes dominance frontiers to insert `phi` nodes at control flow join points where multiple register versions converge.
- **Address Spaces**: Explicit segment registers like `fs` and `gs` are translated into distinct address spaces (`ADDRESS_SPACE_FS` = 257, `ADDRESS_SPACE_GS` = 256) to preserve Thread Environment Block (TEB) and TLS references during alias analysis.

```mermaid
graph TD
    subgraph SsaModule ["dotscope/src/analysis/x86/ssa.rs"]
        CFG["X86Function"] --> TR["X86ToSsaTranslator"]
        TR --> RS["RegisterState"]
        TR --> PP["PhiPlacement (Dominance Frontiers)"]
        RS & PP --> SSAMethod["SsaFunction"]
    end
```
*Figure 3: x86 to SSA translation architecture.*

Sources: `dotscope/src/analysis/x86/ssa.rs:42-150()`, `dotscope/src/analysis/x86/ssa.rs:153-190()`

---

## 4. Integration with Deobfuscation and Neutralization

The native x86 analysis subsystem feeds directly into the deobfuscation framework when handling mixed-mode assemblies or native proxy wrappers. Once a native stub is lifted into SSA form:
1. Optimization passes (such as constant propagation and dead code elimination) simplify the native logic.
2. Neutralization passes (such as `NeutralizationPass`) remove references to stripped or invalid native tokens.
3. The resulting structure can be re-emitted or bypassed depending on the obfuscator family profile.

Sources: `dotscope/src/deobfuscation/passes/neutralize.rs:1-68()`

---

# Page: Compiler and Code Generation

# Compiler and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/compiler/pass.rs](dotscope/src/compiler/pass.rs)
- [dotscope/src/compiler/passes/proxy.rs](dotscope/src/compiler/passes/proxy.rs)
- [dotscope/src/compiler/scheduler.rs](dotscope/src/compiler/scheduler.rs)

</details>



The compiler and code generation subsystem in `dotscope` bridges the gap between static analysis/SSA representations and mutable CIL bytecode. It takes lifted methods, schedules and executes optimization and deobfuscation passes over them using a capability-driven pipeline, and finally lowers the optimized SSA representation back into valid CIL method bodies.

This page provides a high-level overview of the compilation pipeline. The following child pages cover specific aspects in detail:
- [Pass Framework and Scheduler](#4.1) — SsaPass trait, CompilerContext, pass scheduling and phase ordering.
- [Optimization Passes](#4.2) — Constant propagation/SCCP, algebraic and string folding, inlining, copy propagation, proxy removal.
- [SSA to CIL Code Generation](#4.3) — SsaCodeGenerator, block layout and edge splitting, temp pools, local coalescing, string/array interning, local signature emission.

---

## 4.1 Pass Framework and Scheduler

The pass framework orchestrates transformation and deobfuscation passes using a hybrid capability-based and layered scheduler built on top of `analyssa`. The `PassScheduler` manages iteration limits, fixpoint loops, and phase ordering via `PassPhase`, while `CompilerContext` maintains state, symbol tables, and assembly handles during execution.

```mermaid
graph TD
    subcode["Code Entity Space"]
    PassScheduler["PassScheduler"] --> AnalyssaScheduler["analyssa::scheduling::PassScheduler"]
    PassScheduler --> CompilerContext["CompilerContext"]
    PassScheduler --> PassPhase["PassPhase"]
    PassPhase --> SsaPass["SsaPass"]
```
*Figure 4.1: Compiler scheduler architecture and its core code entities.*

For details on capability dependency resolution, phase mapping, and execution control, see [Pass Framework and Scheduler](#4.1).

Sources: `dotscope/src/compiler/scheduler.rs:1-143` [dotscope/src/compiler/scheduler.rs:1-142](), `dotscope/src/compiler/pass.rs:1-86` [dotscope/src/compiler/pass.rs:1-85]()

---

## 4.2 Optimization Passes

Optimization passes target specific obfuscation artifacts and redundant constructs within the SSA representation. These include value-level transformations (such as constant propagation, algebraic folding, and string decryption), structural simplifications (such as control-flow unflattening and proxy devirtualization), and method inlining. Passes run either in capability layers or as normalization routines that execute between fixpoint iterations.

```mermaid
graph LR
    subcode["Optimization Flow"]
    ProxyDevirtualizationPass["ProxyDevirtualizationPass"] --> ForwardKind["ForwardKind"]
    ProxyDevirtualizationPass --> ProxyArgSource["ProxyArgSource"]
    SsaPass["SsaPass"] --> ProxyDevirtualizationPass
```
*Figure 4.2: Relationship between the SsaPass trait and optimization passes like ProxyDevirtualizationPass.*

For details on sparse conditional constant propagation (SCCP), string folding, proxy removal, and inlining heuristics, see [Optimization Passes](#4.2).

Sources: `dotscope/src/compiler/passes/proxy.rs:1-173` [dotscope/src/compiler/passes/proxy.rs:1-173]()

---

## 4.3 SSA to CIL Code Generation

Once analysis and optimization passes complete, the compilation pipeline lowers `SsaFunction` control flow graphs back into concrete CIL instructions, local variable signatures, and exception handler regions. This phase handles basic block layout, edge splitting, temporary variable allocation, and metadata interning to produce fully compliant method bodies that can be re-serialized into PE assemblies.

```mermaid
graph TD
    subcode["Lowering Entities"]
    CompilerContext["CompilerContext"] --> SsaCodeGenerator["SsaCodeGenerator"]
    SsaCodeGenerator --> MethodBuilder["MethodBuilder"]
    SsaCodeGenerator --> CilAssembly["CilObject"]
```
*Figure 4.3: Lowering SSA back to CIL metadata structures.*

For details on local coalescing, temporary variable pooling, edge splitting, and signature emission, see [SSA to CIL Code Generation](#4.3).

Sources: `dotscope/src/compiler/scheduler.rs:125-142` [dotscope/src/compiler/scheduler.rs:125-142]()

---

# Page: Pass Framework and Scheduler

# Pass Framework and Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/changes/assembly.rs](dotscope/src/cilassembly/changes/assembly.rs)
- [dotscope/src/cilassembly/cleanup/mod.rs](dotscope/src/cilassembly/cleanup/mod.rs)
- [dotscope/src/cilassembly/cleanup/request.rs](dotscope/src/cilassembly/cleanup/request.rs)
- [dotscope/src/cilassembly/cleanup/stats.rs](dotscope/src/cilassembly/cleanup/stats.rs)
- [dotscope/src/compiler/context.rs](dotscope/src/compiler/context.rs)
- [dotscope/src/compiler/pass.rs](dotscope/src/compiler/pass.rs)
- [dotscope/src/compiler/passes/proxy.rs](dotscope/src/compiler/passes/proxy.rs)
- [dotscope/src/compiler/scheduler.rs](dotscope/src/compiler/scheduler.rs)
- [dotscope/src/deobfuscation/engine/pipeline.rs](dotscope/src/deobfuscation/engine/pipeline.rs)

</details>



## Purpose and Scope

This page documents the CIL SSA pass framework and scheduler infrastructure within `dotscope`, which is built on top of the target-agnostic `analyssa` workspace library. It covers the `SsaPass` trait definitions, the interprocedural state container `CompilerContext`, the phase-ordered scheduling mechanism in `PassScheduler`, and how optimization passes and deobfuscation pipelines interact to achieve fixpoint convergence on ECMA-335 method bodies.

Sources: `dotscope/src/compiler/pass.rs:1-12()`, `dotscope/src/compiler/scheduler.rs:1-15()`

---

## 1. The SSA Pass Framework (`SsaPass` and `CilCapability`)

The optimization and deobfuscation passes operate on Single Static Assignment (SSA) representations of CIL methods. Rather than implementing scheduling and capability tracking from scratch, `dotscope` re-exports core traits and configuration types from the `analyssa` scheduling engine and specializes them for CIL targets.

The central traits and structures defining the pass framework include:
- `SsaPass`: The core trait implemented by individual optimization and deobfuscation passes, governing per-method or global execution.
- `SsaPassHost`: Trait implemented by the host environment to supply analysis parameters or interact with the IR.
- `ModificationScope`: Defines whether a pass modifies a single method, a call graph neighborhood, or the entire assembly.
- `CilCapability`: A CIL-specific vocabulary mapping to underlying analyssa capabilities (e.g., `ResolvedStaticFields`, `DecryptedStrings`, `RestoredControlFlow`, `SimplifiedPredicates`, `DevirtualizedCalls`, `InlinedMethods`).

```mermaid
graph TD
    A["DeobfuscationCapability"] -->|"From trait"| B["CilCapability"]
    B --> C["SsaPass"]
    C --> D["PassScheduler"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Capability mapping to the SSA pass framework.*

Sources: `dotscope/src/compiler/pass.rs:9-47()`

---

## 2. Interprocedural State Management (`CompilerContext`)

Interprocedural state during the SSA optimization pipeline is held by `CompilerContext`. Designed to operate independently of deobfuscation-specific modules when running pure compiler passes, it uses lock-free or thread-safe collections (`DashMap`, `DashSet`) to enable parallel method processing via Rayon.

Key fields maintained within `CompilerContext` include:
- `call_graph`: An `Arc<CallGraph>` tracking method callers and callees.
- `ssa_functions`: A `DashMap<Token, SsaFunction>` storing the mutable SSA form for each method.
- `summaries`: Interprocedural analysis method summaries (`MethodSummary`).
- `no_inline`: A `DashSet<Token>` containing methods that must be excluded from inlining passes (e.g., dispatchers or decryptor stubs).
- `neutralized_tokens`: Metadata tokens neutralized during SSA transformations, consumed by assembly cleanup routines.
- `assembly_slot`: An interior-mutable `RwLock<Option<Arc<CilObject>>>` storing the managed assembly under analysis.
- `processing_state`: Per-method dirty-tracking state for incremental fixpoint scheduling.

```mermaid
graph TD
    subgraph CompilerContext["CompilerContext"]
        CG["call_graph: Arc<CallGraph>"]
        SF["ssa_functions: DashMap<Token, SsaFunction>"]
        NI["no_inline: DashSet<Token>"]
        AS["assembly_slot: RwLock<Option<Arc<CilObject>>>"]
        PS["processing_state: ProcessingState"]
    end
    
    SF -->|"Stores SSA IR"| Method["Method Tokens"]
    AS -->|"Provides Metadata"| CilObject["CilObject"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: CompilerContext state containment.*

Sources: `dotscope/src/compiler/context.rs:35-107()`, `dotscope/src/compiler/context.rs:109-176()`

---

## 3. Scheduler and Phase Ordering (`PassScheduler` & `PassPhase`)

Pass execution order is managed by `PassScheduler`, which wraps `analyssa::scheduling::PassScheduler<CilTarget, CompilerContext>`. Passes are assigned an execution phase (`PassPhase`), which dictates their fallback layer if capability-based ordering cannot resolve dependencies.

### Pass Phases and Layers

`PassPhase` categorizes passes into distinct operational stages:
- `Structure` (Layer 0): Structural transformations such as control-flow unflattening.
- `Value` (Layer 1): Value-level optimizations such as constant decryption and propagation.
- `Simplify` (Layer 2): Simplification passes including proxy devirtualization and no-op elimination.
- `Inline` (Layer 3): Interprocedural inlining operations.
- `Normalize` (Runs between iterations): Housekeeping passes like dead code elimination and nop removal that execute between layer fixpoint cycles.

```mermaid
graph LR
    P0["Structure (Layer 0)"] --> P1["Value (Layer 1)"]
    P1 --> P2["Simplify (Layer 2)"]
    P2 --> P3["Inline (Layer 3)"]
    P3 -->|"Fixpoint Loop"| P0
    Norm["Normalize (Inter-iteration)"] -.-> P0
    Norm -.-> P1
    Norm -.-> P2
    Norm -.-> P3

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Phase ordering and fallback layer flow.*

Sources: `dotscope/src/compiler/pass.rs:49-82()`, `dotscope/src/compiler/scheduler.rs:47-142()`

---

## 4. Pipeline Orchestration and Data Flow

The integration between the pipeline execution loop (`PipelineRun`), the scheduler (`PassScheduler`), and the context (`CompilerContext`) ensures that code transformations are applied iteratively until a fixpoint is reached.

When `PipelineRun::run_ssa_pipeline` executes, it builds the SSA context, invokes the scheduler's fixpoint loop, and checks whether further byte-transform iterations are required by upstream deobfuscators.

```mermaid
sequenceDiagram
    participant PR as PipelineRun
    participant PS as PassScheduler
    participant CC as CompilerContext
    participant SP as SsaPass

    PR->>CC: set_assembly(assembly)
    PR->>PS: run_pipeline(&ctx, &assembly, None)
    loop Fixpoint Iteration
        PS->>CC: Check processing_state / DirtySet
        PS->>SP: run(ctx, target)
        SP->>CC: Mutate ssa_functions / summaries
    end
    PS-->>PR: Result<usize>
    PR->>CC: clear_assembly()
```
*Figure 4: Sequence flow during SSA pipeline execution.*

Sources: `dotscope/src/deobfuscation/engine/pipeline.rs:98-136()`, `dotscope/src/compiler/scheduler.rs:125-142()`

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/cfg/semantics.rs](dotscope/src/analysis/cfg/semantics.rs)
- [dotscope/src/analysis/ssa/ops.rs](dotscope/src/analysis/ssa/ops.rs)
- [dotscope/src/analysis/ssa/types.rs](dotscope/src/analysis/ssa/types.rs)
- [dotscope/src/compiler/codegen/tests.rs](dotscope/src/compiler/codegen/tests.rs)
- [dotscope/src/compiler/pass.rs](dotscope/src/compiler/pass.rs)
- [dotscope/src/compiler/passes/constants/mod.rs](dotscope/src/compiler/passes/constants/mod.rs)
- [dotscope/src/compiler/passes/copying.rs](dotscope/src/compiler/passes/copying.rs)
- [dotscope/src/compiler/passes/inlining.rs](dotscope/src/compiler/passes/inlining.rs)
- [dotscope/src/compiler/passes/proxy.rs](dotscope/src/compiler/passes/proxy.rs)
- [dotscope/src/compiler/scheduler.rs](dotscope/src/compiler/scheduler.rs)
- [dotscope/src/utils/lebytes.rs](dotscope/src/utils/lebytes.rs)

</details>



This page details the SSA optimization pipeline implemented in `dotscope`, covering sparse conditional constant propagation (SCCP), algebraic and string folding, method inlining, copy propagation, and proxy removal/devirtualization. These optimization passes run iteratively via the pass scheduler to simplify control flow, eliminate redundant instructions, and prepare code either for advanced deobfuscation or clean CIL code generation.

Sources: `dotscope/src/compiler/passes/constants/mod.rs:1-35`[], `dotscope/src/compiler/passes/inlining.rs:1-32`[], `dotscope/src/compiler/passes/copying.rs:1-12`[], `dotscope/src/compiler/passes/proxy.rs:1-44`[]

---

## 1. Constant Propagation and SCCP

The constant propagation and folding pass is orchestrated around Sparse Conditional Constant Propagation (SCCP) provided by the underlying `analyssa` framework, combined with custom CIL-specific folding rules [dotscope/src/compiler/passes/constants/mod.rs:1-13](). 

### Key Structures and Implementation

- **`IntOperand`**: An integer constant reduced to its CIL stack width and raw bit pattern (`W32` or `W64`) [dotscope/src/compiler/passes/constants/mod.rs:87-93](). This avoids sign-extension ambiguities when folding width-sensitive operations like `rem` versus `rem.un` or `div` versus `div.un`.
- **`fold_rem`**: Evaluates remainder operations on constant operands, safely checking for division-by-zero, overflows (`i32::MIN % -1`), and mismatched operand widths [dotscope/src/compiler/passes/constants/mod.rs:133-153]().
- **`AlgebraicResult`**: Classifies whether an algebraic simplification yields a constant value (`Constant`) or another variable copy (`Copy`) [dotscope/src/compiler/passes/constants/mod.rs:159-165]().

```mermaid
graph TD
    subcode [Code Entity Space]
    A["SsaFunction"] -->|EvaluatedBy| B["ConstantPropagation"]
    B -->|Uses| C["IntOperand"]
    C -->|FoldsVia| D["fold_rem"]
    B -->|Applies| E["AlgebraicResult"]

    Sources: dotscope/src/compiler/passes/constants/mod.rs:36-165()
```

Sources: `dotscope/src/compiler/passes/constants/mod.rs:1-170`[]

---

## 2. Algebraic and String Folding

Beyond basic constant propagation, the constant pass performs structural simplifications:
- **Identity Simplification**: Recognizes identity operations such as `x + 0 = x` and `x * 1 = x` [dotscope/src/compiler/passes/constants/mod.rs:7]() and rewrites them into variable copies.
- **Absorbing Elements**: Evaluates absorbing operations like `x * 0 = 0` and `x & 0 = 0` [dotscope/src/compiler/passes/constants/mod.rs:8]() to emit direct constant instructions.
- **Branch and Switch Simplification**: Converts conditional branches and switches into unconditional jumps (`SsaOp::Jump`) when control flow conditions evaluate to known constants [dotscope/src/compiler/passes/constants/mod.rs:9-10]().

Sources: `dotscope/src/compiler/passes/constants/mod.rs:1-35`[]

---

## 3. Inlining Pass

Small method inlining is handled by `InliningPass` (supported by helper types like `InliningContext` and `InlineCandidate`) [dotscope/src/compiler/passes/inlining.rs:48-76](). It identifies small, pure methods (such as getters/setters, constant-returning helpers, and string decryptors) and expands them directly at their call sites [dotscope/src/compiler/passes/inlining.rs:1-17].

### Inlining Criteria

A callee method is inlined if:
1. Its instruction count does not exceed `inline_threshold` [dotscope/src/compiler/passes/inlining.rs:13,178-181]().
2. Its purity level (`SsaFunction::purity()`) allows inlining (`can_inline()`) [dotscope/src/compiler/passes/inlining.rs:14,183-186]().
3. It contains no direct or indirect recursive calls [dotscope/src/compiler/passes/inlining.rs:15,188-191]().
4. The call is non-virtual (single resolution target) [dotscope/src/compiler/passes/inlining.rs:16]().
5. The callee's SSA representation is accessible within the `CompilerContext` [dotscope/src/compiler/passes/inlining.rs:17,175-176]().

```mermaid
graph TD
    subcode [Code Entity Space]
    A["InliningPass"] -->|Uses| B["InliningContext"]
    B -->|Inspects| C["SsaFunction"]
    C -->|CheckedBy| D["should_inline"]
    D -->|Validates| E["InlineCandidate"]

    Sources: dotscope/src/compiler/passes/inlining.rs:48-196()
```

Sources: `dotscope/src/compiler/passes/inlining.rs:1-200`[]

---

## 4. Copy Propagation

Copy propagation uses an iterative fixed-point algorithm to track assignment copies and replace downstream uses with their original source variables [dotscope/src/compiler/passes/copying.rs:26-34]().

### Local Type Propagation

The pass implements a CIL-specific post-step via `propagate_local_types`, which runs once per fixpoint iteration [dotscope/src/compiler/passes/copying.rs:7-11,91-95](). When a local-origin variable acts as a copy destination (e.g., `local_0 = copy phi_result`), its original CIL signature type (`original_local_types`) is propagated backward to the source variable [dotscope/src/compiler/passes/copying.rs:96-125](). This mirrors the .NET JIT's strategy of separating local slot types from computational IR types [dotscope/src/compiler/passes/copying.rs:89-90]().

Sources: `dotscope/src/compiler/passes/copying.rs:1-142`[]

---

## 5. Proxy Removal and Devirtualization

The `ProxyDevirtualizationPass` detects single-call forwarders (proxies) and no-op methods, eliminating wrapper overhead during the normalization phase [dotscope/src/compiler/passes/proxy.rs:1-44,103-110]().

### Detection Patterns

1. **Proxy Methods**: Have a single basic block (or trampolines leading to one) containing exactly one `Call`, `CallVirt`, or `NewObj` instruction, forwarding parameters directly without side effects [dotscope/src/compiler/passes/proxy.rs:119-163]().
2. **No-Op Elimination**: Identifies pure methods that simply return (void methods with only `ret`) or return a constant value, replacing calls to them with `Nop` or `Const` [dotscope/src/compiler/passes/proxy.rs:20-28,84-87]().

Sources: `dotscope/src/compiler/passes/proxy.rs:1-110`[]

---

## Pipeline Integration and Scheduling

Optimization passes are scheduled using `PassScheduler`, which maps `PassPhase` configurations to fallback layers or normalization routines [dotscope/src/compiler/scheduler.rs:30-46](), [dotscope/src/compiler/pass.rs:49-82]().

```mermaid
graph TD
    subcode [Code Entity Space]
    A["PassScheduler"] -->|Manages| B["SsaPass"]
    B -->|Includes| C["CopyPropagationPass"]
    B -->|Includes| D["ProxyDevirtualizationPass"]
    B -->|Includes| E["InliningPass"]
    A -->|ConfiguredBy| F["CompilerContext"]

    Sources: dotscope/src/compiler/scheduler.rs:47-142(), dotscope/src/compiler/pass.rs:9-82()
```

Sources: `dotscope/src/compiler/scheduler.rs:1-142`[], `dotscope/src/compiler/pass.rs:1-86`[]

---

# Page: SSA to CIL Code Generation

# SSA to CIL Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/mod.rs](dotscope/src/analysis/mod.rs)
- [dotscope/src/analysis/ssa/builder.rs](dotscope/src/analysis/ssa/builder.rs)
- [dotscope/src/analysis/ssa/converter.rs](dotscope/src/analysis/ssa/converter.rs)
- [dotscope/src/analysis/ssa/decompose.rs](dotscope/src/analysis/ssa/decompose.rs)
- [dotscope/src/analysis/ssa/mod.rs](dotscope/src/analysis/ssa/mod.rs)
- [dotscope/src/compiler/codegen/coalescing.rs](dotscope/src/compiler/codegen/coalescing.rs)
- [dotscope/src/compiler/codegen/mod.rs](dotscope/src/compiler/codegen/mod.rs)
- [dotscope/src/compiler/passes/constants/tests.rs](dotscope/src/compiler/passes/constants/tests.rs)
- [dotscope/tests/ssa.rs](dotscope/tests/ssa.rs)

</details>



## Purpose and Scope

This document details the code generation subsystem responsible for lowering optimized Static Single Assignment (SSA) functions back into executable .NET Common Intermediate Language (CIL) bytecode. This phase completes the transformation roundtrip: CIL bytecode is parsed and lifted into SSA form (`SsaFunction`), optimized via various compiler passes, and finally lowered back into raw bytecode, evaluation stack depths, local variable signatures, and exception handlers (`CompilationResult`).

The subsystem coordinates several complex tasks:
1. **Block Layout and Edge Splitting**: Determining execution order and inserting synthetic edge blocks to handle phi node copies across multi-way branches.
2. **Local Coalescing and Register Allocation**: Mapping virtual SSA variables to physical CIL local slots using either graph coloring or linear scan algorithms.
3. **Temporary Pools**: Managing reusable LIFO local slots (`TempPool`) for intermediate calculation state and phi copies.
4. **String and Array Interning**: Embedding literal values and complex structures into assembly heaps and fields using hashing utilities.
5. **Local Signature Emission**: Compacting local variable indices and generating valid method local signatures.

Sources: [`dotscope/src/compiler/codegen/mod.rs:1-93`](), [`dotscope/src/compiler/codegen/coalescing.rs:1-43`]

---

## 1. Compilation Pipeline and Architecture

The code generation entry point is encapsulated in `SsaCodeGenerator`, which processes an `SsaFunction` and yields a `CompilationResult` containing the serialized method representation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SSA Function Optimization"] --> B["Block Ordering & Edge Splitting"]
        B --> C["Local Coalescing & Register Allocation"]
        C --> D["Instruction Selection & Emission"]
        D --> E["Compilation Result"]
    end
    subgraph "Code Entity Space"
        A2["SsaFunction"] --> B2["SsaCodeGenerator"]
        B2 --> C2["LocalCoalescer"]
        C2 --> D2["TempPool & Emitter"]
        D2 --> E2["CompilationResult"]
    end
    A -.-> A2
    B -.-> B2
    C -.-> C2
    D -.-> D2
    E -.-> E2
```
*Figure 1: Bridging architectural compilation phases to Dotscope code symbols.*

Sources: [`dotscope/src/compiler/codegen/mod.rs:79-179`](), [`dotscope/src/compiler/codegen/coalescing.rs:102-110`]()

---

## 2. Block Layout and Edge Splitting

When converting out of SSA form, phi nodes must be lowered into explicit copy operations (`mov` or stack/local moves) executed along incoming control flow edges. For single-predecessor edges, copies are inserted directly at the end of the predecessor block. However, multi-way terminators (`Branch`, `BranchCmp`, `Switch`) have multiple successors and no direct code placement location on a per-edge basis.

To solve this, `SsaCodeGenerator` introduces synthetic edge blocks via `LayoutEntry`:

```mermaid
graph TD
    BlockA["LayoutEntry::Block(0)"] -->|Conditional| SplitEdge["LayoutEntry::SplitEdge{from:0, to:2}"]
    SplitEdge -->|Phi Copies Done| BlockB["LayoutEntry::Block(2)"]
    BlockA -->|Fallthrough| BlockC["LayoutEntry::Block(1)"]
```
*Figure 2: Edge splitting data flow structure for multi-way terminators.*

- `LayoutEntry::Block(usize)`: Represents a real SSA block identified by its block ID.
- `LayoutEntry::SplitEdge { from, to }`: A synthetic block carrying phi copies for a specific CFG edge between `from` and `to`. Branches target the edge block label (`split_edge_labels`), which executes the necessary copies before falling through to the real target block.

Sources: [`dotscope/src/compiler/codegen/mod.rs:136-179`]()

---

## 3. Temp Pools and Local Coalescing

### Local Coalescing (`LocalCoalescer`)
To minimize local slot usage, non-interfering SSA variables (variables whose live intervals never overlap) share the same CIL local slot. `LocalCoalescer` automatically selects an allocation strategy based on variable count thresholds:
- **Graph Coloring**: Used for small SSAs ($\le 500$ variables) [compiler/codegen/coalescing.rs:156](). Builds an `InterferenceGraph` with adjacency bitsets and achieves optimal results with $O(n^2)$ complexity.
- **Linear Scan**: Used for large SSAs ($> 500$ variables) [compiler/codegen/coalescing.rs:156](). Operates on sorted live intervals (`LiveInterval`) with $O(n \log n)$ complexity, delivering near-optimal results.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NV["Variable Count Check"] -->|&le; 500 variables| GC["Graph Coloring Interference Graph"]
        NV -->|&gt; 500 variables| LS["Linear Scan Live Intervals"]
        GC --> RA["Local Allocation Mapping"]
        LS --> RA
    end
    subgraph "Code Entity Space"
        NV2["LocalCoalescer::build"] -->|&le; 500| GC2["LocalCoalescer::build_graph_coloring"]
        NV2 -->|&gt; 500| LS2["LocalCoalescer::build_linear_scan"]
        GC2 --> RA2["LocalAllocation"]
        LS2 --> RA2
    end
    NV -.-> NV2
    GC -.-> GC2
    LS -.-> LS2
    RA -.-> RA2
```
*Figure 3: Local coalescing strategy selection and allocation mapping.*

### Temporary Pools (`TempPool`)
During code generation, temporary variables (such as those required for phi copies or intermediate expression evaluations) draw from a reusable pool called `TempPool`.
- Slots are tracked by type (`HashMap<SsaType, Vec<u16>>`) [compiler/codegen/mod.rs:114].
- Uses LIFO stack order via `try_allocate` and `release` to maximize CPU cache locality during reallocation [compiler/codegen/mod.rs:116-128].

Sources: [`dotscope/src/compiler/codegen/mod.rs:106-134`](), [`dotscope/src/compiler/codegen/coalescing.rs:1-192`]()

---

## 4. String and Array Interning

Complex constants, large immediate arrays, and embedded string tokens require serialization into metadata heaps or raw data sections during code generation.
- **Hashing**: Array data and constant blobs are indexed via a default implementation hashing helper `crc32_hash` to ensure deduplication and stable naming [compiler/codegen/mod.rs:49-55].
- **Signatures**: Field and local signatures are constructed using helper structures like `SignatureField` and `SignatureLocalVariable` before being injected into standalone signature standalone blobs or assembly metadata tables.

Sources: [`dotscope/src/compiler/codegen/mod.rs:44-77`]()

---

## 5. Local Signature Emission

Once variables are assigned to storage locations (`VarStorage::Arg`, `VarStorage::Local`, or `VarStorage::Stack`) [compiler/codegen/mod.rs:96-104], the code generator compiles the final local signature array (`locals: Vec<SignatureLocalVariable>`) [compiler/codegen/mod.rs:89].
- Unused local slots are stripped.
- Remaining slots are compacted via `original_to_compacted` mappings [compiler/codegen/coalescing.rs:109].
- The resulting signature definitions are packaged alongside the bytecode and remapped exception handlers into `CompilationResult` for assembly emission [compiler/codegen/mod.rs:79-93].

Sources: [`dotscope/src/compiler/codegen/mod.rs:79-104`](), [`dotscope/src/compiler/codegen/coalescing.rs:102-110`]()

---

# Page: CIL Emulation Engine

# CIL Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/engine/interpreter/handlers.rs](dotscope/src/emulation/engine/interpreter/handlers.rs)
- [dotscope/src/emulation/engine/resolution.rs](dotscope/src/emulation/engine/resolution.rs)
- [dotscope/src/emulation/mod.rs](dotscope/src/emulation/mod.rs)
- [dotscope/src/emulation/process/builder.rs](dotscope/src/emulation/process/builder.rs)
- [dotscope/src/emulation/process/config.rs](dotscope/src/emulation/process/config.rs)
- [dotscope/src/emulation/runtime/hook/types.rs](dotscope/src/emulation/runtime/hook/types.rs)
- [dotscope/src/emulation/runtime/state.rs](dotscope/src/emulation/runtime/state.rs)
- [dotscope/src/emulation/thread/scheduler.rs](dotscope/src/emulation/thread/scheduler.rs)
- [dotscope/src/emulation/value/emvalue.rs](dotscope/src/emulation/value/emvalue.rs)

</details>



## Purpose and Scope

The CIL Emulation Engine provides a controlled execution environment for .NET Common Intermediate Language (CIL) bytecode (`[dotscope/src/emulation/mod.rs:1-7]()`). Because many .NET obfuscators rely on dynamic string decryption, runtime value computation, and custom control flow initialization that static analysis cannot easily resolve, the emulation engine executes targeted methods inside a simulated runtime. 

The core engine is structured into five primary subsystems, detailed in the child pages:
- [Process, Configuration and Threads](#5.1) — Configuring process limits, presets, and scheduling threads.
- [Interpreter, Values and Call Resolution](#5.2) — The evaluation stack, bytecode dispatch loop, and method resolution tiers.
- [Memory Model: Address Space and Managed Heap](#5.3) — Virtual address spaces, copy-on-write memory, and heap objects.
- [BCL Stubs and Native Interop](#5.4) — Base Class Library hooks, hook priorities, and P/Invoke registries.
- [Exceptions and Engine Control](#5.5) — CLR exception handling, unwinding, and execution limits.

```mermaid
graph TD
    PB[ProcessBuilder] --> EP[EmulationProcess]
    EP --> AS[AddressSpace]
    EP --> TS[ThreadScheduler]
    EP --> RS[RuntimeState]
    TS --> ET[EmulationThread]
    ET --> INT[Interpreter]
    INT --> HM[HookManager]
    INT --> HEAP[ManagedHeap]

    subgraph "Code Entity Space"
      PB
      EP
      AS
      TS
      RS
      ET
      INT
      HM
      HEAP
    end
```
Sources: `dotscope/src/emulation/mod.rs:1-175`, `dotscope/src/emulation/process/builder.rs:78-102`, `dotscope/src/emulation/runtime/state.rs:77-88`

---

## 5.1 Process, Configuration and Threads

The process layer coordinates the entire emulation lifecycle via `ProcessBuilder` and `EmulationProcess` (`[dotscope/src/emulation/mod.rs:22-25]()`). `EmulationConfig` establishes resource boundaries, security policies, and execution limits through preset profiles such as `EmulationConfig::extraction()` or `EmulationConfig::analysis()` (`[dotscope/src/emulation/process/config.rs:20-43]()`). 

Concurrency and multi-threading are managed by `ThreadScheduler`, which implements a priority-based cooperative thread scheduler using quantum time slicing across `EmulationThread` contexts (`[dotscope/src/emulation/thread/scheduler.rs:1-25]()`).

For details, see [Process, Configuration and Threads](#5.1).

Sources: `dotscope/src/emulation/mod.rs:22-25`, `dotscope/src/emulation/process/config.rs:20-43`, `dotscope/src/emulation/thread/scheduler.rs:1-25`

---

## 5.2 Interpreter, Values and Call Resolution

The core interpreter loop steps through instructions (`[dotscope/src/emulation/mod.rs:39-42]()`), manipulating `EmValue` items on the evaluation stack (`[dotscope/src/emulation/value/emvalue.rs:15-45]()`). Instruction handlers perform local variable loads/stores, arithmetic operations, and field accesses (`[dotscope/src/emulation/engine/interpreter/handlers.rs:1-40]()`). 

When method calls occur (`call`, `callvirt`, `calli`), the call resolver returns structured instructions like `CallResolution::EnterMethod`, `CallResolution::HookedBypass`, or `CallResolution::Redirect` to handle virtual dispatch, delegate invocation, and type initialization without recursive stack overflow (`[dotscope/src/emulation/engine/resolution.rs:1-88]()`).

```mermaid
graph TD
    I[Interpreter::step] --> H[Instruction Handlers]
    H --> V[EmValue Stack Op]
    H --> C[Call Resolution]
    C -->|Hook/Native| HB[CallResolution::HookedBypass]
    C -->|CIL Body| EM[CallResolution::EnterMethod]
    C -->|Indirect/Reflection| RD[CallResolution::Redirect]

    subgraph "Execution Flow"
      I
      H
      V
      C
      HB
      EM
      RD
    end
```
Sources: `dotscope/src/emulation/engine/interpreter/handlers.rs:27-40`, `dotscope/src/emulation/engine/resolution.rs:19-88`, `dotscope/src/emulation/value/emvalue.rs:15-45`

For details, see [Interpreter, Values and Call Resolution](#5.2).

---

## 5.3 Memory Model: Address Space and Managed Heap

The memory model provides a simulated virtual address space (`AddressSpace`) capable of mapping PE images, raw data buffers, unmanaged allocations, and a managed heap (`ManagedHeap`) (`[dotscope/src/emulation/mod.rs:32-36]()`). It supports copy-on-write memory semantics (`cowfile::CowFile`) for safe isolation during analysis (`[dotscope/src/emulation/process/builder.rs:80-82]()`). Objects, arrays, strings, and static fields are allocated and protected with explicit memory boundaries.

For details, see [Memory Model: Address Space and Managed Heap](#5.3).

Sources: `dotscope/src/emulation/mod.rs:32-36`, `dotscope/src/emulation/process/builder.rs:80-82`

---

## 5.4 BCL Stubs and Native Interop

To emulate real-world .NET binaries, the engine includes over 600 Base Class Library (BCL) hooks covering namespaces like `System`, `Text`, `IO`, `Reflection`, and `Crypto` (`[dotscope/src/emulation/mod.rs:43-46]()`). The `RuntimeState` coordinates `HookManager` to intercept method calls using prioritized hooks (`HookPriority`), allowing transparent substitution of managed routines or P/Invoke calls into Windows API stubs and native function registries (`[dotscope/src/emulation/runtime/state.rs:77-162]`, `[dotscope/src/emulation/runtime/hook/types.rs:22-58]()`).

For details, see [BCL Stubs and Native Interop](#5.4).

Sources: `dotscope/src/emulation/runtime/state.rs:77-162`, `dotscope/src/emulation/runtime/hook/types.rs:22-58`

---

## 5.5 Exceptions and Engine Control

The emulation engine implements the Common Language Runtime (CLR) exception model, supporting exception object allocation, handler search, stack unwinding, and `try`/`catch`/`finally` clause evaluation (`[dotscope/src/emulation/mod.rs:150-154]()`). The execution controller monitors hard limits such as maximum instruction counts, timeout intervals, call stack depths, and heap consumption to safely halt runaway or infinite emulation loops.

For details, see [Exceptions and Engine Control](#5.5).

Sources: `dotscope/src/emulation/mod.rs:150-154`

---

# Page: Process, Configuration and Threads

# Process, Configuration and Threads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/engine/context/metadata.rs](dotscope/src/emulation/engine/context/metadata.rs)
- [dotscope/src/emulation/engine/context/types.rs](dotscope/src/emulation/engine/context/types.rs)
- [dotscope/src/emulation/engine/interpreter/handlers.rs](dotscope/src/emulation/engine/interpreter/handlers.rs)
- [dotscope/src/emulation/engine/resolution.rs](dotscope/src/emulation/engine/resolution.rs)
- [dotscope/src/emulation/engine/typeops/mod.rs](dotscope/src/emulation/engine/typeops/mod.rs)
- [dotscope/src/emulation/loader/peloader.rs](dotscope/src/emulation/loader/peloader.rs)
- [dotscope/src/emulation/mod.rs](dotscope/src/emulation/mod.rs)
- [dotscope/src/emulation/process/builder.rs](dotscope/src/emulation/process/builder.rs)
- [dotscope/src/emulation/process/config.rs](dotscope/src/emulation/process/config.rs)
- [dotscope/src/emulation/process/execution.rs](dotscope/src/emulation/process/execution.rs)
- [dotscope/src/emulation/runtime/hook/types.rs](dotscope/src/emulation/runtime/hook/types.rs)
- [dotscope/src/emulation/runtime/state.rs](dotscope/src/emulation/runtime/state.rs)
- [dotscope/src/emulation/thread/context.rs](dotscope/src/emulation/thread/context.rs)
- [dotscope/src/emulation/thread/scheduler.rs](dotscope/src/emulation/thread/scheduler.rs)
- [dotscope/src/emulation/value/emvalue.rs](dotscope/src/emulation/value/emvalue.rs)

</details>



## Purpose and Scope
This page details the structural scaffolding of the `dotscope` CIL emulation engine. It covers process initialization via `ProcessBuilder`, comprehensive configuration options and presets (`EmulationConfig`), resource boundaries (`EmulationLimits`), runtime artifact capture (`CaptureContext`), and cooperative multithreading managed by `ThreadScheduler` and `EmulationThread`.

Sources: `[dotscope/src/emulation/mod.rs:1-197](), [dotscope/src/emulation/process/builder.rs:1-102](), [dotscope/src/emulation/process/config.rs:1-50]()`

---

## 1. Process Model and `ProcessBuilder`

The central orchestrator for .NET emulation is `EmulationProcess`, which binds an assembly graph, a shared virtual address space (`AddressSpace`), runtime hooks (`RuntimeState`), and execution limits (`EmulationLimits`) [asset: `dotscope/src/emulation/process/execution.rs`]. 

`ProcessBuilder` provides a fluent API for assembling this environment [asset: `dotscope/src/emulation/process/builder.rs`]. During construction, it processes PE images through `PeLoader`, configures memory protections, and optionally pre-populates static fields via the `FieldRva` table using `populate_fieldrva_statics`.

```mermaid
graph TD
    PB["ProcessBuilder"] -->|build()| EP["EmulationProcess"]
    PB -->|assembly()| CO["CilObject"]
    PB -->|map_pe_image()| PL["PeLoader"]
    PB -->|config()| EC["EmulationConfig"]
    PL --> AS["AddressSpace"]
    EP --> AS
    EP --> RS["RuntimeState"]
    EP --> CC["CaptureContext"]
    EP --> TS["ThreadScheduler"]
    
    subclass PB,EP,AS,RS,CC,TS codeEntity;
```
*Figure 1: Process construction flow mapping `ProcessBuilder` methods to core runtime entities.*

Sources: `[dotscope/src/emulation/process/builder.rs:1-196](), [dotscope/src/emulation/process/execution.rs:160-182]()`

---

## 2. Configuration Presets and Limits

`EmulationConfig` aggregates sub-configurations controlling execution limits, memory behavior, stubs, tracing, and simulated environment variables [asset: `dotscope/src/emulation/process/config.rs`]. 

### Presets
`EmulationConfig` exposes several static preset constructors optimized for specific workloads:
* **`EmulationConfig::extraction()`**: Tuned for unpacking heavily obfuscated or packed samples; enables extended instruction and call depth limits.
* **`EmulationConfig::analysis()`**: Balanced profile for static/symbolic data flow integration.
* **`EmulationConfig::full()`**: Enables all stubs, full exception handling, and multi-threading.
* **`EmulationConfig::minimal()`**: Lightweight profile designed strictly for simple constant folding.

| Configuration Struct | Primary Fields | Purpose |
|----------------------|----------------|---------|
| `EmulationLimits` | `max_instructions`, `max_call_depth`, `max_heap_bytes`, `timeout_ms` | Resource constraints to prevent runaway loops |
| `MemoryConfig` | `max_heap_objects`, `heap_size_limit` | Managed heap sizing and memory layout limits |
| `StubConfig` | `bcl_stubs`, `pinvoke_stubs`, `strict` | BCL hook and native interop enablement |
| `CaptureConfig` | `capture_assemblies`, `capture_strings`, `capture_files` | Runtime data extraction switches |

Sources: `[dotscope/src/emulation/process/config.rs:1-167]()`

---

## 3. Resource Limits and Safety Bounds

The emulation engine enforces strict safety boundaries to guard against infinite loops, decompression bombs, and excessive memory exhaustion [asset: `dotscope/src/emulation/process/config.rs`, `dotscope/src/emulation/process/execution.rs`]. 

When limits are violated, execution halts and returns an `EmulationOutcome::LimitReached` containing a `LimitKind` variant:

```rust
pub enum LimitKind {
    Instructions(u64),
    CallDepth(usize),
    HeapObjects(usize),
    HeapBytes(usize),
    Timeout,
}
```

Sources: `[dotscope/src/emulation/process/config.rs:169-210](), [dotscope/src/emulation/process/execution.rs:85-119]()`

---

## 4. Capture Subsystem

The capture subsystem records significant runtime events and generated artifacts without altering execution semantics [asset: `dotscope/src/emulation/mod.rs`]. Managed by `CaptureContext`, it tracks:
* **Captured Assemblies**: Assemblies loaded dynamically via `System.Reflection.Assembly.Load` (`CapturedAssembly`) [asset: `dotscope/src/emulation/mod.rs`].
* **Captured Strings**: Decrypted strings extracted from heap allocations or string decryption routines (`CapturedString`) [asset: `dotscope/src/emulation/mod.rs`].
* **File and Network Operations**: Intercepted file system and socket interactions (`FileOperation`, `NetworkOperation`) [asset: `dotscope/src/emulation/mod.rs`].

Sources: `[dotscope/src/emulation/mod.rs:140-175]()`

---

## 5. Cooperative Thread Scheduler and Thread Contexts

Multi-threading during emulation is driven by `ThreadScheduler`, which implements a preemptive, priority-based cooperative scheduling algorithm [asset: `dotscope/src/emulation/thread/scheduler.rs`].

```mermaid
graph TD
    TS["ThreadScheduler"] -->|ready_queue| SE["ScheduleEntry"]
    SE -->|thread_id| ET["EmulationThread"]
    ET --> LS["LocalVariables"]
    ET --> ES["EvaluationStack"]
    ET --> AS["ArgumentStorage"]
    ET --> IN["Interpreter"]
    
    subclass TS,SE,ET,LS,ES,AS,IN codeEntity;
```
*Figure 2: Thread scheduling and execution context architecture.*

### Scheduling Mechanics
* **Priority Levels**: Threads are prioritized across 5 levels (`ThreadPriority`), managed through a binary heap ordered by priority and FIFO sequence numbers (`ScheduleEntry`) [asset: `dotscope/src/emulation/thread/scheduler.rs`].
* **Time Quanta**: Each thread executes for a configurable number of instructions (`thread_quantum`) before the scheduler preempts it [asset: `dotscope/src/emulation/process/config.rs`, `dotscope/src/emulation/thread/scheduler.rs`].
* **Deadlock Detection**: If all threads transition to a waiting state (`WaitReason`), the scheduler halts and reports `SchedulerOutcome::Deadlock` [asset: `dotscope/src/emulation/thread/scheduler.rs`].

### Thread Contexts (`EmulationThread`)
Each thread maintains isolated execution state:
* `EvaluationStack`: CIL evaluation stack with preallocated capacity and overflow protection [asset: `dotscope/src/emulation/mod.rs`].
* `LocalVariables`: Type-aware local variable frames [asset: `dotscope/src/emulation/mod.rs`].
* `ArgumentStorage`: Method argument slots for the current call stack [asset: `dotscope/src/emulation/mod.rs`].

Sources: `[dotscope/src/emulation/process/config.rs:116-126](), [dotscope/src/emulation/mod.rs:163-168](), [dotscope/src/emulation/thread/scheduler.rs:1-193]()`

---

# Page: Interpreter, Values and Call Resolution

# Interpreter, Values and Call Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/engine/callresolver.rs](dotscope/src/emulation/engine/callresolver.rs)
- [dotscope/src/emulation/engine/dispatch.rs](dotscope/src/emulation/engine/dispatch.rs)
- [dotscope/src/emulation/engine/interpreter/handlers.rs](dotscope/src/emulation/engine/interpreter/handlers.rs)
- [dotscope/src/emulation/engine/resolution.rs](dotscope/src/emulation/engine/resolution.rs)
- [dotscope/src/emulation/mod.rs](dotscope/src/emulation/mod.rs)
- [dotscope/src/emulation/process/builder.rs](dotscope/src/emulation/process/builder.rs)
- [dotscope/src/emulation/process/config.rs](dotscope/src/emulation/process/config.rs)
- [dotscope/src/emulation/runtime/bcl/interop/marshal.rs](dotscope/src/emulation/runtime/bcl/interop/marshal.rs)
- [dotscope/src/emulation/runtime/hook/types.rs](dotscope/src/emulation/runtime/hook/types.rs)
- [dotscope/src/emulation/runtime/native.rs](dotscope/src/emulation/runtime/native.rs)
- [dotscope/src/emulation/runtime/state.rs](dotscope/src/emulation/runtime/state.rs)
- [dotscope/src/emulation/thread/scheduler.rs](dotscope/src/emulation/thread/scheduler.rs)
- [dotscope/src/emulation/value/emvalue.rs](dotscope/src/emulation/value/emvalue.rs)
- [dotscope/src/error.rs](dotscope/src/error.rs)
- [dotscope/src/file/pe.rs](dotscope/src/file/pe.rs)
- [dotscope/src/metadata/cilobject.rs](dotscope/src/metadata/cilobject.rs)
- [dotscope/src/metadata/tables/module/loader.rs](dotscope/src/metadata/tables/module/loader.rs)
- [dotscope/src/metadata/typesystem/encoder.rs](dotscope/src/metadata/typesystem/encoder.rs)

</details>



## Purpose and Scope

This page documents the internal architecture of the CIL emulation execution engine within `dotscope`. It covers the runtime value system (`EmValue`), the instruction dispatch and handler framework (`Interpreter`), non-recursive method resolution enums (`CallResolution` and `NewObjResolution`), and the multi-tiered method dispatch pipeline managed by `CallResolver`. These components collectively provide the execution runtime required for dynamic string decryption, deobfuscation, and state resolution.

Sources: `[dotscope/src/emulation/mod.rs:1-175]()`, `[dotscope/src/emulation/engine/callresolver.rs:1-67]()`

---

## 1. `EmValue` Representation and Data Model

All values on the CIL evaluation stack, local variable slots, argument arrays, and object fields are represented by the `EmValue` enum. This type bridges .NET type semantics with the Rust emulation environment, supporting primitive types, references, managed/unmanaged pointers, inline value types (structs), and symbolic values for taint analysis.

```text
Natural Language Space                  Code Entity Space
----------------------                  -----------------
Runtime Value Variant         ---->     EmValue::I32(i32)
64-bit Integer                ---->     EmValue::I64(i64)
Managed Heap Reference        ---->     EmValue::ObjectRef(HeapRef)
Managed Pointer               ---->     EmValue::ManagedPtr(ManagedPointer)
Symbolic Unknown Value        ---->     EmValue::Symbolic(SymbolicValue)
```

To prevent memory inflation across hot execution paths, `EmValue` enforces a strict size bound via a compile-time assertion that its memory footprint does not exceed 104 bytes `[dotscope/src/emulation/value/emvalue.rs:170-172]`. Variants containing complex payloads (such as `CilFlavor::FnPtr`) box their contents to maintain this bound `[dotscope/src/emulation/value/emvalue.rs:162-165]()`.

```mermaid
graph TD
    subcode["Code Entity Space: EmValue Variants"]
    EmVal[EmValue] -->|Primitive| I32["EmValue::I32"]
    EmVal -->|Primitive| I64["EmValue::I64"]
    EmVal -->|Reference| ObjRef["EmValue::ObjectRef(HeapRef)"]
    EmVal -->|Pointer| ManPtr["EmValue::ManagedPtr(ManagedPointer)"]
    EmVal -->|Pointer| UnmanPtr["EmValue::UnmanagedPtr(u64)"]
    EmVal -->|Structured| ValType["EmValue::ValueType{type_token,fields}"]
    EmVal -->|Analysis| Sym["EmValue::Symbolic(SymbolicValue)"]

    style EmVal fill:none,stroke:#000,stroke-width:2px
    style I32 fill:none,stroke:#000,stroke-width:1px
    style I64 fill:none,stroke:#000,stroke-width:1px
    style ObjRef fill:none,stroke:#000,stroke-width:1px
    style ManPtr fill:none,stroke:#000,stroke-width:1px
    style UnmanPtr fill:none,stroke:#000,stroke-width:1px
    style ValType fill:none,stroke:#000,stroke-width:1px
    style Sym fill:none,stroke:#000,stroke-width:1px
```

Sources: `[dotscope/src/emulation/value/emvalue.rs:15-172]()`

---

## 2. Instruction Handlers and Dispatch Loop

The `Interpreter` executes individual CIL instructions by invoking specialized handler methods on an active `EmulationThread`. Handlers are grouped into functional categories including local variable manipulation, argument access, arithmetic/bitwise operations, conditional/unconditional branching, array indexing, and field loading/storing `[dotscope/src/emulation/engine/interpreter/handlers.rs:27-40]()`.

```mermaid
graph TD
    subcode["Code Entity Space: Instruction Handler Dispatch"]
    Step["Interpreter::step()"] -->|Decode| Inst["Instruction"]
    Inst -->|Locals| LoadLoc["Interpreter::load_local() / store_local()"]
    Inst -->|Arguments| LoadArg["Interpreter::load_argument() / store_argument()"]
    Inst -->|Arithmetic| BinOp["Interpreter::binary_op()"]
    Inst -->|Pointers| Addr["Interpreter::load_local_address()"]

    style Step fill:none,stroke:#000,stroke-width:2px
    style Inst fill:none,stroke:#000,stroke-width:1px
    style LoadLoc fill:none,stroke:#000,stroke-width:1px
    style LoadArg fill:none,stroke:#000,stroke-width:1px
    style BinOp fill:none,stroke:#000,stroke-width:1px
    style Addr fill:none,stroke:#000,stroke-width:1px
```

Instruction handlers interact directly with `EmulationThread` state, popping operands from the evaluation stack, executing operations against `EmValue` semantics, and pushing results back or updating local/argument arrays `[dotscope/src/emulation/engine/interpreter/handlers.rs:69-185]()`.

Sources: `[dotscope/src/emulation/engine/interpreter/handlers.rs:1-197]()`

---

## 3. Non-Recursive Resolution Enums

To prevent call stack overflows during deep or cyclic method dispatch (such as complex reflection invokes or recursive stub forwarding), method call resolution is decoupled from instruction pointer execution using iterative enums: `CallResolution` and `NewObjResolution` `[dotscope/src/emulation/engine/resolution.rs:1-129]()`.

| Resolution Enum | Variant | Action Taken by Main Execution Loop |
|-----------------|---------|-------------------------------------|
| `CallResolution` | `HookedBypass` | Push return value (if any) and advance instruction pointer. |
| `CallResolution` | `EnterMethod` | Push a new `ThreadCallFrame` and transfer control to target method body. |
| `CallResolution` | `ReturnSynthetic` | Push synthetic/default return value and advance instruction pointer. |
| `CallResolution` | `ThrowException` | Route synthetic exception through CIL exception handling (`try`/`catch`). |
| `CallResolution` | `Redirect` | Re-enter `resolve_call()` with a new target token (bounded by `MAX_REDIRECT_DEPTH`) `[dotscope/src/emulation/engine/resolution.rs:13-88]()`. |
| `NewObjResolution` | `HookedBypass` | Push allocated `HeapRef` object reference and advance instruction pointer. |
| `NewObjResolution` | `EnterConstructor` | Enter constructor CIL body with pre-allocated `HeapRef` object. |
| `NewObjResolution` | `DefaultObject` | Push default object reference and advance instruction pointer `[dotscope/src/emulation/engine/resolution.rs:93-129]()`. |

Sources: `[dotscope/src/emulation/engine/resolution.rs:1-129]()`

---

## 4. CallResolver Tiers and Virtual Dispatch

The `CallResolver` manages the multi-tier method resolution pipeline used during `call`, `callvirt`, and `calli` instructions `[dotscope/src/emulation/engine/callresolver.rs:1-67]()`. 

```text
Natural Language Space                  Code Entity Space
----------------------                  -----------------
Token Cache Lookup            ---->     CallResolver::token_cache (DashMap<Token, TokenCacheEntry>)
Fast Reject (~95% hits)       ---->     TokenCacheEntry::NoMatch
Pre-resolved Method Metadata  ---->     TokenCacheEntry::Cached(ResolvedMethodInfo)
Virtual Method Dispatch       ---->     DispatchResolver
Type Constructor Check        ---->     CctorTracker / TypeInitState
```

### Token-Cached Hook Dispatch
On the first invocation of a method token, the resolver performs full metadata lookup (`CilTypeReference` resolution and signature parsing) and checks the `HookManager` registry `[dotscope/src/emulation/engine/callresolver.rs:20-28]()`. Subsequent calls hit the lock-free `DashMap` token cache, returning either `TokenCacheEntry::NoMatch` (skipping metadata lookup entirely) or `TokenCacheEntry::Cached(ResolvedMethodInfo)` `[dotscope/src/emulation/engine/callresolver.rs:69-115]()`.

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space: Call Resolution Pipeline"]
    Call["Method Call Site"] -->|Calls| Res["CallResolver::resolve_call()"]
    Res -->|Checks| Cache["CallResolver::token_cache: DashMap<Token, TokenCacheEntry>"]
    Cache -->|Miss| Meta["Metadata Resolution & Hook Matching"]
    Cache -->|Hit: NoMatch| Fast["Fast Path: No Hook"]
    Cache -->|Hit: Cached| HookExec["HookManager::execute()"]
    Meta -->|Store| Cache

    style Call fill:none,stroke:#000,stroke-width:2px
    style Res fill:none,stroke:#000,stroke-width:1px
    style Cache fill:none,stroke:#000,stroke-width:1px
    style Meta fill:none,stroke:#000,stroke-width:1px
    style Fast fill:none,stroke:#000,stroke-width:1px
    style HookExec fill:none,stroke:#000,stroke-width:1px
```

Sources: `[dotscope/src/emulation/engine/callresolver.rs:1-157]()`

---

# Page: Memory Model: Address Space and Managed Heap

# Memory Model: Address Space and Managed Heap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/deobfuscation/decryptors.rs](dotscope/src/deobfuscation/decryptors.rs)
- [dotscope/src/deobfuscation/passes/unflattening/resolve.rs](dotscope/src/deobfuscation/passes/unflattening/resolve.rs)
- [dotscope/src/emulation/capture/context.rs](dotscope/src/emulation/capture/context.rs)
- [dotscope/src/emulation/memory/addressspace.rs](dotscope/src/emulation/memory/addressspace.rs)
- [dotscope/src/emulation/memory/heap/arrays.rs](dotscope/src/emulation/memory/heap/arrays.rs)
- [dotscope/src/emulation/memory/heap/collections.rs](dotscope/src/emulation/memory/heap/collections.rs)
- [dotscope/src/emulation/memory/heap/mod.rs](dotscope/src/emulation/memory/heap/mod.rs)
- [dotscope/src/emulation/memory/heap/streams.rs](dotscope/src/emulation/memory/heap/streams.rs)
- [dotscope/src/emulation/memory/region.rs](dotscope/src/emulation/memory/region.rs)
- [dotscope/src/emulation/thread/state.rs](dotscope/src/emulation/thread/state.rs)

</details>



This page details the memory model of the `dotscope` CIL emulation engine, focusing on the unified `AddressSpace`, page-based and heap-level copy-on-write (CoW) semantics, memory protection levels, unmanaged allocations, and structured representations within the managed heap (`ManagedHeap`, arrays, collections, streams, and PE image mappings).

---

## 1. Unified Address Space and Memory Regions

The emulated .NET process memory is centralized within `AddressSpace`, which aggregates three primary subsystems:
- The managed heap via `SharedHeap` (`[dotscope/src/emulation/memory/addressspace.rs:86-171]()`)
- Mapped memory regions (`MemoryRegion`) encompassing PE images, raw data, and unmanaged allocations (`[dotscope/src/emulation/memory/region.rs:1-26]()`)
- Static field storage (`StaticFieldStorage`) shared across emulation threads (`[dotscope/src/emulation/memory/addressspace.rs:1-10]`)

Memory regions are protected via `MemoryProtection` flags modeled after Windows `PAGE_*` constants, supporting read, write, execute, and guard permissions (`[dotscope/src/emulation/memory/region.rs:78-108]()`). PE images map their sections into the address space using `SectionInfo` structures (`[dotscope/src/emulation/memory/region.rs:173-190]()`) derived from the PE headers.

```mermaid
graph TD
    subcode [Code Entity Space]
    AS["AddressSpace"] --> SH["SharedHeap"]
    AS --> MR["MemoryRegion"]
    AS --> SFS["StaticFieldStorage"]
    SH --> MH["ManagedHeap"]
    MR --> MP["MemoryProtection"]
    MR --> SI["SectionInfo"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Address Space and Memory Components.*

Sources: `[dotscope/src/emulation/memory/addressspace.rs:1-171]()`, `[dotscope/src/emulation/memory/region.rs:1-190]()`

---

## 2. Managed Heap Architecture (`SharedHeap` and `ManagedHeap`)

The managed heap simulates the garbage-collected .NET heap. It is wrapped in `SharedHeap` (backed by an `Arc<ManagedHeap>`), which allows cheap cloning and sharing across multiple emulation threads and contexts while maintaining reference semantics (`[dotscope/src/emulation/memory/addressspace.rs:59-90]`).

`ManagedHeap` utilizes interior mutability via `RwLock` to enable concurrent reads and exclusive writes without requiring `&mut self` bindings (`[dotscope/src/emulation/memory/heap/mod.rs:13-17]()`). Heap allocations are bounded by a configurable `max_size` limit, checked prior to committing host memory (`[dotscope/src/emulation/memory/heap/arrays.rs:30-38]()`). Heap objects are addressed via opaque `HeapRef` handles (`[dotscope/src/emulation/memory/heap/mod.rs:31-35]()`).

```mermaid
graph LR
    subcode [Heap Architecture]
    SH2[SharedHeap] -->|Arc| MH2[ManagedHeap]
    MH2 -->|RwLock| ST[HeapState]
    ST --> OBJ[HashMap<ObjectId, HeapObject>]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: SharedHeap and ManagedHeap Internal Structure.*

Sources: `[dotscope/src/emulation/memory/addressspace.rs:59-185]()`, `[dotscope/src/emulation/memory/heap/mod.rs:1-60]()`

---

## 3. Heap Objects: Arrays, Collections, and Streams

`ManagedHeap` stores objects as variants of `HeapObject`, covering strings, boxed values, delegates, arrays, dictionaries, and stream objects.

### Arrays and Multi-Dimensional Arrays
Single-dimensional and multi-dimensional arrays track their element types via `CilFlavor` and host their elements in contiguous `Vec<EmValue>` buffers (`[dotscope/src/emulation/memory/heap/arrays.rs:30-105]()`). Bounds checking is strictly enforced, returning `EmulationError::ArrayIndexOutOfBounds` on violations (`[dotscope/src/emulation/memory/heap/arrays.rs:128-132]()`).

### Collections
Dictionary, List, Stack, Queue, and HashSet types are implemented on `ManagedHeap` (`[dotscope/src/emulation/memory/heap/collections.rs:1-19]()`). Dictionaries utilize `DictionaryKey` variants (integers, strings, booleans, chars, object references, and nulls) for robust lookups matching .NET semantics (`[dotscope/src/emulation/memory/heap/mod.rs:163-179]()`, `[dotscope/src/emulation/memory/heap/collections.rs:27-65]()`).

### Streams
Stream objects (`MemoryStream`, resource streams) are allocated via `ManagedHeap::alloc_stream` (`[dotscope/src/emulation/memory/heap/streams.rs:35-37]()`). They maintain an internal data buffer (`Vec<u8>`) and a cursor position, supporting byte-level and slice reads (`[dotscope/src/emulation/memory/heap/streams.rs:73-143]()`).

Sources: `[dotscope/src/emulation/memory/heap/arrays.rs:1-105]()`, `[dotscope/src/emulation/memory/heap/collections.rs:1-65]()`, `[dotscope/src/emulation/memory/heap/streams.rs:1-143]()`

---

## 4. Copy-on-Write (CoW) Semantics and Forking

`dotscope` implements copy-on-write semantics at two distinct levels:
1. **Managed Heap Level**: `SharedHeap::fork()` utilizes `imbl::HashMap` for structural sharing (`[dotscope/src/emulation/memory/addressspace.rs:152-170]()`). Forking is an $O(1)$ operation where original and forked heaps share underlying object maps until modifications occur.
2. **Memory Region Level**: Unmanaged regions, PE maps, and stack pages are divided into 4KB `Page` blocks (`[dotscope/src/emulation/memory/region.rs:10-15]()`). Writes trigger page-level duplication, allowing parent and child address spaces to share unmodified memory.

```mermaid
graph TD
    subcode [Copy-on-Write Flow]
    H1["SharedHeap::fork"] -->|imbl structural sharing| H2["Forked SharedHeap"]
    H2 -->|Read Op| SHARED["Shared Immutable Nodes"]
    H2 -->|Write Op| COPIED["Copied Modified Node"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Structural Sharing and Heap Forking.*

Sources: `[dotscope/src/emulation/memory/addressspace.rs:152-170]()`, `[dotscope/src/emulation/memory/region.rs:10-15]()`

---

# Page: BCL Stubs and Native Interop

# BCL Stubs and Native Interop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/engine/callresolver.rs](dotscope/src/emulation/engine/callresolver.rs)
- [dotscope/src/emulation/runtime/bcl/appdomain.rs](dotscope/src/emulation/runtime/bcl/appdomain.rs)
- [dotscope/src/emulation/runtime/bcl/crypto/derivation.rs](dotscope/src/emulation/runtime/bcl/crypto/derivation.rs)
- [dotscope/src/emulation/runtime/bcl/interop/marshal.rs](dotscope/src/emulation/runtime/bcl/interop/marshal.rs)
- [dotscope/src/emulation/runtime/bcl/io/binaryreader.rs](dotscope/src/emulation/runtime/bcl/io/binaryreader.rs)
- [dotscope/src/emulation/runtime/bcl/io/filestream.rs](dotscope/src/emulation/runtime/bcl/io/filestream.rs)
- [dotscope/src/emulation/runtime/bcl/io/stream.rs](dotscope/src/emulation/runtime/bcl/io/stream.rs)
- [dotscope/src/emulation/runtime/bcl/limits.rs](dotscope/src/emulation/runtime/bcl/limits.rs)
- [dotscope/src/emulation/runtime/bcl/mod.rs](dotscope/src/emulation/runtime/bcl/mod.rs)
- [dotscope/src/emulation/runtime/bcl/reflection/helpers.rs](dotscope/src/emulation/runtime/bcl/reflection/helpers.rs)
- [dotscope/src/emulation/runtime/bcl/reflection/modules.rs](dotscope/src/emulation/runtime/bcl/reflection/modules.rs)
- [dotscope/src/emulation/runtime/bcl/reflection/types.rs](dotscope/src/emulation/runtime/bcl/reflection/types.rs)
- [dotscope/src/emulation/runtime/bcl/runtime.rs](dotscope/src/emulation/runtime/bcl/runtime.rs)
- [dotscope/src/emulation/runtime/bcl/system/array.rs](dotscope/src/emulation/runtime/bcl/system/array.rs)
- [dotscope/src/emulation/runtime/bcl/system/diagnostics.rs](dotscope/src/emulation/runtime/bcl/system/diagnostics.rs)
- [dotscope/src/emulation/runtime/bcl/system/string.rs](dotscope/src/emulation/runtime/bcl/system/string.rs)
- [dotscope/src/emulation/runtime/bcl/text/stringbuilder.rs](dotscope/src/emulation/runtime/bcl/text/stringbuilder.rs)
- [dotscope/src/emulation/runtime/native.rs](dotscope/src/emulation/runtime/native.rs)
- [dotscope/src/utils/crypto.rs](dotscope/src/utils/crypto.rs)

</details>



## Purpose and Scope

This page documents the Base Class Library (BCL) hook subsystem and native interoperability (P/Invoke) engine in `dotscope`. During CIL emulation, executing arbitrary Base Class Library methods directly is impractical or impossible due to missing runtime context, filesystem sandboxing, and unmanaged dependencies. The emulator provides over 600 stub implementations across namespaces such as `System`, `System.IO`, `System.Reflection`, `System.Security.Cryptography`, `System.Text`, and `System.Runtime.InteropServices`. These hooks intercept execution, simulate managed behavior or capture encrypted payloads, and interact with the [`AddressSpace`](../../dotscope/src/emulation/memory/mod.rs) and [`ManagedHeap`](../../dotscope/src/emulation/memory/mod.rs) to support complex deobfuscation scenarios like string decryption, resource extraction, and anti-tamper bypass.

Sources:
- `dotscope/src/emulation/runtime/bcl/mod.rs:1-86`
- `dotscope/src/emulation/runtime/native.rs:1-40`

---

## 1. BCL Hook Organization and Namespace Architecture

All BCL hooks are registered centrally via [`bcl::register`](../../dotscope/src/emulation/runtime/bcl/mod.rs:120-132), which delegates to individual submodule registration functions corresponding to .NET namespaces.

```mermaid
graph TD
    Root["bcl::register"] --> System["system::register"]
    Root --> Collections["collections::register"]
    Root --> IO["io::register"]
    Root --> Reflection["reflection::register"]
    Root --> Crypto["crypto::register"]
    Root --> Text["text::register"]
    Root --> Interop["interop::register"]
    Root --> AppDomain["appdomain::register"]
    Root --> Runtime["runtime::register"]
    Root --> Threading["threading::register"]

    System --> Array["System.Array / String / Math"]
    IO --> MemoryStream["System.IO.MemoryStream / BinaryReader"]
    Reflection --> Type["System.Reflection.Assembly / Type"]
    Interop --> Marshal["System.Runtime.InteropServices.Marshal"]
```

Sources:
- `dotscope/src/emulation/runtime/bcl/mod.rs:120-132`

---

## 2. Hook Execution, Priorities and Safety Limits

BCL hooks execute entirely within a single instruction boundary. Because the emulator's instruction budget is checked only between CIL instructions in the dispatch loop, hooks that allocate memory or loop based on emulated evaluation stack arguments are vulnerable to resource exhaustion.

The [`limits`](../../dotscope/src/emulation/runtime/bcl/limits.rs) module provides [`checked_len`](../../dotscope/src/emulation/runtime/bcl/limits.rs:113-129) to validate size parameters before allocation, transforming negative or oversized inputs into managed exceptions (`ArgumentOutOfRangeException` or `OutOfMemoryException`) rather than hard emulator failures.

```mermaid
sequenceDiagram
    participant CIL as "Interpreter Dispatch Loop"
    participant Hook as "BCL Hook (e.g. String.PadLeft)"
    participant Limits as "limits::checked_len"
    participant Thread as "EmulationThread"

    CIL->>Hook: Intercept method call
    Hook->>Limits: checked_len(count, MAX_HOOK_BUFFER, method, param)
    alt Invalid Length (< 0 or > MAX)
        Limits--->Hook: Err(PreHookResult::Throw)
        Hook--->CIL: Unwind / Raise Managed Exception
    else Valid Length
        Limits--->Hook: Ok(usize)
        Hook->>Thread: Allocate / Process buffer
        Thread--->CIL: PreHookResult::Bypass(Some(result))
    end
```

Sources:
- `dotscope/src/emulation/runtime/bcl/limits.rs:1-129`

---

## 3. Marshal and IntPtr Interop

Obfuscators heavily rely on `System.Runtime.InteropServices.Marshal` and pointer arithmetic (`IntPtr`, `UIntPtr`) to read PE headers, verify checksums, and locate encrypted method bodies (e.g., ConfuserEx anti-tamper).

The [`interop::marshal`](../../dotscope/src/emulation/runtime/bcl/interop/marshal.rs) module provides hooks for methods such as `Marshal.GetHINSTANCE`, `Marshal.Copy`, `Marshal.ReadByte`, and `IntPtr` operations.

```rust
// Example: resolve_address handles direct pointers, native ints, and boxed IntPtrs
fn resolve_address(arg: &EmValue, thread: &EmulationThread) -> Option<u64> { ... }
```

- **`Marshal.GetHINSTANCE`**: Returns the base address of the mapped PE image in the [`AddressSpace`](../../dotscope/src/emulation/memory/mod.rs).
- **`Marshal.Copy`**: Copies raw unmanaged memory bytes from the mapped PE header into a managed byte array.

Sources:
- `dotscope/src/emulation/runtime/bcl/interop/marshal.rs:1-120`

---

## 4. P/Invoke Native Function Registry and Windows API Stubs

The emulation engine supports Platform Invocation Services (P/Invoke) through the [`NativeFunctionRegistry`](../../dotscope/src/emulation/runtime/native.rs:134-142) in [`native.rs`](../../dotscope/src/emulation/runtime/native.rs). Obfuscators use native APIs like `VirtualProtect`, `IsDebuggerPresent`, and `GetProcAddress` for anti-debugging and dynamic decryption.

```mermaid
graph LR
    LoadLib["LoadLibraryA/W"] --> Reg["NativeFunctionRegistry::register_module"]
    Reg --> ModHandle["Module Handle (u64)"]
    ModHandle --> GetProc["GetProcAddress"]
    GetProc --> NativeFunc["NativeFunction (dll, name)"]
    NativeFunc --> HookMatch["HookManager Dispatch"]
```

### Default Windows API Stubs
- **`VirtualProtect`**: Intercepts page protection changes and returns `PAGE_EXECUTE_READ` (`0x20`) to satisfy ConfuserEx anti-tamper routines.
- **`IsDebuggerPresent`**: Always returns `0` (`FALSE`) to bypass debugger detection.
- **`GetCurrentProcess` / `GetCurrentThread`**: Returns standard pseudo-handles (`-1` and `-2`).

Sources:
- `dotscope/src/emulation/runtime/native.rs:1-183`

---

## 5. Key Subsystems and Specialized Hooks

### Static Array Initialization (`RuntimeHelpers.InitializeArray`)
The C# compiler emits `RuntimeHelpers.InitializeArray` to populate static arrays from embedded data fields. The hook reads the raw bytes from the PE file's `FieldRva` table via [`EmulationThread::assembly`](../../dotscope/src/emulation/thread.rs).

Sources:
- `dotscope/src/emulation/runtime/bcl/runtime.rs:34-60`

### Dynamic Assembly Loading (`Assembly.Load`)
Packer routines decrypt embedded assemblies and invoke `Assembly.Load(byte[])`. The [`appdomain`](../../dotscope/src/emulation/runtime/bcl/appdomain.rs) hook captures the byte array via the emulation capture subsystem, enabling automated unpacking and analysis.

Sources:
- `dotscope/src/emulation/runtime/bcl/appdomain.rs:1-53`

### Reflection and Type Resolution (`System.Type`)
Reflection hooks in [`reflection::types`](../../dotscope/src/emulation/runtime/bcl/reflection/types.rs) and helpers in [`reflection::helpers`](../../dotscope/src/emulation/runtime/bcl/reflection/helpers.rs) map metadata tokens (`TypeRef`, `TypeDef`, `MethodDef`) to symbolic heap allocations, ensuring that `Type.GetTypeFromHandle` and `Activator.CreateInstance` operate on valid assembly structures.

Sources:
- `dotscope/src/emulation/runtime/bcl/reflection/types.rs:1-21`
- `dotscope/src/emulation/runtime/bcl/reflection/helpers.rs:1-82`

---

# Page: Exceptions and Engine Control

# Exceptions and Engine Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/emulation/engine/controller.rs](dotscope/src/emulation/engine/controller.rs)
- [dotscope/src/emulation/engine/error.rs](dotscope/src/emulation/engine/error.rs)
- [dotscope/src/emulation/engine/exceptions.rs](dotscope/src/emulation/engine/exceptions.rs)
- [dotscope/src/emulation/engine/exhandler.rs](dotscope/src/emulation/engine/exhandler.rs)
- [dotscope/src/emulation/exception/mod.rs](dotscope/src/emulation/exception/mod.rs)
- [dotscope/src/emulation/exception/state.rs](dotscope/src/emulation/exception/state.rs)
- [dotscope/src/emulation/runtime/bcl/system/exception.rs](dotscope/src/emulation/runtime/bcl/system/exception.rs)

</details>



## Purpose and Scope
This page details the implementation of the Common Language Runtime (CLR) exception model, structured exception handling (SEH) clauses, exception handler search and call stack unwinding, the core emulation controller, error types, execution limits, and Base Class Library (BCL) exception hooks within `dotscope`'s CIL emulation subsystem.

Sources: `dotscope/src/emulation/engine/controller.rs:1-32`, `dotscope/src/emulation/exception/mod.rs:1-47`

---

## 1. The Emulation Controller and Step Execution Model

The `EmulationController` manages the high-level coordination of CIL method emulation [dotscope/src/emulation/engine/controller.rs:3-21]. It operates between the process-level configuration and the low-level execution loop, maintaining references to the shared thread context, call resolution pipelines, cctor trackers, and generic registrations [dotscope/src/emulation/engine/controller.rs:116-142].

The execution loop relies on step-based instruction fetching, dispatching through the `Interpreter`, and evaluating the resulting `StepResult` via control directives (`LoopAction`) [dotscope/src/emulation/engine/controller.rs:19-28, dotscope/src/emulation/engine/controller.rs:74-85].

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    subCodeSpace --> A["EmulationController::context"]
    subCodeSpace --> B["Interpreter"]
    subCodeSpace --> C["CallResolver"]
    subCodeSpace --> D["exhandler::route_clr_exception"]

    A --> B
    B -->|"StepResult"| C
    C -->|"Exception Thrown"| D
    D -->|"Handler Found"| B
    D -->|"Unhandled"| E["EmulationOutcome::Exception"]

    style subCodeSpace fill:none,stroke:none
```
*Figure 1: Emulation Controller and Execution Loop Component Mapping.*

Sources: `dotscope/src/emulation/engine/controller.rs:1-187`

---

## 2. CLR Exception Model and Synthetic Hierarchy

Because emulated .NET assemblies may throw exceptions whose BCL types are not present in the local metadata, `dotscope` implements a synthetic exception type hierarchy [dotscope/src/emulation/engine/exceptions.rs:1-11]. These synthetic tokens use table ID `0x7F` (which does not exist in ECMA-335) with the second byte set to `0x01` (`0x7F01_00xx`) to distinguish them from regular metadata and heap tokens [dotscope/src/emulation/engine/error.rs:10-18].

The parent-child type relationships mirror the standard BCL exception hierarchy to ensure `catch` clauses correctly evaluate type compatibility per ECMA-335 rules [dotscope/src/emulation/engine/exceptions.rs:7-39]:

```mermaid
graph TD
    subHierarchy["Synthetic Exception Hierarchy"]
    subHierarchy --> BASE["BASE_EXCEPTION (0x7F01_0000)"]
    BASE --> SYS["SYSTEM_EXCEPTION (0x7F01_0014)"]
    SYS --> ARITH["ARITHMETIC (0x7F01_0011)"]
    SYS --> IO["IO_EXCEPTION (0x7F01_0012)"]
    SYS --> INV["INVALID_OPERATION (0x7F01_0008)"]
    ARITH --> DIV["DIVIDE_BY_ZERO (0x7F01_0003)"]
    ARITH --> OVER["OVERFLOW (0x7F01_0004)"]
    IO --> FILE["FILE_NOT_FOUND (0x7F01_000E)"]

    style subHierarchy fill:none,stroke:none
```
*Figure 2: Synthetic Exception Token Hierarchy (`dotscope/src/emulation/engine/exceptions.rs`).*

Sources: `dotscope/src/emulation/engine/error.rs:1-118`, `dotscope/src/emulation/engine/exceptions.rs:1-159`

---

## 3. Exception Handler Search and Unwinding

When an exception is raised during emulation, `dotscope` executes the two-pass exception routing model defined in ECMA-335 §III.3.47 and §12.4.2 [dotscope/src/emulation/engine/exhandler.rs:1-6]. 

`route_clr_exception` coordinates the search across the current method's exception handling table and, if no local handler matches, unwinds the call stack frame by frame [dotscope/src/emulation/engine/exhandler.rs:152-170].

```mermaid
graph TD
    subHandlerSearch["Exception Unwinding & Handler Search"]
    subHandlerSearch --> Thrown["Exception Thrown"]
    Thrown --> CheckLocal["exhandler::route_clr_exception"]
    CheckLocal --> ScanClauses["exhandler::find_exception_handler"]
    ScanClauses -->|"Match Found"| ApplyMatch["exhandler::apply_handler_match"]
    ScanClauses -->|"No Match"| QueueFinally["Queue finally/fault blocks"]
    QueueFinally --> PopFrame["Pop Call Frame"]
    PopFrame --> CheckTie["Wrap in TargetInvocationException if needed"]
    CheckTie --> CheckLocal

    style subHandlerSearch fill:none,stroke:none
```
*Figure 3: Exception Routing and Stack Unwinding Flow.*

Sources: `dotscope/src/emulation/engine/exhandler.rs:1-170`

---

## 4. Per-Thread Exception State

Each emulated thread maintains its own exception state (`ThreadExceptionState`) tracking the currently active exception, filter evaluation flags, and pending cleanup blocks (`PendingFinally`) [dotscope/src/emulation/exception/state.rs:1-177].

| Structure | Role / Field Summary |
|---|---|
| [`ExceptionInfo`](/) | Holds `exception_ref` (`HeapRef`), `type_token` (`Token`), `throw_location` (`InstructionLocation`), and `stack_trace` (`Vec<InstructionLocation>`) [dotscope/src/emulation/exception/state.rs:60-82]. |
| [`PendingFinally`](/) | Tracks `method` (`Token`), `handler_offset` (`u32`), and `leave_target` (`Option<u32>`) for deferred cleanup execution [dotscope/src/emulation/exception/state.rs:150-162]. |
| [`ThreadExceptionState`](/) | Manages active exceptions, cleanup queues, and backstops such as `MAX_PENDING_FINALLY` (`4096`) to prevent unbounded growth [dotscope/src/emulation/exception/state.rs:39-45, dotscope/src/emulation/exception/state.rs:164-177]. |

Sources: `dotscope/src/emulation/exception/mod.rs:1-53`, `dotscope/src/emulation/exception/state.rs:1-177`

---

## 5. Emulation Errors and Execution Limits

Emulation failures are classified into explicit categories via `EmulationError` [dotscope/src/emulation/engine/error.rs:120-127]. While hard errors abort execution, certain runtime conditions (such as running out of heap budget or triggering access violations) are mapped to catchable CLR exceptions (`OutOfMemoryException`, `AccessViolationException`) so that obfuscated samples probing emulator constraints can handle them natively [dotscope/src/emulation/engine/error.rs:105-117].

Sources: `dotscope/src/emulation/engine/error.rs:1-127`

---

## 6. Base Class Library (BCL) Exception Hooks

The runtime environment registers extensive hooks for exception types under `System` and `System.IO` namespaces [dotscope/src/emulation/runtime/bcl/system/exception.rs:51-81].

- **Constructors (`.ctor`)**: Handled by argument count to store messages and inner exceptions into synthetic heap fields [dotscope/src/emulation/runtime/bcl/system/exception.rs:92-96, dotscope/src/emulation/runtime/bcl/system/exception.rs:165-170].
- **Property Getters**: Provide `get_Message`, `get_InnerException`, `get_StackTrace`, `get_Source`, and `get_HResult` with appropriate defaults like `COR_E_EXCEPTION` (`-2_146_233_088`) [dotscope/src/emulation/runtime/bcl/system/exception.rs:47-49, dotscope/src/emulation/runtime/bcl/system/exception.rs:98-129].
- **Methods**: Implements `ToString` formatting and `GetBaseException` inner exception unwinding [dotscope/src/emulation/runtime/bcl/system/exception.rs:150-159].

Sources: `dotscope/src/emulation/runtime/bcl/system/exception.rs:1-170`

---

# Page: Deobfuscation Framework

# Deobfuscation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/netreactor/necrobit.md](docs/research/netreactor/necrobit.md)
- [docs/research/netreactor/virtualization.md](docs/research/netreactor/virtualization.md)
- [dotscope/src/deobfuscation/cleanup.rs](dotscope/src/deobfuscation/cleanup.rs)
- [dotscope/src/deobfuscation/mod.rs](dotscope/src/deobfuscation/mod.rs)
- [dotscope/src/deobfuscation/techniques/detection.rs](dotscope/src/deobfuscation/techniques/detection.rs)
- [dotscope/src/deobfuscation/techniques/mod.rs](dotscope/src/deobfuscation/techniques/mod.rs)
- [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs](dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs)

</details>



## Purpose and Scope

The deobfuscation framework in `dotscope` is a modular, SSA-driven subsystem designed to analyze, neutralize, and reverse protection mechanisms in .NET/ECMA-335 PE assemblies. Built around a technique-oriented architecture, the framework treats each protection type—ranging from string encryption and control flow flattening to native virtualization and anti-tamper checks—as a discrete, self-contained [`Technique`](dotscope/src/deobfuscation/techniques/mod.rs:134-136)() module. 

The pipeline coordinates multi-phase execution: initial pattern detection, raw byte transforms (such as unpacking and header repair), Static Single Assignment (SSA) construction, symbolic evaluation, optimization pass scheduling, neutralization of protection infrastructure, bytecode regeneration, and metadata cleanup.

This is a parent page providing a high-level architectural overview. For detailed technical specifications, configuration parameters, pass implementations, per-family handlers, and research documentation, refer to the child pages:
- [Pipeline, Configuration and Detection](#6.1)
- [Deobfuscation Passes](#6.2)
- [Obfuscator-Specific Techniques](#6.3)
- [Symbol Renaming (smart-rename)](#6.4)
- [Obfuscator Research Notes](#6.5)

---

## Architectural Overview

The deobfuscation process is orchestrated by [`DeobfuscationEngine`](dotscope/src/deobfuscation/engine.rs) [dotscope/src/deobfuscation/mod.rs:66-71](), which sequences assemblies through detection registries, byte-level decryption transformers, and fixpoint pass schedulers.

```mermaid
graph TD
    Input[""CilObject Input Assembly""] --> Engine[""DeobfuscationEngine""]
    Engine --> Det[""TechniqueRegistry / Detections""]
    Det --> Trans[""ByteTransform / Method Decryption""]
    Trans --> SSA[""SSA Construction & AnalysisContext""]
    SSA --> Passes[""PassScheduler & SsaPass Passes""]
    Passes --> Neut[""NeutralizationPass Infrastructure Removal""]
    Neut --> Gen[""SsaCodeGenerator Code Generation""]
    Gen --> Clean[""execute_cleanup / CleanupRequest""]
    Clean --> Output[""DeobfuscationResult Output""]

    subgraph "Code Entity Space"
        Engine
        Det
        Trans
        SSA
        Passes
        Neut
        Gen
        Clean
    end
```
*Figure 1: High-level data and control flow through the `dotscope` deobfuscation pipeline.*

Sources: `dotscope/src/deobfuscation/mod.rs:9-60`, `dotscope/src/deobfuscation/techniques/mod.rs:134-136`

---

## 6.1 Pipeline, Configuration and Detection

The entry point for all deobfuscation tasks is the engine pipeline managed via [`DeobfuscationEngine`](dotscope/src/deobfuscation/engine.rs). Detection results are captured through the [`Detection`](dotscope/src/deobfuscation/techniques/detection.rs:32-41)() and [`Detections`](dotscope/src/deobfuscation/techniques/detection.rs:138-151)() structs, aggregating cryptographic artifacts, structural properties, and evidence items. 

The framework utilizes configuration presets and the [`Technique`](dotscope/src/deobfuscation/techniques/mod.rs:134-136)() trait to query capabilities such as [`TechniqueCapability::ByteTransform`](dotscope/src/deobfuscation/techniques/mod.rs:125-125)() or [`TechniqueCapability::SsaPass`](dotscope/src/deobfuscation/techniques/mod.rs:126-126)().

For detailed information on configuration schemas, detection weights, template pools, and pass invocation rules, see [Pipeline, Configuration and Detection](#6.1).

Sources: `dotscope/src/deobfuscation/techniques/detection.rs:32-151`, `dotscope/src/deobfuscation/techniques/mod.rs:123-136`

---

## 6.2 Deobfuscation Passes

Once SSA form is established, transformations are driven by fixpoint schedulers implementing the [`SsaPass`](dotscope/src/deobfuscation/techniques/mod.rs:77-77)() trait. These passes handle complex structural recovery tasks, including:
- **Control Flow Unflattening**: Reconstructing natural control flow from large dispatch tables (`CffReconstructionPass`) [dotscope/src/deobfuscation/passes.rs:121-124]().
- **Decryption**: Resolving constant strings, arrays, and fields via the [`DecryptorContext`](dotscope/src/deobfuscation/decryptors.rs:35-50)() and emulation hooks (`DecryptionPass`) [dotscope/src/deobfuscation/passes.rs:121-124]().
- **Proxy Devirtualization**: Inlining and removing wrapper delegates (`DelegateProxyResolutionPass`) [dotscope/src/deobfuscation/passes.rs:121-124]().
- **Opaque Predicate Elimination**: Resolving branch conditions that evaluate statically (`OpaqueFieldPredicatePass`) [dotscope/src/deobfuscation/passes.rs:121-124]().
- **Native Stub Neutralization**: Converting or handling native hooks (`NativeMethodConversionPass`) [dotscope/src/deobfuscation/passes.rs:121-124]().

For detailed mechanics of state folding, expression spilling, and decryptor contexts, see [Deobfuscation Passes](#6.2).

Sources: `dotscope/src/deobfuscation/passes.rs:120-125`

---

## 6.3 Obfuscator-Specific Techniques

Protection implementations vary widely across commercial and open-source packers. The framework isolates protection-specific logic into family handlers that register distinct patterns and handlers:
- **ConfuserEx**: Constant decryption, anti-tamper payloads, marker attributes, and state machine handlers.
- **.NET Reactor**: NecroBit method body encryption (Variant A/B) [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:66-91](), resource extraction, and code virtualization analysis [docs/research/netreactor/virtualization.md:1-170]().
- **BitMono**: Calli resolution and PE header repairs.
- **JIEJIE.NET & Obfuscar**: Custom naming, renaming dictionaries, and reference proxies.

For detailed analysis of per-family handlers, structural signatures, and custom bytecode patterns, see [Obfuscator-Specific Techniques](#6.3).

Sources: `dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:1-91`, `docs/research/netreactor/virtualization.md:1-170`

---

## 6.4 Symbol Renaming (smart-rename)

Obfuscated assemblies frequently replace meaningful identifiers with non-printable unicode characters, homoglyphs, or empty strings. The smart-rename subsystem identifies obfuscated patterns using heuristic entropy metrics and structural metadata analysis. 

The renaming pipeline executes across multiple phases:
1. **Obfuscated Name Detection**: Scoring symbols based on character sets and length.
2. **Rename Phase & Cascade Propagation**: Propagating structural renames across member references, interface implementations, and overrides.
3. **Validation & LLM Integration**: Ensuring generated identifiers conform to ECMA-335 naming constraints and optional prompt-based restoration workflows.

For architectural breakdowns of symbol graphs and propagation rules, see [Symbol Renaming (smart-rename)](#6.4).

Sources: `dotscope/src/deobfuscation/renamer.rs:1-50`

---

## 6.5 Obfuscator Research Notes

The framework maintains an extensive research repository under `docs/research/` documenting reverse-engineering sessions against protected binaries. These documents record binary-level changes, stub formats, control-flow dispatch structures, and cryptographic key derivation routines.

```mermaid
graph TD
    ResearchDocs[""docs/research/ Directory""] --> NetReactor[""netreactor/necrobit.md & virtualization.md""]
    ResearchDocs --> Confuser[""confuserex/ Analysis Notes""]
    ResearchDocs --> BitMono[""bitmono/ Implementation Notes""]
    NetReactor --> CodeMap[""Code Entity Mapping: NetReactorNecroBit""]
    Confuser --> CodeMap2[""Code Entity Mapping: ConfuserEx Constants""]

    subgraph "Code Entity Space"
        CodeMap[""NetReactorNecroBit""]
        CodeMap2[""ConfuserEx Passes""]
    end
```
*Figure 2: Mapping research documentation assets to concrete deobfuscator implementations.*

Sources: `docs/research/netreactor/necrobit.md:1-50`, `docs/research/netreactor/virtualization.md:1-50`

For full documentation guides and historical reverse-engineering notes, see [Obfuscator Research Notes](#6.5).

Sources: `docs/research/netreactor/necrobit.md:1-188`, `docs/research/netreactor/virtualization.md:1-170`

---

# Page: Pipeline, Configuration and Detection

# Pipeline, Configuration and Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/changes/assembly.rs](dotscope/src/cilassembly/changes/assembly.rs)
- [dotscope/src/cilassembly/cleanup/mod.rs](dotscope/src/cilassembly/cleanup/mod.rs)
- [dotscope/src/cilassembly/cleanup/request.rs](dotscope/src/cilassembly/cleanup/request.rs)
- [dotscope/src/cilassembly/cleanup/stats.rs](dotscope/src/cilassembly/cleanup/stats.rs)
- [dotscope/src/compiler/context.rs](dotscope/src/compiler/context.rs)
- [dotscope/src/deobfuscation/config.rs](dotscope/src/deobfuscation/config.rs)
- [dotscope/src/deobfuscation/engine/codegen.rs](dotscope/src/deobfuscation/engine/codegen.rs)
- [dotscope/src/deobfuscation/engine/pipeline.rs](dotscope/src/deobfuscation/engine/pipeline.rs)
- [dotscope/src/deobfuscation/passes/native.rs](dotscope/src/deobfuscation/passes/native.rs)
- [dotscope/src/deobfuscation/passes/unflattening/mod.rs](dotscope/src/deobfuscation/passes/unflattening/mod.rs)
- [dotscope/src/deobfuscation/renamer/mod.rs](dotscope/src/deobfuscation/renamer/mod.rs)
- [dotscope/src/deobfuscation/renamer/prompt.rs](dotscope/src/deobfuscation/renamer/prompt.rs)
- [dotscope/src/deobfuscation/techniques/generic/flattening.rs](dotscope/src/deobfuscation/techniques/generic/flattening.rs)
- [dotscope/src/deobfuscation/template.rs](dotscope/src/deobfuscation/template.rs)
- [dotscope/src/deobfuscation/utils.rs](dotscope/src/deobfuscation/utils.rs)

</details>



## Purpose and Scope
This page details the deobfuscation engine's architectural backbone: how pipeline runs are orchestrated across IL and SSA phases, how configuration limits and pass toggles are structured, how the `Technique` trait and `Detection` aggregation systems operate, and the supporting utilities used for assembly cleanup and transformations [dotscope/src/deobfuscation/engine/pipeline.rs:1-63]().

---

## 1. Engine Pipeline Orchestration

The deobfuscation engine executes in a series of tightly managed phases orchestrated by the `PipelineRun` struct [dotscope/src/deobfuscation/engine/pipeline.rs:33-63](). The pipeline transitions an input assembly (`CilObject`) through IL-level detection, byte-level transformations, SSA lifting, interprocedural analysis, fixpoint optimization loops, code generation, and final cleanup [dotscope/src/deobfuscation/engine/pipeline.rs:57-126]().

### Pipeline Execution Flow
The main entry point is `DeobfuscationEngine::execute()` which instantiates a `PipelineRun` and invokes two primary structural phases [dotscope/src/deobfuscation/engine/pipeline.rs:39-63]():

1. **Detection and Byte Transforms** (`detect_and_transform`): Scans the raw IL via `run_il_detection()`, executes byte-level patches for recognized protection patterns (`run_byte_transforms`), and performs post-transform re-detection to uncover nested protections [dotscope/src/deobfuscation/engine/pipeline.rs:65-83]().
2. **SSA Pipeline and Fixpoint Optimization** (`run_ssa_pipeline`): Lifts methods into SSA form, schedules compiler and deobfuscation passes over a work-queue loop until a fixpoint is reached, and checks for re-triggerable byte transforms [dotscope/src/deobfuscation/engine/pipeline.rs:98-136]().

```mermaid
graph TD
    subcode["Natural Language / Pipeline Engine Space"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    Input[""CilObject (Raw Assembly)""] --> Run[""PipelineRun::execute()""]
    Run --> DetTrans[""detect_and_transform()""]
    
    subgraph ILPhase ["IL & Byte Transform Phase"]
        DetTrans --> ILDet[""run_il_detection()""]
        ILDet --> ByteTrans[""run_byte_transforms()""]
        ByteTrans --> PostDet[""run_post_transform_detection()""]
        PostDet --> RecDet[""record_detections()""]
    end

    RecTrans[""Recycled Assembly""] -.-> SSAPipe
    ILPhase --> SSAPipe[""run_ssa_pipeline()""]

    subgraph SSAPhase ["SSA Fixpoint & Codegen Phase"]
        SSAPipe --> BuildCtx[""build_ssa_context()""]
        BuildCtx --> Fixpoint[""run_ssa_fixpoint()""]
        Fixpoint --> CheckTransform{""needs_byte_transform?""}
        CheckTransform -- Yes --> RecTrans
        CheckTransform -- No --> Finalize[""finalize()""]
    end

    Finalize --> Codegen[""DeobfuscationEngine::generate_code()""]
    Codegen --> Output[""CilObject (Deobfuscated Assembly)""]

    style Input fill:#f9f,stroke:#333,stroke-width:2px
    style Output fill:#f9f,stroke:#333,stroke-width:2px
```

### Code Generation Integration
Once SSA optimizations and deobfuscation passes settle, `DeobfuscationEngine::generate_code` consumes the canonicalized SSA functions from the `AnalysisContext`, compiles them back into CIL bytecode via `SsaCodeGenerator`, updates the `MethodDef` table RVAs, and collects protected tokens that must survive subsequent cleanup passes [dotscope/src/deobfuscation/engine/codegen.rs:41-160]().

Sources:
- `dotscope/src/deobfuscation/engine/pipeline.rs`
- `dotscope/src/deobfuscation/engine/codegen.rs`

---

## 2. Configuration Subsystem

The deobfuscation engine is governed by structured configuration parameters defined in `dotscope/src/deobfuscation/config.rs` [dotscope/src/deobfuscation/config.rs:1-137]().

### Configuration Categories
- **`IterationConfig`**: Bounds fixpoint loops, including maximum SSA iterations (`max_ssa_iterations`), stable iteration counts (`stable_iterations`), phase iteration limits (`max_phase_iterations`), detection rounds, and outer work-queue loops (`max_outer_iterations`) [dotscope/src/deobfuscation/config.rs:13-32]().
- **`PassConfig`**: Toggles individual optimization and deobfuscation passes (such as `string_decryption`, `constant_propagation`, `dead_code_elimination`, `opaque_predicate_removal`, `copy_propagation`, `memory_optimization`, and `control_flow_simplification`) alongside their respective fixpoint iteration caps [dotscope/src/deobfuscation/config.rs:47-114]().
- **`EmulationConfig`**: Controls interpreter constraints including per-method instruction limits (`max_instructions`), timeouts (`timeout`), warmup budgets (`warmup_timeout`), and global run ceilings (`max_emulations`) [dotscope/src/deobfuscation/config.rs:117-137]().

Sources:
- `dotscope/src/deobfuscation/config.rs`

---

## 3. The Technique Trait and Detection Aggregation

Techniques represent discrete deobfuscation algorithms or obfuscation family recognizers. They implement the `Technique` trait, which defines identification, metadata categorization, dependency ordering, detection routines (`detect` and `detect_ssa`), and pass generation [dotscope/src/deobfuscation/techniques/generic/flattening.rs:53-161]().

### Detection & Structural Findings
When a technique runs its detection phase, it returns a `Detection` struct containing an `Evidence` vector and an optional payload (`Box<dyn Any + Send + Sync>`) [dotscope/src/deobfuscation/techniques/generic/flattening.rs:136-141](). For instance, `GenericFlattening` analyzes control flow flattening (CFF) dispatchers using `CffDetector` and stores its findings in a `FlatteningFindings` struct [dotscope/src/deobfuscation/techniques/generic/flattening.rs:46-142]().

```mermaid
graph TD
    subcode["Technique & Detection Ecosystem"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;

    Tech[""dyn Technique (Trait)""] --> GenFlat[""GenericFlattening""]
    GenFlat --> DetectSSA[""detect_ssa(ctx, assembly)""]
    
    subgraph DetectionProcess ["Detection & Findings"]
        DetectSSA --> Detector[""CffDetector::with_config()""]
        Detector --> Disp[""Vec<Dispatcher>""]
        Disp --> Findings[""FlatteningFindings { dispatchers }"""]
        Findings --> DetObj[""Detection::new_detected(evidence, findings)""]
    end

    DetObj --> DetectionsAgg[""Detections (Aggregation Container)""]
    AnalysisCtx[""AnalysisContext""] --> DetectionsAgg
    DetectionsAgg --> CreatePass[""create_pass(ctx, detection, assembly)""]
    CreatePass --> Pass[""CffReconstructionPass""]

    style Tech fill:#f9f,stroke:#333,stroke-width:2px
    style Pass fill:#f9f,stroke:#333,stroke-width:2px
```

Sources:
- `dotscope/src/deobfuscation/techniques/generic/flattening.rs`

---

## 4. Cleanup, Utilities and Supporting Infrastructure

Deobfuscation frequently leaves behind orphaned metadata entries, unused helper types, string heaps, and decryption artifacts. dotscope includes a robust cleanup and utility subsystem to prune these artifacts safely [dotscope/src/cilassembly/cleanup/mod.rs:1-115]().

### Assembly Cleanup
The cleanup engine uses a **cascade-from-deleted** model managed by `CleanupRequest` and executed via `execute_cleanup()` [dotscope/src/cilassembly/cleanup/mod.rs:11-33, 111-112](). 
- **`CleanupRequest`**: Specifies explicit tokens to remove (such as `TypeDef`, `MethodDef`, `Field`, `AssemblyRef`, `ModuleRef`, `ManifestResource`) and tracks rewrite-orphaned tokens and excluded PE sections [dotscope/src/cilassembly/cleanup/request.rs:46-154]().
- **`CleanupStats`**: Tracks removal counts per metadata table, string/blob/GUID heap compaction metrics, and excluded section counts [dotscope/src/cilassembly/cleanup/stats.rs:10-76]().

### Shared Utilities
- **`retain_removable`**: Shrinks candidate removal sets in SSA functions to prevent removing definitions that still have active readers, avoiding SSA verification errors [dotscope/src/deobfuscation/utils.rs:131-169]().
- **`build_def_map`**: Builds an efficient `HashMap` mapping `SsaVarId` variables to their defining `SsaOp` operations across basic blocks [dotscope/src/deobfuscation/utils.rs:81-105]().

Sources:
- `dotscope/src/cilassembly/cleanup/mod.rs`
- `dotscope/src/cilassembly/cleanup/request.rs`
- `dotscope/src/cilassembly/cleanup/stats.rs`
- `dotscope/src/deobfuscation/utils.rs`

---

# Page: Deobfuscation Passes

# Deobfuscation Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/deobfuscation/config.rs](dotscope/src/deobfuscation/config.rs)
- [dotscope/src/deobfuscation/decryptors.rs](dotscope/src/deobfuscation/decryptors.rs)
- [dotscope/src/deobfuscation/passes/delegates.rs](dotscope/src/deobfuscation/passes/delegates.rs)
- [dotscope/src/deobfuscation/passes/opaquefields.rs](dotscope/src/deobfuscation/passes/opaquefields.rs)
- [dotscope/src/deobfuscation/passes/unflattening/dispatcher.rs](dotscope/src/deobfuscation/passes/unflattening/dispatcher.rs)
- [dotscope/src/deobfuscation/passes/unflattening/mod.rs](dotscope/src/deobfuscation/passes/unflattening/mod.rs)
- [dotscope/src/deobfuscation/passes/unflattening/resolve.rs](dotscope/src/deobfuscation/passes/unflattening/resolve.rs)
- [dotscope/src/deobfuscation/techniques/generic/flattening.rs](dotscope/src/deobfuscation/techniques/generic/flattening.rs)
- [dotscope/src/emulation/memory/addressspace.rs](dotscope/src/emulation/memory/addressspace.rs)
- [dotscope/src/emulation/memory/heap/streams.rs](dotscope/src/emulation/memory/heap/streams.rs)
- [dotscope/src/emulation/thread/state.rs](dotscope/src/emulation/thread/state.rs)

</details>



## Purpose and Scope

This page covers section 6.2 of the `dotscope` wiki: the core deobfuscation passes implemented in the `dotscope` workspace. These passes operate over the Static Single Assignment (SSA) intermediate representation [dotscope/src/deobfuscation/passes/unflattening/mod.rs:1]() or coordinate with the CIL emulation engine [dotscope/src/deobfuscation/decryptors.rs:1]() to reverse complex structural and cryptographic protections introduced by commercial obfuscators (such as ConfuserEx, .NET Reactor, and others).

The scope encompasses:
- Control flow unflattening (dispatch tables, state folding, value spilling) [dotscope/src/deobfuscation/passes/unflattening/mod.rs:1]()
- Decryption passes and the shared decryptor tracking context (`DecryptorContext`) [dotscope/src/deobfuscation/decryptors.rs:1]()
- Opaque field resolution and predicate elimination (`OpaqueFieldPredicatePass`) [dotscope/src/deobfuscation/passes/opaquefields.rs:1]()
- Delegate proxy resolution (`DelegateProxyResolutionPass`) [dotscope/src/deobfuscation/passes/delegates.rs:1]()
- Native stub neutralization and interface wiring.

---

## 1. Control Flow Unflattening

Control Flow Flattening (CFF) replaces structured method control flow (loops, if/else chains, structured switches) with a single master loop containing a central switch dispatcher and an encoded state variable [dotscope/src/deobfuscation/passes/unflattening/mod.rs:1](). `dotscope` recovers the original control flow via a structural and per-edge SSA resolution pipeline [dotscope/src/deobfuscation/passes/unflattening/resolve.rs:1]().

### Algorithm Architecture and Data Flow

```text
Title: "CFF Unflattening Pipeline Data Flow"
+-----------------------------------------------------------------+
| SsaFunction (Flattened)                                         |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| CffDetector::detect_all_dispatchers                             |
| (Structural analysis: dominance, back-edges, state variable)    |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| unflatten() / unflatten_with_dispatchers()                      |
| (Parallel Edge Resolution per Dispatcher)                       |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| spill::promote_cross_block_values()                             |
| (Promotes values crossing rewired edges to local variables)     |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| resolve::apply_rewires() & clear_unreachable()                  |
| (Mutates CFG terminators, prunes dead dispatcher machinery)     |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| SsaFunction (Unflattened)                                       |
+-----------------------------------------------------------------+
```

Sources: `[dotscope/src/deobfuscation/passes/unflattening/mod.rs:73-166]`, `[dotscope/src/deobfuscation/passes/unflattening/resolve.rs:1-44]`

### Key Submodules and Types

- **`CffDetector`** (`dotscope/src/deobfuscation/passes/unflattening/detection.rs`): Identifies CFF blocks by analyzing graph dominance, predecessor counts, and loop back-edge ratios.
- **`Dispatcher`** (`dotscope/src/deobfuscation/passes/unflattening/dispatcher.rs`): Encapsulates a detected dispatcher's block index, switch variable (`SsaVarId`), case targets, default block, state transform, and detection confidence [dotscope/src/deobfuscation/passes/unflattening/dispatcher.rs:24-43]().
- **`resolve`** (`dotscope/src/deobfuscation/passes/unflattening/resolve.rs`): Traces the state travelling along each edge leading into the dispatcher out of the SSA phi graph, matching states to switch table targets or overflow chains without path enumeration [dotscope/src/deobfuscation/passes/unflattening/resolve.rs:1-24]().
- **`spill`** (`dotscope/src/deobfuscation/passes/unflattening/spill.rs`): Manages the promotion of cross-block values to local variables (`promote_cross_block_values`) before CFG restructuring ensures soundness when phi nodes are bypassed [dotscope/src/deobfuscation/passes/unflattening/mod.rs:156-159]().

Sources: `[dotscope/src/deobfuscation/passes/unflattening/mod.rs:38-43]`, `[dotscope/src/deobfuscation/passes/unflattening/dispatcher.rs:24-43]`, `[dotscope/src/deobfuscation/passes/unflattening/resolve.rs:1-102]`

---

## 2. Decryption Pass and Decryptor Context

Obfuscators frequently encrypt strings, constants, and method bodies, routing requests through custom decryption routines. `dotscope` unifies decryptor management via the `DecryptorContext` struct [dotscope/src/deobfuscation/decryptors.rs:64-81]().

### DecryptorContext Bridge

The `DecryptorContext` acts as an integration bridge between obfuscator-specific detection passes and generic SSA transformation passes [dotscope/src/deobfuscation/decryptors.rs:1-5]().

```text
Title: "DecryptorContext Integration Architecture"
+-----------------------------------------------------------------+
| Obfuscator-Specific Detection                                   |
| ctx.decryptors.register(token, info)                            |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| Generic SSA Passes & Emulation                                  |
| ├─> ctx.decryptors.is_decryptor(target)                         |
| ├─> ctx.decryptors.with_cached(target, args, |v| ...)          |
| └─> ctx.decryptors.cache_value(target, args, value)             |
+-----------------------------------------------------------------+
                                 │
                                 ▼
+-----------------------------------------------------------------+
| Obfuscator-Specific Cleanup                                     |
| for token in ctx.decryptors.removable_decryptors() { ... }      |
+-----------------------------------------------------------------+
```

Sources: `[dotscope/src/deobfuscation/decryptors.rs:1-54]`

### Key Fields and Types in `DecryptorContext`

| Field / Type | Role / Description |
| :--- | :--- |
| `registered` (`DashSet<Token>`) | Set of known decryptor method tokens registered during detection [dotscope/src/deobfuscation/decryptors.rs:83](). |
| `decrypted` (`DashMap<Token, boxcar::Vec<DecryptedCall>>`) | Successful decryption records indexed by decryptor token [dotscope/src/deobfuscation/decryptors.rs:86](). |
| `cache` (`DashMap<CacheKey, ConstValue>`) | Caches `(decryptor_token, args_repr)` to `ConstValue` mappings to avoid redundant re-emulation [dotscope/src/deobfuscation/decryptors.rs:91-93](). |
| `failed` (`DashMap<Token, boxcar::Vec<FailedCall>>`) | Tracks failed emulation or non-constant arguments with granular failure reasons [dotscope/src/deobfuscation/decryptors.rs:89,141-154](). |
| `emulations_performed` (`AtomicUsize`) | Global instruction and call budget meter binding total emulation work per run [dotscope/src/deobfuscation/decryptors.rs:114](). |

Sources: `[dotscope/src/deobfuscation/decryptors.rs:80-115]`

---

## 3. Opaque Field Resolution

Opaque field predicates rely on static field chains (`ldsfld` -> `ldfld`) whose runtime values are deterministic after module initialization (`.cctor`) [dotscope/src/deobfuscation/passes/opaquefields.rs:1-25](). The `OpaqueFieldPredicatePass` neutralizes these checks.

### Emulation and Resolution Strategy

1. **Targeted Warmup**: Rather than executing all type initializers, the pass queries `find_targeted_cctors` to identify types owning fields referenced in detected opaque predicates [dotscope/src/deobfuscation/passes/opaquefields.rs:26-36,137-147]().
2. **Variant A (Branch Predicates)**: Replaces conditional branches governed by resolvable instance fields with unconditional `Jump` targets [dotscope/src/deobfuscation/passes/opaquefields.rs:11-13]().
3. **Variant B (Constant Injection)**: Replaces `LoadField` instructions with `Const(value)` constants [dotscope/src/deobfuscation/passes/opaquefields.rs:15-24](). This allows downstream constant folding passes to evaluate arithmetic expressions feeding string or number decryptors.

Sources: `[dotscope/src/deobfuscation/passes/opaquefields.rs:1-41]`

---

## 4. Proxy Delegates

Commercial obfuscators often wrap direct method calls in static proxy methods or delegate singletons to hinder static call-graph reconstruction. The `DelegateProxyResolutionPass` eliminates delegate indirection [dotscope/src/deobfuscation/passes/delegates.rs:1-8]().

### Inlining Rules and Safety Checks

The pass evaluates discovered delegate singletons via emulator static field inspection [dotscope/src/deobfuscation/passes/delegates.rs:14-23](). To preserve program correctness, `inlinable_entry` enforces strict qualification criteria:

```text
Title: "Delegate Inlining Qualification Logic"
+-----------------------------------------------------------------+
| Invocation List Inspection (invocation_list)                    |
+-----------------------------------------------------------------+
        │
        ├─ [] (Empty) ─────────────────────────> Err(NotInlinable::NoTarget)
        │
        ├─ [entry] where target.is_none() ─────> Ok(entry) (Open, Single Target)
        │
        ├─ [entry] where target.is_some() ─────> Err(NotInlinable::ClosedInstance)
        │
        └─ [many...] (Multicast) ──────────────> Err(NotInlinable::Multicast(n))
```

Sources: `[dotscope/src/deobfuscation/passes/delegates.rs:98-143]`

- **Open vs. Closed**: Closed delegates carry bound receivers in `entry.target`. Inlining a closed delegate without materializing and prepending the receiver results in invalid argument counts [dotscope/src/deobfuscation/passes/delegates.rs:128-133]().
- **Single vs. Multicast**: Multicast delegates invoke multiple targets. Rewriting a multicast call to a single entry would delete sibling targets; thus, multicast instances are skipped [dotscope/src/deobfuscation/passes/delegates.rs:121-127]().

Sources: `[dotscope/src/deobfuscation/passes/delegates.rs:25-34, 121-143]`

---

## 5. Native Stub Neutralization

Anti-tamper and native virtualization protections (such as .NET Reactor's `NecroBit` or native stubs) replace managed method bodies with native entry points or stub sequences that throw exceptions or invoke unmanaged DLLs.

- **Stub Recognition**: Detection routines identify methods with native/ P/Invoke attributes or empty IL bodies accompanied by section redirection flags.
- **Emulation Interop**: The emulation engine (`dotscope::emulation`) integrates a P/Invoke native function registry and Windows API stubs [dotscope/src/emulation/memory/addressspace.rs:1]() to emulate initialization thunks and recover original CIL bytecodes or heap-encrypted payloads.
- **Finalization**: Restored method bodies are injected back into the mutable assembly view (`CilAssembly`), allowing subsequent SSA optimization and PE writing passes to emit clean, unmanaged-free assemblies.

Sources: `[dotscope/src/emulation/memory/heap/streams.rs:1-37]`, `[dotscope/src/emulation/memory/addressspace.rs:1-58]`

---

# Page: Obfuscator-Specific Techniques

# Obfuscator-Specific Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/netreactor/necrobit.md](docs/research/netreactor/necrobit.md)
- [docs/research/netreactor/virtualization.md](docs/research/netreactor/virtualization.md)
- [dotscope/src/deobfuscation/cleanup.rs](dotscope/src/deobfuscation/cleanup.rs)
- [dotscope/src/deobfuscation/passes/bitmono/strings.rs](dotscope/src/deobfuscation/passes/bitmono/strings.rs)
- [dotscope/src/deobfuscation/renamer/cascade.rs](dotscope/src/deobfuscation/renamer/cascade.rs)
- [dotscope/src/deobfuscation/techniques/bitmono/hooks.rs](dotscope/src/deobfuscation/techniques/bitmono/hooks.rs)
- [dotscope/src/deobfuscation/techniques/bitmono/strings.rs](dotscope/src/deobfuscation/techniques/bitmono/strings.rs)
- [dotscope/src/deobfuscation/techniques/confuserex/constants.rs](dotscope/src/deobfuscation/techniques/confuserex/constants.rs)
- [dotscope/src/deobfuscation/techniques/confuserex/resources.rs](dotscope/src/deobfuscation/techniques/confuserex/resources.rs)
- [dotscope/src/deobfuscation/techniques/confuserex/statemachine.rs](dotscope/src/deobfuscation/techniques/confuserex/statemachine.rs)
- [dotscope/src/deobfuscation/techniques/confuserex/tamper.rs](dotscope/src/deobfuscation/techniques/confuserex/tamper.rs)
- [dotscope/src/deobfuscation/techniques/detection.rs](dotscope/src/deobfuscation/techniques/detection.rs)
- [dotscope/src/deobfuscation/techniques/generic/handlers.rs](dotscope/src/deobfuscation/techniques/generic/handlers.rs)
- [dotscope/src/deobfuscation/techniques/generic/metadata.rs](dotscope/src/deobfuscation/techniques/generic/metadata.rs)
- [dotscope/src/deobfuscation/techniques/jiejienet/arrays.rs](dotscope/src/deobfuscation/techniques/jiejienet/arrays.rs)
- [dotscope/src/deobfuscation/techniques/jiejienet/resources.rs](dotscope/src/deobfuscation/techniques/jiejienet/resources.rs)
- [dotscope/src/deobfuscation/techniques/mod.rs](dotscope/src/deobfuscation/techniques/mod.rs)
- [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs](dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs)
- [dotscope/src/deobfuscation/techniques/netreactor/resources.rs](dotscope/src/deobfuscation/techniques/netreactor/resources.rs)

</details>



This page details the per-family deobfuscation handlers and generic techniques implemented in the `dotscope` workspace. The deobfuscation framework relies on a unified `Technique` trait [`dotscope/src/deobfuscation/techniques/mod.rs:134-160`](), allowing modular detection, byte transformation, SSA rewriting, and cleanup across different obfuscator families including ConfuserEx, .NET Reactor, BitMono, JIEJIE.NET, and Obfuscar.

---

## 1. ConfuserEx Handlers

ConfuserEx protections are handled through a collection of specialized techniques located under `dotscope/src/deobfuscation/techniques/confuserex/`. These cover constants encryption, resource packaging, anti-tamper, and marker attributes.

### Constants and State Machine (`confuserex.constants`)

The constants protection replaces literal strings, numbers, and arrays with calls to generic decryptor methods (`T Get<T>(int32)`), backed by a FieldRVA-stored LZMA-compressed buffer [dotscope/src/deobfuscation/techniques/confuserex/constants.rs:1-176](). When running in CFG mode (`cfg=true`), a `CFGCtx` value type makes constant decryption order-dependent.

*   **Detection**: Scans for generic decryptor methods called from 3+ sites, FieldRVA fields with LZMA magic bytes (`0x5D`), and `xor` + state variable loads preceding decryptor calls [dotscope/src/deobfuscation/techniques/confuserex/constants.rs:110-142]().
*   **State Machine Recovery**: `ConfuserExStateMachine` detects initial seed values and slot operation updates, mapping out state transitions via SSA-based backward taint analysis [dotscope/src/deobfuscation/techniques/confuserex/statemachine.rs:83-114]().

### Resources and Tamper

*   **Resources (`confuserex.resources`)**: Detects hidden temporary assemblies generated by moving embedded resources into a compressed/encrypted FieldRVA payload, restored via an `AssemblyResolve` handler [dotscope/src/deobfuscation/techniques/confuserex/resources.rs:1-58]().
*   **Anti-Tamper (`confuserex.tamper`)**: Detects native or managed checksum/decryption stubs that alter PE sections at startup, executing byte-transforms before SSA construction [dotscope/src/deobfuscation/techniques/mod.rs:106-108]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CE["NetReactorNecroBit"] -->|Detects Stubs| SB["scan_stub_methods"]
    CE -->|Emulates .cctor| EC["AnalysisContext"]
    CF["ConfuserExConstants"] -->|State Analysis| SM["ConfuserExStateMachine"]
    CF -->|Shared Pass| DP["DecryptionPass"]
    
    Sources["Sources: dotscope/src/deobfuscation/techniques/confuserex/constants.rs:1-176, dotscope/src/deobfuscation/techniques/confuserex/statemachine.rs:83-114"]
```

Sources: `dotscope/src/deobfuscation/techniques/confuserex/constants.rs:1-176`, `dotscope/src/deobfuscation/techniques/confuserex/statemachine.rs:83-114`

---

## 2. .NET Reactor Handlers

.NET Reactor protections are implemented under `dotscope/src/deobfuscation/techniques/netreactor/`. They target NecroBit method body encryption, resource wrapping, and code virtualization.

### NecroBit Method Body Decryption (`netreactor.necrobit`)

NecroBit replaces all method bodies with minimal stubs (`nop; nop; ldc.i4.0; ret`) and encrypts the real bytecode [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:1-166](), `docs/research/netreactor/necrobit.md`.

*   **Detection**: Primary signal checks for a high ratio of stub methods (`MIN_STUB_COUNT >= 5`, `MIN_STUB_RATIO > 0.10`), corroborated by `.cctor` fan-in, trial check patterns, or `Marshal.Copy` body patchers [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:60-166]().
*   **Transform**: Emulates `<Module>::.cctor` under a guarded execution process where memory patches are captured and applied back to the assembly image.

### Resource Encryption (`netreactor.resources`)

Encapsulates manifest resources into an AES-encrypted blob, installing an `AppDomain.ResourceResolve` hook and a massive control-flow flattened (CFF) dispatcher [dotscope/src/deobfuscation/techniques/netreactor/resources.rs:1-114]().

*   **Detection**: Requires a lazy-init method, an instance `.ctor` registering a resolver hook via `add_ResourceResolve`, a dispatcher with $\ge 200$ switch cases, and name matching against assembly resources [dotscope/src/deobfuscation/techniques/netreactor/resources.rs:71-84]().
*   **Transform**: Drives the dispatcher under emulation, intercepts reflective `Assembly.Load(byte[])` calls via `hooks::create_resources_load_shim_hook`, and re-injects decrypted resources into the PE manifest [dotscope/src/deobfuscation/techniques/netreactor/resources.rs:27-53]().

### Virtualization

Analyzes instruction-stream interpretation VMs where method bodies are converted into custom object graphs (`List<pmhFGRPKUN0cv5gbsq2>`) containing materialized CLR metadata operands (`docs/research/netreactor/virtualization.md`).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    NR["NecroBit Protection"] -->|Stubs Bodies| MB["Method Body Decryption"]
    NRRes["Resource Encryption"] -->|AES Blob| RRes["Resource Restoration"]
    end

    subgraph CodeSpace["Code Entity Space"]
    MB -->|Implemented By| NRN["NetReactorNecroBit"]
    RRes -->|Implemented By| NRR["NetReactorResources"]
    NRR -->|Uses Pass| RSRP["ResourceShimRewritePass"]
    end

    Sources["Sources: dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:1-166, dotscope/src/deobfuscation/techniques/netreactor/resources.rs:1-114"]
```

Sources: `dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:1-166`, `dotscope/src/deobfuscation/techniques/netreactor/resources.rs:1-114`, `docs/research/netreactor/resources.md`

---

## 3. BitMono and JIEJIE.NET Handlers

### BitMono Handlers

BitMono techniques (`dotscope/src/deobfuscation/techniques/bitmono/`) handle metadata-level obfuscations, string decryption via token reference manipulation, and `calli` indirect call restorations (`bitmono.calli`).

### JIEJIE.NET Array and Resource Encryption

*   **Arrays (`jiejienet.arrays`)**: Detects `RuntimeFieldHandleContainer` classes featuring single static `ValueType[]` fields populated via `ldtoken` instructions in `.cctor`, alongside `MyInitializeArray` wrappers that perform in-place XOR decryption [dotscope/src/deobfuscation/techniques/jiejienet/arrays.rs:1-80]().
*   **Resources (`jiejienet.resources`)**: Uses SSA-based dataflow analysis on CFF-obfuscated `SMF_GetContent` methods to extract resource names from `String.Equals` calls and locate encrypted FieldRVA-backed data containers [dotscope/src/deobfuscation/techniques/jiejienet/resources.rs:1-105]().

Sources: `dotscope/src/deobfuscation/techniques/jiejienet/arrays.rs:1-80`, `dotscope/src/deobfuscation/techniques/jiejienet/resources.rs:1-105`

---

## 4. Obfuscar and Generic Techniques

Obfuscar handlers focus primarily on namespace/symbol renaming collisions, string literal obfuscation, and bridging standard metadata visibility flags. 

Generic techniques (`dotscope/src/deobfuscation/techniques/generic/`) supply fallback handlers for common patterns:
*   **Opaque Predicates (`generic.opaquefields`)**: Removes branches governed by constant conditions using `OpaqueFieldPredicatePass` [dotscope/src/deobfuscation/techniques/mod.rs:150-154]().
*   **Delegate Proxies (`generic.delegates`)**: Resolves indirect dispatcher delegates back to direct method calls via `DelegateProxyResolutionPass` [dotscope/src/deobfuscation/techniques/mod.rs:150-155]().

Sources: `dotscope/src/deobfuscation/techniques/mod.rs:134-160`

---

## 5. Cleanup Integration and Request Building

Once techniques execute their detection and transformation passes, cleanup handlers consolidate residual infrastructure removal using `build_cleanup_request` [dotscope/src/deobfuscation/cleanup.rs:107-113]().

```mermaid
graph TD
    Eng["DeobfuscationEngine"] -->|Collects Detections| Det["Detections"]
    Det -->|Merged Cleanup excluding failed| BCR["build_cleanup_request"]
    BCR -->|Checks Call Graph| DC["decryptors_still_called"]
    DC -->|Protects Uncalled/Unrecovered| CR["CleanupRequest"]
    CR -->|Executes Deletion| Assembly["CilAssembly"]

    Sources["Sources: dotscope/src/deobfuscation/cleanup.rs:73-167"]
```

The cleanup process ensures that:
1. Failed byte transforms protect their unrecovered methods from deletion [dotscope/src/deobfuscation/cleanup.rs:129-166]().
2. Decryptors still present in the SSA call graph are preserved [dotscope/src/deobfuscation/cleanup.rs:73-86]().
3. Unreferenced infrastructure types and dead methods are swept cleanly [dotscope/src/deobfuscation/cleanup.rs:87-106]().

Sources: `dotscope/src/deobfuscation/cleanup.rs:73-167`, `dotscope/src/deobfuscation/techniques/detection.rs:138-164`

---

# Page: Symbol Renaming (smart-rename)

# Symbol Renaming (smart-rename)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/deobfuscation/engine/codegen.rs](dotscope/src/deobfuscation/engine/codegen.rs)
- [dotscope/src/deobfuscation/passes/native.rs](dotscope/src/deobfuscation/passes/native.rs)
- [dotscope/src/deobfuscation/renamer/features.rs](dotscope/src/deobfuscation/renamer/features.rs)
- [dotscope/src/deobfuscation/renamer/mod.rs](dotscope/src/deobfuscation/renamer/mod.rs)
- [dotscope/src/deobfuscation/renamer/phases.rs](dotscope/src/deobfuscation/renamer/phases.rs)
- [dotscope/src/deobfuscation/renamer/prompt.rs](dotscope/src/deobfuscation/renamer/prompt.rs)
- [dotscope/src/deobfuscation/renamer/validate.rs](dotscope/src/deobfuscation/renamer/validate.rs)
- [dotscope/src/deobfuscation/utils.rs](dotscope/src/deobfuscation/utils.rs)

</details>



The `smart-rename` subsystem in `dotscope` is responsible for identifying obfuscated types, methods, fields, and parameters, and replacing them with meaningful identifiers. It supports both a deterministic sequential fallback provider (`SimpleProvider`) and an LLM-powered semantic naming provider (`LocalProvider`) that utilizes structural feature extraction, method phase decomposition, and Fill-in-the-Middle (FIM) prompt generation.

Sources: `dotscope/src/deobfuscation/renamer/mod.rs:1-80`

---

## 1. Two-Phase Architecture: Collection and Application

Renaming is strictly separated into two distinct phases to navigate the consumption boundary between `CilObject` (read-only analysis view) and `CilAssembly` (mutable assembly state) during cleanup and modification cycles:

1. **Collection (`renames_collect`)**: Operates on an immutable `&CilObject`. It scans metadata tables, detects obfuscated identifiers, extracts structural features via SSA, queries the configured `RenameProvider`, and produces a vector of `RenameEntry` structures.
2. **Application (`renames_apply`)**: Operates on a mutable `&mut CilAssembly`. It applies the collected entries to the string heap (`#Strings`), handling shared string offset collisions through heap allocation fallback when multiple rows share an offset.

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub6["Natural Language Space"]
    
    sub5 --> A["CilObject (Read-Only)"]
    sub5 --> B["renames_collect()"]
    sub5 --> C["CascadeRenamer::execute()"]
    sub5 --> D["RenameProvider::suggest_name()"]
    sub6 --> E["LLM Model FIM Tokens"]
    sub6 --> F["Semantic Prompts"]
    sub5 --> G["RenameEntry Vec"]
    sub5 --> H["renames_apply()"]
    sub5 --> I["CilAssembly (Mutable)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> D
    C --> G
    G --> H
    H --> I
```
*Figure 1: Two-phase renaming data flow bridging metadata inspection to string heap mutations.*

Sources: `dotscope/src/deobfuscation/renamer/mod.rs:1-185`

---

## 2. Feature Extraction and Phase Decomposition

To provide rich context for semantic naming, `dotscope` inspects SSA functions to extract features such as fully-qualified external call targets, string constants, field accesses, and semantic opcode profiles. For methods exceeding length thresholds, `decompose_method` segments the control flow into logical phases.

```mermaid
graph TD
    sub3["Code Entity Space"]
    sub4["Natural Language Space"]

    sub3 --> J["SsaFunction"]
    sub3 --> K["features::collect_call_targets()"]
    sub3 --> L["features::collect_string_literals()"]
    sub3 --> M["features::collect_field_accesses()"]
    sub3 --> N["features::build_opcode_profile()"]
    sub3 --> O["phases::decompose_method()"]
    sub4 --> P["Phase Narrative Generation"]
    sub4 --> Q["Method Skeleton Generation"]

    J --> K
    J --> L
    J --> M
    J --> N
    J --> O
    O --> P
    J --> Q
```
*Figure 2: SSA feature extraction pipeline mapping code semantics to descriptive features.*

- **`collect_call_targets`**: Walks `Call`, `CallVirt`, and `NewObj` instructions, filtering out internal obfuscated calls to isolate readable external APIs.
- **`collect_string_literals`**: Gathers decrypted string constants and UserStrings heap references.
- **`decompose_method`**: Segments methods into contiguous blocks based on namespace shifts in call targets, back-edges, and exception handlers.

Sources: `dotscope/src/deobfuscation/renamer/features.rs:1-137`, `dotscope/src/deobfuscation/renamer/phases.rs:27-72`

---

## 3. Cascade Propagation Engine

The `CascadeRenamer` orchestrates renaming in hierarchical passes to ensure that type-level context informs member renames, and member signatures inform parameter renames.

- **Phase 1 (Anchors)**: Resolves well-known framework overrides and external interface implementations.
- **Phase 2 (Phases & Skeletons)**: Decomposes method bodies and builds pseudocode skeletons.
- **Phase 3 (Members & Types)**: Propagates names outward across the type system graph.

Sources: `dotscope/src/deobfuscation/renamer/mod.rs:34-125`

---

## 4. Identifier Validation and Normalization

All generated or suggested names are passed through validation gates to guarantee compliance with ECMA-335 and C# specifications.

```rust
pub fn validate_name(name: &str, kind: IdentifierKind, max_length: usize) -> Option<String>
```

The validation pipeline enforces:
1. Stripping of LLM artifacts, quotes, backticks, and markdown formatting.
2. Rejection of empty identifiers.
3. Rejection of C# reserved keywords (`abstract`, `class`, `default`, etc.).
4. Strict `.NET` identifier verification (Unicode letter or underscore start, alphanumeric body).
5. Character length truncation.
6. Casing normalization (`PascalCase` for types and methods; `camelCase` for fields and parameters).

Sources: `dotscope/src/deobfuscation/renamer/validate.rs:29-63`

---

## 5. LLM Prompt-Based Renaming (FIM Generation)

When the `smart-rename` feature is active with `LocalProvider`, `dotscope` constructs Fill-in-the-Middle (FIM) prompts compatible with models like Codestral and Codellama.

- **`build_fim_prompt`**: Dispatches based on `IdentifierKind` to generate tailored prefixes and suffixes.
- **`build_phase_label_prompt`**: Creates specialized prompts to label individual method phases using opcode profiles or external call signatures.
- **`render_shared_context`**: Injects interface implementations, sibling members, call targets, and string literals into the prompt prefix to maximize semantic context for the LLM.

Sources: `dotscope/src/deobfuscation/renamer/prompt.rs:28-178`

---

# Page: Obfuscator Research Notes

# Obfuscator Research Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/main.md](docs/research/main.md)
- [docs/research/netreactor/anti-tamper.md](docs/research/netreactor/anti-tamper.md)
- [docs/research/netreactor/necrobit.md](docs/research/netreactor/necrobit.md)
- [docs/research/netreactor/virtualization.md](docs/research/netreactor/virtualization.md)
- [dotscope/src/deobfuscation/cleanup.rs](dotscope/src/deobfuscation/cleanup.rs)
- [dotscope/src/deobfuscation/techniques/detection.rs](dotscope/src/deobfuscation/techniques/detection.rs)
- [dotscope/src/deobfuscation/techniques/mod.rs](dotscope/src/deobfuscation/techniques/mod.rs)
- [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs](dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs)

</details>



## Purpose and Scope

This wiki page serves as a technical bridge between the research documentation residing in `docs/research/` and the concrete Rust implementation in `dotscope/src/deobfuscation/`. It documents how reverse-engineering analyses of major .NET obfuscation families—specifically **.NET Reactor** (NecroBit, Virtualization, Anti-Tamper), **ConfuserEx**, **BitMono**, **JIEJIE.NET**, and **Obfuscar**—map directly to detection signatures, emulation hooks, SSA passes, and cleanup pipelines within the codebase.

---

## 1. Research-to-Code Mapping Architecture

The deobfuscation engine relies on a modular technique architecture defined by the [`Technique`](`dotscope/src/deobfuscation/techniques/mod.rs:134-135`) trait. Each research document under `docs/research/` identifies structural properties, metadata artifacts, and runtime mechanisms that translate directly into capability declarations, detection heuristics (`detect` and `detect_ssa`), and transformation passes.

### Diagram: Natural Language Research to Code Entity Mapping
```mermaid
graph TD
    ResearchDoc["docs/research/netreactor/necrobit.md"] -->|Identifies 4-inst stub & .cctor fan-in| DetectionLogic["NetReactorNecroBit::detect"]
    DetectionLogic -->|Returns positive detection| EnginePipeline["DeobfuscationEngine Pipeline"]
    EnginePipeline -->|Executes emulation with BCL hooks| EmulationEngine["EmulationProcess / HookManager"]
    EmulationEngine -->|Restores method bodies| WorkingAsm["WorkingAssembly / CilAssembly"]
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: `docs/research/netreactor/necrobit.md:1-12`, `dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:115-166`, `dotscope/src/deobfuscation/techniques/mod.rs:134-138`*

---

## 2. .NET Reactor Protection Analyses and Code Mapping

The analysis of .NET Reactor 7.5.0 covers three principal layers: **NecroBit** (method body encryption), **Code Virtualization**, and **Anti-Tamper** (AES-256 validation and metadata-token resolution).

### NecroBit Method Body Decryption

As detailed in `docs/research/netreactor/necrobit.md`, NecroBit replaces all user method bodies with minimal stubs (`nop; nop; ldc.i4.0; ret` or `ldnull; ret`), injecting a `.cctor` into every type that fans into a central CFF-protected initialization method.

The detection and transformation logic is implemented in `NetReactorNecroBit`:
* **Detection (`detect`)**: Scans for stub methods using ratio thresholds (`MIN_STUB_COUNT = 5`, `MIN_STUB_RATIO = 0.10`) combined with corroborating signals like `.cctor` fan-in, trial-check patterns, and `Marshal.Copy` body patchers [`dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:60-166`]().
* **Decryption Variant Handling**: NecroBit payloads operate in two variants: Variant A (structured blob on the managed heap parsed by `parse_variant_a_blob`) and Variant B (direct image patches via `Marshal.Copy` during emulation) [`dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:66-83`].

### Anti-Tamper and Token Resolver Mapping

As analyzed in `docs/research/netreactor/anti-tamper.md`, anti-tamper protection embeds an AES-256 encrypted payload and a metadata-token resolution helper type (`YD8k0qML3PKMLfTJjJ.F46Ke0VXdMyeVlwqPE`) that replaces `ldtoken` instructions with runtime handle accessors.

* **Token Resolver Pass**: The technique attaches an SSA value-phase pass (`TokenResolverPass`) that folds the resolver's `accessor(<const_int>)` calls back into standard `ldtoken X` instructions [`docs/research/netreactor/anti-tamper.md:9-29`]().
* **Resource Cleanup**: Manifest resources containing the encrypted anti-tamper payload are marked via `CleanupRequest::add_manifest_resource(Token)` and dropped during PE regeneration [`docs/research/netreactor/anti-tamper.md:20-29`]().

### Diagram: .NET Reactor Threat Model to Engine Pass Mapping
```mermaid
graph TD
    SubNecroBit["NecroBit Method Encryption"] -->|Mapped to| TechNecroBit["NetReactorNecroBit (ByteTransform)"]
    SubAntiTamper["Anti-Tamper AES Payload"] -->|Mapped to| TechAntiTamper["netreactor.antitamp (ValuePass)"]
    SubTokenResolver["Metadata-Token Resolver"] -->|Mapped to| TokenResolverPass["TokenResolverPass (SSA Fold)"]
    SubVirtualization["Code Virtualization"] -->|Mapped to| VirtualizationDecoder["ReactorVirtualizationDecoder"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: `docs/research/netreactor/necrobit.md:1-12`, `docs/research/netreactor/anti-tamper.md:9-30`, `docs/research/netreactor/virtualization.md:30-100`*

---

## 3. Third-Party Obfuscators (ConfuserEx, BitMono, JIEJIE.NET, Obfuscar)

The engine organizes third-party obfuscation primitives into shared generic techniques or dedicated family handlers according to `docs/research/main.md`.

### Obfuscator Comparison Matrix

| Protection Technique | ConfuserEx | Obfuscar | BitMono | JIEJIE.NET | .NET Reactor |
|----------------------|------------|----------|---------|------------|--------------|
| Symbol Renaming | Yes | Yes | Yes | Yes | Yes |
| String Encryption | Yes | Yes | Yes | Yes | Yes |
| Control Flow Flattening | Yes | — | — | Yes | Yes |
| Constant Encoding | Yes | — | — | Yes | Yes |
| Resource Encryption | Yes | — | — | Yes | Yes |
| Anti-Tamper | Yes | — | — | — | Yes |
| Reference Proxy/Delegates | Yes | — | Yes | — | Yes |

* **ConfuserEx**: Relies on `confuserex.constants`, `confuserex.tamper`, and `confuserex.marker` [`dotscope/src/deobfuscation/techniques/mod.rs:54`](). Byte transforms handle anti-tamper stream restoration while shared infrastructure passes decode constants.
* **BitMono**: Implements `bitmono.pe`, `bitmono.calli`, and string findings (`BitMonoStringFindings`) for low-level signature and call instruction restoration [`dotscope/src/deobfuscation/techniques/mod.rs:53,67-68`]().
* **Obfuscar & JIEJIE.NET**: Handled via `obfuscar` and `jiejienet` modules, targeting dictionary-based renaming, proxy delegates, and custom control-flow dispatchers [`dotscope/src/deobfuscation/techniques/mod.rs:57,59`]().

*Sources: `docs/research/main.md:21-38`, `dotscope/src/deobfuscation/techniques/mod.rs:52-60`*

---

## 4. Deobfuscation Cleanup and Token Mechanics

Once techniques detect and transform protected structures, the cleanup engine consolidates all removal requirements into a single [`CleanupRequest`](`dotscope/src/deobfuscation/cleanup.rs:87-113`).

### Cleanup Request Orchestration

The function `build_cleanup_request` coordinates several deletion and protection phases [`dotscope/src/deobfuscation/cleanup.rs:107-113`]:
1. **Technique-Specific Requests**: Merges cleanup requests gathered from all detected techniques [`dotscope/src/deobfuscation/cleanup.rs:114-141`].
2. **Byte Transform Safety Check**: Filters out techniques whose byte transforms failed (e.g., incomplete decryption), withholding deletions of infrastructure that protected code still references [`dotscope/src/deobfuscation/cleanup.rs:118-166`].
3. **Decryptor Sweeping**: Retains decryptors that still possess active call sites in the post-pass SSA call graph (`decryptors_still_called`) [`dotscope/src/deobfuscation/cleanup.rs:62-86`].

```rust
// Example invocation flow inside deobfuscation engine pipeline
let mut request = build_cleanup_request(&engine, &ctx, &detections, &assembly, &ssa_call_graph);
let assembly = execute_cleanup(assembly, Some(request), &ctx)?;
```
*Sources: `dotscope/src/deobfuscation/cleanup.rs:12-35, 62-166`*

---

# Page: Assembly Modification and Writing

# Assembly Modification and Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/cleanup/compaction.rs](dotscope/src/cilassembly/cleanup/compaction.rs)
- [dotscope/src/cilassembly/mod.rs](dotscope/src/cilassembly/mod.rs)
- [dotscope/src/cilassembly/writer/generator.rs](dotscope/src/cilassembly/writer/generator.rs)
- [dotscope/src/cilassembly/writer/heaps/streaming.rs](dotscope/src/cilassembly/writer/heaps/streaming.rs)

</details>



The assembly modification and writing layer of dotscope enables type-safe, efficient mutation of .NET assemblies, cleanup of unreferenced metadata, and complete regeneration of valid PE/ECMA-335 binaries. This infrastructure is anchored by [`dotscope/src/cilassembly/mod.rs`](dotscope/src/cilassembly/mod.rs:1-165), which wraps an immutable [`crate::metadata::cilassemblyview::CilAssemblyView`] with a copy-on-write change tracking layer.

The modification pipeline spans three primary domains: change tracking and high-level builders, semantic cleanup and compaction, and streaming PE regeneration.

```mermaid
graph TD
    subgraph "Assembly Modification Architecture"
        CA["CilAssembly (dotscope/src/cilassembly/mod.rs)"] --> AC["AssemblyChanges (dotscope/src/cilassembly/changes)"]
        AC --> CE["Cleanup Engine (dotscope/src/cilassembly/cleanup)"]
        CE --> PG["PeGenerator (dotscope/src/cilassembly/writer/generator.rs)"]
        PG --> SW["Streaming Heaps (dotscope/src/cilassembly/writer/heaps/streaming.rs)"]
    end
```
Sources: `dotscope/src/cilassembly/mod.rs:1-165`, `dotscope/src/cilassembly/writer/generator.rs:1-105`, `dotscope/src/cilassembly/writer/heaps/streaming.rs:1-50`

---

## 7.1 Change Tracking and Builders

The change tracking subsystem utilizes copy-on-write semantics to avoid duplicating untouched assembly data. Original metadata heaps (`#Strings`, `#Blob`, `#GUID`, `#US`) and tables are accessed via the immutable view, while modifications are captured chronologically inside `AssemblyChanges`. High-level structural builders (such as `MethodBuilder` and `ClassBuilder`) abstract away low-level RID allocation and signature encoding.

For details on heap additions, table row edits, change models, and high-level injection APIs, see [Change Tracking and Builders](#7.1).

```mermaid
graph LR
    UserAPI["MethodBuilder / ClassBuilder"] --> CilAssembly["CilAssembly (dotscope/src/cilassembly/mod.rs)"]
    CilAssembly --> Changes["AssemblyChanges"]
    Changes --> Heaps["HeapChanges & TableModifications"]
```
Sources: `dotscope/src/cilassembly/mod.rs:1-165`

---

## 7.2 Cleanup Engine

Assemblies undergoing deobfuscation or automated modification often accumulate orphaned types, dead methods, and unreferenced heap entries. The cleanup engine analyzes reachability from root metadata tokens, propagates cascades to remove dependent dead items, and compacts metadata heaps. Heap compaction routines coordinate with stream writers to prune unreferenced data while handling complex ECMA-335 offset constraints like substring references.

For details on `CleanupRequest`, `CleanupStats`, reachability analysis, orphan cascade removal, and heap compaction, see [Cleanup Engine](#7.2).

```mermaid
graph TD
    Assembly["CilAssembly (dotscope/src/cilassembly/mod.rs)"] --> CleanupReq["CleanupRequest"]
    CleanupReq --> Reachability["Reachability Analysis"]
    Reachability --> Cascade["Orphan Cascade Removal"]
    Cascade --> Compaction["mark_unreferenced_heap_entries (dotscope/src/cilassembly/cleanup/compaction.rs)"]
```
Sources: `dotscope/src/cilassembly/cleanup/compaction.rs:1-115`

---

## 7.3 PE Writer and Fixups

Once mutations and cleanups are finalized, [`PeGenerator`](dotscope/src/cilassembly/writer/generator.rs:1-182) serializes the assembly back into a valid PE/COFF file. The writer adopts a streaming approach using [`WriteContext`](dotscope/src/cilassembly/writer/context.rs) where headers, sections, streams, and method bodies are written sequentially. Forward-referenced offsets, placeholder RVAs, data directories, and PE checksums are resolved during a final fixup pass.

For details on streaming generation, heap deduplication, section table reconstruction, and COR20 header fixups, see [PE Writer and Fixups](#7.3).

```mermaid
graph TD
    Gen["PeGenerator (dotscope/src/cilassembly/writer/generator.rs)"] --> WriteCtx["WriteContext"]
    WriteCtx --> Stream["stream_strings_heap (dotscope/src/cilassembly/writer/heaps/streaming.rs)"]
    Stream --> Fixups["apply_all_fixups"]
```
Sources: `dotscope/src/cilassembly/writer/generator.rs:1-83`, `dotscope/src/cilassembly/writer/heaps/streaming.rs:1-100`

---

# Page: Change Tracking and Builders

# Change Tracking and Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/changes/assembly.rs](dotscope/src/cilassembly/changes/assembly.rs)
- [dotscope/src/cilassembly/cleanup/compaction.rs](dotscope/src/cilassembly/cleanup/compaction.rs)
- [dotscope/src/cilassembly/cleanup/mod.rs](dotscope/src/cilassembly/cleanup/mod.rs)
- [dotscope/src/cilassembly/cleanup/request.rs](dotscope/src/cilassembly/cleanup/request.rs)
- [dotscope/src/cilassembly/cleanup/stats.rs](dotscope/src/cilassembly/cleanup/stats.rs)
- [dotscope/src/cilassembly/mod.rs](dotscope/src/cilassembly/mod.rs)
- [dotscope/src/cilassembly/writer/generator.rs](dotscope/src/cilassembly/writer/generator.rs)
- [dotscope/src/cilassembly/writer/heaps/streaming.rs](dotscope/src/cilassembly/writer/heaps/streaming.rs)
- [dotscope/src/cilassembly/writer/methods.rs](dotscope/src/cilassembly/writer/methods.rs)
- [dotscope/src/compiler/context.rs](dotscope/src/compiler/context.rs)
- [dotscope/src/deobfuscation/engine/pipeline.rs](dotscope/src/deobfuscation/engine/pipeline.rs)

</details>



This page details the change tracking model, metadata heap additions, table row edits, and high-level builder APIs provided by `dotscope` to support safe assembly modification and code injection without mutating the original immutable parsed view.

---

## 1. CilAssembly Change Model and Copy-on-Write Architecture

The mutable assembly layer is anchored by `CilAssembly`, which wraps an immutable `CilAssemblyView` and delegates all structural modifications to an internal `AssemblyChanges` structure [dotscope/src/cilassembly/mod.rs:9-13, dotscope/src/cilassembly/changes/assembly.rs:49-83](). 

### Architecture and Data Flow

```mermaid
graph TD
    subgraph "Immutable Tier"
        CilAssemblyView["CilAssemblyView"]
    end

    subgraph "Mutable Tier"
        CilAssembly["CilAssembly"] --> AssemblyChanges["AssemblyChanges"]
        AssemblyChanges --> TableModifications["TableModifications"]
        AssemblyChanges --> HeapChanges["HeapChanges"]
        AssemblyChanges --> MethodBodies["method_bodies: HashMap<u32, Vec<u8>>"]
        AssemblyChanges --> FieldData["field_data: HashMap<u32, Vec<u8>>"]
    end

    CilAssemblyView -->|"Read Fallback"| CilAssembly

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: `CilAssembly` and `AssemblyChanges` structural relationship mapping mutable state over the immutable view.*

Sources: `dotscope/src/cilassembly/mod.rs:9-32`, `dotscope/src/cilassembly/changes/assembly.rs:82-161`

---

## 2. Heap Additions and Streaming

Modifications to strings, binary blobs, GUIDs, and user strings do not immediately mutate the raw heap arrays. Instead, they are accumulated through append-only `HeapChanges` structures [dotscope/src/cilassembly/changes/assembly.rs:91-114] and serialized via streaming heap writers during PE generation [dotscope/src/cilassembly/writer/heaps/streaming.rs:1-19].

### Heap Addition APIs

* **`CilAssembly::string_add`**: Appends to the `#Strings` heap [dotscope/src/cilassembly/mod.rs:64]().
* **`CilAssembly::blob_add`**: Appends byte arrays to the `#Blob` heap [dotscope/src/cilassembly/mod.rs:65]().
* **`CilAssembly::guid_add`**: Appends 16-byte arrays to the `#GUID` heap [dotscope/src/cilassembly/mod.rs:66-67]().
* **`CilAssembly::userstring_add`**: Appends UTF-16 string literals to the `#US` heap [dotscope/src/cilassembly/mod.rs:68]().

### Streaming and Deduplication

During PE generation, `stream_strings_heap`, `stream_blob_heap`, `stream_guid_heap`, and `stream_userstring_heap` process entries in pass-through or compute modes [dotscope/src/cilassembly/writer/heaps/streaming.rs:94-134]. They output a `StreamResult` containing total bytes written and an old-to-new offset remapping table used to patch downstream table references and IL bytecodes [dotscope/src/cilassembly/writer/heaps/streaming.rs:43-50, dotscope/src/cilassembly/writer/methods.rs:116-168]().

```mermaid
graph TD
    SourceHeap["Source Heap Data"] --> StreamProc["stream_strings_heap()"]
    HeapChanges["HeapChanges<String>"] --> StreamProc
    StreamProc --> Deduplicate["dedup_map: FxHashMap<u64, u32>"]
    Deduplicate --> Output["Output / StreamResult"]
    Output --> Remapping["HashMap<u32, u32> (old -> new offsets)"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data flow for heap streaming, deduplication, and offset remapping.*

Sources: `dotscope/src/cilassembly/changes/assembly.rs:91-114`, `dotscope/src/cilassembly/writer/heaps/streaming.rs:43-134`, `dotscope/src/cilassembly/writer/methods.rs:116-168`

---

## 3. Table Row Edits and Operation Logs

Metadata tables are modified via `TableModifications`, which tracks changes using either sparse chronological operations or complete table replacements [dotscope/src/cilassembly/mod.rs:33-43, dotscope/src/cilassembly/changes/assembly.rs:84-89].

### Operation Types

* **`Operation::Insert(rid, data)`**: Inserts a new row at the specified Record ID (RID) [dotscope/src/cilassembly/mod.rs:40]().
* **`Operation::Update(rid, data)`**: Modifies existing row attributes [dotscope/src/cilassembly/mod.rs:41]().
* **`Operation::Delete(rid)`**: Marks a specific row as deleted [dotscope/src/cilassembly/mod.rs:42]().

Conflicts between competing operations are resolved by `ConflictResolver` implementations such as `LastWriteWinsResolver` [dotscope/src/cilassembly/mod.rs:110-114].

Sources: `dotscope/src/cilassembly/mod.rs:33-43`, `dotscope/src/cilassembly/changes/assembly.rs:84-89`

---

## 4. High-Level Injection APIs and Builders

To avoid constructing raw metadata bitstreams manually, `dotscope` provides structured builders for types, methods, fields, and code bodies [dotscope/src/cilassembly/mod.rs:162-165].

### Builder Suite

* **`ClassBuilder` / `InterfaceBuilder` / `EnumBuilder`**: Define types, inheritance flags, and container memberships [dotscope/src/cilassembly/mod.rs:162-164]().
* **`MethodBuilder`**: Configures method attributes, signatures, locals, and body implementation bytecodes [dotscope/src/cilassembly/mod.rs:163]().
* **`MethodBodyBuilder`**: Assembles CIL instructions, stack sizes, and exception handler clauses [dotscope/src/cilassembly/mod.rs:163]().

### Placeholder RVA Allocation

When new method bodies or initialized fields are added via builders, they are assigned sequential placeholder RVAs stored in `AssemblyChanges::method_bodies` and `AssemblyChanges::field_data` [dotscope/src/cilassembly/changes/assembly.rs:136-158]. These placeholders are resolved to final physical RVAs by `PeGenerator` when the PE section layouts are finalized.

```mermaid
graph TD
    MethodBuilder["MethodBuilder / MethodBodyBuilder"] --> AllocPlaceholder["AssemblyChanges::method_bodies (Placeholder RVA)"]
    FieldData["Field Data / FieldRVA"] --> AllocPlaceholderField["AssemblyChanges::field_data (Placeholder RVA)"]
    AllocPlaceholder --> PeGenerator["PeGenerator / Generator"]
    AllocPlaceholderField --> PeGenerator
    PeGenerator --> FinalLayout[".text / .sdata Layout & RVA Fixups"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Builder code generation data flow linking high-level builder primitives to final PE layout resolution.*

Sources: `dotscope/src/cilassembly/mod.rs:162-165`, `dotscope/src/cilassembly/changes/assembly.rs:136-160`, `dotscope/src/cilassembly/writer/generator.rs:1-83`

---

# Page: Cleanup Engine

# Cleanup Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/changes/assembly.rs](dotscope/src/cilassembly/changes/assembly.rs)
- [dotscope/src/cilassembly/cleanup/analysis.rs](dotscope/src/cilassembly/cleanup/analysis.rs)
- [dotscope/src/cilassembly/cleanup/executor.rs](dotscope/src/cilassembly/cleanup/executor.rs)
- [dotscope/src/cilassembly/cleanup/mod.rs](dotscope/src/cilassembly/cleanup/mod.rs)
- [dotscope/src/cilassembly/cleanup/orphans.rs](dotscope/src/cilassembly/cleanup/orphans.rs)
- [dotscope/src/cilassembly/cleanup/references.rs](dotscope/src/cilassembly/cleanup/references.rs)
- [dotscope/src/cilassembly/cleanup/request.rs](dotscope/src/cilassembly/cleanup/request.rs)
- [dotscope/src/cilassembly/cleanup/stats.rs](dotscope/src/cilassembly/cleanup/stats.rs)
- [dotscope/src/cilassembly/cleanup/utils.rs](dotscope/src/cilassembly/cleanup/utils.rs)
- [dotscope/src/cilassembly/writer/context.rs](dotscope/src/cilassembly/writer/context.rs)
- [dotscope/src/cilassembly/writer/fields.rs](dotscope/src/cilassembly/writer/fields.rs)
- [dotscope/src/cilassembly/writer/fixups.rs](dotscope/src/cilassembly/writer/fixups.rs)
- [dotscope/src/compiler/context.rs](dotscope/src/compiler/context.rs)
- [dotscope/src/deobfuscation/engine/pipeline.rs](dotscope/src/deobfuscation/engine/pipeline.rs)

</details>



## Purpose and Scope

The cleanup engine in `dotscope` (`[dotscope/src/cilassembly/cleanup/mod.rs]()`) provides generic, stateless and state-aware infrastructure for removing unused metadata, deobfuscation artifacts, and dead code from a [`CilAssembly`]([dotscope/src/cilassembly/cleanup/mod.rs]()<code>). It ensures referential integrity during assembly mutation by coordinating explicit deletion requests, type token expansion, transitive reachability analysis, dependent metadata cascade removal, and heap compaction prior to PE regeneration.

Sources: [`dotscope/src/cilassembly/cleanup/mod.rs:1-116`](), [`dotscope/src/cilassembly/cleanup/analysis.rs:1-172`]().

---

## CleanupRequest and CleanupStats

Deletions and modifications are driven by [`CleanupRequest`]([dotscope/src/cilassembly/cleanup/request.rs]()) and tracked via [`CleanupStats`]([dotscope/src/cilassembly/cleanup/stats.rs]()). 

- `CleanupRequest` accumulates explicit target tokens for types (`TypeDef`), methods (`MethodDef`), fields (`Field`), method specs (`MethodSpec`), and custom attributes (`CustomAttribute`), alongside protected lists and neutralized token sets generated by SSA/deobfuscation passes.
- [`CleanupStats`]([dotscope/src/cilassembly/cleanup/stats.rs:10-26]()) records per-table removal counts keyed by [`TableId`]([dotscope/src/cilassembly/cleanup/stats.rs:8]()), section exclusions, and heap entries marked for compaction. It provides arithmetic helpers like `primary_removed()` and `orphans_removed()` (`[dotscope/src/cilassembly/cleanup/stats.rs:78-98]()`) to differentiate explicitly requested deletions from cascading cleanups.

```mermaid
graph TD
    CR["CleanupRequest"] --> T["Types (TypeDef)"]
    CR --> M["Methods (MethodDef)"]
    CR --> F["Fields (Field)"]
    CR --> A["Attributes (CustomAttribute)"]
    CR --> NT["Neutralized Tokens"]
    
    EX["execute_cleanup"] --> CR
    EX --> ST["CleanupStats"]
    ST --> TR["Removals HashMap<TableId, usize>"]
    ST --> HC["Heap Compaction Counters"]
```
*Diagram 1: Cleanup Request and Statistics Data Flow*

Sources: [`dotscope/src/cilassembly/cleanup/stats.rs:1-117`](), [`dotscope/src/cilassembly/cleanup/executor.rs:80-178`]().

---

## Type Token Expansion

When types are scheduled for deletion, SSA instructions and metadata references typically point to their constituent members (`Field` and `MethodDef` tokens) rather than the parent `TypeDef` token alone. [`expand_type_tokens`]([dotscope/src/cilassembly/cleanup/analysis.rs:44-76]()) resolves this by mapping target types through the assembly's type registry (`[dotscope/src/cilassembly/cleanup/analysis.rs:46]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["CleanupRequest"] --> B["expand_type_tokens"]
    B --> C["CilObject::types"]
    C --> D["TypeDef entry"]
    D --> E["NestedClasses"]
    D --> F["Field tokens"]
    D --> G["MethodDef tokens"]
    F --> H["Expanded HashSet<Token>"]
    G --> H
    E --> H
```
*Diagram 2: Type Token Expansion Flow bridging Natural Language concepts to `expand_type_tokens`*

### Key Implementation Details
- Collects all nested types from `cil_type.nested_types` (`[dotscope/src/cilassembly/cleanup/analysis.rs:52-57]()`).
- Iterates fields (`cil_type.fields`) and methods (`cil_type.methods`), inserting their upgraded `Token` entries into the expansion set (`[dotscope/src/cilassembly/cleanup/analysis.rs:64-71]()`).

Sources: [`dotscope/src/cilassembly/cleanup/analysis.rs:19-76`](), [`dotscope/src/cilassembly/cleanup/executor.rs:90-98`]().

---

## Reachability Analysis and Orphan Cascade Removal

To automatically prune self-contained infrastructure types (e.g., dead VM dispatchers, proxy devirtualization wrappers, or decryption facades), [`find_unreferenced_types`]([dotscope/src/cilassembly/cleanup/analysis.rs:106-110]()) performs transitive reachability analysis over method call graphs.

### Reachability Algorithm (`find_unreferenced_types`)
1. **Entry Point Protection**: Excludes the type containing the assembly's declared entry point (`[dotscope/src/cilassembly/cleanup/analysis.rs:118-125]()`). Static constructors (`.cctor`) are ignored as type-level entry points (`[dotscope/src/cilassembly/cleanup/analysis.rs:113-117]()`).
2. **Candidate Filtering**: Collects non-public, non-module types containing at least one non-`cctor` method that are not already flagged for deletion (`[dotscope/src/cilassembly/cleanup/analysis.rs:132-167]()`).
3. **Transitive Trace**: Walks call graphs to promote reachable candidates.

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["find_unreferenced_types"] --> B["build_method_type_map"]
    B --> C["Candidate Selection"]
    C --> D["Method Call Graph BTreeMap<Token, BTreeSet<Token>>"]
    D --> E["Transitive Reachability Trace"]
    E --> F["Unreferenced TypeDef Vec<Token>"]
```
*Diagram 3: Reachability Analysis Workflow*

### Orphan Removal Phases
As orchestrated by [`execute_cleanup`]([dotscope/src/cilassembly/cleanup/executor.rs:80-178]()):
- **Phase 1: Pre-Deletion Reference Collection**: [`collect_pre_deletion_references`]([dotscope/src/cilassembly/cleanup/references.rs:94-102]()) records IL token operands, signature `TypeRef` RIDs, and `StandAloneSig` RIDs from methods and fields before they are scrubbed.
- **Phase 2: Sorted Deletion**: Entities are removed in descending order of their Relative IDs (RIDs) (`[dotscope/src/cilassembly/cleanup/executor.rs:139-168]`) to prevent index-shifting anomalies across metadata tables.
- **Phase 3: Dependent Cleanup**: [`orphans::remove_orphan_params`]([dotscope/src/cilassembly/cleanup/orphans.rs:182]()) and related cascade routines strip parameters, field RVAs, layout entries, and custom attributes tied to deleted parents.

Sources: [`dotscope/src/cilassembly/cleanup/analysis.rs:78-172`](), [`dotscope/src/cilassembly/cleanup/executor.rs:102-168`](), [`dotscope/src/cilassembly/cleanup/orphans.rs:1-187`](), [`dotscope/src/cilassembly/cleanup/references.rs:70-102`]().

---

## Heap Compaction and RID Remapping

When metadata tables are modified and rows are removed, the backing heaps (`#Strings`, `#Blob`, `#GUID`) may contain unreferenced entries.

- **Heap Compaction**: Marked unreferenced entries are tracked via compaction passes (`[dotscope/src/cilassembly/cleanup/compaction.mark_unreferenced_heap_entries]()`) to omit dead strings and blobs from the rebuilt `#~` stream.
- **RID Remapping**: During final serialization (`[dotscope/src/cilassembly/writer/fields.rs]()` and fixups [`cilassembly/writer/fixups.rs]()`), all table indexes and token references are remapped to reflect the compact row indices, maintaining structural validity under ECMA-335 constraints.

Sources: [`dotscope/src/cilassembly/cleanup/mod.rs:34-40`](), [`dotscope/src/cilassembly/writer/fields.rs:51-70`](), [`dotscope/src/cilassembly/writer/fixups.rs:90-116`]().

---

# Page: PE Writer and Fixups

# PE Writer and Fixups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/cleanup/analysis.rs](dotscope/src/cilassembly/cleanup/analysis.rs)
- [dotscope/src/cilassembly/cleanup/executor.rs](dotscope/src/cilassembly/cleanup/executor.rs)
- [dotscope/src/cilassembly/cleanup/orphans.rs](dotscope/src/cilassembly/cleanup/orphans.rs)
- [dotscope/src/cilassembly/cleanup/references.rs](dotscope/src/cilassembly/cleanup/references.rs)
- [dotscope/src/cilassembly/cleanup/utils.rs](dotscope/src/cilassembly/cleanup/utils.rs)
- [dotscope/src/cilassembly/writer/context.rs](dotscope/src/cilassembly/writer/context.rs)
- [dotscope/src/cilassembly/writer/fields.rs](dotscope/src/cilassembly/writer/fields.rs)
- [dotscope/src/cilassembly/writer/fixups.rs](dotscope/src/cilassembly/writer/fixups.rs)
- [dotscope/src/cilassembly/writer/heaps/mod.rs](dotscope/src/cilassembly/writer/heaps/mod.rs)
- [dotscope/src/cilassembly/writer/output.rs](dotscope/src/cilassembly/writer/output.rs)

</details>



## Purpose and Scope

This page covers the binary serialization and PE (Portable Executable) regeneration pipeline in `dotscope`. After an assembly (`CilAssembly`) undergoes static analysis, optimization, deobfuscation, or explicit structural changes, the writer engine reconstructs a valid .NET/ECMA-335 conformant PE file from the modified state. 

The core responsibilities of this subsystem include:
- Streaming generation via `WriteContext` and dual-mode `Output` backing (memory-mapped files or in-memory vectors).
- Zero-copy metadata heap streaming, deduplication, and offset remapping (`HeapRemapping`).
- Section table reconstruction, alignment, and raw/virtual size calculation.
- Placeholder RVA management (`PLACEHOLDER_RVA_THRESHOLD`) for regenerated method bodies and modified fields.
- Field initialization data collection, size calculation via signatures and `ClassLayout`, and `FieldRVA` updating.
- Header fixups (DOS, COFF, Optional Header, COR20 header, and Data Directories).
- PE checksum computation.

---

## 1. WriteContext and Streaming Generation

The binary generation architecture is coordinated by `WriteContext`, which replaces static pre-allocation layouts with a sequential streaming model [dotscope/src/cilassembly/writer/context.rs:1-15](). The output is managed by `Output`, which abstracts file-backed memory-mapping (`MmapMut`) and zero-copy in-memory buffers (`Vec<u8>`) [dotscope/src/cilassembly/writer/output.rs:63-85]().

To prevent data loss or partial writes if generation fails, file-backed output uses atomic replacement: data is written to a temporary file residing on the same filesystem/directory as the target path, and `Output::finalize()` renames the temporary file into its final destination upon success [dotscope/src/cilassembly/writer/output.rs:134-168]().

```mermaid
title "PE Generation and Output Flow"

graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Initialize Context"] --> B["Stream PE Headers & Sections"]
        B --> C["Apply Header Fixups"]
        C --> D["Calculate PE Checksum"]
        D --> E["Atomic File Replacement"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        W1["WriteContext::new"] --> W2["Output::create"]
        W2 --> W3["fixups::apply_all_fixups"]
        W3 --> W4["fixups::fixup_checksum"]
        W4 --> W5["Output::finalize"]
    end

    A -.-> W1
    B -.-> W2
    C -.-> W3
    D -.-> W4
    E -.-> W5
```

Sources:
- `dotscope/src/cilassembly/writer/context.rs` [dotscope/src/cilassembly/writer/context.rs:1-169]()
- `dotscope/src/cilassembly/writer/output.rs` [dotscope/src/cilassembly/writer/output.rs:57-168]()

---

## 2. Metadata Heaps, Streaming, and Deduplication

ECMA-335 defines four metadata heaps: `#Strings`, `#Blob`, `#GUID`, and `#US` (User Strings) [dotscope/src/cilassembly/writer/heaps/mod.rs:8-13](). The writer provides streaming heap implementations that iterate over input records without intermediate buffering, applying modifications, appends, and content-hash deduplication [dotscope/src/cilassembly/writer/heaps/mod.rs:17-30]().

Heap offsets can shift during rebuilding (e.g., when duplicates are removed or strings are added). The writer pre-computes heap offsets and records mapping translations in `HeapRemapping` [dotscope/src/cilassembly/writer/heaps/mod.rs:56-74](). These remappings are subsequently used to patch metadata table references and IL instruction operands before final serialization.

```mermaid
title "Heap Streaming and Remapping Architecture"

graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        HS1["Source Heaps"] --> HS2["Streaming & Deduplication"]
        HS2 --> HS3["Offset Translation"]
        HS3 --> HS4["Table Row Patching"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        H1["CilAssemblyView"] --> H2["precompute_heap_offsets"]
        H2 --> H3["HeapRemapping"]
        H3 --> H4["patch_row_heap_refs"]
        H3 --> H5["streaming::stream_strings_heap"]
    end

    HS1 -.-> H1
    HS2 -.-> H5
    HS3 -.-> H3
    HS4 -.-> H4
```

Sources:
- `dotscope/src/cilassembly/writer/heaps/mod.rs` [dotscope/src/cilassembly/writer/heaps/mod.rs:1-191]()

---

## 3. Field Data and Placeholder RVAs

Methods and fields modified or generated during static analysis or deobfuscation do not initially possess valid file RVAs. Instead, they are assigned placeholder RVAs at or above `PLACEHOLDER_RVA_THRESHOLD` (`0xF000_0000`) [dotscope/src/cilassembly/cleanup/utils.rs:18-20](). 

When writing field initialization data (`FieldRVA`), the writer aggregates original entries from the PE image and newly introduced field data from `AssemblyChanges` [dotscope/src/cilassembly/writer/fields.rs:52-70](). 

```mermaid
title "Placeholder RVA Resolution and Field Data Flow"

graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        P1["Identify Field or Method"] --> P2["Check Placeholder Threshold"]
        P2 --> P3["Resolve Buffer from Changes"]
        P3 --> P4["Calculate Extent via Signatures"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        F1["utils::PLACEHOLDER_RVA_THRESHOLD"] --> F2["utils::with_method_body"]
        F2 --> F3["AssemblyChanges::get_method_body"]
        F1 --> F4["fields::collect_field_data"]
        F4 --> F5["fields::calculate_field_size"]
    end

    P1 -.-> F1
    P2 -.-> F2
    P3 -.-> F3
    P4 -.-> F5
```

Field sizes are determined dynamically by parsing field signatures (`TypeSignature`) and consulting the `ClassLayout` table for explicit value type size specifications [dotscope/src/cilassembly/writer/fields.rs:76-153]().

Sources:
- `dotscope/src/cilassembly/cleanup/utils.rs` [dotscope/src/cilassembly/cleanup/utils.rs:18-97]()
- `dotscope/src/cilassembly/writer/fields.rs` [dotscope/src/cilassembly/writer/fields.rs:51-182]()

---

## 4. Header Fixups, COR20, and Data Directories

Because headers contain sizes, RVAs, and file offsets that depend on the complete serialized size of all sections and metadata structures, a dedicated fixup pass runs as the final step before checksum calculation [dotscope/src/cilassembly/writer/fixups.rs:1-116]().

`apply_all_fixups()` executes the following updates sequentially:
1. **DOS Header**: Patches `e_lfanew` at offset `0x3C` with the exact file offset of the PE signature [dotscope/src/cilassembly/writer/fixups.rs:91-98]().
2. **Optional Header**: Updates `SizeOfCode`, `SizeOfImage`, `SizeOfHeaders`, and the entry point RVA [dotscope/src/cilassembly/writer/fixups.rs:118-176]().
3. **Section Table**: Rebuilds section headers with final file offsets, raw sizes, and virtual sizes [dotscope/src/cilassembly/writer/fixups.rs:102]().
4. **COR20 Header**: Patches the .NET runtime header location, metadata directory RVA, and flags [dotscope/src/cilassembly/writer/fixups.rs:103]().
5. **Data Directories**: Fixes entry points for imports, exports, CLI header, and bound IAT tables [dotscope/src/cilassembly/writer/fixups.rs:104]().
6. **Stripped Regions**: Zeroes out obsolete debug directories or certificate tables to ensure clean compression [dotscope/src/cilassembly/writer/fixups.rs:106-107]().

Sources:
- `dotscope/src/cilassembly/writer/fixups.rs` [dotscope/src/cilassembly/writer/fixups.rs:1-176]()

---

## 5. PE Checksum Calculation

The final step in assembly generation is computing and writing the PE file checksum (`fixup_checksum`) [dotscope/src/cilassembly/writer/fixups.rs:112](). 

The PE checksum algorithm operates as follows:
- The file is treated as a sequence of 16-bit words.
- A 32-bit summation accumulates all words, with carry bits added back into the lower 16 bits.
- The 4-byte checksum field itself (located at offset 64 within the Optional Header) is treated as zero during the summation.
- After summing all words, the total file size in bytes is added to the 32-bit sum.

Sources:
- `dotscope/src/cilassembly/writer/fixups.rs` [dotscope/src/cilassembly/writer/fixups.rs:45-50]()

---

# Page: CLI and Tooling

# CLI and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope-cli/src/output.rs](dotscope-cli/src/output.rs)

</details>



## Purpose and Scope

The CLI and tooling layer of `dotscope` centers around `dotscope-cli`, a command-line interface application designed to inspect, analyze, disassemble, validate, and deobfuscate .NET PE assemblies. It acts as the primary user-facing tool for interacting with the core parsing, analysis, and deobfuscation engines. 

This page serves as a high-level overview of the CLI command structure and the underlying formatting infrastructure. For granular details, refer to the following child pages:
- For command arguments, subcommands, and execution flows, see [dotscope-cli Commands](#8.1).
- For terminal rendering, tabular layouts, and entity formatting rules, see [Formatting and Display Layer](#8.2).

```mermaid
graph TD
    User["UserCommandInput"] --> CLI["dotscope-cli Entrypoint"]
    CLI --> OutputLayer["dotscope-cli/src/output.rs"]
    OutputLayer --> TabWriter["TabWriter"]
    OutputLayer --> FormatHex["format_hex_dump"]

    subgraph "CLI Layer"
    CLI
    OutputLayer
    TabWriter
    FormatHex
    end
```
Sources: [dotscope-cli/src/output.rs:7-128]()

---

## 8.1. dotscope-cli Commands

The `dotscope-cli` crate exposes a comprehensive suite of subcommands for querying assembly metadata and executing heavy analysis passes. These include basic inspection commands (`info`, `tables`, `heaps`, `types`, `methods`, `imports/exports`), deep analysis commands (`disasm`, `cfg`, `ssa`, `callgraph`), and transformation pipelines (`validate`, `detect`, `deobfuscate`). 

Command outputs support dual formats: human-readable terminal output and structured JSON payloads enabled via global configuration flags [dotscope-cli/src/output.rs:7-19](). For details on individual command flags, error handling, and invocation patterns, see [dotscope-cli Commands](#8.1).

```mermaid
graph TD
    CLI_Main["dotscope-cli Main"] --> InspectionCmds["Inspection Commands (info, tables, types)"]
    CLI_Main --> AnalysisCmds["Analysis Commands (disasm, cfg, ssa)"]
    CLI_Main --> DeobfCmds["Transformation Commands (detect, deobfuscate)"]
    InspectionCmds --> OutputHandler["print_output (dotscope-cli/src/output.rs)"]
    AnalysisCmds --> OutputHandler
    DeobfCmds --> OutputHandler
```
Sources: [dotscope-cli/src/output.rs:7-19]()

---

## 8.2. Formatting and Display Layer

To present complex .NET constructs clearly in the terminal, `dotscope-cli` utilizes a dedicated formatting and display module. This layer handles token rendering, type signatures, method bodies, attributes, exception clauses, and raw binary views.

Tabular data is formatted dynamically using `comfy-table` wrappers implemented by `TabWriter` [dotscope-cli/src/output.rs:64-128](), ensuring column alignment and clean terminal presentation without unnecessary borders. Binary structures can similarly be inspected using hex dump utilities like `format_hex_dump` [dotscope-cli/src/output.rs:29-58](). For complete details on how tokens, signatures, and types are styled, see [Formatting and Display Layer](#8.2).

```mermaid
graph TD
    DataModel["DotNet Entity Model"] --> DisplayLayer["Formatting Layer"]
    DisplayLayer --> TabWriterStruct["TabWriter (dotscope-cli/src/output.rs)"]
    DisplayLayer --> HexDump["format_hex_dump (dotscope-cli/src/output.rs)"]
    TabWriterStruct --> Stdout["Terminal Output"]
    HexDump --> Stdout
```
Sources: [dotscope-cli/src/output.rs:29-128]()

---

# Page: dotscope-cli Commands

# dotscope-cli Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope-cli/src/commands/disasm/mod.rs](dotscope-cli/src/commands/disasm/mod.rs)
- [dotscope-cli/src/commands/heaps.rs](dotscope-cli/src/commands/heaps.rs)
- [dotscope-cli/src/commands/tables.rs](dotscope-cli/src/commands/tables.rs)
- [dotscope-cli/src/commands/types.rs](dotscope-cli/src/commands/types.rs)
- [dotscope-cli/src/main.rs](dotscope-cli/src/main.rs)
- [dotscope-cli/src/output.rs](dotscope-cli/src/output.rs)
- [dotscope/examples/modify.rs](dotscope/examples/modify.rs)
- [dotscope/src/formatting/assembly.rs](dotscope/src/formatting/assembly.rs)
- [dotscope/src/formatting/attributes.rs](dotscope/src/formatting/attributes.rs)
- [dotscope/src/formatting/events.rs](dotscope/src/formatting/events.rs)
- [dotscope/src/formatting/exceptions.rs](dotscope/src/formatting/exceptions.rs)
- [dotscope/src/formatting/fields.rs](dotscope/src/formatting/fields.rs)
- [dotscope/src/formatting/generics.rs](dotscope/src/formatting/generics.rs)

</details>



This page covers the command-line interface (CLI) surface of `dotscope-cli`, which exposes parsing, inspection, analysis, disassembly, detection, and deobfuscation features through a structured command-line interface. Commands operate on .NET assemblies, leveraging the underlying `dotscope` library to query metadata tables, inspect heaps, manipulate control flow graphs (CFGs), execute SSA conversions, and run deobfuscation pipelines.

---

## 1. Architecture and Command Dispatch

The entry point for the CLI is defined in `dotscope-cli/src/main.rs`, which uses `clap` for command-line parsing (`Cli`, `Command`) [dotscope-cli/src/main.rs:5-7]() and sets up a global signal handler for cancellation (`ctrlc`) [dotscope-cli/src/main.rs:10-14](). Depending on the subcommand specified, execution is dispatched to specific modules under `dotscope-cli/src/commands/` [dotscope-cli/src/main.rs:35-143]().

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        Main["main() - dotscope-cli/src/main.rs"]
        Parser["Cli::parse() - clap"]
    end

    subgraph "Command Dispatch"
        InfoCmd["Command::Info -> commands::info::run"]
        TableCmd["Command::Tables -> commands::tables::run"]
        HeapCmd["Command::Heaps -> commands::heaps::run"]
        TypeCmd["Command::Types -> commands::types::run"]
        DisasmCmd["Command::Disasm -> commands::disasm::run"]
        DeobfCmd["Command::Deobfuscate -> commands::deobfuscate::run"]
    end

    Main --> Parser
    Parser --> InfoCmd
    Parser --> TableCmd
    Parser --> HeapCmd
    Parser --> TypeCmd
    Parser --> DisasmCmd
    Parser --> DeobfCmd

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

**Sources:** [dotscope-cli/src/main.rs:1-144]()

---

## 2. Output Formatting and Serialization Layer

The CLI supports dual output modes across all inspection commands: human-readable tabular/structured text or structured JSON via the `--json` flag [dotscope-cli/src/output.rs:6-19](). 

### Key Components

- **`print_output`**: Serializes data structures to pretty-printed JSON if `opts.json` is enabled; otherwise invokes a human-readable display closure [dotscope-cli/src/output.rs:7-19]().
- **`TabWriter`**: A dynamically-sized table formatter backed by `comfy-table` configured with `presets::NOTHING` and dynamic content arrangement [dotscope-cli/src/output.rs:64-77](). It handles column alignments (`Align::Left`, `Align::Right`) and automatic padding [dotscope-cli/src/output.rs:86-96]().
- **`format_hex_dump`**: Formats binary blobs into 16-byte rows with hex values and an ASCII side panel [dotscope-cli/src/output.rs:28-58]().

```mermaid
graph TD
    subgraph "Output Pipeline"
        Data["Serialize/Inspect Data"]
        CheckJson{{"opts.json enabled?"}}
        JsonOut["serde_json::to_string_pretty()"]
        DisplayFn["display_fn() closure"]
        TabW["TabWriter - comfty-table"]
        Stdout["Stdout / Terminal"]
    end

    Data --> CheckJson
    CheckJson -- Yes --> JsonOut --> Stdout
    CheckJson -- No --> DisplayFn --> TabW --> Stdout

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

**Sources:** [dotscope-cli/src/output.rs:1-128]()

---

## 3. Inspection and Query Commands

### Tables (`tables`)
The `tables` command inspects ECMA-335 metadata tables [dotscope-cli/src/commands/tables.rs:80-142](). When invoked without a filter, it produces a summary of all table row counts using `TablesHeader::table_summary()` [dotscope-cli/src/commands/tables.rs:83-87, 124-140](). When a table name is specified (e.g., `typedef`, `methoddef`, `constant`), it prints detailed column-aligned rows resolving heap references (`#Strings`, `#Blob`, `#GUID`) [dotscope-cli/src/commands/tables.rs:93-122, 144-186]().

### Heaps (`heaps`)
The `heaps` command inspects the raw metadata heaps: `#Strings`, `#US` (User Strings), `#GUID`, and `#Blob` [dotscope-cli/src/commands/heaps.rs:78-109](). Offsets can be provided in hexadecimal (`0x...`) or decimal format [dotscope-cli/src/commands/heaps.rs:111-124]. Specific entries can be queried using `--heap <name> --offset <off>` [dotscope-cli/src/commands/heaps.rs:84-86], or dumped entirely [dotscope-cli/src/commands/heaps.rs:96, 98, 100, 102].

### Types (`types`)
The `types` command queries defined types within the assembly using `assembly.query_types()` [dotscope-cli/src/commands/types.rs:33](). Filters include namespace filtering (`--namespace`) and public visibility filtering (`--public-only`) [dotscope-cli/src/commands/types.rs:35-41](). Output includes tokens, visibility, kind (`CilFlavor`), and fully qualified names [dotscope-cli/src/commands/types.rs:43-58]().

**Sources:** [dotscope-cli/src/commands/tables.rs:1-186](), [dotscope-cli/src/commands/heaps.rs:1-124](), [dotscope-cli/src/commands/types.rs:1-84]()

---

## 4. Disassembly, CFG, and SSA Commands

### Disassembly (`disasm`)
The `disasm` command formats methods or types using `IlFormatter` [dotscope-cli/src/commands/disasm/mod.rs:42](). It supports filters for methods [dotscope-cli/src/commands/disasm/mod.rs:49-55] and types [dotscope-cli/src/commands/disasm/mod.rs:57-64], byte emission, token display, RVA offsets, and optional pre-processing via the `DeobfuscationEngine` when `--deobfuscate` is passed [dotscope-cli/src/commands/disasm/mod.rs:30-40].

### Control Flow Graphs (`cfg`) and SSA (`ssa`)
- **`cfg`**: Constructs and renders basic block control flow graphs for targeted methods, supporting multiple export formats (e.g., Dot/Graphviz, text).
- **`ssa`**: Lifts method bodies into Single Static Assignment (SSA) form via `SsaConverter`, displaying φ-nodes, variable types, and value number mappings.
- **`callgraph`**: Generates call graph hierarchies starting from root methods up to a specified recursion depth.

**Sources:** [dotscope-cli/src/main.rs:80-97](), [dotscope-cli/src/commands/disasm/mod.rs:1-71]()

---

## 5. Security, Detection, and Deobfuscation Commands

### Validation (`validate`)
Performs structural and constraint checks on the loaded assembly using validation presets (analysis vs strict levels), reporting rule violations and structural discrepancies.

### Detection (`detect`)
Runs assembly fingerprinting and obfuscator detection heuristics, identifying protection families such as ConfuserEx, .NET Reactor, BitMono, and Obfuscar, with optional recursive container scanning (`--recursive`) [dotscope-cli/src/main.rs:112]().

### Deobfuscation (`deobfuscate`)
Executes the multi-phase deobfuscation engine pipeline (`DeobfuscationEngine`) [dotscope-cli/src/main.rs:113-142](). Configurable options include iteration limits, instruction bounds, cleanup skipping (`--no-cleanup`), aggressive mode, detailed diagnostic logging, report generation, and optional AI-assisted symbol renaming (`--rename-ai`, gated behind the `smart-rename` cargo feature) [dotscope-cli/src/main.rs:124-140]().

**Sources:** [dotscope-cli/src/main.rs:37, 112-142]()

---

# Page: Formatting and Display Layer

# Formatting and Display Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope-cli/src/commands/disasm/mod.rs](dotscope-cli/src/commands/disasm/mod.rs)
- [dotscope-cli/src/main.rs](dotscope-cli/src/main.rs)
- [dotscope/src/formatting/assembly.rs](dotscope/src/formatting/assembly.rs)
- [dotscope/src/formatting/attributes.rs](dotscope/src/formatting/attributes.rs)
- [dotscope/src/formatting/events.rs](dotscope/src/formatting/events.rs)
- [dotscope/src/formatting/exceptions.rs](dotscope/src/formatting/exceptions.rs)
- [dotscope/src/formatting/fields.rs](dotscope/src/formatting/fields.rs)
- [dotscope/src/formatting/generics.rs](dotscope/src/formatting/generics.rs)
- [dotscope/src/formatting/helpers.rs](dotscope/src/formatting/helpers.rs)
- [dotscope/src/formatting/method_body.rs](dotscope/src/formatting/method_body.rs)
- [dotscope/src/formatting/mod.rs](dotscope/src/formatting/mod.rs)
- [dotscope/src/formatting/tokens.rs](dotscope/src/formatting/tokens.rs)
- [dotscope/src/formatting/types.rs](dotscope/src/formatting/types.rs)

</details>



## Purpose and Scope

The formatting and display layer provides an ILDasm/ILAsm-compatible CIL (Common Intermediate Language) disassembly and rendering engine. Its primary role is to consume .NET assembly metadata structures (`CilObject`) and emit human-readable text representations suitable for round-trip assembly (`ilasm`) or developer inspection. 

This module powers both the `dotscope-cli` disassembly commands (`disasm`) and external API clients. It handles structural directives (assemblies, modules, classes, fields, events), code bodies (`.maxstack`, `.locals`, IL instruction streams with interleaved exception blocks), metadata token resolution, generic parameters, constraints, custom attributes, and identifier escaping against ILAsm reserved keywords.

Sources: `dotscope/src/formatting/mod.rs:1-20`, `dotscope-cli/src/commands/disasm/mod.rs:1-20` [dotscope/src/formatting/mod.rs:1-20](), [dotscope-cli/src/commands/disasm/mod.rs:1-20]()

---

## Core Architecture and Data Flow

The core entry point for rendering is `IlFormatter`, configured via `FormatterOptions` [dotscope/src/formatting/mod.rs:55-99](). `FormatterOptions` exposes toggles for emitting instruction byte dumps (`--bytes`), metadata token comments (`--tokens`), offset labels (`IL_XXXX`), assembly-qualified names, and security/custom attribute blocks [dotscope/src/formatting/mod.rs:57-74]().

```mermaid
graph TD
    sub5["User Code / CLI"] -->|"CilObject, FormatterOptions"| sub4[IlFormatter]
    sub4 -->|"format_assembly"| sub3["assembly.rs / types.rs / resources.rs"]
    sub3 -->|"format_type"| sub2["fields.rs / events.rs / generics.rs / attributes.rs"]
    sub3 -->|"format_method"| sub1["method_body.rs"]
    sub1 -->|"resolve_token"| sub0["tokens.rs / helpers.rs"]
    sub0 -->|"ILAsm Stream"| output["Writer (io::Write)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: `IlFormatter` control and data flow from high-level assembly structures down to raw ILAsm text emission.*

Sources: `dotscope/src/formatting/mod.rs:55-152` [dotscope/src/formatting/mod.rs:55-152]()

---

## Directive and Structure Formatting

The formatter translates metadata tables into hierarchical ILAsm blocks. 

### Assembly and Module Headers
`assembly::format_header` emits assembly metadata (`.assembly`, `.hash algorithm`, `.ver`, architecture flags, public keys), module references (`.module`), corflags (`.corflags`), and PE optional header directives (`.imagebase`, `.file alignment`, `.stackreserve`, `.subsystem`) [dotscope/src/formatting/assembly.rs:47-100](). Referenced external assemblies and native modules are emitted via `.assembly extern` and `.module extern` blocks [dotscope/src/formatting/assembly.rs:111-172]().

### Types and Classes
`types::format_type_begin` constructs `.class` headers, managing visibility (`public`, `private`, nested variants), layout modes (`auto`, `sequential`, `explicit`), string formats (`ansi`, `unicode`, `autochar`), and semantic attributes (`interface`, `abstract`, `sealed`, `beforefieldinit`, `serializable`) [dotscope/src/formatting/types.rs:25-150](). Explicit layout types also emit `.pack` and `.size` directives [dotscope/src/formatting/types.rs:138-147]().

### Fields and Events
* `fields::format_fields` renders `.field` entries, including explicit layout offsets `[N]`, access flags, modifier flags (`static`, `initonly`, `literal`, `notserialized`), marshalling info, type signatures, names, RVA data references (`at D_XXXXXXXX`), and default values [dotscope/src/formatting/fields.rs:26-107]().
* `events::format_events` formats `.event` blocks containing delegate types, accessor methods (`.addon`, `.removeon`, `.fire`, `.other`), and custom attributes [dotscope/src/formatting/events.rs:23-86]().

Sources: `dotscope/src/formatting/assembly.rs:47-172]`, `dotscope/src/formatting/types.rs:25-150`, `dotscope/src/formatting/fields.rs:26-107`, `dotscope/src/formatting/events.rs:23-86` [dotscope/src/formatting/assembly.rs:47-172](), [dotscope/src/formatting/types.rs:25-150](), [dotscope/src/formatting/fields.rs:26-107](), [dotscope/src/formatting/events.rs:23-86]()

---

## Method Bodies and Exception Handling

Method interiors are formatted by `method_body::format_method_body`, which emits RVA/code size comments, `.maxstack`, local variable declarations, and instruction streams with interwoven exception handler blocks [dotscope/src/formatting/method_body.rs:27-100]().

```mermaid
graph TD
    sub1["format_method_body"] -->|"Code Size / RVA"| sub2[".maxstack Directive"]
    sub2 --> sub3["format_locals (.locals init)"]
    sub3 --> sub4["ExceptionBlockLayout Construction"]
    sub4 --> sub5["Instruction Loop & Offset Calculation"]
    sub5 --> sub6["Interleave .try / catch / finally Events"]
    sub6 --> sub7["format_instruction (Opcode + Operands)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Method body formatting pipeline showing exception block interleaving and local variable resolution.*

### Local Variables
`format_locals` inspects local variable signatures, reading raw blobs from the `StandAloneSig` table (`StandAloneSigRaw`) to preserve original `TypeDef`/`TypeRef` tokens and nested type names [dotscope/src/formatting/method_body.rs:130-177](). Variables are emitted as `[index] type&? V_index` [dotscope/src/formatting/method_body.rs:177]().

### Exception Handling Blocks
`ExceptionBlockLayout` maps exception handlers across instruction offsets, dynamically emitting block entry and exit markers (`.try`, `catch`, `finally`, `fault`, `filter`) and adjusting indentation depth [dotscope/src/formatting/method_body.rs:57-94]().

Sources: `dotscope/src/formatting/method_body.rs:27-177]` [dotscope/src/formatting/method_body.rs:27-177]()

---

## Metadata Token Resolution and Identifier Quoting

Metadata tokens embedded within CIL instructions or attributes are resolved via `tokens::resolve_token` [dotscope/src/formatting/tokens.rs:27-122]().

```mermaid
graph TD
    tok[Token Input] -->|"0x06 MethodDef"| mdef["format_methoddef_ref"]
    tok -->|"0x0A MemberRef"| mref["format_memberref"]
    tok -->|"0x01/0x02 TypeRef/TypeDef"| tref["assembly_scoped_name"]
    tok -->|"0x04 Field"| fref["Field Signature + Declaring Type"]
    tok -->|"0x1B TypeSpec"| tspec["format_typespec_from_blob"]
    tok -->|"0x2B MethodSpec"| mspec["format_methodspec"]
    tok -->|"0x70 UserString"| ustr["Escaped String Literal"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Metadata token resolution mapping table tags to specialized signature formatters.*

### Identifier Quoting and Reserved Words
To prevent parsing ambiguities in the ILAsm assembler, `helpers::quote_identifier` checks identifiers against `ILASM_RESERVED`, a lazy-initialized set containing all CIL instruction mnemonics and grammar keywords sourced from `il_kywd.h` [dotscope/src/formatting/helpers.rs:31-57](). Identifiers colliding with reserved terms are automatically single-quoted.

Sources: `dotscope/src/formatting/tokens.rs:27-122`, `dotscope/src/formatting/helpers.rs:31-57` [dotscope/src/formatting/tokens.rs:27-122](), [dotscope/src/formatting/helpers.rs:31-57]()

---

## CLI Integration

The formatting layer is integrated into `dotscope-cli` through the `disasm` command module [dotscope-cli/src/commands/disasm/mod.rs:21-71](). The command loads the assembly (optionally passing it through the `DeobfuscationEngine`), initializes `IlFormatter` with user-supplied CLI flags mapped to `DisasmOptions`, and dispatches formatting targets for filtered methods, types, or whole assemblies [dotscope-cli/src/commands/disasm/mod.rs:28-67]().

Sources: `dotscope-cli/src/commands/disasm/mod.rs:21-71` [dotscope-cli/src/commands/disasm/mod.rs:21-71]()

---

# Page: Testing, Fuzzing and CI

# Testing, Fuzzing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/maintenance.yml](.github/workflows/maintenance.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page provides an overview of the quality infrastructure, verification pipelines, fuzzing targets, and continuous integration (CI) automation for `dotscope`. The quality framework is designed to ensure robust parsing, safe emulation, and reliable deobfuscation of complex .NET/ECMA-335 assemblies across multiple platforms.

For detailed technical documentation on specific testing and CI mechanisms, refer to the child pages:
- [Test Suites and Sample Corpus](#9.1)
- [Fuzzing and Hardening](#9.2)
- [CI, Release and Repository Automation](#9.3)

---

```mermaid
graph TD
    subgraph NaturalLanguage["Pipeline Overview"]
        PR["Pull Request / Push"] --> Check["Cross-Platform CI Check"]
        PR --> Fuzz["Quick Fuzzing Target Execution"]
        Release["GitHub Release Published"] --> ReleasePipeline["Release & Publish Workflow"]
    end

    subgraph CodeEntitySpace["Code & Workflow Entities"]
        Check --> CIYaml[".github/workflows/ci.yml"]
        Fuzz --> FuzzTargets["dotscope/fuzz targets"]
        ReleasePipeline --> ReleaseYaml[".github/workflows/release.yml"]
        Maintenance --> MaintYaml[".github/workflows/maintenance.yml"]
    end

    style NaturalLanguage fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/ci.yml:1-193](), [.github/workflows/release.yml:1-217](), [.github/workflows/maintenance.yml:1-193]()

---

## 9.1. Test Suites and Sample Corpus

The test infrastructure validates core parsing layers, static analysis, transformation accuracy, and deobfuscation routines against known obfuscator families and edge cases. Integration tests exercise end-to-end workflows from raw PE files to modified assembly output, utilizing dedicated sample corpora to guard against regressions.

For a comprehensive guide to test suites, sample layouts, roundtrip verification, and in-crate test builders, see [Test Suites and Sample Corpus](#9.1).

Sources: [.github/workflows/ci.yml:95-106]()

---

## 9.2. Fuzzing and Hardening

To protect the parsing engine and emulator against malformed or malicious PE structures, `dotscope` incorporates a `cargo-fuzz` harness targeting core parsing boundaries such as object graphs, metadata signatures, custom attributes, method bodies, and emulation execution paths. Fuzzing targets are run continuously against regression corpora derived from crash artifacts.

For details on fuzz targets, corpus management, memory/time limits, and safety lints, see [Fuzzing and Hardening](#9.2).

Sources: [.github/workflows/ci.yml:141-193]()

---

## 9.3. CI, Release and Repository Automation

Repository automation is driven by GitHub Actions workflows that handle cross-platform checks, minimal-feature matrix testing, dependency auditing, performance benchmarking, and automated publishing to crates.io and GitHub Releases.

For information regarding workflow definitions, release verification steps, and contribution standards, see [CI, Release and Repository Automation](#9.3).

Sources: [.github/workflows/ci.yml:1-193](), [.github/workflows/release.yml:1-217](), [.github/workflows/maintenance.yml:1-193]()

---

# Page: Test Suites and Sample Corpus

# Test Suites and Sample Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/analysis/cfg/mod.rs](dotscope/src/analysis/cfg/mod.rs)
- [dotscope/src/metadata/exports/container.rs](dotscope/src/metadata/exports/container.rs)
- [dotscope/src/metadata/loader/mod.rs](dotscope/src/metadata/loader/mod.rs)
- [dotscope/src/test/builders/assembly.rs](dotscope/src/test/builders/assembly.rs)
- [dotscope/src/test/builders/types.rs](dotscope/src/test/builders/types.rs)
- [dotscope/src/test/helpers/dependencies.rs](dotscope/src/test/helpers/dependencies.rs)
- [dotscope/src/utils/decompress.rs](dotscope/src/utils/decompress.rs)
- [dotscope/src/utils/mod.rs](dotscope/src/utils/mod.rs)
- [dotscope/tests/bitmono.rs](dotscope/tests/bitmono.rs)
- [dotscope/tests/confuserex.rs](dotscope/tests/confuserex.rs)
- [dotscope/tests/jiejie.rs](dotscope/tests/jiejie.rs)
- [dotscope/tests/modify_roundtrips_method.rs](dotscope/tests/modify_roundtrips_method.rs)
- [dotscope/tests/netreactor.rs](dotscope/tests/netreactor.rs)
- [dotscope/tests/obfuscar.rs](dotscope/tests/obfuscar.rs)

</details>



This page details the testing infrastructure, integration test suites per obfuscator family, modification roundtrip tests, in-crate test builders, and the layout of the sample corpus within the `dotscope` codebase.

---

## 1. Overview of Test Architecture

The `dotscope` quality assurance framework combines unit tests, integration suites for specific obfuscator families, deterministic roundtrip modification validation, and custom in-crate test builders/helpers. All integration tests reside under the `dotscope/tests/` directory and leverage shared test harness frameworks (`dotscope/tests/common/`).

```mermaid
graph TD
    A["Test Suites Root tests/"] --> B["Obfuscator Integration Tests"]
    A --> C["Modification Roundtrip Tests"]
    A --> D["In-Crate Builders/Helpers"]
    
    B --> B1["ConfuserEx tests/confuserex.rs"]
    B --> B2["NetReactor tests/netreactor.rs"]
    B --> B3["BitMono tests/bitmono.rs"]
    B --> B4["Obfuscar tests/obfuscar.rs"]
    B --> B5["JIEJIE.NET tests/jiejie.rs"]
    
    C --> C1["Method Injection tests/modify_roundtrips_method.rs"]
    
    D --> D1["AssemblyRefBuilder dotscope/src/test/builders/assembly.rs"]
    D --> D2["Type System Builders"]
```

Sources: `dotscope/tests/netreactor.rs`, `dotscope/tests/bitmono.rs`, `dotscope/tests/modify_roundtrips_method.rs`, `dotscope/src/test/builders/assembly.rs`

---

## 2. Integration Tests per Obfuscator Family

Each major obfuscator family supported by `dotscope` has dedicated integration tests under `tests/`. These test suites run samples through a unified verification framework:
1. **Detection**: Verifies that the deobfuscation engine identifies the protection mechanisms accurately.
2. **Deobfuscation**: Executes the engine passes with cleanup enabled (`dotscope::deobfuscation::DeobfuscationEngine`).
3. **Removal & Verification**: Performs re-detection to confirm artifacts are removed, validates assembly structure (`dotscope::metadata::validation::ValidationConfig`), and checks semantic preservation against baseline originals.

### ConfuserEx Integration (`tests/confuserex.rs`)
Covers ConfuserEx v1.6.0 (`tests/samples/packers/confuserex/1.6.0`) across protection configurations including minimal markers, constant encryption, control flow, resource encryption, reference proxies, and anti-tamper.
- Cited file: `dotscope/tests/confuserex.rs:35-176`

### .NET Reactor Integration (`tests/netreactor.rs`)
Covers .NET Reactor v7.5.0 (`tests/samples/packers/netreactor/7.5.0`) validating protection stages:
- **Stage 1**: NecroBit method body encryption (`reactor_necrobit.exe`, `reactor_full`)
- **Stage 2**: Control flow opaque constants (`reactor_controlflow.exe`, `reactor_controlflow_max.exe`)
- **Stage 3 & 6/7**: Anti-tamper, AES string encryption, and resource encryption (`reactor_strings.exe`, `reactor_resources.exe`, `reactor_antitamp.exe`)
- Cited file: `dotscope/tests/netreactor.rs:47-174`

### BitMono Integration (`tests/bitmono.rs`)
Covers BitMono v0.39.0 (`tests/samples/packers/bitmono/0.39.0`) across PE-level corruption (BitDotNet, BitDecompiler) and reversible IL-level protections (StringsEncryption, CallToCalli, DotNetHook, UnmanagedString).
- Cited file: `dotscope/tests/bitmono.rs:47-182`

### Obfuscar & JIEJIE.NET Integration (`tests/obfuscar.rs`, `tests/jiejie.rs`)
- **Obfuscar v2.2.50** (`tests/samples/packers/obfuscar/2.2.50`): Validates string hiding (`<PrivateImplementationDetails>` helper types), parameter renaming, and unicode configurations. (See `dotscope/tests/obfuscar.rs:39-144`).
- **JIEJIE.NET** (`tests/samples/packers/jiejie/source`): Validates `Int32ValueContainer` integer constant hiding, high-strength string decryption, typeof encryption, and array initialization. (See `dotscope/tests/jiejie.rs:39-169`).

```mermaid
graph LR
    Sample["Sample Assembly File"] --> Det["1. Engine Detection"]
    Det --> Deob["2. Deobfuscation Engine Pass"]
    Deob --> PostDet["3. Re-Detection Verification"]
    PostDet --> Sem["4. Semantic Preservation Check"]
```

Sources: `dotscope/tests/netreactor.rs`, `dotscope/tests/bitmono.rs`, `dotscope/tests/confuserex.rs`, `dotscope/tests/obfuscar.rs`, `dotscope/tests/jiejie.rs`

---

## 3. Roundtrip Modification Tests

Modification roundtrip tests verify that mutating assemblies (injecting types, methods, or strings) produces valid, loadable, and structurally sound PE/ECMA-335 outputs.

```mermaid
sequenceDiagram
    participant Test as test_method_injection_roundtrip
    participant Asm as CilAssembly
    participant Builder as MethodBuilder
    participant Writer as PE Writer / to_memory()
    participant Target as CilObject (Reloaded)

    Test->>Asm: CilAssembly::from_path("tests/samples/mono_4.8/mscorlib.dll")
    Test->>Asm: assembly.userstring_add("Hello World...")
    Test->>Builder: MethodBuilder::new("TestInjectedMethod").build(&mut asm)
    Test->>Writer: assembly.to_memory()
    Writer->>Target: CilObject::from_mem(bytes)
    Test->>Target: verify_assembly_integrity() & verify_injected_method()
```

### Method Injection Roundtrip (`tests/modify_roundtrips_method.rs`)
Loads `tests/samples/mono_4.8/mscorlib.dll`, adds a user string placeholder via `assembly.userstring_add()`, builds an injected static method using `MethodBuilder`, serializes the modified assembly via `assembly.to_memory()`, and re-loads it with `CilObject::from_mem()` to verify bytecode correctness, table counts, and header validity.
- Cited files: `dotscope/tests/modify_roundtrips_method.rs:30-208`

Sources: `dotscope/tests/modify_roundtrips_method.rs`

---

## 4. In-Crate Test Builders and Helpers

To support unit tests and mock generation without requiring full binary parsing on disk, `dotscope` supplies fluent builders in `dotscope/src/test/`.

### `AssemblyRefBuilder` (`src/test/builders/assembly.rs`)
Allows construction of mock `AssemblyRef` instances with customizable RIDs, versions, cultures, hashes, and platform flags. It provides presets for .NET Framework and .NET Core references.
- `AssemblyRefBuilder::new()` [dotscope/src/test/builders/assembly.rs:30-42]()
- `AssemblyRefBuilder::dotnet_framework(name)` [dotscope/src/test/builders/assembly.rs:73-78]()
- `AssemblyRefBuilder::dotnet_core(name)` [dotscope/src/test/builders/assembly.rs:80-84]()
- `AssemblyRefBuilder::build()` [dotscope/src/test/builders/assembly.rs:85-105]()

Sources: `dotscope/src/test/builders/assembly.rs`

---

## 5. Tests and Samples Corpus Layout

The sample corpus layout under `tests/samples/` groups protected binaries by packer family, version, and protection type:

| Directory Path | Target / Obfuscator Family | Key Samples / Variants |
| :--- | :--- | :--- |
| `tests/samples/packers/confuserex/1.6.0/` | ConfuserEx 1.6.0 | `original.exe`, `mkaring_minimal.exe`, `mkaring_normal.exe`, `mkaring_constants.exe`, `mkaring_controlflow.exe`, `mkaring_resources.exe`, `mkaring_maximum.exe`, `mkaring_antitamper.exe` |
| `tests/samples/packers/netreactor/7.5.0/` | .NET Reactor 7.5.0 | `original.exe`, `reactor_necrobit.exe`, `reactor_strings.exe`, `reactor_controlflow.exe`, `reactor_controlflow_max.exe`, `reactor_resources.exe`, `reactor_antitamp.exe` |
| `tests/samples/packers/bitmono/0.39.0/` | BitMono 0.39.0 | `original.exe`, `bitmono_bitdotnet.exe`, `bitmono_bitdecompiler.exe`, `bitmono_packer.exe`, `bitmono_strings.exe`, `bitmono_calltocalli.exe` |
| `tests/samples/packers/obfuscar/2.2.50/` | Obfuscar 2.2.50 | `original.exe`, `obfuscar_default.exe`, `obfuscar_strings_only.exe`, `obfuscar_rename_only.exe`, `obfuscar_unicode.exe`, `obfuscar_maximum.exe` |
| `tests/samples/packers/jiejie/source/` | JIEJIE.NET | `original.exe`, `jiejie_strings_only.exe`, `jiejie_highstrings.exe`, `jiejie_controlflow_only.exe`, `jiejie_rename_only.exe` |
| `tests/samples/mono_4.8/` | .NET Framework 4.8 | `mscorlib.dll` (baseline assembly for injection & modification tests) |

Sources: `dotscope/tests/netreactor.rs`, `dotscope/tests/bitmono.rs`, `dotscope/tests/confuserex.rs`, `dotscope/tests/obfuscar.rs`, `dotscope/tests/jiejie.rs`, `dotscope/tests/modify_roundtrips_method.rs`

---

# Page: Fuzzing and Hardening

# Fuzzing and Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [dotscope/fuzz/Cargo.lock](dotscope/fuzz/Cargo.lock)
- [dotscope/fuzz/Cargo.toml](dotscope/fuzz/Cargo.toml)
- [dotscope/fuzz/fuzz_targets/assemblyview.rs](dotscope/fuzz/fuzz_targets/assemblyview.rs)
- [dotscope/fuzz/fuzz_targets/customattributes.rs](dotscope/fuzz/fuzz_targets/customattributes.rs)
- [dotscope/fuzz/fuzz_targets/emulation.rs](dotscope/fuzz/fuzz_targets/emulation.rs)
- [dotscope/fuzz/fuzz_targets/methodbody.rs](dotscope/fuzz/fuzz_targets/methodbody.rs)
- [dotscope/fuzz/fuzz_targets/signatures.rs](dotscope/fuzz/fuzz_targets/signatures.rs)
- [dotscope/src/utils/decompress.rs](dotscope/src/utils/decompress.rs)
- [dotscope/tests/netreactor.rs](dotscope/tests/netreactor.rs)

</details>



## Purpose and Scope

This page details the quality assurance, security engineering, and hardening infrastructure of `dotscope`. Because `dotscope` processes potentially untrusted, obfuscated, and maliciously crafted .NET assemblies (`.exe`/`.dll`), robustness against malformed headers, recursive parsing stack overflows, and denial-of-service (DoS) attacks is paramount. 

The security architecture combines memory-safe Rust implementations, strict compiler and Clippy lints, comprehensive `cargo-fuzz` targets across six parsing and execution layers, regression corpora, and active emulation resource limits.

Sources: `[SECURITY.md:61-114]`, `[dotscope/fuzz/Cargo.toml:1-62]()`

---

## Cargo-Fuzz Targets and Architecture

The fuzzing harness resides in the `dotscope/fuzz` sub-crate and is driven via `libfuzzer-sys`. Six dedicated fuzz targets exercise distinct parsing and execution tiers, ensuring that untrusted input cannot trigger panics, out-of-bounds index operations, or recursive stack exhaustion.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FT1["Assembly View Fuzzer"]
        FT2["CIL Object Fuzzer"]
        FT3["Signature Blob Fuzzer"]
        FT4["Custom Attributes Fuzzer"]
        FT5["Method Body & IL Fuzzer"]
        FT6["Emulation Engine Fuzzer"]
    end

    subgraph "CodeEntitySpace"
        AV["CilAssemblyView::from_mem\ndotscope/fuzz/fuzz_targets/assemblyview.rs:17"]
        CO["CilObject::from_mem\ndotscope/fuzz/fuzz_targets/cilobject.rs"]
        SIG["parse_method_signature\ndotscope/fuzz/fuzz_targets/signatures.rs:23"]
        CA["parse_custom_attribute_data\ndotscope/fuzz/fuzz_targets/customattributes.rs:21"]
        MB["MethodBody::from & decode_blocks\ndotscope/fuzz/fuzz_targets/methodbody.rs:26-31"]
        EM["ProcessBuilder & execute_method\ndotscope/fuzz/fuzz_targets/emulation.rs:62-76"]
    end

    FT1 --> AV
    FT2 --> CO
    FT3 --> SIG
    FT4 --> CA
    FT5 --> MB
    FT6 --> EM

    style FT1 fill:#fff,stroke:#333,stroke-width:2px
    style FT2 fill:#fff,stroke:#333,stroke-width:2px
    style FT3 fill:#fff,stroke:#333,stroke-width:2px
    style FT4 fill:#fff,stroke:#333,stroke-width:2px
    style FT5 fill:#fff,stroke:#333,stroke-width:2px
    style FT6 fill:#fff,stroke:#333,stroke-width:2px
    style AV fill:#fff,stroke:#333,stroke-width:2px
    style CO fill:#fff,stroke:#333,stroke-width:2px
    style SIG fill:#fff,stroke:#333,stroke-width:2px
    style CA fill:#fff,stroke:#333,stroke-width:2px
    style MB fill:#fff,stroke:#333,stroke-width:2px
    style EM fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[dotscope/fuzz/fuzz_targets/assemblyview.rs:1-18]()`, `[dotscope/fuzz/fuzz_targets/signatures.rs:1-29]()`, `[dotscope/fuzz/fuzz_targets/customattributes.rs:1-22]()`, `[dotscope/fuzz/fuzz_targets/methodbody.rs:1-33]()`, `[dotscope/fuzz/fuzz_targets/emulation.rs:1-78]()`, `[SECURITY.md:67-69]()`

### Fuzz Target Breakdown

1. **`assemblyview`**: Exercises raw PE header parsing, CLI directory discovery, and metadata stream slicing (`#Strings`, `#Blob`, `#GUID`, `#US`).
   - Implementation: `[dotscope/fuzz/fuzz_targets/assemblyview.rs:1-18]()`
2. **`cilobject`**: Fuzzes the complete object graph construction and metadata table loading from raw bytes.
3. **`signatures`**: Feeds arbitrary bytes into all six signature parsers (`parse_method_signature`, `parse_field_signature`, `parse_property_signature`, `parse_local_var_signature`, `parse_type_spec_signature`, `parse_method_spec_signature`) simultaneously to guard against recursive stack overflows in type trees and drop glue.
   - Implementation: `[dotscope/fuzz/fuzz_targets/signatures.rs:1-29]()`
4. **`customattributes`**: Fuzzes the tag-driven custom attribute value blob parser without preset constructor parameters, targeting raw element-type decoding vulnerability surfaces.
   - Implementation: `[dotscope/fuzz/fuzz_targets/customattributes.rs:1-22]()`
5. **`methodbody`**: Tests tiny/fat method body header parsing and linear CIL basic block decoding (`decode_blocks`), ensuring that hostile header size nibbles cannot cause out-of-bounds memory inspection.
   - Implementation: `[dotscope/fuzz/fuzz_targets/methodbody.rs:1-33]()`
6. **`emulation`**: Executes attacker-controlled CIL instructions within the interpreter under tight instruction, call-depth, and timeout bounds.
   - Implementation: `[dotscope/fuzz/fuzz_targets/emulation.rs:1-78]()`

---

## Decompression Bomb Limits and Defenses

Obfuscators commonly embed compressed payloads (using LZMA or Deflate) that expand at runtime during string or resource decryption. Malformed or hostile inputs can specify massive uncompressed sizes or exhibit high expansion ratios (exceeding 1000:1) to trigger host out-of-memory (OOM) conditions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        IP["Compressed Payload"]
        LD["Header Layout Check\n5-byte props + 4/8-byte size"]
        LW["LimitedWriter Sink\nEnforces byte ceiling during decode"]
        OUT["Safe Decompressed Output"]
    end

    subgraph "CodeEntitySpace"
        FUN["dotscope::utils::decompress\ndotscope/src/utils/decompress.rs:1-25"]
        VAL["valid_lzma_props\ndotscope/src/utils/decompress.rs:127-144"]
        LWR["LimitedWriter::write\ndotscope/src/utils/decompress.rs:106-116"]
        MAX["MAX_DECOMPRESSED_BYTES\ndotscope/src/utils/decompress.rs:78"]
    end

    IP --> FUN
    FUN --> VAL
    VAL --> LWR
    LWR --> MAX
    LWR --> OUT

    style IP fill:#fff,stroke:#333,stroke-width:2px
    style LD fill:#fff,stroke:#333,stroke-width:2px
    style LW fill:#fff,stroke:#333,stroke-width:2px
    style OUT fill:#fff,stroke:#333,stroke-width:2px
    style FUN fill:#fff,stroke:#333,stroke-width:2px
    style VAL fill:#fff,stroke:#333,stroke-width:2px
    style LWR fill:#fff,stroke:#333,stroke-width:2px
    style MAX fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[dotscope/src/utils/decompress.rs:1-162]()`

### Decompression Guard Mechanisms

- **Strict Upper Bounds**: The constant `MAX_DECOMPRESSED_BYTES` establishes an absolute ceiling of `512 MB` on all decompressed outputs, rejecting inflated length headers before memory is committed.
  - Definition: `[dotscope/src/utils/decompress.rs:78-78]()`
- **`LimitedWriter` Sink**: Because the LZMA decoder writes into a sink rather than being read from via `std::io::Read::take`, `LimitedWriter` monitors buffer growth *during* decoding. If the accumulated length exceeds the limit, it immediately returns an `io::Error`.
  - Implementation: `[dotscope/src/utils/decompress.rs:101-121]()`
- **Header Validation**: Supports both ConfuserEx layout variants (5 property bytes + 4-byte size vs. 5 property bytes + 8-byte size) while validating property byte ranges (`lc`/`lp`/`pb` triples) and dictionary sizes.
  - Layouts: `[dotscope/src/utils/decompress.rs:84-87]()`
  - Validation: `[dotscope/src/utils/decompress.rs:127-144]()`

---

## Strict Lints and Hardening Policies

To eliminate entire vulnerability classes (such as buffer overruns via indexing panics or arithmetic overflows), `dotscope` enforces strict Clippy lints across the library codebase.

| Lint Category | Denied Lints | Purpose |
|---------------|--------------|---------|
| **Panics & Expects** | `clippy::unwrap_used`, `clippy::expect_used`, `clippy::panic` | Prevents unhandled runtime panics on malformed metadata. |
| **Indexing** | `clippy::indexing_slicing` | Forbids raw indexing (`arr[i]`), forcing safe methods (`arr.get(i)`) with explicit error handling. |
| **Arithmetic** | `clippy::arithmetic_side_effects` | Prevents silent integer overflows/underflows in calculation-heavy parsing and RVA arithmetic. |
| **Slicing** | `clippy::string_slice` | Avoids unsafe string slicing that could split multibyte UTF-8 characters. |

Furthermore, the crate enforces `#![deny(unsafe_code)]`. Raw pointer manipulation and memory mapping are isolated behind vetted dependencies (`cowfile`) with exactly one targeted `unsafe` allow for the PE writer's memory-mapped output file generation.

Sources: `[SECURITY.md:97-100]`, `[SECURITY.md:111-113]`, `[dotscope/tests/netreactor.rs:1-8]()`

---

## Security Policy, Vulnerability Reporting, and Denial of Service Protections

### Security Policy & Version Support
`dotscope` is pre-1.0; breaking changes occur across minor releases, and security updates are provided exclusively for the latest minor version (`0.9.x`). Private vulnerability reporting is mandated via `admin@binflip.rs` or GitHub Security Advisories, following a coordinated disclosure timeline (48-hour initial response, 2-4 week fix development).

Sources: `[SECURITY.md:1-58]`

### Emulation Denial-of-Service Protections
When executing untrusted bytecode via the emulation engine, resource exhaustion is prevented via `EmulationLimits` enforced continuously during instruction dispatch:

| Limit Resource | Production Default |
|----------------|--------------------|
| `max_instructions` | 10,000,000 |
| `max_call_depth` | 1,000 |
| `max_heap_objects` | 100,000 |
| `max_heap_bytes` | 256 MB |
| `max_unmanaged_bytes` | 64 MB |
| `max_loaded_assemblies` | 64 |
| `max_loaded_assembly_bytes` | 32 MB |
| `timeout_ms` | 60,000 ms |

Wall-clock time and instruction counters are checked between instructions, ensuring infinite loops or recursive bombs terminate gracefully without locking the host process.

Sources: `[SECURITY.md:76-94]`

---

# Page: CI, Release and Repository Automation

# CI, Release and Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/maintenance.yml](.github/workflows/maintenance.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.llvm-cov.toml](.llvm-cov.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [codecov.yml](codecov.yml)

</details>



## Purpose and Scope

This page documents the repository automation infrastructure for `dotscope`, covering continuous integration (CI) workflows, release and publishing pipelines, dependency management, maintenance routines, multi-platform configurations (GitHub Actions and GitLab CI), and contributor workflows. The automation infrastructure enforces strict quality gates, including formatting checks, clippy lints, cross-platform compilation, security audits, fuzzing, and automated publishing to crates.io and GitHub Releases.

---

## GitHub Actions Continuous Integration (CI)

The primary CI pipeline is defined in `.github/workflows/ci.yml` and runs on pushes and pull requests targeting the `main` branch [.github/workflows/ci.yml:1-8](). Concurrency groups are configured to automatically cancel in-progress runs for stale commits on the same branch or PR [.github/workflows/ci.yml:9-12]().

### CI Jobs Breakdown

The workflow comprises three main jobs:

1. **`check` (Check & Test)**: Runs across a matrix of operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`) [.github/workflows/ci.yml:22-27](). It installs the stable Rust toolchain with components `rustfmt` and `clippy` [.github/workflows/ci.yml:33-36](), sets up .NET SDK 8.0 [.github/workflows/ci.yml:38-41](), and installs platform-specific dependencies such as Mono and Z3 (`libz3-dev` on Linux, `brew install mono z3` on macOS, and manual Z3 binaries on Windows) [.github/workflows/ci.yml:49-79](). It executes formatting checks (`cargo fmt`), strict clippy lints (`cargo clippy --workspace --all-features --all-targets -- -D warnings`), workspace compilation checks, and comprehensive test suites (with expensive tests skipped on non-Linux platforms) [.github/workflows/ci.yml:86-105]().
2. **`minimal-features` (Minimal Features & MSRV)**: Runs on `ubuntu-latest` using the Minimum Supported Rust Version (pinned to `1.95.0`) [.github/workflows/ci.yml:115-124](). It verifies compilation with default features across the workspace and specifically validates that `dotscope` compiles and passes tests with `--no-default-features` [.github/workflows/ci.yml:131-138]().
3. **`fuzzing` (Quick Fuzzing)**: Triggered on pushes/PRs to `main` or commits containing `[fuzz]` [.github/workflows/ci.yml:141-147](). It installs the nightly toolchain and `cargo-fuzz` [.github/workflows/ci.yml:153-157](), seeds fuzz corpora from committed regression samples (`dotscope/tests/samples/fuzz-regressions/*`), and runs targets (`cilobject`, `assemblyview`, `signatures`, `customattributes`, `methodbody`, `emulation`) under strict time limits [.github/workflows/ci.yml:171-186]().

```mermaid
graph TD
    sub:Trigger[""GitHubActionsTriggers""]
    Push[""push/pull_request""] --> CheckJob[""check [ci.yml:22]""]
    Push --> MinJob[""minimal-features [ci.yml:115]""]
    Push --> FuzzJob[""fuzzing [ci.yml:141]""]

    sub:Check[""CheckAndTestJob""]
    CheckJob --> OSMatrix[""Matrix: ubuntu, windows, macos [ci.yml:27]""]
    OSMatrix --> SetupEnv[""Install Mono, Z3, .NET SDK [ci.yml:38-79]""]
    SetupEnv --> RustLint[""cargo fmt & clippy [ci.yml:86-90]""]
    RustLint --> RustTest[""cargo test --workspace [ci.yml:95-101]""]

    sub:Minimal[""MSRVJob""]
    MinJob --> Rust195[""Toolchain 1.95.0 [ci.yml:124]""]
    Rust195 --> NoDefault[""cargo test --no-default-features [ci.yml:137]""]

    sub:Fuzz[""QuickFuzzingJob""]
    FuzzJob --> Nightly[""Rust Nightly & cargo-fuzz [ci.yml:153-157]""]
    Nightly --> Seed[""Seed from fuzz-regressions [ci.yml:171-176]""]
    Seed --> RunFuzz[""cargo fuzz run [ci.yml:180-186]""]

    Sources: ".github/workflows/ci.yml"
```

Sources: [.github/workflows/ci.yml:1-193]()

---

## Release Automation and Publishing Pipeline

The release pipeline is governed by `.github/workflows/release.yml` and triggers exclusively when a GitHub Release is published (`release: types: [published]`) [.github/workflows/release.yml:1-8](). Publishing is entirely detached from branch pushes, ensuring that intermediate merges are safe [.github/workflows/release.yml:3-5]().

### Release Workflow Jobs

1. **`version` (Resolve Version)**: Derives the semantic version from the release tag (stripping the leading `v`) and validates it against `version` declarations in `dotscope/Cargo.toml` and `dotscope-cli/Cargo.toml` [.github/workflows/release.yml:16-44]().
2. **`test` (Pre-Release Tests)**: Executes `cargo fmt`, strict clippy checks, release tests, doc tests, and documentation generation against the tagged commit [.github/workflows/release.yml:48-93]().
3. **`build-cli` (Build CLI)**: Runs in parallel across a matrix of operating systems and targets (`x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`, `x86_64-pc-windows-msvc`) [.github/workflows/release.yml:95-121](). It builds release binaries for `dotscope-cli`, compresses them into platform-specific `.zip` archives, and uploads them as GitHub release assets using the GitHub CLI (`gh release upload`) [.github/workflows/release.yml:139-159]().
4. **`publish` (Publish to crates.io)**: Authenticates via OpenID Connect (OIDC) via `rust-lang/crates-io-auth-action@v1` [.github/workflows/release.yml:162-198]() and verifies that the release commit is an ancestor of `origin/main` before running `cargo publish -p dotscope` [.github/workflows/release.yml:181-201]().
5. **`verify-docs`**: Confirms documentation builds successfully.

```mermaid
graph TD
    Tag[""GitHubReleasePublished""] --> VersionJob[""version [release.yml:16]""]
    VersionJob --> TestJob[""Pre-Release Tests [release.yml:48]""]
    
    TestJob --> BuildCLI[""build-cli Matrix [release.yml:95]""]
    TestJob --> PublishCrates[""Publish to crates.io [release.yml:162]""]
    TestJob --> VerifyDocs[""verify-docs [release.yml:205]""]

    BuildCLI --> PackZip[""Compress to .zip [release.yml:142-154]""]
    PackZip --> UploadAsset[""gh release upload [release.yml:156]""]

    PublishCrates --> CheckMain[""Verify Ancestry in main [release.yml:181]""]
    CheckMain --> OIDCAuth[""rust-lang/crates-io-auth-action [release.yml:197]""]
    OIDCAuth --> CargoPub[""cargo publish -p dotscope [release.yml:200]""]

    Sources: ".github/workflows/release.yml"
```

Sources: [.github/workflows/release.yml:1-217]()

---

## Repository Maintenance and Monitoring

Repository maintenance is automated via `.github/workflows/maintenance.yml`, which runs on a weekly schedule (Sundays at 3 AM UTC) or via manual dispatch (`workflow_dispatch`) [.github/workflows/maintenance.yml:1-8]().

### Maintenance Jobs

| Job Name | Tools Used | Description |
| :--- | :--- | :--- |
| `dependency-updates` | `cargo-audit`, `cargo-outdated`, `cargo-machete` [.github/workflows/maintenance.yml:23]() | Performs security vulnerability audits, checks for outdated dependencies, and scans for unused dependencies, appending reports to the GitHub Actions step summary and uploading JSON artifacts [.github/workflows/maintenance.yml:25-76](). |
| `code-metrics` | `cloc`, `git` [.github/workflows/maintenance.yml:88-91]() | Generates lines-of-code statistics, file counts across Rust sources, tests, examples, and benchmarks, alongside git commit and contributor metrics [.github/workflows/maintenance.yml:93-118](). |
| `performance-baseline` | `cargo bench` [.github/workflows/maintenance.yml:145]() | Runs workspace benchmarks, outputs JSON results, and stores performance baselines as workflow artifacts for regression tracking [.github/workflows/maintenance.yml:143-153](). |
| `cleanup` | GitHub REST API (`github.rest.actions`) [.github/workflows/maintenance.yml:168-175]() | Automatically prunes workflow artifacts older than 30 days to manage repository storage [.github/workflows/maintenance.yml:181-193](). |

Sources: [.github/workflows/maintenance.yml:1-193]()

---

## Dependabot and Multi-Platform CI (GitLab CI)

### Dependabot Configuration

Dependency updates are managed automatically via `.github/dependabot.yml`, configured with weekly schedules on Mondays at 09:00 for three package ecosystems [.github/dependabot.yml:1-57]():
- **Cargo (Root)**: Updates workspace dependencies with direct/indirect scopes, PR limits of 10, automatic reviewers/assignees (`BinFlip`), commit prefix `deps`, and specific ignores (e.g., ignoring patch updates for `goblin`) [.github/dependabot.yml:5-30]().
- **Cargo (Fuzz)**: Manages dependencies inside `dotscope/fuzz` with commit prefix `fuzz-deps` [.github/dependabot.yml:31-44]().
- **GitHub Actions**: Manages workflow action versions with commit prefix `ci` [.github/dependabot.yml:45-57]().

### GitLab CI Pipeline

For secondary hosting and mirrored runners, `.gitlab-ci.yml` provides a pipeline comprising three stages: `test`, `generate`, and `publish` [.gitlab-ci.yml:1-10]().
- **`tests` & `clippy`**: Runs cargo test and clippy with `-Dwarnings` across Linux x64 and aarch64 architectures [.gitlab-ci.yml:11-37]().
- **`builds` & `documentation`**: Compiles release artifacts (`libdotscope.d`, `libdotscope.rlib`) and cargo documentation, staging them in a `public/` directory artifact [.gitlab-ci.yml:38-71]().
- **`pages`**: Publishes generated artifacts to GitLab Pages when pushing to the `master` branch [.gitlab-ci.yml:73-96]().

Sources: [.github/dependabot.yml:1-57](), [.gitlab-ci.yml:1-96]()

---

## Contributing Guidelines, Code Style, and Governance

Contributor workflows are documented in `CONTRIBUTING.md` and supported by standardized issue templates [.github/ISSUE_TEMPLATE/bug_report.yml:1]().

### Development and Testing Workflow

Contributors are encouraged to run local validation checks before submitting pull requests:
- **Local CI Suite**: `make ci` (or individual tools like `cargo test --all-features`, `cargo clippy --all-features --all-targets -- -D warnings`, and `cargo fmt --all -- --check`) [CONTRIBUTING.md:140-150]().
- **Fuzzing**: `cargo +nightly fuzz run <target>` executed inside `dotscope/fuzz/` [CONTRIBUTING.md:142]().
- **Security Audit**: `cargo audit` and `cargo machete`.

### Commit Message Conventions

Commit messages must follow conventional commit prefixes to maintain a clear history:
- `feat:` - New features [CONTRIBUTING.md:109]()
- `fix:` - Bug fixes [CONTRIBUTING.md:110]()
- `docs:` - Documentation changes [CONTRIBUTING.md:111]()
- `test:` - Test additions/changes [CONTRIBUTING.md:112]()
- `refactor:` - Code refactoring [CONTRIBUTING.md:113]()
- `perf:` - Performance improvements [CONTRIBUTING.md:114]()
- `ci:` - CI/CD changes [CONTRIBUTING.md:115]()

Sources: [CONTRIBUTING.md:1-264](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-156](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-122](), [.github/ISSUE_TEMPLATE/question.yml:1-88]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/research/netreactor/necrobit.md](docs/research/netreactor/necrobit.md)
- [docs/research/netreactor/virtualization.md](docs/research/netreactor/virtualization.md)
- [dotscope-cli/Cargo.toml](dotscope-cli/Cargo.toml)
- [dotscope/Cargo.toml](dotscope/Cargo.toml)
- [dotscope/src/analysis/mod.rs](dotscope/src/analysis/mod.rs)
- [dotscope/src/analysis/ssa/builder.rs](dotscope/src/analysis/ssa/builder.rs)
- [dotscope/src/analysis/ssa/converter.rs](dotscope/src/analysis/ssa/converter.rs)
- [dotscope/src/analysis/ssa/decompose.rs](dotscope/src/analysis/ssa/decompose.rs)
- [dotscope/src/analysis/ssa/mod.rs](dotscope/src/analysis/ssa/mod.rs)
- [dotscope/src/cilassembly/cleanup/analysis.rs](dotscope/src/cilassembly/cleanup/analysis.rs)
- [dotscope/src/cilassembly/cleanup/executor.rs](dotscope/src/cilassembly/cleanup/executor.rs)
- [dotscope/src/cilassembly/cleanup/orphans.rs](dotscope/src/cilassembly/cleanup/orphans.rs)
- [dotscope/src/cilassembly/cleanup/references.rs](dotscope/src/cilassembly/cleanup/references.rs)
- [dotscope/src/cilassembly/cleanup/utils.rs](dotscope/src/cilassembly/cleanup/utils.rs)
- [dotscope/src/cilassembly/writer/context.rs](dotscope/src/cilassembly/writer/context.rs)
- [dotscope/src/cilassembly/writer/fields.rs](dotscope/src/cilassembly/writer/fields.rs)
- [dotscope/src/cilassembly/writer/fixups.rs](dotscope/src/cilassembly/writer/fixups.rs)
- [dotscope/src/compiler/codegen/mod.rs](dotscope/src/compiler/codegen/mod.rs)
- [dotscope/src/compiler/passes/constants/tests.rs](dotscope/src/compiler/passes/constants/tests.rs)
- [dotscope/src/deobfuscation/cleanup.rs](dotscope/src/deobfuscation/cleanup.rs)
- [dotscope/src/deobfuscation/techniques/detection.rs](dotscope/src/deobfuscation/techniques/detection.rs)
- [dotscope/src/deobfuscation/techniques/mod.rs](dotscope/src/deobfuscation/techniques/mod.rs)
- [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs](dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs)
- [dotscope/src/emulation/engine/interpreter/handlers.rs](dotscope/src/emulation/engine/interpreter/handlers.rs)
- [dotscope/src/emulation/engine/resolution.rs](dotscope/src/emulation/engine/resolution.rs)
- [dotscope/src/emulation/mod.rs](dotscope/src/emulation/mod.rs)
- [dotscope/src/emulation/process/builder.rs](dotscope/src/emulation/process/builder.rs)
- [dotscope/src/emulation/process/config.rs](dotscope/src/emulation/process/config.rs)
- [dotscope/src/emulation/runtime/hook/types.rs](dotscope/src/emulation/runtime/hook/types.rs)
- [dotscope/src/emulation/runtime/state.rs](dotscope/src/emulation/runtime/state.rs)
- [dotscope/src/emulation/thread/scheduler.rs](dotscope/src/emulation/thread/scheduler.rs)
- [dotscope/src/emulation/value/emvalue.rs](dotscope/src/emulation/value/emvalue.rs)
- [dotscope/tests/ssa.rs](dotscope/tests/ssa.rs)

</details>



## Purpose and Scope

This wiki page defines core terminology, architectural abstractions, data structures, and domain-specific concepts used across the `dotscope` workspace. It serves as a definitive reference for developers and reverse engineers navigating the codebase, linking natural language domain concepts directly to their concrete Rust implementations, classes, functions, and configuration parameters.

---

## 1. Architectural and Core Abstraction Terms

### CilAssemblyView
`CilAssemblyView` is the low-level, zero-copy, memory-mapped representation of a .NET PE assembly. It provides direct, read-only access to raw ECMA-335 metadata tables, streams, heaps, and PE headers without parsing the entire file into a high-level object graph [README.md:44]().

### CilObject
`CilObject` represents the high-level resolved object graph of an assembly. It builds upon `CilAssemblyView` to resolve type definitions, method signatures, member references, imports, exports, and metadata cross-references into an ergonomic, navigable API [README.md:70]().

### CilAssembly
`CilAssembly` is the mutable assembly container used for modification, transformation, and round-trip rewriting. It wraps a `CilAssemblyView` and tracks metadata table edits, heap additions, method injections, and bytecode transformations prior to PE regeneration [README.md:98]().

### Token and RID (Row ID)
A metadata `Token` is a 32-bit integer identifier composed of a high-byte table identifier (`TableId`) and a lower 24-bit Row Index (`RID`). It uniquely references a specific row within an ECMA-335 metadata table.

### MSRV (Minimum Supported Rust Version)
The minimum Rust compiler version required to build the `dotscope` workspace. It is explicitly pinned in the workspace manifest (`Cargo.toml`) at version `1.95` [Cargo.toml:8]().

### CilFlavor
An enumeration and classification representing target CLI platform characteristics, pointer sizes (`PointerSize`), and execution environment constraints used during emulation and type resolution [dotscope/src/emulation/handlers.rs:21]().

```mermaid
graph TD
    NaturalLanguage["Assembly Tiers"] --> Raw["CilAssemblyView"]
    NaturalLanguage --> Resolved["CilObject"]
    NaturalLanguage --> Mutable["CilAssembly"]
    
    Raw -->|Memory Mapped| PE["PE File / Bytes"]
    Resolved -->|Type Resolution| Metadata["ECMA-335 Metadata"]
    Mutable -->|Change Tracking| Writer["PE Writer Engine"]

    subCode1["[README.md:44]"]
    subCode2["[README.md:70]"]
    subCode3["[README.md:98]"]
```
*Sources: [README.md:44-98](), [Cargo.toml:8](), [dotscope/src/emulation/handlers.rs:21]()*

---

## 2. Metadata, Heaps, and Storage Terms

### Heaps (#US, #Blob, #Strings, #GUID)
The four ECMA-335 metadata heaps embedded within a .NET PE file:
* `#US` (User Strings): Stores literal UTF-16 strings referenced by `ldstr` instructions.
* `#Blob`: Stores binary large objects such as method signatures, field signatures, and custom attribute arguments.
* `#Strings`: Stores UTF-8 null-terminated identifier strings (namespace, type, and member names).
* `#GUID`: Stores 128-bit GUIDs used for module and assembly identification.

### WriteContext
`WriteContext` manages the streaming generation state during assembly re-assembly and PE writing. It coordinates heap streaming, deduplication, section table rebuilding, and metadata layout [dotscope/src/cilassembly/writer/context.rs:1]().

### Placeholder RVA
A temporary Relative Virtual Address (RVA) assigned to PE sections, method bodies, or data directories during preliminary code generation passes before final section sizing, alignment, and fixup resolution take place [dotscope/src/cilassembly/writer/fixups.rs:1]().

```mermaid
graph TD
    HeapConcept["Metadata Heap Types"] --> US["#US Heap"]
    HeapConcept --> Blob["#Blob Heap"]
    HeapConcept --> Strings["#Strings Heap"]
    HeapConcept --> Guid["#GUID Heap"]

    US -->|User Literals| Write["WriteContext"]
    Blob -->|Signatures| Write
    Strings -->|Identifiers| Write
    Guid -->|Identifiers| Write

    Write -->|Placeholder RVA| Fixup["Fixup & Checksum"]

    subCode1["[dotscope/src/cilassembly/writer/context.rs:1]"]
    subCode2["[dotscope/src/cilassembly/writer/fixups.rs:1]"]
```
*Sources: [dotscope/src/cilassembly/writer/context.rs:1](), [dotscope/src/cilassembly/writer/fixups.rs:1]()*

---

## 3. Static Analysis and SSA Terms

### SSA (Static Single Assignment)
An intermediate representation form where every variable is assigned exactly once. In `dotscope`, CIL bytecode is lifted into SSA via `SsaConverter`, enabling advanced dataflow and optimization passes [dotscope/src/analysis/ssa/converter.rs:1]().

### Phi ($\phi$) Node
A pseudo-instruction placed at control-flow merge points in SSA form that selects a value based on which predecessor basic block was executed [dotscope/src/analysis/ssa/converter.rs:31]().

### SCCP (Sparse Conditional Constant Propagation)
An optimization pass that simultaneously propagates constants and determines dead code paths across the control flow graph [CHANGELOG.md:28]().

### CFG (Control Flow Graph) and BlockRole
A directed graph representing all paths that might be traversed through a method during its execution. `BlockRole` classifies basic blocks into functional categories (e.g., entry, exit, loop header, dispatch, or exception handler) [dotscope/src/analysis/ssa/converter.rs:24]().

### TypeProvider
A trait implemented by analysis drivers to supply and resolve types for variables during SSA construction and expression lifting [dotscope/src/analysis/ssa/converter.rs:177]().

```mermaid
graph TD
    Analysis["Static Analysis Pipeline"] --> Cfg["ControlFlowGraph"]
    Cfg --> Ssa["SsaConverter"]
    Ssa --> Phi["Phi Nodes"]
    Ssa --> Sccp["SCCP Optimization"]
    Ssa --> Tp["TypeProvider"]

    subCode1["[dotscope/src/analysis/ssa/converter.rs:24-177]"]
    subCode2["[CHANGELOG.md:28]"]
```
*Sources: [dotscope/src/analysis/ssa/converter.rs:24-177](), [CHANGELOG.md:28]*

---

## 4. Emulation and Execution Terms

### EmValue
The unified value representation used by the CIL interpreter (`Interpreter`) to model primitive integers, floating-point numbers, object references, managed pointers (`ManagedPointer`), and symbolic expressions [dotscope/src/emulation/value/emvalue.rs:1](), [dotscope/src/emulation/engine/interpreter/handlers.rs:16]().

### AddressSpace
The memory model abstraction representing virtual address spaces, supporting copy-on-write process forking, memory protections, unmanaged allocations, and PE image mapping [dotscope/src/emulation/memory/address.rs:1]().

### ManagedHeap
The runtime managed memory allocator managing object instances, arrays, strings, and garbage collection structures within the emulation environment.

### HookManager
A subsystem managing over 600 Base Class Library (BCL) method hooks (`System`, `Text`, `IO`, `Reflection`, `Crypto`), determining execution priority and interception results [dotscope/src/emulation/runtime/hook/types.rs:1]().

### P/Invoke (Platform Invoke)
The mechanism allowing managed CIL code to call unmanaged native functions, supported by a runtime native function registry and Windows API stubs.

```mermaid
graph TD
    Emulation["Emulation Engine"] --> EV["EmValue"]
    Emulation --> AS["AddressSpace"]
    Emulation --> MH["ManagedHeap"]
    Emulation --> HM["HookManager"]
    Emulation --> PI["P/Invoke Registry"]

    EV -->|Primitives & Pointers| Interpret["Interpreter Dispatch Loop"]
    AS -->|Memory Mapping| Interpret
    HM -->|BCL Interception| Interpret

    subCode1["[dotscope/src/emulation/value/emvalue.rs:1]"]
    subCode2["[dotscope/src/emulation/engine/interpreter/handlers.rs:16]"]
    subCode3["[dotscope/src/emulation/runtime/hook/types.rs:1]"]
```
*Sources: [dotscope/src/emulation/value/emvalue.rs:1](), [dotscope/src/emulation/engine/interpreter/handlers.rs:16](), [dotscope/src/emulation/runtime/hook/types.rs:1]()*

---

## 5. Obfuscation and Deobfuscation Terms

### NecroBit
An advanced .NET Reactor protection mechanism involving method virtualization, instruction byte encryption, and custom bytecode interpreters. `dotscope` includes dedicated analysis and neutralization support for NecroBit [docs/research/netreactor/necrobit.md:1](), [dotscope/src/deobfuscation/techniques/netreactor/necrobit.rs:1]().

### CFF (Control Flow Flattening) and Unflattening
An obfuscation technique that breaks natural basic block nesting and replaces control flow with a giant switch statement inside a loop. Unflattening reverses this transformation by recovering dominance and edge relations.

### Opaque Fields
Extra fields injected into type definitions by obfuscators that hold dummy values, decryption states, or jump table keys.

### CleanupRequest
A structured request object submitted to the cleanup engine (`execute_cleanup`) specifying metadata tokens (types, methods, fields, attributes) scheduled for removal or neutralization [dotscope/src/cilassembly/cleanup/executor.rs:80](), [dotscope/src/deobfuscation/cleanup.rs:16]().

```mermaid
graph TD
    Deobfuscation["Deobfuscation Engine"] --> Necro["NecroBit Handling"]
    Deobfuscation --> Cff["Control Flow Unflattening"]
    Deobfuscation --> Opaque["Opaque Field Resolution"]
    Deobfuscation --> Cleanup["CleanupRequest"]

    Cleanup -->|Type & Member Deletion| Exec["execute_cleanup"]
    Exec -->|Orphan Cascade| Writer["PE Writer"]

    subCode1["[dotscope/src/cilassembly/cleanup/executor.rs:80]"]
    subCode2["[dotscope/src/deobfuscation/cleanup.rs:16]"]
    subCode3["[docs/research/netreactor/necrobit.md:1]"]
```
*Sources: [dotscope/src/cilassembly/cleanup/executor.rs:80](), [dotscope/src/deobfuscation/cleanup.rs:16](), [docs/research/netreactor/necrobit.md:1]()*

---

## 6. Testing, Fuzzing, and Quality Engineering Terms

### Fuzz Corpus
A specialized collection of malformed, edge-case, and adversarial .NET assemblies used by `cargo-fuzz` targets to stress-test the metadata parser, instruction decoder, and emulation engine against crashes and infinite loops [dotscope/Cargo.toml:17]().

```mermaid
graph TD
    Quality["Quality & Hardening"] --> Fuzz["Fuzz Corpus"]
    Quality --> Lints["Clippy Lints (no unwrap/panic)"]
    Quality --> CI["GitHub Actions CI"]

    Fuzz -->|Adversarial Input| Parser["PE & Metadata Parser"]
    Lints -->|Memory Safety| Parser

    subCode1["[dotscope/Cargo.toml:17]"]
    subCode2["[dotscope/Cargo.toml:28]"]
```
*Sources: [dotscope/Cargo.toml:17-42]*