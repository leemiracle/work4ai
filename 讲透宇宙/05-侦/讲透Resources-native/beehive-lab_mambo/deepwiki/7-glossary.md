<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 7 Glossary · fetched 2026-11-16 -->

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