<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Canonicalization Passes · fetched 2026-11-17 -->

# Canonicalization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h](compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h)
- [compiler/include/byteir/Transforms/CanonicalizeExt.h](compiler/include/byteir/Transforms/CanonicalizeExt.h)
- [compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp](compiler/lib/Conversion/HloToCat/FuseHloToCat.cpp)
- [compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td](compiler/lib/Conversion/HloToCat/FuseHloToCatPattern.td)
- [compiler/lib/Dialect/Cat/IR/CatDialect.cpp](compiler/lib/Dialect/Cat/IR/CatDialect.cpp)
- [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp](compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp)
- [compiler/lib/Transforms/CanonicalizeExt.cpp](compiler/lib/Transforms/CanonicalizeExt.cpp)
- [compiler/numerical/hlo/canonicalize_ext.mlir](compiler/numerical/hlo/canonicalize_ext.mlir)
- [compiler/test/Conversion/HloToCat/fused_ops.mlir](compiler/test/Conversion/HloToCat/fused_ops.mlir)
- [compiler/test/Dialect/Transform/canonicalize.mlir](compiler/test/Dialect/Transform/canonicalize.mlir)
- [compiler/test/Transforms/CanonicalizeExt/deprecated.mlir](compiler/test/Transforms/CanonicalizeExt/deprecated.mlir)
- [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir](compiler/test/Transforms/CanonicalizeExt/elementwise.mlir)

</details>



## Overview

Canonicalization passes in ByteIR extend MLIR's standard canonicalization framework to simplify and optimize IR across multiple dialects. These passes apply algebraic simplifications, constant folding, and pattern-based rewrites to transform operations into their canonical (simplest) forms. Unlike standard MLIR canonicalization, ByteIR's canonicalization handles specialized patterns for MHLO operations, large constant folding, and cross-dialect optimizations that prepare IR for subsequent fusion and lowering passes.

For information about fusion-specific transformations, see [Fusion Passes](#4.3.1). For conversions between dialects, see [HloToCat Conversion](#4.3.3).

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:1-388](), [compiler/include/byteir/Transforms/CanonicalizeExt.h:1-73]()

## Pass Architecture

ByteIR provides two primary canonicalization passes that extend MLIR's built-in canonicalization with additional patterns:

```mermaid
graph TB
    subgraph "Pass Implementations"
        CEP["CanonicalizeExtPass<br/>(Full Canonicalization)"]
        GCP["GraphCanonicalizePass<br/>(Graph-Only Canonicalization)"]
    end
    
    subgraph "Pattern Sources"
        MLIR["MLIR Built-in Patterns<br/>dialect->getCanonicalizationPatterns()"]
        MHLO["MHLO Canonicalize Ext<br/>mhlo::getCanonicalizationExtPatterns()"]
        FUNC["Func Canonicalize Ext<br/>func::populateCanonicalizeExtPatterns()"]
        SHAPE["Shape Canonicalize Ext<br/>shape::populateCanonicalizeExtPatterns()"]
        TENSOR["Tensor Patterns<br/>tensor::populateFoldTensorEmptyPatterns()"]
        LINALG["Linalg Canonicalize Ext<br/>linalg::populateCanonicalizeExtPatterns()"]
        VECTOR["Vector Canonicalize Ext<br/>vector::populateCanonicalizeExtPatterns()"]
        ARITH["Arithmetic Patterns<br/>arith::foldMultiplyZeroPatterns()"]
        COND["Conditional Canonicalize<br/>populateCondCanonicalizePatterns()"]
    end
    
    subgraph "Configuration"
        CONFIG["GreedyRewriteConfig<br/>foldLimit<br/>blindFold<br/>maxIterations"]
    end
    
    CONFIG --> CEP
    CONFIG --> GCP
    
    MLIR --> CEP
    MHLO --> CEP
    FUNC --> CEP
    SHAPE --> CEP
    TENSOR --> CEP
    LINALG --> CEP
    VECTOR --> CEP
    ARITH --> CEP
    COND --> CEP
    
    MLIR --> GCP
    MHLO_ONLY["MHLO Patterns Only<br/>getCanonicalizationExtPatternsForTheDialectOnly()"]
    MHLO_ONLY --> GCP
    FUNC --> GCP
    SHAPE --> GCP
    TENSOR --> GCP
    VECTOR --> GCP
    ARITH --> GCP
```

