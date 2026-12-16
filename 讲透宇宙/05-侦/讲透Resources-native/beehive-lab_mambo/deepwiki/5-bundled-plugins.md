<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 5 Bundled Plugins · fetched 2026-11-16 -->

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

