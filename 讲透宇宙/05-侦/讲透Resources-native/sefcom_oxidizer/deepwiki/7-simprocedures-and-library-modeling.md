<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 7 SimProcedures and Library Modeling · fetched 2026-11-16 -->

# SimProcedures and Library Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ail_callable.py](angr/ail_callable.py)
- [angr/analyses/cfg/__init__.py](angr/analyses/cfg/__init__.py)
- [angr/analyses/decompiler/expression_narrower.py](angr/analyses/decompiler/expression_narrower.py)
- [angr/engines/ail/__init__.py](angr/engines/ail/__init__.py)
- [angr/engines/ail/callstack.py](angr/engines/ail/callstack.py)
- [angr/engines/ail/engine_light.py](angr/engines/ail/engine_light.py)
- [angr/engines/ail/engine_successors.py](angr/engines/ail/engine_successors.py)
- [angr/engines/ail/setup.py](angr/engines/ail/setup.py)
- [angr/misc/autoimport.py](angr/misc/autoimport.py)
- [angr/procedures/definitions/__init__.py](angr/procedures/definitions/__init__.py)
- [angr/procedures/libc/atoi.py](angr/procedures/libc/atoi.py)
- [angr/procedures/libc/fflush.py](angr/procedures/libc/fflush.py)
- [angr/procedures/libc/fgetc.py](angr/procedures/libc/fgetc.py)
- [angr/procedures/libc/fscanf.py](angr/procedures/libc/fscanf.py)
- [angr/procedures/libc/getchar.py](angr/procedures/libc/getchar.py)
- [angr/procedures/libc/memcmp.py](angr/procedures/libc/memcmp.py)
- [angr/procedures/libc/memcpy.py](angr/procedures/libc/memcpy.py)
- [angr/procedures/libc/memset.py](angr/procedures/libc/memset.py)
- [angr/procedures/libc/puts.py](angr/procedures/libc/puts.py)
- [angr/procedures/libc/scanf.py](angr/procedures/libc/scanf.py)
- [angr/procedures/libc/sscanf.py](angr/procedures/libc/sscanf.py)
- [angr/procedures/libc/system.py](angr/procedures/libc/system.py)
- [angr/procedures/procedure_dict.py](angr/procedures/procedure_dict.py)
- [angr/procedures/stubs/format_parser.py](angr/procedures/stubs/format_parser.py)
- [angr/sim_procedure.py](angr/sim_procedure.py)
- [tests/sim/test_ail_exec.py](tests/sim/test_ail_exec.py)

</details>



In binary analysis, executing every library function (like `malloc`, `printf`, or `strlen`) symbolically is often computationally expensive or impossible if the library code is missing. angr addresses this using **SimProcedures**: Python-based models that simulate the effects of a function on the `SimState` without executing the actual machine code of the function.

### Overview of Library Modeling

SimProcedures provide a high-level summary of a function's behavior. When the simulation engine encounters a call to a hooked address, it executes the Python `run()` method of the associated `SimProcedure` class instead of lifting and executing the binary's basic blocks.

| Component | Role | Code Entity |
| --- | --- | --- |
| **Base Class** | The interface for defining new models. | `SimProcedure` [angr/sim_procedure.py:36-116]() |
| **Registry** | Global mapping of library names to procedure classes. | `SIM_PROCEDURES` [angr/procedures/procedure_dict.py:13-13]() |
| **Library Definition** | Metadata about a library (types, calling conventions). | `SimLibrary` [angr/procedures/definitions/__init__.py:131-142]() |
| **Execution Engine** | Engine capable of executing procedures on AIL. | `SimEngineAILSimState` [angr/engines/ail/engine_light.py:34-37]() |

### Core Abstractions

The following diagram illustrates how natural language function definitions are translated into the angr code entities that model them.

**Library Modeling Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'libc strlen function'"]
        B["'POSIX read syscall'"]
    end

    subgraph "Code Entity Space"
        C["SimProcedure Class"]
        D["SimLibrary Definition"]
        E["SIM_PROCEDURES Registry"]
    end

    A -->|Implements| C
    C -->|Registered in| E
    D -->|Provides Prototypes for| C
    B -->|Defined in| D
    
    style C fill:none,stroke-width:2px
    style D fill:none,stroke-width:2px
    style E fill:none,stroke-width:2px
```
Sources: [angr/sim_procedure.py:36-116](), [angr/procedures/definitions/__init__.py:131-154](), [angr/procedures/procedure_dict.py:11-34]()

---

### SimProcedure Base and Procedure Registry

The `SimProcedure` class is the foundation for all models. It provides access to the current `SimState` via `self.state`, allowing the model to read arguments, modify memory, and set return values. 

- **Argument Extraction**: SimProcedures automatically extract arguments based on the function's prototype or the `num_args` attribute [angr/sim_procedure.py:96-97]().
- **Auto-import**: angr uses an `autoimport` mechanism to scan the `angr.procedures` directory and populate the `SIM_PROCEDURES` dictionary [angr/procedures/procedure_dict.py:17-28]().
- **AIL Execution**: While traditionally used in symbolic execution, the `SimEngineAILSimState` allows SimProcedures to be executed within the AIL (Ad-hoc Intermediate Language) framework used by the decompiler [angr/engines/ail/engine_light.py:34-46]().

For details, see [SimProcedure Base and Procedure Registry](#7.1).

### Platform Procedure Libraries

angr includes an extensive library of pre-written SimProcedures for common platforms:
- **libc/glibc**: Models for standard C functions like `memcpy` [angr/procedures/libc/memcpy.py:13-16](), `memset` [angr/procedures/libc/memset.py:11-11](), and `scanf` family [angr/procedures/libc/fscanf.py:7-7]().
- **Format String Parser**: A specialized stub used by `printf` and `scanf` to parse format specifiers and apply constraints to the state [angr/procedures/stubs/format_parser.py:21-25]().
- **Syscalls**: Linux, Windows (Win32, ntdll), and CGC syscalls are modeled to handle OS-level interactions like file I/O and process management.

**Code Entity Relationship: Library Components**
```mermaid
graph LR
    subgraph "angr.procedures"
        F["SimLibrary (libc)"]
        G["SimProcedure (strlen)"]
        H["FormatString Parser"]
    end

    F -->|Contains| G
    G -->|Uses| H
    
    subgraph "angr.sim_type"
        I["SimTypeFunction"]
    end
    
    F -->|References| I
```
Sources: [angr/procedures/definitions/__init__.py:144-154](), [angr/procedures/stubs/format_parser.py:21-25](), [angr/procedures/libc/memcpy.py:13-16]()

For details, see [Platform Procedure Libraries](#7.2).

### Java/JVM Procedure Support

Modeling Java environments requires a different approach due to the Java Native Interface (JNI) and the Soot IR. 
- **Soot Engine**: The `CFGFastSoot` analysis and the Soot engine handle the execution of JVM bytecode [angr/analyses/cfg/__init__.py:8-8]().
- **JNI Stubs**: SimProcedures are used to model the boundary between Java and native code, including field access, method calls, and array operations.

For details, see [Java/JVM Procedure Support (Soot Engine)](#7.3).

---
Sources:
- [angr/sim_procedure.py:36-116]()
- [angr/procedures/definitions/__init__.py:131-154]()
- [angr/procedures/procedure_dict.py:11-34]()
- [angr/engines/ail/engine_light.py:34-46]()
- [angr/procedures/stubs/format_parser.py:21-25]()
- [angr/analyses/cfg/__init__.py:1-22]()

---