**Diagram: Pass Architecture and Pattern Aggregation**

### CanonicalizeExtPass

The primary canonicalization pass that applies patterns across all loaded dialects. It includes:
- All MLIR built-in canonicalization patterns for loaded dialects
- ByteIR-specific extensions for MHLO, Linalg, Tensor, Vector, and other dialects
- Custom call dead code elimination (DCE) for `mhlo.custom_call` operations without side effects
- Configurable constant folding limits

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:193-272]()

### GraphCanonicalizePass

A specialized variant that applies only MHLO dialect-specific patterns, designed for graph-level optimizations without cross-dialect transformations. This pass is useful when the IR is primarily in MHLO dialect and you want to avoid triggering patterns from other dialects.

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:293-370]()

## Configuration Parameters

Both canonicalization passes accept the following configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `foldLimit` | `int64_t` | 0 | Maximum number of elements to fold in constant operations. 0 or negative means no limit |
| `blindFold` | `bool` | false | If true, folds constants regardless of size limits |
| `topDownProcessingEnabled` | `bool` | false | Process operations in top-down order vs bottom-up |
| `enableRegionSimplification` | `bool` | true | Enable simplification of region control flow |
| `maxIterations` | `int64_t` | 10 | Maximum greedy rewrite iterations |
| `disabledPatterns` | `ArrayRef<string>` | none | List of pattern labels to disable |
| `enabledPatterns` | `ArrayRef<string>` | none | If non-empty, only these patterns are enabled |

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:195-205](), [compiler/include/byteir/Transforms/CanonicalizeExt.h:48-68]()

## MHLO Canonicalization Patterns

The MHLO canonicalization extensions form the core of ByteIR's canonicalization strategy. These patterns are organized into several functional categories:

### Pattern Categories

```mermaid
graph LR
    subgraph "MHLO Pattern Categories"
        CONST["Constant Folding<br/>populateFoldLargeBinaryOpPatterns"]
        BROADCAST["Broadcast Simplification<br/>FoldBroadcastInDimConstWithBinary<br/>FoldBroadcastInDimReshape"]
        CONVERT["Convert Optimization<br/>populateConvertOpPattern<br/>EliminateRedundantConvertFromI1"]
        SLICE["Slice & Concat<br/>SimplifyAddInsertSlicesToInsertSlices<br/>SimplifyFullInsertSlicesToConcat<br/>FoldConcatWithContinuousSlices"]
        ZERO["Zero Folding<br/>FoldMultiplyZero"]
        DEPRECATED["Deprecated Ops<br/>populateCanonicalizeDeprecatedOpPattern"]
    end
    
    MHLO_PATTERNS["MHLO Canonicalization<br/>populateCanonicalizeExtPatterns()"]
    
    MHLO_PATTERNS --> CONST
    MHLO_PATTERNS --> BROADCAST
    MHLO_PATTERNS --> CONVERT
    MHLO_PATTERNS --> SLICE
    MHLO_PATTERNS --> ZERO
    MHLO_PATTERNS --> DEPRECATED
```

**Diagram: MHLO Pattern Organization**

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h:29-64]()

### Constant Folding Patterns

The constant folding patterns handle binary operations on large constant tensors. These patterns respect the `foldLimit` and `blindFold` configuration to prevent excessive memory consumption during compilation.

**Key Patterns:**
- `populateFoldLargeBinaryOpPatterns` - Folds binary operations (add, mul, div, etc.) on constant tensors
- Binary folder templates for various element types (integers, floats, APInt, APFloat)

**Example Transformation:**
```mlir
// Before
%0 = mhlo.constant dense<[0.0, 1.0]> : tensor<2xf32>
%1 = mhlo.constant dense<[1.0, 1.0]> : tensor<2xf32>
%2 = mhlo.add %0, %1 : tensor<2xf32>

// After
%2 = mhlo.constant dense<[1.0, 2.0]> : tensor<2xf32>
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:944-1003](), [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir:4-12]()

### Broadcast Simplification

Broadcast operations are simplified when their operands are constants or when they compose with reshape operations.

**Key Patterns:**
- `FoldBroadcastInDimConstWithBinary` - Folds broadcast_in_dim of constants with binary operations
- `FoldBroadcastInDimReshape` - Simplifies broadcast_in_dim(reshape(x)) to broadcast_in_dim(x) with adjusted dimensions

**Example Transformation:**
```mlir
// Before: broadcast_in_dim(reshape(x)) 
// Reduced broadcast_dimensions size after folding reshape

