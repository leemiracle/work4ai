<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Functions, Decompiler and Xrefs Runtimes · fetched 2026-11-16 -->

# Functions, Decompiler and Xrefs Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java](ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java)

</details>



This page details the implementation and internal architecture of the core analysis runtimes within the Ghidra Java host extension: `FunctionsRuntime`, `DecompilerRuntime`, and `XrefsRuntime`. These runtimes expose high-level binary analysis primitives (functions, control flow graphs, loop analysis, decompilation leases, P-code generation, and cross-references) over the RPC and local invocation layers.

---

## Purpose and Scope

The runtime layer coordinates operations against the active Ghidra `Program` model. Operating under strict concurrency controls via `LockScope` read/write locks, these runtimes map incoming protocol requests to Ghidra API calls, managing iterative sweeps, address translation, and resource leasing (such as decompiler thread pools).

```mermaid
graph TD
    ClientReq[""Incoming RPC Request""] -->|Dispatches| FR[""FunctionsRuntime""]
    ClientReq -->|Dispatches| DR[""DecompilerRuntime""]
    ClientReq -->|Dispatches| XR[""XrefsRuntime""]
    FR -->|Acquires Lock| LS[""LockScope.readLock()""]
    DR -->|Leases Resource| DL[""DecompilerLease""]
    XR -->|Scans References| RM[""ReferenceManager""]
    LS -->|Accesses Program| PG[""Program""]
    DL -->|Uses Interface| DI[""DecompInterface""]
    RM -->|Queries| PG
```

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:60-81` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:60-81]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:27-52` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:27-52]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:74-77` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:74-77]()

---

## 1. Functions Runtime and Operations

The `FunctionsRuntime` class implements `FunctionsOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:58-62]() and manages function symbols, entry points, signatures, basic blocks, control flow graph (CFG) edges, dominators, loops, switch tables, and stack frames.

### Key Classes and Methods

* `libghidra.host.runtime.FunctionsRuntime`: Implements function lifecycle operations, paging through address ranges, and graph transformations.
* `libghidra.host.runtime.FunctionsOperations`: Interface defining all function-related request handlers [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java:11-64]().
* `ghidra.program.model.listing.FunctionManager`: Ghidra API used for function iteration and lookup.

When listing functions (`listFunctions`), `FunctionsRuntime` acquires a read lock, validates range bounds using unsigned comparisons (`Long.compareUnsigned`), and pages through results using Ghidra's `FunctionIterator` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:86-127]().

Similarly, `listLeafFunctions` filters functions that lack outgoing call references by inspecting `ReferenceManager` call sites [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:136-184]().

```mermaid
graph TD
    NL_FuncQuery[""Natural Language: Query Function""] -->|Mapped To| Code_GetFunc[""FunctionsRuntime.getFunction()""]
    NL_ListLeaf[""Natural Language: List Leaf Functions""] -->|Mapped To| Code_ListLeaf[""FunctionsRuntime.listLeafFunctions()""]
    Code_GetFunc -->|Resolves Address| Code_ResFn[""FunctionSupport.resolveFunction()""]
    Code_ListLeaf -->|Iterates Functions| Code_FnMgr[""FunctionManager.getFunctions()""]
    Code_ListLeaf -->|Checks Outgoing Calls| Code_RefMgr[""ReferenceManager""]
```

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:58-185` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsRuntime.java:58-185]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java:11-64` [ghidra-extension/src/main/java/libghidra/host/runtime/FunctionsOperations.java:11-64]()

---

## 2. Decompiler Runtime and Lease Management

`DecompilerRuntime` implements `DecompilerOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:20-24]() and provides high-level function decompilation, P-code extraction (raw or high-level maturity), and bulk decompiler batch generation.

### Lease Mechanics

Because Ghidra's `DecompInterface` instances are stateful and not entirely thread-safe for concurrent analysis of the same program without synchronization, `DecompilerRuntime` acquires transient leases via `state.leaseDecompiler(program)` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:43-46](). 

1. **Lease Acquisition**: The client calls `decompileFunction` or `getPcode`, which requests a `DecompilerLease` from `HostState` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:43-46]().
2. **Decompilation Execution**: The lease yields a configured `DecompInterface` instance [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:43-46]().
3. **P-code Maturity Levels**: `getPcode` supports both `RAW` P-code (direct translation from sleigh instructions) and high-level structural maturity forms [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:70-78]().
4. **Lease Release**: The try-with-resources block automatically returns the decompiler instance to the pool upon completion.

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:20-148` [ghidra-extension/src/main/java/libghidra/host/runtime/DecompilerRuntime.java:20-148]()

---

## 3. Xrefs Runtime and Reference Indexing

`XrefsRuntime` implements `XrefsOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:22-26]() and processes cross-references (`Reference` objects) across memory blocks, functions, and symbols.

### Exact Predicate Pushdown and Filtering

The `listXrefs` method supports three mutually exclusive exact filter predicates:
* `exactToAddress`: Queries incoming references to a specific address using `ReferenceManager.getReferencesTo()` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:104-106]().
* `exactFromFunction`: Scans address ranges belonging to a specific function body and extracts outgoing references [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:133-178]().
* `exactToFunction`: Queries references targeting a specific function entry point.

If more than one exact mode flag is set simultaneously, `XrefsRuntime` immediately returns an empty response list to preserve query contract safety [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:78-87]().

### Function Context Enrichment

To provide meaningful metadata for cross-references, `withFunctionContext` inspects both the source and destination addresses, resolving container functions and symbol names via `FunctionManager` and `SymbolTable` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:28-71]().

```mermaid
graph TD
    NL_XrefQuery[""Natural Language: List Cross-References""] -->|Mapped To| Code_ListXrefs[""XrefsRuntime.listXrefs()""]
    Code_ListXrefs -->|Exact To Address| Code_GetRefsTo[""ReferenceManager.getReferencesTo()""]
    Code_ListXrefs -->|Exact From Function| Code_GetRefsFrom[""ReferenceManager.getReferenceSourceIterator()""]
    Code_ListXrefs -->|Enriches Record| Code_WithCtx[""XrefsRuntime.withFunctionContext()""]
    Code_WithCtx -->|Resolves Symbol| Code_SymTable[""SymbolTable.getPrimarySymbol()""]
```

**Sources:**
- `ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:22-256` [ghidra-extension/src/main/java/libghidra/host/runtime/XrefsRuntime.java:22-255]()

---

