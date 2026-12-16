<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Memory Optimizations · fetched 2026-11-17 -->

# Memory Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/MemRef/Transforms/RemoveCopy.h](compiler/include/byteir/Dialect/MemRef/Transforms/RemoveCopy.h)
- [compiler/include/byteir/Dialect/MemRef/Utils/MemEffect.h](compiler/include/byteir/Dialect/MemRef/Utils/MemEffect.h)
- [compiler/include/byteir/Dialect/MemRef/Utils/Ops.h](compiler/include/byteir/Dialect/MemRef/Utils/Ops.h)
- [compiler/include/byteir/Target/PTX/ToPTX.h](compiler/include/byteir/Target/PTX/ToPTX.h)
- [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp](compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp)
- [compiler/lib/Dialect/MemRef/Utils/MemEffect.cpp](compiler/lib/Dialect/MemRef/Utils/MemEffect.cpp)
- [compiler/test/Dialect/MemRef/removeCopy.mlir](compiler/test/Dialect/MemRef/removeCopy.mlir)

</details>



## Purpose and Scope

This page documents the memory optimization infrastructure in ByteIR, focusing on MemRef-level transformations that eliminate redundant memory operations and reduce memory traffic. The primary component is the RemoveCopy pass, which eliminates unnecessary `memref.copy` operations through alias analysis and memory effect tracking.

For higher-level optimization strategies including fusion, see [Optimization Passes](#4.3). For bufferization (tensor-to-memref conversion), see [Compilation Pipeline](#4.1).

---

## Overview

ByteIR's memory optimizations operate on the MemRef dialect after bufferization. The optimization framework consists of:

1. **RemoveCopy Pass**: Eliminates redundant `memref.copy` operations
2. **Memory Effect Analysis**: Tracks read/write operations on memory
3. **Alias Analysis**: Identifies values that reference the same memory
4. **Compatibility Checking**: Ensures type-safe memory reuse

These optimizations are critical for reducing memory allocation overhead and copy operations in tiled and fused computations.

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:1-459]()

---

## RemoveCopy Pass

### Purpose and Mechanism

The `RemoveCopyPass` eliminates `memref.copy` operations by replacing allocations with their copy sources or targets when semantically safe. This optimization is particularly effective after loop tiling, where copies are introduced to handle partial tiles and iteration arguments.

```mermaid
graph TB
    subgraph "Copy Pattern"
        A["memref.alloc<br/>%src = alloc()"]
        B["Compute on %src"]
        C["memref.alloc<br/>%target = alloc()"]
        D["memref.copy<br/>%src → %target"]
        E["Use %target"]
        
        A --> B
        B --> D
        C --> D
        D --> E
    end
    
    subgraph "Optimized Pattern"
        A2["memref.alloc<br/>%src = alloc()"]
        B2["Compute on %src"]
        E2["Use %src directly"]
        
        A2 --> B2
        B2 --> E2
    end
    
    A -.eliminate copy.-> A2
    C -.eliminate alloc.-> A2
    D -.-> E2
```

**RemoveCopy Optimization Strategy**

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:147-407]()

### Key Implementation Classes

| Class/Function | Purpose | Location |
|----------------|---------|----------|
| `RemoveCopyPass` | Pass driver for copy elimination | [RemoveCopy.cpp:409-446]() |
| `RemoveCopyPattern` | Pattern rewriter for `memref.copy` | [RemoveCopy.cpp:147-407]() |
| `anyIncompatibleUse` | Checks if uses prevent replacement | [RemoveCopy.cpp:44-54]() |
| `anyIncompatibleUseWithCast` | Checks if casting enables replacement | [RemoveCopy.cpp:110-123]() |
| `replaceUsesAndPropagateType` | Replaces uses and propagates through subviews | [RemoveCopy.cpp:60-106]() |

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:147-459](), [compiler/include/byteir/Dialect/MemRef/Transforms/RemoveCopy.h:1-40]()