// Pattern checks:
// 1. Static shapes
// 2. Reshape reduces rank
// 3. Broadcast dimensions can be remapped
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:79-176]()

### Convert Operation Optimization

Redundant type conversions are eliminated, particularly chains of conversions from boolean types.

**Key Pattern:**
- `EliminateRedundantConvertFromI1` - Eliminates convert(convert(i1)->T1)->T2 to convert(i1)->T2

**Example Transformation:**
```mlir
// Before
%1 = mhlo.convert %arg0 : (tensor<12xi1>) -> tensor<12xf32>
%2 = mhlo.convert %1 : (tensor<12xf32>) -> tensor<12xi4>

// After
%2 = mhlo.convert %arg0 : (tensor<12xi1>) -> tensor<12xi4>
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:608-630](), [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir:14-21]()

### Slice and Concatenation Folding

Complex patterns involving tensor slices, insert slices, and concatenation operations are simplified.

**Key Patterns:**

1. **SimplifyAddInsertSlicesToInsertSlices** - Converts add of insert_slice chains into merged insert_slice chains when slices don't overlap and have zero destinations

2. **SimplifyFullInsertSlicesToConcat** - Converts chains of insert_slice operations that fully cover a tensor into a concatenate operation

3. **FoldConcatWithContinuousSlices** - Merges continuous slices from the same source in concatenate operations

**Detailed Algorithm for Insert Slice Chain Merging:**

```mermaid
graph TB
    START["Insert Slice Chain Detection"]
    
    CHECK_LEGAL["Check Legal Slice Properties:<br/>• Unit stride<br/>• Static offsets/sizes<br/>• Single-axis slicing"]
    
    BUILD_CHAIN["Build InsertedSliceChain:<br/>• Track axis<br/>• Track [begin, end] intervals<br/>• Store operations"]
    
    MERGE_CHECK["Merge Compatibility Check:<br/>• Same axis<br/>• Same init (for AddOp)<br/>• No overlapping intervals"]
    
    MERGE_INTERVALS["Merge Adjacent Intervals:<br/>if end1 == begin2:<br/>  [begin1, end2]"]
    
    REPLACE["Replace Operations:<br/>AddOp → Insert Slices<br/>or Full Coverage → Concat"]
    
    START --> CHECK_LEGAL
    CHECK_LEGAL --> BUILD_CHAIN
    BUILD_CHAIN --> MERGE_CHECK
    MERGE_CHECK --> MERGE_INTERVALS
    MERGE_INTERVALS --> REPLACE
```

**Diagram: Insert Slice Chain Simplification Algorithm**

**Example Transformation:**
```mlir
// Continuous slices get merged
%0 = "mhlo.slice"(%arg0) {start=[0,0], limit=[4,5]} 
%1 = "mhlo.slice"(%arg0) {start=[0,5], limit=[4,7]}
%2 = "mhlo.slice"(%arg0) {start=[0,7], limit=[4,11]}
%3 = "mhlo.concatenate"(%0, %1, %2) {dimension=1}

// After: Identity (returns %arg0 directly)
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:178-508](), [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:640-904]()

### Zero Multiplication Folding

Multiplication by zero is replaced with the zero constant, avoiding unnecessary computation.

**Key Pattern:**
- `FoldMultiplyZero` - Replaces multiply operations with zero constant when one operand is zero

**Example Transformation:**
```mlir
// Before
%c0 = mhlo.constant dense<0.0> : tensor<2x128x128xf32>
%1 = mhlo.multiply %arg0, %c0 : tensor<2x128x128xf32>

// After
%c0 = mhlo.constant dense<0.0> : tensor<2x128x128xf32>
// %1 is replaced by %c0
```

**Sources:** [compiler/lib/Dialect/mhlo/Transforms/CanonicalizeExt.cpp:906-941](), [compiler/test/Transforms/CanonicalizeExt/elementwise.mlir:72-79]()

### Deprecated Operation Canonicalization

Legacy MHLO operations are converted to their modern equivalents.

