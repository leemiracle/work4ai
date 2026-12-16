<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 5 Dialect Conversions · fetched 2026-11-17 -->

# Dialect Conversions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.bazel](WORKSPACE.bazel)
- [build_tools/llvm_version.txt](build_tools/llvm_version.txt)
- [build_tools/math/README.md](build_tools/math/README.md)
- [build_tools/math/generate_ChloDecompositionPatternsMath.py](build_tools/math/generate_ChloDecompositionPatternsMath.py)
- [build_tools/math/generate_tests.py](build_tools/math/generate_tests.py)
- [stablehlo/conversions/linalg/tests/dot-product.mlir](stablehlo/conversions/linalg/tests/dot-product.mlir)
- [stablehlo/conversions/linalg/tests/miscellaneous.mlir](stablehlo/conversions/linalg/tests/miscellaneous.mlir)
- [stablehlo/conversions/linalg/tests/pointwise.mlir](stablehlo/conversions/linalg/tests/pointwise.mlir)
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp](stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp)
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.h](stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.h)
- [stablehlo/conversions/linalg/transforms/MapStablehloToScalarOp.h](stablehlo/conversions/linalg/transforms/MapStablehloToScalarOp.h)
- [stablehlo/conversions/linalg/transforms/Rewriters.h](stablehlo/conversions/linalg/transforms/Rewriters.h)
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp](stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp)
- [stablehlo/conversions/linalg/transforms/StablehloToArith.cpp](stablehlo/conversions/linalg/transforms/StablehloToArith.cpp)
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp](stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp)
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgDotProduct.cpp](stablehlo/conversions/linalg/transforms/StablehloToLinalgDotProduct.cpp)
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgPointwise.cpp](stablehlo/conversions/linalg/transforms/StablehloToLinalgPointwise.cpp)
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgRandom.cpp](stablehlo/conversions/linalg/transforms/StablehloToLinalgRandom.cpp)
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp](stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp)
- [stablehlo/conversions/tosa/tests/binary.mlir](stablehlo/conversions/tosa/tests/binary.mlir)
- [stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir](stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir)
- [stablehlo/conversions/tosa/tests/legalize_tosa_rescale_to_stablehlo.mlir](stablehlo/conversions/tosa/tests/legalize_tosa_rescale_to_stablehlo.mlir)
- [stablehlo/conversions/tosa/tests/nullary.mlir](stablehlo/conversions/tosa/tests/nullary.mlir)
- [stablehlo/conversions/tosa/tests/unary.mlir](stablehlo/conversions/tosa/tests/unary.mlir)
- [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp](stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp)
- [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll](stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll)
- [stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp](stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp)
- [stablehlo/conversions/tosa/transforms/TosaRescaleLegalizeToStablehlo.cpp](stablehlo/conversions/tosa/transforms/TosaRescaleLegalizeToStablehlo.cpp)
- [stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir](stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir)
- [stablehlo/transforms/ChloDecompositionPatterns.td](stablehlo/transforms/ChloDecompositionPatterns.td)
- [stablehlo/transforms/ChloDecompositionPatternsMath.td](stablehlo/transforms/ChloDecompositionPatternsMath.td)
- [stablehlo/transforms/ChloDecompositionUtils.h](stablehlo/transforms/ChloDecompositionUtils.h)
- [stablehlo/transforms/ChloLegalizeToStablehlo.cpp](stablehlo/transforms/ChloLegalizeToStablehlo.cpp)
- [stablehlo/transforms/StablehloComplexMathExpander.cpp](stablehlo/transforms/StablehloComplexMathExpander.cpp)
- [stablehlo/transforms/StablehloComplexMathExpanderPatterns.td](stablehlo/transforms/StablehloComplexMathExpanderPatterns.td)

</details>



This page provides an overview of dialect conversion frameworks and transformations in StableHLO, focusing on lowering StableHLO operations to target dialects like TOSA and Linalg, as well as lowering CHLO (Client HLO) to StableHLO. These conversion systems enable interoperability between different ML frameworks and compilers, supporting a variety of hardware targets through appropriate dialect selection.

## Conversion Ecosystem

StableHLO supports conversions to and from several important dialects in the MLIR ecosystem. Each conversion path serves a specific purpose in the ML compilation pipeline.