### Copy Elimination Conditions

The `RemoveCopyPattern` eliminates a copy `memref.copy %src, %target` when all of the following conditions are satisfied:

```mermaid
graph TD
    START["memref.copy %src, %target"]
    
    C1{"Source == Target?"}
    C2{"Different<br/>Memory Spaces?"}
    C3{"RAW Hazards?"}
    C4{"Global Constant<br/>Source?"}
    C5{"Target is AllocOp?"}
    C6{"Source Dominates<br/>Target Alloc?"}
    C7{"Compatible Uses?"}
    C8{"Can Cast to<br/>Compatible?"}
    
    SUCCESS["✓ Eliminate Copy<br/>Replace Target with Source"]
    C9{"Source is AllocOp?"}
    C10{"Target Dominates<br/>Source Alloc?"}
    C11{"Compatible Uses?"}
    SUCCESS2["✓ Eliminate Copy<br/>Replace Source with Target"]
    
    C12{"Target is<br/>BlockArgument?"}
    C13{"Source is Reshape<br/>of Alloc?"}
    SUCCESS3["✓ Eliminate Copy<br/>Reshape Target"]
    
    FAIL["✗ Cannot Eliminate"]
    
    START --> C1
    C1 -->|Yes| FAIL
    C1 -->|No| C2
    C2 -->|Yes| FAIL
    C2 -->|No| C3
    C3 -->|Yes| FAIL
    C3 -->|No| C4
    C4 -->|Yes| FAIL
    C4 -->|No| C5
    
    C5 -->|Yes| C6
    C6 -->|No| FAIL
    C6 -->|Yes| C7
    C7 -->|Yes| SUCCESS
    C7 -->|No| C8
    C8 -->|Yes| SUCCESS
    C8 -->|No| C9
    
    C5 -->|No| C9
    C9 -->|Yes| C10
    C10 -->|No| FAIL
    C10 -->|Yes| C11
    C11 -->|Yes| SUCCESS2
    C11 -->|No| C12
    
    C9 -->|No| C12
    C12 -->|Yes| C13
    C13 -->|Yes| SUCCESS3
    C13 -->|No| FAIL
```

**Copy Elimination Decision Tree**

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:154-401]()

#### Condition Details

1. **Memory Space Compatibility** ([RemoveCopy.cpp:186-190]()): Source and target must be in the same memory space (e.g., both GPU or both CPU).

2. **Read-After-Write (RAW) Hazards** ([RemoveCopy.cpp:213-243]()): The pattern checks six potential RAW hazards:
   - Source reads before copy vs. target writes before copy
   - Target reads before copy vs. source writes before copy
   - Source reads after copy vs. target writes after copy
   - Target reads after copy vs. source writes after copy
   - Source reads after copy vs. target writes before copy

3. **Dominance** ([RemoveCopy.cpp:270-274](), [343-347]()): For replacement, the replacement value must properly dominate the allocation being replaced.

4. **Use Compatibility** ([RemoveCopy.cpp:44-54](), [110-123]()): Operations like `memref.collapse_shape`, `memref.expand_shape`, `func.call`, and Byre operations require type compatibility.

5. **Global Constants** ([RemoveCopy.cpp:245-258]()): Copies from global constant memory cannot be eliminated by replacing the constant.

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:154-401]()

### Type Casting and Byre Alias

When types are incompatible but both source and target are contiguous row-major, the pass can insert cast operations:

- **`memref.reinterpret_cast`** ([RemoveCopy.cpp:314-318]()): Used when source has no offset
- **`byre.alias`** ([RemoveCopy.cpp:319-326]()): Used when source has offset (only in Byre entry functions)

The `enableByreAlias` flag is determined by checking for the `byre.entry_point` attribute on the function ([RemoveCopy.cpp:415-419]()).

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:276-334]()

### Subview Propagation

