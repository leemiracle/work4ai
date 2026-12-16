# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dbm.c](dbm.c)
- [dbm.h](dbm.h)
- [makefile](makefile)

</details>



MAMBO is a low-overhead dynamic binary modification (DBM) and dynamic binary instrumentation (DBI) framework designed for ARM (A32, T32, A64) and RISC-V architectures [README.md:1-1](), [dbm.h:2-3](). It intercepts application execution at runtime, translates native basic blocks and traces into a dedicated code cache, applies optimizations or instrumentation plugins, and executes the modified code natively to achieve high performance while enabling powerful runtime analysis and profiling capabilities.

### MAMBO Thread State and Code Cache Architecture

```mermaid
graph TD
    subgraph "Thread Runtime Context"
        A["dbm_thread"] --> B["dbm_code_cache"]
        A --> C["entry_address"]
        A --> D["code_cache_meta"]
    end
    subgraph "Cache Layout"
        B --> E["blocks"]
        B --> F["traces"]
        D --> G["dbm_code_cache_meta"]
    end
```
Sources: [dbm.h:235-258]()

The repository is organized into core execution engines, architecture-specific backends, the Program Independent Encoding (PIE) instruction translation layer, and an extensible plugin interface [makefile:36-71]().

### Repository Source Layout and Build Components

```mermaid
graph TD
    subgraph "Build System"
        MK["makefile"] --> ARCH["ARCH Detection & OPTS"]
        MK --> PIE_TARGET["pie/ Submodule"]
    end
    subgraph "Source Modules"
        SRC["Core: dbm.c, common.c, dispatcher.c, traces.c"] --> OUT["dbm Executable"]
        ARCH_DIR["arch/: aarch32, aarch64, riscv"] --> OUT
        API_DIR["api/: plugin_support.c, helpers.c"] --> OUT
        PIE_DIR["pie/: Encoders & Decoders"] --> OUT
    end
```
Sources: [makefile:36-71]()

---

## 1.1. Getting Started and Build System

Building and running MAMBO requires a compatible target system (ARM or RISC-V 64-bit) along with standard build utilities such as `gcc`, `libelf-dev`, and `ruby` [README.md:53-53](). The build system automatically detects the host architecture using compiler target inspections, compiles the underlying instruction encoding/decoding `pie` submodule, and links core runtime components with user-selected plugins [makefile:40-91]().

