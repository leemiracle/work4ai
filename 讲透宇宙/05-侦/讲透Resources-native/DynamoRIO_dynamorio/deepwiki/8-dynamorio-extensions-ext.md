<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 8 DynamoRIO Extensions (Ext) · fetched 2026-11-16 -->

# DynamoRIO Extensions (Ext)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/docs/images/drbbdup_image.svg](api/docs/images/drbbdup_image.svg)
- [api/samples/hot_bbcount.c](api/samples/hot_bbcount.c)
- [api/samples/signal.c](api/samples/signal.c)
- [api/samples/syscall.c](api/samples/syscall.c)
- [api/samples/wrap.c](api/samples/wrap.c)
- [clients/drcachesim/tests/burst_reattach.cpp](clients/drcachesim/tests/burst_reattach.cpp)
- [clients/drcachesim/tests/offline-burst_reattach.templatex](clients/drcachesim/tests/offline-burst_reattach.templatex)
- [ext/drbbdup/CMakeLists.txt](ext/drbbdup/CMakeLists.txt)
- [ext/drbbdup/drbbdup.c](ext/drbbdup/drbbdup.c)
- [ext/drbbdup/drbbdup.dox](ext/drbbdup/drbbdup.dox)
- [ext/drbbdup/drbbdup.h](ext/drbbdup/drbbdup.h)
- [ext/drcontainers/drcontainers.dox](ext/drcontainers/drcontainers.dox)
- [ext/drcontainers/drtable.c](ext/drcontainers/drtable.c)
- [ext/drcontainers/drtable.h](ext/drcontainers/drtable.h)
- [ext/drcontainers/drvector.c](ext/drcontainers/drvector.c)
- [ext/drcontainers/drvector.h](ext/drcontainers/drvector.h)
- [ext/drcontainers/hashtable.c](ext/drcontainers/hashtable.c)
- [ext/drcontainers/hashtable.h](ext/drcontainers/hashtable.h)
- [ext/drext.h](ext/drext.h)
- [ext/drmgr/drmgr.c](ext/drmgr/drmgr.c)
- [ext/drmgr/drmgr.dox](ext/drmgr/drmgr.dox)
- [ext/drmgr/drmgr.h](ext/drmgr/drmgr.h)
- [ext/droption/droption.dox](ext/droption/droption.dox)
- [ext/droption/droption.h](ext/droption/droption.h)
- [ext/drreg/drreg.c](ext/drreg/drreg.c)
- [ext/drreg/drreg.dox](ext/drreg/drreg.dox)
- [ext/drreg/drreg.h](ext/drreg/drreg.h)
- [ext/drutil/drutil.c](ext/drutil/drutil.c)
- [ext/drutil/drutil.h](ext/drutil/drutil.h)
- [ext/drwrap/drwrap.c](ext/drwrap/drwrap.c)
- [ext/drwrap/drwrap.dox](ext/drwrap/drwrap.dox)
- [ext/drwrap/drwrap.h](ext/drwrap/drwrap.h)
- [ext/drwrap/drwrap_asm_arm.asm](ext/drwrap/drwrap_asm_arm.asm)
- [ext/drwrap/drwrap_asm_x86.asm](ext/drwrap/drwrap_asm_x86.asm)
- [ext/drx/drx.c](ext/drx/drx.c)
- [ext/drx/drx.h](ext/drx/drx.h)
- [ext/drx/drx_time_scale.c](ext/drx/drx_time_scale.c)
- [suite/tests/client-interface/drbbdup-analysis-test.dll.c](suite/tests/client-interface/drbbdup-analysis-test.dll.c)
- [suite/tests/client-interface/drbbdup-no-encode-test.dll.c](suite/tests/client-interface/drbbdup-no-encode-test.dll.c)
- [suite/tests/client-interface/drbbdup-no-encode-test.expect](suite/tests/client-interface/drbbdup-no-encode-test.expect)
- [suite/tests/client-interface/drbbdup-nonzero-test.dll.c](suite/tests/client-interface/drbbdup-nonzero-test.dll.c)
- [suite/tests/client-interface/drbbdup-nonzero-test.expect](suite/tests/client-interface/drbbdup-nonzero-test.expect)
- [suite/tests/client-interface/drbbdup-test.dll.c](suite/tests/client-interface/drbbdup-test.dll.c)
- [suite/tests/client-interface/drbbdup-test.expect](suite/tests/client-interface/drbbdup-test.expect)
- [suite/tests/client-interface/drcontainers-test.dll.c](suite/tests/client-interface/drcontainers-test.dll.c)
- [suite/tests/client-interface/drmgr-test.c](suite/tests/client-interface/drmgr-test.c)
- [suite/tests/client-interface/drmgr-test.dll.c](suite/tests/client-interface/drmgr-test.dll.c)
- [suite/tests/client-interface/drmgr-test.templatex](suite/tests/client-interface/drmgr-test.templatex)
- [suite/tests/client-interface/drreg-cross.dll.c](suite/tests/client-interface/drreg-cross.dll.c)
- [suite/tests/client-interface/drreg-cross.expect](suite/tests/client-interface/drreg-cross.expect)
- [suite/tests/client-interface/drreg-test-shared.h](suite/tests/client-interface/drreg-test-shared.h)
- [suite/tests/client-interface/drreg-test.c](suite/tests/client-interface/drreg-test.c)
- [suite/tests/client-interface/drreg-test.dll.c](suite/tests/client-interface/drreg-test.dll.c)
- [suite/tests/client-interface/drutil-test.dll.c](suite/tests/client-interface/drutil-test.dll.c)
- [suite/tests/client-interface/drwrap-test.appdll.c](suite/tests/client-interface/drwrap-test.appdll.c)
- [suite/tests/client-interface/drwrap-test.dll.c](suite/tests/client-interface/drwrap-test.dll.c)
- [suite/tests/client-interface/drwrap-test.template](suite/tests/client-interface/drwrap-test.template)
- [suite/tests/client-interface/drx-test.dll.c](suite/tests/client-interface/drx-test.dll.c)
- [suite/tests/client-interface/drx-test.templatex](suite/tests/client-interface/drx-test.templatex)
- [suite/tests/client-interface/drx_sleep_scale-test.cpp](suite/tests/client-interface/drx_sleep_scale-test.cpp)
- [suite/tests/client-interface/drx_sleep_scale-test.templatex](suite/tests/client-interface/drx_sleep_scale-test.templatex)
- [suite/tests/client-interface/drx_time_scale-test.c](suite/tests/client-interface/drx_time_scale-test.c)
- [suite/tests/client-interface/drx_time_scale-test.templatex](suite/tests/client-interface/drx_time_scale-test.templatex)
- [suite/tests/client-interface/drx_timeout_scale-test.cpp](suite/tests/client-interface/drx_timeout_scale-test.cpp)
- [suite/tests/client-interface/drx_timeout_scale-test.templatex](suite/tests/client-interface/drx_timeout_scale-test.templatex)
- [suite/tests/client-interface/drxmgr-test.dll.c](suite/tests/client-interface/drxmgr-test.dll.c)
- [suite/tests/client-interface/option_parse.dll.cpp](suite/tests/client-interface/option_parse.dll.cpp)
- [suite/tests/client-interface/option_parse.expect](suite/tests/client-interface/option_parse.expect)