**Key Pattern:**
- Converts `mhlo.broadcast` to `mhlo.broadcast_in_dim` with appropriate dimension mapping

**Example Transformation:**
```mlir
// Before
%0 = "mhlo.broadcast"(%arg0) {broadcast_sizes = dense<[1, 2]> : tensor<2xi64>} 
  : (tensor<3xf32>) -> tensor<1x2x3xf32>

// After
%0 = "mhlo.broadcast_in_dim"(%arg0) {broadcast_dimensions = ...} 
  : (tensor<3xf32>) -> tensor<1x2x3xf32>
```

**Sources:** [compiler/test/Transforms/CanonicalizeExt/deprecated.mlir:1-10]()

## Cross-Dialect Patterns

Beyond MHLO, ByteIR's canonicalization includes patterns for several other dialects:

### Func Dialect Patterns

**Pattern:** `removeEmptyFuncCall` - Removes function calls with no arguments and no return values when the function body is empty.

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:42-60]()

### Shape Dialect Patterns

**Pattern:** `foldShapeBroadcast` - Simplifies `shape.broadcast` operations by computing broadcast shapes at compile time when inputs are constants or `shape.shape_of` operations with static shapes.

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:64-134]()

### Arithmetic Dialect Patterns

**Patterns:** Fold multiply-by-zero for arithmetic operations:
- `arith.mulf` with zero operand
- `arith.muli` with zero operand  
- `arith.mulsi_extended` with zero operand
- `arith.mului_extended` with zero operand

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:137-189]()

### Tensor and Linalg Patterns

Referenced but implemented in separate modules:
- `tensor::populateFoldTensorEmptyPatterns` - Folds empty tensor operations
- `tensor::populateCanonicalizeExtPatterns` - Tensor-specific canonicalization
- `linalg::populateCanonicalizeExtPatterns` - Linalg-specific canonicalization

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:220-227]()

## Custom Call Dead Code Elimination

Both canonicalization passes include special logic for eliminating dead `mhlo.custom_call` operations that have no side effects. This is necessary because custom calls are not subject to standard DCE unless explicitly handled.

**Algorithm:**
1. Walk all operations in pre-order
2. Check if operation is unused (`use_empty()`)
3. If trivially dead (`wouldOpBeTriviallyDead()`), erase it
4. Special case: If `mhlo.custom_call` with `has_side_effect=false`, erase it

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:245-261]()

## API Reference

### Pass Creation Functions

```cpp
// Create default canonicalize-ext pass
std::unique_ptr<Pass> createCanonicalizeExtPass(
    int64_t foldLimit = 0, 
    bool blindFold = false);

// Create with full configuration
std::unique_ptr<Pass> createCanonicalizeExtPass(
    const GreedyRewriteConfig &config,
    int64_t foldLimit = 0, 
    bool blindFold = false,
    ArrayRef<std::string> disabledPatterns = std::nullopt,
    ArrayRef<std::string> enabledPatterns = std::nullopt);

// Graph-level canonicalization variants
std::unique_ptr<Pass> createGraphCanonicalizePass(
    int64_t foldLimit = 0, 
    bool blindFold = false);
```

**Sources:** [compiler/include/byteir/Transforms/CanonicalizeExt.h:46-68]()

### Pattern Population Functions