```mermaid
graph TD
    subgraph "Source Dialects"
        style stablehlo fill:#f9f,stroke:#333,stroke-width:4px
        style chlo fill:#fcf,stroke:#333,stroke-width:2px
        
        stablehlo["StableHLO Dialect"]
        chlo["CHLO Dialect"]
    end

    subgraph "Intermediate Dialects"
        style vhlo fill:#ccf,stroke:#333,stroke-width:2px
        
        vhlo["VHLO Dialect"]
    end

    subgraph "Target Dialects"
        style tosa fill:#ffc,stroke:#333,stroke-width:2px
        style linalg fill:#cfc,stroke:#333,stroke-width:2px
        
        tosa["TOSA Dialect"]
        linalg["Linalg Dialect"]
    end

    chlo -->|"Lowering<br>(Broadcasting + Decomposition)"| stablehlo
    stablehlo <-->|"Versioning"| vhlo
    
    stablehlo -->|"Hardware Acceleration<br>Targeting"| tosa
    stablehlo -->|"Low-Level<br>Optimization"| linalg
```

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp](), [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp](), [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp]()

## Pattern-Based Conversion Framework

StableHLO uses MLIR's dialect conversion framework, which applies a pattern-matching approach to transform operations from one dialect to another. The framework consists of:

```mermaid
flowchart TD
    subgraph "Conversion Process"
        op["Source Operation"]
        pattern["Pattern Matcher"]
        rewriter["Rewriter"]
        result["Target Operation(s)"]
        
        op -->|"Match"| pattern
        pattern -->|"Found Pattern"| rewriter
        pattern -->|"No Match"| failure["Conversion Failure"]
        rewriter -->|"Replace"| result
    end

    subgraph "Pattern Registration"
        patternReg["Pattern Registration"]
        conversionTarget["Conversion Target"]
        patternSet["Pattern Set"]
        
        patternReg -->|"Add Patterns"| patternSet
        patternReg -->|"Define Legal Ops"| conversionTarget
    end

    patternSet -->|"Use"| pattern
    conversionTarget -->|"Check Result"| result
```

The framework enables:

1. **Declarative pattern definitions** - Patterns can be defined in TableGen (.td files) or directly in C++
2. **Pattern application** - Patterns are applied to transform operations
3. **Legality checking** - Ensuring all operations are legal in the target dialect

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:494-518](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:57-58]()

## CHLO to StableHLO Conversion

CHLO (Client HLO) is a higher-level dialect with implicit broadcasting semantics, similar to NumPy. The conversion to StableHLO makes broadcasting explicit and decomposes complex operations.

### Handling Broadcasting

CHLO operations perform implicit broadcasting of operands, while StableHLO requires explicit broadcasting operations:

```mermaid
graph TD
    subgraph "CHLO (Implicit Broadcasting)"
        chloOp["chlo.broadcast_add<br>tensor<2x3xf32>, tensor<3xf32>"]
    end
    
    subgraph "StableHLO (Explicit Broadcasting)"
        broadcastOp["stablehlo.broadcast_in_dim<br>tensor<3xf32> -> tensor<2x3xf32>"]
        addOp["stablehlo.add<br>tensor<2x3xf32>, tensor<2x3xf32>"]
        
        broadcastOp --> addOp
    end
    
    chloOp --> conversion["Conversion Process"]
    conversion --> broadcastOp
```

The conversion handles different broadcasting patterns:

1. **Trivial (No) Broadcasting** - For identical operand shapes
2. **Static Broadcasting** - When broadcasting dimensions are statically known
3. **Dynamic Broadcasting** - When broadcasting needs to be determined at runtime

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:204-234](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:249-329]()

### Operation Decomposition

CHLO operations are often decomposed into more primitive StableHLO operations. For example:

```
// atan decomposition
atan(x) = atan2(x, 1)

// atanh decomposition
atanh(x) = 0.5 * log((1 + x) / (1 - x)) if abs(x) <= 1
           nan                          otherwise
```

These decomposition patterns are defined in TableGen files, primarily in [stablehlo/transforms/ChloDecompositionPatterns.td:51-80]().

### Math Function Generation

Complex mathematical functions are implemented through decomposition patterns that are generated from the `functional_algorithms` Python package:

```mermaid
flowchart LR
    subgraph "Development Process"
        python["Python Algorithm<br>in functional_algorithms"]
        generator["Pattern Generator<br>build_tools/math"]
        tdPatterns["TableGen Pattern<br>ChloDecompositionPatternsMath.td"]
        mlirComp["MLIR Compilation"]
        lowering["CHLO Lowering Pass"]
        
        python -->|"Generate"| generator
        generator -->|"Create"| tdPatterns
        tdPatterns -->|"Compile"| mlirComp
        mlirComp -->|"Use in"| lowering
    end
```

