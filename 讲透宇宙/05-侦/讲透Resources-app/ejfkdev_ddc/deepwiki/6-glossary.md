<!-- source: DeepWiki mcp.deepwiki.com · repo ejfkdev/ddc · page 6 Glossary · fetched 2026-11-16 -->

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