<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 9 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/scripts/build_pytorch_blade.sh](pytorch_blade/scripts/build_pytorch_blade.sh)
- [pytorch_blade/tests/disc/ops/test_layer_norm.py](pytorch_blade/tests/disc/ops/test_layer_norm.py)
- [pytorch_blade/tests/mhlo/elementwise.mlir](pytorch_blade/tests/mhlo/elementwise.mlir)
- [pytorch_blade/tests/mhlo/views.mlir](pytorch_blade/tests/mhlo/views.mlir)
- [tao_compiler/mlir/disc/IR/hlo_disc_enums.td](tao_compiler/mlir/disc/IR/hlo_disc_enums.td)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc](tao_compiler/mlir/disc/IR/hlo_disc_ops.cc)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.h](tao_compiler/mlir/disc/IR/hlo_disc_ops.h)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.td](tao_compiler/mlir/disc/IR/hlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td](tao_compiler/mlir/disc/IR/lhlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir)
- [tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir](tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir)
- [tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc](tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc)
- [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc](tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc)
- [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h](tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h)
- [tao_compiler/mlir/disc/transforms/lower_tf.cc](tao_compiler/mlir/disc/transforms/lower_tf.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir](tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir](tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir)

</details>



This document covers advanced features and extension points for developers who need to customize BladeDISC's compilation pipeline. It focuses on creating custom operations and using the Pattern Definition Language (PDLL) for advanced transformations. For information about basic compilation pipeline concepts, see [Core Compiler (DISC)](#2). For details about optimization strategies, see [Optimization Engine](#4).

## Custom Operations and Extensions

BladeDISC provides a comprehensive framework for defining custom operations that extend the compiler's capabilities beyond standard MHLO operations. Custom operations are essential for supporting domain-specific computations, hardware-specific optimizations, and framework-specific operations that don't have direct MHLO equivalents.

### Operation Definition Architecture

Custom operations in BladeDISC follow a dual-dialect approach with both tensor-based (HLO) and buffer-based (LHLO) representations. This design enables optimization at different levels of the compilation pipeline.

```mermaid
graph TB
    subgraph "Operation Definition Flow"
        TD["TableGen Definition\n(.td files)"] --> CG["C++ Code Generation\n(Operation Classes)"]
        CG --> HLO["HLO Dialect Operations\n(Tensor-based)"]
        CG --> LHLO["LHLO Dialect Operations\n(Buffer-based)"]
    end
    
    subgraph "Implementation Requirements"
        VER["verify()"] --> SHAPE["reifyReturnTypeShapes()"]
        SHAPE --> FOLD["fold() (optional)"]
        FOLD --> CONV["HLO→LHLO Conversion"]
    end
    
    subgraph "Integration Points"
        REG["Dialect Registration"] --> PASS["Pass Integration"]
        PASS --> RT["Runtime Support"]
    end
    
    TD --> VER
    HLO --> REG
    LHLO --> REG
```

**Operation Definition Components**

The foundation of custom operations lies in TableGen definitions that specify operation interfaces, attributes, and constraints. The system uses a consistent pattern across all custom operations:

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:33-36](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td:36-39]()

### HLO Dialect Operations

HLO dialect operations work with tensor values and support shape inference through the `InferShapedTypeOpInterface`. Key examples include quantization operations, sparse tensor operations, and device transfer operations:

**Device Transfer Operations**
```mermaid
graph LR
    subgraph "H2DOp and D2HOp"
        H2D["mhlo_disc.h2d"] --> tensor1["tensor<...>"]
        D2H["mhlo_disc.d2h"] --> tensor2["tensor<...>"]
        HOST["Host Memory"] --> H2D
        tensor1 --> DEVICE["Device Memory"]
        DEVICE --> D2H
        tensor2 --> HOST
    end
```

**Quantization Operations**
The quantization family demonstrates complex operation implementation with per-tensor and per-channel support:

