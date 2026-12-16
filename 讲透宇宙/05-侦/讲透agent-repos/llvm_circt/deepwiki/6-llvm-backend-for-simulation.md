<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 6 LLVM Backend for Simulation · fetched 2026-11-19 -->

# LLVM Backend for Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt/Conversion/HWToLLVM.h](include/circt/Conversion/HWToLLVM.h)
- [lib/Conversion/HWToLLVM/CMakeLists.txt](lib/Conversion/HWToLLVM/CMakeLists.txt)
- [lib/Conversion/HWToLLVM/HWToLLVM.cpp](lib/Conversion/HWToLLVM/HWToLLVM.cpp)
- [test/Conversion/HWToLLVM/convert_aggregates.mlir](test/Conversion/HWToLLVM/convert_aggregates.mlir)
- [test/Conversion/HWToLLVM/spill_alignment.mlir](test/Conversion/HWToLLVM/spill_alignment.mlir)

</details>



## Purpose and Scope

This page documents the LLVM backend for hardware simulation in CIRCT. The LLVM backend enables the execution and simulation of hardware designs by converting high-level hardware IR to LLVM IR, which can then be compiled to native machine code or executed using LLVM's JIT infrastructure.

This page provides an overview of the LLVM backend's architecture and purpose. For detailed information on specific conversion paths:
- HW dialect to LLVM conversion: see [HW to LLVM Conversion](#6.1)
- LLHD dialect to LLVM conversion: see [LLHD to LLVM Conversion](#6.2)

For information about simulation-specific dialects and operations, see [Simulation/Verification Dialects](#1) in the CIRCT Overview.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-24]()

## Overview

The LLVM backend provides a compilation path from hardware descriptions to executable code, enabling:

1. **Fast Simulation**: Hardware designs can be compiled to native machine code for execution speeds orders of magnitude faster than traditional event-driven simulators
2. **Software Co-simulation**: Hardware modules can be linked with software components in a unified execution environment
3. **Verification**: Testbenches and assertions can be executed directly without requiring specialized simulation tools
4. **Prototyping**: Hardware algorithms can be rapidly prototyped and tested using standard software development workflows

The backend supports two primary input dialects:
- **HW Dialect**: Structural hardware representation (modules, instances, combinational logic)
- **LLHD Dialect**: Multi-level hardware description language with temporal semantics

Sources: [include/circt/Conversion/HWToLLVM.h:1-15]()

## Dialect Lowering Architecture

```mermaid
graph TB
    subgraph "Input Dialects"
        HW["HW Dialect<br/>hw::HWDialect"]
        LLHD["LLHD Dialect<br/>Multi-Level HDL"]
        COMB["Comb Dialect<br/>Combinational Logic"]
        SEQ["Seq Dialect<br/>Sequential Logic"]
    end
    
    subgraph "Conversion Passes"
        HWToLLVM["HWToLLVM Pass<br/>ConvertHWToLLVM"]
        LLHDToLLVM["LLHDToLLVM Pass<br/>ConvertLLHDToLLVM"]
    end
    
    subgraph "LLVM Dialect"
        LLVM_OPS["LLVM Operations<br/>llvm.alloca<br/>llvm.load/store<br/>llvm.getelementptr<br/>llvm.extractvalue<br/>llvm.insertvalue"]
        LLVM_TYPES["LLVM Types<br/>LLVMArrayType<br/>LLVMStructType<br/>LLVMPointerType"]
        LLVM_GLOBALS["Global Constants<br/>llvm.mlir.global"]
    end
    
    subgraph "Execution Targets"
        LLVM_IR["LLVM IR<br/>.ll files"]
        MACHINE_CODE["Native Code<br/>JIT or AOT Compilation"]
    end
    
    HW --> HWToLLVM
    COMB --> HWToLLVM
    SEQ --> HWToLLVM
    LLHD --> LLHDToLLVM
    
    HWToLLVM --> LLVM_OPS
    HWToLLVM --> LLVM_TYPES
    HWToLLVM --> LLVM_GLOBALS
    LLHDToLLVM --> LLVM_OPS
    
    LLVM_OPS --> LLVM_IR
    LLVM_TYPES --> LLVM_IR
    LLVM_GLOBALS --> LLVM_IR
    
    LLVM_IR --> MACHINE_CODE
```

**Diagram: LLVM Backend Conversion Flow**

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:26-33](), [include/circt/Conversion/HWToLLVM.h:30-31]()

## Type System Mapping

The LLVM backend converts hardware-specific types to LLVM types that can be efficiently represented in memory and manipulated using LLVM instructions.

| HW Dialect Type | LLVM Dialect Type | Representation |
|-----------------|-------------------|----------------|
| `hw::ArrayType` | `LLVM::LLVMArrayType` | Homogeneous array with element type and size |
| `hw::StructType` | `LLVM::LLVMStructType` | Heterogeneous struct with named fields |
| `IntegerType` | `IntegerType` | Direct mapping (1:1) |
| Aggregates (const) | `llvm.mlir.global` | Global constants for immutable data |

**Endianness Handling**: The conversion accounts for differences in field ordering between HW and LLVM representations. HW arrays and structs use a specific ordering that is converted to LLVM's expected layout using the `HWToLLVMEndianessConverter`.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:775-791](), [include/circt/Conversion/HWToLLVM.h:35-43]()

## Array Spilling Strategy

A critical aspect of the LLVM backend is the **array spilling** mechanism, which handles the conversion of hardware arrays (aggregate values in SSA form) to memory-resident representations required by LLVM's GEP (GetElementPtr) instructions.

```mermaid
graph LR
    subgraph "HW Dialect - SSA Values"
        ARR_VAL["hw.array<br/>SSA Value"]
        ARR_GET["hw.array_get<br/>Dynamic Index"]
    end
    
    subgraph "LLVM Dialect - Memory Operations"
        ALLOCA["llvm.alloca<br/>Stack Allocation"]
        STORE["llvm.store<br/>Materialize Array"]
        GEP["llvm.getelementptr<br/>Index Calculation"]
        LOAD["llvm.load<br/>Extract Element"]
    end
    
    ARR_VAL --> ALLOCA
    ARR_VAL --> STORE
    ALLOCA --> GEP
    ARR_GET --> GEP
    GEP --> LOAD
```

**Diagram: Array Spilling for Dynamic Indexing**

The `HWToLLVMArraySpillCache` class manages this process:

- **Early Spilling Mode** (`spillArraysEarly=true`): Arrays from non-HW operations are pre-spilled to the stack before conversion
- **On-Demand Spilling** (`spillArraysEarly=false`): Arrays are spilled only when accessed by operations requiring memory addresses
- **Spill Reuse**: The cache tracks spilled arrays to avoid redundant stack allocations

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:85-196](), [include/circt/Conversion/HWToLLVM.h:45-71]()

## Operation Conversion Patterns

The HW to LLVM conversion implements specific patterns for each category of operations:

### Extraction Operations
- **`hw.array_get`** → `llvm.alloca` + `llvm.store` + `llvm.getelementptr` + `llvm.load`
- **`hw.array_slice`** → Similar to array_get but with bitcast for type adjustment
- **`hw.struct_extract`** → `llvm.extractvalue` (direct index access)
- **`hw.struct_explode`** → Multiple `llvm.extractvalue` operations

### Injection Operations
- **`hw.array_inject`** → `llvm.alloca` + `llvm.store` + `llvm.getelementptr` + `llvm.store` + `llvm.load`
- **`hw.struct_inject`** → `llvm.insertvalue` (direct field update)

### Creation Operations
- **`hw.array_create`** → Series of `llvm.insertvalue` into `llvm.mlir.undef`
- **`hw.array_concat`** → Extract from inputs, insert into result array
- **`hw.struct_create`** → Series of `llvm.insertvalue` into `llvm.mlir.undef`
- **`hw.aggregate_constant`** → `llvm.mlir.global` (for constants) or dynamic construction

### Index Safety
For non-power-of-2 array sizes or size-1 arrays, the conversion inserts bounds checking using `llvm.intr.umin` to prevent out-of-bounds access.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:220-513](), [test/Conversion/HWToLLVM/convert_aggregates.mlir:1-98]()