For comprehensive details on makefile targets, compiler optimization flags (`OPTS`), plugin build variants (`cachesim`, `memcheck`, `datarace`), Docker images, and continuous integration workflows, see [Getting Started and Build System](#1.1).

Sources: [makefile:1-114](), [README.md:50-59]()

---

## 1.2. Tutorials and Learning Resources

MAMBO provides extensive documentation and training materials under the `docs/` directory, including getting-started guides, conference talks, and hands-on tutorial exercises with complete solutions developed for venues such as HiPEAC and FOSDEM [README.md:6-7](), [README.md:14](). 

For full guides, tutorial exercises, and presentation slide decks, see [Tutorials and Learning Resources](#1.2).

Sources: [README.md:6-18]()

---

# Page: Getting Started and Build System

# Getting Started and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitmodules](.gitmodules)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [makefile](makefile)
- [pie/.gitignore](pie/.gitignore)

</details>



## Purpose and Scope
This page details the build system, configuration parameters, architecture detection mechanisms, code generation pipelines, containerized environments, and Continuous Integration (CI) workflows for MAMBO. It serves as a comprehensive guide for compiling the dynamic binary modification (DBM) engine across supported Instruction Set Architectures (ISAs).

---

## 1. Architecture Detection and Makefile Build System
The MAMBO build system is orchestrated via a GNU `makefile` that automatically detects the target architecture using the compiler's dump machine specification [makefile:40](). Depending on the detected `ARCH` string, the makefile conditionally links ISA-specific decoders, encoders, dispatchers, and memory segment configurations.

The core build targets include `all` (default build), `pie` (builds the Position-Independent Execution submodule), `clean`, and `cleanall` [makefile:77-109](). Specialized targets also exist for bundled plugins such as `datarace_ft`, `datarace_djit`, `cachesim`, and `memcheck` [makefile:92-103]().

```mermaid
graph TD
    A["make all"] --> B["pie target"]
    B --> C["make -C pie/ native"]
    A --> D["Architecture Detection ($(CC) -dumpmachine)"]
    D --> E["arm (A32/T32)"]
    D --> F["aarch64 (A64)"]
    D --> G["riscv64"]
    E --> H["arch/aarch32/dispatcher_aarch32.c"]
    F --> I["arch/aarch64/dispatcher_aarch64.c"]
    G --> J["arch/riscv/dispatcher_riscv.c"]
    H --> K["dbm binary output"]
    I --> K
    J --> K
```
*Sources: [makefile:40-71](), [makefile:77-91]()*.

- **ARM (A32/T32):** Matches `arm`, sets `-march=armv7-a -mfpu=neon`, configures text segment base to `0xa8000000`, and includes `arch/aarch32/` sources alongside ARM/Thumb `pie` object files [makefile:41-51]().
- **AArch64:** Matches `aarch64`, configures text segment base to `0x7000000000`, and includes `arch/aarch64/` sources and A64 `pie` objects [makefile:52-60]().
- **RISC-V 64:** Matches `riscv64`, configures text segment base to `0x7f000000`, and includes `arch/riscv/` sources alongside RISC-V `pie` objects [makefile:61-71]().

Sources: [makefile:40-71](), [makefile:77-91]().

---

## 2. Preprocessor Optimization Flags (`OPTS`)
MAMBO utilizes a set of preprocessor definitions (`OPTS`) to control translation caching behaviors, linking optimizations, and inline code generation strategies within `makefile` [makefile:16-27]().

| Optimization Flag | Description |
| :--- | :--- |
| `-DDBM_LINK_UNCOND_IMM` | Enables direct patching/linking of unconditional immediate branches in the code cache. |
| `-DDBM_INLINE_UNCOND_IMM` | Inlines handling of unconditional immediate branches during scanning. |
| `-DDBM_LINK_COND_IMM` | Enables linking of conditional immediate branches. |
| `-DDBM_LINK_CBZ` / `-DDBM_LINK_TBZ` | Enables fast linking for compare-and-branch and test-bit-and-branch instructions (AArch64). |
| `-DDBM_TB_DIRECT` | Enables direct basic block chaining without returning to the dispatcher. |
| `-DDBM_INLINE_HASH` | Embeds inline hash table lookups for fragment lookups in the code cache. |
| `-DDBM_TRACES` | Enables trace building (hot path optimization and multi-basic block traces). |
| `-DDBM_TRIBI` | Enables tri-basic block optimizations. |

Sources: [makefile:16-27]().

---

## 3. Plugin Build Variants
MAMBO supports dynamic and static plugin linking. When the `PLUGINS` variable is defined, the build flag `-DPLUGINS_NEW` is passed to the compiler [makefile:73-75](). 

The makefile provides explicit targets to compile specialized analysis tools:
- `datarace_ft`: Compiles with FastTrack data race detection backend (`plugins/datarace/datarace.c` and `plugins/datarace/detectors/fasttrack.c`) [makefile:92-93]().
- `datarace_djit`: Compiles with DJIT detector backend (`plugins/datarace/detectors/djit.c`) [makefile:95-96]().
- `cachesim`: Compiles the cache simulation plugin and its assembly fast path [makefile:98-99]().
- `memcheck`: Compiles the memory checking plugin with shadow memory and `naive_stdlib` interception [makefile:101-102]().

Sources: [makefile:1-15](), [makefile:73-75](), [makefile:92-103]().

---

## 4. PIE Submodule and Code Generation Pipeline
The Position-Independent Execution (`pie/`) submodule provides the instruction decoding, encoding, and field-decoding layers for MAMBO. Additionally, MAMBO uses a Ruby script generation pipeline (`api/generate_emit_wrapper.rb`) to automatically create architecture emission wrappers (`api/emit_*.c` and `api/emit_*.h`) directly from encoder specifications [makefile:110-114]().

```mermaid
graph TD
    A["pie/pie-%-encoder.c"] -->|ruby api/generate_emit_wrapper.rb| B["api/emit_*.c"]
    A -->|ruby api/generate_emit_wrapper.rb header| C["api/emit_*.h"]
    B --> D["dbm binary link target"]
    C --> D
    E["pie/ native target"] --> F["pie-arm/a64/riscv-encoder.o"]
    F --> D
```
*Sources: [makefile:83-85](), [makefile:110-114]()*

Sources: [makefile:83-85](), [makefile:110-114]().

---

## 5. Containerized Development and CI Workflow

### Docker Environment
MAMBO provides a containerized setup via `docker/Dockerfile` based on Ubuntu 22.04 [docker/Dockerfile:1](). The container installs QEMU system emulation binaries (`qemu-system-aarch64`, `qemu-system-riscv64`), OpenSBI, U-Boot, and compilation utilities (`build-essential`, `libelf-dev`, `ruby`) [docker/Dockerfile:3-6](). 

The `docker/README.md` guide outlines setting up pre-installed Ubuntu cloud images (`noble-preinstalled-server-arm64.img` and `noble-preinstalled-server-riscv64.img`) with network forwarding, disk resizing, and firmware bindings [docker/Dockerfile:21-34](), [docker/README.md:1-50]().

Sources: [docker/Dockerfile:1-43](), [docker/README.md:1-50]().

### Continuous Integration (CI) Workflow
The GitHub Actions CI workflow (`.github/workflows/main.yml`) executes automated builds and sanity tests across a matrix of architectures (`arm64`, `riscv64`, `armhf`) [._github/workflows/main.yml:1-13]().

```mermaid
graph TD
    A["GitHub Actions Trigger (push/PR)"] --> B["matrix: os=focal, arch={arm64, riscv64, armhf}"]
    B --> C["debootstrap rootfs creation"]
    C --> D["Install qemu-user-static"]
    D --> E["Chroot into architecture rootfs"]
    E --> F["apt-get install build-essential libelf-dev ruby"]
    F --> G["make (Build MAMBO)"]
    G --> H["Run regression test: /root/mambo/dbm /bin/ls"]
```
*Sources: [.github/workflows/main.yml:1-50]()*

Sources: [.github/workflows/main.yml:1-50]().

---

# Page: Tutorials and Learning Resources

# Tutorials and Learning Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/talks/riscv2024/presentation.pdf](docs/talks/riscv2024/presentation.pdf)
- [docs/tutorials/hipeac2024/README.md](docs/tutorials/hipeac2024/README.md)
- [docs/tutorials/hipeac2024/presentation.pdf](docs/tutorials/hipeac2024/presentation.pdf)
- [docs/tutorials/hipeac2025/README.md](docs/tutorials/hipeac2025/README.md)
- [docs/tutorials/hipeac2025/exercise1/README.md](docs/tutorials/hipeac2025/exercise1/README.md)
- [docs/tutorials/hipeac2025/exercise4/README.md](docs/tutorials/hipeac2025/exercise4/README.md)
- [docs/tutorials/hipeac2025/exercise4/solution/solution.c](docs/tutorials/hipeac2025/exercise4/solution/solution.c)
- [docs/tutorials/hipeac2025/introduction/README.md](docs/tutorials/hipeac2025/introduction/README.md)
- [docs/tutorials/start-guide/README.md](docs/tutorials/start-guide/README.md)
- [docs/tutorials/start-guide/exercise0/README.md](docs/tutorials/start-guide/exercise0/README.md)

</details>



## Purpose and Scope

This page provides a comprehensive technical guide to the tutorials, learning materials, and hands-on exercises located in the `docs/` directory of the MAMBO repository. It covers the structure and execution flow of the Start Guide, HiPEAC 2024 and HiPEAC 2025 tutorial exercises, code templates, complete solutions, and accompanying presentation materials. Developers and researchers can use these resources to learn how to write dynamic binary instrumentation (DBI) plugins, intercept basic blocks, inspect/decode instructions across AArch32, AArch64, and RISC-V architectures, and utilize the plugin API.

Sources: `docs/tutorials/start-guide/README.md:1-39`, `docs/tutorials/hipeac2025/README.md:1-80`, `docs/tutorials/hipeac2024/README.md:1-83`

---

## Start Guide and Environment Setup

The Start Guide (`docs/tutorials/start-guide/`) introduces fundamental dynamic binary modification concepts and walks users through setting up their environment. 

### Exercise 0: Environment Initialization

Before running MAMBO with tutorial plugins, environment variables must be configured to point to the repository root and start guide paths:

```console
export MAMBO_ROOT=<YOUR MAMBO DIRECTORY>
export START_GUIDE=$MAMBO_ROOT"/docs/tutorials/start-guide"
```

For native execution on ARMv8 Linux or macOS (Apple Silicon), required dependencies include `build-essential`, `libelf-dev`, and `ruby`. Alternatively, users can leverage Docker containers running QEMU emulation instances for ARM64 and RISC-V targets.

Sources: `docs/tutorials/start-guide/README.md:1-39`, `docs/tutorials/start-guide/exercise0/README.md:1-38`

---

## HiPEAC 2025 Tutorial Structure

The HiPEAC 2025 tutorial (`docs/tutorials/hipeac2025/`) provides a structured sequence of exercises designed to build proficiency in writing MAMBO plugins. Each exercise contains a `code/` directory with template files and a `solution/` directory containing fully realized implementations.

```
docs/tutorials/hipeac2025/
├── introduction/
├── exercise1/
├── exercise2/
├── exercise3/
├── exercise4/
└── appendix/
```

Sources: `docs/tutorials/hipeac2025/README.md:1-80`

### Introduction: Basic Plugin Compilation and Test Binary

The introduction guides users through setting up an empty plugin, compiling a simple test application (`test.c`) that computes powers of two, and integrating a custom plugin via the main makefile (`PLUGINS+=plugins/tutorial.c`).

```mermaid
graph TD
    UserApp["test.c"] -->|Compile-O0| BinTest["test"]
    BinTest -->|LoadedBy| DBM["dbm"]
    DBM -->|Registers| PluginInit["init_tutorial"]
    PluginInit -->|RegistersCallbacks| MamboCtx["mambo_context"]
```

Sources: `docs/tutorials/hipeac2025/introduction/README.md:1-85`, `docs/tutorials/hipeac2025/README.md:1-80`

---

## Exercise-by-Exercise Technical Walkthrough

### Exercise 1: Callbacks and Scan-Time Code Analysis

Exercise 1 introduces scan-time callbacks, enabling analysis of basic blocks before and after they are translated into the code cache. 

*   **`mambo_register_pre_basic_block_cb`**: Registers a callback executed immediately prior to scanning a single-entry, single-exit basic block region.
*   **`mambo_register_post_basic_block_cb`**: Registers a callback executed after scanning the block, useful for backpatching metrics once block boundaries and sizes are finalized.
*   **`mambo_get_source_addr`**: Retrieves the untranslated application instruction address (`ctx->code.read_address`) during scanning.

Sources: `docs/tutorials/hipeac2025/exercise1/README.md:1-153`

### Exercise 4: Advanced Instrumentation and Instruction Decoding

Exercise 4 covers advanced instrumentation techniques, such as decoding individual architecture-specific instructions and inserting C function calls into the translated instruction stream. The specific task is to instrument every AArch64 `MUL` or RISC-V `MULW` instruction to print its input operands before execution.

```mermaid
graph TD
    InstScan["mambo_register_pre_inst_cb"] -->|GetSourceAddr| GetAddr["mambo_get_source_addr"]
    GetAddr -->|DecodeA64| DecodeA64["a64_decode"]
    DecodeA64 -->|CheckInstruction| CheckType["A64_DATA_PROC_REG3"]
    CheckType -->|DecodeFields| DecodeFields["a64_data_proc_reg3_decode_fields"]
    DecodeFields -->|EmitInstrumentation| EmitCall["emit_safe_fcall"]
```

Sources: `docs/tutorials/hipeac2025/exercise4/README.md:1-137`, `docs/tutorials/hipeac2025/exercise4/solution/solution.c:1-162`

### Solution Implementation Analysis

The solution implementation (`docs/tutorials/hipeac2025/exercise4/solution/solution.c`) demonstrates thread-private resource allocation, hash table management, counter increments, and instruction-level interception:

1.  **Thread Lifecycle Hooks**: `tutorial_pre_thread_cb` allocates a thread-private hash table (`mambo_ht_t`) via `mambo_alloc()` and registers it using `mambo_set_thread_plugin_data()`. `tutorial_post_thread_cb` iterates through the hash table, resolves symbol names via `get_symbol_info_by_addr()`, prints execution counts, and frees memory.
2.  **Basic Block Counting**: `tutorial_pre_basic_block_cb` looks up the basic block entry address in the hash table, creates a counter if absent, and invokes `emit_counter64_incr()` to inject atomic/direct increment instructions into the code cache.
3.  **Instruction Interception & Safe Function Calls**: `tutorial_pre_inst_cb` decodes instructions using `a64_decode()` or `riscv_decode()`. For matching `MUL`/`MULW` instructions, it pushes scratch registers onto the stack (`emit_push`), moves operands into argument registers (`emit_mov`), invokes `emit_safe_fcall()` to call `tutorial_print_mul()`, and restores registers (`emit_pop`).

Sources: `docs/tutorials/hipeac2025/exercise4/solution/solution.c:1-162`

---

## HiPEAC 2024 and Conference Talks

Historical learning materials include the HiPEAC 2024 tutorial assets (`docs/tutorials/hipeac2024/`) and RISC-V Summit 2024 presentation materials (`docs/talks/riscv2024/presentation.pdf`). These resources provide slide decks, architectural overviews, and supplementary exercises detailing MAMBO's support for A32, T32, A64, and RISC-V dynamic binary modification.

Sources: `docs/tutorials/hipeac2024/README.md:1-83`, `docs/talks/riscv2024/presentation.pdf:1-43`

---

# Page: Core DBM Engine

# Core DBM Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbm.c](dbm.c)
- [dbm.h](dbm.h)
- [dispatcher.c](dispatcher.c)
- [signals.c](signals.c)
- [traces.c](traces.c)

</details>



## Purpose and Scope

The Core DBM (Dynamic Binary Modification) Engine is the runtime heart of MAMBO. It manages the execution lifecycle of target applications by intercepting control flow, translating instructions into a software code cache, orchestrating multi-threaded states, and optimising hot execution paths through dynamic code tracing and linking. 

This page provides a high-level architectural overview of the runtime engine subsystems, global and thread-local state management, fragment lookup, control flow dispatching, signal handling, system call interception, and low-level runtime helpers. For deep technical implementation details, refer to the respective child pages linked throughout this document.

---

## High-Level Runtime Architecture

The MAMBO runtime operates by decoupling native execution from the host CPU. When control flow leaves translated blocks or encounters uninstrumented targets, control is transferred to the runtime dispatcher via assembly stubs or explicit exit points.

```mermaid
graph TD
    subgraph "Native Execution Space"
        native["Target Application Code"]
    end

    subgraph "MAMBO DBM Engine"
        disp["dispatcher() (dispatcher.c:47)"]
        lookup["lookup_or_scan() (dbm.c:139)"]
        cache["dbm_code_cache (dbm.h:142)"]
        scanner["scanner / scan()"]
    end

    native -->|Branch Miss / Stub| disp
    disp --> lookup
    lookup -->|Hit in entry_address| cache
    lookup -->|Miss| scanner
    scanner -->|Emits Translation| cache
    cache -->|Direct Jump / Execution| native
```
**Sources:** `dbm.h:142-144`, `dbm.c:47-100`, `dbm.c:139-147`, `dispatcher.c:47-100`

---

## 2.1 Global and Thread State, Code Cache

The engine maintains a global configuration structure (`dbm_global`) alongside thread-specific execution contexts (`dbm_thread`). Each thread possesses its own isolated software code cache, metadata tracking array (`code_cache_meta`), and entry address hash table (`entry_address`).

```mermaid
graph LR
    global["global_data (dbm.c:69)"] --> thread["current_thread (dbm.c:70)"]
    thread --> tstruct["dbm_thread (dbm.h:235)"]
    tstruct --> ccache["dbm_code_cache (dbm.h:142)"]
    tstruct --> meta["dbm_code_cache_meta (dbm.h:188)"]
    tstruct --> htable["entry_address (hash_table)"]
```
**Sources:** `dbm.h:142-188`, `dbm.h:235-278`, `dbm.c:69-74`

- For detailed documentation on structure layouts, cache buffer allocations, block metadata tracking, cache flushing via `flush_code_cache`, and thread registration lifecycles, see [Global and Thread State, Code Cache](#2.1).

---

## 2.2 Dispatcher and Fragment Lookup

When control flow cannot proceed directly between translated blocks (e.g., indirect branches or cache misses), it enters the runtime dispatcher. The lookup mechanism queries the thread's hash table of translated entry addresses (`entry_address`). If a target is missing, `lookup_or_scan` triggers the instruction decoder and translator. For speculative paths or conditional branch targets, `lookup_or_stub` provisions stub basic blocks.

- For detailed documentation on `lookup_or_scan`, `lookup_or_stub`, hash table lookups, `dispatcher()` routing logic, and architecture-specific assembly entry stubs, see [Dispatcher and Fragment Lookup](#2.2).

**Sources:** `dbm.h:250`, `dbm.c:104-204`, `dispatcher.c:47-100`

---

## 2.3 Traces and Hot Path Optimisation

To eliminate dispatcher overhead on frequently executed paths, MAMBO detects trace heads via execution counters and stitches sequences of basic blocks into contiguous trace fragments. These traces bypass indirect lookup tables and link directly to subsequent trace exits.

- For details on trace head detection, `create_trace`, `scan_trace`, `install_trace`, trace exit handling, dynamic linking/unlinking, and RISC-V trace support, see [Traces and Hot Path Optimisation](#2.3).

**Sources:** `dbm.h:219-227`, `dbm.h:251-258`, `traces.c:60-99`

---

## 2.4 Signals and Lazy Unlinking

Asynchronous signals and cache invalidations require unlinking translated code blocks to ensure consistency. MAMBO intercepts POSIX signals using a dedicated signal trampoline and a special unlinking signal (`UNLINK_SIGNAL`). When a block is unlinked, trap instructions are written into the code cache, forcing threads out of native execution and back into the safety of the runtime engine.

- For detailed information on `signal_dispatcher`, `UNLINK_SIGNAL`, trap codes, interrupted frame translation, signal trampolines, and deferred signal delivery, see [Signals and Lazy Unlinking](#2.4).

**Sources:** `signals.c:68-156`

---

## 2.5 System Call Interception

System calls executed by the target application are intercepted using pre- and post-handlers (`syscall_handler_pre` and `syscall_handler_post`). The DBM engine transparently emulates memory-management and process-lifecycle system calls—such as `brk`, `mmap`, `mprotect`, `munmap`, and `clone`—to maintain shadow memory consistency and manage newly spawned threads.

- For details on system call wrapping, memory operation notifications, thread creation, and emulation routines, see [System Call Interception](#2.5).

**Sources:** `dbm.h:191-196`, `dbm.h:268-273`

---

## 2.6 Low-level Runtime Helpers

Low-level assembly helpers and utility functions in `util.S` and `common.c` provide foundational primitives for the engine. These include client entry hooks (`dbm_client_entry`), thread entry wrappers (`th_enter`), raw system call dispatchers (`raw_syscall`), atomic operations, safe function call trampolines (`safe_fcall_trampoline`), and robust memory copying utilities (`__try_memcpy`).

- For further details on assembly helpers, atomic wrappers, and utility macros, see [Low-level Runtime Helpers](#2.6).

**Sources:** `dbm.h:36-37`, `common.c`, `util.S`

---

# Page: Global and Thread State, Code Cache

# Global and Thread State, Code Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.c](common.c)
- [common.h](common.h)
- [dbm.c](dbm.c)
- [dbm.h](dbm.h)
- [scanner_public.h](scanner_public.h)

</details>



## Purpose and Scope
This page details the core runtime structures of MAMBO, focusing on global and thread-specific state (`dbm_global` and `dbm_thread`), the layout and allocation of the code cache and trace cache, block metadata management, the code cache flushing mechanism, and the thread registration and lifecycle management [dbm.h:137-278](), [dbm.c:69-102]().

---

## Global and Thread State Structures

MAMBO maintains a distinction between global configuration state and per-thread runtime context. Because MAMBO supports multi-threaded applications under dynamic binary modification, core execution context is stored in a thread-local variable named `current_thread` [dbm.c:70]().

### Global State (`dbm_global`)
Global engine state tracks system-wide configuration, registered plugins, and shared resource maps. While individual threads manage their own code caches and translation tables, global parameters dictate bounds and system integration.

### Thread State (`dbm_thread`)
The per-thread state is encapsulated by the `dbm_thread` structure [dbm.h:235-278](). Key fields include:
* `status`: Current execution state of the thread, represented by `enum dbm_thread_status` (`THREAD_RUNNING`, `THREAD_SYSCALL`, `THREAD_EXIT`) [dbm.h:229-233](), [dbm.h:241]().
* `code_cache`: Pointer to the thread's allocated `dbm_code_cache` segment [dbm.h:248]().
* `code_cache_meta`: Array of `dbm_code_cache_meta` structures holding metadata for each basic block and trace fragment [dbm.h:249]().
* `entry_address`: A `hash_table` mapping original guest target addresses to translated code cache addresses [dbm.h:250]().
* `free_block`: Index of the next available basic block in the code cache [dbm.h:243]().
* `cc_links`: Linked list allocator (`ll`) tracking code cache link relationships [dbm.h:260]().
* `plugin_priv`: Per-plugin private data pointers when `PLUGINS_NEW` is active [dbm.h:265-267]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CT["current_thread"] --> DT["dbm_thread"]
    DT --> CC["dbm_code_cache"]
    DT --> META["dbm_code_cache_meta"]
    DT --> HT["hash_table entry_address"]
    CC --> BLK["dbm_block blocks[]"]
    CC --> TRC["traces[]"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [dbm.h:235-278](), [dbm.c:69-70]()*

---

## Code Cache and Trace Cache Allocation

The code cache is a statically or dynamically allocated region of memory split between basic blocks and trace fragments [dbm.h:141-144](). 

### Layout and Sizing Constants
* `BASIC_BLOCK_SIZE`: Defined as `64` words per block [dbm.h:42]().
* `CODE_CACHE_SIZE`: Number of basic blocks (`55000` with traces enabled, `65000` without) [dbm.h:43-47]().
* `TRACE_FRAGMENT_NO`: Maximum number of trace fragments (`60000`) [dbm.h:48]().
* `TRACE_CACHE_SIZE`: Calculated based on remaining branch range allocation [dbm.h:52]().

The `dbm_code_cache` structure aggregates these regions [dbm.h:141-144]():
```c
typedef struct {
  dbm_block blocks[CODE_CACHE_SIZE];
  uint8_t  traces[TRACE_CACHE_SIZE];
} dbm_code_cache;
```
[dbm.h:141-144]()

### Block Metadata (`dbm_code_cache_meta`)
Each basic block and trace fragment has a corresponding entry in `code_cache_meta` [dbm.h:249](). This structure tracks:
* `source_addr`: Pointer to the original guest instruction address [dbm.h:152]().
* `exit_branch_type`: The classification of the block's terminator branch (`branch_type`) [dbm.h:135](), [dbm.h:154]().
* `linked_from`: Backward links for cascading invalidations or unlinking [dbm.h:186]().
* `saved_exit`: Raw bytes of the saved exit sequence [dbm.h:187]().

*Sources: [dbm.h:41-65](), [dbm.h:141-188]()*

---

## Block Allocation and Hash Lookup

When code execution encounters an untranslated guest address, MAMBO looks up or scans the target [dbm.c:109-147]().

### Allocation (`allocate_bb`)
Basic blocks are allocated sequentially from the thread's code cache using `allocate_bb` [dbm.c:149-157](). If the free block index exceeds `CODE_CACHE_SIZE - CODE_CACHE_OVERP`, a full code cache flush is triggered [dbm.c:150-154]().

```c
int allocate_bb(dbm_thread *thread_data) {
  if(thread_data->free_block >= (CODE_CACHE_SIZE - CODE_CACHE_OVERP)) {
    fprintf(stderr, "code cache full, flushing it\n");
    flush_code_cache(thread_data);
  }
  return thread_data->free_block++;
}
```
[dbm.c:149-157]()

### Fast Lookups and Stub Blocks
* `cc_lookup`: Queries the thread's `entry_address` hash table (`hash_lookup`) to resolve a guest address to a code cache address [dbm.c:104-107](), [common.c:67-84]().
* `stub_bb`: Creates a placeholder basic block containing a direct call to the dispatcher when an optimization target is speculative or unreached [dbm.c:163-194]().
* `lookup_or_stub`: Checks if an entry exists; if missing, allocates a stub basic block [dbm.c:196-204]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    LTS["lookup_or_stub"] --> CCL["cc_lookup"]
    CCL -->|Found| RET["Return Address"]
    CCL -->|Not Found| SBB["stub_bb"]
    SBB --> ABB["allocate_bb"]
    ABB --> HADD["hash_add"]
    HADD --> ENCODE["arm_encode_stub_bb / thumb_encode_stub_bb"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [dbm.c:104-204](), [common.c:67-118]()*

---

## Code Cache Flushing

When the code cache fills up or requires invalidation due to memory protection changes, `flush_code_cache` resets the thread's dynamic translation state [dbm.c:75-102]().

### Implementation Details
The `flush_code_cache` function performs the following operations:
1. Marks `was_flushed = true` [dbm.c:76]().
2. Resets `free_block` past the architecture-specific trampoline size (`trampolines_size_bbs`) [dbm.c:77]().
3. Re-initializes the `entry_address` hash table using `hash_init` [dbm.c:78]().
4. Resets trace cache pointers and active trace states if `DBM_TRACES` is enabled [dbm.c:79-83]().
5. Iterates through all entries in `code_cache_meta`, clearing exit types, link lists, and execution counts [dbm.c:85-99]().
6. Re-initializes the linked list allocator for cache links (`linked_list_init`) [dbm.c:101]().

*Sources: [dbm.c:75-102]()*

---

## Thread Registration Lifecycle

MAMBO tracks threads dynamically as they are spawned via system calls like `clone` or through pthread libraries. 
* Each thread maintains its own `dbm_thread` context pointed to by the thread-local storage variable `current_thread` [dbm.c:70]().
* Thread status transitions are managed via `enum dbm_thread_status`:
  * `THREAD_RUNNING`: Normal execution inside guest code or the code cache [dbm.h:230]().
  * `THREAD_SYSCALL`: Intercepted during system call execution or emulation [dbm.h:231]().
  * `THREAD_EXIT`: Set during thread termination and cleanup [dbm.h:232]().

*Sources: [dbm.h:229-234](), [dbm.c:69-74]()*

---

# Page: Dispatcher and Fragment Lookup

# Dispatcher and Fragment Lookup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/hash_table.c](api/hash_table.c)
- [api/hash_table.h](api/hash_table.h)
- [arch/aarch32/dispatcher_aarch32.S](arch/aarch32/dispatcher_aarch32.S)
- [arch/aarch64/dispatcher_aarch64.S](arch/aarch64/dispatcher_aarch64.S)
- [arch/aarch64/dispatcher_aarch64.c](arch/aarch64/dispatcher_aarch64.c)
- [dispatcher.c](dispatcher.c)
- [plugins.h](plugins.h)
- [signals.c](signals.c)
- [traces.c](traces.c)

</details>



This page details MAMBO's runtime code cache lookup mechanism, the high-level `dispatcher()` routing logic, and the architecture-specific assembly entry stubs and linkers for AArch32 and AArch64.

---

## 1. Fragment Lookup and Hash Tables

When execution in the code cache reaches an unlinked branch or experiences a cache miss, MAMBO must resolve the target guest address to its corresponding code cache entry address. This lookup is backed by internal hash tables (`mambo_ht_t`) and cache-lookup helpers.

The hash table structure is defined in `api/hash_table.h`:
```c
typedef struct {
  uintptr_t key;
  uintptr_t value;
} mambo_ht_entry_t;

typedef struct {
  size_t size;
  size_t entry_count;
  int index_shift;
  bool allow_resize;
  int fill_factor;
  size_t resize_threshold;
  pthread_mutex_t lock;
  mambo_ht_entry_t *entries; 
} mambo_ht_t;
```
*(Sources: [api/hash_table.h:25-43]())*

Hash table operations such as `mambo_ht_init`, `mambo_ht_add`, and `mambo_ht_get` handle thread-safe key-value mapping (mapping guest addresses to code cache fragment addresses). Collisions are resolved using linear probing, and tables automatically resize when crossing their `resize_threshold` if `allow_resize` is set `true` [api/hash_table.c:27-137]().

In the context of dynamic binary translation, `lookup_or_scan` or `lookup_or_stub` checks if a target basic block is already resident in the code cache. If absent, the scanner is invoked to translate and install the block.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Guest Target Address"] --> B["Hash Table Lookup"]
        B -->|Cache Hit| C["Return Code Cache Address"]
        B -->|Cache Miss| D["Trigger Scanner / Stub"]
    end
    subgraph "Code Entity Space"
        AA["target (uintptr_t)"] --> BB["mambo_ht_get()"]
        BB -->|Found| CC["code_cache_addr"]
        BB -->|Not Found| DD["lookup_or_scan()"]
    end
    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
```
*Diagram 1: Fragment lookup mapping from natural concepts to `mambo_ht_get` and `lookup_or_scan`.*

Sources: [api/hash_table.h:25-59](), [api/hash_table.c:27-137]()

---

## 2. High-Level Dispatcher Routing (`dispatcher()`)

When an exit stub cannot resolve a target directly (or when branch linking is bypassed/unsupported), execution falls back to the high-level `dispatcher()` function defined in `dispatcher.c`.

The dispatcher reads the source block's metadata to determine the original branch type, performs a cache lookup or scan for the target address, and attempts to link the blocks if appropriate.

```c
void dispatcher(const uintptr_t target, const uint32_t source_index,
                uintptr_t * const next_addr, dbm_thread * const thread_data) {
  branch_type source_branch_type =
                    thread_data->code_cache_meta[source_index].exit_branch_type;
...
#ifdef DEBUG
  *next_addr = lookup_or_scan_with_cached(thread_data, target, &cached);
#else
   *next_addr = lookup_or_scan(thread_data, target);
#endif

  if (source_index == 0 || thread_data->was_flushed) {
    return;
  }
...
}
```
*(Sources: [dispatcher.c:47-100]())*

```mermaid
graph TD
    subgraph "Data Flow"
        S1["Exit Stub Trigger"] --> S2["dispatcher()"]
        S2 --> S3["Extract source_branch_type"]
        S3 --> S4["Call lookup_or_scan()"]
        S4 --> S5{"Source Index valid?"}
        S5 -->|Yes| S6["Call Architecture Dispatcher (e.g., dispatcher_aarch64)"]
        S5 -->|No| S7["Return next_addr"]
        S6 --> S8["Patch Code Cache Branch & Return"]
    end
```
*Diagram 2: High-level `dispatcher()` routing and link update flow.*

Sources: [dispatcher.c:47-100]()

---

## 3. Architecture Dispatchers and Assembly Entry Stubs

Architecture-specific dispatchers and assembly entry stubs bridge guest code cache execution with the host dispatcher runtime. 

### Assembly Entry Stubs (`dispatcher_trampoline`)
When a basic block exits or misses, control transfers to `dispatcher_trampoline` (defined in `arch/aarch64/dispatcher_aarch64.S` and `arch/aarch32/dispatcher_aarch32.S`). 
1. General-purpose registers, floating-point/NEON registers (`push_neon`), and flags (`NZCV`, `FPCR`, `FPSR`) are saved on the stack [arch/aarch64/dispatcher_aarch64.S:24-118]().
2. Arguments (`target`, `source_index`, `thread_data`) are prepared.
3. The C function `dispatcher()` is invoked via `BLR`.
4. Upon return, registers and flags are restored, pending signals are checked (`checked_cc_return`), and control resumes in the code cache via `BR X0`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Code Cache Exit Stub"] --> N2["Save Registers & Flags"]
        N2 --> N3["Execute C Dispatcher"]
        N3 --> N4["Link Code Cache Edges"]
        N4 --> N5["Restore Registers & Resume"]
    end
    subgraph "Code Entity Space"
        C1["dispatcher_trampoline"] --> C2["push_neon / push_x4_x21"]
        C2 --> C3["dispatcher()"]
        C3 --> C4["dispatcher_aarch64()"]
        C4 --> C5["checked_cc_return"]
    end
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
    N5 -.-> C5
```
*Diagram 3: Architecture dispatcher transition and execution flow between assembly stubs and runtime functions.*

### Architecture-Specific Linkers
In `arch/aarch64/dispatcher_aarch64.c`, `dispatcher_aarch64()` handles the patching of conditional and unconditional branches in the code cache once targets are resolved (`uncond_imm_a64`, `cond_imm_a64`, `cbz_a64`, `tbz_a64`) [arch/aarch64/dispatcher_aarch64.c:60-127](). It updates `branch_cache_status` flags (`BRANCH_LINKED`, `FALLTHROUGH_LINKED`, `BOTH_LINKED`) and emits direct branch helper instructions (`a64_cc_branch`) [arch/aarch64/dispatcher_aarch64.c:74-120]().

Sources: [arch/aarch64/dispatcher_aarch64.S:21-122](), [arch/aarch32/dispatcher_aarch32.S:23-82](), [arch/aarch64/dispatcher_aarch64.c:60-127]()

---

# Page: Traces and Hot Path Optimisation

# Traces and Hot Path Optimisation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/riscv/dispatcher_riscv.c](arch/riscv/dispatcher_riscv.c)
- [arch/riscv/riscv_traces.c](arch/riscv/riscv_traces.c)
- [arch/riscv/riscv_traces.h](arch/riscv/riscv_traces.h)
- [arch/riscv/scanner_riscv.c](arch/riscv/scanner_riscv.c)
- [dispatcher.c](dispatcher.c)
- [signals.c](signals.c)
- [traces.c](traces.c)
- [traces_common.c](traces_common.c)
- [traces_common.h](traces_common.h)

</details>



## Purpose and Scope
This document details MAMBO's trace-based hot path optimisation engine, enabled via the `DBM_TRACES` compilation flag. While basic block translation handles general-case binary modification, hot execution loops benefit from trace formation (superblocks) which eliminates control flow transitions, enables cross-basic-block optimisation, and permits direct linking across multiple branches. This page covers trace head detection, trace creation (`create_trace`, `scan_trace`, `install_trace`), trace exit management, linking/unlinking mechanics, shared trace helpers (`traces_common`), and RISC-V specific trace implementations.

---

## Trace Head Detection and Creation Pipeline

Traces are constructed when a basic block acts as a "trace head" (frequently executed or hot). When a hot path is detected, MAMBO initiates trace building by allocating space in the trace cache and sequentially scanning subsequent basic blocks that form the hot path.

The creation lifecycle is driven by core runtime triggers that invoke `create_trace()` and populate trace fragments via `scan_trace()`. The function `allocate_trace_fragment()` manages unique identifiers and bounds for trace fragments within the code cache metadata array [traces_common.c:44-48]().

```mermaid
graph TD
    A["BasicBlockExecution" --> B["DetectHotPath"
    B --> C["create_trace"
    C --> D["allocate_trace_fragment"
    D --> E["scan_trace"
    E --> F["ClearCacheAndInstall"
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Trace creation control flow from basic block execution to trace installation.*

Sources: `traces_common.c:44-48](), [traces.c:68-99]()`

During trace scanning, `scan_trace()` allocates a fragment ID, updates metadata such as `source_addr` and `tpc` (trace program counter), and invokes architecture-specific scanners (`scan_a32`, `scan_t32`, or `scan_a64`) to emit translated code directly into the active trace write pointer (`thread_data->active_trace.write_p`) [traces.c:68-99]().

Sources: `[traces.c:68-99]()`

---

## Trace Installation and Branch Patching

Once a trace has been fully scanned and recorded, `install_trace()` commits the trace to the code cache. It rewrites incoming links from previous basic blocks or other traces to point directly to the new trace entry address (`tpc_direct`), bypassing the dispatcher for hot transitions.

For architectures like AArch64, `patch_trace_branches()` evaluates conditional and unconditional branches (such as `A64_CBZ_CBNZ`, `A64_B_COND`, `A64_TBZ_TBNZ`, and `A64_B_BL`) to determine if offset ranges fit within architectural limits (e.g., 1MB for conditional branches) [traces.c:142-190](). If an offset exceeds the range, an exit stub with `NOP_INSTRUCTION` padding is generated [traces.c:191-206]().

```mermaid
graph TD
    A["install_trace" --> B["patch_trace_branches"
    B --> C{"IsOffsetWithinRange"
    C -->|Yes| D["EmitDirectBranchHelper"
    C -->|No| E["EmitExitStubWithNops"
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Branch patching decision flow in `patch_trace_branches`.*

Sources: `[traces.c:142-206]()`

---

## Trace Exits and Link Management (`traces_common`)

When execution leaves a trace (a side exit), control transfers through a trace exit stub to the main dispatcher or a linked target. The `dispatcher()` function checks whether the source index belongs to the trace cache (`source_index >= CODE_CACHE_SIZE`) and routes execution to `trace_dispatcher` [dispatcher.c:56-64]().

Shared trace utilities in `traces_common.c` provide essential address translation and lookup functions:
- `get_active_trace_spc()`: Retrieves the source program counter of the active trace's starting basic block [traces_common.c:20-23]().
- `active_trace_lookup_or_scan()`: Checks if a target matches the active trace entry; otherwise, falls back to `lookup_or_scan()` [traces_common.c:25-31]().
- `active_trace_lookup()`: Looks up target addresses within active traces or the hash table, adjusting cache entries as needed [traces_common.c:33-42]().

```mermaid
graph TD
    A["dispatcher" --> B{"source_index >= CODE_CACHE_SIZE"
    B -->|Yes| C["trace_dispatcher"
    B -->|No| D["lookup_or_scan"
    C --> E["active_trace_lookup"
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Dispatcher routing for trace indices via `trace_dispatcher` and `active_trace_lookup`.*

Sources: `[dispatcher.c:47-64](), [traces_common.c:20-42]()`

---

## RISC-V Trace Support

RISC-V implements trace management in `arch/riscv/riscv_traces.c`. Due to variable instruction lengths (compressed 16-bit and standard 32-bit instructions) and RISC-V branch offset limits, trace linking requires specialized instruction sequences.

The function `riscv_jump_to()` attempts a direct `JAL` instruction; if the target offset exceeds range limits, it falls back to saving scratch registers (`a0`, `a1`) on the stack via `riscv_push()` and performing an absolute `JALR` jump [arch/riscv/riscv_traces.c:59-66]().

```mermaid
graph TD
    A["riscv_jump_to" --> B{"TryRiscvJalHelper"
    B -->|Success| C["JumpComplete"
    B -->|Failure| D["riscv_push a0, a1"
    D --> E["riscv_jalr_helper"
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: RISC-V jump emission logic in `riscv_jump_to`.*

Sources: `[arch/riscv/riscv_traces.c:59-66]()`

Additionally, `install_trace()` on RISC-V iterates over incoming links (`cc_link`), patches conditional and unconditional branches using `riscv_branch_helper()` and `riscv_jump_to()`, and records updated code cache links [arch/riscv/riscv_traces.c:95-167]().

Sources: `[arch/riscv/riscv_traces.c:95-167]()`

---

# Page: Signals and Lazy Unlinking

# Signals and Bounded Lazy Unlinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dispatcher.c](dispatcher.c)
- [kernel_sigaction.h](kernel_sigaction.h)
- [signals.c](signals.c)
- [traces.c](traces.c)
- [util.S](util.S)
- [util.h](util.h)

</details>



## Purpose and Scope
This document details the signal management, asynchronous interception, and lazy unlinking mechanisms implemented in MAMBO (`signals.c`, `util.S`, `util.h`). MAMBO executes target application code natively within a dynamic code cache. Because basic blocks and traces are heavily linked via direct and indirect branches for performance, modifying cache structures, handling debugging traps, or delivering asynchronous signals safely requires a robust mechanism to interrupt thread execution, translate execution contexts between the code cache and native frames, and lazily unlink code cache blocks without incurring heavy global synchronization overhead.

---

## 1. Signal Subsystem Architecture and Initialization
MAMBO registers a dedicated real-time signal (`UNLINK_SIGNAL`) during runtime initialization to interrupt threads executing inside the code cache. This signal is caught by the system-wide signal handler configuration.

The initialization routine `install_system_sig_handlers()` sets up the signal action structure, routing `UNLINK_SIGNAL` through the low-level assembly trampoline `signal_trampoline`:

```c
void install_system_sig_handlers() {
  struct sigaction act;
  act.sa_sigaction = signal_trampoline;
  sigemptyset(&act.sa_mask);
  act.sa_flags = SA_SIGINFO;
  int ret = sigaction(UNLINK_SIGNAL, &act, NULL);
  assert(ret == 0);
}
```
[signals.c:68-75]()

Kernel signal action definitions and sigaction compatibility layouts are referenced via `kernel_sigaction.h:1-20`.

### Diagram: Signal Interception Architecture
The following diagram bridges natural language concepts to concrete code entities involved in signal handling and interception:

```mermaid
graph TD
    Kernel["Linux Kernel Signal Delivery"] -->|Triggers| Trampoline["signal_trampoline (util.S)"]
    Trampoline -->|Saves Registers & Calls| Dispatcher["signal_dispatcher (signals.c)"]
    Dispatcher -->|Checks Pending| Deliver["deliver_signals (signals.c)"]
    Dispatcher -->|Unlinks / Adjusts PC| Cache["Code Cache / Thread Context"]
    
    subcode[Code Entities]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*(Sources: [signals.c:68-99](), [util.S:223-275]())*

Sources: [signals.c:68-99](), [util.S:223-275](), [kernel_sigaction.h:1-19]()

---

## 2. The Signal Trampoline and Frame Translation
When `UNLINK_SIGNAL` or another managed signal arrives while a thread is executing inside the code cache or runtime engine, control is diverted to the assembly stub `signal_trampoline` defined in [util.S:223-275]().

### Trampoline Implementation Details
On ARM and AArch64, `signal_trampoline` preserves the interrupted register context onto the stack, constructs a standard calling frame, and invokes `signal_dispatcher`. 

* **ARM (`util.S`)**: Allocates stack space, pushes scratch and argument registers (`r0-r3`, `r9`, `r12`, `lr`), calls `signal_dispatcher`, and conditionally returns via `__NR_rt_sigreturn` if no user handler is dispatched [util.S:228-240]().
* **AArch64 (`util.S`)**: Saves general-purpose registers into a frame stack layout, invokes `signal_dispatcher`, and restores context or executes `rt_sigreturn` [util.S:241-274]().

### Context Translation Macros
To inspect and manipulate the interrupted Program Counter (`PC`) and Stack Pointer (`SP`) from signal context structures (`ucontext_t`), architecture-specific macros map directly to the platform context fields:

```c
#ifdef __arm__
  #define pc_field uc_mcontext.arm_pc
  #define sp_field uc_mcontext.arm_sp
#elif __aarch64__
  #define pc_field uc_mcontext.pc
  #define sp_field uc_mcontext.sp
#endif
```
[signals.c:54-60]()

Sources: [util.S:223-275](), [signals.c:54-60]()

---

## 3. Lazy Unlinking Mechanism
To update code cache structures—such as when flushing blocks or modifying execution permissions—MAMBO avoids immediate global stops by employing **lazy unlinking**. Instead of scanning and modifying all connected blocks instantly, MAMBO patches target exits with trap instructions (`SIGNAL_TRAP_IB` for indirect branches, `SIGNAL_TRAP_DB` for direct branches).

### Trap Codes and Instruction Replacement
Trap codes identify the specific unlinking reason:
* `SIGNAL_TRAP_IB` (`0x94`): Indicated for indirect branch unlinking [signals.c:51]().
* `SIGNAL_TRAP_DB` (`0x95`): Indicated for direct branch unlinking [signals.c:52]().

The function `unlink_indirect_branch` scans a block's emitted instructions in the code cache until it encounters the target branch instruction or an existing trap, replacing it with a trap instruction:

```c
bool unlink_indirect_branch(dbm_code_cache_meta *bb_meta, void **o_write_p) {
  int br_inst_type, trap_inst_type;
  inst_decoder decoder;
  void *write_p = *o_write_p;
  bool __attribute__((unused)) is_thumb = false;
  // ... architecture-specific decoding and search ...
  if (inst == trap_inst_type) {
    return false;
  }
  write_trap(SIGNAL_TRAP_IB);
  *o_write_p = write_p;
  return true;
}
```
[signals.c:123-156]()

### Direct Branch Exit Traps
Direct branches require calculating exit trap sizes depending on whether the branch is linked on both sides or requires conditional patching. `get_direct_branch_exit_trap_sz` determines the byte size of the exit stub to save or modify:

```c
int get_direct_branch_exit_trap_sz(dbm_code_cache_meta *bb_meta, int fragment_id) {
  int sz;
  switch(bb_meta->exit_branch_type) {
    // ... architectural branch type checks ...
  }
  return sz;
}
```
[signals.c:158-189]()

`unlink_direct_branch` backs up the original branch exit sequence using `memcpy` and writes the trap instruction in its place [signals.c:191-216]().

### Diagram: Lazy Unlinking Flow
```mermaid
graph TD
    Start["Request Block Unlink"] --> CheckType{Branch Type?}
    CheckType -->|Indirect Branch| UnlinkIB["unlink_indirect_branch (signals.c)"]
    CheckType -->|Direct Branch| UnlinkDB["unlink_direct_branch (signals.c)"]
    
    UnlinkIB --> ScanCode["Scan Cache Instructions"]
    ScanCode --> WriteIBTrap["Insert SIGNAL_TRAP_IB (0x94)"]
    
    UnlinkDB --> CalcSize["get_direct_branch_exit_trap_sz"]
    CalcSize --> SaveExit["Save Original Exit Context"]
    SaveExit --> WriteDBTrap["Insert Trap Instruction"]
    
    WriteIBTrap --> End["Unlink Complete"]
    WriteDBTrap --> End
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*(Sources: [signals.c:123-216]())*

Sources: [signals.c:51-52](), [signals.c:123-216]()

---

## 4. Deferred Signal Delivery
When multiple signals target a thread executing within MAMBO's managed runtime, delivery is often deferred to avoid corrupting internal atomic operations or intermediate code cache states. 

The `deliver_signals()` function checks thread signal masks against pending thread signals, decrementing pending counts safely via atomic operations:

```c
int deliver_signals(uintptr_t spc, self_signal *s) {
  uint64_t sigmask;

  if (global_data.exit_group) {
    thread_abort(current_thread);
  }

  int ret = syscall(__NR_rt_sigprocmask, 0, NULL, &sigmask, sizeof(sigmask));
  assert (ret == 0);

  for (int i = 0; i < _NSIG; i++) {
    if ((sigmask & (1 << i)) == 0
        && atomic_decrement_if_positive_i32(&current_thread->pending_signals[i], 1) >= 0) {
      s->pid = syscall(__NR_getpid);
      s->tid = syscall(__NR_gettid);
      s->signo = i;
      atomic_increment_u32(&current_thread->is_signal_pending, -1);
      return 1;
    }
  }

  return 0;
}
```
[signals.c:77-99]()

### Key Helper Utilities
* `atomic_decrement_if_positive_i32`: Decrements the pending signal count only if greater than or equal to zero, ensuring thread-safe signal claiming [util.h:27]().
* `raw_syscall`: Executes low-level kernel system calls (such as `__NR_rt_sigprocmask`, `__NR_getpid`, `__NR_gettid`) directly from runtime helpers without standard C library wrappers [util.S:180-221](), [util.h:44]().

Sources: [signals.c:77-99](), [util.h:27](), [util.S:180-221]()

---

# Page: System Call Interception

# System Call Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/riscv/dispatcher_riscv.S](arch/riscv/dispatcher_riscv.S)
- [syscalls.c](syscalls.c)
- [syscalls.h](syscalls.h)

</details>



## Purpose and Scope
This page details MAMBO's system call interception architecture, pre/post handler execution (`syscall_handler_pre`/`post`), emulation of core memory-management system calls (`brk`, `mmap`, `mprotect`, `munmap`), virtual memory operation notifications (`notify_vm_op`), and multi-threading/cloning support (`clone`, `dbm_create_thread`, `dbm_start_thread_pth`). MAMBO intercepts application system calls to maintain safe execution within the Dynamic Binary Modification (DBM) engine, coordinate with plugin hooks, and virtualize memory layouts and thread lifecycles.

Sources: `syscalls.c` [syscalls.c:1-199](), `syscalls.h` [syscalls.h:1-44]()

## System Call Handlers and Interception Flow
When an application running under MAMBO executes a system call instruction (such as `svc` on ARM/AArch64 or `ecall` on RISC-V), control is transferred to MAMBO's runtime stubs and handlers. MAMBO provides pre-handlers (`syscall_handler_pre`) and post-handlers (`syscall_handler_post`) that inspect or modify system call registers, invoke registered plugin callbacks, and emulate system calls that interact with process memory or thread creation.

```mermaid
graph TD
    subcode1 ["System Call Interception Code Entities"]
    SC["Application SVC/ECALL"] --> PRE["syscall_handler_pre"]
    PRE --> EMUL["Emulated Syscall / Native Syscall"]
    EMUL --> POST["syscall_handler_post"]
    POST --> RET["Return to Code Cache"]
```
*Figure 1: System Call Interception and Handler Pipeline.*
Sources: `syscalls.c` [syscalls.c:1-199]()

Sources: `syscalls.c` [syscalls.c:1-199]()

## Memory Management Emulation and VM Operations
MAMBO intercepts memory-related system calls to keep track of address space modifications, maintain code cache consistency, and notify plugins (such as `memcheck` or `cachesim`).

- **`emulate_brk`**: Intercepts `brk` requests. It implements a fast path when the target address matches `global_data.brk` [syscalls.c:146-152](). Otherwise, it acquires `global_data.brk_mutex` [syscalls.c:154-155](), adjusts memory allocations using `mremap` [syscalls.c:163](), dispatches virtual memory notifications via `notify_vm_op` [syscalls.c:171-172](), and updates `global_data.brk` [syscalls.c:173]().
- **`mmap`, `mprotect`, `munmap`**: Intercepted to track page permission changes, anonymous/file-backed mappings, and unmappings, ensuring that internal metadata and code cache regions remain synchronized.

```mermaid
graph TD
    subcode2 ["Memory Emulation Code Entities"]
    BRK["emulate_brk"] --> LCK["pthread_mutex_lock"]
    LCK --> REMAP["mremap"]
    REMAP --> NOTIFY["notify_vm_op"]
    NOTIFY --> UNLCK["pthread_mutex_unlock"]
```
*Figure 2: `emulate_brk` Implementation and Notification Pipeline.*
Sources: `syscalls.c` [syscalls.c:146-181]()

Sources: `syscalls.c` [syscalls.c:146-181]()

## Thread Creation and Cloning Support
Multi-threading in MAMBO relies on intercepting `clone`-family system calls and initializing per-thread structures, TLS, and execution stacks.

- **`dbm_create_thread`**: Allocates a new thread control block using `allocate_thread_data`, initializes it via `init_thread`, records clone return addresses, parent thread IDs, and argument structures, and spawns a detached POSIX thread executing `new_thread_trampoline` [syscalls.c:115-144]().
- **`dbm_start_thread_pth`**: Serves as the entry point for newly created threads. It sets `current_thread`, retrieves the thread ID via `syscall(__NR_gettid)`, configures thread-set TID pointers (`CLONE_PARENT_SETTID`, `CLONE_CHILD_SETTID`, `CLONE_CHILD_CLEARTID`), copies architecture-specific saved registers to the child stack for ARM, AArch64, or RISC-V, executes memory barriers (`DMB SY` or `fence`), registers the thread with `register_thread`, scans the return address, and enters the execution engine via `th_enter` [syscalls.c:52-113](). Stack offsets and frame sizes for syscall wrappers are defined in `syscalls.h` [syscalls.h:20-44]().

```mermaid
graph TD
    subcode3 ["Thread Creation Code Entities"]
    DCT["dbm_create_thread"] --> ATD["allocate_thread_data"]
    ATD --> IT["init_thread"]
    IT --> PTC["pthread_create"]
    PTC --> DST["dbm_start_thread_pth"]
    DST --> RT["register_thread"]
    RT --> SCN["scan"]
    SCN --> TE["th_enter"]
```
*Figure 3: Thread Initialization and Entry Flow.*
Sources: `syscalls.c` [syscalls.c:52-144](), `syscalls.h` [syscalls.h:20-44]()

Sources: `syscalls.c` [syscalls.c:52-144](), `syscalls.h` [syscalls.h:20-44]()

---

# Page: Low-level Runtime Helpers

# Low-level Runtime Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.c](common.c)
- [common.h](common.h)
- [scanner_public.h](scanner_public.h)
- [util.S](util.S)
- [util.h](util.h)

</details>



## Purpose and Scope
This page details the low-level runtime helpers, assembly stubs, and core data structures implemented in `util.S`, `util.h`, `common.c`, and `common.h`. These routines provide architecture-independent and architecture-specific infrastructure for thread context switching, raw system call invocation, signal interception, lock-free atomics, memory region tracking via interval maps, and hash-based code cache lookups.

---

## 1. Thread Transitions and Execution Stubs

MAMBO relies on low-level assembly routines to bootstrap client execution, perform context switches between the host runtime and the code cache, and manage thread lifecycles across ARM (A32/T32), AArch64, and RISC-V architectures.

*   `dbm_client_entry`: Initialises client execution context by setting up stack pointers and branch registers, then branching to the target application or client entry point [util.S:29-63]().
*   `th_enter`: Restores thread register states from the thread control block and transfers control to the code cache or target address [util.S:66-134]().
*   `new_thread_trampoline`: Acts as the starting wrapper for newly spawned threads, capturing the stack pointer and routing control to `dbm_start_thread_pth` [util.S:136-159]().
*   `return_with_sp`: Restores a given stack pointer and pops preserved registers to return from runtime helper routines [util.S:161-178]().

### Diagram: Thread Entry and Activation Routing
```mermaid
graph TD
  A["Client Entry Point"] -->|Calls| B["dbm_client_entry"]
  C["Thread Creation"] -->|Spawns| D["new_thread_trampoline"]
  D -->|Routes to| E["dbm_start_thread_pth"]
  F["Cache Dispatcher"] -->|Restores Context| G["th_enter"]
  G -->|Branches to| H["Code Cache Fragment"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [util.S:29-178](), [util.h:24-50]()*

---

## 2. System Calls and Signal Handling

Low-level kernel interaction helpers bypass standard library wrappers or handle asynchronous signals intercepted inside the dynamic binary translator.

*   `raw_syscall`: Executes a system call directly using architectural instructions (`SVC` on ARM/AArch64, `ecall` on RISC-V) without setting `errno` [util.S:180-221](), [util.h:43-44]().
*   `signal_trampoline`: Intercepts POSIX signals, preserves scratch and argument registers on the stack, and invokes `signal_dispatcher` [util.S:223-275](), [util.h:45](). If the dispatcher returns a custom target, execution resumes there; otherwise, it falls back to `__NR_rt_sigreturn` [util.S:236-239](), [util.S:270-273]().

### Summary of System Call Dispatch Across Architectures
| Architecture | Register Setup | Instruction | Source Citation |
| :--- | :--- | :--- | :--- |
| **ARM (A32/T32)** | `R7 = syscall_number`, arguments in `R0`-`R6` | `SVC 0` | [util.S:185-196]() |
| **AArch64** | `W8/X8 = syscall_number`, arguments in `X0`-`X7` | `SVC 0` | [util.S:197-208]() |
| **RISC-V** | `a7 = syscall_number`, arguments in `a0`-`a6` | `ecall` | [util.S:209-220]() |

*Sources: [util.S:180-275](), [util.h:43-45]()*

---

## 3. Atomic Operations

MAMBO implements lock-free atomic arithmetic primitives to support concurrent counters, profiling plugins, and thread synchronisation across multiple cores.

*   `atomic_increment_u32` / `atomic_increment_u64`: Atomically adds an increment to a memory location [util.S:277-315](). On ARM A32/T32, this uses exclusive load/store loops (`LDREXD`/`STREXD`) [util.S:286-292](); on AArch64, `LDXR`/`STXR` loops [util.S:300-303](); and on RISC-V with atomic extensions, `amoadd.d` [util.S:307-310]().
*   Inline wrappers (`atomic_increment_i32`, `atomic_increment_i64`, `atomic_increment_uptr`) cast types appropriately in `util.h` [util.h:29-41]().

*Sources: [util.S:277-315](), [util.h:25-41]()*

---

## 4. Common Data Structures and Utilities

`common.c` and `common.h` provide foundational container types and mathematical helpers used throughout the DBM engine.

### Hash Table
The hash table maps original program instruction addresses to code cache fragment addresses [common.h:40-50](). To optimize inline hash lookups without complex wraparound logic during linear probing, the table includes overprovisioned slots (`CODE_CACHE_HASH_OVERP`) [common.c:64-84]().
*   `hash_init`: Initializes hash table metadata and zeroes entry keys [common.c:111-118]().
*   `hash_lookup`: Performs linear probing up to the valid table boundary to retrieve a mapped value [common.c:67-84]().
*   `hash_add`: Inserts or updates key-value pairs, handling collisions and checking for index overflows [common.c:86-109]().

### Linked List Pool
Fixed-size linked list pools manage memory blocks efficiently without frequent dynamic heap allocations [common.h:52-62]().
*   `linked_list_init`: Chains pool entries into a free list [common.c:122-132]().
*   `linked_list_alloc`: Unlinks and returns the next available entry from the free list [common.c:134-142]().

### Interval Map
The interval map tracks virtual memory regions (e.g., loaded ELF segments, mapped pages, file descriptors) protected by a `pthread_mutex_t` [common.h:64-75]().
*   `interval_map_init`: Allocates entry arrays and initializes the internal mutex [common.c:183-197]().
*   `interval_map_add`: Inserts new memory intervals, detecting and merging overlapping regions while managing file descriptors via `dup()` [common.c:199-244]().

### Inline Math and Memory Helpers
*   `align_lower` / `align_higher`: Adjust addresses to specified boundaries [common.h:98-111]().
*   `is_offset_within_range`: Validates whether relative branch offsets fall within architecture-specific limits [common.h:113-115]().
*   `try_memcpy`: Safely copies memory blocks [common.h:96]().

### Diagram: Core Data Structure Management
```mermaid
graph TD
  A["Fragment Address"] -->|Hashed via GET_INDEX| B["hash_lookup"]
  B -->|Returns Cached Block| C["Code Cache"]
  D["Memory Region Allocation"] -->|Managed by| E["interval_map_add"]
  E -->|Protected by Mutex| F["interval_map Struct"]
  G["Dynamic Pool Request"] -->|Allocates from| H["linked_list_alloc"]
  H -->|Returns Entry| I["Pool Free List"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [common.c:46-244](), [common.h:40-116]()*

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/load_store.c](api/load_store.c)
- [arch/aarch32/dispatcher_aarch32.c](arch/aarch32/dispatcher_aarch32.c)
- [arch/aarch32/scanner_a32.c](arch/aarch32/scanner_a32.c)
- [arch/aarch32/scanner_t32.c](arch/aarch32/scanner_t32.c)
- [arch/aarch64/scanner_a64.c](arch/aarch64/scanner_a64.c)
- [arch/riscv/dispatcher_riscv.c](arch/riscv/dispatcher_riscv.c)
- [arch/riscv/riscv_traces.c](arch/riscv/riscv_traces.c)
- [arch/riscv/riscv_traces.h](arch/riscv/riscv_traces.h)
- [arch/riscv/scanner_riscv.c](arch/riscv/scanner_riscv.c)
- [plugins/memcheck/naive_stdlib.c](plugins/memcheck/naive_stdlib.c)
- [traces_common.c](traces_common.c)

</details>



MAMBO is designed with a modular architecture layer that abstracts instruction set architecture (ISA) specific details, allowing dynamic binary modification (DBM) across ARM (A32/T32), AArch64, and RISC-V. Instruction decoding, encoding, basic block scanning, and runtime dispatching are partitioned into per-architecture directories. Furthermore, low-level instruction decoding and encoding primitives are auto-generated via the Program Instrumentation Engine (`pie/`) submodule.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AArch32 Scanner"] --> B["Dispatcher A32/T32"]
        C["AArch64 Scanner"] --> D["Dispatcher A64"]
        E["RISC-V Scanner"] --> F["Dispatcher RISC-V"]
    end
    subgraph "Code Entity Space"
        G["arch/aarch32/scanner_a32.c"] --> H["arch/aarch32/dispatcher_aarch32.c"]
        I["arch/aarch64/scanner_a64.c"] --> J["arch/aarch64/dispatcher_aarch64.c"]
        K["arch/riscv/scanner_riscv.c"] --> L["arch/riscv/dispatcher_riscv.c"]
    end
    A -.-> G
    B -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
```
Sources: `arch/aarch32/scanner_a32.c:1-207` [arch/aarch32/scanner_a32.c](), `arch/aarch32/dispatcher_aarch32.c:1-180` [arch/aarch32/dispatcher_aarch32.c](), `arch/riscv/scanner_riscv.c:1-213` [arch/riscv/scanner_riscv.c](), `arch/riscv/dispatcher_riscv.c:1-169` [arch/riscv/dispatcher_riscv.c]()

---

## 3.1 AArch32 (A32/T32) Scanners

The AArch32 backend supports both 32-bit ARM (`A32`) and 32-bit Thumb (`T32`) instruction sets. The scanners (`scan_a32` and `scan_t32`) translate application basic blocks into the code cache while handling complex edge cases such as Thumb `IT` (If-Then) execution blocks [arch/aarch32/scanner_t32.c:57-120](), PC-relative loads/fixups [arch/aarch32/scanner_a32.c:130-162](), and interworking branches. Block exits and linking are managed by `dispatcher_aarch32` [arch/aarch32/dispatcher_aarch32.c:61-180]().

For deep technical details, instruction translation rules, and state management, see [AArch32 (A32/T32) Scanners](#3.1).

Sources: `arch/aarch32/scanner_a32.c:1-207` [arch/aarch32/scanner_a32.c](), `arch/aarch32/scanner_t32.c:1-190` [arch/aarch32/scanner_t32.c](), `arch/aarch32/dispatcher_aarch32.c:1-180` [arch/aarch32/dispatcher_aarch32.c]()

---

## 3.2 AArch64 Scanner

The AArch64 scanner (`scan_a64`) processes 64-bit fixed-width ARMv8 instructions. It handles register mapping, conditional branch translations (`a64_cc_branch`) [arch/aarch64/scanner_a64.c:59-63](), and inline hash lookup (IHL) generation for unlinked indirect branches. The corresponding `dispatcher_aarch64` resolves cache misses and manages code cache patching for direct and indirect control transfers.

For deep technical details, see [AArch64 Scanner](#3.2).

Sources: `arch/aarch64/scanner_a64.c:1-199` [arch/aarch64/scanner_a64.c]()

---

## 3.3 RISC-V Support

RISC-V support introduces RV64/RV32 instruction scanning (`scanner_riscv.c`), specialized trace recording (`riscv_traces.c`) [arch/riscv/riscv_traces.c:44-93](), and a dedicated dispatcher (`dispatcher_riscv.c`) [arch/riscv/dispatcher_riscv.c:149-168](). Due to RISC-V's variable-length compressed (`C` extension) and standard instructions, the RISC-V backend implements custom immediate decoding helpers (`riscv_decode_j_imm`, `riscv_decode_b_imm`) [arch/riscv/scanner_riscv.c:81-97]() and branch linking algorithms [arch/riscv/dispatcher_riscv.c:28-80]().

For deep technical details and current architectural limitations, see [RISC-V Support](#3.3).

Sources: `arch/riscv/scanner_riscv.c:1-213` [arch/riscv/scanner_riscv.c](), `arch/riscv/dispatcher_riscv.c:1-169` [arch/riscv/dispatcher_riscv.c](), `arch/riscv/riscv_traces.c:1-177` [arch/riscv/riscv_traces.c]()

---

## 3.4 PIE Encoder/Decoder Generation

MAMBO avoids hand-written bit-manipulation for instruction decoding by utilizing the Program Instrumentation Engine (`pie/`) submodule. Instruction definitions are specified in text files, from which Ruby generators emit C source headers for decoders, encoders, and field extractors. Additionally, `api/generate_emit_wrapper.rb` processes these specifications to produce architecture-specific emission wrappers (`emit_*.c/h`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction Spec Files"] --> B["Ruby Generators"]
        B --> C["Encoders and Decoders"]
        C --> D["Emit Wrappers"]
    end
    subgraph "Code Entity Space"
        E["pie/*.txt"] --> F["pie/generate*.rb"]
        F --> G["pie/pie-*-decoder.h"]
        G --> H["api/generate_emit_wrapper.rb"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `api/load_store.c:21-36` [api/load_store.c](), `arch/riscv/scanner_riscv.c:49-51` [arch/riscv/scanner_riscv.c]()

For deep technical details on the `pie/` submodule and code generation pipeline, see [PIE Encoder/Decoder Generation](#3.4).

Sources: `api/load_store.c:21-36` [api/load_store.c](), `arch/riscv/scanner_riscv.c:49-51` [arch/riscv/scanner_riscv.c]()

---

# Page: AArch32 (A32/T32) Scanners

# AArch32 (A32/T32) Scanners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/load_store.c](api/load_store.c)
- [arch/aarch32/dispatcher_aarch32.S](arch/aarch32/dispatcher_aarch32.S)
- [arch/aarch32/dispatcher_aarch32.c](arch/aarch32/dispatcher_aarch32.c)
- [arch/aarch32/scanner_a32.c](arch/aarch32/scanner_a32.c)
- [arch/aarch32/scanner_t32.c](arch/aarch32/scanner_t32.c)
- [arch/aarch64/dispatcher_aarch64.S](arch/aarch64/dispatcher_aarch64.S)
- [arch/aarch64/dispatcher_aarch64.c](arch/aarch64/dispatcher_aarch64.c)
- [arch/aarch64/scanner_a64.c](arch/aarch64/scanner_a64.c)
- [plugins/memcheck/naive_stdlib.c](plugins/memcheck/naive_stdlib.c)

</details>



## Purpose and Scope
This page details the implementation of the AArch32 dynamic binary translation and scanning layer in MAMBO, covering both A32 (ARM instruction set) and T32 (Thumb instruction set) architectures. It explains instruction-by-instruction translation, complex control constructs such as Thumb IT (If-Then) blocks, PC-relative fixups required due to code relocation into the code cache, branch handling, and runtime fragment linking via `dispatcher_aarch32`.

---

## 1. Architectural Overview of AArch32 Scanners
MAMBO maintains separate scanner implementations for the 32-bit ARM instruction sets: `arch/aarch32/scanner_a32.c` handles 32-bit A32 instructions, while `arch/aarch32/scanner_t32.c` processes T32 (Thumb-16 and Thumb-32) instructions. Both scanners rely on the generated PIE (Position-Independent Expression) decoder, encoder, and field decoder subsystems (`pie/pie-arm-*` and `pie/pie-thumb-*`) to decode incoming application binary instructions and emit modified instructions into the thread-local code cache.

```mermaid
graph TD
  App["Application Binary (A32/T32)"] --> Decoder["PIE Decoders (pie/pie-arm-decoder.h / pie/pie-thumb-decoder.h)"]
  Decoder --> ScannerA32["A32 Scanner (arch/aarch32/scanner_a32.c)"]
  Decoder --> ScannerT32["T32 Scanner (arch/aarch32/scanner_t32.c)"]
  ScannerA32 --> Encoder["PIE Encoders (pie/pie-arm-encoder.h / pie/pie-thumb-encoder.h)"]
  ScannerT32 --> Encoder
  Encoder --> CodeCache["Thread Code Cache"]
```
*Sources: [arch/aarch32/scanner_a32.c:21-42](), [arch/aarch32/scanner_t32.c:21-47]()*

---

## 2. Instruction Translation and PC-Relative Fixups
Because instructions are relocated from their original memory addresses into a dynamic code cache, any instruction that implicitly or explicitly depends on the Program Counter (`PC`) requires special handling.

In A32 and T32 architectures, the `PC` reads as the address of the current instruction plus 8 bytes (A32) or 4 bytes (T32). When scanning PC-relative loads or branches (such as `LDR (literal)`), the scanner intercepts the instruction and translates it to compute against the original application address rather than the code cache address. For example, Thumb scanning uses `get_original_pc()` to calculate correct offsets:
```c
#define get_original_pc() (((uint32_t)read_address + 4) & 0xFFFFFFFC)
```
*Sources: [arch/aarch32/scanner_t32.c:55-55]()*

Helper functions like `arm_copy_to_reg_32bit()` and `arm_add_sub_32_bit()` allow the scanner to materialize arbitrary 32-bit constants and target addresses into scratch registers using sequences of `MOVW` and `MOVT` operations [arch/aarch32/scanner_a32.c:59-71]().

Sources:
- `arch/aarch32/scanner_a32.c`
- `arch/aarch32/scanner_t32.c`

---

## 3. IT (If-Then) Block Handling in Thumb (`scan_t32`)
Thumb-2 conditional execution relies on IT blocks, which govern up to four subsequent instructions with conditional execution flags. When MAMBO modifies, instruments, or inserts exit branches inside an IT block, the IT block's mask and condition state must be precisely preserved or split.

The structure `thumb_it_state` tracks the active IT block context during scanning:
```c
typedef struct {
  int cond_inst_after_it;
  uint16_t *it_inst_addr;
  uint32_t it_cond;
  uint32_t it_mask;
  uint32_t it_initial_mask;
  bool is_overwritten;
} thumb_it_state;
```
*Sources: [arch/aarch32/scanner_t32.c:122-129]()*

When an instruction inside an IT block is instrumented or causes a control transfer, macros `modify_in_it_pre` and `modify_in_it_post` [arch/aarch32/scanner_t32.c:57-120]() adjust the preceding `IT` instruction's mask and length. If necessary, `it_clip_len()` [arch/aarch32/scanner_t32.c:144-164]() shortens or re-encodes the `IT` instruction via `thumb_it16()` to maintain architectural validity.

```mermaid
graph TD
  Start["Scan Thumb Instruction"] --> InIT{"Inside IT Block?"}
  InIT -- Yes --> PreCheck["modify_in_it_pre: Adjust/Split IT mask"]
  PreCheck --> Trans["Translate Instruction & Insert Instrumentation"]
  InIT -- No --> Trans
  Trans --> PostCheck{"Remaining IT Instructions?"}
  PostCheck -- Yes --> ModifyPost["modify_in_it_post: Emit new IT instruction for remainder"]
  PostCheck -- No --> Done["Continue Basic Block Scan"]
  ModifyPost --> Done
```
*Sources: [arch/aarch32/scanner_t32.c:57-120]()*

Sources:
- `arch/aarch32/scanner_t32.c`

---

## 4. Branch Handling and Exits
Basic block termination in A32 and T32 involves saving thread context and jumping to the dispatcher if a target block is not yet resident or linked in the code cache.

### Context Saving and Stubs
`arm_branch_save_context()` allocates stack space in the dispatch results area, saves scratch registers `r0`-`r3`, and positions the stack pointer for dispatcher invocation [arch/aarch32/scanner_a32.c:114-128](). `arm_branch_jump()` constructs the sequence that loads the target basic block index into `r1` and branches to `thread_data->dispatcher_addr` [arch/aarch32/scanner_a32.c:130-162]().

```c
void arm_simple_exit(dbm_thread *thread_data, uint32_t **o_write_p, int bb_index,
                     uint32_t offset, uint32_t *read_address, uint32_t cond) {
  uint32_t *write_p = *o_write_p;
  arm_branch_save_context(thread_data, &write_p, false);
  arm_branch_jump(thread_data, &write_p, bb_index, offset, read_address,
                  cond, SETUP|REPLACE_TARGET|INSERT_BRANCH);
  *o_write_p = write_p;
}
```
*Sources: [arch/aarch32/scanner_a32.c:164-171]()*

Sources:
- `arch/aarch32/scanner_a32.c`

---

## 5. The AArch32 Dispatcher (`dispatcher_aarch32`)
When a basic block exit stub is executed, control transfers to `dispatcher_trampoline` in `arch/aarch32/dispatcher_aarch32.S` and subsequently to `dispatcher_aarch32()` in `arch/aarch32/dispatcher_aarch32.c`.

### Dispatcher Execution Flow
1. **Context Preservation**: `dispatcher_trampoline` saves general-purpose registers (`r3-r6`, `r9`, `r12`, `lr`) and NEON floating-point registers (`d0-d7`, `d16-d31`) [arch/aarch32/dispatcher_aarch32.S:38-42]().
2. **Lookup / Scan**: `dispatcher()` locates or triggers the scanning of the target basic block (`lookup_or_scan`).
3. **Cache Linking**: `dispatcher_aarch32()` examines the `exit_type` (e.g., `tbb`, `tbh`, `uncond_imm_thumb`, `cond_imm_arm`) and patches the code cache exit branch to point directly to the target block's entry address for subsequent executions.

```mermaid
sequenceDiagram
  participant AppCC as "Code Cache (Exit Stub)"
  participant AsmDisp as "dispatcher_trampoline (dispatcher_aarch32.S)"
  participant CDisp as "dispatcher_aarch32 (dispatcher_aarch32.c)"
  participant Engine as "Core DBM Engine (dbm.c)"

  AppCC->>AsmDisp: Jump on miss / unlinked branch (passing bb_index & target)
  AsmDisp->>AsmDisp: Save CPU registers & NEON state (VPUSH)
  AsmDisp->>CDisp: Call dispatcher(thread_data, source_index, exit_type, target, block_address)
  CDisp->>Engine: lookup_or_scan(thread_data, target)
  Engine-->>CDisp: Return block_address
  CDisp->>CDisp: Patch code cache exit branch (Direct Linkage)
  CDisp-->>AsmDisp: Return
  AsmDisp->>AsmDisp: Restore registers (VPOP, POP)
  AsmDisp->>AppCC: Branch to target block in code cache (checked_cc_return)
```
*Sources: [arch/aarch32/dispatcher_aarch32.S:33-79](), [arch/aarch32/dispatcher_aarch32.c:61-180]()*

Sources:
- `arch/aarch32/dispatcher_aarch32.c`
- `arch/aarch32/dispatcher_aarch32.S`

---

# Page: AArch64 Scanner

# AArch64 Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/load_store.c](api/load_store.c)
- [arch/aarch32/dispatcher_aarch32.S](arch/aarch32/dispatcher_aarch32.S)
- [arch/aarch32/dispatcher_aarch32.c](arch/aarch32/dispatcher_aarch32.c)
- [arch/aarch32/scanner_a32.c](arch/aarch32/scanner_a32.c)
- [arch/aarch32/scanner_t32.c](arch/aarch32/scanner_t32.c)
- [arch/aarch64/dispatcher_aarch64.S](arch/aarch64/dispatcher_aarch64.S)
- [arch/aarch64/dispatcher_aarch64.c](arch/aarch64/dispatcher_aarch64.c)
- [arch/aarch64/scanner_a64.c](arch/aarch64/scanner_a64.c)
- [plugins/memcheck/naive_stdlib.c](plugins/memcheck/naive_stdlib.c)

</details>



## Purpose and Scope
This page details the AArch64 scanner implementation in MAMBO, covering instruction translation rules (`scan_a64`), branch types and helpers, inline hash lookup (IHL), and the runtime dispatcher implementation (`dispatcher_aarch64.c` and `dispatcher_aarch64.S`). It describes how dynamic binary modification is performed on AArch64 targets, including context preservation, instruction decoding via the PIE layer, and fragment cache linking.

Sources: `arch/aarch64/scanner_a64.c:1-53]`, `arch/aarch64/dispatcher_aarch64.c:1-58]`, `arch/aarch64/dispatcher_aarch64.S:1-42]`

---

## 1. Instruction Scanning and Translation Rules (`scan_a64`)
The AArch64 scanner processes blocks of application instructions, decoding them using the PIE A64 decoder and encoder layers (`pie/pie-a64-decoder.h`, `pie/pie-a64-encoder.h`, `pie/pie-a64-field-decoder.h`). Instructions are analyzed for control flow changes, loads/stores, and system calls, then emitted into the thread-specific code cache.

During scanning, helper functions such as `a64_copy_to_reg_64bits` [arch/aarch64/scanner_a64.c:118-143]() are used to materialize 64-bit constants into registers using `MOVZ` and `MOVK` sequences. Space constraints are continuously checked to ensure adequate buffer capacity before emitting translation blocks (`MIN_FSPACE`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    AppInst["ApplicationInstruction"] --> Decoder["pie-a64-decoder.h"]
    Decoder --> ScanA64["scan_a64 / scanner_a64.c"]
    ScanA64 --> CheckSpace["a64_check_free_space"]
    ScanA64 --> Emit["pie-a64-encoder.h"]
    Emit --> CodeCache["CodeCacheBuffer"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: AArch64 Instruction Translation Flow*

Sources: `arch/aarch64/scanner_a64.c:30-46]`, `arch/aarch64/scanner_a64.c:118-143]`

---

## 2. Branch Types and Helpers
Control transfer instructions in AArch64 are classified into specific `branch_type` categories. The scanner emits specialized helper sequences to handle direct, conditional, and bit-test branches:

* **Unconditional Branch (`uncond_imm_a64`)**: Handled via `a64_branch_helper` and `a64_b_helper` [arch/aarch64/scanner_a64.c:47-57](), ensuring target offsets fall within the $\pm 128\text{MB}$ range limit of AArch64 `B`/`BL` instructions.
* **Conditional Branch (`cond_imm_a64`)**: Checked and generated using `a64_b_cond_helper` [arch/aarch64/scanner_a64.c:69-75](), constrained to $\pm 1\text{MB}$ ranges.
* **Compare and Branch (`cbz_a64`)**: Uses `a64_cbz_cbnz_helper` [arch/aarch64/scanner_a64.c:77-86]() to encode `CBZ` or `CBNZ` operations based on register size (`sf`) and register target (`rt`).
* **Test Bit and Branch (`tbz_a64`)**: Uses `a64_tbz_tbnz_helper` [arch/aarch64/scanner_a64.c:98-105]() for bit-test conditional jumps within a $\pm 32\text{KB}$ range.

```mermaid
graph TD
    sub3["NaturalLanguageSpace"]
    sub4["CodeEntitySpace"]

    BranchType["BranchExitType"] --> DispatcherA64["dispatcher_aarch64 / dispatcher_aarch64.c"]
    DispatcherA64 --> CheckCond["insert_cond_exit_branch"]
    CheckCond -->|uncond_imm_a64| UncondHelper["a64_cc_branch"]
    CheckCond -->|cond_imm_a64| CondHelper["a64_b_cond_helper"]
    CheckCond -->|cbz_a64| CbzHelper["a64_cbz_cbnz_helper6"]
    CheckCond -->|tbz_a64| TbzHelper["a64_tbz_tbnz_helper"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Branch Classification and Exit Insertion Logic*

Sources: `arch/aarch64/scanner_a64.c:47-113]`, `arch/aarch64/dispatcher_aarch64.c:35-58]`

---

## 3. Inline Hash Lookup (IHL)
To minimize the overhead of exiting the code cache and invoking the full C dispatcher (`dispatcher`), MAMBO supports Inline Hash Lookup (IHL). IHL computes a direct hash of the target PC against a table situated near the basic block entry. If a cache hit occurs, execution resumes immediately in the target code cache fragment without switching back to thread context management routines. On a cache miss, execution falls through to the standard dispatcher lookup stub.

Sources: `arch/aarch64/scanner_a64.c:152-198]`, `arch/aarch64/dispatcher_aarch64.c:60-127]`

---

## 4. Dispatcher and Assembly Entry Stubs (`dispatcher_aarch64`)
When control must leave the code cache (e.g., due to an unlinked branch or system call), execution transfers to `dispatcher_trampoline` defined in `arch/aarch64/dispatcher_aarch64.S`.

### Register Preservation and Context Switching
The assembly stub preserves general-purpose registers, Neon SIMD/floating-point registers, and system flags (`NZCV`, `FPCR`, `FPSR`) before handing control over to the C runtime functions:

* `push_neon` / `pop_neon`: Saves and restores `Q0` through `Q31` [arch/aarch64/dispatcher_aarch64.S:24-62]().
* `push_x4_x21` / `pop_x4_x21`: Preserves callee-saved and scratch general-purpose registers [arch/aarch64/dispatcher_aarch64.S:64-88]().
* `dispatcher_trampoline`: Sets up stack pointers, loads `dispatcher_addr`, and invokes `dispatcher` [arch/aarch64/dispatcher_aarch64.S:90-123]().
* `checked_cc_return`: Inspects pending thread signals (`th_is_pending_ptr`) before returning execution into the code cache via register `X0` [arch/aarch64/dispatcher_aarch64.S:257-264]().

Sources: `arch/aarch64/dispatcher_aarch64.S:21-123]`, `arch/aarch64/dispatcher_aarch64.S:257-272]`

---

# Page: RISC-V Support

# RISC-V Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/riscv/dispatcher_riscv.S](arch/riscv/dispatcher_riscv.S)
- [arch/riscv/dispatcher_riscv.c](arch/riscv/dispatcher_riscv.c)
- [arch/riscv/riscv_traces.c](arch/riscv/riscv_traces.c)
- [arch/riscv/riscv_traces.h](arch/riscv/riscv_traces.h)
- [arch/riscv/scanner_riscv.c](arch/riscv/scanner_riscv.c)
- [syscalls.h](syscalls.h)
- [traces_common.c](traces_common.c)

</details>



## Purpose and Scope
This page details MAMBO's dynamic binary modification (DBM) support for the RISC-V architecture (RV32 and RV64). It covers instruction decoding and translation in `scanner_riscv.c`, the runtime dispatcher and stub linking logic in `dispatcher_riscv.S` and `dispatcher_riscv.c`, hot-path trace compilation in `riscv_traces.c`, and platform limitations regarding register contexts, instruction length variants (compressed 16-bit instructions vs standard 32-bit instructions), and branch offset ranges.

Sources: [arch/riscv/scanner_riscv.c:1-54](), [arch/riscv/dispatcher_riscv.c:1-26](), [arch/riscv/riscv_traces.c:1-27]()

---

## 1. RISC-V Scanner Implementation (`scanner_riscv.c`)

The RISC-V scanner parses standard 32-bit instructions as well as 16-bit compressed instructions (`C` extension). It uses instruction specifications generated via the `pie/` submodule (`pie-riscv-decoder.h`, `pie-riscv-encoder.h`, `pie-riscv-field-decoder.h`). 

Because RISC-V encodes branch and jump immediates across non-contiguous bitfields depending on the instruction format (e.g., CB-type, B-type, J-type, CJ-type), the scanner provides dedicated immediate decoding and creation helper routines:
* `riscv_decode_cj_imm`: Decodes compressed jump immediates [arch/riscv/scanner_riscv.c:56-68]().
* `riscv_decode_cb_offset`: Decodes compressed conditional branch offsets [arch/riscv/scanner_riscv.c:71-79]().
* `riscv_decode_b_imm`: Decodes standard 32-bit branch offsets [arch/riscv/scanner_riscv.c:81-88]().
* `riscv_decode_j_imm`: Decodes standard 32-bit jump offsets [arch/riscv/scanner_riscv.c:90-97]().

Similarly, helper functions like `riscv_create_cb_imm_pair` [arch/riscv/scanner_riscv.c:99-112]() and `riscv_create_b_imm_pair` [arch/riscv/scanner_riscv.c:114-126]() repackage raw offsets into encoder-expected bitfields.

### Stack Management Helpers
To handle runtime spills, saving register state, and constructing stack frames inside the code cache, `scanner_riscv.c` implements `riscv_push_offset` [arch/riscv/scanner_riscv.c:158-180](), `riscv_push` [arch/riscv/scanner_riscv.c:182-184](), and `riscv_pop` [arch/riscv/scanner_riscv.c:186-213](). `riscv_pop` makes use of compressed load-stack-pointer instructions (`c_lwsp` / `c_ldsp`) when the compressed extension is enabled (`__riscv_compressed`).

```c
void riscv_push(uint16_t **o_write_p, uint32_t regs);
void riscv_pop(uint16_t **o_write_p, uint32_t regs);
```

Sources: [arch/riscv/scanner_riscv.c:45-213]()

---

## 2. Dispatcher and Fragment Linking (`dispatcher_riscv.S` & `dispatcher_riscv.c`)

When a basic block exits or misses an inline cache lookup, control transfers to the runtime dispatcher via assembly stubs.

### Assembly Dispatcher Stubs (`dispatcher_riscv.S`)
The stub infrastructure saves caller-saved general-purpose registers and floating-point registers before entering the C-level dispatcher.

```mermaid
title "RISC-V Dispatcher Trampoline Flow"

graph TD
    A["Basic Block Exit"] --> B["dispatcher_trampoline"]
    B --> C["push_caller_saved_registers"]
    B --> D["push_fp"]
    B --> E["frcsr / frflags / frrm"]
    E --> F["Load disp_thread_data & dispatcher_addr"]
    F --> G["dispatcher() C Function"]
    
    sub:Sources ["Sources: arch/riscv/dispatcher_riscv.S:36-216"]
```

* `push_caller_saved_registers`: Saves registers `a3`-`a7` and `t0`-`t6` onto the stack [arch/riscv/dispatcher_riscv.S:36-50]().
* `push_fp`: If floating-point extensions (`__riscv_flen`) are active, saves `f0`-`f31` [arch/riscv/dispatcher_riscv.S:81-116]().
* `dispatcher_trampoline`: Sets up stack slots for target registers, saves floating-point control and status registers (`frcsr`, `frflags`, `frrm`), loads `tp` (MAMBO thread pointer) and `gp` (global pointer), and invokes the runtime dispatcher [arch/riscv/dispatcher_riscv.S:157-216]().

Stack sizing for system call wrapping on RISC-V is defined in `syscalls.h`:
```c
#define SYSCALL_WRAPPER_STACK_OFFSET (3+2+27)
#define SYSCALL_WRAPPER_FRAME_SIZE   (SYSCALL_WRAPPER_STACK_OFFSET + 32)
```
Sources: [arch/riscv/dispatcher_riscv.S:36-216](), [syscalls.h:37-44]()

### Code Cache Fragment Linking (`dispatcher_riscv.c`)
To minimize dispatcher overhead, MAMBO links translated blocks directly using `riscv_link_to` [arch/riscv/dispatcher_riscv.c:82-99]() and `riscv_link_branch` [arch/riscv/dispatcher_riscv.c:101-147](). 

```mermaid
title "Code Entity Space: Fragment Linking Logic"

graph TD
    A["dispatcher_riscv"] --> B{"exit_type"}
    B -->|branch_riscv| C["riscv_link_branch"]
    B -->|jal_riscv| D["riscv_link_to"]
    C --> E["riscv_branch_helper"]
    C --> F["riscv_link_to (fallthrough)"]
    D --> G["riscv_jal_helper / riscv_jalr_helper"]
    
    sub:Sources ["Sources: arch/riscv/dispatcher_riscv.c:82-168"]
```

Depending on whether target and fallthrough translation addresses fall within a $\pm4\text{KiB}$ or $\pm1\text{MiB}$ range, `riscv_link_branch` chooses between a direct conditional branch, a relocated jump instruction, or an `AUIPC`/`JALR` long-jump sequence.

Sources: [arch/riscv/dispatcher_riscv.c:27-168]()

---

## 3. RISC-V Trace Support (`riscv_traces.c`)

MAMBO supports hot-path trace generation for RISC-V to group frequently executed basic blocks into linear execution traces.

### Trace Management Functions
* `trace_record_exit`: Appends an exit condition record to `thread_data->active_trace.exits` when a trace encounters a side exit [arch/riscv/riscv_traces.c:44-57]().
* `riscv_jump_to`: Generates a direct `JAL` when within range, falling back to a register push (`a0`, `a1`) and `JALR` sequence for wider targets [arch/riscv/riscv_traces.c:59-66]().
* `install_trace`: Finalizes a recorded trace, iterates over incoming links (`cc_link`) from source basic blocks, updates branch targets to jump directly into the trace cache via `patch_trace_branches`, and registers the trace entry address in the hash table [arch/riscv/riscv_traces.c:95-177]().

Sources: [arch/riscv/riscv_traces.c:44-177]()

---

## 4. Current Limitations & Architecture Quirks

1. **RV128 Unsupported:** The architecture dispatchers and encoders explicitly disallow 128-bit RISC-V configurations (`#error "Risc-V 128-bit no implemented"`) [arch/riscv/dispatcher_riscv.S:32-34]().
2. **Branch Range Restrictions:** Direct conditional branches in RISC-V have a limited immediate range ($\pm4\text{KiB}$). If linked targets reside further away in the code cache, MAMBO must inject trampoline sequences involving `AUIPC` and `JALR`, increasing code expansion [arch/riscv/dispatcher_riscv.c:27-80]().
3. **Floating Point and Vector Registers:** While standard scalar and FP (`f0`-`f31`) state are saved and restored in `dispatcher_riscv.S`, full Vector Extension (`V`) register preservation is not natively integrated into the default DBM context switch stubs.

Sources: [arch/riscv/dispatcher_riscv.S:32-34](), [arch/riscv/dispatcher_riscv.c:27-80]()

---

# Page: PIE Encoder/Decoder Generation

# PIE Encoder/Decoder Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/generate_emit_wrapper.rb](api/generate_emit_wrapper.rb)
- [pie/a64.txt](pie/a64.txt)
- [pie/generate_decoder.rb](pie/generate_decoder.rb)
- [pie/generate_encoder.rb](pie/generate_encoder.rb)
- [pie/generate_field-decoder.rb](pie/generate_field-decoder.rb)
- [pie/makefile](pie/makefile)

</details>



The `pie/` submodule is a self-contained instruction encoder and decoder generator framework used by MAMBO. It translates high-level instruction specification text files (`.txt`) into optimized C decoders, encoders, and field decoders using a set of Ruby generator scripts. Additionally, the `api/generate_emit_wrapper.rb` script processes these generated encoders to produce plugin-facing instruction emission wrappers (`emit_*.c/h`).

---

## 1. Instruction Specification Files (`.txt`)

Instruction set architectures (such as A32, T32, A64, and RISC-V) are defined declaratively in plain text specification files located in the `pie/` directory. Each line defines an instruction mnemonic, its bit pattern with fixed and variable fields, and a comma-separated list of field mappings.

For example, A64 instruction specifications define bitmasks and fields where letters designate variable bitfields mapped to operands:
- `CBZ_CBNZ` [pie/a64.txt:23-23]()
- `B_cond` [pie/a64.txt:24-24]()
- `LDR_STR_immed` [pie/a64.txt:52-52]()

```mermaid
graph TD
    TxtSpec["pie/a64.txt"] -->|Parsed by| CommonRuby["pie/generate_common.rb"]
    CommonRuby -->|Instruction Objects| DecGen["pie/generate_decoder.rb"]
    CommonRuby -->|Instruction Objects| EncGen["pie/generate_encoder.rb"]
    CommonRuby -->|Instruction Objects| FieldGen["pie/generate_field-decoder.rb"]
```
*Sources: [pie/a64.txt:1-92](), [pie/generate_field-decoder.rb:1-102](), [pie/generate_decoder.rb:1-243](), [pie/generate_encoder.rb:1-117]()*

---

## 2. Ruby Code Generation Pipeline

PIE relies on three core Ruby generator scripts that share a common parsing library (`generate_common.rb`). 

### Decoder Generator (`generate_decoder.rb`)
The decoder generator builds an optimal decision tree of bit-test checks to identify instructions [pie/generate_decoder.rb:79-149](). It outputs an enumeration of instruction types and a decoding function `*_decode` [pie/generate_decoder.rb:33-50]().
- `select_bit`: Evaluates entropy and bit distribution across instructions to pick the most discriminating bit index [pie/generate_decoder.rb:52-77]().
- `build_tree`: Recursively constructs left/right evaluation nodes for bits set to `0` or `1` [pie/generate_decoder.rb:79-149]().

### Encoder Generator (`generate_encoder.rb`)
The encoder generator reads instruction specifications and emits functions to write instructions directly into memory [pie/generate_encoder.rb:79-90]().
- `generate_f_prot`: Creates function prototypes for instructions, handling conditional execution fields (`*_cond`) where applicable [pie/generate_encoder.rb:32-45]().
- `generate_f_body`: Assembles the fixed bit pattern combined with shifted variable parameters and writes them to the target memory address [pie/generate_encoder.rb:47-77]().

### Field Decoder Generator (`generate_field-decoder.rb`)
The field decoder generator creates functions like `*_decode_fields` that extract specific bitfields (such as registers, immediates, or shift amounts) from an encoded instruction word in memory [pie/generate_field-decoder.rb:25-65]().

```mermaid
graph TD
    DecScript["pie/generate_decoder.rb"] -->|Produces Header/C| DecFiles["pie-<arch>-decoder.h/c"]
    EncScript["pie/generate_encoder.rb"] -->|Produces Header/C| EncFiles["pie-<arch>-encoder.h/c"]
    FieldScript["pie/generate_field-decoder.rb"] -->|Produces Header/C| FieldFiles["pie-<arch>-field-decoder.h/c"]
```
*Sources: [pie/generate_decoder.rb:1-243](), [pie/generate_encoder.rb:1-117](), [pie/generate_field-decoder.rb:1-102]()*

---

## 3. Plugin Emission Wrapper Generation (`generate_emit_wrapper.rb`)

To expose instruction emission capabilities to MAMBO plugins without manual boilerplate, the `api/generate_emit_wrapper.rb` script parses PIE-generated encoder C source files and transforms them into plugin emission wrappers (`emit_*`) [api/generate_emit_wrapper.rb:22-103]().

### Key Transformation Steps
1. **Name Rewriting**: Prefixes encoder function names with `emit_` [api/generate_emit_wrapper.rb:47-49]().
2. **Context Injection**: Inserts `mambo_context *ctx` as the first parameter to allow automatic code cache pointer tracking [api/generate_emit_wrapper.rb:73-74]().
3. **Automatic Pointer Advancement**: Appends statements to increment `ctx->code.write_p` by the emitted instruction size [api/generate_emit_wrapper.rb:60-60]().

| Function in PIE Encoder | Generated Wrapper Function (`api/generate_emit_wrapper.rb`) | Role in Plugin API |
| :--- | :--- | :--- |
| `arch_instruction(...)` | `emit_arch_instruction(mambo_context *ctx, ...)` | Emits instruction to code cache and advances `write_p` |

*Sources: [api/generate_emit_wrapper.rb:1-103]()*

---

## 4. Build System Integration (`pie/makefile`)

The `pie/makefile` orchestrates the compilation of PIE components based on the host architecture or cross-compilation targets [pie/makefile:1-44]().

```mermaid
graph LR
    MakeTarget["pie/makefile"] -->|Invokes Ruby| GenEnc["generate_encoder.rb"]
    MakeTarget -->|Invokes Ruby| GenDec["generate_decoder.rb"]
    MakeTarget -->|Invokes Ruby| GenField["generate_field-decoder.rb"]
    GenEnc -->|Outputs C/H| CFiles["pie-<arch>-*.c/h"]
    GenDec -->|Outputs C/H| CFiles
    GenField -->|Outputs C/H| CFiles
    CFiles -->|Compiled via CC| ObjFiles["pie-<arch>-*.o"]
```
*Sources: [pie/makefile:1-44](), [pie/generate_decoder.rb:1-243](), [pie/generate_encoder.rb:1-117](), [pie/generate_field-decoder.rb:1-102]()*

---

# Page: Plugin API

# Plugin Axpi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/helpers.c](api/helpers.c)
- [api/helpers.h](api/helpers.h)
- [api/internal.c](api/internal.c)
- [api/plugin_support.c](api/plugin_support.c)
- [api/plugin_support.h](api/plugin_support.h)
- [scanner_common.h](scanner_common.h)

</details>



## Purpose and Scope
The MAMBO plugin interface (`PLUGINS_NEW`) provides a dynamic binary instrumentation (DBI) framework for intercepting application execution, analyzing instructions, handling system calls and virtual memory operations, and emitting custom machine code into the DBM code cache. This page outlines the plugin architecture, context management, code emission helpers, and instruction analysis utilities. 

For deep technical details, refer to the child pages:
- [mambo_context and Callback Registration](#4.1)
- [Code Emission Helpers](#4.2)
- [Instruction Analysis Utilities](#4.3)

Sources: `api/plugin_support.h:21-51`, `api/plugin_support.c:34-118`

---

## 1. Plugin Architecture and Context Management
Plugins are initialized via `mambo_register_plugin()`, which allocates an entry in `global_data.plugins` and returns a `mambo_context` struct `[api/plugin_support.c:37-49]()`. The `mambo_context` structure encapsulates thread metadata, event types (`mambo_cb_idx`), and operation-specific contexts such as `struct code_ctx`, `struct syscall_ctx`, and `struct vm_ctx` `[api/plugin_support.h:31-98]`.

Callbacks are registered using specific registration functions corresponding to `mambo_cb_idx` states (e.g., `mambo_register_pre_basic_block_cb`, `mambo_register_pre_syscall_cb`) `[api/plugin_support.h:152-215]`. During runtime execution, MAMBO delivers these callbacks via internal dispatchers like `mambo_deliver_callbacks` and `mambo_deliver_callbacks_code` `[api/internal.c:76-99]()`.

```mermaid
graph TD
  UserPlugin["User Plugin"] -->|Calls| mambo_register_plugin["mambo_register_plugin()"]
  mambo_register_plugin -->|Allocates| mambo_context["mambo_context"]
  UserPlugin -->|Registers CB| __mambo_register_cb["__mambo_register_cb()"]
  __mambo_register_cb -->|Stores in| global_data["global_data.plugins"]
  Engine["DBM Engine Scan/Dispatch"] -->|Triggers| mambo_deliver_callbacks_code["mambo_deliver_callbacks_code()"]
  mambo_deliver_callbacks_code -->|Invokes| RegisteredCallback["mambo_callback"]
```
*Figure 1: Plugin registration and callback invocation flow.*

For details, see [mambo_context and Callback Registration](#4.1).

Sources: `api/plugin_support.h:31-123`, `api/plugin_support.c:37-118`, `api/internal.c:28-99`

---

## 2. Code Emission Helpers
When writing instrumentation inside callbacks, plugins emit native instructions into the code cache using architecture-independent helper functions declared in `api/helpers.h` and implemented in `api/helpers.c`. These helpers abstract register pushing/popping (`emit_push`, `emit_pop`), constant loading (`emit_set_reg`), function calls (`emit_fcall`, `emit_safe_fcall`), arithmetic operations (`emit_add_sub`), and control flow branches (`emit_branch`, `emit_branch_cond`) `[api/helpers.h:41-71]()`.

```mermaid
graph TD
  PluginCallback["Plugin Callback"] -->|Calls API Helper| emit_fcall["emit_fcall()"]
  emit_fcall -->|Encodes ISA-specific inst| EncodeLayer["pie/ Encoder Layer"]
  EncodeLayer -->|Writes to Cache| code_ctx["ctx->code.write_p"]
```
*Figure 2: Code emission pipeline from plugin callbacks to the code cache.*

For details, see [Code Emission Helpers](#4.2).

Sources: `api/helpers.h:24-112`, `api/helpers.c:41-155`

---

## 3. Instruction Analysis Utilities
During instruction scanning (e.g., `PRE_INST_C` or `POST_INST_C` callbacks), plugins can inspect the current instruction context. MAMBO provides helper routines to query instruction properties, calculate memory addresses for load/store instructions (`mambo_calc_ld_st_addr`), determine operand widths, and decode branch targets `[api/helpers.h:55]`, `[api/plugin_support.c:184-231]`.

For details, see [Instruction Analysis Utilities](#4.3).

Sources: `api/plugin_support.h:31-51`, `api/plugin_support.c:184-231`, `api/helpers.h:55`

---

# Page: mambo_context and Callback Registration

# mambo_context and Callback Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/internal.c](api/internal.c)
- [api/plugin_support.c](api/plugin_support.c)
- [api/plugin_support.h](api/plugin_support.h)

</details>



## 1. Purpose and Scope

This section documents the internal architecture and APIs governing MAMBO plugin registration, execution contexts, event types, and callback delivery mechanisms. Specifically, it covers `mambo_register_plugin()`, the `mambo_cb_idx` event enumeration, the `mambo_context` container and its specialized inner contexts (`code_ctx`, `syscall_ctx`, `vm_ctx`), plugin/thread-specific state storage, and the internal runtime dispatch functions that trigger registered plugin callbacks.

Sources: `api/plugin_support.h:21-99`, `api/plugin_support.c:34-174`, `api/internal.c:28-99`

---

## 2. Plugin Registration and Context Allocation

Plugins are initialized through the public API function `mambo_register_plugin()` defined in `api/plugin_support.c`. 

```mermaid
graph TD
    A["mambo_register_plugin()"] --> B["global_data.free_plugin"]
    B --> C{"> MAX_PLUGIN_NO"}
    C -- Yes --> D["Return NULL"]
    C -- No --> E["set_mambo_context(tmp_ctx, NULL, PLUGIN_REG)"]
    E --> F["Assign tmp_ctx.plugin_id = index"]
    F --> G["Return &tmp_ctx"]

    subgraph "Code Entity Space"
        A
        B
        E
        G
    end

    subgraph "Natural Language Space"
        C
        D
        F
    end
```
*Diagram 1: Flow of plugin registration and initial context setup linking natural language checks to code functions.*

Sources: `api/plugin_support.c:37-49`, `api/internal.c:29-32`

---

## 3. Event Types and Callback Registration

MAMBO supports various lifecycle and instrumentation events defined by the `mambo_cb_idx` enumeration (`api/plugin_support.h:70-87`). Each index maps to a slot in the plugin's callback array `global_data.plugins[p_id].cbs`.

The internal registration helper `__mambo_register_cb()` validates boundaries for both the callback index and the plugin ID before committing the callback function pointer (`api/plugin_support.c:52-70`). Specific wrapper functions expose these to plugins:
- `mambo_register_pre_inst_cb` / `mambo_register_post_inst_cb` (`api/plugin_support.c:72-78`)
- `mambo_register_pre_basic_block_cb` / `mambo_register_post_basic_block_cb` (`api/plugin_support.c:80-86`)
- `mambo_register_pre_fragment_cb` / `mambo_register_post_fragment_cb` (`api/plugin_support.c:88-94`)
- `mambo_register_pre_syscall_cb` / `mambo_register_post_syscall_cb` (`api/plugin_support.c:96-102`)
- `mambo_register_pre_thread_cb` / `mambo_register_post_thread_cb` (`api/plugin_support.c:104-110`)
- `mambo_register_exit_cb` (`api/plugin_support.c:112-114`)
- `mambo_register_vm_op_cb` (`api/plugin_support.c:116-118`)

Sources: `api/plugin_support.h:70-87`, `api/plugin_support.c:52-118`

---

## 4. Context Structures (`mambo_context`, `code_ctx`, `syscall_ctx`, `vm_ctx`)

The `mambo_context` structure acts as the primary container passed into every plugin callback (`api/plugin_support.h:89-98`). It contains:
- `thread_data`: A pointer to the current thread's `dbm_thread` runtime state.
- `event_type`: The `mambo_cb_idx` indicating which event triggered the callback.
- `plugin_id`: The ID of the currently executing plugin.
- An anonymous union holding specialized context structures depending on the event type.

```mermaid
graph TD
    MAMBOContext["mambo_context"] --> ThreadData["dbm_thread *thread_data"]
    MAMBOContext --> EventType["mambo_cb_idx event_type"]
    MAMBOContext --> PluginID["int plugin_id"]
    MAMBOContext --> UnionContext["Anonymous Union"]
    
    UnionContext --> CodeCtx["struct code_ctx code"]
    UnionContext --> SyscallCtx["struct syscall_ctx syscall"]
    UnionContext --> VmCtx["struct vm_ctx vm"]

    subgraph "Code Entity Space"
        MAMBOContext
        CodeCtx
        SyscallCtx
        VmCtx
    end
```
*Diagram 2: Structure layout of `mambo_context` and its inner context union types.*

### Specialized Context Definitions
- `code_ctx` (`api/plugin_support.h:31-51`): Tracks translation and instruction attributes such as `fragment_type`, `fragment_id`, `inst_type`, `read_address`, `inst`, `write_p`, and register allocation metadata.
- `syscall_ctx` (`api/plugin_support.h:53-58`): Holds `number`, pointer to architecture registers `regs`, `replace` status flag, and `ret`.
- `vm_ctx` (`api/plugin_support.h:60-68`): Encapsulates virtual memory operation metadata (`op`, `addr`, `size`, `prot`, `flags`, `filedes`, `off`).

Sources: `api/plugin_support.h:31-98`, `api/internal.c:28-60`

---

## 5. Plugin and Thread Data Access

Plugins can maintain state globally or tied to individual thread instances using dedicated API functions:
- **Global Plugin Data**: Managed via `mambo_set_plugin_data()` and `mambo_get_plugin_data()` (`api/plugin_support.c:135-150`), which read and write to `global_data.plugins[p_id].data`.
- **Thread-Specific Plugin Data**: Managed via `mambo_set_thread_plugin_data()` and `mambo_get_thread_plugin_data()` (`api/plugin_support.c:152-173`), indexing into `ctx->thread_data->plugin_priv[p_id]`.

Sources: `api/plugin_support.c:135-173`

---

## 6. Callback Delivery Internals

When events occur during binary translation or execution, MAMBO invokes delivery helper functions defined in `api/internal.c`. 

- `mambo_deliver_callbacks()` (`api/internal.c:76-85`) constructs a basic context and invokes `mambo_deliver_callbacks_for_ctx()`.
- `mambo_deliver_callbacks_code()` (`api/internal.c:87-99`) initializes a code context via `set_mambo_context_code()` and delivers it.
- `mambo_deliver_callbacks_for_ctx()` (`api/internal.c:62-74`) iterates over all active plugins (`0` to `global_data.free_plugin`), checking if a callback is registered for `ctx->event_type`. If present, it assigns `ctx->plugin_id = i` and executes the callback function pointer.

Sources: `api/internal.c:62-99`

---

# Page: Code Emission Helpers

# Code Emission Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/helpers.c](api/helpers.c)
- [api/helpers.h](api/helpers.h)
- [api/internal.c](api/internal.c)
- [api/plugin_support.c](api/plugin_support.c)
- [api/plugin_support.h](api/plugin_support.h)
- [scanner_common.h](scanner_common.h)

</details>



## Purpose and Scope

The Code Emission Helpers module provides a portable, high-level abstraction layer that MAMBO plugins use to emit native machine instructions directly into the code cache during dynamic binary modification. Located primarily in `api/helpers.h` and `api/helpers.c`, these helpers shield plugin authors from ISA-specific encoding details while interacting with the `mambo_context` code buffer [api/plugin_support.h:31-51](). 

This page details stack management routines (`emit_push`/`emit_pop`), register manipulation (`emit_set_reg`), function calling conventions (`emit_fcall`/`emit_safe_fcall`), arithmetic and counter operations, branch emission, and the local branch reservation mechanism used to patch forward and backward jumps.

Sources: [api/helpers.h:21-113](), [api/helpers.c:1-220](), [api/plugin_support.h:31-51]()

---

## Architecture-Agnostic Emission API

MAMBO abstracts instruction generation behind common function signatures. Depending on the target architecture (`__arm__`, `__aarch64__`, or `__riscv`), these helpers invoke backend encoders from the `pie/` submodule or architecture-specific emission files (e.g., `api/emit_a64.h`) [api/helpers.c:21-35]().

The following diagram illustrates how natural language concepts for instrumentation map to specific functions and data structures across the emission layer:

```mermaid
graph TD
    subcode["Natural Language Space"]
    PluginCode["Plugin Instrumentation Callback"] --> PushPop["Stack Management"]
    PluginCode --> RegOps["Register Assignment"]
    PluginCode --> CallOps["Function Calls"]
    PluginCode --> BranchOps["Branch & Control Flow"]

    subcode2["Code Entity Space"]
    PushPop --> emit_push["emit_push(ctx, regs)"]
    PushPop --> emit_pop["emit_pop(ctx, regs)"]
    
    RegOps --> emit_set_reg["emit_set_reg(ctx, reg, val)"]
    RegOps --> emit_mov["emit_mov(ctx, rd, rn)"]

    CallOps --> emit_fcall["emit_fcall(ctx, fptr)"]
    CallOps --> emit_safe_fcall["emit_safe_fcall(ctx, fptr, argno)"]

    BranchOps --> emit_branch["emit_branch(ctx, target)"]
    BranchOps --> mambo_reserve_branch["mambo_reserve_branch(ctx, &br)"]
    BranchOps --> emit_local_branch["emit_local_branch(ctx, &br)"]

    emit_push --> HelpersC["api/helpers.c"]
    emit_set_reg --> HelpersC
    emit_fcall --> HelpersC
    mambo_reserve_branch --> HelpersC
```
*Figure 1: Mapping instrumentation concepts to code entity helpers.*

Sources: [api/helpers.h:41-72](), [api/helpers.c:21-220]()

---

## Stack Operations: `emit_push` and `emit_pop`

Plugins often need to preserve register state before calling analysis functions or executing custom instrumentation blocks. The `emit_push` and `emit_pop` functions manage register saves/restores while tracking register usage and updating `ctx->code.plugin_pushed_reg_count` to ensure stack alignment and frame integrity [api/helpers.c:98-130](), [api/helpers.c:181-220]().

* **`emit_push(mambo_context *ctx, uint32_t regs)`**: Encodes instructions to push a bitmask of registers onto the stack. It increments `ctx->code.plugin_pushed_reg_count` by the number of active bits set in `regs` [api/helpers.c:98-112](). On AArch64, it automatically decomposes arbitrary register sets into valid single-register and pair-register store operations (`stp`/`str`) [api/helpers.c:181-203]().
* **`emit_pop(mambo_context *ctx, uint32_t regs)`**: Encodes instructions to pop registers off the stack, decrementing `ctx->code.plugin_pushed_reg_count` and asserting that stack balance is maintained (`plugin_pushed_reg_count >= 0`) [api/helpers.c:114-130](), [api/helpers.c:205-220]().

Sources: [api/helpers.c:98-130](), [api/helpers.c:181-220]()

---

## Register and Arithmetic Helpers

To load immediate values, manipulate registers, or perform address calculations, MAMBO provides helper routines:

* **`emit_set_reg(mambo_context *ctx, enum reg reg, uintptr_t value)`**: Loads an arbitrary 32-bit or 64-bit constant into a target register using optimal instruction sequences (e.g., mov/movk chains on AArch64 or literal pool loads/mov sequences on ARM/RISC-V).
* **`emit_set_reg_ptr(mambo_context *ctx, enum reg reg, void *ptr)`**: A convenience inline wrapper around `emit_set_reg` that casts pointer arguments to `uintptr_t` [api/helpers.h:73-75]().
* **`emit_mov(mambo_context *ctx, enum reg rd, enum reg rn)`**: Emits a register-to-register move instruction [api/helpers.h:50]().
* **`emit_add_sub_i(mambo_context *ctx, int rd, int rn, int offset)`**: Emits an immediate addition or subtraction depending on the sign of `offset` [api/helpers.h:51]().
* **`emit_add_sub_shift(mambo_context *ctx, int rd, int rn, int rm, unsigned int shift_type, unsigned int shift)`**: Emits shift-augmented arithmetic operations [api/helpers.h:52-53]().

Sources: [api/helpers.h:44-54](), [api/helpers.h:73-75]()

---

## Function Call Emission (`emit_fcall` and `emit_safe_fcall`)

Plugins frequently inject calls to helper functions (such as profilers or trace loggers). MAMBO provides direct and safe function call wrappers:

* **`emit_fcall(mambo_context *ctx, void *function_ptr)`**: Loads the target function pointer into the link register (or scratch register) and emits a branch-with-link instruction (`bl`/`blx` on ARM, `blr` on AArch64) [api/helpers.c:132-140]().
* **`emit_safe_fcall(mambo_context *ctx, void *function_ptr, int argno)`**: Emits a function call while safeguarding live application registers across call boundaries according to the ABI argument limit (`MAX_FCALL_ARGS`) [api/helpers.h:34-39](), [api/helpers.h:46]().
* **`emit_safe_fcall_static_args(mambo_context *ctx, void *fptr, int argno, ...)`**: Variadic variant for passing static arguments during call emission [api/helpers.h:47]().

Sources: [api/helpers.h:34-39](), [api/helpers.h:45-47](), [api/helpers.c:132-140]()

---

## Counters and Performance Instrumentation

MAMBO supports lightweight inline profiling via counter increments:

* **`emit_counter64_incr(mambo_context *ctx, void *counter, unsigned incr)`**: Emits instructions to atomically or directly increment a 64-bit memory-resident counter by `incr` [api/helpers.h:41](). This is heavily utilized by profiling plugins like `branch_count`, `tb_count`, and `hotspot`.

Sources: [api/helpers.h:41]()

---

## Branches and Local Branch Reservation

Control flow modification within plugins requires both absolute branching and conditional branches. MAMBO implements a local branch reservation system (`mambo_branch`) that allows plugins to reserve space for a branch whose target is resolved later [api/helpers.h:24-26]().

```mermaid
sequenceDiagram
    participant Plugin as "Plugin Code"
    participant Helper as "api/helpers.c"
    participant Cache as "Code Cache Buffer"

    Plugin->>Helper: mambo_reserve_branch(ctx, &br)
    Note over Helper: Allocates branch placeholder slot in write_p
    Helper-->>Plugin: Returns success / updates mambo_branch struct
    
    Note over Plugin: Emit instrumentation body...
    
    Plugin->>Helper: emit_local_branch(ctx, &br)
    Note over Helper: Computes PC offset and encodes final branch at br->loc
    Helper->>Cache: Patches target address into Code Cache
```
*Figure 2: Control flow and data flow for local branch reservation.*

### Branch Functions
* **`emit_branch(mambo_context *ctx, void *target)`**: Emits an unconditional direct branch to an absolute or relative target [api/helpers.h:57]().
* **`emit_branch_cond(mambo_context *ctx, void *target, mambo_cond cond)`**: Emits a conditional branch based on condition codes (`mambo_cond`) [api/helpers.h:58]().
* **`emit_branch_cbz` / `emit_branch_cbnz`**: Compare-and-branch zero/non-zero helpers [api/helpers.h:59-61]().

### Local Branch Reservation API
* **`mambo_reserve_branch(mambo_context *ctx, mambo_branch *br)`**: Reserves space for an unconditional branch in the code cache, recording its location in `br->loc` [api/helpers.h:63]().
* **`emit_local_branch(mambo_context *ctx, mambo_branch *br)`**: Resolves a previously reserved branch to the current code cache write pointer (`ctx->code.write_p`) [api/helpers.h:67]().
* **`emit_local_branch_cond(mambo_context *ctx, mambo_branch *br, mambo_cond cond)`**: Resolves a reserved conditional branch [api/helpers.h:66]().
* **`emit_local_fcall(mambo_context *ctx, mambo_branch *br)`**: Resolves a reserved local branch acting as a function call (used extensively in internal wrappers like `_function_callback_wrapper`) [api/helpers.h:68](), [api/internal.c:138]().

Sources: [api/helpers.h:24-26](), [api/helpers.h:57-72](), [api/internal.c:115-139]()

---

# Page: Instruction Analysis Utilities

# Instruction Analysis Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/branch_decoder_support.c](api/branch_decoder_support.c)
- [api/load_store.c](api/load_store.c)
- [arch/aarch32/dispatcher_aarch32.c](arch/aarch32/dispatcher_aarch32.c)
- [arch/aarch32/scanner_a32.c](arch/aarch32/scanner_a32.c)
- [arch/aarch32/scanner_t32.c](arch/aarch32/scanner_t32.c)
- [arch/aarch64/scanner_a64.c](arch/aarch64/scanner_a64.c)
- [elf/elf_loader.c](elf/elf_loader.c)
- [elf/elf_loader.h](elf/elf_loader.h)
- [elf/symbol_parser.c](elf/symbol_parser.c)
- [plugins/memcheck/naive_stdlib.c](plugins/memcheck/naive_stdlib.c)

</details>



## Purpose and Scope

This page documents the instruction analysis utilities provided by MAMBO's Plugin API layer. These utilities allow plugins and internal engine components to inspect instruction semantics, classify memory access operations, compute load/store effective addresses and sizes, decode branch types across supported architectures (A32, T32, A64, RISC-V), parse ELF symbols, and load application binaries.

---

## 1. Load and Store Instruction Classification (`mambo_is_load` / `mambo_is_store`)

MAMBO provides APIs to determine whether an instruction performs a memory load, a memory store, or both (such as atomic read-modify-write instructions). The core dispatcher relies on field decoders generated from the `pie/` submodule to extract architectural instruction fields.

For AArch64, `_a64_is_load_or_store` [api/load_store.c:45-97]() checks instructions like `A64_LDR_LIT` [api/load_store.c:52-60](), `A64_LDX_STX` [api/load_store.c:61-72](), and `A64_LDR_STR_IMMED` [api/load_store.c:73-87]() by evaluating bitmasks (such as `IS_LOAD` [api/load_store.c:43-43]()) and filtering out pseudo-instructions like `PRFM` (prefetch memory). Similarly, RISC-V uses `_riscv_is_load_or_store` [api/load_store.c:101-171]() to inspect compressed and uncompressed load/store opcodes.

```mermaid
graph TD
    A["mambo_is_load(ctx)"] --> B{"ctx->code.inst_type"}
    B -->|ARM_INST| C["Check ARM opcodes (ARM_LDR, ARM_LDM...)"]
    B -->|THUMB_INST| D["Check Thumb opcodes (THUMB_LDR32, THUMB_POP16...)"]
    C --> E["Return boolean"]
    D --> E
```
Sources: [api/load_store.c:1-251]()

---

## 2. Address Calculation and Size Queries

In addition to binary classification, MAMBO exposes utility routines to calculate the effective memory address accessed by load and store instructions (`mambo_calc_ld_st_addr`) and to retrieve the operand size in bytes (`mambo_get_ld_st_size`). These functions use decoded immediate offsets, register operands, and shift values provided by the underlying instruction field decoders (`pie/`).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    LS["api/load_store.c"] --> MI["mambo_is_load()"]
    LS --> MS["mambo_is_store()"]
    LS --> A64IS["_a64_is_load_or_store()"]
    LS --> RIVIS["_riscv_is_load_or_store()"]
    end
```
Sources: [api/load_store.c:1-100]()

---

## 3. Branch Decoder Support

Branch analysis utilities inspect instructions during translation to classify control flow transfers. Functions such as `__get_thumb_branch_type`, `__get_arm_branch_type`, and `__get_riscv_branch_type` map decoded instructions to bitmasks of type `mambo_branch_type`.

Supported classification flags include:
- `BRANCH_DIRECT` and `BRANCH_INDIRECT`
- `BRANCH_COND` (subdivided into `BRANCH_COND_PSR`, `BRANCH_COND_IT`, `BRANCH_COND_CBZ`)
- `BRANCH_CALL` and `BRANCH_RETURN`
- `BRANCH_INTERWORKING` (e.g., ARM/Thumb state switches)
- `BRANCH_TABLE` (for `TBB`/`TBH` tables)

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    BDS["api/branch_decoder_support.c"] --> GT["__get_thumb_branch_type()"]
    BDS --> GA["__get_arm_branch_type()"]
    BDS --> GR["__get_riscv_branch_type()"]
    GT --> BT["mambo_branch_type flags"]
    GA --> BT
    GR --> BT
    end
```
Sources: [api/branch_decoder_support.c:1-232]()

---

## 4. Symbol Parsing and Backtracing

MAMBO incorporates ELF symbol parsing capabilities to resolve instruction addresses to function names, symbol base addresses, and source files. 

`get_symbol_info_by_addr` queries the `global_data.exec_allocs` interval map [elf/symbol_parser.c:36-38]() to locate the file descriptor (`fm.fd`) associated with a given address. It then opens the ELF file using libelf, iterates through section headers (`elf_nextscn`) [elf/symbol_parser.c:61-61](), and inspects symbol tables (`SHT_SYMTAB` and `SHT_DYNSYM`) [elf/symbol_parser.c:63-63]() to match function symbol ranges (`STT_FUNC`) [elf/symbol_parser.c:70-70]().

The backtracing engine (`get_backtrace`) unwinds stack frames using `stack_frame_t` pointers, safely reading memory via `try_memcpy` and invoking symbol resolution on link register (`lr`) values [elf/symbol_parser.c:122-148]().

```mermaid
graph TD
    A["get_symbol_info_by_addr(addr)"] --> B["interval_map_search_by_addr()"]
    B --> C["elf_begin(fm.fd)"]
    C --> D["Iterate sections: SHT_SYMTAB / SHT_DYNSYM"]
    D --> E["Match STT_FUNC range: st_value to st_value + st_size"]
    E --> F["Return sym_name, start_addr, filename"]
```
Sources: [elf/symbol_parser.c:1-148]()

---

## 5. ELF Loading Infrastructure

The ELF loader (`elf/elf_loader.c`) initializes the application execution context by parsing headers, allocating memory segments, and setting up auxiliary vectors (`struct elf_loader_auxv`) [elf/elf_loader.h:66-71]().

Key functions include:
- `load_elf`: Validates ELF magic identifiers, class (`ELF_CLASS`), and machine architecture (`EM_MACHINE`) [elf/elf_loader.c:113-162](). It computes minimum and maximum memory bounds across program headers (`PT_LOAD`), allocates an address space region via `mmap` [elf/elf_loader.c:174-198](), and handles dynamic interpreters (`PT_INTERP`) [elf/elf_loader.c:210-224]().
- `load_segment`: Maps individual program segments (`ELF_PHDR`) with appropriate memory protections (`PROT_READ`, `PROT_WRITE`, `PROT_EXEC`), zeroes out BSS regions beyond file sizes, and notifies the virtual memory manager via `notify_vm_op` [elf/elf_loader.c:47-111]().

```mermaid
graph TD
    A["load_elf(filename)"] --> B["elf_begin() & ELF_GETEHDR()"]
    B --> C["Verify ELF_CLASS and EM_MACHINE"]
    C --> D["Iterate PT_LOAD program headers"]
    D --> E["mmap base range & load_segment()"]
    E --> F["Check for PT_INTERP and load interpreter if present"]
    F --> G["Populate struct elf_loader_auxv and return entry_addr"]
```
Sources: [elf/elf_loader.c:1-224](), [elf/elf_loader.h:1-75]()

---

# Page: Bundled Plugins

# Bundled Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/cachesim/cachesim.S](plugins/cachesim/cachesim.S)
- [plugins/cachesim/cachesim.c](plugins/cachesim/cachesim.c)
- [plugins/cachesim/cachesim_buffer.h](plugins/cachesim/cachesim_buffer.h)
- [plugins/cachesim/cachesim_model.c](plugins/cachesim/cachesim_model.c)
- [plugins/cachesim/cachesim_model.h](plugins/cachesim/cachesim_model.h)
- [plugins/mtrace.S](plugins/mtrace.S)
- [plugins/mtrace.c](plugins/mtrace.c)
- [plugins/mtrace.h](plugins/mtrace.h)

</details>



The purpose of this page is to provide a high-level overview of the dynamic analysis, simulation, profiling, and debugging plugins shipped with MAMBO under the `plugins/` directory. MAMBO leverages its Plugin API to allow external modules to register callbacks [plugins/mtrace.c:103-110](), inspect instructions [plugins/cachesim/cachesim.c:189-190](), and inject custom instrumentation code into the code cache without modifying the core DBM engine.

```mermaid
graph TD
    subcode["Plugin Ecosystem Architecture"]
    Engine["Core DBM Engine"] -->|Context Events| API["mambo_context API"]
    API -->|Registers Callbacks| Cachesim["cachesim Plugin\nplugins/cachesim/cachesim.c"]
    API -->|Registers Callbacks| Mtrace["mtrace Plugin\nplugins/mtrace.c"]
    API -->|Registers Callbacks| OtherPlugins["Other Plugins\nplugins/"]
    
    Cachesim -->|Buffers & Models| Model["cachesim_model_t\nplugins/cachesim/cachesim_model.h"]
    Mtrace -->|Buffers & Prints| Buffer["mtrace_buf_write\nplugins/mtrace.S"]
```
Sources: [plugins/cachesim/cachesim.c:20-30](), [plugins/cachesim/cachesim_model.h:42-66](), [plugins/mtrace.c:103-110](), [plugins/mtrace.S:26-32]()

---

## 5.1 Cache Simulation (`cachesim`)

The cache simulation plugin (`cachesim`) models instruction and data cache hierarchies (such as L1I, L1D, and L2 caches) to evaluate memory locality and cache efficiency of executed binaries. It buffers memory references in thread-local trace structures [plugins/cachesim/cachesim.c:138-145]() and processes them through a configurable cache model implementation [plugins/cachesim/cachesim_model.h:42-66](). When buffers reach capacity, low-level assembly fast-path routines flush and process the accumulated references [plugins/cachesim/cachesim.S:26-57]().

For deep technical details on buffering strategies, cache set/tag calculations, and assembly fast paths, see [Cache Simulation (cachesim)](#5.1).

```mermaid
graph TD
    subcode["Cache Simulation Pipeline"]
    Inst["Instruction Execution"] -->|mambo_pre_inst_cb| Handler["cachesim_pre_inst_handler\nplugins/cachesim/cachesim.c:186"]
    Handler -->|Buffer References| BufWrite["cachesim_buf_write\nplugins/cachesim/cachesim.S:26"]
    BufWrite -->|Threshold Reached| ProcBuf["cachesim_proc_buf\nplugins/cachesim/cachesim.c:153"]
    ProcBuf -->|Model Ref Simulation| ModelRef["cachesim_ref\nplugins/cachesim/cachesim_model.c:161"]
```
Sources: [plugins/cachesim/cachesim.c:153-228](), [plugins/cachesim/cachesim_model.c:161-217](), [plugins/cachesim/cachesim.S:26-57]()

Sources: [plugins/cachesim/cachesim.c:1-229](), [plugins/cachesim/cachesim_model.h:1-73](), [plugins/cachesim/cachesim_model.c:1-217](), [plugins/cachesim/cachesim.S:1-58]()

---

## 5.2 Memory Checking (`memcheck`)

The memory checking plugin (`memcheck`) monitors application memory operations to detect errors such as out-of-bounds accesses and uninitialized memory usage. It maintains shadow memory structures mirroring the program's address space and intercepts standard library functions via a `naive_stdlib` interception layer to track heap allocations and memory states dynamically.

For detailed information on shadow memory layout, instrumentation overhead, and standard library interception mechanisms, see [Memory Checking (memcheck)](#5.2).

Sources: [plugins/cachesim/cachesim.c:1-20]()

---

## 5.3 Data Race Detection (`datarace`)

The data race detection plugin (`datarace`) identifies multi-threaded race conditions by tracking happens-before relationships across thread synchronizations and memory accesses. It supports multiple backend detectors—specifically FastTrack and DJIT—interfacing through a unified `detector.h` abstraction layer.

For technical descriptions of vector clocks, shadow state management, and backend detector algorithms, see [Data Race Detection (datarace)](#5.3).

Sources: [plugins/cachesim/cachesim.c:1-20]()

---

## 5.4 Tracing and Profiling Plugins

MAMBO bundles a variety of lightweight tracing and profiling plugins located in `plugins/`. These include memory tracers (`mtrace`) [plugins/mtrace.c:1-111](), system call tracers (`strace`), hotspot identification (`hotspot`), branch counters (`branch_count`), basic block counters (`tb_count`), instruction mix analysers (`instruction_mix`), software division emulation (`soft_div`), execution followers (`follow_exec`), return address loggers (`poc_log_returns`), and symbol usage examples (`symbol_example`).

For comprehensive documentation on individual profiling plugins, their event registration patterns, and data output formats, see [Tracing and Profiling Plugins](#5.4).

Sources: [plugins/mtrace.c:1-111](), [plugins/mtrace.S:1-107]()

---

# Page: Cache Simulation (cachesim)

# Cache Simulation (cachesim)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/cachesim/README.md](plugins/cachesim/README.md)
- [plugins/cachesim/cachesim.S](plugins/cachesim/cachesim.S)
- [plugins/cachesim/cachesim.c](plugins/cachesim/cachesim.c)
- [plugins/cachesim/cachesim_buffer.h](plugins/cachesim/cachesim_buffer.h)
- [plugins/cachesim/cachesim_model.c](plugins/cachesim/cachesim_model.c)
- [plugins/cachesim/cachesim_model.h](plugins/cachesim/cachesim_model.h)

</details>



## Purpose and Scope
The `cachesim` plugin is a configurable, low-overhead online cache simulator for MAMBO. It executes simultaneously with the target application to analyze the impact of workloads on processor cache hierarchies or to support cache subsystem design space exploration. This page details its architecture, data structures, assembly fast path buffering mechanism, and cache model implementation.

Sources: `plugins/cachesim/README.md:1-88`, `plugins/cachesim/cachesim.c:1-30`

---

## 1. Plugin Architecture and Core Data Structures

The plugin maintains per-thread state via `cachesim_thread_t` [plugins/cachesim/cachesim.c:138-145] and global cache hierarchies via `cachesim_model_t` [plugins/cachesim/cachesim_model.h:44-66]. Each thread tracks its own instruction trace buffer (`inst_trace_buf`), data trace buffer (`data_trace_buf`), and local L1 instruction and data models.

```mermaid
graph TD
  sub51["CachesimPluginData"] --> thread["cachesim_thread_t (plugins/cachesim/cachesim.c)"]
  thread -->|manages| l1i["inst_trace_buf (cachesim_trace_t)"]
  thread -->|manages| l1d["data_trace_buf (cachesim_trace_t)"]
  thread -->|links to| l1imodel["l1i_model (cachesim_model_t)"]
  thread -->|links to| l1dmodel["l1d_model (cachesim_model_t)"]
  l1imodel -->|points to parent| l2model["l2_model (cachesim_model_t)"]
  l1dmodel -->|points to parent| l2model
  model["cachesim_model_t (plugins/cachesim/cachesim_model.h)"] -->|contains| lines["cachesim_model_line_t *lines"]
```
*Figure 1: Relationship between thread structures, trace buffers, and cache models.*

Sources: `plugins/cachesim/cachesim.c:127-150`, `plugins/cachesim/cachesim_model.h:31-66`

---

## 2. Assembly Fast Path and Buffering

To minimize the instrumentation overhead, memory references and instruction execution events are collected into a local buffer using an optimized assembly routine (`cachesim_buf_write`) [plugins/cachesim/cachesim.S:26-105]. 

When a trace entry is recorded, `cachesim_buf_write` appends the address and metadata information into the trace buffer entries array (`cachesim_trace_entry_t`) [plugins/cachesim/cachesim.c:127-130]. When the buffer length reaches `BUFLEN` (defined as 256 in `cachesim_buffer.h`), the fast path saves caller-saved registers, aligns the stack, and calls `cachesim_proc_buf` [plugins/cachesim/cachesim.c:153-161] to process the batch of references.

```mermaid
graph TD
  inst["cachesim_pre_inst_handler (plugins/cachesim/cachesim.c)"] -->|calls inline emission| fastpath["cachesim_buf_write (plugins/cachesim/cachesim.S)"]
  fastpath -->|increments buffer index| check{"Buffer Index == BUFLEN?"}
  check -->|No| fast_ret["Restore registers & Return"]
  check -->|Yes| save["Save FP/NEON State & Align Stack"]
  save -->|calls batch process| proc["cachesim_proc_buf (plugins/cachesim/cachesim.c)"]
  proc -->|invokes model lookup| ref["cachesim_ref (plugins/cachesim/cachesim_model.c)"]
  ref -->|resets buffer len| reset["trace_buf->len = 0"]
```
*Figure 2: Control flow of the assembly fast path buffer write and batch processing.*

Sources: `plugins/cachesim/cachesim.S:26-105`, `plugins/cachesim/cachesim.c:153-161`, `plugins/cachesim/cachesim_buffer.h:1-2`

---

## 3. Cache Model and Hierarchy Simulation

The cache model (`cachesim_model_t`) [plugins/cachesim/cachesim_model.h:44-66] implements set-associative cache simulation supporting both `REPLACE_RANDOM` and `REPLACE_LRU` replacement policies [plugins/cachesim/cachesim_model.h:26-30].

The core simulation function is `cachesim_ref` [plugins/cachesim/cachesim_model.c:161-217], which calculates set indices and tags, detects hits or misses, updates timestamps or MRU positions, and handles writebacks and parent-level cascading on misses.

### Key Cache Model Functions

| Function Name | File Path | Role |
| :--- | :--- | :--- |
| `cachesim_model_init` | `plugins/cachesim/cachesim_model.c:50-94` | Initializes cache parameters, validates power-of-two constraints, allocates line structures and mutexes. |
| `cachesim_ref` | `plugins/cachesim/cachesim_model.c:161-217` | Processes memory reference addresses, computes hits/misses, and handles multi-level cache propagation. |
| `cachesim_evict_line` | `plugins/cachesim/cachesim_model.c:123-146` | Selects a victim line based on LRU timestamps or pseudo-random replacement. |

Sources: `plugins/cachesim/cachesim_model.h:31-74`, `plugins/cachesim/cachesim_model.c:39-217`

---

## 4. Instruction and Data Instrumentation

The plugin hooks into MAMBO's instruction stream using `cachesim_pre_inst_handler` [plugins/cachesim/cachesim.c:186-228]. For load and store instructions, it calculates the target memory address using `mambo_calc_ld_st_addr` [plugins/cachesim/cachesim.c:202], determines the access size via `mambo_get_ld_st_size` [plugins/cachesim/cachesim.c:204], packs the reference info (size and write flag), and emits a call to `cachesim_buf_write`.

```c
int cachesim_pre_inst_handler(mambo_context *ctx) {
  cachesim_thread_t *cachesim_thread = mambo_get_thread_plugin_data(ctx);

  bool is_load = mambo_is_load(ctx);
  bool is_store = mambo_is_store(ctx);
  if (is_load || is_store) {
    // Conditional instruction handling, address calculation, and buffer writing
    ...
  }
  cachesim_thread->fragment_size += mambo_get_inst_len(ctx);
}
```

Sources: `plugins/cachesim/cachesim.c:163-228`

---

# Page: Memory Checking (memcheck)

# Memory Checking (memcheck)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/load_store.c](api/load_store.c)
- [arch/aarch32/dispatcher_aarch32.c](arch/aarch32/dispatcher_aarch32.c)
- [arch/aarch32/scanner_a32.c](arch/aarch32/scanner_a32.c)
- [arch/aarch32/scanner_t32.c](arch/aarch32/scanner_t32.c)
- [arch/aarch64/scanner_a64.c](arch/aarch64/scanner_a64.c)
- [plugins/memcheck/README.md](plugins/memcheck/README.md)
- [plugins/memcheck/memcheck.S](plugins/memcheck/memcheck.S)
- [plugins/memcheck/memcheck.c](plugins/memcheck/memcheck.c)
- [plugins/memcheck/memcheck.h](plugins/memcheck/memcheck.h)
- [plugins/memcheck/naive_stdlib.c](plugins/memcheck/naive_stdlib.c)

</details>



## Purpose and Scope
The `memcheck` plugin is a dynamic binary instrumentation (DBI) tool shipped with MAMBO designed to detect memory errors—such as out-of-bounds reads/writes and invalid `free()` or double-free operations—at runtime with low overhead [plugins/memcheck/README.md:4](). It intercepts memory access instructions, tracks allocation lifetimes via shadow memory, and replaces standard library routines that perform deliberate out-of-bounds reads for performance optimization [plugins/memcheck/memcheck.h:22-30](), [plugins/memcheck/naive_stdlib.c:226-228]().

---

## Shadow Memory Design and Layout
The `memcheck` plugin maintains shadow memory to track the validity state of every byte in the application's address space. Depending on configuration flags, it supports a compact bit-level shadow map or a byte-level shadow map [plugins/memcheck/memcheck.h:20-46]().

* **`RESERVED_BASE`**: On AArch64, `RESERVED_BASE` is set to `0x4000000000` (256 GiB); on AArch32, it is set to `0x80000000` [plugins/memcheck/memcheck.h:50-54]().
* **`COMPACT_SHADOW`**: When defined, shadow memory uses a compact representation where each bit corresponds to a byte of application memory, significantly reducing the memory overhead of the shadow map [plugins/memcheck/memcheck.h:20]().
* **`memcheck_mark`**: The function `memcheck_mark()` updates the shadow memory state for a given range (`start` to `start + size`) to valid or invalid [plugins/memcheck/memcheck.c:95-140]().

```mermaid
graph TD
    AppMem["ApplicationMemory"] -->|"(Address / 8)"| CompactShadow["CompactShadowMap_RESERVED_BASE"]
    CompactShadow -->|CheckValidBit| BitCheck{"Is Valid?"}
    BitCheck -->|Yes| Continue["ProceedExecution"]
    BitCheck -->|No| TriggerError["memcheck_unalloc"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [plugins/memcheck/memcheck.h:20-56](), [plugins/memcheck/memcheck.c:95-140]()*

---

## Memory Access Instrumentation and Checking
During basic block translation, memory load and store instructions are instrumented to verify their target addresses against the shadow memory before allowing the instruction to execute.

* **`__memcheck_inst_aarch32`**: Injects inline AArch32/Thumb instructions to compute the shadow address, load the shadow byte/bit mask, and check validity [plugins/memcheck/memcheck.c:183-217]().
* **`__memcheck_inst_aarch64`**: Injects inline AArch64 instructions (using logical immediates, bitfield manipulation `BFM`, and bit tests) to verify shadow state [plugins/memcheck/memcheck.c:220-230]().
* **`memcheck_unalloc`**: Assembly helper routine (`plugins/memcheck/memcheck.S`) invoked when an invalid access is detected. It saves register and vector state, calls `memcheck_print_error`, generates a backtrace, and reports the error [plugins/memcheck/memcheck.S:172-235]().

```mermaid
graph TD
    subgraph CodeEntitySpace
        A["plugins/memcheck/memcheck.c:__memcheck_inst_aarch64"] -->|EmitsCheck| B["plugins/memcheck/memcheck.S:memcheck_unalloc"]
        B -->|Calls| C["plugins/memcheck/memcheck.c:memcheck_print_error"]
        C -->|Uses| D["plugins/memcheck/memcheck.c:print_backtrace"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [plugins/memcheck/memcheck.c:60-230](), [plugins/memcheck/memcheck.S:172-235]()*

---

## Allocation Tracking (`malloc` and `free` Hooks)
To track heap allocations, `memcheck` hooks `malloc`, `free`, and related allocator functions using wrapper routines.

* **`memcheck_malloc_pre` / `memcheck_malloc_post`**: Assembly routines in `plugins/memcheck/memcheck.S` that increment an `in_malloc` thread-local guard to avoid recursive interception during internal allocator calls [plugins/memcheck/memcheck.S:28-99]().
* **`memcheck_alloc_hook`**: Adds allocated address ranges to the `allocs` hash table (`mambo_ht_t`) and marks the corresponding shadow memory as valid via `memcheck_mark_valid` [plugins/memcheck/memcheck.c:150-154]().
* **`memcheck_free_hook`**: Validates free requests, checks for double-frees (`MAGIC_FREED`), and marks released memory regions as invalid via `memcheck_mark_invalid` [plugins/memcheck/memcheck.c:156-175]().

| Hook Function | File Location | Role |
| :--- | :--- | :--- |
| `memcheck_malloc_pre` | `plugins/memcheck/memcheck.S` | Increments `in_malloc` reentrancy counter before allocation |
| `memcheck_malloc_post` | `plugins/memcheck/memcheck.S` | Decrements `in_malloc`, registers allocation size with `allocs` |
| `memcheck_free_pre` | `plugins/memcheck/memcheck.S` | Intercepts `free`, verifies pointer and updates shadow memory |
| `memcheck_alloc_hook` | `plugins/memcheck/memcheck.c` | Updates hash table `allocs` and marks memory valid |
| `memcheck_free_hook` | `plugins/memcheck/memcheck.c` | Detects double-free/invalid free, marks memory invalid |

*Sources: [plugins/memcheck/memcheck.c:50-175](), [plugins/memcheck/memcheck.S:28-146]()*

---

## C Library Routine Interception (`naive_stdlib`)
Glibc and other standard libraries frequently employ highly optimized hand-written assembly routines (e.g., for `strlen`, `strcmp`, `memchr`) that perform aligned out-of-bounds reads for performance optimization. Under strict memory checkers, these trigger false positives [plugins/memcheck/README.md:72](), [plugins/memcheck/naive_stdlib.c:224-228]().

* **`memcheck_install_naive_stdlib`**: Registers function callbacks via `mambo_register_function_cb` to intercept standard library routines and replace them with naive, bounds-safe implementations [plugins/memcheck/naive_stdlib.c:224-269]().
* **Naive Implementations**: Files such as `plugins/memcheck/naive_stdlib.c` provide safe equivalents (e.g., `memcheck_strlen`, `memcheck_strcmp`, `memcheck_memchr`) that strictly respect object boundaries without speculatively reading past string terminators or buffer ends [plugins/memcheck/naive_stdlib.c:25-152]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["StandardLibraryCall"] -->|Interception| B["mambo_register_function_cb"]
    end
    subgraph CodeEntitySpace
        B --> C["plugins/memcheck/naive_stdlib.c:memcheck_install_naive_stdlib"]
        C --> D["plugins/memcheck/naive_stdlib.c:memcheck_replace_strlen"]
        C --> E["plugins/memcheck/naive_stdlib.c:memcheck_replace_strcmp"]
        D --> F["plugins/memcheck/naive_stdlib.c:memcheck_strlen"]
        E --> G["plugins/memcheck/naive_stdlib.c:memcheck_strcmp"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [plugins/memcheck/naive_stdlib.c:25-269]()*

---

# Page: Data Race Detection (datarace)

# Data Race Detection (datarace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/datarace/README.md](plugins/datarace/README.md)
- [plugins/datarace/datarace.c](plugins/datarace/datarace.c)
- [plugins/datarace/datarace.h](plugins/datarace/datarace.h)
- [plugins/datarace/detectors/detector.h](plugins/datarace/detectors/detector.h)
- [plugins/datarace/detectors/djit.c](plugins/datarace/detectors/djit.c)
- [plugins/datarace/detectors/fasttrack.c](plugins/datarace/detectors/fasttrack.c)

</details>



## Purpose and Scope

The `datarace` plugin is a dynamic binary instrumentation (DBI) tool built on top of MAMBO that detects potential data races in multi-threaded POSIX pthread applications [plugins/datarace/README.md:1-4](). It monitors memory accesses (reads and writes) and synchronisation operations (locks, unlocks, forks, and joins) to enforce the "happens-before" safety relation [plugins/datarace/README.md:30](). 

The plugin provides two alternative detector backends: **FastTrack** (which optimizes common-case checks to $O(1)$ using epochs) and **DJIT+** (which uses full vector clocks) [plugins/datarace/README.md:28-30](). This page documents the detector interface (`detector.h`), the algorithmic backends, the MAMBO plugin callback hooks (`datarace.c`), and configuration considerations.

Sources: [plugins/datarace/README.md:1-44](), [plugins/datarace/datarace.h:1-43]()

---

## Core Detector Interface (`detector.h`)

The shared abstraction layer between the `datarace` plugin and its detection engines is defined in `plugins/datarace/detectors/detector.h`. It establishes data structures for vector clocks, threads, locks, shared variables, and dynamic lists backed by MAMBO hash tables (`mambo_ht_t`) [plugins/datarace/detectors/detector.h:1-128]().

### Key Data Structures

* `vector_clock_t`: Represents a thread vector clock containing an array of integer timestamps (`clocks`), the clock `size`, and a `pthread_mutex_t` for thread-safe updates [plugins/datarace/detectors/detector.h:15-19]().
* `epoch_t`: Used exclusively by the FastTrack backend to compress vector clocks into a single `(thread_idx, clock)` pair for $O(1)$ happens-before evaluations [plugins/datarace/detectors/detector.h:21-28]().
* `thread_t`: Associates a thread index (`idx`) with its current vector clock (`vc`) [plugins/datarace/detectors/detector.h:39-42]().
* `lock_t`: Encapsulates a mutex's release vector clock (`vc`) [plugins/datarace/detectors/detector.h:53-56]().
* `variable_t`: Tracks access states for memory locations. Under FastTrack, it maintains read/write epochs and an overflow read vector clock (`rx_vc`) when sharing exceeds a single thread [plugins/datarace/detectors/detector.h:63-70](). Under DJIT+, it maintains full read (`rx`) and write (`wx`) vector clocks [plugins/datarace/detectors/detector.h:72-76]().

```mermaid
graph TD
    subcode["Code Entity Space: detector.h"]
    VC["vector_clock_t"] -->|clocks array| INT["int *clocks"]
    TH["thread_t"] -->|vc pointer| VC
    LK["lock_t"] -->|vc pointer| VC
    VB_FT["variable_t (FASTTRACK)"] -->|rx_epoch, wx_epoch| EP["epoch_t"]
    VB_FT -->|rx_vc| VC
    VB_DJ["variable_t (DJIT)"] -->|rx, wx| VC
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Core detector data structures bridging runtime state to algorithmic abstractions.*

Sources: [plugins/datarace/detectors/detector.h:1-128]()

---

## Detector Backends: FastTrack vs. DJIT+

### FastTrack Implementation (`fasttrack.c`)
FastTrack improves performance over traditional vector clock algorithms by observing that most memory locations are accessed by a single thread at a time. Instead of maintaining full vector clocks for every variable, FastTrack uses an `epoch_t` structure [plugins/datarace/detectors/detector.h:21-28](). 

* **$O(1)$ Read/Write Updates**: `epoch_happens_before_vc()` checks if an epoch happened before a thread's vector clock in constant time [plugins/datarace/detectors/fasttrack.c:113-124]().
* **Sharing Transition**: When multiple threads read a variable, `variable_update_read()` transitions the variable into shared mode (`is_shared = true`), allocating or utilizing `rx_vc` [plugins/datarace/detectors/fasttrack.c:213-235]().

### DJIT+ Implementation (`djit.c`)
DJIT+ maintains explicit read (`rx`) and write (`wx`) vector clocks for every tracked variable [plugins/datarace/detectors/djit.c:138-160]() and performs full vector clock comparisons (`vector_clock_happens_before`) on every read and write [plugins/datarace/detectors/djit.c:55-71]().

Sources: [plugins/datarace/detectors/fasttrack.c:1-259](), [plugins/datarace/detectors/djit.c:1-261]()

---

## Plugin Integration and Callback Flow (`datarace.c`)

The plugin initializes lists for threads, variables, and locks [plugins/datarace/datarace.c:44-46]() and registers hooks into MAMBO to intercept instruction execution, locking primitives, and thread lifecycle events [plugins/datarace/datarace.c:120-217]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Load / Store Instruction"] -->|Captured by| B["datarace_pre_inst_handler"]
        C["Pthread Mutex Lock"] -->|Captured by| D["datarace_pre_pthread_lock"]
        E["Thread Creation / Fork"] -->|Captured by| F["process_fork"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B -->|mambo_is_load / store| G["handle_read_write"]
        G -->|ld_st_addr| H["variable_list_smart_get"]
        H -->|variable_update_read / write| I["variable_t"]
        D -->|thread_data->mutex| J["process_lock"]
        J -->|lock_acquire| K["lock_t"]
        F -->|thread_list_smart_get| L["thread_list_t"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Bridging natural language instrumentation events to MAMBO plugin code entities.*

### Memory Interception (`datarace_pre_inst_handler`)
Every load and store instruction within the target application triggers `datarace_pre_inst_handler` [plugins/datarace/datarace.c:161-197]() unless filtered out by address thresholds or library path checks [plugins/datarace/datarace.c:166-176]().

1. **Filtering**: If `NO_PIE_ENABLE` is defined, instructions at addresses above `0x7000000000` (typically libc) are ignored [plugins/datarace/datarace.c:166-170](). Otherwise, `ignore_usr_lib()` checks symbol tables to bypass `/usr/` libraries [plugins/datarace/datarace.c:142-158]().
2. **Instrumentation Emission**: For valid memory instructions, the plugin emits inline code to push scratch registers, calculate the effective load/store address using `mambo_calc_ld_st_addr(ctx, reg2)` [plugins/datarace/datarace.c:187](), load metadata, and invoke `handle_read_write()` via a safe foreign function call (`emit_safe_fcall`) [plugins/datarace/datarace.c:183-194]().

```c
// Example snippet of load/store instrumentation emission in datarace.c
bool is_load = mambo_is_load(ctx);
bool is_store = mambo_is_store(ctx);
int tid = mambo_get_thread_id(ctx);

if (is_load || is_store) {
  emit_push(ctx, (1 << x0) | (1 << x1) | (1 << x2) | (1 << x3));
  mambo_calc_ld_st_addr(ctx, reg2); 
  emit_set_reg(ctx, reg3, inst_addr);
  emit_set_reg(ctx, reg1, tid);
  emit_set_reg(ctx, reg0, is_load);
  emit_safe_fcall(ctx, handle_read_write, 4);
  emit_pop(ctx, (1 << x0) | (1 << x1) | (1 << x2) | (1 << x3));
}
```

Sources: [plugins/datarace/datarace.c:1-217](), [plugins/datarace/datarace.h:1-43]()

---

## Data Structures and Memory Management

Lists (`thread_list_t`, `lock_list_t`, `variable_list_t`) maintain dynamic arrays alongside MAMBO hash tables (`mambo_ht_t`) to provide $O(1)$ average-case lookup from system identifiers (like OS thread IDs or memory addresses) to detector tracking objects [plugins/datarace/detectors/detector.h:87-126]().

* **Smart Getters**: Functions like `thread_list_smart_get()` check if an item exists in the hash table; if absent, they automatically allocate, initialize, and append a new tracking structure [plugins/datarace/detectors/djit.c:223-236]().
* **Thread Count Limitations**: The initial capacity and maximum thread count are bounded by `VC_INITIAL_SZ` (defined as 8 in `detector.h`) [plugins/datarace/detectors/detector.h:9-10](). Dynamic resizing of vector clocks across all existing threads is noted as a future TODO in the detector implementations [plugins/datarace/detectors/fasttrack.c:72-80]().

Sources: [plugins/datarace/detectors/detector.h:87-128](), [plugins/datarace/detectors/djit.c:188-261](), [plugins/datarace/detectors/fasttrack.c:1-259]()

---

## Build and Configuration

To compile and execute the datarace plugin with either backend, use the respective Makefile targets [plugins/datarace/README.md:12-32]():

```bash
# FastTrack backend
make datarace_ft
./mambo_datarace_ft /path/to/app

# DJIT+ backend
make datarace_djit
./mambo_datarace_djit /path/to/app
```

### Configuration Macros (`datarace.h`)
* `NO_PIE_ENABLE`: When defined, ignores addresses above `0x7000000000` to bypass libc without symbol lookups (requires applications to be compiled with `-no-pie`) [plugins/datarace/datarace.h:15-19]().
* `INFO` / `DEBUG`: Controls verbosity of synchronization logging (locks, unlocks, forks, joins) to `stderr` [plugins/datarace/datarace.h:21-36]().

Sources: [plugins/datarace/README.md:1-44](), [plugins/datarace/datarace.h:1-43]()

---

# Page: Tracing and Profiling Plugins

# Tracing and Profiling Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/branch_count.c](plugins/branch_count.c)
- [plugins/follow_exec.c](plugins/follow_exec.c)
- [plugins/hotspot.c](plugins/hotspot.c)
- [plugins/instruction_mix.c](plugins/instruction_mix.c)
- [plugins/mtrace.S](plugins/mtrace.S)
- [plugins/mtrace.c](plugins/mtrace.c)
- [plugins/mtrace.h](plugins/mtrace.h)
- [plugins/poc_log_returns.c](plugins/poc_log_returns.c)
- [plugins/soft_div.c](plugins/soft_div.c)
- [plugins/strace.c](plugins/strace.c)
- [plugins/symbol_example.c](plugins/symbol_example.c)
- [plugins/tb_count.c](plugins/tb_count.c)

</details>



## Purpose and Scope

This page provides full technical documentation for the bundled tracing, profiling, analysis, and transformation plugins shipped with MAMBO under `plugins/`. These plugins leverage MAMBO's new plugin API (`PLUGINS_NEW`) to register callbacks for thread lifecycles, instruction instrumentation, system calls, and function hooks. The page details the implementation, data flows, and key internal mechanisms for `mtrace`, `strace`, `hotspot`, `branch_count`, `tb_count`, `instruction_mix`, `soft_div`, `follow_exec`, `poc_log_returns`, and `symbol_example`.

---

## 1. Execution and System Call Tracing Plugins

MAMBO provides lightweight interception mechanisms for monitoring process-level behaviors, such as system call execution (`strace`) and multi-process propagation (`follow_exec`).

### System Call Tracing (`strace`)
The `strace` plugin logs system call entry and exit points, printing the call number, first four arguments, and return value.
* **Key Functions**: `strace_pre` and `strace_post` registered via `mambo_register_pre_syscall_cb` and `mambo_register_post_syscall_cb` [plugins/strace.c:34-56]().
* **Data Flow**: On system call entry, `mambo_syscall_get_no` and `mambo_syscall_get_args` retrieve register values, which are printed to `stderr` [plugins/strace.c:34-42](). Upon completion, `mambo_syscall_get_return` fetches the return code [plugins/strace.c:44-49]().

### Process Following (`follow_exec`)
The `follow_exec` plugin intercepts `execve` system calls to ensure that any child process spawned by a controlled application is also executed under MAMBO's control.
* **Implementation**: Registers a pre-syscall callback `follow_exec_syscall` [plugins/follow_exec.c:48-89](). 
* **Mechanism**: When `__NR_execve` is encountered, the plugin bypasses the kernel's native execution using `mambo_syscall_bypass`, reads `/proc/self/exe` to find the path to the MAMBO binary, reconstructs the argument vector (`argv`) with the MAMBO binary as `argv[0]`, and invokes `raw_syscall` to launch the target under MAMBO [plugins/follow_exec.c:54-82]().

```mermaid
graph TD
    A["Application execve()"] --> B["follow_exec_syscall()"]
    B --> C{"Is __NR_execve?"}
    C -->|Yes| D["mambo_syscall_bypass()"]
    D --> E["Read /proc/self/exe into self_exe"]
    E --> F["Prepend self_exe to argv"]
    F --> G["raw_syscall(__NR_execve, self_exe, tmp_argv, envp)"]
    C -->|No| H["Continue Normal Execution"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/strace.c:34-56](), [plugins/follow_exec.c:48-100]()*

---

## 2. Instruction and Memory Tracing Plugins

These plugins monitor individual instruction semantics, capturing memory references or specific branching behaviors.

### Memory Access Tracing (`mtrace`)
The `mtrace` plugin logs load and store operations by capturing their memory addresses and access sizes in a thread-local buffer, flushing to stderr when full via an optimized assembly trampoline.
* **Data Structures**: `struct mtrace_entry` holds the address and info bitmask (size and load/store flag), stored inside a per-thread `struct mtrace` buffer (`BUFLEN` = 2047) [plugins/mtrace.h:1](), [plugins/mtrace.c:29-37]().
* **Instrumentation**: `mtrace_pre_inst_handler` emits inline code to compute the target address via `mambo_calc_ld_st_addr`, packs the size and type, and calls `mtrace_buf_write` [plugins/mtrace.c:54-86]().
* **Assembly Trampoline**: `mtrace_buf_write` (implemented in AArch32 and AArch64 assembly) appends the entry to the buffer and triggers `mtrace_print_buf` when the buffer fills up [plugins/mtrace.S:30-105]().

```mermaid
graph TD
    A["mtrace_pre_inst_handler()"] --> B["mambo_calc_ld_st_addr()"]
    B --> C["emit_fcall(mtrace_buf_write)"]
    C --> D["mtrace_buf_write.S"]
    D --> E{"Buffer Full?"}
    E -->|Yes| F["mtrace_print_buf()"]
    E -->|No| G["Return to Code Cache"]

    classDef default stroke:#000,fill:#fff;
```

### Return Logging Proof-of-Concept (`poc_log_returns`)
The `poc_log_returns` plugin inspects instructions during translation and instruments function return sites (`BX LR` on ARM, `JALR x0, x1` on RISC-V) to print the caller and return addresses using safe foreign calls (`emit_safe_fcall`) [plugins/poc_log_returns.c:33-75]().

*Sources: [plugins/mtrace.c:29-110](), [plugins/mtrace.S:30-105](), [plugins/mtrace.h:1](), [plugins/poc_log_returns.c:33-83]()`

---

## 3. Profiling and Counting Plugins

Profiling plugins gather quantitative execution metrics at the basic block, branch, or instruction category level.

### Branch Counting (`branch_count`)
* **Purpose**: Counts direct branches, indirect branches, and returns per thread and globally.
* **Implementation**: `branch_count_pre_inst_handler` checks `mambo_get_branch_type(ctx)` and increments thread-private counters using `emit_counter64_incr` [plugins/branch_count.c:72-88](). Thread exit handlers aggregate statistics into `global_counters` using atomic increments (`atomic_increment_u64`) [plugins/branch_count.c:53-65]().

### Thumb Table Branch Counting (`tb_count`)
* **Purpose**: Specialized AArch32 plugin tracking the execution of Thumb-2 table branch instructions (`TBB32` and `TBH32`) [plugins/tb_count.c:29-59]().
* **Implementation**: Injects inline assembly sequences to load, increment, and store 64-bit per-thread counters [plugins/tb_count.c:40-50]().

### Instruction Mix (`instruction_mix`)
* **Purpose**: Categorizes and counts executed instructions across integer, floating-point, load, store, branch, prefetch, and atomic categories [plugins/instruction_mix.c:32-44]().
* **Implementation**: Uses `instruction_count_pre_inst_handler` to decode instruction fields (e.g., `a64_data_proc_reg2_decode_fields`) and update respective thread-private counters [plugins/instruction_mix.c:110-227]().

### Hotspot Basic Block Profiling (`hotspot`)
* **Purpose**: Identifies hot basic blocks by maintaining execution frequency counts in a thread-local hash map (`mambo_ht_t`), which are merged into a global frequency table upon thread exit.
* **Key Functions**:
  * `hotstat_pre_thread_cb`: Initializes a thread-local hash table via `mambo_ht_init` [plugins/hotspot.c:64-89]().
  * `hotstat_pre_basic_block_cb`: Intercepts basic block entry, looks up the source address in the local hash map, allocates a counter if missing, and increments it via `emit_counter64_incr` [plugins/hotspot.c:152-191]().
  * `hotstat_post_thread_cb`: Locks the global hash map (`__mambo_ht_lock`) and merges thread-local counts into global aggregates [plugins/hotspot.c:91-150]().

```mermaid
graph TD
    A["hotstat_pre_thread_cb()"] --> B["mambo_ht_init()"]
    B --> C["hotstat_pre_basic_block_cb()"]
    C --> D["mambo_ht_get_nolock()"]
    D --> E["emit_counter64_incr()"]
    F["hotstat_post_thread_cb()"] --> G["__mambo_ht_lock()"]
    G --> H["Merge Local Map into Global Map"]
    H --> I["__mambo_ht_unlock()"]

    classDef default stroke:#000,fill:#fff;
```

*Sources: [plugins/branch_count.c:37-88](), [plugins/tb_count.c:29-76](), [plugins/instruction_mix.c:32-227](), [plugins/hotspot.c:64-191]()`

---

## 4. Transformation and Utility Plugins

### Software Division (`soft_div`)
The `soft_div` plugin is an AArch32 transformation module that intercepts `SDIV` and `UDIV` instructions and replaces them with calls to standard ABI runtime helper routines (`__aeabi_idiv` and `__aeabi_uidiv`) [plugins/soft_div.c:21-25]().
* **Implementation**: `soft_div_pre_inst` checks for A32 or T32 division opcodes, allocates scratch registers avoiding parameter conflicts, saves processor flags and registers via push/pop sequences, sets up `r0` (numerator) and `r1` (denominator), performs an ABI function call (`emit_arm_fcall` / `emit_thumb_fcall`), restores flags, and calls `mambo_replace_inst(ctx)` [plugins/soft_div.c:50-145]().

### Symbol Hooking Example (`symbol_example`)
Demonstrates how to intercept library functions using MAMBO's symbol resolution engine.
* **Implementation**: Registers a function callback on `malloc` via `mambo_register_function_cb` [plugins/symbol_example.c:51-57](). The hook handler (`se_hook`) uses `get_symbol_info_by_addr` to resolve instruction addresses to human-readable ELF symbol names (`at_name` and `caller_name`) during execution [plugins/symbol_example.c:31-49]().

```mermaid
graph TD
    A["mambo_register_function_cb(malloc)"] --> B["se_hook()"]
    B --> C["emit_safe_fcall(se_print)"]
    C --> D["get_symbol_info_by_addr()"]
    D --> E["Print Allocation and Caller Symbol Names"]

    classDef default stroke:#000,fill:#fff;
```

*Sources: [plugins/soft_div.c:21-151](), [plugins/symbol_example.c:20-57]()`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/hw_div.S](test/hw_div.S)
- [test/makefile](test/makefile)
- [test/mmap_munmap.c](test/mmap_munmap.c)
- [test/mprotect_exec.c](test/mprotect_exec.c)
- [test/self_modifying.c](test/self_modifying.c)
- [test/signals.S](test/signals.S)
- [test/signals.c](test/signals.c)

</details>



## Purpose and Scope

MAMBO includes a regression test suite located under the `test/` directory to validate the correctness of its dynamic binary modification engine across various architectures (A32, T32, and A64). The test suite ensures robust handling of OS interactions, memory permissions, self-modifying code, and specialized instruction sequences. 

This page provides a high-level overview of the regression testing framework and build targets defined in `test/makefile:1-37`(). For detailed technical breakdowns of specific test categories, see the child pages:
- [Runtime Behaviour Tests](#6.1)
- [Instruction-level Tests](#6.2)

---

## Test Suite Architecture and Build Targets

The test suite is structured around a central Makefile [test/makefile:1-36]() that detects the host architecture and compiles portable tests alongside architecture-specific modules using PIE encoders and decoders (`pie/`).

```mermaid
---
title: "Test Suite Build and Execution Flow"
---
graph TD
  Makefile["test/makefile"] -->|Portable Targets| SignalsSource["test/signals.c"]
  Makefile -->|Portable Targets| SignalsAsm["test/signals.S"]
  Makefile -->|Portable Targets| MmapSource["test/mmap_munmap.c"]
  Makefile -->|Portable Targets| MprotectSource["test/mprotect_exec.c"]
  Makefile -->|AArch32 Target| HwDiv["test/hw_div.S"]
  SignalsSource -->|Builds| ExecSignals["signals"]
  MmapSource -->|Builds| ExecMmap["mmap_munmap"]
  HwDiv -->|Builds| ExecDiv["hw_div"]
```
Sources: `test/makefile:1-37`(), `test/signals.c:20-50`(), `test/mmap_munmap.c:20-30`(), `test/hw_div.S:25-35`()

The core build rules categorize tests into portable subsets (`mmap_munmap`, `mprotect_exec`, `self_modifying`, `signals`, `load_store`) and architecture-specific extensions such as `hw_div` for AArch32 [test/makefile:17-23]().

---

## 6.1 Runtime Behaviour Tests

Runtime behaviour tests evaluate how MAMBO handles asynchronous events, system call notifications, and dynamic memory alterations. These tests cover signal delivery under heavy code cache churn, virtual memory protection shifts (`mprotect`), and code cache invalidation triggered by self-modifying code (`test/self_modifying.c:1-114`()).

```mermaid
---
title: "Signal Handling Test Interaction"
---
graph TD
  Main["test/signals.c:main"] -->|Registers Handler| Sigaction["sigaction()"]
  Thread["test/signals.c:signal_parent"] -->|Sends TGKIL| Kernel["Linux Kernel"]
  Kernel -->|Delivers SIGRTMIN| SignalHandler["test/signals.c:sigusr_handler"]
  AsmLoops["test/signals.S:test_cbz"] -->|Executes Instructions| CodeCache["Code Cache Validation"]
```
Sources: `test/signals.c:113-140`(), `test/signals.c:98-111`(), `test/signals.S:24-42`()

For in-depth analysis of signal dispatchers, self-modifying code handlers, memory mapping checks (`test/mmap_munmap.c:1-69`()), and execution guard checks (`test/mprotect_exec.c:1-73`()), see [Runtime Behaviour Tests](#6.1).

---

## 6.2 Instruction-level Tests

Instruction-level tests focus on verifying correct translation and execution of complex memory access patterns, load/store pairs, and architecture-specific extensions (such as ARMv8.1/v8.2 atomic instructions). These tests reside under `test/arm_insts` and utilize custom test harnesses to validate individual instruction semantics within and outside the code cache.

For details on instruction translation coverage and test implementations, see [Instruction-level Tests](#6.2).

---

# Page: Runtime Behaviour Tests

# Runtime Behaviour Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/.gitignore](test/.gitignore)
- [test/hw_div.S](test/hw_div.S)
- [test/ihl_test.c](test/ihl_test.c)
- [test/makefile](test/makefile)
- [test/mmap_munmap.c](test/mmap_munmap.c)
- [test/mprotect_exec.c](test/mprotect_exec.c)
- [test/self_modifying.c](test/self_modifying.c)
- [test/signals.S](test/signals.S)
- [test/signals.c](test/signals.c)

</details>



## Purpose and Scope
This page details the runtime behaviour test suite located in the `test/` directory of MAMBO. These tests validate how the Dynamic Binary Modification (DBM) engine handles complex operating system interactions, asynchronous signals, self-modifying code, fine-grained memory management (`mmap`/`munmap`/`mprotect`), architecture-specific features (such as hardware division (`hw_div`)), and inline hash lookup scenarios (`ihl_test`). 

---

## 1. Test Suite Architecture and Makefile
The test suite is managed via `test/makefile`, which detects the target architecture (`arm`, `aarch64`) using the compiler's dumpmachine output and links against the appropriate PIE (Platform Independent Encoder/Decoder) modules (`[test/makefile:1-10]()`).

The makefile defines three primary aggregated targets (`[test/makefile:17-21]()`):
- `portable`: Builds tests that run across all supported architectures (`mmap_munmap`, `mprotect_exec`, `self_modifying`, `signals`, `load_store`).
- `aarch32`: Builds portable targets plus AArch32-specific tests (`hw_div`).
- `aarch64`: Builds portable targets for AArch64.

```mermaid
graph TD
    A["Makefile Target Entry"] --> B{{"Architecture Check"}}
    B -->|"arm / aarch32"| C["Compile aarch32 targets: hw_div, signals, self_modifying"]
    B -->|"aarch64"| D["Compile aarch64 targets: signals, self_modifying"]
    C --> E["Link PIE Encoders: pie-arm-encoder.o, pie-thumb-encoder.o"]
    D --> F["Link PIE Encoders: pie-a64-encoder.o"]
    
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```
*Figure 1: Test build pipeline and architecture target resolution.*

**Sources:** `[test/makefile:1-36]()`

---

## 2. Signal Handling and Asynchronous Concurrency Tests
Signal tests (`test/signals.c` and `test/signals.S`) verify that MAMBO correctly intercepts, translates, and delivers UNIX signals without breaking internal register state, shadow stacks, or code cache control flow.

### Key Scenarios Tested
1. **Basic Signal Delivery**: Standard delivery of `SIGUSR1` via `kill()` with custom sigaction handlers (`[test/signals.c:116-126]()`).
2. **Code Cache Flush Interaction**: Signal delivery immediately following code cache allocation and execution (`fill_cc()`) (`[test/signals.c:80-96](), [test/signals.c:128-133]()`).
3. **`sigsuspend` Integration**: Masking signals and suspending execution until delivery (`[test/signals.c:134-153]()`).
4. **Race Conditions with Code Generation**: Periodic timer interrupts (`SIGALRM` via `setitimer`) concurrent with code cache filling (`[test/signals.c:154-179]()`).
5. **Missed Signals / Threaded Interception**: Spawning a parent thread using `tgkill` to continuously fire `SIGRTMIN` at the worker thread to detect dropped signals (`[test/signals.c:98-111](), [test/signals.c:181-193]()`).
6. **Complex Control Flow Signal Safety**: Testing signals inside basic blocks containing compare-and-branch instructions (`CBZ`, `CBNZ`, `TBZ`, `TBNZ`) and A32 direct/indirect branches (`[test/signals.c:195-229](), [test/signals.S:28-130]()`).
7. **Synchronous Traps**: Handling `SIGTRAP` generated by software breakpoint instructions (`bkpt` on ARM, `brk` on AArch64) (`[test/signals.c:231-243]()`).

```mermaid
graph TD
    subgraph test/signals.c
        A["main()"] --> B["sigaction Setup SIGUSR1/SIGALRM/SIGRTMIN"]
        B --> C["fill_cc() JIT Loop"]
        C --> D["pthread_create() signal_parent"]
    end

    subgraph test/signals.S
        D --> E["test_cbz / test_tbz / test_a32_direct"]
        E --> F["Async tgkill / SIGALRM Interrupt"]
    end

    subgraph MAMBO Engine
        F --> G["signal_dispatcher()"]
        G --> H["Frame Translation & Trampoline"]
        H --> I["Resume Modified Code Cache Context"]
    end

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```
*Fixture 2: Signal interception and thread concurrency data flow.*

**Sources:** `[test/signals.c:1-243]()`, `[test/signals.S:1-131]()`

---

## 3. Self-Modifying Code and JIT Execution Tests
The self-modifying code test (`test/self_modifying.c`) ensures that dynamic instruction generation, cache invalidation, and multithreaded runtime code updates function correctly under DBM translation.

### Implementation Details
- Allocates an executable, writable page via `mmap` with `PROT_READ | PROT_WRITE | PROT_EXEC` (`[test/self_modifying.c:93-96]()`).
- Uses PIE encoders to emit raw assembly sequences (such as syscall wrappers for `__NR_write`) directly into memory (`[test/self_modifying.c:63-77]()`).
- Explicitly calls `__clear_cache()` and instruction synchronization barriers (`isb`) to maintain coherence between data and instruction caches (`[test/self_modifying.c:89](), [test/self_modifying.c:100](), [test/self_modifying.c:111]()`).
- Spawns a background `compiler_thread` to test concurrent JIT compilation and cross-thread code emission (`[test/self_modifying.c:87-91](), [test/self_modifying.c:107-112]()`).

**Sources:** `[test/self_modifying.c:1-113]()`

---

## 4. Memory Management and Protection Tests
Runtime memory tests validate that MAMBO's internal virtual memory tracking (`vm_op_t`, system call interceptors for `mmap`/`munmap`/`mprotect`) correctly handles guest application memory modifications.

### `mmap_munmap.c`
- Tests invalid allocations (`0`-sized `mmap`) (`[test/mmap_munmap.c:31-33]()`).
- Validates single-page and multi-page allocations (`[test/mmap_munmap.c:35-44]()`).
- Performs partial unmapping (unmapping the first page, last page, and intermediate pages of a large `10`-page allocation) and subsequent remapping (`[test/mmap_munmap.c:45-65]()`).

### `mprotect_exec.c`
- Tests `mprotect` permission transitions on fixed-address allocations (`BASEADDR 0x80000`) (`[test/mprotect_exec.c:27-48]()`).
- Validates multi-page selective protection changes (`PROT_READ`, `PROT_READ | PROT_EXEC`, `PROT_NONE`) across discontiguous page ranges (`[test/mmap_munmap.c:50-68]()`).

**Sources:** `[test/mmap_munmap.c:1-68](), [test/mprotect_exec.c:1-72]()`

---

## 5. Architecture-Specific and Special Instruction Tests

### Hardware Division (`hw_div.S`)
`test/hw_div.S` contains assembly routines exercising integer division instructions (`SDIV`, `UDIV`) in both A32 and Thumb execution modes, combined with conditional execution blocks (`ITTTT`, `ITTET`, `ITTEE`) (`[test/hw_div.S:29-93]()`). This test is instrumental for validating instruction replacement plugins (e.g., `plugins/soft_div`) on hardware lacking native division instructions.

### Inline Hash Lookup (`ihl_test.c`)
`test/ihl_test.c` implements a dense switch-case structure executed over many iterations (`10,000` loops) (`[test/ihl_test.c:23-55]()`). It stresses MAMBO's Inline Hash Lookup (IHL) and indirect branch target caching mechanisms by generating high volumes of distinct branch targets.

**Sources:** `[test/hw_div.S:1-95](), [test/ihl_test.c:1-56]()`

---

# Page: Instruction-level Tests

# Instruction-level Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/arm_insts/v8.1/CASPx.c](test/arm_insts/v8.1/CASPx.c)
- [test/arm_insts/v8.1/CASx.c](test/arm_insts/v8.1/CASx.c)
- [test/arm_insts/v8.1/LDADDx.c](test/arm_insts/v8.1/LDADDx.c)
- [test/arm_insts/v8.1/makefile](test/arm_insts/v8.1/makefile)
- [test/load_store.S](test/load_store.S)
- [test/load_store.c](test/load_store.c)

</details>



## Purpose and Scope
This page details the instruction-level verification suites located under the `test/` directory of the MAMBO repository. The scope encompasses comprehensive load and store validation across AArch32 (A32, Thumb-16, Thumb-32) and AArch64 architectures via `test/load_store.c` and `test/load_store.S`, alongside modern ARMv8.1/v8.2 atomic instruction tests (such as Compare-and-Swap and Atomic Add extensions) housed in `test/arm_insts/v8.1/`. These tests ensure that the dynamic binary modification (DBM) engine correctly decodes, translates, modifies, and executes complex instruction patterns, addressing edge cases in register addressing, memory indexing, and synchronization primitives.

---

## 1. Load and Store Testing Infrastructure
The load and store test suite systematically exercises all addressing modes, register widths, and indexing variants available in ARM instruction sets. 

### Memory Layout and Harness Execution
The test harness is implemented in `test/load_store.c`. It allocates fixed virtual memory regions for executable code, heap data, and stack storage using `mmap` with predetermined base addresses:
- `CODE_BASE` (`0x50000000`) [test/load_store.c:40]()
- `HEAP_BASE` (`0x60000000`) [test/load_store.c:41]()
- `STACK_BASE` (`0x70000000`) [test/load_store.c:42]()

The `test_wrapper` function copies compiled test routines from read-only segments into the executable `code` buffer, flushes the instruction cache using `__clear_cache`, and invokes the test routine with the designated heap and stack pointers [test/load_store.c:66-83]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TestHarnessInitialization"] --> B["MemoryMapping"]
        B --> C["RoutineRelocation"]
        C --> D["SignalDrivenValidation"]
    end
    subgraph "CodeEntitySpace"
        E["main"] --> F["mmap_Regions"]
        F --> G["test_wrapper"]
        G --> H["print_addr_and_retry"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Diagram 1: Natural Language to Code Entity mapping for the load/store test harness execution flow.*

**Sources:** `[test/load_store.c:37-180]()`

### Signal-Driven Fault Validation
When invoked with the `-t` flag, `test/load_store.c` configures signal handlers (`print_addr_and_retry` and `remove_breakpoint`) to intercept `SIGSEGV` and `SIGTRAP` [test/load_store.c:131-157](). This allows the harness to verify faulting memory addresses and dynamically patch instructions or permissions during runtime:
- `print_addr_and_retry`: Intercepts `SIGSEGV`, restores page protections on heap and stack regions, inserts architectural breakpoint instructions (`arm_bkpt` or `a64_BRK`), and retries [test/load_store.c:85-115]().
- `remove_breakpoint`: Intercepts `SIGTRAP`, revokes memory access permissions (`PROT_NONE`), and restores original instructions [test/load_store.c:117-128]().

**Sources:** `[test/load_store.c:85-157]()`

---

## 2. Assembly Load/Store Coverage
Instruction sequences are defined in `test/load_store.S`. The file contains isolated routines for Thumb-16 (`test_thumb16`), Thumb-32 (`test_thumb32`), and A32/A64 equivalents.

| Instruction Category | Supported Variants & Modes | File Context Reference |
| :--- | :--- | :--- |
| **Standard Loads/Stores** | `LDR`, `LDRB`, `LDRH`, `STR`, `STRB`, `STRH` with register/immediate offsets | `[test/load_store.S:35-80]()` |
| **Signed Loads** | `LDRSB`, `LDRSH` with shift and register combinations | `[test/load_store.S:82-90]()` |
| **Block Data Transfers** | `LDMFD`, `STMEA` with and without writeback (`!`) | `[test/load_store.S:91-104]()` |
| **Stack Operations** | `PUSH`, `POP` across general-purpose and floating-point registers | `[test/load_store.S:105-124]()` |
| **Indexed Addressing** | Pre-index (`!`) and post-index variants with positive/negative offsets | `[test/load_store.S:219-281]()` |
| **Doubleword Access** | `LDRD`, `STRD` with immediate offsets and pre-indexing | `[test/load_store.S:282-293]()` |

**Sources:** `[test/load_store.S:30-293]()`

---

## 3. ARMv8.1 and ARMv8.2 Atomic Instruction Tests
The `test/arm_insts/v8.1/` directory contains regression tests for newer ARM architectural extensions, verifying atomic memory operations (Large System Extensions - LSE).

### Build Configuration
The local `makefile` detects the host architecture (`aarch64` or `aarch32`) and compiles architecture-specific test binaries [test/arm_insts/v8.1/makefile:1-11](). For AArch64, it compiles targets like `CASx`, `CASPx`, `LDADDx`, and related atomic instructions [test/arm_insts/v8.1/makefile:4-5]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ArchitectureDetection"] --> B["TargetCompilation"]
        B --> C["AtomicInstructionExecution"]
        C --> D["AssertionValidation"]
    end
    subgraph "CodeEntitySpace"
        E["makefile"] --> F["CASx_c"]
        F --> G["test_standard"]
        G --> H["assert_checks"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Diagram 2: Natural Language to Code Entity mapping for ARMv8.1 atomic test compilation and execution.*

**Sources:** `[test/arm_insts/v8.1/makefile:1-14]()`

### Atomic Operations Implementation Patterns
Tests in this directory make heavy use of GNU inline assembly (`asm`) to issue atomic instructions across different granularities (standard 64-bit, byte, and halfword).

#### Compare-and-Swap (`CASx.c`)
The `CASx` test suite exercises Compare-and-Swap operations with varying ordering semantics (`casa`, `casal`, `casl`, and base `cas`) across 64-bit (`test_standard`), 8-bit (`test_byte`), and 32/16-bit (`test_halfword`) widths [test/arm_insts/v8.1/CASx.c:10-134]().

```c
void test_standard() {
    uint64_t *val_64 = (uint64_t *)malloc(sizeof(uint64_t));
    *val_64 = FIRST_VAL;
    asm (
        "mov x3, %0\n\t"
        "mov x5, %1\n\t"
        "mov x4, %2\n\t"
        "cas x3,x5,[x4]\n\t"
        :: "I"(FIRST_VAL), "I"(SECOND_VAL), "r"(val_64)
    );
    assert(*val_64 == SECOND_VAL);
    free(val_64);
}
```
*Snippet: Standard 64-bit CAS test implementation (`[test/arm_insts/v8.1/CASx.c:10-20]`).*

**Sources:** `[test/arm_insts/v8.1/CASx.c:1-142]()`

#### Paired Compare-and-Swap (`CASPx.c`)
`CASPx.c` validates double-word paired atomic compare-and-swap (`casp`, `caspa`, `caspal`, `caspl`) on 128-bit aligned memory blocks, ensuring expected update behavior on paired registers [test/arm_insts/v8.1/CASPx.c:11-70]().

**Sources:** `[test/arm_insts/v8.1/CASPx.c:1-76]()`

#### Atomic Add (`LDADDx.c`)
`LDADDx.c` tests atomic fetch-and-add operations (`ldadd`, `ldadda`, `ldaddal`, `ldaddl`) over standard, byte, and halfword types, verifying both the updated memory location and sequential consistency constraints [test/arm_insts/v8.1/LDADDx.c:9-122]().

**Sources:** `[test/arm_insts/v8.1/LDADDx.c:1-129]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/internal.c](api/internal.c)
- [api/plugin_support.c](api/plugin_support.c)
- [api/plugin_support.h](api/plugin_support.h)
- [dbm.c](dbm.c)
- [dbm.h](dbm.h)
- [dispatcher.c](dispatcher.c)
- [signals.c](signals.c)
- [traces.c](traces.c)

</details>



This page provides full technical definitions, architecture roles, and code pointers for MAMBO-specific terms, data structures, and runtime primitives.

## Term Definitions and Code Pointers

### DBM (Dynamic Binary Modification)
* **Definition**: A runtime technique that modifies the machine code of an executing program on the fly without requiring access to source code. MAMBO uses DBM to intercept control flow, translate instructions, and insert instrumentation for plugins.
* **Code Pointers**: Entry point and engine setup in `dbm.c` [dbm.c:1-74](), core definitions in `dbm.h` [dbm.h:1-278]().

### DBI (Dynamic Binary Instrumentation)
* **Definition**: The practice of adding analysis or profiling code into a program during its execution. MAMBO provides a plugin API (`api/plugin_support.h`) enabling DBI plugins (such as `cachesim`, `memcheck`, and `datarace`) to register callbacks and inspect instructions, memory accesses, and system calls.
* **Code Pointers**: Plugin interface definitions in `api/plugin_support.h` [api/plugin_support.h:1-215]() and implementation in `api/plugin_support.c` [api/plugin_support.c:1-238]().

### Code Cache
* **Definition**: A dedicated, executable region of memory allocated by MAMBO where translated basic blocks and traces are stored. Managed per thread via `dbm_code_cache` structures.
* **Code Pointers**: Cache structure definitions `dbm_code_cache` and `dbm_code_cache_meta` in `dbm.h` [dbm.h:137-188](); cache flushing logic via `flush_code_cache` in `dbm.c` [dbm.c:75-102]().

### Basic Block (BB)
* **Definition**: A linear sequence of instructions with a single entry point and a single exit point (no internal branches or branch targets). MAMBO scans and translates basic blocks into the code cache.
* **Code Pointers**: Basic block structure `dbm_block` [dbm.h:137-139](); allocation via `allocate_bb` [dbm.c:149-157]().

### Trace
* **Definition**: A hot execution path formed by chaining multiple basic blocks together based on runtime profiling counts. Traces optimize execution by eliminating unconditional branch overhead between frequently executed basic blocks.
* **Code Pointers**: Trace scanning and installation in `traces.c` [traces.c:68-100](); trace metadata structures in `dbm.h` [dbm.h:198-227]().

### Fragment
* **Definition**: A generic term in MAMBO encompassing both translated basic blocks and traces stored within the code cache. Managed using `cc_type` (identifying basic blocks vs. traces).
* **Code Pointers**: `cc_type` enum definition in `dbm.h` [dbm.h:85-89](); fragment context helpers in `api/internal.c` [api/internal.c:29-60]().

### IHL (Inline Hash Lookup)
* **Definition**: An optimization mechanism used for indirect branch resolution. Instead of invoking the full runtime dispatcher for every indirect branch, a small hash lookup sequence is inlined directly into the code cache to quickly map target addresses to cached fragment addresses.
* **Code Pointers**: Dispatched and managed through architecture-specific backends and function wrappers [api/internal.c:101-141]().

### PIE (Position Independent Encoder/Decoder)
* **Definition**: MAMBO’s internal instruction specification, encoding, and decoding layer. Built using Ruby generators from architecture specification text files, PIE provides robust decoding and emission wrappers for AArch32 (A32/T32), AArch64, and RISC-V.
* **Code Pointers**: Submodule architecture described in section 3.4 of the repository; header inclusions in `dbm.h` [dbm.h:31-34]() and `signals.c` [signals.c:30-46]().

### Stub BB (Stub Basic Block)
* **Definition**: A placeholder basic block that contains only a call back to the runtime dispatcher. Stub BBs are generated when a branch target is not yet cached or when optimistic direct linking requires a fallback path (e.g., branch-not-taken exits).
* **Code Pointers**: `stub_bb` and `lookup_or_stub` functions in `dbm.c` [dbm.c:163-204]().

### Scratch Registers
* **Definition**: Temporary registers reserved or temporarily repurposed by MAMBO runtime helpers and plugin code emission routines to perform address calculations, state saves, or branch jumping without corrupting application state.
* **Code Pointers**: Register management within code emission contexts [api/internal.c:104-135]().

### UNLINK_SIGNAL
* **Definition**: A dedicated POSIX signal used internally by MAMBO for asynchronous operations across threads, particularly for lazy unlinking of code cache branches when memory protections change or code is invalidated.
* **Code Pointers**: Signal handler installation via `install_system_sig_handlers` in `signals.c` [signals.c:68-75]().

### vm_op_t
* **Definition**: An enumeration representing virtual memory operations (such as `mmap`, `mprotect`, `munmap`, and `brk`) intercepted by MAMBO to track code modifications, memory mapping changes, and shadow memory consistency.
* **Code Pointers**: `vm_ctx` and `vm_op_t` usage in `api/plugin_support.h` [api/plugin_support.h:60-68]().

### cc_type
* **Definition**: An enumeration distinguishing the type of code cache entry: basic blocks (`mambo_bb`), traces (`mambo_trace`), or trace entry points (`mambo_trace_entry`).
* **Code Pointers**: `cc_type` definition in `dbm.h` [dbm.h:85-89](); usage in `api/plugin_support.h` [api/plugin_support.h:31-33]().

### dbm_thread
* **Definition**: The core per-thread execution and state structure containing thread-specific code caches, metadata arrays, hash tables for entry lookup, active trace state, plugin private data pointers, and signal pending flags.
* **Code Pointers**: `dbm_thread` struct definition in `dbm.h` [dbm.h:235-278](); thread-local instance `current_thread` in `dbm.c` [dbm.c:70]().

---

## Architecture-to-Code Entity Mapping

The following diagram bridges natural language concepts of MAMBO’s execution engine to their precise C structures and functions in the source code.

```mermaid
graph TD
    A["Natural Language: Thread State"] --> B["dbm_thread struct\n[dbm.h:235-278]"]
    C["Natural Language: Code Cache"] --> D["dbm_code_cache & dbm_code_cache_meta\n[dbm.h:137-188]"]
    E["Natural Language: Runtime Dispatcher"] --> F["dispatcher()\n[dispatcher.c:47-100]"]
    G["Natural Language: Instruction Scanners"] --> H["scan() / scan_a64() / scan_t32()\n[dbm.c:136], [traces.c:85-92]"]
    I["Natural Language: Plugin Context"] --> J["mambo_context & mambo_plugin\n[api/plugin_support.h:89-122]"]

    B --> D
    F --> H
    J --> F

    subgraph "Engine Space"
        B
        D
        F
        H
    end

    subgraph "API Space"
        J
    end
```
*Sources: `dbm.h`, `dbm.c`, `dispatcher.c`, `traces.c`, `api/plugin_support.h`*

---

## Control Flow & Lookup Lifecycle Diagram

The diagram below illustrates how runtime lookups interact between code cache entry hash tables, stub basic blocks, and the dynamic scanner.

```mermaid
graph TD
    BB["Indirect/Direct Branch Target"] --> CL["cc_lookup()\n[dbm.c:104-107]"]
    CL -->|Hit| CHK{"Is Trace or Valid BB?"}
    CL -->|Miss| STUB["lookup_or_stub()\n[dbm.c:196-204]"]
    
    CHK -->|Valid Cache Entry| RET["Jump to Code Cache Address"]
    CHK -->|Stub / Invalid| SCAN["scan()\n[dbm.c:136]"]
    
    STUB --> ALC["allocate_bb()\n[dbm.c:149-157]"]
    ALC --> STBB["stub_bb()\n[dbm.c:163-194]"]

    subgraph "Lookup and Scan Engine"
        CL
        CHK
        STUB
        SCAN
        ALC
        STBB
    end
```
*Sources: `dbm.h`, `dbm.c`, `dispatcher.c`*

---

Sources:
- `dbm.h`
- `dbm.c`
- `dispatcher.c`
- `traces.c`
- `signals.c`
- `api/plugin_support.h`
- `api/plugin_support.c`
- `api/internal.c`