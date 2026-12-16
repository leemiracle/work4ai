<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Functions and Call Graphs · fetched 2026-11-16 -->

# Functions and Call Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/soot_class_hierarchy.py](angr/analyses/soot_class_hierarchy.py)
- [angr/knowledge_plugins/functions/function.py](angr/knowledge_plugins/functions/function.py)
- [angr/knowledge_plugins/functions/function_manager.py](angr/knowledge_plugins/functions/function_manager.py)
- [angr/knowledge_plugins/functions/function_parser.py](angr/knowledge_plugins/functions/function_parser.py)
- [angr/knowledge_plugins/functions/soot_function.py](angr/knowledge_plugins/functions/soot_function.py)
- [angr/protos/__init__.py](angr/protos/__init__.py)
- [angr/protos/function.proto](angr/protos/function.proto)
- [angr/protos/primitives.proto](angr/protos/primitives.proto)
- [tests/analyses/cfg/test_cfgfast_soot.py](tests/analyses/cfg/test_cfgfast_soot.py)
- [tests/knowledge_plugins/functions/test_function.py](tests/knowledge_plugins/functions/test_function.py)
- [tests/knowledge_plugins/functions/test_function_manager.py](tests/knowledge_plugins/functions/test_function_manager.py)

</details>



This page documents how angr represents functions and call graphs using the `Function` class, `FunctionManager` repository, and underlying Rust-backed graph structures [angr/knowledge_plugins/functions/function.py:1-48](). For information about Control Flow Graph (CFG) recovery algorithms that discover these functions, see [CFGFast](4.1.1) and [CFGEmulated](4.1.2). For details on the underlying CFG data structures, see [CFG Data Model and Caching](4.1.5).

---

## Overview

In angr, a **`Function`** object represents a discovered or user-defined function in a binary, serving as a container for function-local control flow, call sites, and procedural metadata [angr/knowledge_plugins/functions/function.py:174-181](). The **`FunctionManager`** acts as a central repository within the `KnowledgeBase`, managing the lifecycle, dict-based lookup, caching, and disk spilling of these objects [angr/knowledge_plugins/functions/function_manager.py:52-115]().

Sources: [angr/knowledge_plugins/functions/function.py:174-181](), [angr/knowledge_plugins/functions/function_manager.py:52-115]()

---

## Function Objects

### The Function Class

The **`Function`** class represents a single function, identified by its entry address [angr/knowledge_plugins/functions/function.py:174-181](). It inherits from `Serializable` and encapsulates binary metadata, architecture-specific calling conventions, prototypes, and local control flow [angr/knowledge_plugins/functions/function.py:174-207]().

**Core Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `addr` | `int` | Entry address of the function |
| `name` | `str` | Function name (resolved from symbols or auto-generated) |
| `is_syscall` | `bool` | Whether the function is a system call |
| `is_simprocedure` | `bool` | Whether the function is hooked by a `SimProcedure` |
| `is_plt` | `bool` | Whether the function is a Procedure Linkage Table (PLT) stub |
| `returning` | `bool \| None` | Whether the function returns control to its caller |
| `calling_convention` | `SimCC \| None` | Recovered calling convention [angr/calling_conventions.py]() |
| `prototype` | `SimTypeFunction` | Recovered function signature [angr/sim_type.py]() |

Sources: [angr/knowledge_plugins/functions/function.py:174-207]()

### Function Transition Graph and Rust Integration

Each `Function` maintains a local control flow representation via `transition_graph`, which interfaces with the native Rust `FunctionGraph` implementation located in `angr.rustylib.function_graph` [angr/knowledge_plugins/functions/function.py:31-42](). Nodes in the transition graph are subclasses of `CodeNode` (such as `BlockNode`, `HookNode`, `SyscallNode`, or `FuncNode`) [angr/knowledge_plugins/functions/function.py:58-63]().

```mermaid
graph TD
    subgraph "Code Entity Space: Function and Graph"
        Func["Function [angr/knowledge_plugins/functions/function.py]"]
        FG["FunctionGraph [angr.rustylib.function_graph]"]
        TG["transition_graph (networkx.DiGraph)"]
        BN1["BlockNode [angr.codenode]"]
        BN2["BlockNode [angr.codenode]"]
        HN["HookNode [angr.codenode]"]

        Func -->|"wraps"| FG
        Func -->|"exposes"| TG
        TG --> BN1
        TG --> BN2
        TG --> HN
        BN1 -- "EdgeKind.TRANSITION" --> BN2
        BN2 -- "EdgeKind.CALL" --> HN
    end
```
*Diagram: Relationship between the Python `Function` class, the native `FunctionGraph`, and `CodeNode` instances.*

Sources: [angr/knowledge_plugins/functions/function.py:31-42](), [angr/knowledge_plugins/functions/function.py:58-63](), [angr/knowledge_plugins/functions/function.py:200-202]()

### Call Sites and Endpoints

Functions track exit points (`_endpoints`), return sites (`_ret_sites`), and call sites (`_call_sites`) to support inter-procedural reasoning [angr/knowledge_plugins/functions/soot_function.py:50-63](). The `_call_sites` mapping associates call instruction addresses with target addresses and return addresses [angr/protos/function.proto:8-12]().

