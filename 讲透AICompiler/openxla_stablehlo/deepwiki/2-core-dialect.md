<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 2 Core Dialect · fetched 2026-11-17 -->

# Core Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [docs/status.md](docs/status.md)
- [stablehlo/dialect/AssemblyFormat.cpp](stablehlo/dialect/AssemblyFormat.cpp)
- [stablehlo/dialect/AssemblyFormat.h](stablehlo/dialect/AssemblyFormat.h)
- [stablehlo/dialect/Base.cpp](stablehlo/dialect/Base.cpp)
- [stablehlo/dialect/Base.h](stablehlo/dialect/Base.h)
- [stablehlo/dialect/Base.td](stablehlo/dialect/Base.td)
- [stablehlo/dialect/StablehloAttrs.td](stablehlo/dialect/StablehloAttrs.td)
- [stablehlo/dialect/StablehloOps.cpp](stablehlo/dialect/StablehloOps.cpp)
- [stablehlo/dialect/StablehloOps.h](stablehlo/dialect/StablehloOps.h)
- [stablehlo/dialect/StablehloOps.td](stablehlo/dialect/StablehloOps.td)
- [stablehlo/dialect/TypeInference.cpp](stablehlo/dialect/TypeInference.cpp)
- [stablehlo/dialect/TypeInference.h](stablehlo/dialect/TypeInference.h)
- [stablehlo/reference/Element.cpp](stablehlo/reference/Element.cpp)
- [stablehlo/reference/Element.h](stablehlo/reference/Element.h)
- [stablehlo/reference/Ops.cpp](stablehlo/reference/Ops.cpp)
- [stablehlo/reference/Ops.h](stablehlo/reference/Ops.h)
- [stablehlo/tests/infer_stablehlo.mlir](stablehlo/tests/infer_stablehlo.mlir)
- [stablehlo/tests/ops_speculatability.mlir](stablehlo/tests/ops_speculatability.mlir)
- [stablehlo/tests/ops_stablehlo.mlir](stablehlo/tests/ops_stablehlo.mlir)
- [stablehlo/tests/ops_stablehlo_quantized.mlir](stablehlo/tests/ops_stablehlo_quantized.mlir)
- [stablehlo/tests/print_stablehlo.mlir](stablehlo/tests/print_stablehlo.mlir)
- [stablehlo/tests/print_types_invalid.mlir](stablehlo/tests/print_types_invalid.mlir)

</details>



