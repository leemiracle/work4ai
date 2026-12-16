<!-- source: DeepWiki mcp.deepwiki.com · repo 0x36/ghidra_kernelcache · page 4 Signature Database · fetched 2026-11-16 -->

# Signature Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [load_sigatnures.py](load_sigatnures.py)
- [signatures/kernel.h](signatures/kernel.h)

</details>



The signature database (`signatures/`) provides a centralized collection of C-like header declarations used by `ghidra_kernelcache` to type kernel primitives, core IOKit classes, and `libkern` container types. Loaded automatically via the `load_signatures_from_file` routine in `load_sigatnures.py`, these headers allow Ghidra to reconstruct type hierarchies, apply correct calling conventions (`thiscall`), and resolve function signatures across stripped iOS and macOS kernel binaries [load_sigatnures.py:11-60]().

The signature parser parses line-by-line rules supporting standard function prototypes, virtual method declarations, structure stubs, and typedef aliases [load_sigatnures.py:22-44](). 

```mermaid
graph TD
    A["HeaderFile"] -->|read| B["load_signatures_from_file"]
    B -->|parseLine| C{"PrefixCheck"}
    C -->|virtual | D["ParseSignature + thiscall"]
    C -->|struct | E["StructureDataType Creation"]
    C -->|typedef | F["Type Definition Mapping"]
    C -->|standard| G["ParseSignature"]
    D --> H["DataTypeManager"]
    E --> H
    F --> H
    G --> H

    sub: "Sources: [load_sigatnures.py:11-60]()"
```

## Format Conventions

The signature files use strict prefix conventions to dictate how Ghidra imports and applies types:
- **Standard Functions**: Declared as standard C prototypes (e.g., `void * _IOMalloc(vm_size_t size);`) [signatures/kernel.h:13-13] and resolved against global symbol tables [load_sigatnures.py:46-50]().
- **Virtual Methods**: Prefixed with `virtual` (e.g., `virtual IOWorkLoop * getWorkLoop();`) [signatures/kernel.h:30-30] to instruct the parser to apply `GenericCallingConvention.thiscall` and inject the `this` pointer parameter [load_sigatnures.py:28-30,55-56,126]().
- **Structures**: Prefixed with `struct` to instantiate and register empty structure definitions in the `DataTypeManager` [load_sigatnures.py:32-40]().
- **Typedefs**: Prefixed with `typedef` to map primitive and pointer type aliases [load_sigatnures.py:41-44]().

```mermaid
graph TD
    NL1["Memory Management & Locking APIs"] --> CC1["signatures/kernel.h"]
    NL2["IOService & Core Drivers"] --> CC2["signatures/IORegistryEntry.h & IOUserClient.h"]
    NL3["Container Classes"] --> CC3["signatures/OSArray.h & OSDictionary.h"]
    
    CC1 -->|parsedBy| LD["load_sigatnures.py"]
    CC2 -->|parsedBy| LD
    CC3 -->|parsedBy| LD
    
    LD --> GHM["DataTypeManager & Symbol Table"]

    sub: "Sources: [load_sigatnures.py:14-60](), [signatures/kernel.h:1-39]()"
```

## 4.1 Kernel Core Signatures

`signatures/kernel.h` defines foundational kernel routines including memory allocation (`_IOMalloc`, `kalloc_canblock`), memory operations (`_memcpy`, `_bzero`), synchronization primitives (`_IOLockAlloc`, `_IORWLockRead`), and core runtime helpers like `_ptmf2ptf` [signatures/kernel.h:1-39](). 

For deep technical details on memory allocation wrappers, locking primitives, and base `IOService` virtual slots, see [Kernel Core Signatures](#4.1).

Sources: `signatures/kernel.h:1-40](), [load_sigatnures.py:1-156]()

## 4.2 IOKit Class Signatures

The IOKit signature headers define driver model classes such as `IOService`, `IORegistryEntry`, `IOUserClient`, `IOWorkLoop`, `IOEventSource`, `IOCommandGate`, and memory descriptors (`IOMemoryDescriptor`, `IOBufferMemoryDescriptor`) [load_sigatnures.py:11-12](). These definitions drive vtable reconstruction and method indexing across driver bundles.

For details on IOKit class vtables, external methods, and memory management interfaces, see [IOKit Class Signatures](#4.2).

Sources: `load_sigatnures.py:11-12]()

## 4.3 libkern OS* Container Signatures

`libkern` headers provide type definitions for the root `OSObject` / `OSMetaClassBase` inheritance tree and the core collection framework (`OSArray`, `OSDictionary`, `OSSet`, `OSData`, `OSString`, `OSSymbol`, `OSNumber`, `OSCollection`, and `OSCollectionIterator`) [load_sigatnures.py:11-12]().

For a complete breakdown of runtime type information (`OSMetaClass`) and container layout definitions, see [libkern OS* Container Signatures](#4.3).

Sources: `load_sigatnures.py:11-12]()

---