Sources: [angr/knowledge_plugins/functions/soot_function.py:50-63](), [angr/protos/function.proto:8-12]()

---

## FunctionManager and Storage Architecture

The **`FunctionManager`** is a `KnowledgeBasePlugin` that indexes all discovered functions in a project [angr/knowledge_plugins/functions/function_manager.py:24](). It delegates storage and indexing to subclasses of `FunctionDictBase` [angr/knowledge_plugins/functions/function_manager.py:47-50]().

### Storage Backends: FunctionDict vs. SpillingFunctionDict

Depending on configuration (`USE_SPILLING_FUNCTION_DICT`), `FunctionManager` instantiates either a purely in-memory `FunctionDict` (backed by `SortedDict`) or a memory-efficient `SpillingFunctionDict` that combines an LRU cache with an LMDB-backed persistent database (`RuntimeDb`) [angr/knowledge_plugins/functions/function_manager.py:44-185]().

```mermaid
graph TB
    subgraph "Code Entity Space: FunctionManager Architecture"
        KB["KnowledgeBase [angr.knowledge_base]"]
        FM["FunctionManager [angr.knowledge_plugins.functions.function_manager]"]
        FDB["FunctionDictBase [angr.knowledge_plugins.functions.function_manager]"]
        FD["FunctionDict [angr.knowledge_plugins.functions.function_manager]"]
        SFD["SpillingFunctionDict [angr.knowledge_plugins.functions.function_manager]"]
        LRU["LRUCache [cachetools]"]
        LMDB["RuntimeDb / LMDB [angr.knowledge_plugins.rtdb]"]

        KB --> FM
        FM --> FDB
        FDB --> FD
        FDB --> SFD
        SFD --> LRU
        SFD --> LMDB
    end
```
*Diagram: `FunctionManager` hierarchy illustrating memory-only versus LMDB-backed spilling storage strategies.*

Sources: [angr/knowledge_plugins/functions/function_manager.py:24-185]()

---

## Serialization and Persistence

Persistence and deserialization of functions are handled by **`FunctionParser`** and **`CallingConventionSerializer`**, which convert `Function` instances to and from protocol buffer messages defined in `angr/protos/function.proto` [angr/knowledge_plugins/functions/function_parser.py:52-180]().

*   **`FunctionParser.serialize(function)`**: Packs effective addresses, flags (`is_plt`, `is_syscall`, `is_simprocedure`), prototypes, calling conventions, and graph blobs (`FunctionGraph.to_bytes()`) into a `function_pb2.Function` message [angr/knowledge_plugins/functions/function_parser.py:83-132]().
*   **`FunctionParser.parse_from_cmsg(...)`**: Reconstructs a `Function` instance from a compiled protobuf message, decoding cached JSON function info (`FunctionInfo`) and initializing prototype references [angr/knowledge_plugins/functions/function_parser.py:146-180]().

Sources: [angr/knowledge_plugins/functions/function_parser.py:52-180](), [angr/protos/function.proto:14-47]()

---

## Call Graph Representation

Global call relationships are maintained as a graph structure within the `FunctionManager` (`function_manager.callgraph`), connecting function entry addresses with directed edges [angr/knowledge_plugins/functions/test_function.py:38]().

### Querying Call Targets and Edges

`Function` instances provide accessor methods to inspect outgoing calls and return behavior:
*   `get_call_sites()`: Retrieves all instruction addresses within the function performing calls [angr/knowledge_plugins/functions/function_manager.py:57]()
*   `get_call_target(addr)`: Resolves the target function address for a given call site [angr/knowledge_plugins/functions/test_function.py:79]()
*   `get_call_return(addr)`: Returns the expected return site address for a call site [angr/knowledge_plugins/functions/test_function.py:80]()

Transition edges within a function's `transition_graph` are annotated with types such as `call`, `return`, `transition`, and `fake_return` (fall-through edges) [angr/knowledge_plugins/functions/test_function.py:95-104]()

Sources: [angr/knowledge_plugins/functions/test_function.py:38-104](), [angr/protos/primitives.proto:100-148]()

---

## Specialized Function Types

### SootFunction

For Java bytecode analysis via the Soot engine, angr utilizes **`SootFunction`**, which inherits from `Function` [angr/knowledge_plugins/functions/soot_function.py:18-21](). 
*   Uses `SootMethodDescriptor` as keys instead of integer memory addresses [angr/knowledge_plugins/functions/soot_function.py:35-36]()
*   Integrates with `SootClassHierarchy` to resolve method overrides, interface implementations, and visibility attributes [angr/analyses/soot_class_hierarchy.py:23-207]()

### SimProcedures and System Calls

*   **SimProcedures**: Binary analysis stubs implemented in Python. A hooked function has `is_simprocedure = True` [angr/knowledge_plugins/functions/soot_function.py:72-75]().
*   **Syscalls**: Represented as `SyscallNode` instances inside the function graph, with `is_syscall = True` [angr/knowledge_plugins/functions/soot_function.py:37]().

Sources: [angr/knowledge_plugins/functions/soot_function.py:18-75](), [angr/analyses/soot_class_hierarchy.py:23-207]()

---

