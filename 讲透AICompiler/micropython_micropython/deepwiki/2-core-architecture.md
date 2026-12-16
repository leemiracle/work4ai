<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/sys.rst](docs/library/sys.rst)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modsys.c](py/modsys.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objexcept.c](py/objexcept.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objstr.c](py/objstr.c)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)

</details>



This document provides a high-level overview of MicroPython's internal architecture, covering its object model, runtime environment, memory management, stream protocols, and module import machinery. As a parent overview, this page summarizes core subsystems; for comprehensive technical details, see the child pages:
- [Object Model and Runtime](#2.1) — Detailed explanation of MicroPython's object system, type system, and runtime execution environment
- [Memory Management](#2.2) — Garbage collection, heap management, and memory allocation strategies
- [Streams, Imports and Built-in Modules](#2.3) — Stream protocol, module import machinery, QSTRs at runtime, and core built-in modules

---

## 2.1. Object Model and Runtime

MicroPython represents all Python entities uniformly via the opaque type `mp_obj_t` (`[py/obj.h:38-46]()`). To achieve high memory efficiency on resource-constrained devices, small integers, interned strings (`qstr`), and immediate values (such as `None`, `True`, `False`) are directly tagged and encoded within the pointer word itself (`[py/obj.h:84-144]()`). Concrete heap-allocated objects all begin with an `mp_obj_base_t` header containing a pointer to their respective `mp_obj_type_t` descriptor (`[py/obj.h:48-57]()`).

The runtime coordinates state through thread-local and virtual machine state structures (`[py/mpstate.h:124-175]()`), handling name resolution (`mp_load_name`, `mp_store_name`), arithmetic operations (`mp_binary_op`, `mp_unary_op`), and function dispatches (`[py/runtime.h:102-165]()`).

```mermaid
graph TD
    subgraph "Natural Space to Code Entity Space"
        OpaqueObj["mp_obj_t\n(py/obj.h)"] --> Tagged["Small Int / Qstr / Immediate\n(py/obj.h)"]
        OpaqueObj --> HeapObject["mp_obj_base_t\n(py/obj.h)"]
        HeapObject --> TypeDesc["mp_obj_type_t\n(py/objtype.h)"]
        TypeDesc --> Lookup["mp_obj_class_lookup()\n(py/objtype.c)"]
        
        RuntimeEnv["Runtime Environment\n(py/runtime.c)"] --> Init["mp_init()\n(py/runtime.c)"]
        RuntimeEnv --> StateCtx["mp_state_ctx\n(py/mpstate.h)"]
    end
```
Sources: [py/obj.h:38-57](), [py/objtype.c:137-149](), [py/runtime.c:71-123]()

For detailed information on type slots, method resolution orders, and execution loops, see [Object Model and Runtime](#2.1).

---

## 2.2. Memory Management

Memory management in MicroPython is tailored for embedded devices through a custom mark-sweep garbage collector operating over a managed heap pool (`[py/gc.c:26-137]()`). The allocator relies on an Allocation Table (`gc_alloc_table_start`) that tracks block allocations (using 2 bits per block) to distinguish between free blocks, head blocks, tail blocks, and marked blocks (`[py/mpstate.h:103-121]()`).

```mermaid
graph TD
    subgraph "Memory Subsystem Entities"
        MemState["mp_state_mem_t\n(py/mpstate.h)"] --> Area["mp_state_mem_area_t\n(py/mpstate.h)"]
        Area --> ATB["gc_alloc_table_start\n(py/gc.c)"]
        Area --> Pool["gc_pool_start\n(py/gc.c)"]
        
        Collector["gc_collect()\n(py/gc.c)"] --> Mark["gc_collect_start()\n(py/gc.c)"]
        Collector --> Sweep["gc_sweep_free_blocks()\n(py/gc.c)"]
        
        Allocator["m_malloc()\n(py/misc.h)"] --> Trigger["gc_auto_collect_enabled\n(py/mpstate.h)"]
    end
```
Sources: [py/mpstate.h:103-166](), [py/gc.c:26-137]()

The garbage collection cycle runs a mark phase starting from root pointers in thread and VM states (`[py/mpstate.h:170-220]()`), followed by a sweep phase that reclaims unmarked blocks (`[py/gc.c:410-571]()`). 

For full details on heap configurations, finalizers, and collection thresholds, see [Memory Management](#2.2).

---

## 2.3. Streams, Imports and Built-in Modules

I/O operations in MicroPython use a standardized stream protocol defined by `mp_stream_p_t` function tables, allowing disparate modules (files, sockets, UARTs) to share unified read, write, and poll interfaces (`[py/stream.h:30-80]()`). 

String interning (QSTRs) provides compact identifier storage across the runtime, while the import machinery looks up modules through loaded module dictionaries and virtual filesystems (`[py/runtime.c:114-115]()`, `[py/runtime.c:139-143]()`). Core built-in modules (`sys`, `builtins`, `micropython`) expose runtime inspection tools and system parameters (`[py/modsys.c:47-196]()`).

```mermaid
graph TD
    subgraph "I/O and Import Entities"
        Stream["mp_stream_p_t\n(py/stream.h)"] --> Read["stream_read()\n(py/stream.h)"]
        Stream --> Write["stream_write()\n(py/stream.h)"]
        
        ImportSys["mp_loaded_modules_dict\n(py/runtime.c)"] --> SysMod["mp_module___main__\n(py/runtime.c)"]
        QStrSystem["qstr_init()\n(py/runtime.c)"] --> Intern["qstr_compute_hash()\n(py/objexcept.c)"]
    end
```
Sources: [py/stream.h:30-80](), [py/runtime.c:62-115]()

For deeper exploration of the stream protocol, import path resolution, and built-in module registration, see [Streams, Imports and Built-in Modules](#2.3).

---