- `FakeQuantOp` - Simulates quantization for training
- `QuantizeOp` - Converts floating-point to quantized integers  
- `DequantizeOp` - Converts quantized integers back to floating-point
- `QuantizedDotGeneralOp` - Performs quantized matrix multiplication
- `QuantizedDynamicConvOp` - Performs quantized convolution

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:186-298](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:120-350]()

### Implementation Requirements

**Verification Logic**
Every custom operation must implement verification to ensure semantic correctness:

```cpp
// Example from QuantizeOp verification
LogicalResult QuantVerify(T* op) {
  auto inputTy = op->getInput().getType().template dyn_cast<RankedTensorType>();
  auto scaleTy = op->getScale().getType().template dyn_cast<RankedTensorType>();
  // Verify axis consistency, shape compatibility, etc.
  if (axis.size() != scaleTy.getRank())
    return op->emitOpError() << "num of quantized axes (len(axis)) is not "
                                "equal to the rank of scale tensor\n";
  return success();
}
```

**Shape Inference**
Operations must implement `reifyReturnTypeShapes` for dynamic shape support:

```cpp
LogicalResult H2DOp::reifyReturnTypeShapes(
    OpBuilder& builder, ValueRange operands,
    SmallVectorImpl<Value>& reifiedReturnShapes) {
  return mlir::hlo::deriveShapeFromOperand(&builder, getOperation(),
                                           operands[0], &reifiedReturnShapes);
}
```

**Constant Folding**
Operations can implement folding for compile-time optimization. The `QuantizeOp` provides a comprehensive example of folding support with different bit widths and rounding modes.

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:141-350]()

### LHLO Dialect Operations

LHLO operations work with memory buffers and are used in the lower-level compilation phases. They follow a consistent pattern of taking input buffers and output buffers as operands:

```mermaid
graph TB
    subgraph "HLO to LHLO Conversion Process"
        HLO_OP["mhlo_disc.custom_call\n(tensor operands)"] --> CONVERT["HloToLhloOpConverter"]
        CONVERT --> ALLOC["Memory Allocation\n(static/dynamic)"]
        ALLOC --> LHLO_OP["lmhlo_disc.custom_call\n(memref operands)"]
    end
    
    subgraph "Memory Management"
        STATIC["Static Shape\nInsertAlloc()"] --> MEMREF1["memref.alloc()"]
        DYNAMIC["Dynamic Shape\nInsertDynamicAlloc()"] --> MEMREF2["memref.alloc(%dims...)"]
    end
    
    CONVERT --> STATIC
    CONVERT --> DYNAMIC
```

**Conversion Implementation**
The conversion from HLO to LHLO operations handles memory allocation and type conversion:

```cpp
template <typename HloOpTy>
class HloToLhloOpConverter : public BaseOpConversion<HloOpTy> {
  LogicalResult matchAndRewrite(HloOpTy hloOp, /*...*/) const override {
    SmallVector<Value, 4> buffer_args(operands.begin(), operands.end());
    if (failed(ConvertResults(op, buffer_args, rewriter))) return failure();
    rewriter.create<mhlo_disc::HloToLhloOp<HloOpTy>>(/*...*/);
    return success();
  }
};
```

Sources: [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:145-162](), [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h:27-49]()

### Custom Call Operations

The `CustomCallOp` family provides the most flexible extension mechanism, allowing integration of external libraries and runtime functions:

**CustomCall Architecture**
```mermaid
graph LR
    subgraph "CustomCall Types"
        CC1["mhlo_disc.custom_call\n(Legacy)"] --> CC2["mhlo_disc.custom_call_v2\n(Enhanced)"]
        MHLO_CC["mhlo.custom_call\n(Standard)"] --> CC2
    end
    
    subgraph "Configuration"
        TARGET["call_target_name"] --> BACKEND["backend_config"]
        BACKEND --> LAYOUT["input/output_layouts"]
        LAYOUT --> PLACEMENT["input/output_placements"]
    end
    
    subgraph "Runtime Integration"
        REG["CustomCallRegistry"] --> FUNC["External Function"]
        FUNC --> KERNEL["Kernel Implementation"]
    end
    
    CC2 --> TARGET
    CC2 --> REG
```

