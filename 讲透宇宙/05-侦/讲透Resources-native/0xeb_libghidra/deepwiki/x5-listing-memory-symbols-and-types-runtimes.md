<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Listing, Memory, Symbols and Types Runtimes · fetched 2026-11-16 -->

# Listing, Memory, Symbols and Types Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java](ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java)

</details>



## Purpose and Scope

Section 5.3.3 covers the implementation details of the four major domain runtimes in the Ghidra Java host extension: `ListingRuntime`, `MemoryRuntime`, `SymbolsRuntime`, and `TypesRuntime`. These runtimes execute within the host's concurrency governance framework (using `LockScope` read/write locks) to translate RPC requests into calls against Ghidra program APIs, managing program databases, code listings, raw memory blocks, symbol tables, and data type managers.

Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:35-43]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:22-26]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:25-29]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:46-50]()

---

## Listing Runtime

`ListingRuntime` implements `ListingOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:35-] to manage instructions, operands, comments, bookmarks, and breakpoints. Every public method acquires a shared read lock via `readLock()` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:48-] and validates that an active program is loaded.

Key operations include:
- `getInstruction`: Resolves an address and queries `Program.getListing().getInstructionAt(address)` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:55-56] to return an instruction record.
- `listInstructions`: Iterates through instructions using `InstructionIterator` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:89-] within an address range `[rangeStart, rangeEnd]`, supporting pagination via `offset` and `limit` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:85-86].
- `listInstructionOperands`: Expands instructions into individual operand records `InstructionOperandRecord` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:140-165].

```mermaid
graph TD
    A["ListingContract.ListInstructionsRequest"] --> B["ListingRuntime.listInstructions"]
    B --> C["LockScope readLock"]
    C --> D["Program.getListing().getInstructions"]
    D --> E["InstructionIterator"]
    E --> F["RuntimeMappers.toInstructionRecord"]
    F --> G["ListInstructionsResponse"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:35-186]()

---

## Memory Runtime and Patching

`MemoryRuntime` implements `MemoryOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:22-] to provide byte-level read and write access, block enumeration, creation, removal, and batch patching.

### Core Implementation Details
- `readBytes`: Inspects `Program.getMemory()` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:45]. It explicitly validates whether a memory block exists at the target address [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:46-50], throwing `SessionRpcException` with error code `UNMAPPED_ADDRESS` or `UNINITIALIZED_MEMORY` (e.g., for uninitialized sections like `.bss`) [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:47,66].
- `writeBytes` and `patchBytesBatch`: Executed inside a write transaction (`program.startTransaction`) [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:85,131]. `patchBytesBatch` ensures atomic application across all patches in the batch request; a failure on any single patch rolls back the entire transaction [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:146-151].

```mermaid
graph TD
    A["MemoryContract.PatchBytesBatchRequest"] --> B["MemoryRuntime.patchBytesBatch"]
    B --> C["LockScope writeLock"]
    C --> D["Program.startTransaction"]
    D --> E["BytePatch Loop"]
    E -->|Success| F["writeBytesForceWritable"]
    E -->|Failure| G["Rollback Transaction"]
    F --> H["Commit Transaction"]
    G --> I["Throw ACCESS_CONFLICT / UNMAPPED_ADDRESS"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:22-167]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryOperations.java:11-34]()

---

## Symbols Runtime

`SymbolsRuntime` implements `SymbolsOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:25-] to handle symbol lookups, listings, creations, and renamings.

### Handling Dynamic and External Symbols
- `getSymbol`: Queries `SymbolTable.getPrimarySymbol(address)` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:53]. To prevent Ghidra from synthesizing phantom dynamic labels (such as `DAT_deadbeef`) on unmapped addresses that merely have inbound references, `SymbolsRuntime` checks `memory.getBlock(address) == null` and returns an empty response [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:50-52].
- `listSymbols`: Traverses memory symbols via `SymbolTable.getSymbolIterator()` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:82]. During full-range scans (`endOffset == -1L`), it appends external symbols retrieved via `SymbolTable.getExternalSymbols()` from Ghidra's `EXTERNAL` address space, maintaining consistent pagination [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:123-139].

Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:25-146]()

---

## Data Types and Signatures Runtime

`TypesRuntime` implements `TypesOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:46-] to expose the underlying `DataTypeManager` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:60]. 

### Capabilities
- Type Lookups & Queries: `getType` resolves data types by exact path or fallback pattern matches via `DataTypeManager.findDataTypes` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:66-72].
- Specialized Collections: Provides dedicated listing handlers (`listTypes`, `listTypeAliases`, `listTypeUnions`, `listTypeEnums`) that filter `DataTypeManager.getAllDataTypes()` streams by concrete type instances (`TypeDef`, `Union`, etc.) [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:90,127,161].
- C-Parser Integration: Integrates with Ghidra's `CParser` to parse complex type definitions and signatures [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:18-19].

Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:46-186]()

---

## Architecture to Code Mapping

The following diagrams bridge the natural language concepts of listing/memory and symbols/types to their corresponding Java classes and methods in the codebase.

```mermaid
graph TD
    NL1["Listing Request Handling"] --> CC1["ListingRuntime.java"]
    CC1 -->|Method| F1["ListingRuntime.listInstructions"]
    CC1 -->|Method| F2["ListingRuntime.getInstruction"]
    
    NL2["Memory Batch Patching"] --> CC2["MemoryRuntime.java"]
    CC2 -->|Method| F3["MemoryRuntime.patchBytesBatch"]
    CC2 -->|Method| F4["MemoryRuntime.readBytes"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/ListingRuntime.java:45-117]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/MemoryRuntime.java:29-160]()

```mermaid
graph TD
    NL3["Symbol Table Scan & External Symbols"] --> CC3["SymbolsRuntime.java"]
    CC3 -->|Method| F5["SymbolsRuntime.listSymbols"]
    CC3 -->|Method| F6["SymbolsRuntime.getSymbol"]

    NL4["Data Type Manager & CParser"] --> CC4["TypesRuntime.java"]
    CC4 -->|Method| F7["TypesRuntime.listTypes"]
    CC4 -->|Method| F8["TypesRuntime.getType"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources:
- `ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/SymbolsRuntime.java:32-140]()
- `ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java` [ghidra-extension/src/main/java/libghidra/host/runtime/TypesRuntime.java:53-108]()

---