When replacing an allocation that has subview uses, the pass recursively creates new subviews from the replacement value:

```mermaid
graph LR
    subgraph "Before"
        A1["alloc() → %old"]
        B1["subview %old → %sub1"]
        C1["use %sub1"]
        D1["subview %old → %sub2"]
        E1["use %sub2"]
        
        A1 --> B1
        B1 --> C1
        A1 --> D1
        D1 --> E1
    end
    
    subgraph "After"
        A2["%new (replacement)"]
        B2["subview %new → %sub1'"]
        C2["use %sub1'"]
        D2["subview %new → %sub2'"]
        E2["use %sub2'"]
        
        A2 --> B2
        B2 --> C2
        A2 --> D2
        D2 --> E2
    end
    
    A1 -.replace.-> A2
```

**Subview Propagation Pattern**

The `replaceUsesAndPropagateType` function ([RemoveCopy.cpp:60-106]()) handles this recursively by:
1. Identifying subview uses of the old operation
2. Creating new subviews with inferred types from the replacement value
3. Recursively applying the same logic to nested subviews
4. Replacing non-subview uses directly

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:60-106]()

### Example Transformations

The test file demonstrates several scenarios:

#### Tiled Matrix Multiplication

Original:
```mlir
%alloc = memref.alloc() : memref<4x8xf32>
memref.copy %alloc_3, %alloc_4 : memref<4x8xf32> to memref<4x8xf32>
linalg.matmul ins(%alloc_0, %alloc_2) outs(%alloc_4)
%alloc_5 = memref.alloc() : memref<1024x512xf32>
memref.copy %arg7, %alloc_5 : memref<1024x512xf32>
%subview = memref.subview %alloc_5[...] : memref<1024x512xf32> to memref<4x8xf32, ...>
memref.copy %alloc_4, %subview : memref<4x8xf32> to memref<4x8xf32, ...>
```

After RemoveCopy (all copies eliminated):
```mlir
// Copies removed, direct computation on result buffers
```

Sources: [compiler/test/Dialect/MemRef/removeCopy.mlir:68-110]()

#### Reshape Chain Elimination

For copies involving reshape operations (collapse/expand_shape), the pass can eliminate the copy by reshaping the function argument:

```mlir
// Before
%srcAlloc = memref.alloc()
%collapsed = memref.collapse_shape %srcAlloc [...]
memref.copy %collapsed, %arg0 : ... to memref<90xf32>

// After
%reshaped_arg = memref.expand_shape %arg0 [...]
// Use %reshaped_arg instead of %srcAlloc
```

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:355-399](), [compiler/test/Dialect/MemRef/removeCopy.mlir:275-283]()

---

## Memory Effect Analysis

### Infrastructure

The memory effect analysis infrastructure provides utilities for tracking read and write operations on memory values. This is essential for determining when copies can be safely eliminated.

```mermaid
graph TB
    subgraph "Memory Effect Data Structures"
        A["OpMemEffect"]
        B["reads: SmallVector<Operation*>"]
        C["writes: SmallVector<Operation*>"]
        
        A --> B
        A --> C
        
        D["OpMemEffectOrder"]
        E["before: OpMemEffect"]
        F["after: OpMemEffect"]
        
        D --> E
        D --> F
    end
    
    subgraph "Analysis Functions"
        G["maybeOpOperandRead"]
        H["maybeOpOperandWrite"]
        I["getAllAlias"]
        J["getMemEffects"]
    end
    
    K["MemoryEffectOpInterface"]
    L["AliasAnalysis"]
    
    G --> K
    H --> K
    I --> L
    J --> G
    J --> H
    J --> I
```

**Memory Effect Analysis Components**

Sources: [compiler/include/byteir/Dialect/MemRef/Utils/MemEffect.h:1-61]()