```cpp
// MHLO patterns
void populateCanonicalizeExtPatterns(
    RewritePatternSet &patterns,
    MLIRContext *context,
    int64_t foldLimit = 0,
    bool blindFold = false);

void getCanonicalizationExtPatterns(
    RewritePatternSet &results,
    MLIRContext *context, 
    int64_t foldLimit = 0,
    bool blindFold = false);

// Cross-dialect patterns
void func::populateCanonicalizeExtPatterns(RewritePatternSet &patterns);
void shape::populateCanonicalizeExtPatterns(RewritePatternSet &patterns);
void arith::foldMultiplyZeroPatterns(RewritePatternSet &patterns);
void populateFoldMultiplyZeroPatterns(RewritePatternSet &patterns);
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/CanonicalizeExt.h:45-64](), [compiler/include/byteir/Transforms/CanonicalizeExt.h:27-44]()

## Integration with Compilation Pipeline

Canonicalization passes are applied at multiple stages of the ByteIR compilation pipeline:

```mermaid
graph TB
    INPUT["Input IR<br/>(StableHLO/MHLO)"]
    
    GRAPH_OPT["hlo-graph-opt<br/>Initial Canonicalization"]
    
    FUSION["hlo-fusion-opt<br/>Fusion + Canonicalization"]
    
    CAT_LOWER["HloToCat Conversion"]
    
    TENSOR_OPT["linalg-tensor-opt<br/>Canonicalization"]
    
    BUFFERIZE["byteir-bufferize-opt"]
    
    MEMREF_OPT["linalg-memref-opt<br/>Canonicalization"]
    
    BYRE["byre-opt<br/>Final Canonicalization"]
    
    INPUT --> GRAPH_OPT
    GRAPH_OPT --> FUSION
    FUSION --> CAT_LOWER
    CAT_LOWER --> TENSOR_OPT
    TENSOR_OPT --> BUFFERIZE
    BUFFERIZE --> MEMREF_OPT
    MEMREF_OPT --> BYRE
    
    CANON1["canonicalize-ext"]
    CANON2["graph-canonicalize"]
    CANON3["canonicalize-ext"]
    CANON4["canonicalize-ext"]
    
    GRAPH_OPT -.-> CANON2
    FUSION -.-> CANON1
    TENSOR_OPT -.-> CANON1
    BYRE -.-> CANON3
```

**Diagram: Canonicalization in Compilation Pipeline**

Canonicalization is typically interleaved with other optimization passes:
1. **After frontend conversion** - Clean up IR from frontend compilers
2. **Between fusion passes** - Simplify IR to enable more fusion opportunities
3. **After dialect conversions** - Canonicalize newly-created operations
4. **Before serialization** - Final cleanup for Byre dialect

**Sources:** Based on [Diagram 3](#) from architecture overview

## Usage Examples

### Command-Line Usage

```bash
# Basic canonicalization
byteir-opt input.mlir -canonicalize-ext

# With fold limit (max 1000 elements)
byteir-opt input.mlir -canonicalize-ext="fold-limit=1000"

# Blind folding (no size limit)
byteir-opt input.mlir -canonicalize-ext="blind-fold=true"

# Graph-level only
byteir-opt input.mlir -graph-canonicalize

# With specific patterns disabled
byteir-opt input.mlir -canonicalize-ext="disabled-patterns=pattern1,pattern2"
```

### Programmatic Usage

```cpp
// Create pass manager
PassManager pm(context);

// Add canonicalize-ext pass
pm.addPass(createCanonicalizeExtPass(
    /*foldLimit=*/0, 
    /*blindFold=*/false));

// Or with full configuration
GreedyRewriteConfig config;
config.maxIterations = 20;
config.useTopDownTraversal = true;

pm.addPass(createCanonicalizeExtPass(
    config,
    /*foldLimit=*/1000,
    /*blindFold=*/false,
    /*disabledPatterns=*/{"pattern1"},
    /*enabledPatterns=*/{}));

// Run on module
if (failed(pm.run(module))) {
    return failure();
}
```

### Transform Dialect Usage

Canonicalization can also be invoked through the Transform dialect:

```mlir
transform.sequence failures(propagate) {
^bb1(%arg1: !pdl.operation):
  // Canonicalize entire module
  canonicalize
}

// Or canonicalize specific operations
transform.sequence failures(propagate) {
^bb0(%arg0: !pdl.operation):
  %0 = transform.structured.match attributes{"__target__"} in %arg0
  %1 = transform.canonicalize(%0 : !pdl.operation) -> !pdl.operation
}
```

**Sources:** [compiler/test/Dialect/Transform/canonicalize.mlir:1-131]()

## Pattern Priority and Ordering

The canonicalization pass applies patterns using MLIR's greedy pattern rewriter, which means:

1. **No guaranteed order** - Patterns are applied opportunistically as they match
2. **Fixed-point iteration** - Continues until no more patterns apply or max iterations reached
3. **Local optimum** - May not find global optimum, but converges quickly
4. **Pattern composition** - One pattern's output may enable another pattern

The `topDownProcessingEnabled` option controls traversal order:
- **Bottom-up (default)** - Processes leaf operations first, working up the tree
- **Top-down** - Processes root operations first, working down the tree

**Sources:** [compiler/lib/Transforms/CanonicalizeExt.cpp:263-267]()

---

