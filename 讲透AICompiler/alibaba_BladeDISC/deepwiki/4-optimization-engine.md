<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 4 Optimization Engine · fetched 2026-11-17 -->

# Optimization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/transforms/fusion_utils.cc](tao_compiler/mlir/disc/transforms/fusion_utils.cc)
- [tao_compiler/mlir/disc/transforms/fusion_utils.h](tao_compiler/mlir/disc/transforms/fusion_utils.h)
- [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc](tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc](tao_compiler/mlir/disc/transforms/lhlo_fusion.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion.mlir)
- [tools/torch_quant/README.md](tools/torch_quant/README.md)
- [tools/torch_quant/bert_ptq_demo.py](tools/torch_quant/bert_ptq_demo.py)
- [tools/torch_quant/tests/models.py](tools/torch_quant/tests/models.py)
- [tools/torch_quant/tests/test_amp_module.py](tools/torch_quant/tests/test_amp_module.py)
- [tools/torch_quant/tests/test_bias_releated_situations.py](tools/torch_quant/tests/test_bias_releated_situations.py)
- [tools/torch_quant/tests/test_histogram_observer.py](tools/torch_quant/tests/test_histogram_observer.py)
- [tools/torch_quant/tests/test_min_max_observer.py](tools/torch_quant/tests/test_min_max_observer.py)
- [tools/torch_quant/tests/test_module_copy_and_replace.py](tools/torch_quant/tests/test_module_copy_and_replace.py)
- [tools/torch_quant/tests/test_module_fx_trace.py](tools/torch_quant/tests/test_module_fx_trace.py)
- [tools/torch_quant/tests/test_pass_fuse_modules.py](tools/torch_quant/tests/test_pass_fuse_modules.py)
- [tools/torch_quant/tests/test_pass_quantizable_module_to_amp.py](tools/torch_quant/tests/test_pass_quantizable_module_to_amp.py)
- [tools/torch_quant/tests/test_quantizer.py](tools/torch_quant/tests/test_quantizer.py)
- [tools/torch_quant/torch_quant/amp_module.py](tools/torch_quant/torch_quant/amp_module.py)
- [tools/torch_quant/torch_quant/graph.py](tools/torch_quant/torch_quant/graph.py)
- [tools/torch_quant/torch_quant/module.py](tools/torch_quant/torch_quant/module.py)
- [tools/torch_quant/torch_quant/observed_module.py](tools/torch_quant/torch_quant/observed_module.py)
- [tools/torch_quant/torch_quant/observer.py](tools/torch_quant/torch_quant/observer.py)
- [tools/torch_quant/torch_quant/quantizer.py](tools/torch_quant/torch_quant/quantizer.py)

</details>



The Optimization Engine is BladeDISC's core optimization system that applies various optimization strategies to deep learning models for improved performance and reduced resource consumption. It encompasses operation fusion strategies, quantization techniques, transform-based optimizations, and MLIR-based passes to optimize computational graphs for different hardware backends.

For information about the compilation pipeline that processes these optimizations, see [Compilation Pipeline](#2.1). For details about the runtime execution of optimized models, see [Runtime System](#5).

## System Architecture

The Optimization Engine consists of three main subsystems that work together to optimize computational graphs:

```mermaid
graph TB
    subgraph "Input Models"
        PT["PyTorch Models"]
        TF["TensorFlow Models"]
    end
    
    subgraph "Optimization Engine"
        FS["FusionStrategy"]
        QS["QuantizationSystem"]
        TP["TransformPasses"]
    end
    
    subgraph "Fusion Strategies"
        BASE["BaseFusionStrategy"]
        STITCH["StitchFusionStrategy"]
        TRANSFORM["TransformBasedFusionStrategy"]
        SPARSE["SparseFusionStrategy"]
    end
    
    subgraph "Quantization Components"
        QUANTIZER["Quantizer"]
        OBSERVERS["Observer Classes"]
        GRAPH_MOD["GraphModContext"]
    end
    
    subgraph "Transform Operations"
        PATTERN["FusionPattern"]
        PLANNER["FusionPlanner"]
        PDLL["PDLL Patterns"]
    end
    
    subgraph "Output"
        FUSED["Fused Operations"]
        QUANT["Quantized Models"]
        OPT["Optimized IR"]
    end
    
    PT --> FS
    TF --> FS
    FS --> BASE
    FS --> STITCH
    FS --> TRANSFORM
    FS --> SPARSE
    
    PT --> QS
    QS --> QUANTIZER
    QS --> OBSERVERS
    QS --> GRAPH_MOD
    
    FS --> TP
    TP --> PATTERN
    TP --> PLANNER
    TP --> PDLL
    
    BASE --> FUSED
    STITCH --> FUSED
    TRANSFORM --> FUSED
    SPARSE --> FUSED
    
    QUANTIZER --> QUANT
    OBSERVERS --> QUANT
    GRAPH_MOD --> QUANT
    
    PATTERN --> OPT
    PLANNER --> OPT
    PDLL --> OPT
```

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:487-506](), [tools/torch_quant/torch_quant/quantizer.py:148-177](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:99-120]()

