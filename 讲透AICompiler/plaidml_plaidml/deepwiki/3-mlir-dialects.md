<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 3 MLIR Dialects · fetched 2026-11-17 -->

# MLIR Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/third_party/llvm-project.cmake](cmake/third_party/llvm-project.cmake)
- [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](pmlc/conversion/pxa_to_affine/pxa_to_affine.cc)
- [pmlc/conversion/pxa_to_affine/tests/contract.mlir](pmlc/conversion/pxa_to_affine/tests/contract.mlir)
- [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc](pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc)
- [pmlc/conversion/stdx_to_llvm/tests/pack.mlir](pmlc/conversion/stdx_to_llvm/tests/pack.mlir)
- [pmlc/dialect/pxa/ir/ops.cc](pmlc/dialect/pxa/ir/ops.cc)
- [pmlc/dialect/pxa/ir/ops.h](pmlc/dialect/pxa/ir/ops.h)
- [pmlc/dialect/pxa/ir/ops.td](pmlc/dialect/pxa/ir/ops.td)
- [pmlc/dialect/pxa/tests/normalize-memrefs.mlir](pmlc/dialect/pxa/tests/normalize-memrefs.mlir)
- [pmlc/dialect/stdx/ir/ops.cc](pmlc/dialect/stdx/ir/ops.cc)
- [pmlc/dialect/stdx/ir/ops.h](pmlc/dialect/stdx/ir/ops.h)
- [pmlc/dialect/stdx/ir/ops.td](pmlc/dialect/stdx/ir/ops.td)
- [pmlc/dialect/stdx/tests/roundtrip.mlir](pmlc/dialect/stdx/tests/roundtrip.mlir)
- [pmlc/dialect/tile/tests/constant-fold.mlir](pmlc/dialect/tile/tests/constant-fold.mlir)

</details>



This page provides an overview of the custom MLIR dialects used in PlaidML's compiler pipeline. It explains their purpose, relationship to the overall architecture, and how they fit into the compilation process. For details about the compiler pipeline itself, see [Compiler Pipeline](#2.2).

## Purpose and Scope

MLIR (Multi-Level Intermediate Representation) is a compiler infrastructure that provides a unified framework for implementing domain-specific compilers. MLIR uses "dialects" as a way to organize operations, types, and attributes into logical groups, each representing a specific level of abstraction or domain.

PlaidML defines several custom MLIR dialects that serve as progressive lowering steps in the compiler pipeline, transforming high-level tensor operations into progressively lower-level representations that can eventually be compiled to efficient machine code.

## Dialect Overview and Relationships

The following diagram illustrates the custom dialects in PlaidML and their relationships to other MLIR dialects:

```mermaid
graph TB
    subgraph "High-Level Representation"
        EDSL["PlaidML EDSL"]
        AST["Abstract Syntax Tree"]
    end
    
    subgraph "Custom PlaidML Dialects"
        TILE["Tile Dialect<br>(High-level tensor operations)"]
        PXA["PXA Dialect<br>(Parallel execution of affine operations)"]
        STDX["StdX Dialect<br>(Extensions to Standard dialect)"]
    end
    
    subgraph "MLIR Built-in Dialects"
        LINALG["Linalg Dialect"]
        AFFINE["Affine Dialect"]
        STD["Standard Dialect"]
        LLVM["LLVM Dialect"]
    end
    
    EDSL --> AST
    AST --> TILE
    
    TILE -- "TileToPXA" --> PXA
    TILE -- "TileToLinalg" --> LINALG
    
    PXA -- "PXAToAffine" --> AFFINE
    LINALG -- "LinalgToAffine" --> AFFINE
    
    AFFINE -- "AffineToStd" --> STD
    STD -- "StdToLLVM" --> LLVM
    STDX -- "StdXToLLVM" --> LLVM
```

Sources: [pmlc/dialect/pxa/ir/ops.td](), [pmlc/dialect/stdx/ir/ops.td](), [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]()

