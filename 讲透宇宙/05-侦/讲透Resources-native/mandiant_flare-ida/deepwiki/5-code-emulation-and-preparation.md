<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 5 Code Emulation and Preparation · fetched 2026-11-16 -->

# Code Emulation and Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code_grafter/README.md](code_grafter/README.md)
- [code_grafter/function_replacements.c](code_grafter/function_replacements.c)
- [python/flare/code_grafter.py](python/flare/code_grafter.py)
- [python/flare/mykutils.py](python/flare/mykutils.py)
- [python/flare/seghelper.py](python/flare/seghelper.py)

</details>



This document covers the code grafting system that prepares IDA databases for emulation by injecting synthetic implementations of imported functions. The system enables emulation environments like Bochs IDB mode to execute code that would otherwise fail due to unresolved imports.

For information about emulation-based string recovery tools that utilize this preparation system, see [String Recovery and Analysis](#3).

## System Overview

The code emulation preparation system centers around the `CodeGrafter` class, which statically links function implementations into IDA databases. This process involves three main phases: segment creation, function injection, and call patching.

```mermaid
graph TD
    IDB["IDA Database"] --> CG["CodeGrafter"]
    CG --> SP["SegPlanner"]
    CG --> FI["Function Implementations"]
    CG --> CP["Call Patcher"]
    
    SP --> CS["Code Segment"]
    SP --> AS["Arena Segment"]
    
    FI --> SF["Static Functions"]
    FI --> AF["Allocator Functions"]
    
    CS --> SF
    AS --> AF
    
    CP --> XR["Cross-References"]
    SF --> XR
    AF --> XR
    
    XR --> EM["Emulation Ready"]
```

**Code Grafting Workflow**

Sources: [python/flare/code_grafter.py:575-652]()

## Core Components

### CodeGrafter Class

The `CodeGrafter` class serves as the main interface for injecting function implementations into IDA databases. It maintains architecture-specific function implementations and handles the complete grafting process.

| Method | Purpose |
|--------|---------|
| `graftCodeToIdb()` | Main entry point for grafting code |
| `removeGraftedCodeFromIdb()` | Removes previously grafted segments |
| `get_fnbytes()` | Retrieves static function implementations |
| `get_fnbytes_allocator()` | Retrieves memory allocator implementations |

```mermaid
graph LR
    CG[CodeGrafter] --> ES["_emu_stubs"]
    CG --> GFB["g_fnbytes"]
    CG --> GFBA["g_fnbytes_allocators"]
    CG --> GAA["g_allocators_aliases"]
    
    ES --> SF["Static Functions"]
    GFB --> SF
    GFBA --> AF["Allocator Functions"]
    GAA --> AF
    
    SF --> memcpy
    SF --> memset
    SF --> strcpy
    SF --> strlen
    SF --> retn0
    SF --> retn1
    
    AF --> malloc
    AF --> HeapAlloc
    AF --> VirtualAlloc
```

**CodeGrafter Function Categories**

Sources: [python/flare/code_grafter.py:587-611](), [python/flare/code_grafter.py:380-384]()

### Segment Planning

The `SegPlanner` class manages memory layout for grafted code by finding suitable locations for new segments while avoiding conflicts with existing segments.

```mermaid
graph TD
    SP[SegPlanner] --> ES["Existing Segments"]
    SP --> AS["Available Space"]
    
    AS --> AES["After Existing Segments"]
    AS --> BES["Before Existing Segments"]  
    AS --> BM["Bottom Memory"]
    
    SP --> NS["New Segments"]
    NS --> CS["Code Segment"]
    NS --> ARS["Arena Segment"]
    
    CS --> A4K["4KB Aligned"]
    ARS --> A4K
```

**Segment Planning Strategy**

Sources: [python/flare/seghelper.py:98-135]()

## Function Implementation Library

### Static Function Implementations

The system includes pre-compiled implementations of common standard library functions stored as hexadecimal opcode strings. These implementations are position-independent and designed for emulation environments.

| Function | 32-bit Size | 64-bit Size | Purpose |
|----------|-------------|-------------|---------|
| `memcpy` | 71 bytes | 113 bytes | Memory copying |
| `memset` | 52 bytes | 85 bytes | Memory initialization |
| `strcpy` | 57 bytes | 85 bytes | String copying |
| `strlen` | 48 bytes | 65 bytes | String length calculation |

```mermaid
graph LR
    FRC["function_replacements.c"] --> CC["C Compiler"]
    CC --> NB["Native Binary"]
    NB --> EFP["emit_fnbytes_python()"]
    EFP --> HS["Hex Strings"]
    HS --> GFB["g_fnbytes"]
    
    GFB --> X32["32-bit Implementations"]
    GFB --> X64["64-bit Implementations"]
    
    X32 --> memcpy32["memcpy_32"]
    X32 --> memset32["memset_32"]
    X64 --> memcpy64["memcpy_64"]
    X64 --> memset64["memset_64"]
```

**Function Implementation Generation Process**

Sources: [python/flare/code_grafter.py:87-292](), [code_grafter/function_replacements.c:316-371]()

### Memory Allocator Implementations

Memory allocators require special handling because they access global data structures. The system provides template-based implementations that are populated with actual addresses during grafting.

```mermaid
graph TD
    AT["Allocator Templates"] --> MA["malloc"]
    AT --> HA["HeapAlloc"]
    AT --> VA["VirtualAlloc"]
    
    MA --> MT["malloc_template"]
    HA --> HAT["HeapAlloc_template"]
    VA --> VAT["VirtualAlloc_template"]
    
    MT --> AP["Address Patching"]
    HAT --> AP
    VAT --> AP
    
    AP --> NA["next_ address"]
    AP --> AA["arena address"]
    
    NA --> MNP["malloc_next pointer"]
    AA --> AS["Arena Segment"]
```

**Memory Allocator Template System**

Sources: [python/flare/code_grafter.py:389-549]()

## Code Grafting Process

### Segment Creation and Setup

The grafting process begins by creating two segments: a code segment for function implementations and an arena segment for memory allocation simulation.

```mermaid
graph TD
    GC["graftCodeToIdb()"] --> FS["Find Space"]
    FS --> SP["SegPlanner"]
    SP --> CS["Code Segment<br/>0x1000 bytes"]
    SP --> AS["Arena Segment<br/>0x4000000 bytes"]
    
    CS --> CSC["Code Segment Creation"]
    AS --> ASC["Arena Segment Creation"]
    
    CSC --> MNP["malloc_next Pointer"]
    CSC --> FI["Function Implementations"]
    
    ASC --> MA["Memory Arena"]
    
    MNP --> AF["Allocator Functions"]
    FI --> SF["Static Functions"]
    AF --> MA
```

**Segment Creation and Initialization**

Sources: [python/flare/code_grafter.py:666-752]()

### Call Patching

After injecting function implementations, the system patches all calls to the original imports to redirect them to the grafted implementations.

```mermaid
graph LR
    PC["_patchCalls()"] --> FEC["for_each_call_to()"]
    FEC --> CS["Call Sites"]
    
    CS --> OM["o_mem calls"]
    CS --> OR["o_reg calls"] 
    CS --> ON["o_near calls"]
    
    OM --> PI["patch_import()"]
    OR --> PP["patch_pointer()"]
    ON --> PCL["patch_call()"]
    
    PI --> SI["Stub Implementation"]
    PP --> SI
    PCL --> SI
    
    SI --> XR["Cross-References"]
    SI --> CM["Comments"]
```

**Call Patching Process**

Sources: [python/flare/code_grafter.py:770-819]()

## Memory Allocation Simulation

### Arena-Based Allocation

The system implements a simple bump allocator using a large memory arena. All allocator functions (`malloc`, `HeapAlloc`, `VirtualAlloc`) share the same underlying mechanism.

```mermaid
graph TD
    AR["Arena Segment"] --> NP["next_ Pointer"]
    NP --> CA["Current Address"]
    
    MAL["malloc()"] --> AS["Allocation Size"]
    HA["HeapAlloc()"] --> AS
    VA["VirtualAlloc()"] --> AS
    
    AS --> AA["Address Alignment"]
    AA --> UP["Update Pointer"]
    UP --> RA["Return Address"]
    
    CA --> RA
    UP --> NP
```

**Shared Allocation Strategy**

Sources: [python/flare/code_grafter.py:402-549](), [code_grafter/function_replacements.c:25-28]()

### Allocation Templates

Each allocator uses the same core implementation with different calling conventions and parameter layouts.

| Allocator | Calling Convention | Parameters | Return Cleanup |
|-----------|-------------------|------------|----------------|
| `malloc` | `__cdecl` | size | `ret` |
| `HeapAlloc` | `__stdcall` | hHeap, dwFlags, size | `ret 0Ch` |
| `VirtualAlloc` | `__stdcall` | lpAddress, dwSize, flAllocationType, flProtect | `ret 10h` |

Sources: [python/flare/code_grafter.py:402-549]()

## Architecture Support

### Multi-Architecture Implementation

The system supports both 32-bit and 64-bit x86 architectures with separate implementations for each platform.

```mermaid
graph TD
    GFB["g_fnbytes"] --> MP["METAPC Platform"]
    MP --> B32["32-bit"]
    MP --> B64["64-bit"]
    
    B32 --> F32["32-bit Functions"]
    B64 --> F64["64-bit Functions"]
    
    F32 --> memcpy32
    F32 --> malloc32
    F32 --> retn0_1arg32
    
    F64 --> memcpy64
    F64 --> malloc64
    F64 --> retn0_1arg64
    
    CG[CodeGrafter] --> AB["Auto-detect Bitness"]
    AB --> SF["Select Functions"]
    SF --> F32
    SF --> F64
```

**Architecture-Specific Function Selection**

Sources: [python/flare/code_grafter.py:80-85](), [python/flare/code_grafter.py:583-586]()

### Pointer Width Handling

The system automatically handles pointer width differences between architectures using architecture-specific patching functions.

```mermaid
graph LR
    PPW["g_patch_pointer_width"] --> B32["32-bit"]
    PPW --> B64["64-bit"]
    
    B32 --> PD["patch_dword"]
    B64 --> PQ["patch_qword"]
    
    PD --> P32["32-bit Pointers"]
    PQ --> P64["64-bit Pointers"]
    
    P32 --> IA32["32-bit Import Addresses"]
    P64 --> IA64["64-bit Import Addresses"]
```

**Pointer Width Management**

Sources: [python/flare/code_grafter.py:72-75]()

---