## Constant Optimization

Constant aggregate values (arrays and structs) are converted to LLVM global variables to avoid runtime construction overhead:

```mermaid
graph TB
    subgraph "HW IR"
        AGG_CONST["hw.aggregate_constant<br/>[0, 1, 2, 3]"]
    end
    
    subgraph "Global Storage"
        GLOBAL["llvm.mlir.global<br/>@_aggregate_const_global<br/>internal constant"]
        INIT["Initializer Region<br/>DenseElementsAttr or<br/>Dynamic Construction"]
    end
    
    subgraph "Usage Site"
        ADDR_OF["llvm.mlir.addressof<br/>@_aggregate_const_global"]
        LOAD["llvm.load<br/>Load Array Value"]
    end
    
    AGG_CONST --> GLOBAL
    GLOBAL --> INIT
    GLOBAL --> ADDR_OF
    ADDR_OF --> LOAD
```

**Diagram: Constant Aggregate Global Generation**

The conversion maintains a `constAggregateGlobalsMap` to deduplicate identical constants across the module, ensuring each unique constant value is stored only once.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:547-769](), [test/Conversion/HWToLLVM/convert_aggregates.mlir:100-151]()

## Pass Configuration

The `ConvertHWToLLVM` pass is configured through command-line options and programmatic APIs:

**Pass Options:**
- `spillArraysEarly`: Controls whether arrays are pre-spilled before conversion (default: false)

**Conversion Infrastructure:**
- Uses MLIR's `LLVMTypeConverter` for type mapping
- Employs `ConversionTarget` to mark HW operations as illegal
- Implements partial conversion to preserve non-HW operations

**Entry Points:**
```cpp
void populateHWToLLVMTypeConversions(LLVMTypeConverter &converter);
void populateHWToLLVMConversionPatterns(
    LLVMTypeConverter &converter,
    RewritePatternSet &patterns,
    Namespace &globals,
    DenseMap<std::pair<Type, ArrayAttr>, LLVM::GlobalOp> &constAggregateGlobalsMap,
    std::optional<HWToLLVMArraySpillCache> &spillCacheOpt);
```

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:797-872](), [include/circt/Conversion/HWToLLVM.h:73-85]()

## Alignment and Data Layout

The conversion respects MLIR's data layout specifications to ensure proper alignment of stack-allocated arrays and structures. This is particularly important for types with non-standard alignment requirements:

```cpp
auto alignment = static_cast<unsigned>(
    DataLayout::closest(block->getParentOp())
        .getTypePreferredAlignment(spillVal.getType()));
alignment = std::max(4u, alignment);
```

The test file `spill_alignment.mlir` demonstrates alignment handling for 128-bit aligned `i65` arrays, ensuring the `llvm.alloca` instruction receives the correct alignment attribute.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:97-103](), [test/Conversion/HWToLLVM/spill_alignment.mlir:1-37]()

## Integration with Simulation Pipeline

The LLVM backend serves as the final stage in the simulation compilation pipeline:

```mermaid
graph LR
    FIRRTL["FIRRTL/Moore<br/>High-Level HDL"] --> HW["HW/Comb/Seq<br/>Mid-Level IR"]
    HW --> LLVM_CONV["HWToLLVM Pass<br/>ConvertHWToLLVM"]
    LLHD_IN["LLHD Dialect<br/>Temporal Semantics"] --> LLHD_CONV["LLHDToLLVM Pass<br/>ConvertLLHDToLLVM"]
    LLVM_CONV --> LLVM_IR["LLVM IR"]
    LLHD_CONV --> LLVM_IR
    LLVM_IR --> EXEC["Simulation Execution<br/>JIT or Binary"]
```

**Diagram: Simulation Compilation Pipeline**

Once lowered to LLVM IR, hardware designs can be:
1. **JIT Compiled**: Using LLVM's JIT infrastructure for interactive simulation
2. **AOT Compiled**: Compiled to native binaries for deployment
3. **Linked with Software**: Combined with C/C++ testbenches or verification libraries
4. **Optimized**: Subjected to LLVM's extensive optimization passes

Sources: [lib/Conversion/HWToLLVM/CMakeLists.txt:1-16]()

## Limitations and Considerations

**Memory Model**: The conversion assumes a flat address space and does not model hardware-specific memory hierarchies (caches, memories with timing characteristics).

**Timing**: Temporal semantics (clock cycles, delays) are not preserved in the HW-to-LLVM conversion. For cycle-accurate simulation, use the LLHD-to-LLVM path which maintains temporal information.

**Aggregate Handling**: Large aggregates may result in significant stack usage due to spilling. The early spilling mode can help optimize this by pre-allocating buffers.

**Compatibility**: The conversion targets the LLVM dialect as defined by MLIR, ensuring compatibility with MLIR's LLVM IR translation infrastructure.

Sources: [lib/Conversion/HWToLLVM/HWToLLVM.cpp:1-24]()

---