The custom PlaidML dialects (Tile, PXA, and StdX) enable a progressive lowering strategy that bridges the gap between high-level tensor operations and low-level code generation.

## The Tile Dialect

The Tile dialect is the highest-level representation in the MLIR pipeline, representing tensor operations in a declarative way. It allows for expressing tensor-level computations like element-wise operations, reductions, and tensor contractions.

**Key Operations:**
- `tile.constant`: Defines constant tensor values
- `tile.add`, `tile.mul`, `tile.sub`, `tile.div`: Element-wise arithmetic operations
- `tile.cast`: Type conversion operations
- `tile.contract`: Tensor contraction operations (e.g., matrix multiplication, convolution)

**Example from Test Code:**
```mlir
%0 = tile.add %arg0, %arg0 : (tensor<f32>, tensor<f32>) -> tensor<f32>
%1 = tile.mul %0, %cst : (tensor<f32>, tensor<f32>) -> tensor<f32>
```

The Tile dialect serves as the entry point for tensor operations into the MLIR compilation pipeline and can be lowered to either the PXA dialect or the standard MLIR Linalg dialect.

Sources: [pmlc/dialect/tile/tests/constant-fold.mlir]()

## The PXA Dialect

The PXA (Parallel eXecution of Affine) dialect represents parallel execution patterns with affine memory accesses. It bridges the gap between high-level tensor operations and lower-level affine loop structures.

**Key Operations:**
- `pxa.load` and `pxa.vector_load`: Load scalar or vector values using affine indices
- `pxa.reduce` and `pxa.vector_reduce`: Perform reductions with various aggregation functions
- `pxa.store`: Store values using non-affine indices
- `pxa.generic`: Generic parallel operation with custom kernel functions

**Key Features:**
- Defined in [pmlc/dialect/pxa/ir/ops.td:13-16]()
- Supports various aggregation operations (add, mul, min, max) through the `AtomicRMWKind` attribute
- Has built-in interfaces for memory access operations

**Example:**
```mlir
%val = pxa.load %memref[%i, %j] : memref<10x20xf32>
%result = pxa.reduce add %val, %out[%i, %j] : memref<10x20xf32>
```

The PXA dialect is lowered to the MLIR Affine dialect through a conversion pass defined in `pxa_to_affine.cc`.

Sources: [pmlc/dialect/pxa/ir/ops.td](), [pmlc/dialect/pxa/ir/ops.cc](), [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc]()

## The StdX Dialect

The StdX dialect extends the standard MLIR dialect with additional operations necessary for PlaidML's compilation pipeline. It includes operations for reshaping, mathematical functions, and data structure manipulations.

**Key Operations:**
- `stdx.reshape`: Reshape memory references
- Mathematical functions: `stdx.acos`, `stdx.acosh`, `stdx.relu`, etc.
- Subgroup operations: `stdx.subgroup_broadcast`, `stdx.subgroup_block_read_intel`, etc.
- Tuple operations: `stdx.pack` and `stdx.unpack`
- Closure operations: `stdx.closure` and `stdx.yield`

**Definition:**
```tablegen
def StdX_Dialect : Dialect {
  let name = "stdx";
  let cppNamespace = "pmlc::dialect::stdx";
}
```

**Example:**
```mlir
%result = stdx.relu(%input) : (tensor<f32>) -> tensor<f32>
%packed = stdx.pack(%a, %b, %c) : (memref<10x20xf32>, index, f32) -> tuple<memref<10x20xf32>, index, f32>
```

The StdX dialect is directly lowered to the LLVM dialect, bypassing some of the intermediate steps that other operations go through.

Sources: [pmlc/dialect/stdx/ir/ops.td](), [pmlc/dialect/stdx/ir/ops.cc](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]()

## Dialect Conversion Process

The conversion between dialects is a critical part of the PlaidML compiler pipeline. The following diagram illustrates the conversion flow and key transformation passes:

```mermaid
flowchart TB
    subgraph "High-Level"
        TILE["Tile Dialect"]
    end
    
    subgraph "Mid-Level"
        PXA["PXA Dialect"]
        LINALG["Linalg Dialect"]
        AFFINE["Affine Dialect"]
    end
    
    subgraph "Low-Level"
        STD["Std Dialect"]
        STDX["StdX Dialect"]
        LLVM["LLVM Dialect"]
    end
    
    TILE -- "TileToPXA<br>(convert-tile-to-pxa)" --> PXA
    TILE -- "TileToLinalg<br>(convert-tile-to-linalg)" --> LINALG
    
    PXA -- "PXAToAffine<br>(convert-pxa-to-affine)" --> AFFINE
    LINALG -- "LinalgToAffine" --> AFFINE
    
    AFFINE -- "AffineToStd" --> STD
    STD -- "StdToLLVM" --> LLVM
    STDX -- "StdXToLLVM<br>(convert-stdx-to-llvm)" --> LLVM
```

Sources: [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc](), [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc]()

### PXA to Affine Conversion

The conversion from PXA to Affine dialect involves mapping PXA operations to equivalent operations in the Affine dialect:

- `pxa.load` → `affine.load`
- `pxa.vector_load` → `affine.vector_load`
- `pxa.reduce` → sequence of `affine.load`, computation, and `affine.store`
- `pxa.store` → `memref.store` or `memref.atomic_rmw`

Key conversion patterns are defined in [pmlc/conversion/pxa_to_affine/pxa_to_affine.cc:129-260]().

### StdX to LLVM Conversion

The conversion from StdX to LLVM dialect involves mapping StdX operations to LLVM operations:

- Mathematical functions (e.g., `stdx.acos`) → LLVM function calls to libm functions
- `stdx.reshape` → LLVM operations that manipulate memory descriptors
- `stdx.pack` → LLVM operations for creating, filling, and returning structures
- `stdx.unpack` → LLVM operations for loading and extracting values from structures

Key conversion patterns are defined in [pmlc/conversion/stdx_to_llvm/stdx_to_llvm.cc:63-273]().

## Integration with LLVM

The PlaidML compiler leverages LLVM for backend code generation. The LLVM dialect is the lowest-level representation in the MLIR pipeline, and it is designed to be easily converted to LLVM IR:

```mermaid
flowchart LR
    subgraph "PlaidML Compilation"
        PMLC["PlaidML<br>Compiler"]
        MLIR["MLIR<br>Dialects"]
        LLVM_D["LLVM<br>Dialect"]
    end
    
    subgraph "LLVM Backend"
        LLVM_IR["LLVM IR"]
        OPT["LLVM<br>Optimizations"]
        CODEGEN["Code<br>Generation"]
        MACHINE["Machine<br>Code"]
    end
    
    PMLC --> MLIR
    MLIR --> LLVM_D
    LLVM_D --> LLVM_IR
    LLVM_IR --> OPT
    OPT --> CODEGEN
    CODEGEN --> MACHINE
```

Sources: [cmake/third_party/llvm-project.cmake]()

The `cmake/third_party/llvm-project.cmake` file configures the integration with LLVM, setting up build parameters and dependencies.

## Summary

PlaidML's custom MLIR dialects form a coherent progression from high-level tensor operations to low-level code:

| Dialect | Level | Purpose | Lowered To |
|---------|-------|---------|------------|
| Tile | High | Represent tensor operations | PXA or Linalg |
| PXA | Mid | Parallel execution of affine operations | Affine |
| StdX | Mid-Low | Extensions to standard operations | LLVM |

These dialects enable a progressive lowering strategy that bridges the gap between high-level tensor operations and efficient machine code generation. They are a key part of PlaidML's ability to target multiple hardware backends while maintaining a unified high-level programming model.

For more detailed information about specific dialects, refer to their respective pages: [Tile Dialect](#3.1), [PXA Dialect](#3.2), and [StdX Dialect](#3.3).

---