</details>



The DynamoRIO Extension library ecosystem, located in the `ext/` directory, provides high-level APIs that simplify common instrumentation tasks. These extensions build upon the core DynamoRIO API to provide structured management of instrumentation passes, register allocation, function wrapping, and various utility data structures.

## Core Extension APIs: drmgr, drreg, and drutil

The core extensions form the foundation for most modern DynamoRIO clients by coordinating multiple instrumentation components and managing hardware resources.

*   **drmgr (Multi-Instrumentation Manager):** Acts as a mediator for combining multiple instrumentation passes. It replaces the standard basic block event with a multi-stage event model (app2app, analysis, insertion, etc.) and provides priority-based ordering [ext/drmgr/drmgr.c:33-35](). It also manages thread-local storage (TLS) fields to prevent conflicts between different extensions [ext/drmgr/drmgr.h:63-67]().
*   **drreg (Register Management):** A mediator for selecting, preserving, and using registers among multiple instrumentation components [ext/drreg/drreg.c:33-36](). It automates the spilling and restoring of General Purpose Registers (GPRs) and arithmetic flags (`aflags`) [ext/drreg/drreg.c:88-110]().
*   **drutil (Instrumentation Utilities):** Provides routines for complex tasks like obtaining the memory address accessed by an instruction across different architectures (x86, ARM, RISC-V) [ext/drutil/drutil.c:182-197]().

