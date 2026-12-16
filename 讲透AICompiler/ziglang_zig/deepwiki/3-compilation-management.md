<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 3 Compilation Management · fetched 2026-11-17 -->

# Compilation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/zig/AstGen.zig](lib/std/zig/AstGen.zig)
- [lib/std/zig/AstRlAnnotate.zig](lib/std/zig/AstRlAnnotate.zig)
- [lib/std/zig/BuiltinFn.zig](lib/std/zig/BuiltinFn.zig)
- [lib/std/zig/Zir.zig](lib/std/zig/Zir.zig)
- [src/Air.zig](src/Air.zig)
- [src/Compilation.zig](src/Compilation.zig)
- [src/InternPool.zig](src/InternPool.zig)
- [src/Sema.zig](src/Sema.zig)
- [src/Type.zig](src/Type.zig)
- [src/Value.zig](src/Value.zig)
- [src/Zcu.zig](src/Zcu.zig)
- [src/Zcu/PerThread.zig](src/Zcu/PerThread.zig)
- [src/codegen.zig](src/codegen.zig)
- [src/codegen/c.zig](src/codegen/c.zig)
- [src/codegen/c/Type.zig](src/codegen/c/Type.zig)
- [src/codegen/llvm.zig](src/codegen/llvm.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)
- [src/print_value.zig](src/print_value.zig)
- [src/print_zir.zig](src/print_zir.zig)
- [src/register_manager.zig](src/register_manager.zig)
- [test/behavior.zig](test/behavior.zig)
- [test/behavior/x86_64.zig](test/behavior/x86_64.zig)
- [test/behavior/x86_64/build.zig](test/behavior/x86_64/build.zig)
- [test/behavior/x86_64/math.zig](test/behavior/x86_64/math.zig)

</details>



This page describes how the Zig compiler orchestrates the compilation process, manages state across multiple threads, and supports incremental compilation. It covers the `Compilation` object's role as the central coordinator, the `Zcu` (Zig Compilation Unit) structure that manages all Zig source code analysis, the `InternPool` that provides canonicalization and dependency tracking, and the mechanisms for incremental compilation and caching.