Sources: [build_tools/math/generate_ChloDecompositionPatternsMath.py](), [stablehlo/transforms/ChloDecompositionPatternsMath.td]()

## StableHLO to TOSA Conversion

TOSA (Tensor Operator Set Architecture) is a hardware-focused dialect designed for neural network acceleration. Converting StableHLO to TOSA enables targeting of hardware accelerators that support TOSA operations.

### Pattern Definition Approaches

The conversion uses two approaches for defining patterns:

1. **PDLL (Pattern Definition Language for LLVM)** - For simpler patterns
   ```pdll
   Pattern =>
     replace op<stablehlo.abs>(input : Value<_: Tosa_Tensor>)
        with op<tosa.abs>(input);
   ```

2. **C++ Patterns** - For more complex patterns
   ```cpp
   LogicalResult matchAndRewrite(stablehlo::DotOp op,
                                PatternRewriter& rewriter) const override {
     return rewriteSimpleDotOp(op, rewriter);
   }
   ```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll:85-201](), [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:195-202]()

### Operation Mappings

The conversion maps various StableHLO operation types to their TOSA equivalents:

| Operation Category | StableHLO Examples | TOSA Examples |
|-------------------|-------------------|---------------|
| Nullary | constant, iota | const |
| Unary | abs, ceil, convert, log | abs, ceil, cast, log |
| Binary | add, subtract, multiply, divide | add, sub, mul, div |
| Complex | dot, reduce, transpose | matmul, reduce_sum, transpose |

Examples from test files:

```mlir
// StableHLO
%0 = "stablehlo.add"(%arg0, %arg1) : (tensor<10xf32>, tensor<10xf32>) -> tensor<10xf32>

// Converted to TOSA
%0 = tosa.add %arg0, %arg1 : (tensor<10xf32>, tensor<10xf32>) -> tensor<10xf32>
```

Sources: [stablehlo/conversions/tosa/tests/binary.mlir:3-8](), [stablehlo/conversions/tosa/tests/unary.mlir:3-8]()

## StableHLO to Linalg Conversion

Linalg is a structured dialect for tensor operations that's well-suited for optimization and hardware mapping. The StableHLO to Linalg conversion enables these optimizations.

### Specialized Converters

The conversion organizes operations into categories, each with specialized converters:

```mermaid
graph TD
    stablehlo["StableHLO Operations"]
    
    subgraph "Specialized Converters"
        direction LR
        pointwise["Pointwise Converter<br>(StablehloToLinalgPointwise.cpp)"]
        reduction["Reduction Converter<br>(StablehloToLinalgReduce.cpp)"]
        dotproduct["Dot Product Converter<br>(StablehloToLinalgDotProduct.cpp)"]
        convolution["Convolution Converter<br>(StablehloToLinalgConvolution.cpp)"]
    end
    
    subgraph "Linalg Operations"
        linalgGeneric["linalg.generic"]
        linalgReduce["linalg.reduce"]
        linalgMatmul["linalg.matmul"]
        linalgConv["linalg.conv"]
    end
    
    stablehlo --> pointwise
    stablehlo --> reduction
    stablehlo --> dotproduct
    stablehlo --> convolution
    
    pointwise --> linalgGeneric
    reduction --> linalgReduce
    dotproduct --> linalgMatmul
    convolution --> linalgConv
```

Sources: [stablehlo/conversions/linalg/transforms/StablehloToLinalgPointwise.cpp](), [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp](), [stablehlo/conversions/linalg/transforms/StablehloToLinalgDotProduct.cpp](), [stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp]()

### Conversion Examples

Pointwise operations are converted to `linalg.generic` operations with appropriate indexing maps and iterators:

```mlir
// StableHLO
%0 = stablehlo.add %arg0, %arg1 : tensor<2x2xf32>

// Converted to Linalg
%0 = tensor.empty() : tensor<2x2xf32>
%1 = linalg.generic {
    indexing_maps = [affine_map<(d0, d1) -> (d0, d1)>, 
                     affine_map<(d0, d1) -> (d0, d1)>, 
                     affine_map<(d0, d1) -> (d0, d1)>],
    iterator_types = ["parallel", "parallel"]} 
    ins(%arg0, %arg1 : tensor<2x2xf32>, tensor<2x2xf32>) 
    outs(%0 : tensor<2x2xf32>) {
  ^bb0(%arg2: f32, %arg3: f32, %arg4: f32):
    %2 = arith.addf %arg2, %arg3 : f32
    linalg.yield %2 : f32
} -> tensor<2x2xf32>
```

