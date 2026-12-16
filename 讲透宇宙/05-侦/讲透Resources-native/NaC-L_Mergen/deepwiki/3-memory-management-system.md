<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 3 Memory Management System · fetched 2026-11-16 -->

# Memory Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/PathSolver.ipp](lifter/analysis/PathSolver.ipp)
- [lifter/memory/GEPTracker.ipp](lifter/memory/GEPTracker.ipp)
- [lifter/semantics/OperandUtils.ipp](lifter/semantics/OperandUtils.ipp)

</details>



## Purpose and Scope

The Memory Management System provides byte-level tracking of memory state and implements policies for distinguishing between symbolic (unknown) and concrete (known) memory regions. This system enables concolic execution by maintaining precise memory state information and optimizing memory operations through value reference tracking.

This document covers the overall architecture and integration of the memory management components. For implementation details of specific subsystems, see:
- [GEPTracker](#3.1) — Document GEPTracker's byte-level memory tracking: ValueByteReference, buffer management, addValueReference, retrieveCombinedValue, and solveLoad optimization in both the legacy lifter/GEPTracker.cpp and the refactored lifter/memory/GEPTracker.ipp
- [Memory Policy System](#3.2) — Explain MemoryPolicy architecture in lifter/memory/MemoryPolicy.hpp and MemoryPolicySetup.hpp, SYMBOLIC vs CONCRETE access modes, range configuration, and integration with PE section characteristics
- [Memory Operations](#3.3) — Document memory access patterns: GetMemoryValue, SetMemoryValue, LoadValueFromMemByBytes, StoreValueToMemByBytes, and createMemcpy as implemented in the lifterClass

## Overview

The memory management system consists of two primary components that work together to track and optimize memory accesses during binary lifting:

1.  **MemoryPolicy**: Defines which memory regions should be treated as symbolic (unknown values requiring symbolic execution) versus concrete (known values enabling constant propagation).
2.  **GEPTracker**: Maintains byte-level references to LLVM values, enabling reconstruction of values from partially overlapping stores and optimization of load operations.

These components integrate with the `lifterClass` to provide efficient memory state tracking while supporting both symbolic and concrete execution modes.

**Sources:** [lifter/memory/MemoryPolicy.hpp:1-245](), [lifter/memory/GEPTracker.ipp:1-190]()

## System Architecture

```mermaid
graph TB
    subgraph "Lifter Integration [LifterClass.hpp]"
        LIFTER["lifterClassBase&lt;Derived&gt;"]
        GETMEM["GetMemoryValue()"]
        SETMEM["SetMemoryValue()"]
        LOAD["LoadValueFromMemByBytes()"]
        STORE["StoreValueToMemByBytes()"]
    end
    
    subgraph "Memory Policy Layer [MemoryPolicy.hpp]"
        MP_BASE["MemoryPolicyBase&lt;Derived&gt;"]
        MP_DYN["MemoryPolicyDynamic"]
        MP_SYM["MemoryPolicyFullySymbolic"]
        MP_CON["MemoryPolicyFullyConcrete"]
        
        MP_BASE --> MP_DYN
        MP_BASE --> MP_SYM
        MP_BASE --> MP_CON
    end
    
    subgraph "Memory Access Control"
        MODE["MemoryAccessMode<br/>SYMBOLIC | CONCRETE"]
        RANGE["MemoryRange"]
        
        GET_MODE["getAccessMode(address)"]
        IS_RANGE["isRangeFullyCovered(start, end, mode)"]
    end
    
    subgraph "GEP Tracking Layer [GEPTracker.ipp]"
        TRACKER["GEPTracker logic"]
        BUFFER["buffer: DenseMap&lt;uint64_t, ValueByteReference&gt;"]
    end
    
    subgraph "Value Reference System"
        VBR["ValueByteReference<br/>value: Value*<br/>byteOffset: uint8_t"]
        VBRR["ValueByteReferenceRange"]
    end
    
    subgraph "Core Operations"
        ADD_REF["addValueReference(value, address)"]
        RETRIEVE["retrieveCombinedValue(address, byteCount)"]
        SOLVE["solveLoad(load, ptr, size)"]
        MEMCPY["createMemcpy(src, dest, size)"]
    end
    
    LIFTER --> MP_DYN
    LIFTER --> TRACKER
    
    GETMEM --> SOLVE
    SETMEM --> ADD_REF
    LOAD --> RETRIEVE
    STORE --> ADD_REF
    
    MP_DYN --> MODE
    MP_DYN --> RANGE
    
    BUFFER --> VBR
    RETRIEVE --> VBRR
    
    ADD_REF --> BUFFER
    RETRIEVE --> BUFFER
    RETRIEVE --> GET_MODE
    SOLVE --> RETRIEVE
    MEMCPY --> BUFFER
```

**Diagram: Memory Management System Architecture**

This diagram shows how the memory policy and GEP tracking layers integrate with the lifter. The `MemoryPolicyBase` uses CRTP to provide implementations, with `MemoryPolicyDynamic` being the primary variant. The `GEPTracker` logic maintains byte-level references in the `buffer` and uses the `MemoryPolicy` to determine optimization strategies.

**Sources:** [lifter/memory/MemoryPolicy.hpp:41-74](), [lifter/memory/MemoryPolicy.hpp:77-179](), [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:78-143]()

## Memory Access Modes

The system defines two fundamental memory access modes that determine how memory regions are handled during lifting:

| Mode | Enum Value | Purpose | Optimization Behavior |
| :--- | :--- | :--- | :--- |
| **SYMBOLIC** | `MemoryAccessMode::SYMBOLIC` | Represents unknown memory values (user input, runtime data) | Creates symbolic loads; no constant propagation |
| **CONCRETE** | `MemoryAccessMode::CONCRETE` | Represents known memory values (code sections, initialized data) | Enables constant folding; reads from file data |

These modes are defined in [lifter/memory/MemoryPolicy.hpp:14]() and control the behavior of memory operations throughout the lifting process.

### Default Mode Configuration

The `MemoryPolicyDynamic` class maintains a `defaultMode` field [lifter/memory/MemoryPolicy.hpp:80]() that determines the access mode for memory regions not explicitly configured. Typically set to `SYMBOLIC` for safety, allowing specific regions to be marked as `CONCRETE`.

### Range-Based Configuration

Memory regions are configured through the `MemoryRange` structure [lifter/memory/MemoryPolicy.hpp:16-20]():

```cpp
struct MemoryRange {
  uint64_t start, end;
  MemoryAccessMode mode;
};
```

The `addRange_impl` method [lifter/memory/MemoryPolicy.hpp:97-128]() handles range insertion with automatic overlap resolution. This allows precise control over which memory regions should be treated symbolically versus concretely based on PE section characteristics.

**Sources:** [lifter/memory/MemoryPolicy.hpp:14-20](), [lifter/memory/MemoryPolicy.hpp:77-179]()

## Value Reference System

The `GEPTracker` maintains byte-level references to LLVM values, enabling precise tracking of memory modifications and reconstruction of values from overlapping stores.

### Core Data Structures

#### ValueByteReference

This structure tracks a single byte of an LLVM value:
- `value`: Points to the LLVM `Value*` that contains this byte.
- `byteOffset`: The offset (0-based) of this byte within the value.

For example, storing an `i32` value at address `0x1000` creates four `ValueByteReference` entries in the `buffer` [lifter/memory/GEPTracker.ipp:19-28]().

#### ValueByteReferenceRange

Represented during value reconstruction, this structure tracks contiguous byte ranges. It uses a union to store either a `ValueByteReference` (for tracked values) or a `uint64_t` memory address (for untracked concrete memory) [lifter/memory/GEPTracker.ipp:100-141]().

**Sources:** [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:100-141]()

## Memory Operation Flow

```mermaid
sequenceDiagram
    participant Lifter as "lifterClass"
    participant Policy as "MemoryPolicy"
    participant Tracker as "GEPTracker buffer"
    
    Note over Lifter: Store Operation
    Lifter->>Lifter: SetMemoryValue(ptr, value)
    Lifter->>Tracker: addValueReference(value, address)
    Note over Tracker: buffer[address+i] = {value, i}
    
    Note over Lifter: Load Operation
    Lifter->>Lifter: GetMemoryValue(ptr, size)
    Lifter->>Tracker: retrieveCombinedValue(address, size)
    
    Tracker->>Policy: getAccessMode(address)
    alt SYMBOLIC Range
        Tracker-->>Lifter: Return original symbolic load
    else CONCRETE Range
        loop For each byte
            alt Byte in buffer
                Tracker->>Tracker: Extract from tracked Value*
            else Byte not in buffer
                Tracker->>Tracker: Read from file/image
            end
        end
        Tracker-->>Lifter: Combined optimized Value*
    end
```

**Diagram: Memory Operation Sequence**

This diagram illustrates the complete flow of store and load operations. Store operations populate the `buffer` with byte-level references [lifter/memory/GEPTracker.ipp:19-28](), while load operations attempt to reconstruct values from tracked references or concrete file data [lifter/memory/GEPTracker.ipp:78-189]().

**Sources:** [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:78-189]()

## Value Reconstruction Process

The `retrieveCombinedValue` function [lifter/memory/GEPTracker.ipp:78-189]() reconstructs multi-byte values from the buffer:

1.  **Early Exit**: If the entire range is `SYMBOLIC` and no concrete mapping is proven, it returns the original symbolic load [lifter/memory/GEPTracker.ipp:82-91]().
2.  **Segmentation**: Iterates through bytes, grouping contiguous references with the same source or access mode [lifter/memory/GEPTracker.ipp:103-141]().
3.  **Extraction**: For each segment, it extracts bytes from either a tracked `Value*` or reads from the binary file [lifter/memory/GEPTracker.ipp:151-175]().
4.  **Combination**: Uses `createShlFolder` and `createOrFolder` to combine extracted segments into a single LLVM `Value*` [lifter/memory/GEPTracker.ipp:179-183]().

The system also handles `memcpy` operations [lifter/memory/GEPTracker.ipp:32-75](). If the source, destination, and size are constant and within concrete regions, it performs a byte-by-byte copy within the `buffer` to maintain tracking without emitting IR [lifter/memory/GEPTracker.ipp:64-74]().

**Sources:** [lifter/memory/GEPTracker.ipp:32-75](), [lifter/memory/GEPTracker.ipp:78-189]()

## Performance Optimizations

The memory management system includes several optimizations to keep the generated IR clean:

-   **Range Coalescing**: `retrieveCombinedValue` coalesces contiguous byte references into larger segments to minimize the number of `extract` and `or` operations [lifter/memory/GEPTracker.ipp:138-141]().
-   **Pattern Matching**: The lifter uses `doPatternMatching` [lifter/semantics/OperandUtils.ipp:105-212]() to simplify complex bitwise memory patterns (e.g., `(~A & B) | (A & C)`) into `select` instructions.
-   **Lazy Loading**: The system uses `LazyValue` to defer symbolic load generation until it is certain that a concrete value cannot be resolved [lifter/memory/GEPTracker.ipp:79]().

**Sources:** [lifter/memory/GEPTracker.ipp:78-141](), [lifter/semantics/OperandUtils.ipp:105-212]()

---