For information about the compilation pipeline itself (AST → ZIR → AIR → MIR), see [Compiler Pipeline](#2). For details on semantic analysis, see [Semantic Analysis (Sema)](#2.3). For build system integration, see [Build System](#5).

## Overview of Compilation Orchestration

The Zig compiler's compilation management is centered around the `Compilation` struct, which serves as the top-level orchestrator for all compilation activities. Each invocation of the compiler (e.g., `zig build-exe`, `zig test`) creates one `Compilation` instance.

```mermaid
graph TB
    subgraph "Compilation Object (src/Compilation.zig)"
        COMP[Compilation struct]
        CONFIG[config: Config]
        ZCU[zcu: ?*Zcu]
        BINFILE[bin_file: ?*link.File]
        ROOTMOD[root_mod: *Package.Module]
        ARENA[arena: Allocator]
        GPA[gpa: Allocator]
    end
    
    subgraph "Work Management"
        WORKQ["work_queues: []Deque(Job)"]
        COBJ["c_object_work_queue: Deque(*CObject)"]
        QUEUED[queued_jobs: QueuedJobs]
        THREADPOOL[thread_pool: *ThreadPool]
        MUTEX[mutex: Mutex]
    end
    
    subgraph "Cache System"
        CACHEPARENT[cache_parent: *Cache]
        CACHEUSE["cache_use: CacheUse<br/>(whole|incremental|none)"]
        DIGEST[digest: ?[32]u8]
    end
    
    subgraph "Zig Compilation Unit"
        ZCU_STRUCT["Zcu struct<br/>(src/Zcu.zig)"]
        INTERNPOOL[intern_pool: InternPool]
        FILES["files: MultiArrayList(File)"]
        MODULES[Module management]
    end
    
    COMP --> CONFIG
    COMP --> ZCU
    COMP --> BINFILE
    COMP --> ROOTMOD
    COMP --> WORKQ
    COMP --> COBJ
    COMP --> QUEUED
    COMP --> THREADPOOL
    COMP --> MUTEX
    COMP --> CACHEPARENT
    COMP --> CACHEUSE
    COMP --> DIGEST
    
    ZCU --> ZCU_STRUCT
    ZCU_STRUCT --> INTERNPOOL
    ZCU_STRUCT --> FILES
    ZCU_STRUCT --> MODULES
    
    style COMP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ZCU_STRUCT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Compilation Object Lifecycle**

The `Compilation` struct coordinates between several major subsystems. It is created once per compiler invocation and persists for the entire build process. The main entry point is `Compilation.update()`, which drives compilation forward incrementally.

Sources: [src/Compilation.zig:1-330](), [src/main.zig:1-400]()

## The Compilation Object Structure

The `Compilation` struct is defined in [src/Compilation.zig:1-600]() and contains the following major components:

### Core Fields

| Field | Type | Purpose |
|-------|------|---------|
| `gpa` | `Allocator` | General-purpose allocator for both temporary and long-term storage |
| `arena` | `Allocator` | Arena allocator for `Compilation` lifetime |
| `io` | `Io` | I/O abstraction for thread-safe operations |
| `zcu` | `?*Zcu` | Zig Compilation Unit (null if no Zig code) |
| `root_mod` | `*Package.Module` | Root module containing target and optimization settings |
| `config` | `Config` | Resolved configuration with all defaults applied |
| `bin_file` | `?*link.File` | Main output file (linker abstraction) |
| `cache_use` | `CacheUse` | Caching strategy (whole, incremental, or none) |

### Work Management Fields

| Field | Type | Purpose |
|-------|------|---------|
| `work_queues` | `[]Deque(Job)` | Per-stage work queues for the compilation pipeline |
| `c_object_work_queue` | `Deque(*CObject)` | Queue of C objects to compile via Clang |
| `queued_jobs` | `QueuedJobs` | Flags indicating queued work for CRT files, libraries, etc. |
| `thread_pool` | `*ThreadPool` | Thread pool for parallel compilation |
| `mutex` | `Mutex` | Protects all mutable `Compilation` state |

### Cache and Output Fields

| Field | Type | Purpose |
|-------|------|---------|
| `cache_parent` | `*Cache` | Parent cache for this compilation |
| `digest` | `?[32]u8` | Final cache digest after `update()` |
| `emit_bin` | `?[]const u8` | Output binary path (relative to cache if using cache) |
| `emit_asm` | `?[]const u8` | Output assembly path |
| `emit_llvm_ir` | `?[]const u8` | Output LLVM IR path |

The `Compilation` object is responsible for:
1. **Configuration management**: Resolving user options into concrete values
2. **Dependency coordination**: Managing C objects, libraries, and Zig code compilation
3. **Work scheduling**: Distributing compilation tasks across threads
4. **Cache management**: Tracking inputs and outputs for incremental builds
5. **Linking**: Coordinating with the linker backend to produce the final binary

Sources: [src/Compilation.zig:1-330](), [src/Compilation/Config.zig:1-100]()

## Zcu: The Zig Compilation Unit

The `Zcu` (Zig Compilation Unit) struct, defined in [src/Zcu.zig:1-200](), encapsulates all state related to compiling Zig source code. There is at most one `Zcu` per `Compilation`.

```mermaid
graph TB
    subgraph "Zcu Structure"
        ZCU["Zcu<br/>(src/Zcu.zig)"]
        COMP_REF[comp: *Compilation]
        GPA[gpa: Allocator]
        IP["intern_pool: InternPool<br/>(canonical storage)"]
        
        subgraph "File Management"
            FILES["files: MultiArrayList(File)<br/>all source files"]
            IMPORTTABLE["import_table: ImportTable<br/>file path → file index"]
            EMBEDS["embed_table: EmbedTable<br/>@embedFile tracking"]
        end
        
        subgraph "Module System"
            MAINMOD[main_mod: *Module]
            SEMA_MUTEX[sema_mutex: Mutex]
        end
        
        subgraph "Multi-threading"
            PERTHREADS["per_threads: []PerThread<br/>one per worker thread"]
        end
        
        subgraph "Compilation Units"
            FAILED["failed_codegen: ErrorBundle<br/>accumulated errors"]
            DECLGEN["navs_ready_to_gen: Queue<br/>work queue"]
        end
    end
    
    ZCU --> COMP_REF
    ZCU --> GPA
    ZCU --> IP
    ZCU --> FILES
    ZCU --> IMPORTTABLE
    ZCU --> EMBEDS
    ZCU --> MAINMOD
    ZCU --> SEMA_MUTEX
    ZCU --> PERTHREADS
    ZCU --> FAILED
    ZCU --> DECLGEN
    
    style ZCU fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Responsibilities of Zcu**

1. **File Management**: Tracks all `.zig` source files, imports, and embedded files
2. **Module Organization**: Manages the root module and all imported packages
3. **Semantic Analysis Coordination**: Provides the context for `Sema` to run
4. **Multi-threaded Compilation**: Via the `PerThread` abstraction, allows parallel semantic analysis
5. **Canonical Storage**: All types and values are stored in the `intern_pool`

### The PerThread Abstraction

The `Zcu.PerThread` struct [src/Zcu/PerThread.zig:1-100]() wraps a `*Zcu` along with a thread ID (`tid`). Any code that mutates `InternPool` state must go through `PerThread` rather than accessing `Zcu` directly. This ensures thread-safe access to shared data structures.

```mermaid
graph LR
    subgraph "Thread-Safe Mutation"
        PT1["PerThread (tid=0)<br/>zcu: *Zcu, tid: Id"]
        PT2["PerThread (tid=1)<br/>zcu: *Zcu, tid: Id"]
        PTN["PerThread (tid=N)<br/>zcu: *Zcu, tid: Id"]
    end
    
    subgraph "Shared InternPool"
        IP["InternPool<br/>sharded data structures"]
        LOCALS["locals: []Local<br/>(thread-local state)"]
        SHARDS["shards: []Shard<br/>(concurrent access)"]
    end
    
    PT1 --> IP
    PT2 --> IP
    PTN --> IP
    
    IP --> LOCALS
    IP --> SHARDS
    
    LOCALS -.tid 0.-> PT1
    LOCALS -.tid 1.-> PT2
    LOCALS -.tid N.-> PTN
```

Each `PerThread` has exclusive access to its thread-local state within `InternPool.locals[tid]`, but must coordinate access to shared sharded data via lock-free algorithms or fine-grained locking.

Sources: [src/Zcu.zig:1-200](), [src/Zcu/PerThread.zig:1-100]()

## InternPool: Canonical Storage and Dependency Tracking

The `InternPool` [src/InternPool.zig:1-300]() is the central data structure for the Zig compilation. It provides:

1. **Canonicalization**: Every type and value has a unique 32-bit `Index`
2. **Interning**: Duplicate types/values share the same storage
3. **Dependency Tracking**: Records what depends on what for incremental compilation
4. **Thread-safe Access**: Via per-thread locals and sharded data

### InternPool Structure

```mermaid
graph TB
    subgraph "InternPool (src/InternPool.zig)"
        IP[InternPool]
        
        subgraph "Thread-Local State"
            LOCALS["locals: []Local<br/>one per thread"]
            LOCAL_ITEMS["items: MultiArrayList(Item)<br/>types and values"]
            LOCAL_EXTRA["extra: []u32<br/>payload data"]
        end
        
        subgraph "Sharded State"
            SHARDS["shards: []Shard<br/>for concurrent access"]
            MAPS["maps: various HashMaps<br/>for deduplication"]
        end
        
        subgraph "Dependency Tracking"
            SRCHASH["src_hash_deps<br/>TrackedInst → DepEntry"]
            NAVVAL["nav_val_deps<br/>Nav → DepEntry"]
            NAVTY["nav_ty_deps<br/>Nav → DepEntry"]
            INTERNED["interned_deps<br/>Index → DepEntry"]
            NSNAME["namespace_name_deps<br/>NamespaceNameKey → DepEntry"]
        end
        
        subgraph "Error Set"
            GLOBALERR["global_error_set<br/>error name → tag value"]
        end
    end
    
    IP --> LOCALS
    IP --> SHARDS
    IP --> SRCHASH
    IP --> NAVVAL
    IP --> NAVTY
    IP --> INTERNED
    IP --> NSNAME
    IP --> GLOBALERR
    
    LOCALS --> LOCAL_ITEMS
    LOCALS --> LOCAL_EXTRA
    SHARDS --> MAPS
    
    style IP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Dependency Types**

The `InternPool` tracks several types of dependencies for incremental compilation:

| Dependency Map | Key Type | Purpose |
|----------------|----------|---------|
| `src_hash_deps` | `TrackedInst.Index` | Dependencies on ZIR instruction source hash |
| `nav_val_deps` | `Nav.Index` | Dependencies on the value of a named declaration |
| `nav_ty_deps` | `Nav.Index` | Dependencies on the type of a named declaration |
| `interned_deps` | `Index` | Dependencies on runtime functions or container types |
| `namespace_deps` | `TrackedInst.Index` | Dependencies on all names in a namespace |
| `namespace_name_deps` | `NamespaceNameKey` | Dependencies on a specific name in a namespace |
| `zon_file_deps` | `FileIndex` | Dependencies on ZON file contents |
| `embed_file_deps` | `EmbedFile.Index` | Dependencies on embedded files |

Each dependency maps to a `DepEntry.Index`, which points into a linked list of `AnalUnit`s that depend on this entity.

Sources: [src/InternPool.zig:1-300](), [src/InternPool.zig:40-68]()

## AnalUnit: The Unit of Incremental Compilation

An `AnalUnit` (Analysis Unit) represents a unit of semantic analysis work. Each `AnalUnit` corresponds to something that can be analyzed independently and potentially outdated when dependencies change.

```mermaid
graph TB
    subgraph "AnalUnit Types"
        AU["AnalUnit (InternPool.AnalUnit)"]
        
        FUNC["func: InternPool.Index<br/>(function body analysis)"]
        COIMPORT["cimport: Cau.Index<br/>(C import translation)"]
    end
    
    subgraph "Dependency Structure"
        DEPENTRY["DepEntry<br/>(linked list node)"]
        ANALUNIT["anal_unit: AnalUnit<br/>(what depends)"]
        NEXTDEP["next: DepEntry.Index<br/>(next dependent)"]
    end
    
    subgraph "Outdatedness Tracking"
        OUTDATED["outdated: BitSet<br/>(per-thread tracking)"]
        PTSEMA["pt: PerThread<br/>(performs analysis)"]
        SEMA["Sema<br/>(semantic analysis)"]
    end
    
    AU --> FUNC
    AU --> COIMPORT
    
    DEPENTRY --> ANALUNIT
    DEPENTRY --> NEXTDEP
    
    OUTDATED -.marks as outdated.-> ANALUNIT
    PTSEMA -.analyzes.-> ANALUNIT
    PTSEMA --> SEMA
    
    style AU fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**How Dependencies Work**

When semantic analysis runs and discovers a dependency (e.g., a function body reads a global variable), it:

1. Looks up the appropriate dependency map in `InternPool` (e.g., `nav_val_deps`)
2. Adds a `DepEntry` linking the current `AnalUnit` to the depended-upon entity
3. Later, if the depended-upon entity changes, all linked `AnalUnit`s are marked outdated

**AnalUnit Lifecycle**

1. **Creation**: When a function body or other entity needs analysis
2. **Analysis**: `Sema` analyzes the ZIR, producing AIR and recording dependencies
3. **Outdating**: When dependencies change, the `AnalUnit` is marked outdated
4. **Re-analysis**: Outdated units are re-analyzed in subsequent `update()` calls

Sources: [src/InternPool.zig:35-68](), [src/Sema.zig:1-100](), [src/Sema.zig:56-60]()

## Incremental Compilation Process

The incremental compilation system allows the Zig compiler to reanalyze only the code that has changed or depends on changes. This is orchestrated by `Compilation.update()` [src/Compilation.zig:1500-2000]().

### Dependency Invalidation Flow

```mermaid
graph TB
    START["Source file changes<br/>(detected via cache)"]
    
    subgraph "Invalidation Phase"
        PARSE["Re-run AstGen<br/>produce new ZIR"]
        COMPARE["Compare ZIR hashes<br/>(src_hash_deps)"]
        MARKNAV["Mark affected Navs<br/>as outdated"]
        MARKDEPS["Follow dependency chains<br/>mark AnalUnits outdated"]
    end
    
    subgraph "Re-analysis Phase"
        SCHEDULE["Schedule outdated<br/>AnalUnits for analysis"]
        SEMA["Run Sema on<br/>outdated units"]
        NEWDEPS["Record new dependencies<br/>in InternPool"]
        CODEGEN["Update codegen<br/>(if needed)"]
    end
    
    subgraph "Linking Phase"
        LINKUPDATE["Update linker<br/>with new code"]
        FLUSH["Flush changes<br/>to output file"]
    end
    
    START --> PARSE
    PARSE --> COMPARE
    COMPARE --> MARKNAV
    MARKNAV --> MARKDEPS
    
    MARKDEPS --> SCHEDULE
    SCHEDULE --> SEMA
    SEMA --> NEWDEPS
    NEWDEPS --> CODEGEN
    
    CODEGEN --> LINKUPDATE
    LINKUPDATE --> FLUSH
    
    style START fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Incremental Compilation Steps**

1. **Detect Changes**: Compare file modification times or hashes against cache
2. **Re-parse Changed Files**: Run `AstGen` to produce new ZIR
3. **Compute ZIR Hashes**: For each tracked instruction, compute a source hash
4. **Invalidate Dependencies**: 
   - Look up `src_hash_deps[tracked_inst]` for instructions with changed hashes
   - Follow the linked list of `DepEntry` to find all dependent `AnalUnit`s
   - Mark those `AnalUnit`s as outdated
5. **Re-analyze Outdated Units**: 
   - For each outdated `AnalUnit`, run `Sema` again
   - Record new dependencies as analysis proceeds
6. **Update Codegen**: 
   - Changed functions generate new MIR and machine code
   - Changed globals update data sections
7. **Link**: The linker backend (`link.File`) updates the output file

### Tracking Mechanism

The `TrackedInst` [src/InternPool.zig:4800-4900]() represents a ZIR instruction whose source hash is tracked. When the source changes, the hash changes, and all dependencies are invalidated.

```zig
// Conceptual example (not actual code)
pub const TrackedInst = extern struct {
    file: FileIndex,
    inst: Zir.Inst.Index,
};
```

Sources: [src/Compilation.zig:1500-2000](), [src/InternPool.zig:40-68](), [src/Zcu.zig:1-200]()

## Cache Management

The Zig compiler uses the `std.Build.Cache` system to avoid redundant work. There are three cache modes, controlled by `CacheUse`:

### Cache Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `whole` | Output path determined by cache manifest | `zig build` |
| `incremental` | Fixed output path, incremental updates | Development workflow |
| `none` | No caching, always rebuild | Testing or debugging |

### Cache Structure

```mermaid
graph TB
    subgraph "Compilation Cache"
        COMP[Compilation]
        PARENT["cache_parent: *Cache"]
        USE["cache_use: CacheUse"]
        DIGEST["digest: ?[32]u8"]
    end
    
    subgraph "Cache Manifest"
        MANIFEST["Cache.Manifest"]
        FILES["files: []File<br/>(inputs tracked)"]
        HASH["hash: Hasher<br/>(cumulative hash)"]
    end
    
    subgraph "Cache Directories"
        GLOBALCACHE["global cache<br/>(~/.cache/zig)"]
        LOCALCACHE["local cache<br/>(zig-cache/)"]
        OBJCACHE["o/ directory<br/>(object files)"]
        DEPSCACHE["dependencies.zig<br/>(package dependencies)"]
    end
    
    subgraph "Cached Artifacts"
        ZIR["ZIR files<br/>(.zig.zir)"]
        OBJS["Object files<br/>(.o)"]
        LIBS["Libraries<br/>(.a, .so)"]
    end
    
    COMP --> PARENT
    COMP --> USE
    COMP --> DIGEST
    
    PARENT --> MANIFEST
    MANIFEST --> FILES
    MANIFEST --> HASH
    
    PARENT --> GLOBALCACHE
    PARENT --> LOCALCACHE
    
    GLOBALCACHE --> OBJCACHE
    GLOBALCACHE --> DEPSCACHE
    LOCALCACHE --> ZIR
    LOCALCACHE --> OBJS
    LOCALCACHE --> LIBS
    
    style COMP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Cache Hierarchy**

- **Global Cache** (`~/.cache/zig` or platform equivalent): 
  - Shared across all Zig projects on the system
  - Stores downloaded packages, compiled dependencies
  - Organized by content hash for deduplication

- **Local Cache** (`zig-cache/` in project directory):
  - Project-specific build artifacts
  - Stores ZIR files, incremental compilation state
  - Can be safely deleted (will rebuild on next compilation)

**Cache Manifest**

The `Cache.Manifest` [lib/std/Build/Cache.zig:1-200]() tracks all inputs to a compilation:
- Source file paths and modification times
- Compiler version and build options  
- Target architecture and features
- Command-line flags

If any input changes, the cache is invalidated and recompilation occurs.

### Path Resolution

The `Compilation.Path` abstraction [src/Compilation.zig:396-706]() represents filesystem paths relative to one of several roots:

| Root | Purpose |
|------|---------|
| `zig_lib` | Zig standard library directory |
| `global_cache` | Global cache directory |
| `local_cache` | Local cache directory |
| `none` | Absolute path (or cwd-relative on WASI) |

This abstraction enables the compiler to:
- Identify when paths refer to the same file across different invocations
- Generate cache keys that don't depend on installation location
- Support different cache directories for different build modes

Sources: [src/Compilation.zig:396-706](), [lib/std/Build/Cache.zig:1-200]()

## Work Queue and Parallel Compilation

The `Compilation` object manages multiple work queues to enable parallel compilation across threads.

### Job System

```mermaid
graph LR
    subgraph "Job Stages"
        STAGE0["Stage 0<br/>(parse, AstGen)"]
        STAGE1["Stage 1<br/>(semantic analysis)"]
        STAGE2["Stage 2<br/>(codegen)"]
        STAGE3["Stage 3<br/>(linking tasks)"]
    end
    
    subgraph "Work Queues"
        WQ0["work_queues[0]<br/>Deque(Job)"]
        WQ1["work_queues[1]<br/>Deque(Job)"]
        WQ2["work_queues[2]<br/>Deque(Job)"]
        WQ3["work_queues[3]<br/>Deque(Job)"]
    end
    
    subgraph "Workers"
        TP["ThreadPool<br/>(N workers)"]
        W1[Worker 1]
        W2[Worker 2]
        WN[Worker N]
    end
    
    STAGE0 --> WQ0
    STAGE1 --> WQ1
    STAGE2 --> WQ2
    STAGE3 --> WQ3
    
    TP --> W1
    TP --> W2
    TP --> WN
    
    W1 -.process.-> WQ0
    W1 -.process.-> WQ1
    W2 -.process.-> WQ2
    WN -.process.-> WQ3
```

**Work Queue Organization**

The `work_queues` field [src/Compilation.zig:119-127]() is an array of job queues, one per compilation stage. Each `Job` represents a unit of work:

```zig
// Example Job types (conceptual)
pub const Job = union(enum) {
    parse_zig_file,
    analyze_function,
    generate_machine_code,
    link_object,
    // ... many more
};
```

Jobs are processed in order by stage to maintain dependency ordering. Workers pull jobs from queues and execute them, using `Compilation.mutex` to protect shared state.

### Separate Queues

Beyond the main `work_queues`, there are specialized queues:

- **`c_object_work_queue`**: Queue of C source files to compile via Clang
- **`win32_resource_work_queue`**: Windows resource files to compile
- **`link_task_queue`**: Tasks for the linker to process

### QueuedJobs Flags

The `queued_jobs` field [src/Compilation.zig:297-323]() uses boolean flags to track whether certain one-time jobs have been scheduled:

```zig
const QueuedJobs = struct {
    compiler_rt_lib: bool = false,
    compiler_rt_obj: bool = false,
    musl_crt_file: [N]bool = .{false} ** N,
    glibc_crt_file: [N]bool = .{false} ** N,
    // ... more CRT files and libraries
};
```

This ensures that CRT files, `compiler_rt`, and system libraries are only built once per compilation, even with multiple work queue iterations.

Sources: [src/Compilation.zig:119-323](), [lib/std/Thread/Pool.zig:1-200]()

## Multi-threading and Synchronization

The Zig compiler uses fine-grained locking to maximize parallelism while maintaining correctness.

### Synchronization Strategy

```mermaid
graph TB
    subgraph "Global Lock"
        CMUTEX["Compilation.mutex<br/>(coarse-grained)"]
    end
    
    subgraph "Per-Structure Locks"
        SMUTEX["Zcu.sema_mutex<br/>(protects Sema start)"]
        IPMUTEX["InternPool per-shard<br/>(fine-grained)"]
    end
    
    subgraph "Lock-Free"
        THREADLOCAL["InternPool.locals[tid]<br/>(no locking needed)"]
        ATOMIC["Atomic operations<br/>(for counters, flags)"]
    end
    
    subgraph "Work Isolation"
        PT["PerThread<br/>(thread-specific state)"]
        FUNC["Function codegen<br/>(mostly independent)"]
    end
    
    CMUTEX -.protects.-> SMUTEX
    SMUTEX -.serializes.-> PT
    
    PT --> THREADLOCAL
    PT --> ATOMIC
    PT -.analyzes.-> FUNC
    
    IPMUTEX -.protects.-> SHARDED["Sharded data access"]
    
    style CMUTEX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Locking Hierarchy**

1. **`Compilation.mutex`** [src/Compilation.zig:249-256]():
   - Protects all mutable `Compilation` state
   - Held briefly when enqueueing/dequeueing work
   - Never held during expensive operations like Sema or codegen

2. **`Zcu.sema_mutex`** [src/Zcu.zig:1-200]():
   - Serializes the *start* of semantic analysis for a function
   - Ensures declarations are properly set up before analysis begins
   - Released during the actual analysis

3. **InternPool Sharding** [src/InternPool.zig:1-300]():
   - Multiple shards allow concurrent access to different hash table buckets
   - Per-thread locals avoid locking for thread-local data
   - Lock-free algorithms used where possible

**Thread-Local State**

Each worker thread has its own `PerThread` instance, which provides access to:
- Thread-local `InternPool.Local` for staging new interned items
- Unique `tid` for indexing into per-thread data structures
- Temporary allocators for analysis scratch space

This design minimizes contention by allowing most compilation work to proceed independently.

Sources: [src/Compilation.zig:249-256](), [src/Zcu.zig:1-200](), [src/InternPool.zig:1-300](), [src/Zcu/PerThread.zig:1-100]()

---