Reduction operations use `linalg.reduce`:

```mlir
// StableHLO
%0 = stablehlo.reduce %arg0, %arg1 [0] : (tensor<2x3xf32>, tensor<f32>) -> tensor<3xf32>

// Converted to Linalg
%0 = tensor.empty() : tensor<3xf32>
%1 = linalg.fill ins(%arg1 : tensor<f32>) outs(%0 : tensor<3xf32>) -> tensor<3xf32>
%2 = linalg.reduce {
    indexing_maps = [affine_map<(d0, d1) -> (d0, d1)>, 
                     affine_map<(d0, d1) -> (d1)>],
    iterator_types = ["reduction", "parallel"]} 
    ins(%arg0 : tensor<2x3xf32>) 
    outs(%1 : tensor<3xf32>) {
  ^bb0(%arg2: f32, %arg3: f32):
    %3 = arith.addf %arg2, %arg3 : f32
    linalg.yield %3 : f32
} -> tensor<3xf32>
```

Sources: [stablehlo/conversions/linalg/tests/pointwise.mlir](), [stablehlo/conversions/linalg/tests/dot-product.mlir]()

## Specialized Conversions

### Complex Number Support

Complex operations are expanded into operations on the real and imaginary parts through the StableHLO Complex Math Expander:

```mermaid
flowchart TD
    complexOp["Complex Operation<br>(e.g., log, sqrt, exp)"]
    
    complexExpander["Complex Math Expander<br>(StablehloComplexMathExpander.cpp)"]
    
    realOps["Real Component Operations"]
    imagOps["Imaginary Component Operations"]
    
    complexOp --> complexExpander
    complexExpander --> realOps
    complexExpander --> imagOps
    
    realOps --> result["Complex Result"]
    imagOps --> result
```

Sources: [stablehlo/transforms/StablehloComplexMathExpander.cpp](), [stablehlo/transforms/StablehloComplexMathExpanderPatterns.td]()

### Quantization Support

Quantized operations require special handling to maintain correctness. StableHLO supports:

1. **StableHLO to TOSA Rescale** - Converts quantized StableHLO operations to TOSA rescale operations
2. **TOSA Rescale to StableHLO** - Converts TOSA rescale operations back to StableHLO

Quantized operation conversion generally follows this pattern:

```mermaid
graph TD
    quantInput["Quantized Input<br>!quant.uniform<i8:f32, scale:zp>"]
    
    dequant["Dequantize to int32"]
    compute["Compute Operation in int32"]
    requant["Requantize to Output Type"]
    
    quantInput --> dequant
    dequant --> compute
    compute --> requant
    
    requant --> quantOutput["Quantized Output<br>!quant.uniform<i8:f32, scale:zp>"]
```

For example, converting quantized add:

```mlir
// StableHLO Quantized Add
%0 = "stablehlo.add"(%arg0, %arg1) : (
  tensor<2x2x!quant.uniform<i8:f32, 0.025:-1>>, 
  tensor<2x2x!quant.uniform<i8:f32, 0.075:-1>>
) -> tensor<2x2x!quant.uniform<i8:f32, 1.5e-01:-1>>

// Converted to TOSA
%0 = tosa.rescale %arg0... // Dequantize to int32
%1 = tosa.rescale %arg1... // Dequantize to int32
%2 = stablehlo.add %0, %1 : tensor<2x2xi32> // Compute in int32
%3 = tosa.rescale %2... // Requantize to output type
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp](), [stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir:5-22]()

## Extending Conversion Patterns

To extend conversions with new patterns, you typically need to:

1. **Create a Pattern Class** - Implement a class inheriting from `OpConversionPattern` or `OpRewritePattern`
2. **Implement `matchAndRewrite`** - Define the pattern matching logic and conversion
3. **Register the Pattern** - Add the pattern to the appropriate pattern list

For example, to add a new TOSA conversion pattern:

```cpp
struct ConvertStablehloNewOp : public OpRewritePattern<stablehlo::NewOp> {
  using OpRewritePattern::OpRewritePattern;

  LogicalResult matchAndRewrite(stablehlo::NewOp op,
                              PatternRewriter& rewriter) const override {
    // Conversion logic here
    rewriter.replaceOpWithNewOp<tosa::TargetOp>(op, ...);
    return success();
  }
};

// During pattern registration:
patternList.addWithLabel<ConvertStablehloNewOp>({"StablehloNew"}, ctx);
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:67-95](), [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:494-512]()

---