### Core Analysis Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `maybeOpOperandRead` | Checks if operand is potentially read | `bool` |
| `maybeOpOperandWrite` | Checks if operand is potentially written | `bool` |
| `getAllAlias` | Collects all aliases of operands | Fills `SmallVector<SmallVector<Value>>` |
| `getMemEffects` | Analyzes effects before/after pivot | Fills `SmallVector<OpMemEffectOrder>` |

Sources: [compiler/include/byteir/Dialect/MemRef/Utils/MemEffect.h:30-57]()

### Effect Detection

The `maybeOpOperandWrite` and `maybeOpOperandRead` functions ([MemEffect.cpp:27-43]()) query the `MemoryEffectOpInterface` to determine if an operand has read or write effects. If the operation doesn't implement the interface, the functions conservatively return `true`.

```cpp
bool maybeOpOperandWrite(OpOperand &opOperand) {
  if (auto memEffect = dyn_cast<MemoryEffectOpInterface>(opOperand.getOwner())) {
    return memEffect.getEffectOnValue<MemoryEffects::Write>(opOperand.get())
        .has_value();
  }
  return true; // Conservative: assume write if unknown
}
```

Sources: [compiler/lib/Dialect/MemRef/Utils/MemEffect.cpp:27-43]()

### Effect Ordering

The `getMemEffects` function ([MemEffect.cpp:73-101]()) partitions memory effects relative to a pivot operation:

```mermaid
graph LR
    subgraph "Timeline"
        A["Operations<br/>Before Pivot"]
        B["Pivot<br/>Operation"]
        C["Operations<br/>After Pivot"]
    end
    
    subgraph "Effect Categories"
        D["before.reads"]
        E["before.writes"]
        F["after.reads"]
        G["after.writes"]
    end
    
    A --> D
    A --> E
    C --> F
    C --> G
    
    D --> H["OpMemEffectOrder[i]"]
    E --> H
    F --> H
    G --> H
```

**Memory Effect Temporal Partitioning**

The function takes:
- `aliases`: Collections of aliased values for each operand
- `opToIdx`: Mapping from operations to their execution order index
- `pivot`: Index of the pivot operation (e.g., the copy being analyzed)
- `hasReadEffect`, `hasWriteEffect`: Custom predicates for detecting effects

Sources: [compiler/lib/Dialect/MemRef/Utils/MemEffect.cpp:73-101]()

---

## Alias Analysis

### Alias Collection

The `getAllAlias` function ([MemEffect.cpp:45-71]()) uses MLIR's `AliasAnalysis` to collect all operations that produce aliased values:

```mermaid
graph TB
    subgraph "Collected Alias Operations"
        A["memref.get_global"]
        B["memref.alloc"]
        C["memref.subview"]
        D["memref.collapse_shape"]
        E["memref.expand_shape"]
    end
    
    F["AliasAnalysis::alias()"]
    G["Must Alias Check"]
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H["aliases[operand_index]"]
```

**Alias Collection Strategy**

The function walks the block containing the operation and checks each relevant operation's result against the operands using `AliasAnalysis::alias().isMust()`.

#### Overlapping Subview Filtering

When `skipNonOverlapedSubviews` is true, the function applies additional filtering using `doSubViewsConservativelyNotOverlap` ([MemEffect.cpp:54-64]()) to exclude subviews that are guaranteed not to overlap, reducing false dependencies.

Sources: [compiler/lib/Dialect/MemRef/Utils/MemEffect.cpp:45-71]()

### Subview Overlap Detection

The `doSubViewsConservativelyNotOverlap` function conservatively determines if two subviews don't overlap. A return value of `true` guarantees non-overlap, while `false` means overlap is possible or unknown.

Sources: [compiler/include/byteir/Dialect/MemRef/Utils/Ops.h:27-33]()

---

## Integration with Compilation Pipeline

### Pass Configuration

The `RemoveCopyPass` is created via `createRemoveCopyPass()` ([RemoveCopy.cpp:456-458]()) and runs on `func::FuncOp` operations. The pass integrates with:

1. **Canonicalization Patterns** ([RemoveCopy.cpp:428-430]()): `memref.alloc`, `memref.copy`, and `memref.subview` canonicalization patterns
2. **SubView Composition** ([RemoveCopy.cpp:434]()): `memref::populateComposeSubViewPatterns` to simplify subview chains
3. **Greedy Rewriter** ([RemoveCopy.cpp:439-443]()): Top-down traversal with max 20 iterations

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:409-459]()

### Pipeline Position

```mermaid
graph LR
    A["linalg-tensor-opt<br/>(Tiling)"]
    B["byteir-bufferize-opt<br/>(Tensor → MemRef)"]
    C["linalg-memref-opt"]
    D["remove-copy<br/>(This Pass)"]
    E["cse<br/>(Common Subexpression)"]
    F["canonicalize-ext"]
    G["byre-tensor-opt"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

**RemoveCopy in Compilation Pipeline**

The RemoveCopy pass typically runs after bufferization and before Byre lowering, as part of the `linalg-memref-opt` pipeline. This placement allows it to:
- Eliminate copies introduced by bufferization
- Remove redundant copies from tiling transformations
- Prepare cleaner IR for backend code generation

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:409-459]()

### Byre Entry Point Handling

Functions with the `byre.entry_point` attribute receive special treatment ([RemoveCopy.cpp:415-425]()):
- `enableByreAlias` is set to `true`
- Allows using `byre.alias` operations for offset handling
- Enables more aggressive copy elimination for entry functions

This is critical because entry functions in Byre represent the top-level computation and benefit most from memory optimization.

Sources: [compiler/lib/Dialect/MemRef/Transforms/RemoveCopy.cpp:409-459]()

---

## API Summary

### Pass Creation

```cpp
// Create the RemoveCopy pass
std::unique_ptr<OperationPass<func::FuncOp>> mlir::createRemoveCopyPass();

// Populate patterns for use in custom passes
void mlir::populateRemoveCopyAfterBufferizationPattern(
    RewritePatternSet &patterns,
    DominanceInfo &domInfo,
    bool enableByreAlias);
```

Sources: [compiler/include/byteir/Dialect/MemRef/Transforms/RemoveCopy.h:32-36]()

### Memory Effect Utilities

```cpp
// Check if operand has write effect
bool mlir::maybeOpOperandWrite(OpOperand &opOperand);

// Check if operand has read effect  
bool mlir::maybeOpOperandRead(OpOperand &opOperand);

// Collect all aliases of operation's operands
void mlir::getAllAlias(
    Operation *op,
    SmallVectorImpl<SmallVector<Value>> &aliases,
    bool skipNonOverlapedSubviews = false);

// Analyze memory effects relative to a pivot operation
void mlir::getMemEffects(
    SmallVectorImpl<OpMemEffectOrder> &memEffects,
    ArrayRef<SmallVector<Value>> aliases,
    DenseMap<Operation *, unsigned> &opToIdx,
    unsigned pivot,
    const OperandMemEffectFn &hasReadEffect = maybeOpOperandRead,
    const OperandMemEffectFn &hasWriteEffect = maybeOpOperandWrite);
```

Sources: [compiler/include/byteir/Dialect/MemRef/Utils/MemEffect.h:44-56]()

---

## Performance Impact

Memory optimizations significantly impact compiled code performance:

1. **Reduced Memory Traffic**: Eliminating copies reduces data movement between memory levels
2. **Lower Memory Pressure**: Fewer allocations reduce memory footprint and allocation overhead  
3. **Improved Cache Utilization**: Reusing buffers improves cache locality
4. **Simplified Control Flow**: Removing allocations and copies simplifies generated code

The RemoveCopy pass is particularly effective on tiled code, where it can eliminate O(iterations) copies by reusing loop-carried buffers.

Sources: [compiler/test/Dialect/MemRef/removeCopy.mlir:1-469]()

---

