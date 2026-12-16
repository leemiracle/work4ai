<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 6 Optimization and Transformation · fetched 2026-11-17 -->

# Optimization and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build_tools/github_actions/ci_build_docs.sh](build_tools/github_actions/ci_build_docs.sh)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/generated/stablehlo_optimization_passes.md](docs/generated/stablehlo_optimization_passes.md)
- [docs/generated/stablehlo_passes.md](docs/generated/stablehlo_passes.md)
- [stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir](stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir)
- [stablehlo/tools/StablehloOptMain.cpp](stablehlo/tools/StablehloOptMain.cpp)
- [stablehlo/transforms/CMakeLists.txt](stablehlo/transforms/CMakeLists.txt)
- [stablehlo/transforms/Passes.h](stablehlo/transforms/Passes.h)
- [stablehlo/transforms/Passes.td](stablehlo/transforms/Passes.td)
- [stablehlo/transforms/StablehloCanonicalizeDynamism.cpp](stablehlo/transforms/StablehloCanonicalizeDynamism.cpp)
- [stablehlo/transforms/StablehloRefineShapes.cpp](stablehlo/transforms/StablehloRefineShapes.cpp)
- [stablehlo/transforms/optimization/Passes.h](stablehlo/transforms/optimization/Passes.h)
- [stablehlo/transforms/optimization/Passes.td](stablehlo/transforms/optimization/Passes.td)
- [stablehlo/transforms/optimization/StablehloAggressiveFolder.cpp](stablehlo/transforms/optimization/StablehloAggressiveFolder.cpp)
- [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp](stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp)
- [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td](stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td)
- [stablehlo/transforms/optimization/StablehloTargetIndependentOptimization.cpp](stablehlo/transforms/optimization/StablehloTargetIndependentOptimization.cpp)

</details>



This page provides an overview of StableHLO's optimization and transformation infrastructure, which is responsible for optimizing StableHLO programs through various passes and rewrite patterns. The optimization passes range from shape refinement to aggressive constant folding and algebraic simplifications.