## Fusion Strategy Framework

The fusion system implements multiple strategies through a common `FusionStrategy` interface that determines which operations can be fused together:

```mermaid
graph TB
    subgraph "FusionStrategy Interface"
        FS["FusionStrategy"]
        FS_METHODS["isFusible()<br/>initFusionPattern()<br/>tryFuse()<br/>pruneFusionPattern()"]
    end
    
    subgraph "Concrete Strategies"
        BASE_CPU["BaseCpuFusionStrategy"]
        BASE_GPU["BaseGpuFusionStrategy"]
        STITCH_CPU["StitchCpuFusionStrategy"]
        STITCH_GPU["StitchGpuFusionStrategy"]
        TRANSFORM_CPU["TransformBasedCpuFusionStrategy"]
        TRANSFORM_GPU["TransformBasedGpuFusionStrategy"]
        SPARSE_BASE["SparseBaseFusionStrategy"]
    end
    
    subgraph "Fusion Types"
        KLOOP["kLoop"]
        KINPUT["kInput"]
        KSTITCH["kStitch"]
        KTRANSFORM["kTransform"]
        KWHERE["kWhere"]
        KSPARSE["kSparseReduction"]
    end
    
    subgraph "Pattern Analysis"
        PATTERN["FusionPattern"]
        PLANNER["FusionPlanner"]
        CLUSTER["Cluster"]
    end
    
    FS --> BASE_CPU
    FS --> BASE_GPU
    FS --> STITCH_CPU
    FS --> STITCH_GPU
    FS --> TRANSFORM_CPU
    FS --> TRANSFORM_GPU
    FS --> SPARSE_BASE
    
    BASE_CPU --> KLOOP
    BASE_GPU --> KLOOP
    STITCH_CPU --> KSTITCH
    STITCH_GPU --> KSTITCH
    TRANSFORM_CPU --> KTRANSFORM
    TRANSFORM_GPU --> KTRANSFORM
    SPARSE_BASE --> KSPARSE
    
    PLANNER --> PATTERN
    PLANNER --> CLUSTER
    PATTERN --> KLOOP
    PATTERN --> KINPUT
    PATTERN --> KSTITCH
```

### Fusion Pattern Types

The system supports several fusion pattern types, each optimized for different operation characteristics:

| Fusion Type | Description | Target Operations |
|-------------|-------------|-------------------|
| `kLoop` | Element-wise operations with same output shapes | `abs`, `add`, `mul`, `relu` |
| `kRowReduction` | 2D row reductions with element-wise ops | `reduce_sum` along row dimension |
| `kColReduction` | 2D column reductions with element-wise ops | `reduce_sum` along column dimension |
| `kStitch` | Multi-kernel fusion using shared memory | Complex reduction + element-wise |
| `kTransform` | Transform-dialect based GEMM fusion | `dot_general` + epilogue operations |
| `kWhere` | Sparse operations and where predicates | `where`, conditional operations |
| `kSparseReduction` | Sparse tensor reductions | Sparse matrix operations |

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:103-128](), [tao_compiler/mlir/disc/transforms/fusion_utils.cc:168-226](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:83-98]()

## Quantization System

The quantization system provides a comprehensive toolkit for model compression through reduced precision arithmetic:

```mermaid
graph TB
    subgraph "Quantizer Interface"
        QUANT["Quantizer"]
        BACKENDS["Backend.DISC<br/>Backend.FBGEMM<br/>Backend.REFERENCE<br/>Backend.MNN"]
        DEVICES["Device.X86<br/>Device.AARCH64<br/>Device.GPU"]
    end
    
    subgraph "Quantization Workflow"
        CALIB["calib()"]
        QAT["qat()"]
        AMP["amp()"]
        QUANTIZE["quantize()"]
    end
    
    subgraph "Observer System"
        MINMAX["MinMaxObserver"]
        HISTOGRAM["HistogramObserver"]
        PERCHANNEL["PerChannelMinMaxObserver"]
        LSQ["LSQObserver"]
        BIAS["BiasObserver"]
    end
    
    subgraph "Graph Modification"
        CONTEXT["GraphModContext"]
        QCONFIG["set_qconfig()"]
        INSERT_ACT["insert_act_observer()"]
        INSERT_W["insert_w_observer()"]
        TO_OBSERVED["quantizable_module_to_observed()"]
        TO_AMP["quantizable_module_to_amp()"]
    end
    
    subgraph "Module Types"
        OBSERVED["ObservedModule"]
        AMP_MOD["AmpModule"]
        QUANT_MOD["QuantizedModule"]
    end
    
    QUANT --> BACKENDS
    QUANT --> DEVICES
    QUANT --> CALIB
    QUANT --> QAT
    QUANT --> AMP
    QUANT --> QUANTIZE
    
    CALIB --> MINMAX
    CALIB --> HISTOGRAM
    CALIB --> PERCHANNEL
    
    QAT --> LSQ
    QAT --> BIAS
    
    CONTEXT --> QCONFIG
    CONTEXT --> INSERT_ACT
    CONTEXT --> INSERT_W
    CONTEXT --> TO_OBSERVED
    CONTEXT --> TO_AMP
    
    TO_OBSERVED --> OBSERVED
    TO_AMP --> AMP_MOD
    QUANTIZE --> QUANT_MOD
```