For details, see [Core Extension APIs: drmgr, drreg, drutil](#8.1).

### Extension Interaction Model
This diagram illustrates how a client interacts with the core extensions to instrument an application.

```mermaid
graph TD
    Client["Client Tool"] -->|Register Events| DRMGR["drmgr (Multi-Stage BB Event)"]
    DRMGR -->|App2App Phase| X["App-to-App Transform"]
    DRMGR -->|Analysis Phase| A["Analysis (Read-only)"]
    DRMGR -->|Insertion Phase| I["Instrumentation Insertion"]
    I -->|Reserve Reg| DRREG["drreg (Reg Allocator)"]
    I -->|Get Mem Addr| DRUTIL["drutil (Address Calc)"]
    DRREG -->|Spill/Restore| CC["Code Cache"]
```
**Sources:** [ext/drmgr/drmgr.h:121-152](), [ext/drreg/drreg.c:33-36](), [ext/drutil/drutil.c:182-187]().

---

## Function Wrapping and Symbol Access

Extensions in this category allow clients to intercept application execution at the function level and correlate binary addresses with source-level information.

*   **drwrap (Function Wrapping):** Provides the ability to wrap or replace application functions [ext/drwrap/drwrap.c:24-25](). It supports "pre" and "post" callbacks for function entry and exit, allowing clients to inspect or modify arguments and return values [ext/drwrap/drwrap.c:163-179]().
*   **drsyms (Symbol Access):** (Covered in child pages) Provides a cross-platform API for looking up symbols in ELF, DWARF, and PDB formats.
*   **drcovlib (Code Coverage):** Provides a library for collecting and managed code coverage data (drcov format).

For details, see [Function Wrapping, Symbol Access, and Coverage](#8.2).

---

## Utility Extensions: drx, drbbdup, and drcontainers

These extensions provide common programming utilities and advanced code manipulation patterns.

*   **drx (Extension Utilities):** A collection of miscellaneous routines, including atomic counter updates [ext/drx/drx.h:175-178](), "soft kills" for monitoring process termination [ext/drx/drx.h:184-187](), and instruction note range reservation [ext/drx/drx.c:155-156]().
*   **drbbdup (BB Duplication):** Duplicates basic blocks to allow different instrumentation to be executed based on runtime conditions (e.g., different "cases" for a single block) [ext/drbbdup/drbbdup.c:58-61]().
*   **droption (Option Parsing):** A C++ library for parsing command-line options for both the client and the tool frontend [ext/droption/droption.h:70-79]().
*   **drcontainers (Data Structures):** Provides thread-safe and DynamoRIO-compatible implementations of common data structures like hashtables (`hashtable_t`) [ext/drcontainers/hashtable.h:50-55]() and vectors (`drvector_t`) [ext/drcontainers/drvector.h:48-52]().

For details, see [Utility Extensions: drx, drbbdup, droption, drcontainers](#8.3).

---

## Advanced Extensions

These extensions provide specialized functionality for system-level introspection and hardware-assisted tracing.

*   **drsyscall:** (Covered in child pages) Provides system call parameter introspection and modification.
*   **drcallstack:** (Covered in child pages) Walks the application callstack.
*   **drpttracer:** (Covered in child pages) Interfaces with Intel PT (Processor Trace) for high-performance hardware tracing.
*   **drx_time_scale:** Scales time-related system calls (e.g., `nanosleep`, `epoll_wait`) to facilitate deterministic replay or analysis of time-sensitive applications [ext/drx/drx_time_scale.c:33-35]().

For details, see [Advanced Extensions: drsyscall, drcallstack, drstatecmp, drpttracer](#8.4).

### Extension Entity Mapping
This diagram maps high-level Extension concepts to their primary C structures and initialization functions.

```mermaid
graph LR
    subgraph "Logic Space"
        BB_Manager["Multi-Instrumentation"]
        Reg_Alloc["Register Spilling"]
        Func_Wrap["Function Interception"]
        Options["Command Line Parsing"]
    end

    subgraph "Code Entity Space"
        BB_Manager --- drmgr_init["drmgr_init()"]
        BB_Manager --- cb_entry_t["cb_entry_t"]
        Reg_Alloc --- drreg_init["drreg_init()"]
        Reg_Alloc --- per_thread_t["per_thread_t (drreg)"]
        Func_Wrap --- drwrap_init["drwrap_init()"]
        Func_Wrap --- wrap_entry_t["wrap_entry_t"]
        Options --- droption_t["droption_t<T>"]
    end
```
**Sources:** [ext/drmgr/drmgr.c:108-131](), [ext/drreg/drreg.c:117-129](), [ext/drwrap/drwrap.c:163-179](), [ext/droption/droption.h:143-160]().

**Sources:**
- [ext/drreg/drreg.c:33-129]()
- [ext/drwrap/drwrap.c:24-179]()
- [ext/drmgr/drmgr.c:33-131]()
- [ext/drmgr/drmgr.h:33-152]()
- [ext/drx/drx.c:33-156]()
- [ext/drx/drx.h:175-187]()
- [ext/drutil/drutil.c:182-197]()
- [ext/droption/droption.h:70-160]()
- [ext/drbbdup/drbbdup.c:58-61]()
- [ext/drcontainers/hashtable.h:50-55]()
- [ext/drcontainers/drvector.h:48-52]()
- [ext/drx/drx_time_scale.c:33-35]()

---