For information about the pass infrastructure itself, see [Pass Infrastructure](#6.1). For details on specific optimizations like shape refinement and aggressive simplification, see [Shape Refinement](#6.2) and [Aggressive Simplification](#6.3) respectively.

## Architecture Overview

StableHLO's optimization and transformation system is built on MLIR's pass infrastructure, with a collection of passes that can be run individually or as part of pipelines. The system includes specialized passes for different optimization goals, pattern-based rewrites, and utilities for building custom optimization pipelines.

```mermaid
flowchart TD
    subgraph "Optimization Pipeline"
        input["StableHLO Program"] --> refineArgs["Argument\nRefinement"]
        refineArgs --> refineShapes["Shape\nRefinement"]
        refineShapes --> canonDynamism["Canonicalize\nDynamism"]
        canonDynamism --> targetIndependent["Target-Independent\nOptimization"]
        targetIndependent --> output["Optimized\nStableHLO Program"]
    end

    subgraph "Target-Independent Optimization"
        folding["Aggressive\nFolding"] --- canonicalization["Aggressive\nSimplification"]
    end
    
    targetIndependent -.- folding
```

Sources: [stablehlo/transforms/Passes.h:145-181](), [stablehlo/transforms/optimization/Passes.h:32-61]()

## Core Optimization Passes

StableHLO provides several core optimization passes that address different aspects of program optimization:

| Pass | Purpose | Configuration Options |
|------|---------|----------------------|
| `stablehlo-refine-arguments` | Refines the argument shapes of the main function | `--types`: List of refined types |
| `stablehlo-refine-shapes` | Propagates shape information across a program | None |
| `stablehlo-canonicalize-dynamism` | Converts dynamic ops to static equivalents when possible | None |
| `stablehlo-aggressive-simplification` | Applies pattern-based rewrites for algebraic simplifications | `--fold-op-element-limit`: Maximum elements to fold |
| `stablehlo-aggressive-folder` | Performs constant folding on operations | `--fold-op-element-limit`, `--fold-float` |
| `stablehlo-target-independent-optimization` | Combines canonicalization and folding patterns | `--fold-op-element-limit`, `--fold-float` |

Sources: [stablehlo/transforms/Passes.td:334-365](), [stablehlo/transforms/optimization/Passes.td:60-190]()

### Shape Refinement

Shape refinement is a key optimization for dynamically-shaped StableHLO programs. The shape refinement passes specialize dynamically-shaped programs to static shapes when possible, making them more amenable to further optimizations and execution on various backends.

The shape refinement process typically involves:
1. Refining function argument types
2. Propagating the refined shapes through the program
3. Replacing dynamic operations with static equivalents

For more details, see [Shape Refinement](#6.2).

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:62-153](), [stablehlo/transforms/Passes.td:367-412]()

### Aggressive Simplification and Folding

StableHLO provides powerful simplification and folding passes that apply a wide range of optimizations including constant folding, algebraic simplifications, and redundant operation elimination. These passes transform the program into a more efficient form while preserving semantics.

Examples of simplifications:
- Removing identity operations (e.g., `add(X, 0) -> X`)
- Canonicalizing operation ordering (e.g., `add(cst, X) -> add(X, cst)`)
- Folding broadcast operations when possible
- Optimizing compare operations

For more details, see [Aggressive Simplification](#6.3).

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:55-200](), [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:53-203]()

## Pattern-Based Transformations

Many StableHLO optimizations are implemented using pattern-based transformations. These patterns define source and target operation patterns, with conditions under which the transformation can be applied.

```mermaid
flowchart TD
    subgraph "Pattern System"
        pattern["Pattern Definition"] --> matcher["Operation Matcher"]
        matcher --> checker["Condition Checker"]
        checker --> transformer["Operation Transformer"]
        transformer --> result["Rewritten Operation"]
    end

    subgraph "Pattern Examples"
        style addZero fill:#f5f5f5,stroke:#333
        style constFolding fill:#f5f5f5,stroke:#333
        style broadcastOpt fill:#f5f5f5,stroke:#333
        
        addZero["add(X, 0) → X"] 
        constFolding["constant(1) + constant(2) → constant(3)"]
        broadcastOpt["broadcast_in_dim(X, [iota]) → X"]
    end
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:100-302](), [stablehlo/transforms/optimization/StablehloAggressiveFolder.cpp:60-138]()

### Transformation Patterns Categorization

StableHLO's patterns can be broadly categorized into:

1. **Algebraic Simplifications**: Simplify operations based on algebraic properties
   - `add(X, 0) -> X`
   - `multiply(X, 1) -> X`
   - `and(X, 1) -> X`

2. **Broadcast Optimizations**: Optimize broadcasting operations
   - `broadcast_in_dim(X, [iota...]) -> X`
   - `broadcast_in_dim(X, [sorted...]) -> reshape(X, [sorted...])`

3. **Canonicalization Patterns**: Standardize operation forms
   - `and(cst, X) -> and(X, cst)`
   - `compare(cst, X, comparator) -> compare(X, cst, inv(comparator))`

4. **Dynamic-to-Static Conversions**: Convert dynamic operations to static equivalents
   - `dynamic_slice(X, begin, slice_sizes) -> slice(X, begin, slice_sizes)`
   - `dynamic_gather(x, constant(slice_sizes)) -> gather(x, slice_sizes)`

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:134-262](), [stablehlo/transforms/StablehloCanonicalizeDynamism.cpp:47-104]()

## Composing Optimization Pipelines

StableHLO allows composing multiple optimization passes into pipelines for more comprehensive optimizations. Two key predefined pipelines are:

1. `stablehlo-deserialize`: Converts portable artifacts to StableHLO programs
2. `stablehlo-remove-dynamism`: Specializes dynamically-shaped programs to static shapes

Custom pipelines can be created programmatically using the C++ API:

```cpp
void createCustomPipeline(OpPassManager &pm) {
  pm.addPass(createStablehloRefineArgumentsPass(refinedTypes));
  pm.addPass(createStablehloRefineShapesPass());
  pm.addPass(createStablehloCanonicalizeDynamismPass());
  pm.addPass(createStablehloTargetIndependentOptimizationPass());
}
```

Sources: [stablehlo/transforms/Passes.h:159-181](), [stablehlo/transforms/Passes.h:111-125]()

## Pass Execution and Command-Line Tools

StableHLO provides the `stablehlo-opt` command-line tool for running optimization passes:

```bash
stablehlo-opt input.mlir --stablehlo-refine-shapes --stablehlo-target-independent-optimization
```

Pass configurations can be specified through command-line options:

```bash
stablehlo-opt input.mlir --stablehlo-aggressive-folder="fold-op-element-limit=1024" --fold-float=false
```

Sources: [stablehlo/tools/StablehloOptMain.cpp:31-50]()

## Integration with the Overall Compilation Flow

The optimization and transformation infrastructure integrates with the overall StableHLO compilation flow:

```mermaid
flowchart LR
    subgraph "Machine Learning Framework"
        mlModel["ML Model\n(TensorFlow, JAX, PyTorch)"]
    end

    subgraph "StableHLO"
        direction TB
        importExport["Import/Export"]
        optimization["Optimization &\nTransformation"]
        serialization["Serialization"]
    end

    subgraph "Target Backends"
        direction TB
        targetDialects["Target Dialects\n(TOSA, Linalg)"]
        compilers["ML Compilers\n(XLA, IREE)"]
    end

    mlModel --> importExport
    importExport --> optimization
    optimization --> serialization
    optimization --> targetDialects
    serialization --> compilers
    targetDialects --> compilers
```

Sources: [stablehlo/transforms/Passes.h:159-181](), [BUILD.bazel:35-56]()

## Summary

StableHLO's optimization and transformation infrastructure provides a comprehensive set of passes and patterns for optimizing StableHLO programs. The infrastructure is designed to be flexible, allowing passes to be run individually or composed into pipelines for different optimization goals. Key optimization categories include shape refinement, aggressive simplification, and canonicalization.

For more details on specific aspects of the system, see:
- [Pass Infrastructure](#6.1) for information on the pass framework
- [Shape Refinement](#6.2) for details on dynamic shape specialization
- [Aggressive Simplification](#6.3) for information on algebraic simplifications and constant folding

---