### Quantization Phases

The quantization process follows a structured workflow:

1. **Calibration Phase**: Uses `calib()` to collect statistics with observers
2. **QAT Phase**: Optional quantization-aware training with `qat()`
3. **AMP Phase**: Automatic mixed precision analysis with `amp()`
4. **Quantization Phase**: Final model conversion with `quantize()`

**Sources:** [tools/torch_quant/torch_quant/quantizer.py:197-213](), [tools/torch_quant/torch_quant/graph.py:207-267](), [tools/torch_quant/torch_quant/observer.py:102-180]()

## Transform Operations and Pattern Matching

The optimization engine uses pattern matching to identify and apply transformations:

```mermaid
graph TB
    subgraph "Pattern Recognition"
        FUSIBLE["isFusible()"]
        ELEMENT["isElementWise()"]
        REDUCTION["isRank2RowReduction()<br/>isRank2ColReduction()"]
        DOT["isSupportedDot()"]
    end
    
    subgraph "Pattern Creation"
        PATTERN_BASE["FusionPatternBase"]
        PATTERN["FusionPattern"]
        SKELETON["SkeletonGroup"]
        TILE["TileInfo"]
    end
    
    subgraph "Optimization Passes"
        INLINE["InputInlineFusionPattern"]
        ELEMENTAL["elementalLower()"]
        CACHE["createMaySpecificLoad()"]
    end
    
    subgraph "Transform Strategies"
        GEMM_EPILOGUE["GEMM + Epilogue Fusion"]
        BROADCAST["Broadcast Fusion"]
        CONST_FOLD["Constant Folding"]
    end
    
    FUSIBLE --> ELEMENT
    FUSIBLE --> REDUCTION
    FUSIBLE --> DOT
    
    PATTERN_BASE --> PATTERN
    PATTERN --> SKELETON
    PATTERN --> TILE
    
    PATTERN --> INLINE
    INLINE --> ELEMENTAL
    INLINE --> CACHE
    
    DOT --> GEMM_EPILOGUE
    ELEMENT --> BROADCAST
    ELEMENT --> CONST_FOLD
```

### Pattern Matching Functions

The system provides several utility functions for pattern recognition:

| Function | Purpose | Target Operations |
|----------|---------|-------------------|
| `isElementWise()` | Detects element-wise operations | Unary, binary, ternary ops |
| `isRank2RowReduction()` | Identifies row reductions | 2D tensor reductions |
| `isSupportedDot()` | Validates GEMM operations | `dot_general` operations |
| `isFusible()` | Determines fusion eligibility | All supported operations |

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.cc:374-451](), [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc:21-84](), [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc:27-119]()

## Integration with MLIR Pipeline

The optimization engine integrates with BladeDISC's MLIR-based compilation pipeline:

```mermaid
graph LR
    subgraph "Input Dialects"
        HLO["HLO Dialect"]
        LHLO["LHLO Dialect"]
    end
    
    subgraph "Optimization Passes"
        FUSION_PASS["disc-fusion"]
        SHAPE_OPT["shape-optimization"]
        CODEGEN["disc-codegen"]
    end
    
    subgraph "Fusion Pipeline"
        STRATEGY["FusionStrategy"]
        PLANNER["FusionPlanner"]
        PATTERN_MATCH["Pattern Matching"]
        CLUSTER["Clustering"]
    end
    
    subgraph "Output"
        FUSED_OPS["lmhlo.fusion"]
        OPTIMIZED["Optimized LHLO"]
        LLVM_IR["LLVM IR"]
    end
    
    HLO --> FUSION_PASS
    LHLO --> FUSION_PASS
    
    FUSION_PASS --> STRATEGY
    STRATEGY --> PLANNER
    PLANNER --> PATTERN_MATCH
    PATTERN_MATCH --> CLUSTER
    
    CLUSTER --> FUSED_OPS
    FUSED_OPS --> SHAPE_OPT
    SHAPE_OPT --> CODEGEN
    CODEGEN --> OPTIMIZED
    OPTIMIZED --> LLVM_IR
```

The optimization engine operates through MLIR passes that transform operations into optimized forms. The `disc-fusion` pass is the primary entry point that applies fusion strategies to identify optimization opportunities.

**Sources:** [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:136-175](), [tao_compiler/mlir/disc/transforms/fusion_utils.h:424-462](), [tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir:1-31]()

---