**Example: TopK Custom Call**
The TopK operation demonstrates custom call implementation:

```cpp
// Backend configuration
mhlo_disc::TopKBackendConfig backend_config(last_dim_index);
std::string str;
llvm::raw_string_ostream ostream(str);
ostream << ::llvm::json::toJSON(backend_config);

// Custom call creation
auto topk_custom_call_op = rewriter.create<mhlo_disc::CustomCallOp>(
    op.getLoc(),
    TypeRange{op.getResult(0).getType(), op.getResult(1).getType()},
    ValueRange{op.getInput(), iota_op, op.getK()},
    /*call_target_name*/ "topk",
    /*has_side_effect*/ false,
    /*backend_config*/ StringAttr::get(op->getContext(), ostream.str()));
```

Sources: [tao_compiler/mlir/disc/transforms/lower_tf.cc:147-200](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:94-184]()

## Pattern Definition Language (PDLL)

PDLL (Pattern Definition Language) provides a declarative way to define graph transformation patterns in BladeDISC. It enables concise specification of complex rewrite rules without writing verbose C++ pattern matching code.

### PDLL Integration Architecture

```mermaid
graph TB
    subgraph "PDLL Pipeline"
        PDLL_FILES[".pdll files"] --> COMPILER["PDLL Compiler"]
        COMPILER --> PATTERNS["Generated Patterns"]
        PATTERNS --> REGISTRY["Pattern Registry"]
    end
    
    subgraph "Pass Integration"
        PASS_CONFIG["Pass Configuration\npdll_files, pdll_include_dirs"] --> LOADER["PDLL Pattern Loader"]
        LOADER --> REGISTRY
        REGISTRY --> REWRITER["Pattern Rewriter"]
    end
    
    subgraph "Transformation Application"
        IR["Input IR"] --> MATCHER["Pattern Matcher"]
        MATCHER --> REWRITER
        REWRITER --> NEW_IR["Transformed IR"]
    end
    
    PATTERNS --> MATCHER
```

**PDLL Configuration in Passes**
The system integrates PDLL through pass parameters and dependency registration:

```cpp
struct PrepareTFPass : public DiscLowerTfPassBase<PrepareTFPass> {
  PrepareTFPass(const std::string& pdll_files,
                const std::string& pdll_include_dirs)
      : DiscLowerTfPassBase<PrepareTFPass>::DiscLowerTfPassBase() {
    this->pdll_files_ = pdll_files;
    this->pdll_include_dirs_ = pdll_include_dirs;
  }

  void getDependentDialects(DialectRegistry& registry) const override {
    registry.insert<mhlo::MhloDialect>();
    registry.insert<mhlo_disc::MhloDiscDialect>();
    getPDLDependentDialects(registry);  // Register PDLL dialects
  }
};
```

**Pattern Application Flow**
PDLL patterns are applied during specific transformation passes, particularly in the TensorFlow lowering phase where complex graph patterns need to be matched and rewritten.

Sources: [tao_compiler/mlir/disc/transforms/lower_tf.cc:72-89](), [tao_compiler/mlir/disc/transforms/disc_pdl_utils.h]()

### Extension Points Summary

| Extension Type | Primary Files | Key Interfaces |
|----------------|---------------|----------------|
| Custom HLO Operations | `hlo_disc_ops.td`, `hlo_disc_ops.cc` | `InferShapedTypeOpInterface`, `OpFoldOpInterface` |
| Custom LHLO Operations | `lhlo_disc_ops.td` | `LmhloStructuredInterface`, `MemoryEffects` |
| HLO↔LHLO Conversion | `disc_hlo_legalize_to_lhlo.cc` | `OpConversionPattern` |
| PDLL Patterns | `.pdll` files | Pattern Definition Language |
| Custom Calls | Runtime registration | `CustomCallRegistry` |

The extension framework provides multiple levels of customization, from simple operation definitions to complex runtime integration, enabling BladeDISC to support diverse computational requirements while maintaining a consistent compilation pipeline.

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td](), [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc](), [tao_compiler/mlir/disc/transforms/lower_tf.cc]()

---

