<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/common/memref.h](clients/drcachesim/common/memref.h)
- [clients/drcachesim/common/memtrace_stream.h](clients/drcachesim/common/memtrace_stream.h)
- [clients/drcachesim/common/trace_entry.h](clients/drcachesim/common/trace_entry.h)
- [clients/drcachesim/scheduler/scheduler.cpp](clients/drcachesim/scheduler/scheduler.cpp)
- [clients/drcachesim/scheduler/scheduler.h](clients/drcachesim/scheduler/scheduler.h)
- [clients/drcachesim/scheduler/scheduler_dynamic.cpp](clients/drcachesim/scheduler/scheduler_dynamic.cpp)
- [clients/drcachesim/scheduler/scheduler_fixed.cpp](clients/drcachesim/scheduler/scheduler_fixed.cpp)
- [clients/drcachesim/scheduler/scheduler_impl.cpp](clients/drcachesim/scheduler/scheduler_impl.cpp)
- [clients/drcachesim/scheduler/scheduler_impl.h](clients/drcachesim/scheduler/scheduler_impl.h)
- [clients/drcachesim/scheduler/scheduler_replay.cpp](clients/drcachesim/scheduler/scheduler_replay.cpp)
- [clients/drcachesim/tests/invariant_checker_test.cpp](clients/drcachesim/tests/invariant_checker_test.cpp)
- [clients/drcachesim/tests/memref_gen.h](clients/drcachesim/tests/memref_gen.h)
- [clients/drcachesim/tests/raw2trace_unit_tests.cpp](clients/drcachesim/tests/raw2trace_unit_tests.cpp)
- [clients/drcachesim/tests/scheduler_launcher.cpp](clients/drcachesim/tests/scheduler_launcher.cpp)
- [clients/drcachesim/tests/scheduler_unit_tests.cpp](clients/drcachesim/tests/scheduler_unit_tests.cpp)
- [clients/drcachesim/tools/invariant_checker.cpp](clients/drcachesim/tools/invariant_checker.cpp)
- [clients/drcachesim/tools/invariant_checker.h](clients/drcachesim/tools/invariant_checker.h)
- [clients/drcachesim/tracer/instru.cpp](clients/drcachesim/tracer/instru.cpp)
- [clients/drcachesim/tracer/instru.h](clients/drcachesim/tracer/instru.h)
- [clients/drcachesim/tracer/instru_offline.cpp](clients/drcachesim/tracer/instru_offline.cpp)
- [clients/drcachesim/tracer/instru_online.cpp](clients/drcachesim/tracer/instru_online.cpp)
- [clients/drcachesim/tracer/raw2trace.cpp](clients/drcachesim/tracer/raw2trace.cpp)
- [clients/drcachesim/tracer/raw2trace.h](clients/drcachesim/tracer/raw2trace.h)
- [clients/drcachesim/tracer/tracer.cpp](clients/drcachesim/tracer/tracer.cpp)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/fcache.c](core/fcache.c)
- [core/globals.h](core/globals.h)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/ir/aarch64/codec.c](core/ir/aarch64/codec.c)
- [core/ir/aarch64/codec.h](core/ir/aarch64/codec.h)
- [core/ir/aarch64/codec_sve.txt](core/ir/aarch64/codec_sve.txt)
- [core/ir/aarch64/codec_sve2.txt](core/ir/aarch64/codec_sve2.txt)
- [core/ir/aarch64/codec_v80.txt](core/ir/aarch64/codec_v80.txt)
- [core/ir/aarch64/codec_v82.txt](core/ir/aarch64/codec_v82.txt)
- [core/ir/aarch64/instr_create_api.h](core/ir/aarch64/instr_create_api.h)
- [core/ir/aarch64/opnd_defs.txt](core/ir/aarch64/opnd_defs.txt)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/translate.c](core/translate.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [make/configure.cmake.h](make/configure.cmake.h)
- [suite/tests/api/dis-a64-sve.txt](suite/tests/api/dis-a64-sve.txt)
- [suite/tests/api/dis-a64-sve2.txt](suite/tests/api/dis-a64-sve2.txt)
- [suite/tests/api/dis-a64.txt](suite/tests/api/dis-a64.txt)
- [suite/tests/api/ir_aarch64.h](suite/tests/api/ir_aarch64.h)
- [suite/tests/api/ir_aarch64_sve.c](suite/tests/api/ir_aarch64_sve.c)
- [suite/tests/api/ir_aarch64_sve2.c](suite/tests/api/ir_aarch64_sve2.c)
- [suite/tests/api/ir_aarch64_v80.c](suite/tests/api/ir_aarch64_v80.c)
- [suite/tests/api/ir_aarch64_v82.c](suite/tests/api/ir_aarch64_v82.c)

</details>



This page provides definitions and technical details for codebase-specific terms, jargon, and domain concepts used within DynamoRIO.

## Core Runtime Terms

### Basic Block (BB)
A sequence of instructions ending in a single control transfer instruction. In DynamoRIO, basic blocks are the fundamental unit of instrumentation and caching.
*   **Implementation**: Represented during instrumentation as an `instrlist_t`.
*   **Data Flow**: The core decodes app code into a `instrlist_t`, passes it to the client's BB event, and then encodes it into the code cache.
*   **Code Pointers**: [core/lib/instrument.c:151-163](), [core/dispatch.c:120-150]().

### Code Cache
A memory region where DynamoRIO stores "mangled" and instrumented versions of the original application code. Execution spent in the code cache is what allows DR to maintain control while achieving high performance.
*   **Implementation**: Managed via `fcache_t` structures and fragmented into `fragment_t` units.
*   **Code Pointers**: [core/win32/os.c:44-44](), [core/dynamo.c:46-46]().

### dcontext_t
The "DynamoRIO Context" structure. It is the primary thread-local structure containing all state for a single managed thread, including its register spill slots, thread-local heap, and dispatch state.
*   **Implementation**: Defined in `globals.h`. It is passed to almost every internal function as `dcontext`.
*   **Code Pointers**: [core/dynamo.c:152-162](), [core/win32/os.c:150-150]().

### Dispatch
The central loop that manages the transition between the DynamoRIO runtime and the code cache.
*   **Key Function**: `d_r_dispatch()` handles context switching, looking up fragments in the hashtable, and entering the cache.
*   **Code Pointers**: [core/dispatch.c:10-100](), [core/win32/os.c:53-53]().

### Fragment
A single unit of code in the code cache, typically corresponding to a basic block or a trace.
*   **Implementation**: Defined by the `fragment_t` structure.
*   **Code Pointers**: [core/win32/os.c:43-43](), [core/dynamo.c:45-45]().

## Instrumentation & IR Terms

### Clean Call
A mechanism to call a C/C++ function from the code cache while transparently saving and restoring all machine state (registers, flags, etc.).
*   **Implementation**: Managed via `dr_insert_clean_call`. Internally uses mangling to prepare the stack and registers.
*   **Code Pointers**: [core/lib/instrument.c:155-165](), [core/arch/mangle_shared.c:50-100]().

### IR (Instruction Representation)
The architecture-independent representation of instructions used by clients to inspect and modify code.
*   **Key Entities**: `instr_t` (a single instruction) and `opnd_t` (an operand).
*   **Code Pointers**: [core/lib/instrument.c:46-48](), [core/ir/aarch64/codec.c:48-50]().

### Mangling
The process of modifying application instructions to maintain architectural transparency and control flow. For example, changing a `ret` instruction into a jump back to the DR `dispatch` loop.
*   **Code Pointers**: [core/arch/mangle_shared.c:10-50](), [core/arch/aarchxx/mangle.c:1-100]().

## DrMemtrace & Simulation Terms

### Analysis Tool
A component in the `drcachesim` framework that processes memory traces (e.g., cache simulators, TLB simulators).
*   **Implementation**: Inherits from `analysis_tool_t`.
*   **Code Pointers**: [clients/drcachesim/tools/invariant_checker.cpp:49-53](), [clients/drcachesim/tools/invariant_checker.h:1-50]().

### Raw2Trace
The post-processing phase that converts "raw" offline trace files (containing control flow changes and memory addresses) into a final "cooked" trace containing every instruction executed.
*   **Key Class**: `raw2trace_t`.
*   **Code Pointers**: [clients/drcachesim/tracer/raw2trace.cpp:162-170](), [clients/drcachesim/tracer/raw2trace.h:1-100]().

### Scheduler
The component responsible for mapping recorded software threads onto simulated CPUs/cores during trace analysis.
*   **Key Class**: `scheduler_tmpl_t`.
*   **Code Pointers**: [clients/drcachesim/scheduler/scheduler.h:89-105](), [clients/drcachesim/scheduler/scheduler.cpp:1-100]().

## Architectural Components Diagram

This diagram bridges the natural language concepts of the "Code Cache" and "Instrumentation" to the specific code entities that implement them.

### Code Execution Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        AppCode["Original App Code"]
        BB["Basic Block"]
        InstrIR["Instruction IR"]
        MangledCode["Mangled/Instrumented Code"]
        Cache["Code Cache"]
    end

    subgraph "Code Entity Space"
        decode["decode() in decode.c"]
        instrlist["instrlist_t in instrlist.h"]
        event_bb["dr_register_bb_event() in instrument.c"]
        mangle["mangle_subroutine() in mangle.c"]
        encode["encode() in encode.c"]
        fcache["fcache_t in fcache.c"]
    end

    AppCode --> decode
    decode --> instrlist
    instrlist --> event_bb
    event_bb --> mangle
    mangle --> encode
    encode --> fcache
    fcache --> Cache
    Cache --> MangledCode
```
**Sources:** [core/lib/instrument.c:1-100](), [core/dispatch.c:1-50](), [core/arch/arch.c:1-100]()

## Memory Tracing (DrMemtrace) System Diagram

This diagram maps the logical trace processing pipeline to the C++ classes and files in the `drcachesim` extension.

### Trace Processing Pipeline
```mermaid
graph LR
    subgraph "Trace Generation"
        Tracer["Tracer Client"] -- "raw data" --> RawFile["raw_file_t"]
    end

    subgraph "Post-Processing"
        RawFile --> raw2trace["raw2trace_t in raw2trace.cpp"]
        raw2trace --> CookedTrace["trace_entry_t in trace_entry.h"]
    end

    subgraph "Analysis"
        CookedTrace --> sched["scheduler_tmpl_t in scheduler.h"]
        sched --> Tool["analysis_tool_t in analysis_tool.h"]
    end

    subgraph "Code Pointers"
        tracer_cpp["tracer.cpp"]
        raw2trace_cpp["raw2trace.cpp"]
        scheduler_h["scheduler.h"]
        analyzer_cpp["analyzer.cpp"]
    end

    Tracer -.-> tracer_cpp
    raw2trace -.-> raw2trace_cpp
    sched -.-> scheduler_h
```
**Sources:** [clients/drcachesim/tracer/tracer.cpp:34-74](), [clients/drcachesim/tracer/raw2trace.cpp:41-49](), [clients/drcachesim/scheduler/scheduler.h:89-145](), [clients/drcachesim/tools/invariant_checker.cpp:49-55]()

## Glossary Table

| Term | Definition | Key File/Structure |
| :--- | :--- | :--- |
| **ASLR** | Address Space Layout Randomization handling. | `core/win32/aslr.c` |
| **Clean Call** | Calling C functions from instrumented code. | `dr_insert_clean_call` |
| **dcontext** | Thread-local state container. | `dcontext_t` in `globals.h` |
| **DRBBDUP** | Extension for duplicating basic blocks. | `drbbdup.h` |
| **DRMGR** | Extension for managing multi-client events. | `drmgr.h` |
| **Fcache** | The memory management for the code cache. | `fcache_t` |
| **L0 Filter** | Level 0 filter for memory traces. | `BBDUP_MODE_L0_FILTER` |
| **Options** | Runtime configuration flags. | `core/optionsx.h` |
| **Redzone** | Sentinel area at the end of a trace buffer. | [clients/drcachesim/tracer/tracer.cpp:128-132]() |
| **TLS** | Thread Local Storage. | `tls_seg`, `tls_offs` |

**Sources:** [core/optionsx.h:1-100](), [core/win32/os.c:60-64](), [clients/drcachesim/tracer/tracer.cpp:125-135](), [core/lib/instrument.c:1-50]()