The StableHLO Core Dialect serves as the foundation of the StableHLO project, defining the operation set and types used to express machine learning computations. It acts as a portability layer between ML frameworks (like TensorFlow, JAX, and PyTorch) and ML compilers (like XLA and IREE). This page explains the fundamental components, structure, and design of the dialect. For information about specific operations, see [Operations](#2.1).

## Dialect Structure and Definition

The StableHLO dialect is defined in the TableGen definition system and implemented in C++:

```mermaid
graph TD
    subgraph "Dialect Definition"
        StableHLO_Dialect["StableHLO Dialect Definition<br>(StablehloOps.td)"]
        Base["Base Definitions<br>(Base.td)"]
        Types["Type Definitions<br>(StablehloTypes.td)"]
        Enums["Enumerations<br>(StablehloEnums.td)"]
        Attrs["Attribute Definitions<br>(StablehloAttrs.td)"]
    end
    
    subgraph "C++ Implementation"
        OpsImpl["Operations Implementation<br>(StablehloOps.cpp)"]
        TypeInference["Type Inference<br>(TypeInference.cpp)"]
        Verification["Verification Logic<br>(embedded in StablehloOps.cpp)"]
    end
    
    StableHLO_Dialect --> OpsImpl
    Base --> OpsImpl
    Types --> OpsImpl
    Enums --> OpsImpl
    Attrs --> OpsImpl
    
    StableHLO_Dialect --> TypeInference
```

Sources: [stablehlo/dialect/StablehloOps.td:28-41](stablehlo/dialect/StablehloOps.td:28-41), [stablehlo/dialect/Base.td:17-24](stablehlo/dialect/Base.td:17-24)

The dialect is registered as `"stablehlo"` in the MLIR context and provides:

1. A set of well-defined operations
2. A specialized type system
3. Custom attributes
4. Type inference mechanisms
5. Verification logic

## Role in the ML Ecosystem

StableHLO was designed to serve as a stable interface between ML frameworks and ML compilers:

```mermaid
flowchart LR
    subgraph "Input Sources"
        MLFrameworks["ML Frameworks<br>(TensorFlow, JAX, PyTorch)"]
        MLIRCode["MLIR Code"]
    end

    subgraph "StableHLO Core"
        dialect["StableHLO Dialect"]
    end

    subgraph "Target Systems"
        MLCompilers["ML Compilers<br>(XLA, IREE)"]
        Interpreters["Reference Interpreter"]
    end

    MLFrameworks --> dialect
    MLIRCode --> dialect
    dialect --> MLCompilers
    dialect --> Interpreters
```

Sources: [docs/spec.md:3-11](docs/spec.md:3-11), [stablehlo/dialect/StablehloOps.td:32-37](stablehlo/dialect/StablehloOps.td:32-37)

## Type System

The StableHLO dialect works with a specialized type system that includes:

### Tensor Types

Tensors are the primary data structure in StableHLO, represented as `tensor<shape x element_type>`. For example:
- `tensor<2x3xf32>`: A 2×3 tensor of 32-bit floating-point values
- `tensor<?x5xi32>`: A tensor with dynamic first dimension and 5 elements in the second dimension, containing 32-bit integers

### Element Types

StableHLO supports several categories of element types:

| Category | Types | Examples |
|----------|-------|----------|
| Boolean | `i1` | `tensor<3xi1>` |
| Integer | Signed: `si2`, `si4`, `si8`, `si16`, `si32`, `si64`<br>Unsigned: `ui2`, `ui4`, `ui8`, `ui16`, `ui32`, `ui64` | `tensor<2x2xsi32>`, `tensor<3xui8>` |
| Floating-point | `f16`, `bf16`, `f32`, `f64`, and others | `tensor<4xf32>` |
| Complex | `complex<f32>`, `complex<f64>` | `tensor<2xcomplex<f32>>` |
| Quantized | `!quant.uniform<...>` | `tensor<2x3x!quant.uniform<i8:f32, 0.1:-30>>` |

### Special Types

- **Token Type**: Opaque values (`!stablehlo.token`) used for execution ordering
- **Tuple Type**: Heterogeneous collections (`tuple<...>`) of values

Sources: [docs/spec.md:103-226](docs/spec.md:103-226), [stablehlo/dialect/Base.td:50-64](stablehlo/dialect/Base.td:50-64)

## Operation Categories

StableHLO operations can be categorized as follows:

```mermaid
graph TD
    subgraph "StableHLO Operation Categories"
        Nullary["Nullary Operations<br>(constant, iota, create_token)"]
        Unary["Unary Elementwise Operations<br>(abs, ceil, floor, etc.)"]
        Binary["Binary Elementwise Operations<br>(add, multiply, divide, etc.)"]
        ControlFlow["Control Flow Operations<br>(if, while, case)"]
        TensorManipulation["Tensor Manipulation<br>(reshape, concatenate, slice)"]
        Communication["Communication Operations<br>(all_reduce, all_gather)"]
        ConvDot["Convolution & Dot Operations<br>(convolution, dot_general)"]
    end
```

Sources: [stablehlo/dialect/StablehloOps.td:63-99](stablehlo/dialect/StablehloOps.td:63-99), [stablehlo/dialect/StablehloOps.td:183-205](stablehlo/dialect/StablehloOps.td:183-205), [stablehlo/dialect/StablehloOps.td:793-822](stablehlo/dialect/StablehloOps.td:793-822)

### Operation Structure

Each StableHLO operation follows a consistent structure:

```
%result = "stablehlo.operation_name"(%operand1, %operand2) {
  attribute1 = value1,
  attribute2 = value2
} : (input_type1, input_type2) -> result_type
```

This structure consists of:
- A mnemonic (operation name) with the "stablehlo." namespace
- Input values (operands)
- Attributes (static parameters)
- An operation signature with input and result types

Source: [docs/spec.md:324-332](docs/spec.md:324-332)

## Type Inference System

The StableHLO dialect implements a comprehensive type inference system that determines result types based on input types and attributes:

```mermaid
flowchart TD
    OpDef["Operation Definition<br>(StablehloOps.td)"]
    OpCpp["Operation Implementation<br>(StablehloOps.cpp)"]
    TypeInf["Type Inference<br>(TypeInference.cpp)"]
    Result["Inferred Result Types"]
    
    OpDef --> |"Defines inference interface"| OpCpp
    OpCpp --> |"Calls inference function"| TypeInf
    TypeInf --> |"Produces"| Result
    Result --> |"Validated by"| OpCpp
```

Key principles of the type inference system:

1. **Shape propagation**: Computing output shapes from input shapes
2. **Element type compatibility**: Ensuring operand types are compatible
3. **Dynamism handling**: Supporting operations on tensors with dynamic shapes
4. **Quantization awareness**: Special handling for quantized tensors

Sources: [stablehlo/dialect/TypeInference.cpp:167-178](stablehlo/dialect/TypeInference.cpp:167-178), [stablehlo/dialect/TypeInference.cpp:360-432](stablehlo/dialect/TypeInference.cpp:360-432)

## Verification System

Each operation in StableHLO has verification logic that checks the validity of:

1. Operand and result types
2. Attribute values and constraints
3. Semantic properties

For example, the verification for `add` checks that:
- Both operands have compatible types
- For quantized types, storage types and expressed types match
- Quantization dimensions are consistent

The verification happens during operation creation and during passes that transform operations.

Sources: [stablehlo/dialect/StablehloOps.cpp:238-242](stablehlo/dialect/StablehloOps.cpp:238-242), [stablehlo/dialect/TypeInference.cpp:116-179](stablehlo/dialect/TypeInference.cpp:116-179)

## Compatibility Mechanisms

StableHLO includes mechanisms to determine compatibility between types:

1. **Type compatibility**: Whether two types can be used together in operations
   ```cpp
   bool isCompatibleForHloTypeInference(Type tp1, Type tp2)
   ```

2. **Element type compatibility**: Whether element types are compatible
   ```cpp
   bool isCompatibleElementTypeForHloTypeInference(Type tp1, Type tp2)
   ```

3. **Shape compatibility**: Whether shapes are compatible
   ```cpp
   LogicalResult verifyCompatibleShape(Type type1, Type type2)
   ```

These mechanisms handle special cases for dynamic shapes, quantized types, and other StableHLO-specific properties.

Sources: [stablehlo/dialect/Base.cpp:59-128](stablehlo/dialect/Base.cpp:59-128), [stablehlo/dialect/TypeInference.cpp:492-499](stablehlo/dialect/TypeInference.cpp:492-499)

## Integration with MLIR

StableHLO is implemented as an MLIR dialect and integrates with the MLIR ecosystem:

```mermaid
graph TD
    subgraph "MLIR Framework"
        MLIRDialect["MLIR Dialect Interface"]
        TypeInterface["Type Interfaces"]
        AttrInterface["Attribute Interfaces"]
        OpInterface["Operation Interfaces"]
        BytecodeInterface["Bytecode Interface"]
    end
    
    StableHLO["StableHLO Dialect"]
    
    MLIRDialect --> StableHLO
    StableHLO --> TypeInterface
    StableHLO --> AttrInterface
    StableHLO --> OpInterface
    StableHLO --> BytecodeInterface
```

StableHLO implements several MLIR interfaces:
- `InferTypeOpInterface`: For type inference
- `InferShapedTypeOpInterface`: For shape inference
- `SideEffectInterfaces`: For modeling operation effects
- `BytecodeDialectInterface`: For bytecode serialization

Sources: [stablehlo/dialect/StablehloOps.td:43-52](stablehlo/dialect/StablehloOps.td:43-52), [stablehlo/dialect/StablehloOps.cpp:110-113](stablehlo/dialect/StablehloOps.cpp:110-113)

## Implementation Details

The StableHLO dialect is implemented through several key components:

1. **Dialect Registration**: Registers the dialect with the MLIR context
   ```cpp
   void StableHLODialect::initialize() {
     // Register types, operations, etc.
   }
   ```

2. **Operation Definitions**: TableGen definitions that specify operation semantics, constraints, and traits
   ```tablegen
   def StableHLO_AddOp : StableHLO_BinaryElementwiseOp<"add", ...> {
     let summary = "Add operation";
     let description = [{...}];
   }
   ```

3. **Type System**: Definitions of types and type constraints
   ```tablegen
   def HLO_Tensor : ShapedContainerType<...>;
   def HLO_Pred : TypeAlias<I1, "bool">;
   ```

4. **Verification Logic**: C++ functions that verify operation validity
   ```cpp
   LogicalResult AddOp::verify() {
     return hlo::verifyAddOp(...);
   }
   ```

5. **Type Inference**: Functions to infer result types from operand types
   ```cpp
   LogicalResult inferAddOp(..., SmallVectorImpl<Type>& inferredReturnTypes) {
     // Infer return types
   }
   ```

Sources: [stablehlo/dialect/StablehloOps.td:823-859](stablehlo/dialect/StablehloOps.td:823-859), [stablehlo/dialect/StablehloOps.cpp:222-242](stablehlo/dialect/StablehloOps.cpp:222-242)

## Summary

The StableHLO Core Dialect provides a robust foundation for representing ML computations in a portable way. It features:

1. A comprehensive type system with support for tensors, primitive types, and specialized types
2. A wide range of operations covering elementary math, tensor manipulation, and ML-specific computations
3. Type inference capabilities that handle static and dynamic shapes
4. Thorough verification to ensure well-formed operations
5. Seamless integration with the MLIR ecosystem

This core dialect enables StableHLO to serve as an effective portability layer between ML frameworks and compilers, facilitating interoperability in the ML ecosystem.

---

