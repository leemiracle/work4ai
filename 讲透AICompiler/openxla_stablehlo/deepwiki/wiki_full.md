# Page: StableHLO Overview

# StableHLO Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build_tools/build_mlir.sh](build_tools/build_mlir.sh)
- [cmake/SetupSanitizers.cmake](cmake/SetupSanitizers.cmake)
- [docs/awesome.md](docs/awesome.md)
- [docs/bytecode.md](docs/bytecode.md)
- [docs/compatibility.md](docs/compatibility.md)
- [docs/governance.md](docs/governance.md)
- [docs/images/assets/stablehlo_ecosystem.svg](docs/images/assets/stablehlo_ecosystem.svg)
- [docs/images/assets/stablehlo_ecosystem_dark.svg](docs/images/assets/stablehlo_ecosystem_dark.svg)
- [docs/reference.md](docs/reference.md)
- [docs/reference_checklist.md](docs/reference_checklist.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/spec_checklist.md](docs/spec_checklist.md)
- [docs/type_inference.md](docs/type_inference.md)
- [docs/vhlo.md](docs/vhlo.md)
- [docs/vhlo_checklist.md](docs/vhlo_checklist.md)
- [rfcs/20220912-compatibility.md](rfcs/20220912-compatibility.md)
- [rfcs/images/20220912-compatibility/version_dialect.png](rfcs/images/20220912-compatibility/version_dialect.png)
- [stablehlo/integrations/python/setup.py](stablehlo/integrations/python/setup.py)

</details>



This document provides a technical introduction to StableHLO, its architecture, and key components. StableHLO is a high-level operation set for machine learning (ML) models that serves as a portability layer between ML frameworks and ML compilers. For detailed information about the StableHLO dialect operations, see [Core Dialect](#2).

## Purpose and Scope

StableHLO enables interoperability between ML frameworks (such as TensorFlow, JAX, and PyTorch) and ML compilers (such as XLA, IREE, and Google AI Edge). ML frameworks produce StableHLO programs, which ML compilers can then consume, creating a standardized interface between these ecosystems.

The key goals of StableHLO include:

- Providing a stable, versioned ML operation set with compatibility guarantees
- Simplifying ML development by enhancing interoperability
- Serving as a reference implementation for ML operations

```mermaid
flowchart LR
    subgraph "ML Frameworks"
        tf["TensorFlow"]
        jax["JAX"]
        pytorch["PyTorch"]
    end

    subgraph "StableHLO"
        stablehlo["StableHLO Dialect"]
        vhlo["VHLO (Versioning)"]
        compatibility["Compatibility Layer"]
    end

    subgraph "ML Compilers"
        xla["XLA"]
        iree["IREE"]
        edge["Google AI Edge"]
        other["Other Targets"]
    end

    tf --> stablehlo
    jax --> stablehlo
    pytorch --> stablehlo

    stablehlo <--> vhlo
    vhlo --> compatibility

    stablehlo --> xla
    stablehlo --> iree
    stablehlo --> edge
    stablehlo --> other
```

Sources: [README.md:15-33](), [docs/awesome.md:12-16](), [docs/compatibility.md:1-32]()

## Core Architecture

StableHLO is built on the MLIR infrastructure and consists of several key components organized into functional groups:

```mermaid
graph TD
    subgraph "Core StableHLO"
        dialect["StableHLO Dialect Definition\n(StablehloOps.td, Base.td)"]
        ops["StableHLO Operations\n(StablehloOps.cpp)"]
        typeInf["Type Inference System\n(TypeInference.cpp)"]
    end

    subgraph "Versioning & Compatibility"
        vhlo["VHLO Dialect & Versioning\n(Version.h, VhloDialect.td)"]
        conversion["StableHLO-VHLO Conversion"]
        compat["Compatibility Framework"]
    end

    subgraph "Execution & Serialization"
        interp["Reference Interpreter"]
        tensor["Tensor Implementation"]
        translate["stablehlo-translate Tool"]
        bytecode["Bytecode Serialization"]
    end

    dialect --> ops
    dialect --> typeInf
    ops --> typeInf
    
    dialect --> vhlo
    vhlo --> conversion
    vhlo --> compat
    
    dialect --> interp
    ops --> interp
    interp --> tensor
    vhlo --> bytecode
    bytecode --> translate
```

Sources: [README.md:15-33](), [docs/reference.md:1-12](), [docs/vhlo.md:6-18]()

## Key Components

### StableHLO Dialect

The StableHLO dialect is the core component defining operations, types, and attributes that make up the StableHLO operation set. It provides a comprehensive set of ML operations with well-defined semantics.

- **Operations**: Defined in [stablehlo/dialect/StablehloOps.td](), implemented in [stablehlo/dialect/StablehloOps.cpp]()
- **Type System**: Includes tensor types, element types, and type inference mechanisms
- **Verification**: Runtime checks to ensure operation validity

Sources: [docs/spec_checklist.md:10-31](), [docs/type_inference.md:1-18]()

### VHLO Dialect (Versioning)

The VHLO (Versioned StableHLO) Dialect is used for serialization and stability. It provides a snapshot of the StableHLO dialect at specific versions by maintaining versioned operations, types, and attributes.

```mermaid
flowchart TD
    subgraph "Versioning System"
        current["Current StableHLO Version"]
        vhlo["VHLO Intermediate Representation"]
        bytecode["MLIR Bytecode Format"]
    end

    subgraph "Compatibility"
        backward["Backward Compatibility (5 years)"]
        forward["Forward Compatibility (2 years)"]
    end

    current --> vhlo
    vhlo --> bytecode
    backward --> vhlo
    forward --> vhlo
```

Key characteristics of VHLO:
- **Add-only dialect**: Once features are added, they cannot be modified in semantically impacting ways
- **Version tracking**: Each operation, type, and attribute is versioned
- **Conversion support**: Provides mechanisms for upgrading and downgrading between versions

Sources: [docs/vhlo.md:6-44](), [docs/compatibility.md:18-39](), [docs/vhlo_checklist.md:1-73]()

### Compatibility Framework

StableHLO provides strong compatibility guarantees through its versioning system:

- **Backward compatibility (5 years)**: Programs serialized by old versions can be deserialized by new versions
- **Forward compatibility (2 years)**: Programs serialized by new versions can be deserialized by old versions if not using new features

This is implemented through:
- **Version management**: Tracking in [stablehlo/dialect/Version.h]()
- **Portable artifacts**: Serialized using MLIR bytecode format
- **Compatibility APIs**: Available in C++ ([stablehlo/api/PortableApi.h]()) and Python

Sources: [docs/compatibility.md:8-38](), [rfcs/20220912-compatibility.md:89-116](), [docs/bytecode.md:1-19]()

### Reference Interpreter

The reference interpreter provides a standard implementation of StableHLO semantics, allowing execution of StableHLO programs for testing and validation.

```mermaid
flowchart TD
    subgraph "Interpreter Components"
        tensor["Tensor Class\n(stablehlo/reference/Tensor.cpp)"]
        element["Element Class\n(stablehlo/reference/Element.cpp)"]
        eval["Eval Functions\n(stablehlo/reference/Ops.cpp)"]
    end

    subgraph "Data Flow"
        input["StableHLO Program"]
        execution["Function Execution"]
        output["Evaluated Results"]
    end

    input --> execution
    execution --> eval
    eval --> tensor
    tensor --> element
    execution --> output
```

Key features of the interpreter:
- **Data model**: Uses `Tensor` and `Element` classes for representing tensors and their elements
- **Execution semantics**: Implements the execution semantics for each StableHLO operation
- **Testing utility**: Provides a way to verify operation correctness

Sources: [docs/reference.md:4-68](), [docs/reference_checklist.md:1-15]()

### Serialization

StableHLO uses the MLIR Bytecode Format for serialization, which provides:
- Efficient serialization speed and size
- Memory mapping capabilities
- Version management

The serialization process follows this workflow:

```mermaid
flowchart TD
    subgraph "Serialization Flow"
        stablehlo["StableHLO Program"]
        vhlo["VHLO (Versioned)"]
        artifact["Portable Artifact (.mlir.bc)"]
        deserialize["Deserialized Program"]
    end

    stablehlo -- "Convert to VHLO" --> vhlo
    vhlo -- "Serialize to bytecode" --> artifact
    artifact -- "Deserialize" --> vhlo
    vhlo -- "Convert to StableHLO" --> deserialize
```

Sources: [docs/compatibility.md:40-64](), [docs/bytecode.md:4-18]()

## Dialect Conversions

StableHLO interacts with other dialects through conversion mechanisms:

- **CHLO (Client HLO)**: Higher-level operations that can be lowered to StableHLO
- **TOSA**: A target dialect for hardware acceleration
- **Linalg**: A dialect for linear algebra operations

These conversions enable StableHLO to connect with various ML frameworks and compilers.

Sources: [README.md:27-28]()

## Data Flow Architecture

The following diagram illustrates the data flow through the StableHLO ecosystem:

```mermaid
flowchart TD
    subgraph "Input Sources"
        mlFrameworks["ML Frameworks\n(TensorFlow, JAX, PyTorch)"]
        mlirCode["MLIR Code"]
    end

    subgraph "StableHLO Core"
        stablehlo["StableHLO Dialect"]
        vhlo["VHLO (Versioned StableHLO)"]
        chlo["CHLO (Client HLO)"]
    end

    subgraph "Processing"
        optimization["Optimization Passes"]
        interpretation["Reference Interpreter"]
        serialization["Serialization"]
    end

    subgraph "Output Targets"
        mlCompilers["ML Compilers\n(XLA, IREE)"]
        portableArtifact["Portable Artifact\n(.mlir.bc)"]
        edgeDeployment["Edge Device Deployment"]
    end

    mlFrameworks --> chlo & stablehlo
    mlirCode --> stablehlo

    chlo --> stablehlo
    stablehlo <--> vhlo

    stablehlo --> optimization
    stablehlo --> interpretation
    stablehlo <--> serialization
    vhlo <--> serialization
    
    serialization --> portableArtifact
    portableArtifact --> mlCompilers
    portableArtifact --> edgeDeployment
```

Sources: [README.md:15-33](), [docs/awesome.md:47-61]()

## Tools and Utilities

### stablehlo-translate Tool

The `stablehlo-translate` tool is the primary interface for working with StableHLO programs:

- **Serialization**: Convert StableHLO programs to portable artifacts
- **Deserialization**: Convert portable artifacts back to StableHLO programs
- **Interpretation**: Execute StableHLO programs for testing

Example usage:
```bash
# Serialize a StableHLO program to a portable artifact
stablehlo-translate --serialize file.mlir --target=0.9.0 > artifact.mlir.bc

# Deserialize a portable artifact
stablehlo-translate --deserialize artifact.mlir.bc

# Interpret a StableHLO program
stablehlo-translate --interpret program.mlir
```

Sources: [docs/compatibility.md:49-59](), [docs/reference.md:126-129]()

### Python Bindings

StableHLO provides Python bindings with:
- Serialization and deserialization functions
- Version management utilities
- Program evaluation capabilities

These can be installed via pip or built from source.

Sources: [README.md:150-184](), [docs/compatibility.md:137-163](), [stablehlo/integrations/python/setup.py:1-58]()

## Build System

StableHLO can be built in three different modes:

1. **Standalone Build**: Building MLIR as part of StableHLO
2. **External Project Build**: StableHLO built as an external LLVM project
3. **Embedded Build**: StableHLO built as part of another MLIR project

The build configuration is managed through CMake, with options for enabling Python bindings, strict build requirements, and various sanitizers.

Sources: [CMakeLists.txt:56-74](), [README.md:35-148](), [build_tools/build_mlir.sh:1-70](), [cmake/SetupSanitizers.cmake:15-54]()

## Community and Ecosystem

StableHLO is part of the OpenXLA ecosystem, which aims to defragment tools between frontend frameworks and hardware backends. The project works towards establishing an open governance model similar to LLVM.

Community interaction occurs through:
- GitHub issues and pull requests
- The OpenXLA discussion forum
- The #stablehlo channel on the OpenXLA Discord server

Sources: [README.md:192-201](), [docs/governance.md:1-15](), [CONTRIBUTING.md:1-83](), [docs/awesome.md:12-16](), [docs/roadmap.md:1-58]()

---

# Page: Core Dialect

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

# Page: Operations

# Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [docs/status.md](docs/status.md)
- [stablehlo/dialect/Base.cpp](stablehlo/dialect/Base.cpp)
- [stablehlo/dialect/Base.h](stablehlo/dialect/Base.h)
- [stablehlo/dialect/Base.td](stablehlo/dialect/Base.td)
- [stablehlo/dialect/StablehloOps.cpp](stablehlo/dialect/StablehloOps.cpp)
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

</details>



This page catalogs and explains the operations defined in the StableHLO dialect. StableHLO operations represent a well-defined set of high-level machine learning operations that form the foundation of StableHLO as a portability layer between ML frameworks and ML compilers. For information about the StableHLO type system, see [Type System](#2.2).

## Operation Categories

StableHLO operations are organized into several categories based on their behavior and semantics:

```mermaid
flowchart TD
    subgraph "StableHLO Operations"
        direction TB
        root["StableHLO Op"]
        nullary["Nullary Operations"]
        unary["Unary Elementwise Operations"]
        binary["Binary Elementwise Operations"]
        control["Control Flow Operations"]
        collective["Collective Operations"]
        tensor["Tensor Manipulation"]
        conv["Convolution Operations"]
        reduce["Reduction Operations"]
        other["Other Specialized Operations"]
        
        root --> nullary
        root --> unary
        root --> binary
        root --> control
        root --> collective
        root --> tensor
        root --> conv
        root --> reduce
        root --> other
        
        nullary --> constant["constant\niota\ncreate_token"]
        unary --> abs["abs\nceiling\nfloor\nsqrt\n..."]
        binary --> add["add\nsubtract\nmultiply\ndivide\n..."]
        control --> ifop["if\nwhile\ncase"]
        collective --> allreduce["all_reduce\nall_gather\nall_to_all"]
        tensor --> reshape["reshape\nbroadcast_in_dim\ntranspose"]
        conv --> convolution["convolution\ndot_general"]
        reduce --> reduce["reduce\nreduce_window"]
    end
```

Sources: [stablehlo/dialect/StablehloOps.td:26-27](). [stablehlo/dialect/StablehloOps.td:63-64](). [stablehlo/dialect/StablehloOps.td:182-183](). [stablehlo/dialect/StablehloOps.td:788-792]().

### Base Operation Class

All StableHLO operations inherit from the base `StableHLO_Op` class, which defines common functionality and traits. The dialect uses the `stablehlo` prefix in MLIR IR.

```mermaid
classDiagram
    class StableHLO_Dialect {
        name = "stablehlo"
        cppNamespace = "::mlir::stablehlo"
    }
    
    class StableHLO_Op {
        string mnemonic
        list~Trait~ traits
        isCompatibleReturnTypes(TypeRange, TypeRange)
    }
    
    StableHLO_Dialect -- StableHLO_Op
```

Sources: [stablehlo/dialect/StablehloOps.td:28-41](). [stablehlo/dialect/StablehloOps.td:43-53]().

## Operation Structure

### Common Operation Format

StableHLO operations follow a consistent structure in the MLIR text format:

```
%output = "stablehlo.op_name"(%input1, %input2) {attr1 = value1} : (input_type1, input_type2) -> output_type
```

The operation consists of:
- Mnemonic: The name of the operation prefixed with `stablehlo.`
- Inputs: The operands passed to the operation 
- Attributes: Additional compile-time known parameters
- Types: Input and output types that define the operation signature

For operations with regions (such as control flow operations), nested operations appear within braces.

Sources: [docs/spec.md:314-332](). [docs/spec.md:333-362]().

### Type Inference

Most StableHLO operations implement the `InferTypeOpInterface` to determine their result types based on input types and attributes. Type inference is a key mechanism that allows StableHLO programs to be well-typed.

```mermaid
flowchart TD
    op["StableHLO Operation"]
    typeInference["Type Inference System"]
    inputs["Input Types"]
    attributes["Attributes"]
    resultType["Result Type"]
    
    inputs --> typeInference
    attributes --> typeInference
    typeInference --> resultType
    op --> inputs
    op --> attributes
    op --> resultType
```

Sources: [stablehlo/dialect/TypeInference.cpp:1-17](). [stablehlo/dialect/TypeInference.h:16-19]().

## Nullary Operations

Nullary operations don't take any tensor inputs but generate tensor outputs.

### constant

The `constant` operation produces a tensor from a compile-time known value.

```
%output = stablehlo.constant dense<[[0.0, 1.0], [2.0, 3.0]]> : tensor<2x2xf32>
```

The value is specified as an `ElementsAttr` in the operation.

Sources: [stablehlo/dialect/StablehloOps.td:67-99](). [stablehlo/dialect/StablehloOps.cpp:270-341]().

### iota

The `iota` operation fills a tensor with incrementing values along a specified dimension.

```
%output = stablehlo.iota dim = 0 : tensor<4x5xi32>
```

The `iota_dimension` attribute specifies which dimension to fill with incrementing values.

Sources: [stablehlo/dialect/StablehloOps.td:101-124](). [docs/spec.md:567-605]().

## Unary Elementwise Operations

Unary elementwise operations apply a function to each element of the input tensor independently and produce an output tensor of the same shape.

```mermaid
flowchart LR
    subgraph "Unary Elementwise Pattern"
        input["Input Tensor"]
        op["Operation (abs, sqrt, etc.)"]
        output["Output Tensor"]
        
        input --> op --> output
        
        subgraph "Per-Element Processing"
            direction TB
            in["Input Element"] --> func["Function"] --> out["Output Element"]
        end
    end
```

Sources: [stablehlo/dialect/StablehloOps.td:186-201](). [stablehlo/reference/Ops.cpp:34-35]().

### abs

Performs element-wise absolute value operation.

```
%result = stablehlo.abs %operand : tensor<3xi32>
```

Handles signed integers, floats, and complex numbers appropriately.

Sources: [stablehlo/dialect/StablehloOps.td:208-225](). [docs/spec.md:566-605]().

### ceil

Performs element-wise ceiling operation, rounding values up to the nearest integer.

```
%result = stablehlo.ceil %operand : tensor<5xf32>
```

Sources: [stablehlo/dialect/StablehloOps.td:255-269](). [docs/spec.md:388-403]().

### floor

Performs element-wise floor operation, rounding values down to the nearest integer.

```
%result = stablehlo.floor %operand : tensor<2xf32>
```

Sources: [stablehlo/dialect/StablehloOps.td:388-403](). [docs/spec.md:388-403]().

### sqrt

Performs element-wise square root operation.

```
%result = stablehlo.sqrt %operand : tensor<2x2xf32>
```

Sources: [stablehlo/dialect/StablehloOps.td:707-732](). [docs/spec.md:707-732]().

### exp (exponential)

Performs element-wise exponential operation.

```
%result = stablehlo.exponential %operand : tensor<2x2xf64>
```

Sources: [stablehlo/dialect/StablehloOps.td:334-359](). [docs/spec.md:334-359]().

### log

Performs element-wise natural logarithm.

```
%result = stablehlo.log %operand : tensor<2x2xf64>
```

Sources: [stablehlo/dialect/StablehloOps.td:447-472](). [docs/spec.md:447-472]().

### Other Unary Operations

StableHLO provides many other unary elementwise operations including: 
- `convert` - Converts between element types
- `cosine` - Trigonometric cosine
- `sine` - Trigonometric sine
- `tanh` - Hyperbolic tangent
- `negate` - Numerical negation
- `sign` - Returns the sign of the operand

Sources: [stablehlo/dialect/StablehloOps.td:207-787](). [stablehlo/reference/Ops.h:34-155]().

## Binary Elementwise Operations

Binary elementwise operations apply a function to corresponding elements of two input tensors and produce an output tensor.

```mermaid
flowchart LR
    subgraph "Binary Elementwise Pattern"
        input1["Input Tensor 1"]
        input2["Input Tensor 2"]
        op["Operation (add, multiply, etc.)"]
        output["Output Tensor"]
        
        input1 --> op
        input2 --> op
        op --> output
        
        subgraph "Per-Element Processing"
            direction TB
            in1["Input Element 1"] --> |"+"| func["Function"] 
            in2["Input Element 2"] --> |"+"| func
            func --> out["Output Element"]
        end
    end
```

Sources: [stablehlo/dialect/StablehloOps.td:793-797](). [stablehlo/reference/Ops.cpp:36]().

### add

Performs element-wise addition.

```
%result = stablehlo.add %lhs, %rhs : tensor<2x2xi32>
```

Supports integers, floats, complex numbers, and quantized types.

Sources: [stablehlo/dialect/StablehloOps.td:823-862](). [stablehlo/dialect/StablehloOps.cpp:222-242](). [docs/spec.md:608-654]().

### multiply

Performs element-wise multiplication.

```
%result = stablehlo.multiply %lhs, %rhs : tensor<2xi32>
```

Sources: [stablehlo/dialect/StablehloOps.td:964-978](). [docs/spec.md:967-980]().

### divide

Performs element-wise division.

```
%result = stablehlo.divide %lhs, %rhs : tensor<4xf32>
```

Sources: [stablehlo/dialect/StablehloOps.td:912-927](). [docs/spec.md:913-930]().

### Other Binary Operations

StableHLO provides many other binary elementwise operations including:
- `subtract` - Element-wise subtraction
- `maximum` - Element-wise maximum
- `minimum` - Element-wise minimum
- `power` - Element-wise exponentiation
- `remainder` - Element-wise remainder of division
- Binary bitwise operations: `and`, `or`, `xor`, etc.

Sources: [stablehlo/dialect/StablehloOps.td:788-1283](). [stablehlo/reference/Ops.h:36-53]().

## Control Flow Operations

Control flow operations allow for conditional and iterative execution patterns in StableHLO programs.

```mermaid
flowchart TD
    subgraph "Control Flow Operations"
        if["if"]
        while["while"]
        case["case"]
        
        cond["Condition"] --> if
        if -->|"true"| thenRegion["Then Region"]
        if -->|"false"| elseRegion["Else Region"]
        
        whileCond["While Condition"] --> while
        while --> whileBody["While Body"]
        whileBody --> while
        
        index["Index"] --> case
        case --> branch1["Branch 1"]
        case --> branch2["Branch 2"]
        case --> branchN["Branch N"]
    end
```

Sources: [stablehlo/reference/Ops.h:55-57](). [docs/spec.md]().

### if

Conditionally executes one of two regions based on a boolean condition.

```
%results = "stablehlo.if"(%pred) ({
    // True branch
    "stablehlo.return"(%true_value) : (tensor<f32>) -> ()
}, {
    // False branch
    "stablehlo.return"(%false_value) : (tensor<f32>) -> ()
}) : (tensor<i1>) -> tensor<f32>
```

Sources: [stablehlo/reference/Ops.h:111-114]().

### while

Executes a body region repeatedly while a condition is true.

```
%results = "stablehlo.while"(%initial_val) ({
    // Condition region
    %predicate = "stablehlo.compare"(%val, %limit) {comparison_direction = "LT"} : (tensor<i32>, tensor<i32>) -> tensor<i1>
    "stablehlo.return"(%predicate) : (tensor<i1>) -> ()
}, {
    // Body region
    %incremented = "stablehlo.add"(%val, %step) : (tensor<i32>, tensor<i32>) -> tensor<i32>
    "stablehlo.return"(%incremented) : (tensor<i32>) -> ()
}) : (tensor<i32>) -> tensor<i32>
```

Sources: [stablehlo/reference/Ops.h:153-155]().

### case

Executes one of multiple regions based on an index value.

```
%result = "stablehlo.case"(%index) ({
    // Branch 0
    "stablehlo.return"(%branch0_value) : (tensor<f32>) -> ()
}, {
    // Branch 1
    "stablehlo.return"(%branch1_value) : (tensor<f32>) -> ()
}) : (tensor<i32>) -> tensor<f32>
```

Sources: [stablehlo/reference/Ops.h:55-57]().

## Tensor Manipulation Operations

These operations change the shape, dimensions, or organization of tensors without changing the elements themselves.

### reshape

Reshapes a tensor to a new shape.

```
%result = stablehlo.reshape %operand : (tensor<2x3xf32>) -> tensor<6xf32>
```

The total number of elements must remain the same.

Sources: [docs/spec.md]().

### broadcast_in_dim

Broadcasts a tensor along specified dimensions to a larger shape.

```
%result = stablehlo.broadcast_in_dim %operand, dims = [1] : (tensor<3xf32>) -> tensor<2x3x4xf32>
```

The `dims` attribute specifies which dimensions of the result correspond to dimensions of the input.

Sources: [stablehlo/reference/Ops.h:53-54]().

### transpose

Permutes the dimensions of a tensor.

```
%result = stablehlo.transpose %operand, dims = [1, 0] : (tensor<2x3xf32>) -> tensor<3x2xf32>
```

The `dims` attribute specifies the permutation of dimensions.

Sources: [stablehlo/reference/Ops.h:151-152]().

## Convolution Operations

Convolution operations are fundamental to many neural network architectures, especially for processing structured data like images.

### convolution

The `convolution` operation performs a general n-dimensional convolution.

```
%result = stablehlo.convolution(%input, %kernel)
         dim_numbers = [b, 0, 1, f]x[0, 1, i, o]->[b, 0, 1, f],
         window = {stride = [1, 1], pad = [[1, 1], [1, 1]],
           lhs_dilate = [1, 1], rhs_dilate = [1, 1]}
         {batch_group_count = 1 : i64, feature_group_count = 1 : i64} :
       (tensor<1x8x8x207xf32>, tensor<3x3x207x16xf32>) -> tensor<1x8x8x16xf32>
```

The operation is highly configurable with attributes specifying dimension numbers, window configuration, padding, striding, and dilation.

Sources: [stablehlo/reference/Ops.cpp:242-285](). [stablehlo/dialect/TypeInference.cpp:105-115]().

### dot_general

The `dot_general` operation performs a generalized dot product between tensors.

```
%result = stablehlo.dot_general %lhs, %rhs,
         batching_dims = [0] x [0],
         contracting_dims = [2] x [1] :
         (tensor<2x3x4xf32>, tensor<2x4x5xf32>) -> tensor<2x3x5xf32>
```

It allows for batched matrix multiplication with configurable batching and contracting dimensions.

Sources: [stablehlo/reference/Ops.h:88-93]().

## Reduction Operations

Reduction operations combine multiple elements of a tensor along specified dimensions.

### reduce

The `reduce` operation applies a reduction function along specified dimensions.

```
%result = stablehlo.reduce %input, %init_value, dimensions = [1, 2] : (tensor<3x4x5xf32>, tensor<f32>) -> tensor<3xf32>
```

The operation includes a nested region that defines the reduction function.

Sources: [stablehlo/reference/Ops.cpp:129-157](). [stablehlo/reference/Ops.h:128-130]().

### reduce_window

The `reduce_window` operation applies a sliding window reduction.

```
%result = stablehlo.reduce_window(%input, %init_value)
          window_dimensions = [1, 2, 2, 1], window_strides = [1, 1, 1, 1],
          padding = [[0, 0], [0, 1], [0, 1], [0, 0]] : 
          (tensor<1x8x8x64xf32>, tensor<f32>) -> tensor<1x7x7x64xf32>
```

Similar to `reduce`, it includes a region for the reduction function, but applies it over windows instead of entire dimensions.

Sources: [stablehlo/reference/Ops.h:131-135]().

## Collective Operations

Collective operations involve communication between multiple devices or processes.

### all_reduce

The `all_reduce` operation performs a reduction across multiple devices.

```
%result = stablehlo.all_reduce(%operand) ({
  ^bb0(%lhs: tensor<f32>, %rhs: tensor<f32>):
    %sum = stablehlo.add %lhs, %rhs : tensor<f32>
    stablehlo.return %sum : tensor<f32>
}) {replica_groups = dense<[[0, 1, 2, 3]]> : tensor<1x4xi64>} : 
   (tensor<10xf32>) -> tensor<10xf32>
```

The operation includes a region defining the reduction operation and configuration for grouping replicas.

Sources: [stablehlo/tests/ops_stablehlo.mlir:20-31](). [stablehlo/reference/Ops.h:42-45]().

### all_gather

The `all_gather` operation collects values from multiple devices along a specified dimension.

```
%result = stablehlo.all_gather %operand, 
          all_gather_dim = 0, 
          replica_groups = dense<[[0, 1, 2, 3]]> : tensor<1x4xi64> :
          (tensor<1x2xf32>) -> tensor<4x2xf32>
```

Sources: [stablehlo/reference/Ops.h:37-41]().

### all_to_all

The `all_to_all` operation exchanges data between devices.

```
%result = stablehlo.all_to_all %operand, 
          split_dimension = 1, 
          concat_dimension = 0, 
          split_count = 4, 
          replica_groups = dense<[[0, 1, 2, 3]]> : tensor<1x4xi64> :
          (tensor<4x16xf32>) -> tensor<16x4xf32>
```

The operation splits input data along one dimension and concatenates the received pieces along another dimension.

Sources: [stablehlo/reference/Ops.h:46-49]().

## Conclusion

This page has provided an overview of the operations defined in the StableHLO dialect. These operations form the foundation of StableHLO as a portability layer between ML frameworks and compilers. The operations are designed to represent high-level machine learning constructs with well-defined semantics, enabling interoperability between different systems.

For more detailed information about specific operations, refer to the [StableHLO Specification](https://github.com/openxla/stablehlo/blob/main/docs/spec.md), which contains comprehensive documentation of the semantics, constraints, and examples for each operation.

Sources: [docs/spec.md:1-24](). [stablehlo/dialect/StablehloOps.td:1-15]().

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stablehlo/dialect/Base.cpp](stablehlo/dialect/Base.cpp)
- [stablehlo/dialect/Base.h](stablehlo/dialect/Base.h)
- [stablehlo/dialect/Base.td](stablehlo/dialect/Base.td)
- [stablehlo/dialect/StablehloOps.cpp](stablehlo/dialect/StablehloOps.cpp)
- [stablehlo/dialect/TypeInference.cpp](stablehlo/dialect/TypeInference.cpp)
- [stablehlo/dialect/TypeInference.h](stablehlo/dialect/TypeInference.h)
- [stablehlo/tests/infer_stablehlo.mlir](stablehlo/tests/infer_stablehlo.mlir)
- [stablehlo/tests/ops_speculatability.mlir](stablehlo/tests/ops_speculatability.mlir)
- [stablehlo/tests/ops_stablehlo.mlir](stablehlo/tests/ops_stablehlo.mlir)
- [stablehlo/tests/ops_stablehlo_quantized.mlir](stablehlo/tests/ops_stablehlo_quantized.mlir)

</details>



The StableHLO type system provides a rich set of types for representing tensor data and supporting operations in machine learning models. This page documents the types available in StableHLO, the mechanisms for type checking and compatibility, and how type inference works within the dialect.

## Types Overview

The StableHLO type system consists of several categories of types, all building upon MLIR's type system foundation. The core types work together to represent both the data and control flow in ML programs.

```mermaid
graph TD
    subgraph "StableHLO Type Hierarchy"
        Root["StableHLO Types"]
        
        Primitive["Primitive Types"]
        Composite["Composite Types"]
        Special["Special Types"]
        
        Root --> Primitive
        Root --> Composite
        Root --> Special
        
        Primitive --> Int["Integer Types<br>(2/4/8/16/32/64-bit)"]
        Primitive --> Float["Float Types<br>(4/6/8/16/32/64-bit)"]
        Primitive --> Pred["Predicate Type<br>(boolean)"]
        Primitive --> Complex["Complex Types"]
        
        Composite --> Tensor["Tensor Types"]
        Composite --> Tuple["Tuple Types"]
        
        Tensor --> StaticTensor["Static Shape Tensors"]
        Tensor --> DynamicTensor["Dynamic Shape Tensors"]
        Tensor --> BoundedTensor["Bounded Dynamic Tensors"]
        
        Tensor --> QTensor["Quantized Tensors"]
        QTensor --> PerTensorQ["Per-Tensor Quantized"]
        QTensor --> PerAxisQ["Per-Axis Quantized"]
        
        Special --> Token["Token Type"]
    end
```

Sources: [stablehlo/dialect/Base.td:50-154](), [stablehlo/dialect/Base.h:50-60]()

### Primitive Types

StableHLO supports a variety of primitive element types:

| Category | Types | Description |
|----------|-------|-------------|
| Integer  | `i2`, `i4`, `i8`, `i16`, `i32`, `i64`, `ui2`, `ui4`, `ui8`, `ui16`, `ui32`, `ui64` | Signed and unsigned integers of various bit widths |
| Float    | `f4e2m1fn`, `f6e2m3fn`, `f6e3m2fn`, `f8e3m4`, `f8e4m3`, `f8e4m3fn`, `f8e4m3fnuz`, `f8e4m3b11fnuz`, `f8e5m2`, `f8e5m2fnuz`, `f8e8m0fnu`, `f16`, `bf16`, `f32`, `f64` | Floating-point types of various formats |
| Predicate | `i1` (aliased as `pred`) | Boolean type |
| Complex | `complex<f32>`, `complex<f64>` | Complex number types |

Primitive types form the building blocks for tensor element types and are used to represent data values within StableHLO operations.

Sources: [stablehlo/dialect/Base.td:50-64]()

### Tensor Types

Tensors are the primary data structure in StableHLO, represented as multi-dimensional arrays of elements. StableHLO supports several tensor variants:

1. **Static Shape Tensors**: Tensors with fully known dimensions at compile time.
2. **Dynamic Shape Tensors**: Tensors with dimensions that are unknown until runtime.
3. **Bounded Dynamic Tensors**: Tensors with dynamic dimensions that have known upper bounds.

```mermaid
graph LR
    subgraph "Tensor Type Examples"
        Static["Static Tensor<br>tensor<2x3xf32>"]
        Dynamic["Dynamic Tensor<br>tensor<?x?xf32>"]
        PartiallyDynamic["Partially Dynamic<br>tensor<2x?xf32>"]
        Bounded["Bounded Dynamic<br>tensor<?x?xf32, #stablehlo.bounds<2,4>>"]
    end
```

Sources: [stablehlo/dialect/Base.td:158-196](), [stablehlo/dialect/Base.h:50-60]()

### Quantized Types

StableHLO supports quantized tensor types for efficient model representation. There are two main categories:

1. **Per-Tensor Quantized Types**: Same quantization parameters apply to the entire tensor.
2. **Per-Axis Quantized Types**: Different quantization parameters for each slice along a specific dimension.

Quantized types are parameterized by:
- Storage type (e.g., i8, i16)
- Expressed type (typically f32)
- Scale and zero point values
- For per-axis types, a quantization dimension

Example quantized type: `tensor<2x3x!quant.uniform<i8:f32, 0.1:42>>`

Sources: [stablehlo/dialect/Base.td:67-152](), [stablehlo/dialect/TypeInference.cpp:84-114]()

### Special Types

StableHLO defines a token type (`!stablehlo.token`) that represents synchronization points between operations with side effects, such as infeed/outfeed operations.

Sources: [stablehlo/dialect/Base.td:155]()

## Type Compatibility and Constraints

StableHLO includes a robust system for determining type compatibility, which is essential for operation verification and type inference.

### Type Compatibility Rules

Type compatibility in StableHLO is more flexible than strict type equality, accounting for:

1. **Dynamism**: Dynamic and static shapes can be compatible if their static parts match.
2. **Quantization**: Quantized types have specific compatibility rules.
3. **Floating-point precision**: Different precision floating-point types can sometimes be compatible.

```mermaid
flowchart TD
    Start["Type Compatibility Check"] --> ShapeCheck{"Check Shape Compatibility"}
    ShapeCheck -- "Compatible" --> ElementCheck{"Check Element Type"}
    ShapeCheck -- "Incompatible" --> Fail["Incompatible Types"]
    
    ElementCheck -- "Same Type" --> Success["Compatible Types"]
    ElementCheck -- "Different Type" --> SpecialCases{"Special Cases"}
    
    SpecialCases -- "Float Precision" --> FloatCheck{"Ignore Precision?"}
    SpecialCases -- "Quantization" --> QuantCheck{"Check Quantization Rules"}
    
    FloatCheck -- "Yes" --> Success
    FloatCheck -- "No" --> Fail
    
    QuantCheck -- "Compatible" --> Success
    QuantCheck -- "Incompatible" --> Fail
```

Sources: [stablehlo/dialect/Base.cpp:59-155](), [stablehlo/dialect/TypeInference.cpp:416-439]()

### Key Compatibility Functions

StableHLO provides several functions to check type compatibility:

1. `isCompatibleForHloTypeInference`: Checks if types are compatible for type inference.
2. `tensorsHaveSameElType`: Checks if tensor types have compatible element types.
3. `isPromotableElementType`: Checks if one element type can be promoted to another.
4. `verifyCompatibleShapeWithBounds`: Verifies shape compatibility with bounds.

These functions handle the complexities of type compatibility checking throughout the compiler.

Sources: [stablehlo/dialect/Base.h:70-97](), [stablehlo/dialect/Base.cpp:59-169]()

### Bounded Dynamism

StableHLO supports bounded dynamism, where dynamic dimensions have compile-time known upper bounds. This is implemented through:

1. Type extensions that carry dimension bounds information
2. Verification to ensure bounds are valid
3. Special handling during type inference

Bounded dynamism enables more efficient code generation for dynamic shapes while preserving dynamism where needed.

Sources: [stablehlo/dialect/Base.h:182-192](), [stablehlo/dialect/Base.cpp:241-307]()

## Type Inference

Type inference is the process of determining the result types of operations based on their input types. StableHLO implements a sophisticated type inference system that handles static shapes, dynamic shapes, quantization, and other type features.

### Type Inference Framework

The type inference system is built on MLIR's `InferTypeOpInterface` and provides specialized implementations for StableHLO operations.

```mermaid
flowchart TD
    Op["Operation"] -- "Inputs" --> TI["Type Inference"]
    TI -- "Uses" --> Rules["Type Inference Rules"]
    Rules -- "Per-Op Rules" --> Result["Inferred Result Types"]
    
    TI -- "Handles" --> Dynamic["Dynamic Shapes"]
    TI -- "Handles" --> Quant["Quantization"]
    TI -- "Handles" --> Bounds["Dimension Bounds"]
    
    subgraph "Type Inference Components"
        Rules
        Dynamic
        Quant
        Bounds
    end
```

Sources: [stablehlo/dialect/TypeInference.h:122-353](), [stablehlo/dialect/TypeInference.cpp:77-356]()

### Type Inference for Operations

Different StableHLO operations have specific type inference rules:

1. **Element-wise operations**: Generally preserve the shape and possibly change the element type.
2. **Reduction operations**: Reduce one or more dimensions of the input.
3. **Shape-changing operations**: Explicitly modify the shape (e.g., reshape, broadcast).
4. **Collective operations**: Result types depend on communication patterns.

For example, the `infer_stablehlo.mlir` test file shows how operations like `stablehlo.compare` infer their result types:

```
func.func @compare(%a : tensor<2x2xf32>, %b : tensor<2x2xf32>) -> tensor<2x2xindex> {
  %0 = "stablehlo.compare"(%a, %b) {comparison_direction = #stablehlo<comparison_direction NE>}
      : (tensor<2x2xf32>, tensor<2x2xf32>) -> tensor<2x2xi1>
  // CHECK: types0 = tensor<2x2xi1>
  %1 = "hlo_test_infer.get_return_types"(%0) : (tensor<2x2xi1>) -> tensor<2x2xindex>
  func.return %1 : tensor<2x2xindex>
}
```

Sources: [stablehlo/tests/infer_stablehlo.mlir:1-24](), [stablehlo/dialect/TypeInference.cpp:222-242]()

### Dynamic Shape Handling

Type inference with dynamic shapes requires special handling:

1. Dimensions may be unknown (represented as `?` in the type)
2. Operations must propagate dynamic dimensions correctly
3. Some operations can convert dynamic dimensions to static ones (e.g., when a dimension size is computed from a constant)

The type inference system carefully tracks dynamic dimensions and ensures they are propagated correctly through operations.

Sources: [stablehlo/dialect/TypeInference.cpp:492-499](), [stablehlo/dialect/Base.cpp:130-160]()

## Speculatability

StableHLO includes a concept called "speculatability" which determines whether an operation can be speculatively executed. This is particularly important for operations with dynamic shapes.

An operation is speculatable if:
1. It can be executed before knowing the exact values of dynamic dimensions
2. For tensor results with static dimensions, the corresponding input dimensions must be static

For example, many element-wise operations are speculatable with dynamic shapes because they apply the same function to each element regardless of the shape.

Sources: [stablehlo/tests/ops_speculatability.mlir:1-30](), [stablehlo/dialect/StablehloOps.cpp:145-161]()

## Working with the Type System

When working with the StableHLO type system, several utilities and patterns are commonly used:

### Shape and Type Utilities

1. `isDynamicDimSize`: Checks if a dimension size is dynamic
2. `deriveShapeFromOperand`: Derives shape information from an operand
3. `matchInt`/`matchInts`: Match constant integer values/tensors
4. `getSameShapeTensorType`: Creates a tensor type with the same shape but different element type

These utilities simplify common operations on types and shapes.

Sources: [stablehlo/dialect/Base.h:50-97](), [stablehlo/dialect/Base.h:166-178]()

### Type Verification Patterns

StableHLO operations typically verify their types using patterns like:

1. Check input type compatibility
2. Verify specific constraints on input types (e.g., rank, element type)
3. Verify result types match expected derived types
4. For quantized types, verify quantization parameters are valid

These verification patterns ensure type safety throughout the compiler pipeline.

Sources: [stablehlo/dialect/TypeInference.cpp:605-619](), [stablehlo/dialect/TypeInference.cpp:642-667]()

## Conclusion

The StableHLO type system provides a comprehensive foundation for representing and manipulating ML model types. Its support for static and dynamic shapes, quantization, and robust type inference enables efficient compilation and execution of ML models across different hardware targets.

The type system is designed to balance expressiveness with verifiability, enabling powerful program transformations while maintaining type safety. This is a critical component of StableHLO's role as a portable intermediate representation for ML models.

---

# Page: Assembly Format

# Assembly Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stablehlo/dialect/AssemblyFormat.cpp](stablehlo/dialect/AssemblyFormat.cpp)
- [stablehlo/dialect/AssemblyFormat.h](stablehlo/dialect/AssemblyFormat.h)
- [stablehlo/dialect/Base.cpp](stablehlo/dialect/Base.cpp)
- [stablehlo/dialect/Base.h](stablehlo/dialect/Base.h)
- [stablehlo/dialect/Base.td](stablehlo/dialect/Base.td)
- [stablehlo/dialect/StablehloAttrs.td](stablehlo/dialect/StablehloAttrs.td)
- [stablehlo/dialect/StablehloOps.cpp](stablehlo/dialect/StablehloOps.cpp)
- [stablehlo/dialect/StablehloOps.h](stablehlo/dialect/StablehloOps.h)
- [stablehlo/dialect/TypeInference.cpp](stablehlo/dialect/TypeInference.cpp)
- [stablehlo/dialect/TypeInference.h](stablehlo/dialect/TypeInference.h)
- [stablehlo/tests/infer_stablehlo.mlir](stablehlo/tests/infer_stablehlo.mlir)
- [stablehlo/tests/ops_speculatability.mlir](stablehlo/tests/ops_speculatability.mlir)
- [stablehlo/tests/ops_stablehlo.mlir](stablehlo/tests/ops_stablehlo.mlir)
- [stablehlo/tests/ops_stablehlo_quantized.mlir](stablehlo/tests/ops_stablehlo_quantized.mlir)
- [stablehlo/tests/print_stablehlo.mlir](stablehlo/tests/print_stablehlo.mlir)
- [stablehlo/tests/print_types_invalid.mlir](stablehlo/tests/print_types_invalid.mlir)

</details>



This document covers the textual representation of StableHLO operations and attributes, focusing on how they are printed and parsed. The assembly format is the human-readable syntax used when writing or viewing StableHLO code. For information about the type system, see [Type System](#2.2).

## Overview of Assembly Format in StableHLO

The StableHLO dialect provides custom assembly formats for its operations and attributes to improve readability and usability. These formats define how operations are printed and parsed in the textual IR representation. The assembly format system leverages MLIR's declarative assembly format infrastructure along with custom format extensions specific to StableHLO.

```mermaid
flowchart LR
    IR["MLIR IR"]
    Text["Textual Representation"]
    Parser["Parser"]
    Printer["Printer"]
    
    IR -- "print" --> Printer
    Printer --> Text
    Text -- "parse" --> Parser
    Parser --> IR
    
    subgraph "Assembly Format System"
    Format["Format Specifications"]
    CustomFormatters["Custom Formatters"]
    GenericFormatters["Generic Formatters"]
    
    Format --> CustomFormatters
    Format --> GenericFormatters
    end
    
    CustomFormatters --> Printer
    CustomFormatters --> Parser
    GenericFormatters --> Printer
    GenericFormatters --> Parser
```

Sources: 
- [stablehlo/dialect/AssemblyFormat.h:45-78]()
- [stablehlo/dialect/AssemblyFormat.cpp:52-82]()

## Generic vs. Custom Format

StableHLO operations can be represented in either a generic format or a custom format.

### Generic Format

The generic format is verbose but explicit, showing all operands, attributes, and types:

```
%result = "stablehlo.op"(%operand1, %operand2) {attr1 = value1} : (type1, type2) -> resultType
```

### Custom Format

Custom formats provide more concise and readable syntax:

```
%result = stablehlo.op %operand1, %operand2 {attr1 = value1} : resultType
```

The custom formats are defined in the operation definitions (TableGen files) and implemented through specific formatters in the StableHLO dialect.

Sources:
- [stablehlo/tests/print_stablehlo.mlir:16-30]()
- [stablehlo/dialect/StablehloOps.cpp:270-340]()

## Assembly Format Components

The assembly format system in StableHLO consists of several components that work together to provide the print and parse functionality.

```mermaid
graph TD
    subgraph "Assembly Format Components"
        OpFormat["Operation Format"]
        TypeFormat["Type Format"]
        AttrFormat["Attribute Format"]
        CustomDirectives["Custom Format Directives"]
        AssemblyState["Assembly State"]
    end
    
    subgraph "Related Components"
        TypeInference["Type Inference"]
        DialectImplementation["Dialect Implementation"]
        OpImplementation["Operation Implementation"]
    end
    
    OpFormat --> DialectImplementation
    OpFormat --> CustomDirectives
    TypeFormat --> CustomDirectives
    AttrFormat --> CustomDirectives
    
    CustomDirectives --> AssemblyState
    TypeInference --> OpFormat
    OpImplementation --> OpFormat
```

Sources:
- [stablehlo/dialect/AssemblyFormat.h:16-44]()
- [stablehlo/dialect/AssemblyFormat.cpp:15-49]()

### Format Directives

StableHLO provides several custom format directives that can be used in operation definitions to customize printing and parsing:

1. `custom<SameOperandsAndResultType>` - Used for operations with same types for all operands and results
2. `custom<SelectOpType>` - Used for select-like operations
3. `custom<DotDimensionNumbers>` - Specialized for dot-product dimensions
4. `custom<FftType>` - Used for FFT operations
5. `custom<ConvolutionDimensions>` - Used for convolution dimensions

Sources:
- [stablehlo/dialect/AssemblyFormat.h:45-78]()
- [stablehlo/dialect/AssemblyFormat.cpp:52-82]()

## Common Assembly Format Patterns

StableHLO employs several common patterns in its assembly format to make operations more readable and concise.

### Type Elision

When the types can be inferred from the context, they are often elided:

```
// Before type elision
%0 = stablehlo.add %arg0, %arg1 : (tensor<2xf32>, tensor<2xf32>) -> tensor<2xf32>

// After type elision
%0 = stablehlo.add %arg0, %arg1 : tensor<2xf32>
```

### Attribute Formatting

Attributes have specialized formatting depending on their purpose:

```
// Array attributes
%0 = stablehlo.broadcast_in_dim %arg0 {broadcast_dimensions = [0, 2]} : tensor<2x3xf32> -> tensor<2x4x3xf32>

// Enum attributes
%0 = stablehlo.compare %arg0, %arg1 {comparison_direction = LT} : tensor<2xf32>
```

### Region Formatting

Operations with regions have specialized formatting:

```
%0 = stablehlo.reduce(%arg0 init: %arg1) applies stablehlo.add across dimensions = [1] : tensor<2x3xf32> -> tensor<2xf32>
```

Sources:
- [stablehlo/tests/print_stablehlo.mlir:1-30]()
- [stablehlo/dialect/StablehloOps.cpp:270-340]()

## Examples of Assembly Format in StableHLO

Let's look at some specific examples of assembly format in StableHLO.

### ConstantOp

The `ConstantOp` has a custom assembly format that handles quantized and non-quantized types differently:

```
// Non-quantized constant
%c = stablehlo.constant dense<-1> : tensor<1xi64>

// Quantized constant
%cst = stablehlo.constant() <{value = dense<[1, 2]> : tensor<2xi8>}> : () -> tensor<2x!quant.uniform<i8:f32, 2.000000e+00:15>>
```

Sources:
- [stablehlo/dialect/StablehloOps.cpp:270-340]()
- [stablehlo/tests/print_stablehlo.mlir:62-72]()

### DotGeneralOp

The `DotGeneralOp` uses a specialized format for its dimension numbers attribute:

```
%0 = stablehlo.dot_general %arg0, %arg1, 
    dim_numbers = [b, 0, 1, f]x[0, 1, i, o]->[b, 0, 1, f], 
    precision = [DEFAULT, DEFAULT] : (tensor<2x3x4xf32>, tensor<3x5xf32>) -> tensor<2x4x5xf32>
```

Sources:
- [stablehlo/dialect/StablehloOps.cpp:570-653]()

### CustomCallOp

The `CustomCallOp` has a format that handles its many optional attributes:

```
%0 = stablehlo.custom_call @target(%arg0) {backend_config = "config"} : (tensor<2xf32>) -> tensor<2xf32>
```

Sources:
- [stablehlo/dialect/StablehloOps.cpp:493-542]()
- [stablehlo/tests/print_stablehlo.mlir:15-30]()

## Technical Implementation Details

### Parser and Printer Interaction

The diagram below shows how the parsing and printing logic interact with the StableHLO dialect infrastructure:

```mermaid
flowchart TD
    subgraph "StableHLO Dialect"
        OpDef["Operation Definition"]
        Parser["Operation Parser"]
        Printer["Operation Printer"]
        DialectInterface["StableHLO Dialect Interface"]
    end

    subgraph "AssemblyFormat"
        CustomFormat["Custom Format Directives"]
        FormatParser["Format Parser Implementation"]
        FormatPrinter["Format Printer Implementation"]
    end

    subgraph "MLIR Infrastructure"
        MLIRParser["MLIR Parser"]
        MLIRPrinter["MLIR Printer"]
        TypeInference["Type Inference"]
    end

    OpDef --> Parser
    OpDef --> Printer
    
    Parser --> FormatParser
    Printer --> FormatPrinter
    
    FormatParser --> CustomFormat
    FormatPrinter --> CustomFormat
    
    MLIRParser --> Parser
    Printer --> MLIRPrinter
    
    TypeInference --> Parser
    TypeInference --> Printer
    
    DialectInterface --> Parser
    DialectInterface --> Printer
```

Sources:
- [stablehlo/dialect/AssemblyFormat.h:15-44]()
- [stablehlo/dialect/StablehloOps.cpp:17-91]()

### Custom Assembly Format Helper Functions

The StableHLO dialect provides several helper functions to facilitate custom assembly format implementation:

1. `printSameOperandsAndResultType` - Used for operations where all operands and the result have the same type
2. `parseSameOperandsAndResultType` - Parser counterpart for the above
3. `printDotDimensionNumbers` - Specialized printer for dot-product dimension attributes
4. `parseDotDimensionNumbers` - Parser for dot-product dimension attributes
5. `printPrecisionConfig` - Printer for precision configurations
6. `parsePrecisionConfig` - Parser for precision configurations

Sources:
- [stablehlo/dialect/AssemblyFormat.h:74-106]()
- [stablehlo/dialect/AssemblyFormat.cpp:52-82]()

## Dimensions and Shape Representation

StableHLO provides specialized format for representing dimensions and shapes in operations like broadcast, reshape, and convolution.

### Dimension Sizes

Dimension sizes are printed using a custom parser and printer:

```
// Using parseDimSizes and printDimSizes
{scatter_dimensions = [0, 2, 4, 6]}
```

Sources:
- [stablehlo/dialect/StablehloAttrs.td:24-27]()
- [stablehlo/dialect/Base.cpp:55-226]()

### Shape Types

Shape types and bounds have specialized representation:

```
// Tensor with bounds
tensor<4x?xf32, #stablehlo.bounds<?, 5>>
```

Sources:
- [stablehlo/dialect/Base.h:53-56]()
- [stablehlo/dialect/Base.cpp:57-89]()

## Attribute Formatting

StableHLO provides custom formatting for several attribute types.

### ScatterDimensionNumbers and GatherDimensionNumbers

These attributes have custom assembly formats defined in StableHLO:

```
// ScatterDimensionNumbers
#stablehlo.scatter<update_window_dims = [0, 1], 
                   inserted_window_dims = [0, 1], 
                   scatter_dims_to_operand_dims = [0, 1], 
                   index_vector_dim = 1>
```

Sources:
- [stablehlo/dialect/StablehloAttrs.td:29-55]()

### Precision Config

The precision configuration has a custom format:

```
precision = [DEFAULT, DEFAULT]
```

Sources:
- [stablehlo/dialect/StablehloOps.cpp:570-610]()

## Type Inference in Assembly Format

The assembly format in StableHLO is tightly coupled with type inference, allowing for more concise representations:

```mermaid
flowchart LR
    Parser["Parser"] --> TypeInference["Type Inference"]
    TypeInference --> IR["MLIR IR"]
    IR --> Printer["Printer"]
    
    subgraph "Type Inference Components"
        InferReturnTypes["inferReturnTypes"]
        InferReturnTypeComponents["inferReturnTypeComponents"]
        InferShapedTypeComponents["inferShapedTypeComponents"]
        VerifyCompatibleTypes["verifyCompatibleTypes"]
    end
    
    TypeInference --> InferReturnTypes
    TypeInference --> InferReturnTypeComponents
    TypeInference --> InferShapedTypeComponents
    TypeInference --> VerifyCompatibleTypes
```

When parsing operations with type elision, the type inference system helps determine the missing types based on the available information.

Sources:
- [stablehlo/dialect/TypeInference.cpp:23-78]()
- [stablehlo/dialect/TypeInference.h:115-365]()

## Conclusion

The StableHLO assembly format provides a readable and concise textual representation of StableHLO operations and attributes. It uses a combination of MLIR's declarative assembly format infrastructure and custom extensions to achieve this. The format is designed to be intuitive for users while providing enough information for the compiler to correctly interpret the IR.

Understanding the assembly format is essential for working with StableHLO, whether writing code manually, inspecting compiler outputs, or debugging transformations.

Sources:
- [stablehlo/dialect/AssemblyFormat.h:1-15]()
- [stablehlo/dialect/StablehloOps.h:1-89]()

---

# Page: CHLO Dialect

# CHLO Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/math/README.md](build_tools/math/README.md)
- [build_tools/math/generate_ChloDecompositionPatternsMath.py](build_tools/math/generate_ChloDecompositionPatternsMath.py)
- [build_tools/math/generate_tests.py](build_tools/math/generate_tests.py)
- [stablehlo/dialect/ChloOps.cpp](stablehlo/dialect/ChloOps.cpp)
- [stablehlo/dialect/ChloOps.td](stablehlo/dialect/ChloOps.td)
- [stablehlo/tests/TestUtils.cpp](stablehlo/tests/TestUtils.cpp)
- [stablehlo/tests/TestUtils.td](stablehlo/tests/TestUtils.td)
- [stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir](stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir)
- [stablehlo/tests/infer_chlo.mlir](stablehlo/tests/infer_chlo.mlir)
- [stablehlo/tests/ops_chlo.mlir](stablehlo/tests/ops_chlo.mlir)
- [stablehlo/tests/ops_chlo_roundtrip.mlir](stablehlo/tests/ops_chlo_roundtrip.mlir)
- [stablehlo/transforms/ChloDecompositionPatterns.td](stablehlo/transforms/ChloDecompositionPatterns.td)
- [stablehlo/transforms/ChloDecompositionPatternsMath.td](stablehlo/transforms/ChloDecompositionPatternsMath.td)
- [stablehlo/transforms/ChloDecompositionUtils.h](stablehlo/transforms/ChloDecompositionUtils.h)
- [stablehlo/transforms/ChloLegalizeToStablehlo.cpp](stablehlo/transforms/ChloLegalizeToStablehlo.cpp)
- [stablehlo/transforms/StablehloComplexMathExpander.cpp](stablehlo/transforms/StablehloComplexMathExpander.cpp)
- [stablehlo/transforms/StablehloComplexMathExpanderPatterns.td](stablehlo/transforms/StablehloComplexMathExpanderPatterns.td)

</details>



The CHLO (Client HLO) dialect provides operations that align closely with the API surface of the XLA builder API. It contains operations that offer higher-level semantics compared to the StableHLO dialect, particularly focusing on conveniences like implicit broadcasting, helper operations, and more ergonomic interfaces for client libraries.

This page describes the CHLO dialect, its relationship to StableHLO, and its specific operations. For information about StableHLO operations, see [Core Dialect](#2).

## Dialect Purpose and Design

The CHLO dialect is designed to augment the StableHLO dialect rather than replace it. It exists to express operations that are more ergonomic for client libraries to emit, providing a layer that can then be lowered to canonical StableHLO operations through conversion patterns.

```mermaid
graph TD
    subgraph "CHLO Position in the Ecosystem"
        TFAPI["TensorFlow/JAX/PyTorch API"]
        CHLO["CHLO Dialect"]
        StableHLO["StableHLO Dialect"]
        Backends["Backend Dialects<br>(TOSA, Linalg, etc.)"]
        
        TFAPI -->|"Generates"| CHLO
        CHLO -->|"Lowers to"| StableHLO
        StableHLO -->|"Lowers to"| Backends
    end
```

Sources: [stablehlo/dialect/ChloOps.td:17-27](), [stablehlo/dialect/ChloOps.td:47-55]()

The key motivations for the CHLO dialect include:
- Providing operations with implicit broadcasting semantics
- Supporting operations that require composition of multiple lower-level ops
- Modeling syntactic sugar present in client-facing APIs
- Providing a clean separation between client-oriented and compiler-oriented operations

## CHLO Dialect Implementation

The CHLO dialect is registered with the name "chlo" and is implemented in the `mlir::chlo` C++ namespace. It includes operations, attributes, and conversion patterns that transform CHLO operations into their StableHLO equivalents.

```mermaid
classDiagram
    class ChloDialect {
        +getDialectNamespace(): "chlo"
        +addOperations()
        +addInterfaces()
        +addAttributes()
        +materializeConstant()
        +parseAttribute()
        +printAttribute()
    }
    
    class ChloOp {
        +isCompatibleReturnTypes()
    }
    
    ChloDialect --> ChloOp : Contains
    
    class ChloInlinerInterface {
        +isLegalToInline()
    }
    
    ChloDialect --> ChloInlinerInterface : Adds
```

Sources: [stablehlo/dialect/ChloOps.cpp:58-66](), [stablehlo/dialect/ChloOps.cpp:778-799](), [stablehlo/dialect/ChloOps.td:40-56]()

The dialect is implemented in a manner consistent with MLIR dialect design patterns:
- It defines a base operation class (`CHLO_Op`) that provides common functionality
- It includes a trait system that describes operation properties
- It supports inlining through a custom dialect inliner interface
- It includes attribute definitions for operations that require them

## CHLO Operation Categories

The CHLO dialect operations can be broadly categorized into several groups:

### Broadcasting Binary Operations

These operations support broadcasting semantics, allowing operations between tensors of different shapes. This is one of the main advantages CHLO provides over StableHLO, which requires explicit shape handling.

```mermaid
graph TD
    subgraph "Broadcasting Binary Operation Flow"
        Input1["Input Tensor A<br>shape=[2,3]"]
        Input2["Input Tensor B<br>shape=[3]"]
        BroadcastOp["chlo.broadcast_add"]
        Output["Result Tensor<br>shape=[2,3]"]
        
        Input1 --> BroadcastOp
        Input2 --> BroadcastOp
        BroadcastOp --> Output
    end
```

Sources: [stablehlo/dialect/ChloOps.td:79-92](), [stablehlo/dialect/ChloOps.td:94-113]()

CHLO supports two types of broadcasting:
1. **Explicit rank broadcast**: Using the `broadcast_dimensions` attribute to specify dimension mappings
2. **Implicit broadcast**: Using "numpy"-style broadcasting semantics (prefix-padded rank broadcast)

Examples of broadcasting binary operations include:
- `broadcast_add` - Addition with broadcasting
- `broadcast_subtract` - Subtraction with broadcasting
- `broadcast_multiply` - Multiplication with broadcasting
- `broadcast_divide` - Division with broadcasting
- `broadcast_maximum` - Maximum of two tensors with broadcasting
- `broadcast_minimum` - Minimum of two tensors with broadcasting
- `broadcast_power` - Power operation with broadcasting
- `broadcast_compare` - Comparison with broadcasting

Sources: [stablehlo/dialect/ChloOps.td:115-347]()

### Unary Operations

These operations apply a function element-wise to a single tensor. CHLO provides many mathematical functions that might require complex implementations in StableHLO.

```mermaid
graph LR
    Input["Input Tensor"] --> UnaryOp["chlo.unary_op<br>(e.g. chlo.asin)"] --> Output["Result Tensor"]
```

Examples of unary operations include:
- Trigonometric functions: `asin`, `acos`, `atan`, `tan`
- Hyperbolic functions: `asinh`, `acosh`, `atanh`, `sinh`, `cosh`
- Special functions: `bessel_i1e`, `erf`, `erfc`, `digamma`, `lgamma`
- Testing functions: `is_inf`, `is_pos_inf`, `is_neg_inf`

Sources: [stablehlo/dialect/ChloOps.td:454-763](), [stablehlo/dialect/ChloOps.cpp:80-100]()

### Special Operations

Besides the common broadcasting binary and unary operations, CHLO also includes some special operations:

- `broadcast_complex` - Creates complex numbers from real and imaginary parts with broadcasting
- `broadcast_select` - Selects elements from two tensors based on a predicate with broadcasting
- `constant_like` - Creates a tensor with the same shape as another but filled with a specific value
- `ragged_dot` - Computes a dot product with a ragged dimension

Sources: [stablehlo/dialect/ChloOps.td:430-448](), [stablehlo/dialect/ChloOps.td:767-836](), [stablehlo/dialect/ChloOps.td:861-896]()

## Type Inference

CHLO operations implement the MLIR type inference interfaces to determine the result types based on the input types, which is particularly important for operations that support broadcasting.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant CHLO as "CHLO Operation"
    participant TypeInf as "Type Inference"
    
    Client->>CHLO: Create op with inputs
    CHLO->>TypeInf: inferReturnTypeComponents()
    TypeInf->>TypeInf: getBroadcastType()
    TypeInf-->>CHLO: Return inferred shapes
    CHLO-->>Client: Return created operation
```

The type inference system handles several cases:
- Determining result shape from broadcasting between tensors of different ranks
- Handling explicit broadcast dimensions
- Specialized type inference for operations like `broadcast_complex` and `broadcast_compare` that have result types different from their input types

Sources: [stablehlo/dialect/ChloOps.cpp:61-73](), [stablehlo/dialect/ChloOps.cpp:105-173](), [stablehlo/dialect/ChloOps.cpp:210-263]()

## CHLO to StableHLO Conversion

One of the primary purposes of the CHLO dialect is to eventually lower operations to the StableHLO dialect. This conversion is implemented through patterns in the `stablehlo::ChloLegalizeToStablehloPass`.

```mermaid
graph TD
    subgraph "CHLO to StableHLO Conversion Patterns"
        CHLOOp["CHLO Operation"]
        Match["Pattern Matching"]
        Rewrite["Rewrite Operation"]
        StableHLOOp["StableHLO Operation(s)"]
        
        CHLOOp --> Match
        Match --> Rewrite
        Rewrite --> StableHLOOp
    end
```

The conversion implements several categories of patterns:

1. **Trivial Non-Broadcasting**: For operations where the shapes match and no broadcasting is needed
2. **Ranked Dynamic Broadcasting**: For operations with ranked tensors that need dynamic broadcasting
3. **Decomposition Patterns**: For complex operations that need to be broken down into simpler StableHLO operations

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:53-132](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:201-331](), [stablehlo/transforms/ChloDecompositionPatterns.td:1-123]()

### Broadcasting Implementation

When converting broadcasting operations, the system:
1. Analyzes the shapes of the operands
2. Determines if broadcasting is needed
3. Inserts appropriate `stablehlo.dynamic_broadcast_in_dim` operations if necessary
4. Creates the corresponding StableHLO operation with the broadcasted inputs

For complex operations, additional decomposition patterns are used that may generate multiple StableHLO operations to implement a single CHLO operation.

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:248-330](), [stablehlo/transforms/ChloDecompositionPatterns.td:47-123]()

## Complex Mathematical Operations

The CHLO dialect provides implementations for complex mathematical functions that would be difficult to express directly in StableHLO. These implementations are often generated from mathematical algorithms defined in the `functional_algorithms` library.

```mermaid
graph LR
    subgraph "Complex Math Function Generation"
        FunctionalAlgo["functional_algorithms<br>library"]
        Generation["Code Generation"]
        CHLOImpls["CHLO Decomposition<br>Patterns"]
        
        FunctionalAlgo -->|"Used by"| Generation
        Generation -->|"Generates"| CHLOImpls
    end
```

The complex operation implementations are stored in separate files like `ChloDecompositionPatternsMath.td` and are included in the main decomposition patterns. This approach allows for precise, well-tested implementations of mathematical functions while keeping the codebase manageable.

Sources: [stablehlo/transforms/ChloDecompositionPatterns.td:122-123](), [build_tools/math/generate_ChloDecompositionPatternsMath.py:1-197](), [build_tools/math/README.md:1-128]()

## Testing

The CHLO dialect includes extensive testing infrastructure:

1. **Basic Operation Tests**: Testing simple creation and verification of CHLO operations
2. **Type Inference Tests**: Testing the type inference capabilities of operations
3. **Conversion Tests**: Testing the conversion from CHLO to StableHLO
4. **Mathematical Correctness Tests**: Testing that complex mathematical operations produce correct results

The tests include both simple cases and edge cases, particularly for complex operations and broadcasting behavior.

Sources: [stablehlo/tests/ops_chlo.mlir:1-420](), [stablehlo/tests/ops_chlo_roundtrip.mlir:1-441](), [stablehlo/tests/infer_chlo.mlir:1-368](), [stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir:1-2045]()

## Summary

The CHLO dialect provides a layer of operations that are more convenient for client libraries to emit, particularly for operations that benefit from implicit broadcasting or that would require complex compositions of StableHLO operations. The dialect is designed to be lowered to StableHLO through conversion patterns, providing a bridge between client-facing APIs and compiler-facing dialects.

The key aspects of CHLO include:
- Support for broadcasting operations with numpy-like semantics
- Implementations of complex mathematical functions
- A structured conversion path to StableHLO
- Comprehensive type inference and shape analysis

---

# Page: Versioning and Compatibility

# Versioning and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/bytecode.md](docs/bytecode.md)
- [docs/compatibility.md](docs/compatibility.md)
- [docs/governance.md](docs/governance.md)
- [docs/reference.md](docs/reference.md)
- [docs/reference_checklist.md](docs/reference_checklist.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/spec_checklist.md](docs/spec_checklist.md)
- [docs/type_inference.md](docs/type_inference.md)
- [docs/vhlo.md](docs/vhlo.md)
- [docs/vhlo_checklist.md](docs/vhlo_checklist.md)
- [rfcs/20220912-compatibility.md](rfcs/20220912-compatibility.md)
- [rfcs/images/20220912-compatibility/version_dialect.png](rfcs/images/20220912-compatibility/version_dialect.png)
- [stablehlo/dialect/StablehloEnums.td](stablehlo/dialect/StablehloEnums.td)
- [stablehlo/dialect/Version.cpp](stablehlo/dialect/Version.cpp)
- [stablehlo/dialect/Version.h](stablehlo/dialect/Version.h)
- [stablehlo/dialect/VhloAttrs.td](stablehlo/dialect/VhloAttrs.td)
- [stablehlo/dialect/VhloBytecode.cpp](stablehlo/dialect/VhloBytecode.cpp)
- [stablehlo/dialect/VhloDialect.td](stablehlo/dialect/VhloDialect.td)
- [stablehlo/dialect/VhloEnums.td](stablehlo/dialect/VhloEnums.td)
- [stablehlo/dialect/VhloOps.cpp](stablehlo/dialect/VhloOps.cpp)
- [stablehlo/dialect/VhloOps.td](stablehlo/dialect/VhloOps.td)
- [stablehlo/dialect/VhloTypes.cpp](stablehlo/dialect/VhloTypes.cpp)
- [stablehlo/dialect/VhloTypes.td](stablehlo/dialect/VhloTypes.td)
- [stablehlo/tests/transforms/stablehlo_compatibility_expander_locations.mlir](stablehlo/tests/transforms/stablehlo_compatibility_expander_locations.mlir)
- [stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir](stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir)
- [stablehlo/transforms/MapStablehloToVhlo.h](stablehlo/transforms/MapStablehloToVhlo.h)
- [stablehlo/transforms/StablehloCompatibilityExpander.cpp](stablehlo/transforms/StablehloCompatibilityExpander.cpp)
- [stablehlo/transforms/StablehloLegalizeToVhlo.cpp](stablehlo/transforms/StablehloLegalizeToVhlo.cpp)
- [stablehlo/transforms/VhloLegalizeToStablehlo.cpp](stablehlo/transforms/VhloLegalizeToStablehlo.cpp)
- [stablehlo/transforms/VhloToVersion.cpp](stablehlo/transforms/VhloToVersion.cpp)

</details>



This page explains StableHLO's versioning strategy and compatibility mechanisms. It covers how StableHLO manages versions, maintains backward and forward compatibility, and provides portable artifacts through the VHLO dialect.

## Version Management

StableHLO uses semantic versioning (`major.minor.patch`) to track changes to the dialect. The version system is designed to support compatibility across different releases.

```mermaid
graph TD
    subgraph "Version System"
        currentVersion["Current Version<br>Version::getCurrentVersion()"]
        minimumVersion["Minimum Version<br>Version::getMinimumVersion()"]
        semanticStructure["Semantic Version<br>major.minor.patch"]
        compatReq["Compatibility Requirements<br>NONE, WEEK_4, WEEK_12, MAX"]
        bytecodeVersion["Bytecode Format Version<br>getBytecodeVersion()"]
    end

    semanticStructure --> currentVersion
    semanticStructure --> minimumVersion
    compatReq --> targetVersion["Target Version<br>fromCompatibilityRequirement()"]
    currentVersion & minimumVersion & targetVersion --> bytecodeVersion
```

Sources: [stablehlo/dialect/Version.h:34-101](), [stablehlo/dialect/Version.cpp:58-93]()

Key concepts of StableHLO versioning:

- **Current Version**: The latest released version, defined in `Version::getCurrentVersion()`
- **Minimum Version**: The oldest supported version, defined in `Version::getMinimumVersion()`
- **Version Bumping**:
  - Minor version is bumped for changes to the StableHLO opset or serialization format
  - Patch version is bumped when StableHLO is integrated downstream
- **Compatibility Requirements**: An enum providing preset target versions based on time-based windows

```cpp
enum class CompatibilityRequirement {
  NONE = 0,     // No compat requirement, use latest version
  WEEK_4 = 1,   // 1 month requirement
  WEEK_12 = 2,  // 3 month requirement
  MAX = 3,      // Maximum compat, use minimum supported version
};
```

Sources: [stablehlo/dialect/Version.h:58-63](), [stablehlo/dialect/Version.cpp:75-93](), [docs/compatibility.md:8-13]()

## Compatibility Guarantees

StableHLO provides strong compatibility guarantees for portable artifacts:

```mermaid
graph LR
    subgraph "Compatibility Windows"
        backward["Backward Compatibility<br>5 years"]
        forward["Forward Compatibility<br>2 years<br>(for existing features)"]
    end

    producer["Producer<br>(Old libStableHLO)"] -- "serialize()" --> artifact["Portable Artifact"]
    artifact -- "deserialize()" --> consumer["Consumer<br>(New libStableHLO)"]

    artifact -.- backward
    artifact -.- forward
```

Sources: [docs/compatibility.md:19-38](), [rfcs/20220912-compatibility.md:22-31]()

- **Backward Compatibility (5 years)**: Portable artifacts created by an old version of libStableHLO maintain the same semantics when deserialized by a new version, if these versions are less than 5 years apart.

- **Forward Compatibility (2 years)**: Portable artifacts created by a new version of libStableHLO maintain the same semantics when deserialized by an old version, if these versions are less than 2 years apart and the program doesn't use features introduced after the old version.

Sources: [docs/compatibility.md:19-38]()

## VHLO: The Versioned Dialect

VHLO (Versioned StableHLO) is a versioned copy of the StableHLO dialect that enables compatibility across different versions. VHLO is an add-only dialect where old versions of operations are preserved, and new versions are added when needed.

```mermaid
graph TD
    subgraph "VHLO Structure"
        direction LR
        vhloDialect["VHLO Dialect"]
        vhloOps["VHLO Operations<br>MyOpV1, MyOpV2, etc."]
        vhloTypes["VHLO Types<br>IntegerSI64V1, FloatF32V1, etc."]
        vhloAttrs["VHLO Attributes<br>ArrayV1Attr, StringV1Attr, etc."]
        vhloInterfaces["Versioned Interfaces<br>VersionedOpInterface<br>VersionedTypeInterface<br>VersionedAttrInterface"]
    end

    vhloDialect --> vhloOps & vhloTypes & vhloAttrs
    vhloInterfaces --> vhloOps & vhloTypes & vhloAttrs
```

Sources: [stablehlo/dialect/VhloDialect.td:16-59](), [stablehlo/dialect/VhloOps.td:26-48](), [stablehlo/dialect/VhloTypes.td:24-34](), [docs/vhlo.md:6-63]()

Each VHLO operation, type, and attribute is explicitly versioned with a min/max version range:

```tablegen
def VHLO_MyOpV1 : VHLO_Op<"my_op_v1", "0.9.0", "1.2.0"> {
  // Implementation for versions 0.9.0 through 1.2.0
}

def VHLO_MyOpV2 : VHLO_Op<"my_op_v2", "1.3.0", "current"> {
  // Implementation for versions 1.3.0 through current
}
```

Sources: [stablehlo/dialect/VhloOps.td:49-64](), [docs/vhlo.md:15-37]()

### Version Log

The version log captures major changes to the VHLO dialect over time:

```
0.9.0:  Initial stability guarantees
1.0.0:  Increased compatibility guarantees to 5y backward, 2y forward
1.6.0:  Add DotAlgorithm specification to dot_general
1.9.0:  Add ResultAccuracy attribute to exp op
1.10.0: Add ResultAccuracy attribute to various ops
```

Sources: [stablehlo/dialect/VhloDialect.td:24-52]()

## Conversion Mechanisms

StableHLO maintains compatibility by converting between StableHLO and versioned VHLO dialects:

```mermaid
graph TD
    subgraph "Conversion Mechanism"
        stablehlo["StableHLO<br>(Current Version)"]
        vhlo["VHLO<br>(Versioned)"]
        vhloOld["VHLO<br>(Target Version)"]
    end

    stablehlo <--> |"StablehloLegalizeToVhlo"| vhlo
    vhlo <--> |"VhloLegalizeToStablehlo"| stablehlo
    vhlo <--> |"VhloToVersion"| vhloOld
```

Sources: [stablehlo/transforms/StablehloLegalizeToVhlo.cpp:15-47](), [stablehlo/transforms/VhloLegalizeToStablehlo.cpp:15-48](), [stablehlo/transforms/VhloToVersion.cpp:15-54]()

### Forward Compatibility (Downgrade)

To achieve forward compatibility, StableHLO:
1. Converts StableHLO to VHLO (latest version)
2. Downgrades VHLO to a target version
3. Serializes the downgraded VHLO

```mermaid
graph LR
    subgraph "Forward Compatibility Flow"
        direction LR
        stablehlo["StableHLO<br>(Current)"]
        vhlo["VHLO<br>(Current)"]
        vhloOld["VHLO<br>(Target Version)"]
        artifact["Portable Artifact<br>(Target Version)"]
    end

    stablehlo -- "legalize to VHLO" --> vhlo
    vhlo -- "downgrade" --> vhloOld
    vhloOld -- "serialize" --> artifact
```

Sources: [stablehlo/transforms/VhloToVersion.cpp:257-308](), [docs/vhlo.md:47-63]()

### Backward Compatibility (Upgrade)

To achieve backward compatibility, StableHLO:
1. Deserializes the artifact to VHLO
2. Upgrades VHLO to the current version (if needed)
3. Converts VHLO to StableHLO

```mermaid
graph LR
    subgraph "Backward Compatibility Flow"
        direction LR
        artifact["Portable Artifact<br>(Old Version)"]
        vhloOld["VHLO<br>(Old Version)"]
        vhloCurrent["VHLO<br>(Current)"]
        stablehlo["StableHLO<br>(Current)"]
    end

    artifact -- "deserialize" --> vhloOld
    vhloOld -- "upgrade" --> vhloCurrent
    vhloCurrent -- "legalize to StableHLO" --> stablehlo
```

Sources: [stablehlo/transforms/VhloLegalizeToStablehlo.cpp](), [docs/vhlo.md:64-75]()

## Serialization APIs

StableHLO provides multiple APIs for creating and reading portable artifacts:

### Command-line Tool

```bash
# Serialize to a target version
stablehlo-translate --serialize file.mlir --target=0.9.0 > artifact.mlir.bc

# Deserialize
stablehlo-translate --deserialize artifact.mlir.bc
```

Sources: [docs/compatibility.md:50-59]()

### C++ API

```cpp
// Write a StableHLO program to a portable artifact
LogicalResult serializePortableArtifact(ModuleOp module,
                                      StringRef targetVersion,
                                      raw_ostream& os);

// Read StableHLO portable artifact
OwningOpRef<ModuleOp> deserializePortableArtifact(StringRef sourceStr,
                                                MLIRContext* context);
```

Sources: [docs/compatibility.md:107-126]()

### Python API

```python
def serialize_portable_artifact(module: ir.Module, target_version: str) -> bytes: ...
def deserialize_portable_artifact(context: ir.Context, artifact: bytes) -> ir.Module: ...
```

Sources: [docs/compatibility.md:140-155]()

## Testing and Future Work

StableHLO tests both backward and forward compatibility with a comprehensive test suite:

- **Backward compatibility**: Test deserializing artifacts serialized by older versions
- **Forward compatibility**: Test serializing to all supported versions

Future improvements include:

1. Creating a compatibility suite in MLIR upstream
2. Using reference implementation to validate compatibility
3. Expanding compatibility coverage beyond the core dialect

Sources: [docs/compatibility.md:166-191]()

## Out of Scope

The compatibility guarantees explicitly do not cover:

- Non-portable artifacts (e.g., prettyprinted representations)
- Unspecced features
- Bug compatibility
- Numerical accuracy
- Source compatibility for C/C++/Python APIs

Sources: [docs/compatibility.md:192-220]()

---

# Page: VHLO Dialect

# VHLO Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stablehlo/dialect/StablehloEnums.td](stablehlo/dialect/StablehloEnums.td)
- [stablehlo/dialect/Version.cpp](stablehlo/dialect/Version.cpp)
- [stablehlo/dialect/Version.h](stablehlo/dialect/Version.h)
- [stablehlo/dialect/VhloAttrs.td](stablehlo/dialect/VhloAttrs.td)
- [stablehlo/dialect/VhloBytecode.cpp](stablehlo/dialect/VhloBytecode.cpp)
- [stablehlo/dialect/VhloDialect.td](stablehlo/dialect/VhloDialect.td)
- [stablehlo/dialect/VhloEnums.td](stablehlo/dialect/VhloEnums.td)
- [stablehlo/dialect/VhloOps.cpp](stablehlo/dialect/VhloOps.cpp)
- [stablehlo/dialect/VhloOps.td](stablehlo/dialect/VhloOps.td)
- [stablehlo/dialect/VhloTypes.cpp](stablehlo/dialect/VhloTypes.cpp)
- [stablehlo/dialect/VhloTypes.td](stablehlo/dialect/VhloTypes.td)
- [stablehlo/tests/transforms/stablehlo_compatibility_expander_locations.mlir](stablehlo/tests/transforms/stablehlo_compatibility_expander_locations.mlir)
- [stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir](stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir)
- [stablehlo/transforms/MapStablehloToVhlo.h](stablehlo/transforms/MapStablehloToVhlo.h)
- [stablehlo/transforms/StablehloCompatibilityExpander.cpp](stablehlo/transforms/StablehloCompatibilityExpander.cpp)
- [stablehlo/transforms/StablehloLegalizeToVhlo.cpp](stablehlo/transforms/StablehloLegalizeToVhlo.cpp)
- [stablehlo/transforms/VhloLegalizeToStablehlo.cpp](stablehlo/transforms/VhloLegalizeToStablehlo.cpp)
- [stablehlo/transforms/VhloToVersion.cpp](stablehlo/transforms/VhloToVersion.cpp)

</details>



VHLO (Versioned High Level Optimizer) is a dialect within the StableHLO framework that provides a versioned representation of StableHLO operations. It serves as a stable serialization format for StableHLO programs, enabling backward and forward compatibility between different versions of StableHLO.

For information about the StableHLO dialect itself, see [Core Dialect](#2).

## Version System

VHLO uses a semantic versioning system with major, minor, and patch components. This system is implemented in the `Version` class [stablehlo/dialect/Version.h:34-101](), which provides methods to create versions from strings, check version compatibility, and determine the current and minimum supported versions.

```mermaid
graph TD
    CurrentVersion["Current Version: 1.10.6"] --> CompatibilityWindow["Compatibility Window"]
    CompatibilityWindow --> MinimumVersion["Minimum Supported Version: 0.9.0"]
    
    subgraph "Version Log Highlights"
        v0_9_0["0.9.0: Initial stability guarantees"]
        v1_0_0["1.0.0: 5-year backward, 2-year forward compatibility"]
        v1_10_0["1.10.0: Added ResultAccuracy attribute to transcendental ops"]
    end
    
    v0_9_0 --> v1_0_0
    v1_0_0 --> v1_10_0
    v1_10_0 --> CurrentVersion
```

The current version of VHLO is 1.10.6 [stablehlo/dialect/Version.h:41](), and the minimum supported version is 0.9.0 [stablehlo/dialect/Version.h:44](). VHLO can serialize programs to any version within this compatibility window and deserialize programs from any version in this range.

### Version Compatibility

VHLO ensures compatibility between different versions through:

1. **Compatibility Requirements**: The `CompatibilityRequirement` enum [stablehlo/dialect/Version.h:58-62]() defines different levels of compatibility requirements, such as `NONE`, `WEEK_4`, `WEEK_12`, and `MAX`.

2. **Bytecode Versions**: Each VHLO version is associated with a specific bytecode version [stablehlo/dialect/Version.h:72-73](), ensuring that bytecode serialized with one version can be deserialized with another compatible version.

3. **Version-specific Target Selection**: The `fromCompatibilityRequirement` method [stablehlo/dialect/Version.cpp:75-93]() allows selecting appropriate versions based on specific compatibility requirements.

## Design Principles

VHLO is designed based on the following principles [stablehlo/dialect/VhloOps.td:66-79]():

1. **Radical Minimalism**: VHLO is a "shallow" versioned copy of the StableHLO dialect, simplified to a bare minimum.

2. **Limited Use of Traits**: VHLO avoids using traits except when necessary, such as for the `Terminator` trait for `ReturnOp` or for ops with multiple variadic arguments.

3. **Generic Types**: VHLO uses `VHLO_AnyType` or `Variadic<VHLO_AnyType>` for all operands and results.

4. **Generic Attributes**: VHLO uses `VHLO_AnyAttr` for all attributes.

5. **Generic Regions**: VHLO uses `VHLO_AnyRegion` for all regions.

6. **Minimal Verification**: VHLO avoids verifiers except for the assembly format for `FuncOp` to ensure readable output.

## Components

VHLO consists of operations, types, attributes, and interfaces, all of which are versioned to ensure compatibility across different StableHLO versions.

### Operations

VHLO operations are versioned copies of corresponding StableHLO operations, with version suffixes like `V1` or `V2`. For example, the `stablehlo.add` operation corresponds to `vhlo.add_v1` [stablehlo/dialect/VhloOps.td:80-88]().

Each operation defines its valid version range by implementing the `VersionedOpInterface` [stablehlo/dialect/VhloOps.td:26-36]():

```mermaid
classDiagram
    class VersionedOpInterface {
        +getMinVersion() Version
        +getMaxVersion() Version
    }
    
    class VHLO_Op {
        +mnemonic: string
        +minVersion: string
        +maxVersion: string
        +traits: list
    }
    
    class AddOpV1 {
        +mnemonic: "add_v1"
        +minVersion: "0.9.0"
        +maxVersion: "current"
    }
    
    class DotGeneralOpV1 {
        +mnemonic: "dot_general_v1"
        +minVersion: "0.9.0"
        +maxVersion: "1.5.0"
    }
    
    class DotGeneralOpV2 {
        +mnemonic: "dot_general_v2"
        +minVersion: "1.6.0"
        +maxVersion: "current"
    }
    
    VersionedOpInterface <|-- VHLO_Op
    VHLO_Op <|-- AddOpV1
    VHLO_Op <|-- DotGeneralOpV1
    VHLO_Op <|-- DotGeneralOpV2
```

When an operation changes significantly between versions, a new version of the operation is created with an incremented version suffix (like `V2` in `dot_general_v2`). This approach maintains backward compatibility while allowing the dialect to evolve.

### Types

VHLO types are versioned copies of StableHLO types, implementing the `VersionedTypeInterface` [stablehlo/dialect/VhloTypes.td:24-33](). For example, the `tensor` type corresponds to `tensor_v1` [stablehlo/dialect/VhloTypes.td:184-206]().

```mermaid
classDiagram
    class VersionedTypeInterface {
        +getMinVersion() Version
        +getMaxVersion() Version
    }
    
    class VHLO_TypeDef {
        +cppName: string
        +name: string
        +minVersion: string
        +maxVersion: string
    }
    
    class RankedTensorV1 {
        +cppName: "RankedTensorV1"
        +name: "tensor_v1"
        +minVersion: "0.9.0"
        +maxVersion: "current"
        +parameters: shape, elementType, encoding
    }
    
    class FloatF8E4M3V1 {
        +cppName: "FloatF8E4M3V1"
        +name: "f8E4M3_v1"
        +minVersion: "1.7.0"
        +maxVersion: "current"
    }
    
    VersionedTypeInterface <|-- VHLO_TypeDef
    VHLO_TypeDef <|-- RankedTensorV1
    VHLO_TypeDef <|-- FloatF8E4M3V1
```

New types (like `f8E4M3_v1`) are introduced in specific versions, and each type has a defined version range where it's valid.

### Attributes

VHLO attributes are versioned copies of StableHLO attributes, implementing the `VersionedAttrInterface` [stablehlo/dialect/VhloEnums.td:26-36](). For example, the `comparison_direction` attribute corresponds to `comparison_direction_v1` [stablehlo/dialect/VhloEnums.td:80-81]().

```mermaid
classDiagram
    class VersionedAttrInterface {
        +getMinVersion() Version
        +getMaxVersion() Version
    }
    
    class VHLO_AttrDef {
        +name: string
        +minVersion: string
        +maxVersion: string
    }
    
    class ComparisonDirectionV1Attr {
        +name: "comparison_direction_v1"
        +minVersion: "0.9.0"
        +maxVersion: "current"
        +values: EQ, NE, GE, GT, LE, LT
    }
    
    class ResultAccuracyV1Attr {
        +name: "result_accuracy_v1"
        +minVersion: "1.9.0"
        +maxVersion: "current"
        +parameters: atol, rtol, ulps, mode
    }
    
    VersionedAttrInterface <|-- VHLO_AttrDef
    VHLO_AttrDef <|-- ComparisonDirectionV1Attr
    VHLO_AttrDef <|-- ResultAccuracyV1Attr
```

Like types, new attributes (such as `result_accuracy_v1`) are introduced in specific versions with defined validity ranges.

### Interfaces

VHLO defines several interfaces for version management:

1. `VersionedOpInterface`: Provides methods to get the minimum and maximum versions for operations [stablehlo/dialect/VhloOps.td:26-36]()
2. `VersionedTypeInterface`: Provides methods to get the minimum and maximum versions for types [stablehlo/dialect/VhloTypes.td:24-33]()
3. `VersionedAttrInterface`: Provides methods to get the minimum and maximum versions for attributes [stablehlo/dialect/VhloEnums.td:26-36]()
4. `VersionedOpConstraintInterface`: Provides methods to validate version-specific constraints [stablehlo/dialect/VhloOps.td:38-47]()

## Serialization and Deserialization

VHLO provides a bytecode format for serializing and deserializing programs. The format is designed to be stable across versions, with specific codes for types, attributes, and operations.

```mermaid
sequenceDiagram
    participant StableHLO as "StableHLO Program"
    participant VHLO as "VHLO Program"
    participant ByteCode as "Bytecode"
    
    StableHLO->>VHLO: 1. StableHLO to VHLO Conversion
    Note over VHLO: Convert StableHLO ops to VHLO ops
    Note over VHLO: Convert StableHLO types to VHLO types
    Note over VHLO: Convert StableHLO attrs to VHLO attrs
    
    VHLO->>ByteCode: 2. VHLO Serialization
    Note over ByteCode: Write type codes
    Note over ByteCode: Write attribute codes
    Note over ByteCode: Write operation codes
    
    ByteCode->>VHLO: 3. VHLO Deserialization
    Note over VHLO: Read type codes
    Note over VHLO: Read attribute codes
    Note over VHLO: Read operation codes
    
    VHLO->>StableHLO: 4. VHLO to StableHLO Conversion
    Note over StableHLO: Convert VHLO ops to StableHLO ops
    Note over StableHLO: Convert VHLO types to StableHLO types
    Note over StableHLO: Convert VHLO attrs to StableHLO attrs
```

The serialization process converts a StableHLO program to VHLO, which is then serialized to bytecode. The deserialization process reverses this, converting bytecode to VHLO, which is then converted back to StableHLO.

### Bytecode Format

The bytecode format includes specific codes for different entities [stablehlo/dialect/VhloBytecode.cpp]():

1. **AttributeCode**: For encoding VHLO attributes [stablehlo/dialect/VhloBytecode.cpp:80-194]()
2. **TypeCode**: For encoding VHLO types [stablehlo/dialect/VhloBytecode.cpp:202-380]()
3. **EnumCode**: For encoding VHLO enums [stablehlo/dialect/VhloBytecode.cpp:382-406]()

Each code is carefully designed to ensure backward and forward compatibility, so that programs serialized with one version can be deserialized with another compatible version.

### stablehlo-translate Tool

The `stablehlo-translate` tool provides command-line interfaces for serializing and deserializing StableHLO programs:

```bash
# Serialize a StableHLO program to bytecode
stablehlo-translate --serialize --target=current input.mlir > output.mlir.bc

# Deserialize bytecode to a StableHLO program
stablehlo-translate --deserialize input.mlir.bc > output.mlir

# Serialize with specific compatibility requirements
stablehlo-translate --serialize --target=1.8.0 input.mlir > output.mlir.bc
```

Tests for serialization and deserialization can be found in [stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir:1-13]().

## Conversion Between StableHLO and VHLO

VHLO provides mechanisms to convert between StableHLO and VHLO representations:

```mermaid
graph TD
    StableHLO["StableHLO Program"] --> StableHLOToVHLO["StableHLO to VHLO Conversion<br>(StablehloLegalizeToVhlo)"]
    StableHLOToVHLO --> VHLO["VHLO Program"]
    VHLO --> VHLOToStableHLO["VHLO to StableHLO Conversion<br>(VhloLegalizeToStablehlo)"]
    VHLOToStableHLO --> StableHLO
    VHLO --> VHLOToVersion["VHLO to Version Adaptation<br>(VhloToVersion)"]
    VHLOToVersion --> VersionedVHLO["Versioned VHLO Program"]
    
    subgraph "Example Conversions"
        StableHLOAdd["stablehlo.add"] --> VHLOAddV1["vhlo.add_v1"]
        StableHLOTensorType["tensor<f32>"] --> VHLOTensorV1Type["tensor_v1<f32_v1>"]
        StableHLOComparisonDir["comparison_direction = EQ"] --> VHLOComparisonDirV1["comparison_direction_v1 = EQ"]
    end
```

### StableHLO to VHLO Conversion

This process converts a StableHLO program to VHLO by transforming operations, types, and attributes to their VHLO counterparts with version annotations.

The conversion is implemented in the `StablehloToVhloTypeConverter` class [stablehlo/transforms/StablehloLegalizeToVhlo.cpp:57-102]() and in pattern-based converters for operations and attributes [stablehlo/transforms/StablehloLegalizeToVhlo.cpp:116-246]().

### VHLO to StableHLO Conversion

This process converts a VHLO program back to StableHLO by removing version annotations and transforming operations, types, and attributes to their StableHLO counterparts.

The conversion is implemented in the `VhloToStablehloTypeConverter` class [stablehlo/transforms/VhloLegalizeToStablehlo.cpp:58-78]() and in pattern-based converters for operations and attributes [stablehlo/transforms/VhloLegalizeToStablehlo.cpp:92-196]().

### Version-Specific Adaptations

VHLO provides mechanisms to adapt a program to a specific version, transforming operations, types, or attributes to equivalent forms supported in the target version.

The adaptation is implemented in the `VhloToVersionConverter` class [stablehlo/transforms/VhloToVersion.cpp:59-69]() and in various pattern-based converters for specific version transformations [stablehlo/transforms/VhloToVersion.cpp:447-461]().

## Mapping Between StableHLO and VHLO

The mapping between StableHLO and VHLO constructs is defined in [stablehlo/transforms/MapStablehloToVhlo.h](), which provides template specializations to map between the two dialects.

Here are some examples of the mapping:

| StableHLO | VHLO |
|-----------|------|
| `stablehlo.add` | `vhlo.add_v1` |
| `stablehlo.all_gather` | `vhlo.all_gather_v2` |
| `stablehlo.dot_general` | `vhlo.dot_general_v2` |
| `tensor<f32>` | `tensor_v1<f32_v1>` |
| `comparison_direction = EQ` | `comparison_direction_v1 = EQ` |
| `precision = HIGH` | `precision_v1 = HIGH` |

The mapping is implemented using two template structs:
1. `StablehloToVhloOpImpl`: Maps StableHLO operation types to VHLO operation types [stablehlo/transforms/MapStablehloToVhlo.h:34-36]()
2. `VhloToStablehloOpImpl`: Maps VHLO operation types to StableHLO operation types [stablehlo/transforms/MapStablehloToVhlo.h:27-31]()

## Role in the StableHLO Ecosystem

VHLO plays a crucial role in the StableHLO ecosystem by enabling serialization, deserialization, and version compatibility.

```mermaid
graph TD
    subgraph "ML Frameworks"
        TensorFlow["TensorFlow"]
        JAX["JAX"]
        PyTorch["PyTorch"]
    end
    
    subgraph "ML Compilers"
        XLA["XLA"]
        IREE["IREE"]
    end
    
    subgraph "StableHLO Ecosystem"
        StableHLO["StableHLO Dialect"]
        VHLO["VHLO Dialect"]
        Bytecode["Bytecode Format"]
        Compatibility["Compatibility Layer"]
    end
    
    TensorFlow --> StableHLO
    JAX --> StableHLO
    PyTorch --> StableHLO
    
    StableHLO <--> VHLO
    VHLO <--> Bytecode
    VHLO <--> Compatibility
    
    Bytecode --> XLA
    Bytecode --> IREE
```

By providing a stable serialization format with explicit versioning, VHLO enables StableHLO programs to be exchanged between different ML frameworks and compilers, even when they use different versions of StableHLO.

## Conclusion

VHLO is a critical component of the StableHLO ecosystem that provides a stable serialization format and enables version compatibility. Through its versioned dialect design, VHLO ensures that StableHLO programs can be used across different versions of the dialect, maintaining backward and forward compatibility.

This makes VHLO an essential tool for the deployment and distribution of StableHLO programs, facilitating interoperability between different ML frameworks and compilers.

---

# Page: Serialization and Bytecode

# Serialization and Bytecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/bytecode.md](docs/bytecode.md)
- [docs/compatibility.md](docs/compatibility.md)
- [docs/governance.md](docs/governance.md)
- [docs/reference.md](docs/reference.md)
- [docs/reference_checklist.md](docs/reference_checklist.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/spec_checklist.md](docs/spec_checklist.md)
- [docs/type_inference.md](docs/type_inference.md)
- [docs/vhlo.md](docs/vhlo.md)
- [docs/vhlo_checklist.md](docs/vhlo_checklist.md)
- [rfcs/20220912-compatibility.md](rfcs/20220912-compatibility.md)
- [rfcs/images/20220912-compatibility/version_dialect.png](rfcs/images/20220912-compatibility/version_dialect.png)
- [stablehlo/CMakeLists.txt](stablehlo/CMakeLists.txt)
- [stablehlo/api/CMakeLists.txt](stablehlo/api/CMakeLists.txt)
- [stablehlo/dialect/CMakeLists.txt](stablehlo/dialect/CMakeLists.txt)
- [stablehlo/dialect/ChloBytecode.cpp](stablehlo/dialect/ChloBytecode.cpp)
- [stablehlo/dialect/StablehloBytecode.cpp](stablehlo/dialect/StablehloBytecode.cpp)
- [stablehlo/dialect/Version.cpp](stablehlo/dialect/Version.cpp)
- [stablehlo/dialect/Version.h](stablehlo/dialect/Version.h)
- [stablehlo/dialect/VhloBytecode.cpp](stablehlo/dialect/VhloBytecode.cpp)
- [stablehlo/dialect/VhloDialect.td](stablehlo/dialect/VhloDialect.td)
- [stablehlo/dialect/VhloTypes.cpp](stablehlo/dialect/VhloTypes.cpp)
- [stablehlo/dialect/VhloTypes.td](stablehlo/dialect/VhloTypes.td)
- [stablehlo/integrations/python/tests/CMakeLists.txt](stablehlo/integrations/python/tests/CMakeLists.txt)
- [stablehlo/reference/Axes.cpp](stablehlo/reference/Axes.cpp)
- [stablehlo/tests/ops_stablehlo_roundtrip.mlir](stablehlo/tests/ops_stablehlo_roundtrip.mlir)
- [stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir](stablehlo/tests/vhlo/stablehlo_legalize_to_vhlo.mlir)

</details>



This page describes StableHLO's serialization mechanism and bytecode format, which enable portable artifacts with backward and forward compatibility guarantees. For information about compatibility guarantees themselves, see [Versioning and Compatibility](#3).

## Serialization Architecture

StableHLO provides a serialization mechanism that enables portable artifacts to be exchanged between different ML frameworks and compilers. The serialization architecture uses VHLO (Versioned StableHLO) as an intermediate representation to ensure compatibility across different versions.

```mermaid
flowchart LR
    subgraph "Producer"
        stablehloP["StableHLO Program"]
        vhloP["VHLO Program<br>(Versioned)"]
        bytecodeP["Portable Artifact<br>(.mlir.bc)"]
    end
    
    subgraph "Consumer"
        bytecodeC["Portable Artifact<br>(.mlir.bc)"]
        vhloC["VHLO Program<br>(Versioned)"]
        stablehloC["StableHLO Program"]
    end
    
    stablehloP -->|"StableHLO → VHLO<br>Conversion"| vhloP
    vhloP -->|"Serialize<br>(Bytecode)"| bytecodeP
    
    bytecodeP ==>|"Transport"| bytecodeC
    
    bytecodeC -->|"Deserialize<br>(Bytecode)"| vhloC
    vhloC -->|"VHLO → StableHLO<br>Conversion"| stablehloC
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [docs/vhlo.md](), [docs/compatibility.md](), [stablehlo/dialect/VhloDialect.td:17-59]()

### Key Components

1. **StableHLO Dialect**: The primary dialect that represents operations as defined in the StableHLO specification.

2. **VHLO Dialect**: A versioned copy of the StableHLO dialect that captures each version of every operation, attribute, and type. VHLO enables serialization and deserialization to/from different versions of StableHLO.

3. **Bytecode Format**: StableHLO uses the MLIR Bytecode Format for efficient serialization.

4. **Versioning System**: Tracks compatibility between different versions of StableHLO.

Sources: [stablehlo/dialect/VhloDialect.td:17-59](), [docs/bytecode.md]()

## Bytecode Format

StableHLO uses the MLIR Bytecode Format for serialization. This binary format provides efficient serialization/deserialization, smaller payload sizes, and memory mapping capabilities.

Each dialect (StableHLO, VHLO, CHLO) has its own bytecode implementation that handles the serialization and deserialization of its operations, attributes, and types:

```mermaid
flowchart TD
    subgraph "Bytecode Interface"
        stablehloBytecode["StablehloBytecodeInterface"]
        vhloBytecode["VhloBytecodeInterface"]
        chloBytecode["ChloBytecodeInterface"]
    end
    
    subgraph "Encoding"
        attributeCodes["AttributeCode Enum"]
        typeCodes["TypeCode Enum"]
    end
    
    subgraph "Operations"
        writeOps["write(op, writer)"]
        readOps["readAttribute/readType"]
    end
    
    stablehloBytecode -->|"implements"| writeOps
    stablehloBytecode -->|"implements"| readOps
    vhloBytecode -->|"implements"| writeOps
    vhloBytecode -->|"implements"| readOps
    chloBytecode -->|"implements"| writeOps
    chloBytecode -->|"implements"| readOps
    
    attributeCodes -->|"used by"| readOps
    attributeCodes -->|"used by"| writeOps
    typeCodes -->|"used by"| readOps
    typeCodes -->|"used by"| writeOps
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [stablehlo/dialect/StablehloBytecode.cpp:214-588](), [stablehlo/dialect/VhloBytecode.cpp:407-594](), [stablehlo/dialect/ChloBytecode.cpp:31-56]()

### Bytecode Encoding

Each dialect defines encoding schemes for its attributes and types using enums:

- **AttributeCode**: Identifies which attribute is being encoded/decoded
- **TypeCode**: Identifies which type is being encoded/decoded

These codes ensure that the serialization format remains stable and that older bytecode can still be interpreted by newer versions of the library.

Sources: [stablehlo/dialect/VhloBytecode.cpp:72-394](), [stablehlo/dialect/StablehloBytecode.cpp:68-214]()

## Versioning System

StableHLO uses semantic versioning (Major.Minor.Patch) for releases, with each version having specific compatibility guarantees.

### Version Structure

The versioning system is implemented through the `Version` class, which manages the compatibility between different versions of StableHLO.

```mermaid
classDiagram
    class Version {
        +int64_t majorMinorPatch[3]
        +static Version getCurrentVersion()
        +static Version getMinimumVersion()
        +static Version fromString(StringRef versionRef)
        +static Version fromCompatibilityRequirement(CompatibilityRequirement)
        +FailureOr<int64_t> getBytecodeVersion()
        +int64_t getMajor()
        +int64_t getMinor()
        +int64_t getPatch()
        +string toString()
    }
    
    class CompatibilityRequirement {
        <<enum>>
        NONE
        WEEK_4
        WEEK_12
        MAX
    }
    
    Version --> CompatibilityRequirement : uses
```

Sources: [stablehlo/dialect/Version.h:34-106](), [stablehlo/dialect/Version.cpp:58-102]()

### MLIR Bytecode Format Versions

Each StableHLO version is associated with a specific MLIR Bytecode Format version. When the MLIR Bytecode Format version is incremented, the next release of StableHLO will increment the minor version and update the mapping in `Version::getBytecodeVersion()`.

```mermaid
flowchart LR
    subgraph "StableHLO Versions"
        v090["v0.9.0"]
        v0100["v0.10.0"]
        v0120["v0.12.0"]
        v0140["v0.14.0"]
        v0150["v0.15.0"]
        vCurrent["v(current)"]
    end
    
    subgraph "MLIR Bytecode Format"
        bc0["Format v0"]
        bc1["Format v1"]
        bc3["Format v3"]
        bc4["Format v4"]
        bc6["Format v6"]
    end
    
    v090 -->|"maps to"| bc0
    v0100 -->|"maps to"| bc1
    v0120 -->|"maps to"| bc3
    v0140 -->|"maps to"| bc4
    v0150 -->|"maps to"| bc6
    vCurrent -->|"maps to"| bc6
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [stablehlo/dialect/Version.cpp:65-72](), [docs/vhlo.md:79-88]()

## Serialization APIs

StableHLO provides multiple interfaces to create and read portable artifacts.

### Command-line Tool: `stablehlo-translate`

```
# Write a StableHLO program to a portable artifact
$ stablehlo-translate --serialize file.mlir --target=0.9.0 > portable_artifact.mlir.bc

# Read StableHLO portable artifact
$ stablehlo-translate --deserialize portable_artifact.mlir.bc
```

Sources: [docs/compatibility.md:49-59]()

### C++ API

StableHLO offers C++ APIs for serialization and deserialization:

```mermaid
flowchart LR
    subgraph "API Header Files"
        portableAPI["PortableApi.h"]
        version["Version.h"]
        serialization["Serialization.h"]
    end
    
    subgraph "Key Functions"
        current["getCurrentVersion()"]
        minimum["getMinimumVersion()"]
        compatReq["fromCompatibilityRequirement()"]
        serialize["serializePortableArtifact()"]
        deserialize["deserializePortableArtifact()"]
    end
    
    portableAPI -->|"provides"| current
    portableAPI -->|"provides"| minimum
    
    version -->|"provides"| compatReq
    
    serialization -->|"provides"| serialize
    serialization -->|"provides"| deserialize
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Key API functions:

- `getCurrentVersion()`: Get the current StableHLO version.
- `getMinimumVersion()`: Get the minimum supported StableHLO version.
- `fromCompatibilityRequirement(requirement)`: Get a target version based on compatibility requirements.
- `serializePortableArtifact(module, targetVersion, os)`: Serialize a StableHLO program to a portable artifact.
- `deserializePortableArtifact(sourceStr, context)`: Deserialize a portable artifact to a StableHLO program.

Sources: [docs/compatibility.md:62-134](), [stablehlo/api/CMakeLists.txt:15-30]()

### Python API

Python bindings to the C++ compatibility APIs are also provided:

```python
# Key Python API functions
get_version_from_compatibility_requirement(requirement)
get_current_version()
get_minimum_version()
serialize_portable_artifact(module, target_version)
deserialize_portable_artifact(context, artifact)
```

Sources: [docs/compatibility.md:138-163](), [stablehlo/integrations/python/tests/CMakeLists.txt:1-40]()

## Compatibility Mechanisms

StableHLO provides both forward and backward compatibility through the VHLO dialect.

### Forward Compatibility

Forward compatibility allows newer versions of StableHLO to target older versions when serializing. This is achieved by converting StableHLO to VHLO and then downgrading the VHLO ops to a target version.

```mermaid
flowchart LR
    subgraph "Producer (Newer Version)"
        stablehloNew["StableHLO Program"]
        vhloNew["VHLO Program"]
        vhloDowngraded["Downgraded VHLO Program"]
        bytecodeNew["Portable Artifact"]
    end
    
    subgraph "Consumer (Older Version)"
        bytecodeOld["Portable Artifact"]
        vhloOld["VHLO Program"]
        stablehloOld["StableHLO Program"]
    end
    
    stablehloNew -->|"StableHLO → VHLO"| vhloNew
    vhloNew -->|"Downgrade to target version"| vhloDowngraded
    vhloDowngraded -->|"Serialize"| bytecodeNew
    
    bytecodeNew ==>|"Transport"| bytecodeOld
    
    bytecodeOld -->|"Deserialize"| vhloOld
    vhloOld -->|"VHLO → StableHLO"| stablehloOld
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

This process will fail if the program uses features that don't exist in the target version, providing early detection of compatibility issues at serialization time.

Sources: [docs/vhlo.md:52-63](), [docs/compatibility.md:19-34]()

### Backward Compatibility

Backward compatibility allows older portable artifacts to be consumed by newer versions of StableHLO. This is achieved by upgrading VHLO ops to their latest version before converting back to StableHLO.

```mermaid
flowchart LR
    subgraph "Producer (Older Version)"
        stablehloOld["StableHLO Program"]
        vhloOld["VHLO Program"]
        bytecodeOld["Portable Artifact"]
    end
    
    subgraph "Consumer (Newer Version)"
        bytecodeNew["Portable Artifact"]
        vhloNew["VHLO Program"]
        vhloUpgraded["Upgraded VHLO Program"]
        stablehloNew["StableHLO Program"]
    end
    
    stablehloOld -->|"StableHLO → VHLO"| vhloOld
    vhloOld -->|"Serialize"| bytecodeOld
    
    bytecodeOld ==>|"Transport"| bytecodeNew
    
    bytecodeNew -->|"Deserialize"| vhloNew
    vhloNew -->|"Upgrade to latest version"| vhloUpgraded
    vhloUpgraded -->|"VHLO → StableHLO"| stablehloNew
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

All VHLO programs within the compatibility window are guaranteed to be upgradeable to StableHLO.

Sources: [docs/vhlo.md:64-74](), [docs/compatibility.md:19-34]()

### Compatibility Requirements

The `CompatibilityRequirement` enum provides predefined compatibility durations:

| Requirement | Description |
|-------------|-------------|
| `NONE` | Use the current version (no compatibility requirement) |
| `WEEK_4` | Target a version that is at least 4 weeks old |
| `WEEK_12` | Target a version that is at least 12 weeks old |
| `MAX` | Target the minimum supported version (maximum compatibility) |

Sources: [stablehlo/dialect/Version.h:48-63](), [stablehlo/dialect/Version.cpp:75-93](), [docs/compatibility.md:84-104]()

## Out of Scope

The serialization and bytecode mechanisms have some limitations:

1. **Non-portable artifacts**: Compatibility guarantees only apply to portable artifacts created using the provided APIs. Other formats (e.g., prettyprinted representations) have no compatibility guarantees.

2. **Unspecced features**: Features not yet part of the StableHLO specification may undergo incompatible changes.

3. **Bug compatibility**: Implementations contradicting the StableHLO specification may be fixed without backward compatibility.

4. **Numerical accuracy**: StableHLO doesn't guarantee consistent numerical accuracy across different implementations.

Sources: [docs/compatibility.md:192-220]()

---

# Page: Reference Interpreter

# Reference Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [docs/status.md](docs/status.md)
- [stablehlo/dialect/StablehloOps.td](stablehlo/dialect/StablehloOps.td)
- [stablehlo/reference/CMakeLists.txt](stablehlo/reference/CMakeLists.txt)
- [stablehlo/reference/Element.cpp](stablehlo/reference/Element.cpp)
- [stablehlo/reference/Element.h](stablehlo/reference/Element.h)
- [stablehlo/reference/Ops.cpp](stablehlo/reference/Ops.cpp)
- [stablehlo/reference/Ops.h](stablehlo/reference/Ops.h)
- [stablehlo/reference/Tensor.cpp](stablehlo/reference/Tensor.cpp)
- [stablehlo/reference/Tensor.h](stablehlo/reference/Tensor.h)
- [stablehlo/reference/Types.cpp](stablehlo/reference/Types.cpp)
- [stablehlo/tests/interpret/check.mlir](stablehlo/tests/interpret/check.mlir)
- [stablehlo/tests/interpret/printing.mlir](stablehlo/tests/interpret/printing.mlir)
- [stablehlo/tools/CMakeLists.txt](stablehlo/tools/CMakeLists.txt)
- [stablehlo/tools/StablehloLspServerMain.cpp](stablehlo/tools/StablehloLspServerMain.cpp)
- [stablehlo/tools/StablehloTranslateMain.cpp](stablehlo/tools/StablehloTranslateMain.cpp)

</details>



The StableHLO Reference Interpreter provides a canonical implementation of the semantics for StableHLO operations. It serves as the definitive reference for how StableHLO operations should behave, ensuring consistent execution across different compilers and platforms that implement StableHLO. This document explains the architecture, components, and usage of the Reference Interpreter.

For information about operation evaluation by the Reference Interpreter, see [Operation Evaluation](#4.2). For information about the tensor implementation used by the interpreter, see [Tensor Implementation](#4.1).

## Architecture Overview

The Reference Interpreter is designed around a few core abstractions that work together to evaluate StableHLO operations:

```mermaid
graph TD
    subgraph "Reference Interpreter Core"
        eval["eval(Region, InterpreterValue[], InterpreterFallback*, Process*, Scope*)"]
        scope["Scope"]
        element["Element"]
        tensor["Tensor"]
        value["InterpreterValue"]
    end
    
    subgraph "Operation Handlers"
        ops["Operation Implementation Functions<br>(absOp, addOp, etc.)"]
    end
    
    subgraph "Execution & Data Flow"
        process["Process"]
        token["Token"]
    end
    
    subgraph "Extension Mechanisms"
        fallback["InterpreterFallback"]
    end
    
    eval --> ops
    eval --> scope
    scope --> value
    value --> tensor
    value --> token
    tensor --> element
    ops --> tensor
    ops --> process
    ops --> token
    eval --> fallback
```

The main entry point for the Reference Interpreter is the `eval` function in `Ops.cpp`, which takes a MLIR region (containing StableHLO operations), input values, and execution context, then evaluates the operations and returns the results.

Sources: [stablehlo/reference/Ops.h:216-221](), [stablehlo/reference/Ops.cpp:348-367]()

## Core Components

### InterpreterValue

`InterpreterValue` is a container that can hold either a `Tensor` or a `Token`. It's used to represent the values that flow through a StableHLO program during execution.

```mermaid
classDiagram
    class InterpreterValue {
        +isTensor(): bool
        +isToken(): bool
        +get~Tensor~(): Tensor
        +get~Token~(): Token
    }
    
    InterpreterValue --> Tensor: may contain
    InterpreterValue --> Token: may contain
```

Sources: [stablehlo/reference/Value.h](), [stablehlo/reference/Value.cpp]()

### Tensor

The `Tensor` class is a central abstraction in the Reference Interpreter, representing an n-dimensional array of elements. It provides methods to access and modify individual elements, as well as to query metadata like shape and element type.

```mermaid
classDiagram
    class Tensor {
        +getType(): ShapedType
        +getRank(): int64_t
        +getShape(): Sizes
        +getNumElements(): int64_t
        +getElementType(): Type
        +get(Index): Element
        +set(Index, Element): void
    }
    
    class Element {
        +getType(): Type
        +getIntegerValue(): APInt
        +getBooleanValue(): bool
        +getFloatValue(): APFloat
        +getComplexValue(): complex~APFloat~
    }
    
    class Buffer {
        +getType(): ShapedType
        +getData(): ArrayRef~char~
        +getMutableData(): MutableArrayRef~char~
    }
    
    Tensor --> "1" Buffer: stores data in
    Tensor ..> Element: returns/accepts
```

The `Tensor` class uses a reference-counted buffer to store its data, which allows for efficient copying and passing of tensors. Elements are accessed and modified using multi-dimensional indices.

Sources: [stablehlo/reference/Tensor.h](), [stablehlo/reference/Tensor.cpp](), [stablehlo/reference/Element.h](), [stablehlo/reference/Element.cpp]()

### Scope

The `Scope` class manages the mapping between MLIR values and their runtime values during execution. It's used to track the values of variables as operations are executed.

```mermaid
graph TD
    subgraph "Scope Management"
        Scope["Scope"]
        Parent["Parent Scope"]
        ValueMap["Value Map<br>MLIR Value → InterpreterValue"]
    end
    
    Scope --> Parent: "optional parent scope"
    Scope --> ValueMap: "manages"
```

Sources: [stablehlo/reference/Scope.h](), [stablehlo/reference/Scope.cpp]()

### Process 

The `Process` class represents a process in a distributed computation environment. It's used for operations that involve communication or need process-specific information.

Sources: [stablehlo/reference/Process.h](), [stablehlo/reference/Process.cpp]()

## Operation Evaluation

The Reference Interpreter evaluates StableHLO operations by mapping each operation to a corresponding implementation function. The main evaluation logic is in the `eval` function, which:

1. Creates a new scope for the region being evaluated
2. Adds the input arguments to the scope
3. Iterates through each operation in the region
4. Dispatches to the appropriate operation handler function
5. Stores the results in the scope
6. Returns the values for the region's terminator operation

```mermaid
flowchart TD
    Start["eval(Region, inputs...)"] --> CreateScope["Create scope and add inputs"]
    CreateScope --> LoopStart["For each operation in region"]
    LoopStart --> CheckOp["Identify operation type"]
    CheckOp --> Dispatch["Dispatch to operation handler<br>(e.g., absOp, addOp, etc.)"]
    Dispatch --> GetInputs["Get input tensors from scope"]
    GetInputs --> ExecuteOp["Execute operation-specific logic"]
    ExecuteOp --> StoreResult["Store result in scope"]
    StoreResult --> LoopNext["Next operation"]
    LoopNext --> LoopStart
    LoopStart -- "all operations processed" --> Return["Return terminator values"]
```

Operation handler functions implement the semantics for specific StableHLO operations. For example, `absOp` computes the absolute value of a tensor, and `addOp` adds two tensors element-wise.

Sources: [stablehlo/reference/Ops.cpp:348-367](), [stablehlo/reference/Ops.cpp:370-1087]()

### Supported Operations

The Reference Interpreter supports all StableHLO operations defined in the specification. Each operation is implemented as a standalone function in the `stablehlo` namespace. For instance:

- Unary operations: `absOp`, `expOp`, `logOp`, etc.
- Binary operations: `addOp`, `mulOp`, `divOp`, etc.
- Reduction operations: `reduceOp`, `reduceWindowOp`, etc.
- Shape manipulation: `reshapeOp`, `transposeOp`, etc.
- Control flow: `ifOp`, `whileOp`, `caseOp`, etc.

The implementation status of each operation can be found in the status document. Most core operations are fully implemented, while some more complex operations are still being worked on.

| Operation Category | Examples | Status |
|-------------------|----------|--------|
| Unary Elementwise | abs, ceil, floor, log, sqrt | Fully implemented |
| Binary Elementwise | add, subtract, multiply, divide | Fully implemented |
| Reduction | reduce, reduce_window | Fully implemented |
| Shape Manipulation | reshape, transpose, broadcast_in_dim | Fully implemented |
| Control Flow | if, while, case | Fully implemented |
| Linear Algebra | dot, dot_general, convolution | Fully implemented |
| Collective | all_gather, all_reduce, all_to_all | Fully implemented |
| Complex | FFT | In progress |

Sources: [stablehlo/reference/Ops.h:34-209](), [docs/status.md:44-159]()

## Using the Reference Interpreter

The Reference Interpreter can be invoked using the `stablehlo-translate` tool with the `--interpret` option. This tool reads a StableHLO program from standard input, executes it, and outputs the results.

```bash
stablehlo-translate --interpret input.mlir
```

Additional options include:

- `--args=[dense<...>, ...]`: Provide input arguments to the interpreter
- `--interpreter-print-dense`: Print results as dense attributes
- `--probe-output-dir=<dir>`: Save intermediate tensor values to a directory

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:80-86](), [stablehlo/tools/StablehloTranslateMain.cpp:240-336]()

### Example

The following example shows how to use the Reference Interpreter to evaluate a simple StableHLO program:

```mlir
func.func @main() -> tensor<3xi32> {
  %0 = stablehlo.constant dense<[1, 2, 3]> : tensor<3xi32>
  %1 = stablehlo.constant dense<[4, 5, 6]> : tensor<3xi32>
  %2 = stablehlo.add %0, %1 : tensor<3xi32>
  return %2 : tensor<3xi32>
}
```

When executed with the Reference Interpreter, this will output:

```
tensor<3xi32> {
  [5, 7, 9]
}
```

Sources: [stablehlo/tests/interpret/printing.mlir:1-79]()

## Integration with Testing Framework

The Reference Interpreter includes built-in support for testing via `check` operations that compare actual results with expected results. This allows for validation of StableHLO implementations against the reference semantics.

Example test using the check operations:

```mlir
func.func @check_eq() {
  %operand = stablehlo.constant dense<[-2, 0, 2]> : tensor<3xi64>
  %result = stablehlo.constant dense<[-2, 0, 2]> : tensor<3xi64>
  check.expect_eq %operand, %result : tensor<3xi64>
  func.return
}
```

Sources: [stablehlo/tests/interpret/check.mlir:1-60](), [stablehlo/tools/StablehloTranslateMain.cpp:126-246]()

## Implementation Details

### Tensor Storage and Element Access

Tensors store their data in a contiguous memory buffer, with elements laid out in row-major order. The `Tensor` class provides methods to access elements by their multi-dimensional indices, which are internally converted to linear indices into the buffer.

```mermaid
flowchart LR
    subgraph "Tensor Access"
        MultiDimIndex["Multi-dimensional Index<br>(i, j, k, ...)"] --> FlattenIndex["Flatten Index<br>linear = i*stride[0] + j*stride[1] + ..."]
        FlattenIndex --> AccessBuffer["Access Buffer<br>at linear offset"]
        AccessBuffer --> CreateElement["Create Element<br>with appropriate type"]
    end
```

Sources: [stablehlo/reference/Tensor.cpp:67-90](), [stablehlo/reference/Tensor.cpp:114-209]()

### Element Operations

The `Element` class provides a rich set of operations for manipulating tensor elements, including arithmetic, logical, and comparison operations. These operations are type-aware and handle different numeric types (integer, floating-point, complex) appropriately.

Sources: [stablehlo/reference/Element.h:84-133](), [stablehlo/reference/Element.cpp:314-433]()

### Fallback Mechanism

The Reference Interpreter provides a fallback mechanism through the `InterpreterFallback` interface, which allows handling operations that are not directly supported by the interpreter. This is particularly useful for testing operations that have specialized implementations.

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:150-169]()

## Conclusion

The Reference Interpreter is a critical component of the StableHLO ecosystem, providing a standard implementation of StableHLO semantics that serves as the ground truth for operation behavior. It's used for testing, validation, and as a reference for correctness when implementing StableHLO in other systems.

By providing a complete and accurate implementation of the StableHLO specification, the Reference Interpreter ensures interoperability between different ML frameworks and compilers that use StableHLO as a portability layer.

---

# Page: Tensor Implementation

# Tensor Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stablehlo/reference/CMakeLists.txt](stablehlo/reference/CMakeLists.txt)
- [stablehlo/reference/Tensor.cpp](stablehlo/reference/Tensor.cpp)
- [stablehlo/reference/Tensor.h](stablehlo/reference/Tensor.h)
- [stablehlo/reference/Types.cpp](stablehlo/reference/Types.cpp)
- [stablehlo/tests/interpret/check.mlir](stablehlo/tests/interpret/check.mlir)
- [stablehlo/tests/interpret/printing.mlir](stablehlo/tests/interpret/printing.mlir)
- [stablehlo/tools/CMakeLists.txt](stablehlo/tools/CMakeLists.txt)
- [stablehlo/tools/StablehloLspServerMain.cpp](stablehlo/tools/StablehloLspServerMain.cpp)
- [stablehlo/tools/StablehloTranslateMain.cpp](stablehlo/tools/StablehloTranslateMain.cpp)

</details>



This page documents the implementation of tensors in the StableHLO reference interpreter. Tensors are the fundamental data structures used to represent and manipulate n-dimensional arrays of data. This documentation covers the internal representation, memory layout, element access mechanisms, and supported data types in the tensor implementation.

For information about how StableHLO operations are evaluated using these tensors, see [Operation Evaluation](#4.2).

## Core Architecture

The tensor implementation in StableHLO consists of two main classes: the public-facing `Tensor` class that provides the API for creating and manipulating tensors, and the internal `detail::Buffer` class that manages the actual memory storage.

```mermaid
classDiagram
    class "Tensor" {
        +ShapedType getType()
        +int64_t getRank()
        +Sizes getShape()
        +Element get(Index)
        +void set(Index, Element)
        +const char* getData()
        +void print(raw_ostream&)
        +void dump()
        -IntrusiveRefCntPtr~Buffer~ impl_
    }
    
    class "detail::Buffer" {
        +ShapedType getType()
        +ArrayRef~char~ getData()
        +MutableArrayRef~char~ getMutableData()
        -ShapedType type_
        -AsmResourceBlob blob_
    }
    
    class "Element" {
        +APFloat getFloatValue()
        +APInt getIntegerValue()
        +bool getBooleanValue()
        +complex~APFloat~ getComplexValue()
    }
    
    class "Index" {
        +bool inBounds(Sizes)
        +size_t size()
        +int64_t operator[](size_t)
        +void push_back(int64_t)
        +void pop_back()
    }
    
    "Tensor" --> "detail::Buffer" : contains
    "Tensor" ..> "Element" : uses
    "Tensor" ..> "Index" : uses
```

Sources: [stablehlo/reference/Tensor.h:66-133](), [stablehlo/reference/Tensor.cpp:94-104]()

The `Tensor` class provides a reference-counted wrapper around `detail::Buffer`, which is responsible for the actual storage of tensor data. This design allows multiple tensors to share the same underlying storage when appropriate, and ensures proper memory management through reference counting.

## Memory Layout and Storage

Tensors use a canonical (row-major) memory layout, where elements are stored contiguously in memory with the rightmost dimension varying the fastest in memory addressing.

```mermaid
flowchart TD
    subgraph "Tensor Memory Layout Example"
        A["2D Tensor [2,3]"] --> B["Memory Layout"]
        B --> |"Row-major"| C["[0,0] [0,1] [0,2] [1,0] [1,1] [1,2]"]
    end
    
    subgraph "Stride Calculation"
        D["Shape [2,3]"] --> E["Strides [3,1]"]
        E --> |"For index [1,2]"| F["Offset = 1*3 + 2*1 = 5"]
    end
```

Sources: [stablehlo/reference/Tensor.cpp:67-90]()

### Index Flattening

To access elements in the underlying linear storage, the tensor implementation uses an index flattening mechanism that converts multi-dimensional indices to a linearized offset:

1. Compute strides for each dimension based on the tensor shape
2. For a tensor of shape [1,2,3], strides would be [6,3,1]
3. Multiply each index component by its corresponding stride and sum the results
4. Example: For index [0,1,2], the flattened index = 0*6 + 1*3 + 2*1 = 5

This computation is implemented in the `flattenIndex` function:

```mermaid
flowchart LR
    A["Multi-dimensional Index [i,j,k]"] --> B["Flatten Index"]
    B --> C["Linear Offset"]
    D["Tensor Shape [d1,d2,d3]"] --> E["Calculate Strides [s1,s2,s3]"]
    E --> B
```

Sources: [stablehlo/reference/Tensor.cpp:67-90]()

## Element Access

The tensor implementation provides methods for accessing and modifying individual tensor elements:

### Reading Elements

The `get` method retrieves an element at a specific multi-dimensional index:

1. Determine the element type of the tensor
2. Calculate the memory offset using `flattenIndex`
3. Access the raw data pointer at the calculated offset
4. Convert the raw memory data to an `Element` based on the element type

```mermaid
sequenceDiagram
    participant Client
    participant Tensor
    participant Buffer
    participant FlattenIndex
    
    Client->>Tensor: get(index)
    Tensor->>Tensor: elementType = getType().getElementType()
    Tensor->>FlattenIndex: offset = flattenIndex(getShape(), index)
    FlattenIndex-->>Tensor: linearized offset
    Tensor->>Buffer: dataPtr = getData().data()
    Buffer-->>Tensor: raw data pointer
    Tensor->>Tensor: elementPtr = dataPtr + offset * sizeof(element)
    Tensor->>Tensor: Convert raw memory to Element
    Tensor-->>Client: Element object
```

Sources: [stablehlo/reference/Tensor.cpp:114-209]()

### Writing Elements

The `set` method updates an element at a specific multi-dimensional index:

1. Determine the element type of the tensor
2. Calculate the memory offset using `flattenIndex`
3. Access the mutable data pointer at the calculated offset
4. Convert the `Element` to raw memory representation based on the element type

Sources: [stablehlo/reference/Tensor.cpp:211-342]()

## Supported Data Types

The tensor implementation supports a wide range of element types:

| Category | Types |
|----------|-------|
| Floating-Point | f4e2m1fn, f6e2m3fn, f6e3m2fn, f8e3m4, f8e4m3, f8e4m3fn, f8e4m3fnuz, f8e4m3b11fnuz, f8e5m2, f8e5m2fnuz, f8e8m0fnu, f16, bf16, f32, f64 |
| Integer | i1 (boolean), i2, i4, i8, i16, i32, i64, ui2, ui4, ui8, ui16, ui32, ui64 |
| Complex | complex\<f32\>, complex\<f64\> |

Sources: [stablehlo/reference/Tensor.cpp:114-209](), [stablehlo/reference/Tensor.cpp:211-342](), [stablehlo/reference/Types.cpp:27-71]()

### Type-Specific Storage

Different element types are stored differently in memory:

- **Sub-byte types (i2, i4, f4, etc.)**: Stored in uint8_t with special handling for bitwidth
- **Standard integer types**: Stored as int8_t, int16_t, int32_t, int64_t or unsigned variants
- **Floating-point types**: 
  - f16/bf16: Stored as uint16_t
  - f32: Stored as float
  - f64: Stored as double
- **Complex types**: Stored as std::complex\<float\> or std::complex\<double\>
- **Boolean type**: Stored as uint8_t (1 for true, 0 for false)

Sources: [stablehlo/reference/Tensor.cpp:114-209](), [stablehlo/reference/Tensor.cpp:407-568]()

## MLIR Integration

The tensor implementation provides seamless integration with MLIR's tensor representation through conversion functions.

### MLIR to Tensor Conversion

The `makeTensor` function creates a runtime `Tensor` from an MLIR `DenseElementsAttr`:

```mermaid
flowchart TD
    A["DenseElementsAttr"] --> B["makeTensor()"]
    B --> C["Tensor"]
    B --> D["Extract Type Information"]
    D --> E["Create Buffer with Appropriate Size"]
    E --> F["Copy & Convert Element Values"]
    F --> C
```

Sources: [stablehlo/reference/Tensor.cpp:406-568]()

### Tensor to MLIR Conversion

The `makeDenseElementsAttr` function creates an MLIR `DenseElementsAttr` from a runtime `Tensor`:

```mermaid
flowchart TD
    A["Tensor"] --> B["makeDenseElementsAttr()"]
    B --> C["DenseElementsAttr"]
    B --> D["Extract Type Information"]
    D --> E["Copy & Convert Element Values"]
    E --> F["Create Appropriate DenseElementsAttr"]
    F --> C
```

Sources: [stablehlo/reference/Tensor.cpp:583-646]()

## Utility Functions

The tensor implementation provides several utility functions:

### Iteration

The `index_begin` and `index_end` methods provide iterators for traversing all indices in a tensor:

```cpp
for (auto it = tensor.index_begin(); it != tensor.index_end(); ++it) {
  Element element = tensor.get(*it);
  // Process element
}
```

Sources: [stablehlo/reference/Tensor.cpp:344-348](), [stablehlo/reference/Tensor.h:128-129]()

### Printing and Debugging

The `print` and `dump` methods provide human-readable representations of tensors:

- `print`: Outputs to a specified stream
- `dump`: Outputs to standard error

The output format shows the tensor type and all elements in a nested structure that reflects the tensor's shape.

Sources: [stablehlo/reference/Tensor.cpp:350-404]()

## Use in the StableHLO Toolchain

The tensor implementation is a core component of the StableHLO reference interpreter and is used by the `stablehlo-translate` tool for interpreting StableHLO programs.

```mermaid
flowchart TD
    A["stablehlo-translate --interpret"] --> B["StableHLO Module"]
    B --> C["Reference Interpreter"]
    C --> D["Tensor Implementation"]
    D --> E["Evaluation Results"]
    E --> F["Output"]
```

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:267-304](), [stablehlo/tools/CMakeLists.txt:47-73]()

## Conclusion

The tensor implementation in StableHLO provides a flexible and efficient mechanism for representing and manipulating multi-dimensional arrays of various element types. It serves as the foundation for the reference interpreter, enabling it to accurately execute StableHLO operations according to their semantics.

---

# Page: Operation Evaluation

# Operation Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [docs/status.md](docs/status.md)
- [stablehlo/dialect/StablehloOps.td](stablehlo/dialect/StablehloOps.td)
- [stablehlo/reference/CMakeLists.txt](stablehlo/reference/CMakeLists.txt)
- [stablehlo/reference/Element.cpp](stablehlo/reference/Element.cpp)
- [stablehlo/reference/Element.h](stablehlo/reference/Element.h)
- [stablehlo/reference/Ops.cpp](stablehlo/reference/Ops.cpp)
- [stablehlo/reference/Ops.h](stablehlo/reference/Ops.h)
- [stablehlo/reference/Tensor.cpp](stablehlo/reference/Tensor.cpp)
- [stablehlo/reference/Tensor.h](stablehlo/reference/Tensor.h)
- [stablehlo/reference/Types.cpp](stablehlo/reference/Types.cpp)
- [stablehlo/tests/interpret/check.mlir](stablehlo/tests/interpret/check.mlir)
- [stablehlo/tests/interpret/printing.mlir](stablehlo/tests/interpret/printing.mlir)
- [stablehlo/tools/CMakeLists.txt](stablehlo/tools/CMakeLists.txt)
- [stablehlo/tools/StablehloLspServerMain.cpp](stablehlo/tools/StablehloLspServerMain.cpp)
- [stablehlo/tools/StablehloTranslateMain.cpp](stablehlo/tools/StablehloTranslateMain.cpp)

</details>



This document explains how StableHLO operations are evaluated by the reference interpreter. It focuses on the internal mechanisms used to execute StableHLO operations and produce results according to their semantic definitions. For information about the Reference Interpreter architecture as a whole, see [Reference Interpreter](#4).

## Evaluation Architecture

The StableHLO reference interpreter provides a standard implementation of StableHLO semantics by evaluating operations on concrete values. The operation evaluation system consists of several key components that work together to execute StableHLO operations.

```mermaid
flowchart TB
    subgraph "Entry Points"
        stablehloTranslate["stablehlo-translate\n--interpret"]
        evalAPI["stablehlo::eval() API"]
    end
    
    subgraph "Core Evaluation"
        evalRegion["Region Evaluation\n(eval)"]
        scope["Scope\n(Value Tracking)"]
        opEvaluators["Operation Evaluators\n(xxxOp functions)"]
    end
    
    subgraph "Value Representation"
        tensor["Tensor"]
        element["Element"]
        token["Token"]
        interpreterValue["InterpreterValue"]
    end
    
    stablehloTranslate --> evalRegion
    evalAPI --> evalRegion
    
    evalRegion --> scope
    evalRegion --> opEvaluators
    
    scope --> interpreterValue
    opEvaluators --> tensor
    opEvaluators --> token
    
    interpreterValue --> tensor
    interpreterValue --> token
    tensor --> element
```

Sources: [stablehlo/reference/Ops.cpp:348-370](), [stablehlo/reference/Ops.h:33-221](), [stablehlo/tools/StablehloTranslateMain.cpp:101-149]()

### Key Components

1. **Operation Evaluators**: Functions that implement the semantics of individual StableHLO operations
2. **Region Evaluation**: The `eval` function that iterates through operations in a region and evaluates them
3. **Scope**: Tracks the values of operands and results during evaluation
4. **Tensor**: Represents n-dimensional data with specific element types
5. **Element**: Represents individual scalar values of various types
6. **Token**: Represents opaque values used for imposing execution order

## Evaluation Process

The evaluation process starts with the `eval` function, which takes a region (a block of operations), input values, and evaluates each operation in sequence, maintaining a scope of values.

```mermaid
sequenceDiagram
    participant Caller as "Caller (CLI or API)"
    participant Eval as "eval()"
    participant Scope as "Scope"
    participant OpEvaluator as "Operation Evaluator"
    participant Tensor as "Tensor"
    
    Caller->>Eval: Invoke with region and args
    Eval->>Scope: Create new scope
    Eval->>Scope: Add arguments to scope
    
    loop For each operation in region
        Eval->>Scope: Find operand values
        Eval->>OpEvaluator: Call specific evaluator
        OpEvaluator->>Tensor: Create result tensor(s)
        OpEvaluator-->>Eval: Return result value(s)
        Eval->>Scope: Add results to scope
    end
    
    Eval-->>Caller: Return terminator operands
```

Sources: [stablehlo/reference/Ops.cpp:348-370](), [stablehlo/reference/Scope.h:31-76]()

### Operation Dispatching

The actual evaluation of operations is handled by a large `switch`-like structure in `eval` that dispatches to specific evaluator functions based on the operation type.

Each operation follows a common pattern:
1. Extract operands from the scope
2. Call the specific operation evaluator
3. Add results back to the scope

For example, an operation like `stablehlo.add` would be evaluated as follows:

```
// Inside eval function
if (auto op = dyn_cast<AddOp>(operation)) {
  auto lhs = scope.findTensor(op.getLhs());
  auto rhs = scope.findTensor(op.getRhs());
  auto result = addOp(lhs, rhs, op.getType());
  scope.add(op.getResult(), result);
}
```

Sources: [stablehlo/reference/Ops.cpp:374-379]()

## Operation Evaluators

Operation evaluators are functions that implement the semantics of StableHLO operations. They're defined in `stablehlo/reference/Ops.cpp` and declared in `stablehlo/reference/Ops.h`.

The evaluators fall into several categories:

### Element-wise Operations

Element-wise operations apply the same function to each element of the input tensor(s). Examples include `add`, `subtract`, `multiply`, etc. These operations follow a consistent implementation pattern:

```mermaid
flowchart LR
    subgraph "Element-wise Operation"
        direction TB
        input1["Input Tensor(s)"]
        iterateIndices["Iterate Over Indices"]
        applyFunc["Apply Element-wise Function"]
        setResult["Set Result Element"]
        output["Result Tensor"]
        
        input1 --> iterateIndices
        iterateIndices --> applyFunc
        applyFunc --> setResult
        setResult --> iterateIndices
        setResult --> output
    end
```

Sources: [stablehlo/reference/Element.cpp:47-112](), [stablehlo/reference/Ops.cpp:788-789](), [stablehlo/reference/Ops.cpp:823-861]()

### Shape-Changing Operations

Operations like `reshape`, `transpose`, and `broadcast_in_dim` change the shape of tensors without modifying their elements. These operations calculate new indices and copy elements accordingly.

### Reduction Operations

Reduction operations like `reduce` and `reduce_window` apply a binary function to reduce dimensions of a tensor. The evaluator for a reduction operation typically:
1. Creates an initial accumulator from the init value
2. Iterates over the specified dimensions
3. Applies the reduction function to update the accumulator
4. Returns the final accumulated result

Sources: [stablehlo/reference/Ops.cpp:129-157](), [stablehlo/reference/Ops.cpp:5112-5230]()

### Control Flow Operations

Operations like `if`, `while`, and `case` implement control flow. Their evaluators recursively call the `eval` function on different regions based on runtime conditions.

Sources: [stablehlo/reference/Ops.cpp:3111-3145](), [stablehlo/reference/Ops.cpp:7485-7521]()

## Tensor and Element Representation

The `Tensor` class represents n-dimensional arrays with specific element types, while the `Element` class represents individual scalar values.

```mermaid
classDiagram
    class Tensor {
        +get(Index) Element
        +set(Index, Element) void
        +getShape() Sizes
        +getType() ShapedType
        +getElementType() Type
        +index_begin() IndexSpaceIterator
        +index_end() IndexSpaceIterator
    }
    
    class Element {
        +getType() Type
        +getIntegerValue() APInt
        +getBooleanValue() bool
        +getFloatValue() APFloat
        +getComplexValue() complex~APFloat~
        +toBits() APInt
        +operator+() Element
        +operator-() Element
        +operator*() Element
    }
    
    class Buffer {
        -type_: ShapedType
        -blob_: AsmResourceBlob
        +getData() ArrayRef~char~
        +getMutableData() MutableArrayRef~char~
    }
    
    Tensor --> Buffer : contains
    Tensor --> Element : returns
```

Sources: [stablehlo/reference/Tensor.h:69-133](), [stablehlo/reference/Element.h:33-144](), [stablehlo/reference/Tensor.cpp:114-142]()

### Tensor Operations

The `Tensor` class provides methods to access and modify tensor elements:
- `get(Index)`: Retrieves the element at the specified index
- `set(Index, Element)`: Sets the element at the specified index
- Index-space iterators for traversing all elements

The underlying storage is managed by the `Buffer` class, which allocates and manages the memory for tensor data.

Sources: [stablehlo/reference/Tensor.cpp:114-211](), [stablehlo/reference/Tensor.cpp:211-339]()

### Element Operations

The `Element` class provides methods to represent and manipulate scalar values:
- Type-specific getters for various element types
- Overloaded operators for arithmetic operations
- Bit-level access and manipulation

Elements can be of various types including integers, floating-point numbers, complex numbers, and booleans.

Sources: [stablehlo/reference/Element.cpp:47-112](), [stablehlo/reference/Element.cpp:315-372]()

## Evaluation Entry Points

There are two main entry points for operation evaluation:

1. **Command-line interface**: The `stablehlo-translate --interpret` command evaluates a StableHLO program.

2. **API**: The `stablehlo::eval` function evaluates a StableHLO region programmatically.

```mermaid
flowchart TD
    subgraph "Command-line Interface"
        interpret["stablehlo-translate\n--interpret"]
        mlirModule["MLIR Module"]
        interpreter["StablehloInterpreter"]
    end
    
    subgraph "API"
        evalAPI["stablehlo::eval()"]
        region["mlir::Region"]
        args["Interpreter Values"]
    end
    
    subgraph "Common Evaluation"
        evalFunc["eval(Region, Values)"]
        opEvaluation["Operation Evaluation"]
    end
    
    interpret --> mlirModule
    mlirModule --> interpreter
    interpreter --> evalFunc
    
    evalAPI --> region
    evalAPI --> args
    region --> evalFunc
    args --> evalFunc
    
    evalFunc --> opEvaluation
```

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:358-372](), [stablehlo/reference/Ops.cpp:348-370]()

## Example: Element-wise Operation Evaluation

To illustrate how operations are evaluated, let's look at the `add` operation:

1. The `eval` function encounters a `stablehlo.add` operation
2. It extracts the operands from the scope: `lhs` and `rhs`
3. It calls the `addOp` function with these operands
4. The `addOp` function:
   - Creates a result tensor with the same shape as the operands
   - Iterates over all indices in the tensors
   - For each index, retrieves the elements from the operands
   - Computes the sum of these elements
   - Sets the result element in the result tensor
5. The result is added to the scope

This pattern is consistent across most element-wise operations, with variations for different operation semantics.

Sources: [stablehlo/reference/Ops.cpp:374-379](), [stablehlo/reference/Ops.cpp:823-861]()

## Extending the Interpreter

To add support for a new operation, you would:

1. Define a new operation evaluator function in `Ops.cpp` and declare it in `Ops.h`
2. Implement the operation's semantics in the evaluator function
3. Add a case for the new operation in the `eval` function

For element-wise operations, you can leverage existing utilities in the `Element` class. For shape-changing operations, you can use index calculation utilities. For more complex operations, you may need to implement custom logic.

Sources: [stablehlo/reference/Ops.h:33-221](), [stablehlo/reference/Ops.cpp:75-140]()

## Handling Type Inference and Shape Calculation

Many operations need to infer result types or calculate output shapes. The interpreter uses StableHLO's type inference functions (from `TypeInference.cpp`) to maintain consistency with the rest of the StableHLO ecosystem.

```
SmallVector<Type> inferredTypes;
auto inferStatus = hlo::inferSliceOp({}, operand.getType(), startIndices,
                                     limitIndices, strides, inferredTypes);
if (failed(inferStatus))
  report_fatal_error(
      invalidArgument("Could not infer SliceOp's return type"));
return sliceOp(operand, startIndices, strides,
               cast<ShapedType>(inferredTypes[0]));
```

Sources: [stablehlo/reference/Ops.cpp:159-170](), [stablehlo/reference/Ops.cpp:117-127]()

## Special Cases and Edge Cases

The interpreter handles several special cases:

1. **Dynamic shapes**: Currently limited support (operations must have static result shapes)
2. **Custom operations**: Handled through a fallback mechanism
3. **Non-tensor values**: Tokens and tuples are supported for control dependencies and composite values

The interpreter aims to provide a reference implementation that conforms exactly to the StableHLO specification, even for corner cases and numerically sensitive operations.

Sources: [stablehlo/reference/Ops.cpp:362-368](), [stablehlo/tools/StablehloTranslateMain.cpp:157-193]()

---

# Page: Dialect Conversions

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

# Page: StableHLO to TOSA Conversion

# StableHLO to TOSA Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.bazel](WORKSPACE.bazel)
- [build_tools/llvm_version.txt](build_tools/llvm_version.txt)
- [stablehlo/conversions/tosa/tests/binary.mlir](stablehlo/conversions/tosa/tests/binary.mlir)
- [stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir](stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir)
- [stablehlo/conversions/tosa/tests/legalize_tosa_rescale_to_stablehlo.mlir](stablehlo/conversions/tosa/tests/legalize_tosa_rescale_to_stablehlo.mlir)
- [stablehlo/conversions/tosa/tests/nullary.mlir](stablehlo/conversions/tosa/tests/nullary.mlir)
- [stablehlo/conversions/tosa/tests/unary.mlir](stablehlo/conversions/tosa/tests/unary.mlir)
- [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp](stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp)
- [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll](stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll)
- [stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp](stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp)
- [stablehlo/conversions/tosa/transforms/TosaRescaleLegalizeToStablehlo.cpp](stablehlo/conversions/tosa/transforms/TosaRescaleLegalizeToStablehlo.cpp)

</details>



## Purpose and Scope

This document describes the conversion process from StableHLO operations to TOSA (Tensor Operator Set Architecture) operations in the StableHLO project. The conversion enables StableHLO programs to run on hardware and frameworks that support the TOSA specification. For information about other dialect conversions in StableHLO, see [Dialect Conversions](#5).

## Overview

The StableHLO to TOSA conversion is implemented as a legalization pass that transforms operations from the StableHLO dialect to equivalent operations in the TOSA dialect. The conversion preserves the semantics of the original operations while adapting them to TOSA's operation set and constraints.

```mermaid
graph TD
    subgraph "Input"
        stablehloProgram["StableHLO Program"]
    end

    subgraph "Conversion Process"
        legalizationPass["StablehloLegalizeToTosaPass"]
        patternMatching["Pattern Matching & Rewriting"]
        pdllPatterns["PDLL Patterns"]
        cppPatterns["C++ Patterns"]
    end

    subgraph "Output"
        tosaProgram["TOSA Program"]
    end

    stablehloProgram --> legalizationPass
    legalizationPass --> patternMatching
    pdllPatterns --> patternMatching
    cppPatterns --> patternMatching
    patternMatching --> tosaProgram

    subgraph "Special Cases"
        quantHandling["Quantization Handling"]
        rescaleConversion["Rescale Conversion"]
    end

    legalizationPass -.-> quantHandling
    quantHandling -.-> rescaleConversion
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:56-68](), [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll:1-21]()

## Conversion Architecture

The conversion uses MLIR's pattern-based rewriting infrastructure to transform StableHLO operations to their TOSA equivalents. The transformation is performed by the `StablehloLegalizeToTosaPass` class.

### Pass Infrastructure

The `StablehloLegalizeToTosaPass` operates on MLIR modules containing StableHLO operations and applies patterns to convert them to TOSA operations. The pass initializes a set of rewrite patterns and applies them greedily to transform the operations.

```mermaid
classDiagram
    class StablehloLegalizeToTosaPass {
        -FrozenRewritePatternSet patterns
        +LogicalResult initialize(MLIRContext* ctx)
        +void runOnOperation()
    }

    class OpRewritePattern {
        <<template>>
        +LogicalResult matchAndRewrite(Op, PatternRewriter&)
    }

    class ConvertStablehloCompareOp {
        +LogicalResult matchAndRewrite(stablehlo::CompareOp, PatternRewriter&)
    }

    class ConvertStablehloDotOp {
        +LogicalResult matchAndRewrite(stablehlo::DotOp, PatternRewriter&)
    }

    OpRewritePattern <|-- ConvertStablehloCompareOp
    OpRewritePattern <|-- ConvertStablehloDotOp
    
    StablehloLegalizeToTosaPass -- OpRewritePattern : "registers"
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:56-68](), [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:494-518]()

### Pattern Registration

The pass registers patterns both from PDLL (Pattern Definition Language) files and C++ pattern classes:

```cpp
LogicalResult StablehloLegalizeToTosaPass::initialize(MLIRContext* ctx) {
  RewritePatternSet patternList(ctx);
  populateGeneratedPDLLPatterns(patternList);
  patternList.addWithLabel<ConvertStablehloCompareOp>({"StablehloCompare"}, ctx);
  patternList.addWithLabel<ConvertStablehloConcatenateOp>({"StablehloConcatenate"}, ctx);
  // ... additional patterns ...
  patterns = std::move(patternList);
  return success();
}
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:494-513]()

## Operation Conversion Patterns

The conversion supports a wide range of StableHLO operations, mapping them to equivalent TOSA operations. These mappings are defined both in C++ and PDLL.

### Basic Operation Mappings

The following table shows the mapping of some common StableHLO operations to their TOSA equivalents:

| StableHLO Operation | TOSA Operation |
|---------------------|----------------|
| `stablehlo.abs`     | `tosa.abs`     |
| `stablehlo.add`     | `tosa.add`     |
| `stablehlo.ceil`    | `tosa.ceil`    |
| `stablehlo.convert` | `tosa.cast`    |
| `stablehlo.maximum` | `tosa.maximum` |
| `stablehlo.minimum` | `tosa.minimum` |
| `stablehlo.multiply` | `tosa.mul`    |
| `stablehlo.subtract` | `tosa.sub`    |
| `stablehlo.tanh`    | `tosa.tanh`    |

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll:86-145](), [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.pdll:148-201](), [stablehlo/conversions/tosa/tests/unary.mlir:3-122](), [stablehlo/conversions/tosa/tests/binary.mlir:3-267]()

### Complex Operation Conversions

Some StableHLO operations require more complex conversions, often involving multiple TOSA operations:

```mermaid
flowchart TD
    subgraph "Dot Operation Conversion"
        direction LR
        dot["stablehlo.dot<br>Input: tensor<2x3xf32>, tensor<3x4xf32>"]
        reshape1["tosa.reshape<br>Shape: [1, 2, 3]"]
        reshape2["tosa.reshape<br>Shape: [1, 3, 4]"]
        matmul["tosa.matmul"]
        reshapeResult["tosa.reshape<br>Shape: [2, 4]"]
        
        dot --> reshape1
        dot --> reshape2
        reshape1 --> matmul
        reshape2 --> matmul
        matmul --> reshapeResult
    end
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:110-193](), [stablehlo/conversions/tosa/tests/binary.mlir:92-103]()

## Special Case Handling

Some operations require special handling due to differences in semantics or functionality between StableHLO and TOSA.

### Dot and DotGeneral Operations

These operations are implemented by reshaping the inputs to match TOSA's requirements, performing the matrix multiplication with `tosa.matmul`, and then reshaping the result back to the original shape.

```cpp
template <typename DotOpTy>
LogicalResult rewriteSimpleDotOp(DotOpTy op, PatternRewriter& rewriter) {
  // Reshape lhs and rhs to match TOSA's requirements
  auto lhsReshapeOp = rewriter.create<tosa::ReshapeOp>(
      op->getLoc(), lhsReshapeType, op.getLhs(), lhsReshapeValue);
  auto rhsReshapeOp = rewriter.create<tosa::ReshapeOp>(
      op->getLoc(), rhsReshapeType, op.getRhs(), rhsReshapeValue);
  
  // Perform matrix multiplication
  auto matMulOp = rewriter.create<tosa::MatMulOp>(op->getLoc(), matMulType,
                                                 lhsReshapeOp, rhsReshapeOp);
  
  // Reshape result back to original shape
  rewriter.replaceOpWithNewOp<tosa::ReshapeOp>(op, resultType, matMulOp,
                                              resultReshapeValue);
  return success();
}
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:110-193](), [stablehlo/conversions/tosa/tests/binary.mlir:63-155]()

### Reduce Operations

The `stablehlo.reduce` operation is converted to specific TOSA reduction operations based on the reduction operation type within the StableHLO reduction body:

```cpp
LogicalResult matchAndRewrite(stablehlo::ReduceOp op,
                              PatternRewriter& rewriter) const override {
  // Determine which reduction operation to use based on body contents
  if (isa<stablehlo::AddOp>(innerOp)) {
    reduceOpResult =
        rewriter.create<tosa::ReduceSumOp>(op->getLoc(), innerTy, operand,
                                         rewriter.getI32IntegerAttr(dimension))
        .getResult();
  } else if (isa<stablehlo::MaxOp>(innerOp)) {
    reduceOpResult =
        rewriter.create<tosa::ReduceMaxOp>(op->getLoc(), innerTy, operand,
                                         rewriter.getI32IntegerAttr(dimension))
        .getResult();
  }
  
  // Reshape the result to match StableHLO semantics
  rewriter.replaceOpWithNewOp<tosa::ReshapeOp>(
      op, op.getResultTypes().front(), reduceOpResult, outputShapeValue);
}
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloLegalizeToTosa.cpp:335-394](), [stablehlo/conversions/tosa/tests/binary.mlir:215-239]()

## Quantization Support

The conversion includes special support for quantized operations through two additional passes:

1. `StablehloQuantLegalizeToTosaRescalePass`: Converts quantized StableHLO operations to use TOSA's rescale operations for proper quantization handling.
2. `TosaRescaleLegalizeToStablehloPass`: Converts TOSA rescale operations back to StableHLO operations when needed.

```mermaid
graph TD
    subgraph "Quantized StableHLO"
        qStablehloOp["Quantized StableHLO Operation<br>e.g., stablehlo.add with !quant.uniform types"]
    end

    subgraph "Quantization Conversion"
        rescaleToInt32["Rescale inputs to i32<br>tosa.rescale"]
        unquantizedOp["StableHLO operation on i32<br>e.g., stablehlo.add on i32"]
        rescaleFromInt32["Rescale result from i32<br>tosa.rescale"]
    end

    subgraph "Quantized TOSA"
        qTosaResult["TOSA Operation with Rescale"]
    end

    qStablehloOp --> rescaleToInt32
    rescaleToInt32 --> unquantizedOp
    unquantizedOp --> rescaleFromInt32
    rescaleFromInt32 --> qTosaResult
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp:143-187](), [stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp:280-337](), [stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir:4-22]()

### Quantized Operation Conversion Pattern

The conversion of quantized operations follows this general pattern:

1. Rescale the input from its quantized type to int32 with appropriate scaling
2. Perform the operation in the int32 domain
3. Rescale the result back to the desired quantized output type

```cpp
template <typename StablehloOp>
LogicalResult matchAndRewriteBinaryOp(StablehloOp op, PatternRewriter &rewriter,
                                     BinaryRescaleScalesFn rescaleScalesFn) {
  // Calculate appropriate rescale parameters
  rescaleScalesFn(lhsQType, rhsQType, resultQType, lhsRescaleScale,
                 rhsRescaleScale, resultRescaleScale);

  // Rescale inputs to int32
  Value rescaledLhs = buildRescaleToInt32(rewriter, loc, lhs, lhsRescaleScale,
                                         lhsQType.getZeroPoint());
  Value rescaledRhs = buildRescaleToInt32(rewriter, loc, rhs, rhsRescaleScale,
                                         rhsQType.getZeroPoint());

  // Perform operation in int32 domain
  Value rescaledResult = rewriter
                           .create<StablehloOp>(loc, rescaledResultType,
                                               rescaledLhs, rescaledRhs)
                           .getResult();

  // Rescale result back to quantized output type
  Value newOutput =
      buildRescaleFromInt32(rewriter, loc, resultType, rescaledResult,
                           resultRescaleScale, resultQType.getZeroPoint());

  rewriter.replaceOp(op, {newOutput});
  return success();
}
```

Sources: [stablehlo/conversions/tosa/transforms/StablehloQuantLegalizeToTosaRescale.cpp:280-337](), [stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir:4-186]()

## Operation Support Status

The current implementation supports a wide range of StableHLO operations, but there are some limitations:

1. Not all StableHLO operations are supported - the conversion is focused on the most common operations
2. Some complex operations like `stablehlo.dot_general` only support simple cases
3. Quantized operations have specific limitations based on supported bit widths and quantization types

The test files provide a good reference for which operations are supported and how they are converted:

- Unary operations: [stablehlo/conversions/tosa/tests/unary.mlir]()
- Binary operations: [stablehlo/conversions/tosa/tests/binary.mlir]()
- Nullary operations: [stablehlo/conversions/tosa/tests/nullary.mlir]()
- Quantized operations: [stablehlo/conversions/tosa/tests/legalize_quant_ops_to_tosa_rescale.mlir]()

## Usage

To use the StableHLO to TOSA conversion pass in your compiler pipeline, include the appropriate header and add the pass to your pass manager:

```cpp
#include "stablehlo/conversions/tosa/transforms/Passes.h"

// ...

passManager.addPass(mlir::tosa::createStablehloLegalizeToTosaPass());
```

For quantized operations, you might also need to add the quantization-specific passes:

```cpp
passManager.addPass(mlir::tosa::createStablehloQuantLegalizeToTosaRescalePass());
passManager.addPass(mlir::tosa::createTosaRescaleLegalizeToStablehloPass());
```

You can also use the provided command-line tool to apply the conversion:

```sh
stablehlo-opt --stablehlo-legalize-to-tosa input.mlir
```

For quantized operations:

```sh
stablehlo-opt --stablehlo-quant-legalize-to-tosa-rescale input.mlir
```

---

# Page: CHLO to StableHLO Conversion

# CHLO to StableHLO Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/math/README.md](build_tools/math/README.md)
- [build_tools/math/generate_ChloDecompositionPatternsMath.py](build_tools/math/generate_ChloDecompositionPatternsMath.py)
- [build_tools/math/generate_tests.py](build_tools/math/generate_tests.py)
- [stablehlo/dialect/ChloOps.cpp](stablehlo/dialect/ChloOps.cpp)
- [stablehlo/dialect/ChloOps.td](stablehlo/dialect/ChloOps.td)
- [stablehlo/tests/TestUtils.cpp](stablehlo/tests/TestUtils.cpp)
- [stablehlo/tests/TestUtils.td](stablehlo/tests/TestUtils.td)
- [stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir](stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir)
- [stablehlo/tests/infer_chlo.mlir](stablehlo/tests/infer_chlo.mlir)
- [stablehlo/tests/ops_chlo.mlir](stablehlo/tests/ops_chlo.mlir)
- [stablehlo/tests/ops_chlo_roundtrip.mlir](stablehlo/tests/ops_chlo_roundtrip.mlir)
- [stablehlo/transforms/ChloDecompositionPatterns.td](stablehlo/transforms/ChloDecompositionPatterns.td)
- [stablehlo/transforms/ChloDecompositionPatternsMath.td](stablehlo/transforms/ChloDecompositionPatternsMath.td)
- [stablehlo/transforms/ChloDecompositionUtils.h](stablehlo/transforms/ChloDecompositionUtils.h)
- [stablehlo/transforms/ChloLegalizeToStablehlo.cpp](stablehlo/transforms/ChloLegalizeToStablehlo.cpp)
- [stablehlo/transforms/StablehloComplexMathExpander.cpp](stablehlo/transforms/StablehloComplexMathExpander.cpp)
- [stablehlo/transforms/StablehloComplexMathExpanderPatterns.td](stablehlo/transforms/StablehloComplexMathExpanderPatterns.td)

</details>



## Purpose and Scope

This document describes the conversion process from CHLO (Client HLO) dialect operations to StableHLO dialect operations within the StableHLO infrastructure. CHLO provides a higher-level, more ergonomic interface that includes implicit broadcasting semantics and convenience operations for client libraries. This conversion process transforms these higher-level operations into canonical StableHLO operations, making them suitable for further optimization and compilation.

For information about the CHLO dialect itself, see [CHLO Dialect](#2.4).

## CHLO Dialect Overview

CHLO (Client HLO) is a dialect designed to provide an API surface that closely aligns with the XlaBuilder C++ API, offering operations with more user-friendly semantics than the core StableHLO dialect. The primary difference is CHLO's support for implicit broadcasting and higher-level mathematical operations, which must be explicitly lowered to StableHLO's more rigid operation set.

```mermaid
graph TD
    subgraph "Dialect Hierarchy"
        client["Client Code\n(TensorFlow, JAX, PyTorch)"]
        chlo["CHLO Dialect\n(Client-friendly operations with broadcasting)"]
        stablehlo["StableHLO Dialect\n(Canonical operations)"]
        
        client --> chlo
        chlo --> stablehlo
        client --> stablehlo
    end
```

Sources: [stablehlo/dialect/ChloOps.td:17-27](), [stablehlo/dialect/ChloOps.td:46-55]()

## Conversion Architecture

The CHLO to StableHLO conversion is implemented as a pattern-based transformation using MLIR's dialect conversion infrastructure. It's organized around different categories of patterns based on the nature of the CHLO operations.

```mermaid
graph TD
    subgraph "Conversion Infrastructure"
        chloOps["CHLO Operations"]
        patterns["Conversion Patterns"]
        stablehloOps["StableHLO Operations"]
        
        chloOps --> patterns
        patterns --> stablehloOps
        
        subgraph "Pattern Categories"
            trivialPatterns["Trivial Non-Broadcasting\nBinary Patterns"]
            dynamicPatterns["Dynamic Broadcasting\nBinary Patterns"]
            unaryPatterns["Unary Operation\nPatterns"]
            specialPatterns["Special Operation\nPatterns (Select, Compare, etc.)"]
            decompPatterns["Decomposition Patterns\n(Complex Math)"]
        end
        
        patterns --- trivialPatterns
        patterns --- dynamicPatterns
        patterns --- unaryPatterns
        patterns --- specialPatterns
        patterns --- decompPatterns
    end
```

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:7-9](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:61-174](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:198-449]()

The main pass that orchestrates this conversion is defined in:

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:57-59]()

## Broadcasting Patterns

A key aspect of the CHLO dialect is its support for broadcasting semantics, similar to NumPy-style broadcasting. The conversion to StableHLO must make this broadcasting explicit through appropriate operations. There are two main approaches:

1. **Trivial Non-Broadcasting Conversion**: For cases where broadcasting is statically determined to be unnecessary.
2. **Dynamic Broadcasting Conversion**: For cases requiring runtime broadcasting.

```mermaid
flowchart TD
    subgraph "Broadcasting Conversion Process"
        input["CHLO Broadcasting Op\n(e.g., broadcast_add)"]
        
        decision{"Static Shape\nAnalysis"}
        
        trivial["Convert to\nNon-Broadcasting Op\n(e.g., add)"]
        
        dynamic["Insert Explicit\nBroadcasting Operations"]
        dynamicBcast["DynamicBroadcastInDim"]
        result["StableHLO Non-Broadcasting Op\n(e.g., add)"]
        
        input --> decision
        decision -- "No Broadcasting\nNeeded" --> trivial
        decision -- "Broadcasting\nRequired" --> dynamic
        dynamic --> dynamicBcast
        dynamicBcast --> result
        trivial --> result
    end
```

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:204-234](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:249-331]()

### Trivial Non-Broadcasting Pattern

This pattern applies when:
- Both operands have the same static rank
- Both operands have the same static shape
- No broadcasting dimensions are specified

The conversion simply maps the CHLO operation to its StableHLO equivalent without any broadcasting.

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:204-234]()

### Dynamic Broadcasting Pattern

For cases requiring runtime broadcasting, the conversion:
1. Computes the result shape using shape dialect operations
2. Applies the broadcasting using `DynamicBroadcastInDim` operations
3. Applies the non-broadcasting StableHLO operation to the broadcasted operands

This pattern supports "numpy"-style rank broadcasting with prefix padding.

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:249-331]()

## Operation Conversion Categories

The CHLO to StableHLO conversion handles several categories of operations:

### Binary Operations

Binary operations with broadcasting semantics (like `broadcast_add`, `broadcast_multiply`, etc.) are converted to their non-broadcasting StableHLO equivalents, with explicit broadcasting inserted when needed.

```
Table: Binary Operation Conversion Mapping

| CHLO Operation                      | StableHLO Operation            |
|------------------------------------|---------------------------------|
| broadcast_add                      | add                             |
| broadcast_and                      | and                             |
| broadcast_atan2                    | atan2                           |
| broadcast_complex                  | complex                         |
| broadcast_divide                   | divide                          |
| broadcast_maximum                  | maximum                         |
| broadcast_minimum                  | minimum                         |
| broadcast_multiply                 | multiply                        |
| broadcast_power                    | power                           |
| broadcast_remainder                | remainder                       |
| broadcast_shift_left               | shift_left                      |
| broadcast_shift_right_arithmetic   | shift_right_arithmetic          |
| broadcast_shift_right_logical      | shift_right_logical             |
| broadcast_subtract                 | subtract                        |
| broadcast_xor                      | xor                             |
```

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:143-165]()

### Comparison Operations

The `broadcast_compare` operation is converted to the StableHLO `compare` operation, with proper handling of comparison direction and type attributes.

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:111-129](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:170-172]()

### Select Operation

The `broadcast_select` operation implements a ternary select with broadcasting semantics and requires special handling to ensure all three operands are properly broadcasted before applying the StableHLO `select` operation.

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:365-447]()

### Constant-Like Operations

These operations create constant tensors or constant-like tensors based on other tensors' shapes and require special handling:

- `constant_op` → `stablehlo.constant`
- `constant_like` → `stablehlo.constant` or `stablehlo.dynamic_broadcast_in_dim`

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:333-363](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:454-462]()

## Math Function Decompositions

A significant part of the CHLO to StableHLO conversion involves decomposing complex mathematical functions into simpler StableHLO operations. Many of these decompositions are defined in TableGen pattern files.

### Manual Decompositions

Some decompositions are manually defined in `ChloDecompositionPatterns.td`, such as:

- `atan` decomposed to `atan2(x, 1)`
- `atanh` decomposed to `0.5 * log((1 + x) / (1 - x))`
- `conj` decomposed to `complex(real(x), -imag(x))`
- `is_inf`, `is_pos_inf`, `is_neg_inf` decomposed to comparisons with infinity values

Sources: [stablehlo/transforms/ChloDecompositionPatterns.td:50-113]()

### Generated Math Decompositions

More complex mathematical functions (like `asin`, `acos`, `asinh`, `acosh`, etc.) have their decompositions automatically generated using the `functional_algorithms` Python package, which ensures numerical stability and accuracy. These generated patterns are included in `ChloDecompositionPatternsMath.td`.

```mermaid
flowchart TD
    subgraph "Math Function Decomposition Process"
        fa["functional_algorithms\nPython Package"]
        gen["generate_ChloDecompositionPatternsMath.py"]
        patterns["ChloDecompositionPatternsMath.td"]
        tests["Math Tests"]
        
        fa --> gen
        gen --> patterns
        fa --> |"generate_tests.py"| tests
        
        patterns --> |included by| main["ChloDecompositionPatterns.td"]
        main --> pass["ChloLegalizeToStablehlo Pass"]
    end
```

Sources: [build_tools/math/generate_ChloDecompositionPatternsMath.py:1-196](), [build_tools/math/README.md:1-128](), [stablehlo/transforms/ChloDecompositionPatternsMath.td:1-1098]()

## Implementation Details

### Conversion Pass

The `ChloLegalizeToStablehlo` pass is the main driver of the conversion. It populates the conversion patterns and applies them to the input IR.

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:57-59]()

### Pattern Registration

Patterns are registered by category:
- Broadcasting binary operations
- Non-broadcasting operation decompositions
- Special operation handling (select, constants, etc.)

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:134-172]()

### Helper Functions and Utilities

The conversion uses various helper functions to:
- Create constant values of specific types (max finite value, infinity, etc.)
- Implement specialized math approximations
- Handle tensor type conversions

Sources: [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:175-197](), [stablehlo/transforms/ChloLegalizeToStablehlo.cpp:465-544]()

## Testing

The conversion is tested through several test files:

1. CHLO legalization tests that verify the correct lowering of CHLO operations to StableHLO
2. Automatically generated math function tests that verify numerical accuracy
3. Roundtrip tests that ensure operations can be serialized and deserialized properly

Sources: [stablehlo/tests/chlo/chlo_legalize_to_stablehlo.mlir:1-1500](), [stablehlo/tests/ops_chlo.mlir:1-420](), [stablehlo/tests/ops_chlo_roundtrip.mlir:1-400]()

---

# Page: StableHLO to Linalg Conversion

# StableHLO to Linalg Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



## Purpose and Scope

This document describes the conversion process from StableHLO operations to the Linalg dialect in the StableHLO project. The conversion is a key part of the compilation pipeline, transforming high-level machine learning operations into a more general, lower-level representation that can be targeted by various backends.

The conversion primarily focuses on transforming StableHLO tensor operations into equivalent Linalg operations, providing patterns for different categories of operations including pointwise operations, reductions, matrix multiplications, convolutions, and data movement operations.

For information about the StableHLO dialect itself, see [StableHLO Overview](#1).

## Architecture Overview

The StableHLO to Linalg conversion is implemented as a collection of rewrite patterns that use MLIR's dialect conversion framework. These patterns are organized by operation category and are registered with the conversion framework to be applied during the conversion process.

```mermaid
flowchart TD
    subgraph "StableHLO Dialect"
        stablehloOps["StableHLO Operations"]
    end
    
    subgraph "Conversion Process"
        typeConverter["Type Converter"]
        patternSet["Pattern Set"]
        
        subgraph "Conversion Patterns"
            pointwisePatterns["Pointwise Patterns"]
            reductionPatterns["Reduction Patterns"]
            dotProductPatterns["Dot Product Patterns"]
            convolutionPatterns["Convolution Patterns"]
            dataMovementPatterns["Data Movement Patterns"]
            randomPatterns["Random Patterns"]
        end
        
        utils["Conversion Utilities"]
    end
    
    subgraph "Linalg Dialect"
        linalgGeneric["linalg.generic"]
        linalgMap["linalg.map"]
        linalgSpecific["linalg.specific_ops"]
    end
    
    stablehloOps --> typeConverter
    stablehloOps --> patternSet
    
    typeConverter --> pointwisePatterns
    typeConverter --> reductionPatterns
    typeConverter --> dotProductPatterns
    typeConverter --> convolutionPatterns
    typeConverter --> dataMovementPatterns
    typeConverter --> randomPatterns
    
    utils --> pointwisePatterns
    utils --> reductionPatterns
    utils --> dotProductPatterns
    utils --> convolutionPatterns
    utils --> dataMovementPatterns
    utils --> randomPatterns
    
    pointwisePatterns --> linalgGeneric
    pointwisePatterns --> linalgMap
    reductionPatterns --> linalgGeneric
    dotProductPatterns --> linalgSpecific
    convolutionPatterns --> linalgSpecific
    dataMovementPatterns --> linalgGeneric
    randomPatterns --> linalgGeneric
```

Sources:
- [stablehlo/conversions/linalg/transforms/Rewriters.h:27-33]()
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp:75-79]()

## Conversion Framework

### Rewrite Patterns

The conversion framework uses MLIR's pattern-based rewriting system. Each pattern is responsible for converting a specific StableHLO operation or a family of operations to equivalent Linalg operations.

```mermaid
classDiagram
    class OpConversionPattern~OpTy~ {
        +matchAndRewrite(OpTy, Adaptor, RewriterBase) LogicalResult
    }
    
    class DataMovementOpConverter~Derived, OpTy~ {
        +getIndexingMaps(OpTy, Builder*) SmallVector~AffineMap, 2~
        +matchAndRewrite(OpTy, Adaptor, RewriterBase) LogicalResult
    }
    
    class PointwiseToLinalgConverter~OpTy~ {
        +createLinalgOp(...) FailureOr~Operation*~
        +matchAndRewrite(OpTy, Adaptor, RewriterBase) LogicalResult
    }
    
    class ReduceOpToGenericConverter {
        +matchAndRewrite(ReduceOp, Adaptor, RewriterBase) LogicalResult
    }
    
    class NormalConvolutionOpConversion {
        +matchAndRewrite(ConvolutionOp, Adaptor, RewriterBase) LogicalResult
    }
    
    OpConversionPattern <|-- DataMovementOpConverter
    OpConversionPattern <|-- PointwiseToLinalgConverter
    OpConversionPattern <|-- ReduceOpToGenericConverter
    OpConversionPattern <|-- NormalConvolutionOpConversion
```

Sources:
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp:384-421]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgPointwise.cpp:142-204]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp:129-233]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp:199-293]()

### Utility Functions

The conversion process relies on various utility functions to handle common tasks such as:

1. Creating empty tensors
2. Handling tensor shapes
3. Creating iteration and indexing maps
4. Working with SparseTensor

```mermaid
flowchart LR
    op["StableHLO Op"] --> utils["Conversion Utilities"]
    utils --> emptyTensor["getEmptyTensorFor"]
    utils --> fillZeros["fillTensorWithZeros"]
    utils --> coerceShape["coerceTensorShape"]
    utils --> iterators["getNParallelLoopsAttrs"]
    utils --> indexingMaps["Indexing Maps Creation"]
    
    emptyTensor --> linalgOp["Linalg Op"]
    fillZeros --> linalgOp
    coerceShape --> linalgOp
    iterators --> linalgOp
    indexingMaps --> linalgOp
```

Sources:
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.h:52-116]()
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp:60-190]()

## Operation Conversion Categories

### Pointwise Operations

Pointwise operations (such as `add`, `multiply`, `divide`, etc.) are converted into either `linalg.generic` or `linalg.map` operations, depending on the configuration. These operations apply the same scalar operation to each element of the input tensors.

```mermaid
flowchart LR
    stablehloOp["stablehlo.add"] --> converter["PointwiseToLinalgConverter"]
    converter --> createOp["createLinalgOp"]
    createOp --> linalgGeneric["linalg.generic"]
    createOp --> linalgMap["linalg.map"]
    linalgGeneric --> mapScalarOp["StablehloOpToStdScalarOp::mapOp"]
    linalgMap --> mapScalarOp
    mapScalarOp --> arithOp["arith.addf"]
```

The conversion process involves:
1. Checking operand and result types
2. Creating empty tensors for results
3. Setting up appropriate indexing maps and iteration types
4. Creating the Linalg operation with a region that contains the scalar implementation

Sources:
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgPointwise.cpp:142-204]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgPointwise.cpp:209-251]()
- [stablehlo/conversions/linalg/transforms/MapStablehloToScalarOp.h:37-145]()

Example conversion:
```
// Before conversion
%result = stablehlo.add %lhs, %rhs : tensor<2x2xf32>

// After conversion
%empty = tensor.empty() : tensor<2x2xf32>
%result = linalg.generic {
  indexing_maps = [#map, #map, #map],
  iterator_types = ["parallel", "parallel"]
} ins(%lhs, %rhs : tensor<2x2xf32>, tensor<2x2xf32>) outs(%empty : tensor<2x2xf32>) {
^bb0(%arg0: f32, %arg1: f32, %arg2: f32):
  %0 = arith.addf %arg0, %arg1 : f32
  linalg.yield %0 : f32
} -> tensor<2x2xf32>
```

### Reduction Operations

Reduction operations like `stablehlo.reduce` and `stablehlo.reduce_window` are converted to either `linalg.generic` or `linalg.reduce` operations with appropriate indexing maps that distinguish between parallel and reduction dimensions.

```mermaid
flowchart TD
    stablehloReduceOp["stablehlo.reduce"] --> |isUnsupported?| failure["Failure"]
    stablehloReduceOp --> |valid| getTransposeMap["getTransposeMapForReduction"]
    getTransposeMap --> createMaps["Create Indexing Maps"]
    createMaps --> createGeneric["Create linalg.generic"]
    createGeneric --> inlineRegion["Inline Reduce Body"]
    inlineRegion --> convertSignature["Convert Region Signature"]
    
    stablehloReduceWindowOp["stablehlo.reduce_window"] --> |pooling op?| createPooling["Create linalg.pooling_*"]
    stablehloReduceWindowOp --> |generic case| createGenericReduceWindow["Create linalg.generic for ReduceWindow"]
```

The reduction conversion handles:
1. Identifying parallel and reduction dimensions
2. Setting up appropriate affine maps for the reduction
3. Creating a filled tensor with the initial value
4. Inlining the reduction computation body

Sources:
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp:57-66]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp:73-87]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp:129-233]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp:237-337]()

### Dot Product Operations

Matrix multiplication and dot product operations (`stablehlo.dot`, `stablehlo.dot_general`) are converted to specialized Linalg operations like `linalg.matmul`, `linalg.matvec`, `linalg.dot` when possible, or to general `linalg.generic` operations for more complex cases.

```mermaid
flowchart TD
    dot["stablehlo.dot"] --> tryMatmul["Try as linalg.matmul"]
    dot --> tryMatvec["Try as linalg.matvec"]
    dot --> tryVecmat["Try as linalg.vecmat"]
    dot --> tryDot["Try as linalg.dot"]
    
    dotGeneral["stablehlo.dot_general"] --> isBatchMatmul["Is BatchMatmul?"]
    isBatchMatmul -->|yes| createBatchMatmul["Create linalg.batch_matmul"]
    isBatchMatmul -->|no| isSimpleDot["Is SimpleDot?"]
    
    isSimpleDot -->|yes| trySpecializedOps["Try Specialized Linalg Ops"]
    isSimpleDot -->|no| createGeneric["Create linalg.generic"]
    
    trySpecializedOps --> tryMatmul
    trySpecializedOps --> tryMatvec
    trySpecializedOps --> tryVecmat
    trySpecializedOps --> tryDot
```

The conversion includes:
1. Pattern matching to determine which specialized Linalg operation to use
2. Handling batched matrix multiplication
3. Creating appropriate affine maps for complex cases
4. Setting up reduction dimensions correctly

Sources:
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgDotProduct.cpp:48-75]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgDotProduct.cpp:98-122]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgDotProduct.cpp:196-307]()

### Convolution Operations

Convolution operations (`stablehlo.convolution`) are converted to specialized Linalg operations like `linalg.conv_1d`, `linalg.conv_2d`, `linalg.conv_3d` for canonical cases, or to general `linalg.generic` operations for more complex cases.

```mermaid
flowchart TD
    convOp["stablehlo.convolution"] --> checkCanonical["hasCanonicalDimensionNumbers?"]
    checkCanonical -->|yes| checkFeatureGroup["featureGroupCount == 1?"]
    checkCanonical -->|no| generalConv["ConvolutionOpGeneralConversion"]
    
    checkFeatureGroup -->|yes| checkBatchGroup["batchGroupCount == 1?"]
    checkFeatureGroup -->|no| generalConv
    
    checkBatchGroup -->|yes| determineRank["Determine Rank"]
    checkBatchGroup -->|no| generalConv
    
    determineRank -->|rank=3| conv1d["linalg.conv_1d_nwc_wcf"]
    determineRank -->|rank=4| conv2d["linalg.conv_2d_nhwc_hwcf"]
    determineRank -->|rank=5| conv3d["linalg.conv_3d_ndhwc_dhwcf"]
    determineRank -->|other| failure["Failure"]
    
    generalConv --> handlePadding["Handle Padding/Dilation"]
    generalConv --> setupMaps["Setup Indexing Maps"]
    generalConv --> createGeneric["Create linalg.generic"]
```

The convolution conversion handles:
1. Checking if the convolution has canonical dimension numbers
2. Applying padding and dilation to inputs
3. Handling window reversal
4. Converting to specialized convolution ops for common cases
5. Handling general convolutions with complex transformations

Sources:
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp:133-193]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp:199-293]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgConvolution.cpp:296-682]()

### Data Movement Operations

Data movement operations like `stablehlo.transpose` and `stablehlo.broadcast_in_dim` are converted to either specialized Linalg operations or to general `linalg.generic` operations that implement the same data movement patterns.

```mermaid
flowchart LR
    subgraph "Data Movement Converters"
        direction TB
        broadcastConverter["BroadcastConverter"]
        transposeConverter["TransposeConverter"]
        bitcastConverter["BitcastConvertConverter"]
    end
    
    subgraph "StableHLO Ops"
        direction TB
        broadcast["stablehlo.broadcast"]
        broadcastInDim["stablehlo.broadcast_in_dim"]
        transpose["stablehlo.transpose"]
        bitcast["stablehlo.bitcast_convert"]
    end
    
    subgraph "Linalg Ops"
        direction TB
        linalgBroadcast["linalg.broadcast"]
        linalgTranspose["linalg.transpose"]
        linalgGeneric["linalg.generic"]
    end
    
    broadcast --> broadcastConverter
    broadcastInDim --> broadcastConverter
    transpose --> transposeConverter
    bitcast --> bitcastConverter
    
    broadcastConverter --> linalgBroadcast
    broadcastConverter --> linalgGeneric
    transposeConverter --> linalgTranspose
    transposeConverter --> linalgGeneric
    bitcastConverter --> linalgGeneric
```

The data movement conversion handles:
1. Creating appropriate affine maps for the transformation
2. Setting up parallel iteration types
3. Special handling for expanding and contracting dimensions
4. Simple data copy for direct conversions

Sources:
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp:423-456]()
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp:604-843]()
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp:886-951]()

## Implementation Details

### Affine Maps and Iterators

A key aspect of the conversion is creating the correct affine maps and iterator types for Linalg operations. These determine how dimensions from input tensors map to output tensors and which dimensions are parallel or reduction dimensions.

```mermaid
flowchart LR
    subgraph "Affine Maps"
        direction TB
        identityMap["Identity Map"]
        permutationMap["Permutation Map"]
        projectionMap["Projection Map"]
        broadcastMap["Broadcast Map"]
    end
    
    subgraph "Iterator Types"
        direction TB
        parallel["parallel"]
        reduction["reduction"]
    end
    
    stablehloOp["StableHLO Op"] --> determineAffine["Determine Affine Maps"]
    stablehloOp --> determineIterators["Determine Iterator Types"]
    
    determineAffine --> identityMap
    determineAffine --> permutationMap
    determineAffine --> projectionMap
    determineAffine --> broadcastMap
    
    determineIterators --> parallel
    determineIterators --> reduction
    
    identityMap --> linalgOp["Linalg Op"]
    permutationMap --> linalgOp
    projectionMap --> linalgOp
    broadcastMap --> linalgOp
    parallel --> linalgOp
    reduction --> linalgOp
```

Common utility functions for creating iterator types:
- `getParallelAndReductionIterators`: Creates a mix of parallel and reduction iterators
- `getNParallelLoopsAttrs`: Creates only parallel iterators

Sources:
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp:60-71]()
- [stablehlo/conversions/linalg/transforms/StablehloToLinalgReduce.cpp:73-87]()

### Tensor Handling

The conversion process needs to handle tensors correctly, including creating empty tensors for results, handling dynamic shapes, and ensuring shape compatibility.

```mermaid
flowchart TD
    stablehloOp["StableHLO Op"] --> checkDynamic["Check for Dynamic Shapes"]
    checkDynamic -->|static| createEmpty["tensor.empty with static shape"]
    checkDynamic -->|dynamic| reifyShape["Reify Output Shape"]
    reifyShape --> extractDims["Extract Dynamic Dimensions"]
    extractDims --> createEmptyDynamic["tensor.empty with dynamic dims"]
    
    createEmpty --> needsZeros["Needs Zero Initialization?"]
    createEmptyDynamic --> needsZeros
    
    needsZeros -->|yes| fillZeros["linalg.fill with zeros"]
    needsZeros -->|no| useDirect["Use Empty Tensor Directly"]
    
    fillZeros --> createLinalgOp["Create Linalg Op"]
    useDirect --> createLinalgOp
```

Key utility functions:
- `getEmptyTensor`: Creates an empty tensor with the given type and dynamic sizes
- `getEmptyTensorFor`: Creates an empty tensor for the result of an operation
- `fillTensorWithZeros`: Initializes a tensor with zeros
- `coerceTensorShape`: Ensures a tensor has the same shape as a target type

Sources:
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp:73-86]()
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp:88-113]()
- [stablehlo/conversions/linalg/transforms/LegalizeToLinalgUtils.cpp:115-135]()

### Scalar Operation Mapping

The conversion maps StableHLO operations to scalar operations in the Arith, Math, or Complex dialects to implement the computation inside Linalg regions.

```mermaid
flowchart TD
    stablehloScalarOp["StableHLO Scalar Op"] --> checkType["Check Element Type"]
    
    checkType -->|Float| floatOp["Float Implementation"]
    checkType -->|Integer| intOp["Integer Implementation"]
    checkType -->|Unsigned| uintOp["Unsigned Implementation"]
    checkType -->|Complex| complexOp["Complex Implementation"]
    
    floatOp --> arithFloat["arith.* or math.*"]
    intOp --> arithInt["arith.*"]
    uintOp --> arithUint["arith.*"]
    complexOp --> complexOp["complex.*"]
```

The mapping between StableHLO operations and their scalar implementations is defined in `MapStablehloToScalarOp.h`, with special handling for complex and integer cases.

Sources:
- [stablehlo/conversions/linalg/transforms/MapStablehloToScalarOp.h:42-178]()
- [stablehlo/conversions/linalg/transforms/MapStablehloToScalarOp.h:273-289]()
- [stablehlo/conversions/linalg/transforms/StablehloToArith.cpp:51-89]()

## Pattern Registration

The conversion patterns are registered with the MLIR pattern rewriter through the `populateStablehloToLinalgConversionPatterns` function, which adds all the conversion patterns to a RewritePatternSet.

```mermaid
flowchart LR
    populateMain["populateStablehloToLinalgConversionPatterns"] --> populatePointwise["populatePointwiseStablehloToLinalgConversionPatterns"]
    populateMain --> populateReduction["populateStablehloReductionToLinalgConversionPatterns"]
    populateMain --> populateDotProd["populateStablehloDotProdToLinalgConversionPatterns"]
    populateMain --> populateConvolution["populateStablehloConvolutionToLinalgConversionPatterns"]
    populateMain --> populateRandom["populateStablehloRandomToLinalgConversionPatterns"]
    populateMain --> populateScalar["populateScalarHloToArithConversionPatterns"]
    
    subgraph "Pattern Sets"
        pointwisePatterns["Pointwise Patterns"]
        reductionPatterns["Reduction Patterns"]
        dotPatterns["Dot Product Patterns"]
        convPatterns["Convolution Patterns"]
        randomPatterns["Random Patterns"]
        scalarPatterns["Scalar Patterns"]
    end
    
    populatePointwise --> pointwisePatterns
    populateReduction --> reductionPatterns
    populateDotProd --> dotPatterns
    populateConvolution --> convPatterns
    populateRandom --> randomPatterns
    populateScalar --> scalarPatterns
```

Sources:
- [stablehlo/conversions/linalg/transforms/Rewriters.h:28-33]()
- [stablehlo/conversions/linalg/transforms/StablehloLegalizeToLinalg.cpp:4456-4485]()

## Conclusion

The StableHLO to Linalg conversion provides a comprehensive set of patterns for lowering StableHLO operations to the Linalg dialect. The conversion handles a wide range of operations, from simple pointwise operations to complex convolutions and matrix multiplications. The conversion framework uses MLIR's pattern-based rewriting system and provides utility functions for common tasks like tensor handling and affine map creation.

This conversion is a critical step in the StableHLO compilation pipeline, enabling StableHLO programs to be compiled for various target backends through the Linalg dialect.

---

# Page: Optimization and Transformation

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

# Page: Pass Infrastructure

# Pass Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build_tools/github_actions/ci_build_docs.sh](build_tools/github_actions/ci_build_docs.sh)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/generated/stablehlo_passes.md](docs/generated/stablehlo_passes.md)
- [stablehlo/tools/StablehloOptMain.cpp](stablehlo/tools/StablehloOptMain.cpp)
- [stablehlo/transforms/CMakeLists.txt](stablehlo/transforms/CMakeLists.txt)
- [stablehlo/transforms/Passes.h](stablehlo/transforms/Passes.h)
- [stablehlo/transforms/Passes.td](stablehlo/transforms/Passes.td)

</details>



The StableHLO Pass Infrastructure provides the framework and mechanisms for defining, registering, and executing transformation passes on StableHLO programs. This page explains how passes are defined, organized, and used within the StableHLO ecosystem. For information about specific optimization passes, see [Optimization and Transformation](#6) and [Shape Refinement](#6.2).

## Overview

StableHLO leverages MLIR's pass infrastructure to implement transformations on StableHLO programs. Passes are organized into categories, registered with the MLIR pass manager, and can be combined into pass pipelines for common transformation sequences.

```mermaid
flowchart TD
    subgraph "Pass Definition"
        tablegen["TableGen Definitions<br>(Passes.td)"]
        passDecl["Pass Declarations<br>(Passes.h)"]
        passImpl["Pass Implementations<br>(.cpp files)"]
    end

    subgraph "Pass Registration"
        regFunc["Pass Registration<br>Functions"]
        passReg["MLIR Pass Registry"]
    end

    subgraph "Pass Execution"
        passManager["Pass Manager"]
        passExec["Pass Execution"]
        irTransform["IR Transformation"]
    end

    subgraph "Utilities"
        patterns["Rewrite Patterns"]
        patternPopulation["Pattern Population<br>Functions"]
        utilities["Pass Utilities"]
    end

    tablegen --> passDecl
    passDecl --> passImpl
    passImpl --> regFunc
    regFunc --> passReg
    passReg --> passManager
    passManager --> passExec
    passExec --> irTransform
    
    patterns --> patternPopulation
    patternPopulation --> passImpl
    utilities --> passImpl
```

Sources: [stablehlo/transforms/Passes.td:1-566](), [stablehlo/transforms/Passes.h:1-194](), [stablehlo/transforms/CMakeLists.txt:1-96]()

## Pass Definition and Registration

StableHLO passes are defined using MLIR's TableGen-based pass declaration system and are implemented in C++.

### Pass Definition

Passes are defined in `Passes.td` using TableGen, which generates C++ code for pass registration and documentation. Each pass definition includes:

- Name and operation type (e.g., `func::FuncOp`, `ModuleOp`)
- Summary and detailed description
- Dependent dialects
- Optional pass options

Example from the TableGen definition:

```
def StablehloRefineShapesPass : Pass<"stablehlo-refine-shapes", "ModuleOp"> {
  let summary = "Refines shapes across a StableHLO program.";
  let description = [{
    Walks through a StableHLO program refining shapes within ops.
    ...
  }];
}
```

Sources: [stablehlo/transforms/Passes.td:367-412]()

### Pass Registration

Passes are registered with MLIR's pass registry to make them available for use. StableHLO provides several registration functions:

1. `registerPasses()` - Registers core StableHLO passes
2. `registerOptimizationPasses()` - Registers optimization-specific passes
3. `registerStablehloLinalgTransformsPasses()` - Registers Linalg conversion passes
4. `registerInterpreterTransformsPasses()` - Registers interpreter-related passes
5. `registerStablehloTOSATransformsPasses()` - Registers TOSA conversion passes

These functions are called during the initialization of StableHLO tools like `stablehlo-opt`.

```mermaid
flowchart LR
    subgraph "Registration Functions"
        registerPasses["registerPasses()"]
        registerOptPasses["registerOptimizationPasses()"]
        registerLinalgPasses["registerStablehloLinalgTransformsPasses()"]
        registerInterpPasses["registerInterpreterTransformsPasses()"]
        registerTosaPasses["registerStablehloTOSATransformsPasses()"]
    end

    subgraph "Pass Registry"
        passRegistry["MLIR Pass Registry"]
    end

    registerPasses --> passRegistry
    registerOptPasses --> passRegistry
    registerLinalgPasses --> passRegistry
    registerInterpPasses --> passRegistry
    registerTosaPasses --> passRegistry
```

Sources: [stablehlo/tools/StablehloOptMain.cpp:31-50]()

## Pattern Population and Utilities

StableHLO provides pattern population functions that fill rewrite pattern sets used by transformation passes:

```cpp
// Populates --stablehlo-canonicalize-dynamism patterns.
void populateStablehloCanonicalizeDynamismPatterns(MLIRContext *context,
                                                  RewritePatternSet *patterns);

// Populates --stablehlo-refine-shapes patterns.
void populateStablehloRefineShapesPatterns(MLIRContext *context,
                                          RewritePatternSet *patterns);

// Populates StableHLO ops to VHLO ops rewriting patterns.
void populateStablehloToVhloPatterns(MLIRContext *context,
                                    RewritePatternSet *patterns,
                                    TypeConverter *converter);
```

These functions are used within pass implementations to create the patterns that perform the actual transformations.

Sources: [stablehlo/transforms/Passes.h:52-186]()

## Pass Categories

StableHLO organizes its passes into different categories based on their functionality.

```mermaid
flowchart TD
    subgraph "StableHLO Passes"
        direction LR
        core["Core StableHLO Passes<br>• stablehlo-refine-shapes<br>• stablehlo-canonicalize-dynamism<br>• stablehlo-legalize-to-vhlo<br>• vhlo-legalize-to-stablehlo"]
        optimization["Optimization Passes<br>• stablehlo-aggressive-simplification<br>• stablehlo-target-independent-optimization"]
        conversion["Dialect Conversion Passes<br>• chlo-legalize-to-stablehlo<br>• shape-legalize-to-stablehlo"]
        quantization["Quantization Passes<br>• stablehlo-legalize-quant-to-math<br>• stablehlo-legalize-qdq-to-quantized-op"]
        compatibility["Compatibility Passes<br>• stablehlo-compatibility-expander<br>• stablehlo-legalize-deprecated-ops"]
    end
    
    stablehloOpt["stablehlo-opt Tool"] --> core & optimization & conversion & quantization & compatibility
```

Sources: [docs/generated/stablehlo_passes.md:1-504](), [stablehlo/transforms/CMakeLists.txt:43-96]()

### Core Transformation Passes

These passes perform fundamental StableHLO program transformations:

- `stablehlo-refine-shapes`: Refines shapes across a StableHLO program
- `stablehlo-canonicalize-dynamism`: Converts dynamic ops to static ones when possible
- `stablehlo-legalize-to-vhlo`: Converts StableHLO to VHLO for serialization
- `vhlo-legalize-to-stablehlo`: Converts VHLO back to StableHLO

### Optimization Passes

These passes optimize StableHLO programs:

- `stablehlo-aggressive-simplification`: Performs aggressive simplifications
- `stablehlo-target-independent-optimization`: Performs target-independent optimizations

### Dialect Conversion Passes

These passes convert between StableHLO and other dialects:

- `chlo-legalize-to-stablehlo`: Converts CHLO ops to StableHLO
- `shape-legalize-to-stablehlo`: Converts shape dialect ops to StableHLO
- Passes for converting to/from Linalg, TOSA, etc.

### Quantization Passes

These passes handle quantization-related transformations:

- `stablehlo-legalize-quant-to-math`: Converts quantized ops to math operations
- `stablehlo-legalize-qdq-to-quantized-op`: Fuses dequantize-op-quantize patterns
- `stablehlo-legalize-quantized-op-to-qdq`: Decomposes quantized ops

### Compatibility Passes

These passes help with version compatibility:

- `stablehlo-compatibility-expander`: Expands newer ops to be compatible with older versions
- `stablehlo-legalize-deprecated-ops`: Converts deprecated ops to supported alternatives
- `vhlo-to-version`: Converts between VHLO versions

Sources: [docs/generated/stablehlo_passes.md:1-504]()

## Pass Pipelines

StableHLO provides pre-defined pass pipelines that combine multiple passes for common transformation sequences.

### Deserialize Pipeline

The `stablehlo-deserialize` pipeline converts portable VHLO artifacts to StableHLO programs:

```cpp
void createStablehloDeserializePipeline(OpPassManager &pm);
```

This pipeline combines VHLO version conversion and legalization to StableHLO.

### Remove Dynamism Pipeline

The `stablehlo-remove-dynamism` pipeline specializes dynamically-shaped programs to static shapes:

```cpp
void createStablehloRemoveDynamismPipeline(OpPassManager &pm, TypeRange refinedTypes);
```

This pipeline:
1. Refines function argument types with `stablehlo-refine-arguments`
2. Propagates shape information with `stablehlo-refine-shapes`
3. Converts dynamic ops to static ones with `stablehlo-canonicalize-dynamism`

### Lower Quantization Pipeline

The `stablehlo-lower-quant` pipeline decomposes quantized operations:

```cpp
void createStablehloLowerQuantPipeline(OpPassManager &pm);
```

Sources: [stablehlo/transforms/Passes.h:152-186]()

## Using the Pass Infrastructure

### Command-line Usage

StableHLO passes can be used via the `stablehlo-opt` tool:

```bash
stablehlo-opt input.mlir --stablehlo-refine-shapes --stablehlo-canonicalize-dynamism
```

Pipeline passes can be invoked with:

```bash
stablehlo-opt input.mlir --stablehlo-deserialize
```

Pass options can be specified with:

```bash
stablehlo-opt input.mlir --stablehlo-compatibility-expander="target=1.0.0"
```

### Programmatic Usage

Passes can be added to a pass manager programmatically:

```cpp
mlir::PassManager pm(ctx);
pm.addPass(mlir::stablehlo::createStablehloRefineShapesPass());
pm.addNestedPass<mlir::func::FuncOp>(
    mlir::stablehlo::createStablehloCanonicalizeDynamismPass());
```

Pass pipelines can be added with:

```cpp
mlir::PassManager pm(ctx);
mlir::stablehlo::createStablehloRemoveDynamismPipeline(pm, refinedTypes);
```

Sources: [stablehlo/transforms/Passes.h:110-125](), [stablehlo/tools/StablehloOptMain.cpp:31-50]()

## Generated Pass Documentation

Documentation for all StableHLO passes is automatically generated from the TableGen definitions and made available in the StableHLO documentation:

- `stablehlo_passes.md`: Core StableHLO passes
- `stablehlo_optimization_passes.md`: Optimization passes
- `interpreter_passes.md`: Interpreter passes
- `stablehlo_linalg_passes.md`: Linalg conversion passes
- `stablehlo_tosa_passes.md`: TOSA conversion passes

This documentation includes the pass name, summary, detailed description, and available options.

Sources: [build_tools/github_actions/ci_build_docs.sh:42-62](), [docs/_toc.yaml:61-71]()

---

# Page: Shape Refinement

# Shape Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stablehlo/transforms/StablehloCanonicalizeDynamism.cpp](stablehlo/transforms/StablehloCanonicalizeDynamism.cpp)
- [stablehlo/transforms/StablehloRefineShapes.cpp](stablehlo/transforms/StablehloRefineShapes.cpp)

</details>



## Purpose and Scope

Shape refinement in StableHLO refers to a compile-time optimization process that specializes dynamically-shaped programs by propagating shape information throughout the IR. The purpose is to transform tensor types with dynamic dimensions (represented as `-1` in the shape) into more specific or even fully static shapes when possible. This enables further optimizations and eliminates the runtime overhead of shape calculations.

For information about general optimization infrastructure, see [Pass Infrastructure](#6.1). For aggressive simplification of StableHLO code, see [Aggressive Simplification](#6.3).

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:14-67]()

## Architecture Overview

Shape refinement in StableHLO is implemented as a pass that traverses the IR and applies various patterns to refine the shapes of tensor types. The main components of the shape refinement system are shown in the following diagram:

```mermaid
flowchart TD
    subgraph "StablehloRefineShapesPass"
        refineEntry["refineEntryFunction()"]
        refineFunc["refineFunction()"]
        applyPatterns["applyShapeRefinementPatterns()"]
        patterns["RewritePatternSet"]
    end

    subgraph "State Management"
        key["RefinementKey"]
        state["RefineShapeState"]
    end

    subgraph "Core Refinement Operations"
        refineValues["refineValues()"]
        refineReturnTypes["refineReturnTypes()"]
        refineShape["refineReturnShape()"]
    end

    subgraph "Refinement Patterns"
        style refineBroadcast fill:#f9f9f9,stroke:#333
        style refineDot fill:#f9f9f9,stroke:#333
        style refineConv fill:#f9f9f9,stroke:#333
        style refineIota fill:#f9f9f9,stroke:#333
        style refineReshape fill:#f9f9f9,stroke:#333
        
        refineBroadcast["RefineDynamicBroadcastInDimOpPattern"]
        refineDot["RefineDotOpPattern"]
        refineConv["RefineConvolutionOpPattern"]
        refineIota["RefineDynamicIotaOpPattern"]
        refineReshape["RefineDynamicReshapeOpPattern"]
        refineOthers["Other refinement patterns..."]
    end

    refineEntry --> refineFunc
    refineFunc --> state
    refineFunc --> key
    refineFunc --> applyPatterns
    applyPatterns --> patterns
    patterns --> refineBroadcast & refineDot & refineConv & refineIota & refineReshape & refineOthers
    refineBroadcast & refineDot & refineConv & refineIota & refineReshape & refineOthers --> refineReturnTypes
    refineReturnTypes --> refineValues
    refineShape --> refineReturnTypes
```

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:1118-1130](), [stablehlo/transforms/StablehloRefineShapes.cpp:1183-1206]()

## How Shape Refinement Works

Shape refinement operates by propagating shape information through the IR, specializing dynamic dimensions when possible. This is done through the following high-level steps:

1. Identify the entry function in the module
2. Create state tracking for the refinement process
3. Apply rewrite patterns to operations in the function
4. Propagate refined shapes through the function
5. Update function signatures when return values are refined

The core mechanism behind shape refinement relies on StableHLO's type inference infrastructure, which is used to determine the most specific types for operations based on their operands and attributes.

```mermaid
sequenceDiagram
    participant Pass as "StablehloRefineShapesPass"
    participant State as "RefineShapeState"
    participant Function as "Function"
    participant TypeInf as "Type Inference"
    participant Patterns as "Refinement Patterns"

    Pass->>Function: Identify entry function
    Pass->>State: Create state tracking
    Pass->>Function: refineEntryFunction()
    Function->>State: Validate function refinement
    Function->>Function: Process arguments (replace constants)
    Function->>Patterns: Apply shape refinement patterns
    loop For each operation
        Patterns->>TypeInf: Infer most specific type
        TypeInf-->>Patterns: Return refined type
        Patterns->>Function: Update operation with refined type
    end
    Function->>Function: Update function signature
    Function-->>Pass: Return refined function
```

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:1017-1053](), [stablehlo/transforms/StablehloRefineShapes.cpp:1134-1143]()

## Key Components

### RefinementKey

`RefinementKey` is a class that encapsulates the context needed for refining a function:

- The function being refined (`func::FuncOp`)
- Count of leading token operands
- Global constants (static shape sizes)
- Functional argument types (non-global-constant arguments)

This key is used to track and validate refinement contexts to prevent inconsistent refinements and recursive refinement.

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:257-370]()

### RefineShapeState

`RefineShapeState` manages the per-module state for shape refinement:

- Tracks functions being refined to prevent recursive refinement
- Maps refined functions to their refinement contexts
- Provides validation to ensure consistent refinement
- Allows for additional custom refinement patterns

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:372-467]()

### Core Refinement Functions

The shape refinement system is built around several key functions:

| Function | Purpose |
|----------|---------|
| `refineValues()` | Refines the types of values passed as arguments |
| `refineReturnTypes()` | Refines the return types of operations |
| `refineEntryFunction()` | Entry point for refining the main function |
| `refineFunction()` | Handles the refinement of a specific function |
| `applyShapeRefinementPatterns()` | Applies all refinement patterns to a function |

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:66-152](), [stablehlo/transforms/StablehloRefineShapes.cpp:1017-1053](), [stablehlo/transforms/StablehloRefineShapes.cpp:1057-1116](), [stablehlo/transforms/StablehloRefineShapes.cpp:1134-1143]()

### Refinement Patterns

The system includes a comprehensive set of patterns that implement shape refinement for various StableHLO operations:

```mermaid
classDiagram
    class OpRewritePattern {
        +matchAndRewrite()
    }
    
    class RefineInferTypeOpInterfacePattern {
        +matchAndRewrite()
    }
    
    class RefineAllGatherOpPattern {
        +matchAndRewrite()
    }
    
    class RefineBitcastConvertOpPattern {
        +matchAndRewrite()
    }
    
    class RefineCallOpPattern {
        -RefineShapeState& state
        +matchAndRewrite()
    }
    
    class RefineConvertOpPattern {
        +matchAndRewrite()
    }
    
    class RefineConvolutionOpPattern {
        +matchAndRewrite()
    }
    
    class RefineDynamicBroadcastInDimOpPattern {
        +matchAndRewrite()
    }
    
    class RefineDynamicReshapeOpPattern {
        +matchAndRewrite()
    }
    
    class UpdateFunctionTypePattern {
        +matchAndRewrite()
    }
    
    OpRewritePattern <|-- RefineAllGatherOpPattern
    OpRewritePattern <|-- RefineBitcastConvertOpPattern
    OpRewritePattern <|-- RefineCallOpPattern
    OpRewritePattern <|-- RefineConvertOpPattern
    OpRewritePattern <|-- RefineConvolutionOpPattern
    OpRewritePattern <|-- RefineDynamicBroadcastInDimOpPattern
    OpRewritePattern <|-- RefineDynamicReshapeOpPattern
    OpRewritePattern <|-- UpdateFunctionTypePattern
```

Each pattern implements the `matchAndRewrite()` method to refine the shape information for a specific operation type. These patterns leverage the StableHLO type inference infrastructure to determine the most specific types.

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:500-522](), [stablehlo/transforms/StablehloRefineShapes.cpp:524-547](), [stablehlo/transforms/StablehloRefineShapes.cpp:550-596](), [stablehlo/transforms/StablehloRefineShapes.cpp:598-607](), [stablehlo/transforms/StablehloRefineShapes.cpp:610-633](), [stablehlo/transforms/StablehloRefineShapes.cpp:689-694](), [stablehlo/transforms/StablehloRefineShapes.cpp:766-771](), [stablehlo/transforms/StablehloRefineShapes.cpp:939-991]()

## Shape Refinement in Action

The shape refinement process operates by transforming tensor types with dynamic dimensions into more specific types. Here's an example of how this transformation might work:

### Before Refinement

```
// Dynamic shape: unknown batch size
%0 = stablehlo.parameter(0) : tensor<?x28x28xf32>
// Dynamic broadcast with shape operand
%1 = stablehlo.dynamic_broadcast_in_dim(%0, %shape_tensor) {...}
// Dynamic reshape with shape operand
%2 = stablehlo.dynamic_reshape(%1, %output_shape) : (tensor<?x?x?xf32>, tensor<3xi32>) -> tensor<?x?x?xf32>
```

### After Refinement

```
// Refined to specific batch size from context
%0 = stablehlo.parameter(0) : tensor<32x28x28xf32>
// Refined to static broadcast when shape is known
%1 = stablehlo.broadcast_in_dim(%0) {...} : tensor<32x28x28xf32> -> tensor<32x56x56xf32>
// Refined to static reshape when shape is known
%2 = stablehlo.reshape(%1) : (tensor<32x56x56xf32>) -> tensor<32x3136xf32>
```

The key mechanisms facilitating this transformation include:

1. **Type Inference**: Using StableHLO's type inference infrastructure to determine the most specific types
2. **Constant Propagation**: Folding constant shape tensors to enable static shape information
3. **Function Refinement**: Updating function signatures to reflect refined types

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:74-98](), [stablehlo/transforms/StablehloRefineShapes.cpp:154-165]()

## Integration with Canonicalization

Shape refinement works in conjunction with canonicalization of dynamism, which is a separate pass that converts dynamic operations to their static equivalents when shape information is statically known.

The `StablehloCanonicalizeDynamismPass` includes patterns such as:
- `CanonicalizeDynamicBroadcastInDimOpPattern`: Converts `DynamicBroadcastInDimOp` to `BroadcastInDimOp`
- `CanonicalizeDynamicReshapeOpPattern`: Converts `DynamicReshapeOp` to `ReshapeOp`
- `CanonicalizeDynamicIotaOpPattern`: Converts `DynamicIotaOp` to `IotaOp`

While shape refinement focuses on propagating and specializing shape information, canonicalization takes advantage of this refined information to simplify the IR by replacing dynamic operations with their static counterparts.

Sources: [stablehlo/transforms/StablehloCanonicalizeDynamism.cpp:106-122](), [stablehlo/transforms/StablehloCanonicalizeDynamism.cpp:170-186](), [stablehlo/transforms/StablehloCanonicalizeDynamism.cpp:208-222]()

## Limitations and Future Work

The current implementation of shape refinement has some limitations:

1. It supports only one function per module (or a `main` function with multiple auxiliary functions)
2. Each function must have exactly one block
3. Some complex shape refinements, such as those involving encodings, are left for future work
4. Refinement context validation enforces consistency but may be too strict in some cases

Future work in this area could include:
- Support for multiple functions with cross-function refinement
- More sophisticated handling of control flow (if/while) with shape refinement
- Enhanced support for custom dialects beyond StableHLO and CHLO

Sources: [stablehlo/transforms/StablehloRefineShapes.cpp:1145-1179](), [stablehlo/transforms/StablehloRefineShapes.cpp:233-235]()

---

# Page: Aggressive Simplification

# Aggressive Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generated/stablehlo_optimization_passes.md](docs/generated/stablehlo_optimization_passes.md)
- [stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir](stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir)
- [stablehlo/transforms/optimization/Passes.h](stablehlo/transforms/optimization/Passes.h)
- [stablehlo/transforms/optimization/Passes.td](stablehlo/transforms/optimization/Passes.td)
- [stablehlo/transforms/optimization/StablehloAggressiveFolder.cpp](stablehlo/transforms/optimization/StablehloAggressiveFolder.cpp)
- [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp](stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp)
- [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td](stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td)
- [stablehlo/transforms/optimization/StablehloTargetIndependentOptimization.cpp](stablehlo/transforms/optimization/StablehloTargetIndependentOptimization.cpp)

</details>



## Purpose and Scope

The Aggressive Simplification pass in StableHLO performs graph simplifications and canonicalization of StableHLO operations. It applies pattern-matching techniques to identify and transform code into more efficient forms, including constant folding, redundancy elimination, algebraic simplifications, and operation canonicalization. 

While this pass can be used standalone, for most use cases, it's recommended to use the [Target Independent Optimization](#6) pass which combines this simplification pass with [Aggressive Folder](#6) for more comprehensive optimization.

## Overview

```mermaid
graph TD
    subgraph "StableHLO Optimization Framework"
        aggSimp["AggressiveSimplificationPass<br>(Pattern-based canonicalization)"]
        aggFolder["AggressiveFolderPass<br>(Constant folding)"]
        targetIndep["TargetIndependentOptimizationPass<br>(Combined approach)"]
    end

    targetIndep --> aggSimp
    targetIndep --> aggFolder
    
    subgraph "StablehloAggressiveSimplificationPass"
        patterns["Pattern Definitions"]
        driver["Greedy Pattern Rewrite Driver"]
        options["Pass Options"]
    end
    
    aggSimp --> patterns
    aggSimp --> driver
    aggSimp --> options
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:51-87](), [stablehlo/transforms/optimization/Passes.td:72-170](), [stablehlo/transforms/optimization/StablehloTargetIndependentOptimization.cpp:35-68]()

The pass is implemented using MLIR's pattern-based rewriting infrastructure. It defines a set of transformation patterns that the rewriting engine applies to the input StableHLO operations, resulting in simplified and canonicalized operations.

## Pattern Implementation

StableHLO Aggressive Simplification uses two complementary approaches for implementing transformation patterns:

### 1. Table-Driven Patterns

These patterns are defined declaratively using TableGen in `StablehloAggressiveSimplificationPatterns.td`:

```mermaid
graph TD
    subgraph "Table-Driven Pattern Architecture"
        rootClass["Pat<SourcePattern, ResultPattern, Constraints>"]
        derivedPatterns["Concrete Patterns<br>(AddOp_RemoveNoop, AndOp_FoldToZero, etc.)"]
        constraints["Pattern Constraints<br>(DimSizeEquals, OperandsEqual, etc.)"]
        attributes["Attribute Constraints<br>(AnySplat, AnyZero, etc.)"]
    end
    
    rootClass --> derivedPatterns
    derivedPatterns --> constraints
    derivedPatterns --> attributes
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:18-57](), [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:130-170]()

### 2. C++ Patterns

More complex patterns that require custom C++ logic are implemented as classes in `StablehloAggressiveSimplification.cpp`:

```mermaid
graph TD
    subgraph "C++ Pattern Architecture"
        baseClass["SimplifyOpRewritePattern<OpType>"]
        derivedPatterns["Concrete Pattern Classes<br>(CompareOpCanon, ConcatenateOpNoop, etc.)"]
        matchRewrite["matchAndRewrite() Method<br>(Pattern Implementation)"]
    end
    
    baseClass --> derivedPatterns
    derivedPatterns --> matchRewrite
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:70-87](), [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:141-217]()

## Pattern Categories and Examples

StableHLO's Aggressive Simplification implements a wide variety of patterns across different operation categories. Here are the main ones:

### Binary Operation Simplifications

| Pattern | Description | Example |
|---------|-------------|---------|
| Canonicalize constants to RHS | Move constants to the right-hand side in commutative operations | `add(5, x)` → `add(x, 5)` |
| Remove identity operations | Eliminate operations with identity values | `add(x, 0)` → `x` |
| Apply absorption properties | Simplify operations with absorbing values | `and(x, 0)` → `0` |

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:130-144](), [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:147-162]()

### Broadcast and Reshape Operations

```mermaid
graph LR
    subgraph "Broadcast and Reshape Canonicalization"
        original1["broadcast_in_dim(X, [0,1,...])"] --> simplified1["X"]
        original2["broadcast_in_dim(broadcast_in_dim(X, dimsA), dimsB)"] --> simplified2["broadcast_in_dim(X, merged_dims)"]
        original3["reshape(reshape(X, _), shape)"] --> simplified3["reshape(X, shape)"]
    end
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:168-195](), [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:465-473]()

### Dynamic Operations

One of the most important features is converting dynamic operations to their static equivalents when possible:

| Dynamic Operation | Static Equivalent | Conditions |
|-------------------|-------------------|------------|
| `dynamic_broadcast_in_dim` | `broadcast_in_dim` | When shape is statically known or computable |
| `dynamic_gather` | `gather` | When slice sizes are constant |
| `dynamic_pad` | `pad` | When padding values are constant |
| `dynamic_reshape` | `reshape` | When output shape is static |
| `dynamic_slice` | `slice` | When indices are constant |

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:336-366](), [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:267-279](), [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:506-552]()

### Compare Operations

```mermaid
graph TD
    subgraph "CompareOp Canonicalization"
        compareEqual["compare(X, X, EQ)"] --> constTrue["constant(true)"]
        compareNotEqual["compare(X, X, NE)"] --> constFalse["constant(false)"]
        compareConstLHS["compare(constant, X, op)"] --> compareConstRHS["compare(X, constant, inverted_op)"]
    end
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:123-199]()

### Complex Number Operations

| Pattern | Transformation |
|---------|---------------|
| Cancel real/imag with complex | `complex(real(X), imag(X))` → `X` |
| Extract from complex | `real(complex(R, I))` → `R` |
| Extract from complex | `imag(complex(R, I))` → `I` |

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplificationPatterns.td:337-354]()

### Concatenate Operations

| Pattern | Example |
|---------|---------|
| Single operand concatenate | `concatenate(X)` → `X` |
| Remove empty tensors | `concatenate(X, empty_tensor, Y)` → `concatenate(X, Y)` |
| Flatten nested concatenates | `concatenate(concatenate(X, Y), Z)` → `concatenate(X, Y, Z)` |

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:206-282]()

## Options and Configuration

The StableHLO Aggressive Simplification pass supports the following configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `fold-op-element-limit` | Maximum number of elements for operations to be folded | 65536 |

Sources: [stablehlo/transforms/optimization/Passes.td:18-26](), [stablehlo/transforms/optimization/Passes.td:166-169]()

## Usage

The pass can be used via the MLIR pass infrastructure:

```bash
# Standalone usage
stablehlo-opt --stablehlo-aggressive-simplification file.mlir

# Recommended: Use combined with aggressive folder
stablehlo-opt --stablehlo-target-independent-optimization file.mlir
```

### Programmatic Usage

```cpp
// Create and populate patterns
RewritePatternSet patterns(context);
populateStablehloCanonicalizationPatterns(context, &patterns, options);

// Apply patterns
if (failed(applyPatternsAndFoldGreedily(getOperation(), std::move(patterns)))) {
    signalPassFailure();
}
```

Sources: [stablehlo/transforms/optimization/Passes.h:42-50](), [stablehlo/transforms/optimization/StablehloTargetIndependentOptimization.cpp:49-62]()

## Example Transformations

Here are some concrete examples of transformations performed by the Aggressive Simplification pass:

```
// Basic arithmetic simplifications
add(x, 0) → x
mul(x, 1) → x
sub(x, 0) → x
sub(x, x) → 0

// Logical operation simplifications
and(x, 0) → 0
and(x, -1) → x  // all bits set to 1
or(x, 0) → x
or(x, -1) → -1

// Broadcast simplifications
broadcast_in_dim(x, [0, 1]) → x  // when dims are iota
broadcast_in_dim(broadcast_in_dim(x, [0]), [1]) → broadcast_in_dim(x, [1])

// Dynamic operation canonicalization
dynamic_slice(x, [1], sizes=[2]) → slice(x, [1], [3], [1])
dynamic_reshape(x, constant([2,3])) → reshape(x, [2,3])

// Complex number operations
complex(real(x), imag(x)) → x
real(complex(r, i)) → r
```

Sources: [stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir:7-30](), [stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir:37-83](), [stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir:90-127](), [stablehlo/tests/transforms/stablehlo_aggressive_simplification.mlir:211-226]()

## Implementation Details

The implementation of Aggressive Simplification consists of several key components:

```mermaid
graph TD
    subgraph "Pass Implementation"
        passClass["StablehloAggressiveSimplificationPass"]
        patternBase["SimplifyOpRewritePattern<OpType>"]
        registry["Pattern Registration"]
        populateFunc["populateStablehloCanonicalizationPatterns()"]
    end
    
    subgraph "Pattern Types"
        tdPatterns["Table-Driven Patterns (.td)"]
        cppPatterns["C++ Patterns (.cpp)"]
        drrPatterns["Generated Patterns (.inc)"]
    end
    
    passClass --> populateFunc
    populateFunc --> registry
    registry --> tdPatterns
    registry --> cppPatterns
    registry --> drrPatterns
    patternBase --> cppPatterns
```

Sources: [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:56-59](), [stablehlo/transforms/optimization/StablehloAggressiveSimplification.cpp:70-87](), [stablehlo/transforms/optimization/Passes.h:42-50]()

The main pass (`StablehloAggressiveSimplificationPass`) configures and runs a greedy pattern rewrite driver with all the registered simplification patterns. The patterns come from both the table-driven definitions and custom C++ implementations.

## Summary

The Aggressive Simplification pass is a critical component of StableHLO's optimization infrastructure. It provides numerous canonicalization patterns that transform StableHLO operations into more efficient forms through algebraic simplifications, redundancy elimination, and operation canonicalization.

While this pass is powerful on its own, for most use cases it's recommended to use it through the Target Independent Optimization pass, which combines it with the Aggressive Folder for more comprehensive optimization.

---

# Page: Build System and Tools

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildAndTestBazel.yml](.github/workflows/buildAndTestBazel.yml)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [build_tools/build_mlir.sh](build_tools/build_mlir.sh)
- [build_tools/github_actions/ci_build_bazel.sh](build_tools/github_actions/ci_build_bazel.sh)
- [build_tools/github_actions/ci_build_docs.sh](build_tools/github_actions/ci_build_docs.sh)
- [cmake/SetupSanitizers.cmake](cmake/SetupSanitizers.cmake)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/awesome.md](docs/awesome.md)
- [docs/generated/stablehlo_passes.md](docs/generated/stablehlo_passes.md)
- [docs/images/assets/stablehlo_ecosystem.svg](docs/images/assets/stablehlo_ecosystem.svg)
- [docs/images/assets/stablehlo_ecosystem_dark.svg](docs/images/assets/stablehlo_ecosystem_dark.svg)
- [stablehlo/integrations/python/setup.py](stablehlo/integrations/python/setup.py)
- [stablehlo/tools/StablehloOptMain.cpp](stablehlo/tools/StablehloOptMain.cpp)
- [stablehlo/transforms/CMakeLists.txt](stablehlo/transforms/CMakeLists.txt)
- [stablehlo/transforms/Passes.h](stablehlo/transforms/Passes.h)
- [stablehlo/transforms/Passes.td](stablehlo/transforms/Passes.td)

</details>



This document covers the build systems and tools available in the StableHLO project. It explains how to build StableHLO using CMake and Bazel, describes the command-line tools provided by the project, and outlines the testing infrastructure. For information about the StableHLO dialect implementation itself, see [Core Dialect](#2).

## Build System Overview

StableHLO supports two primary build systems: CMake and Bazel. Each system has different advantages and can be used depending on your project requirements and environment.

### Build Modes

StableHLO can be built in three distinct modes:

```mermaid
graph TD
    A["StableHLO"] --> B["Standalone"]
    A --> C["External"]
    A --> D["Embedded"]
    B --> E["StableHLO + MLIR (self-contained)"]
    C --> F["StableHLO (using external LLVM/MLIR)"]
    D --> G["StableHLO (part of another project)"]
```

- **Standalone**: Build MLIR as part of StableHLO (default for a fresh checkout)
- **External**: Build StableHLO as an external LLVM project (used by XLA/MHLO)
- **Embedded**: Build StableHLO as part of another MLIR project (used by torch-mlir)

The build mode is determined by a combination of options and environment variables, as defined in the main `CMakeLists.txt`.

Sources: [CMakeLists.txt:57-74](), [README.md:35-48]()

### CMake Build System

The CMake build system is the primary way to build StableHLO. It provides a comprehensive set of configuration options:

```mermaid
graph TD
    A["CMakeLists.txt"] --> B["Configure (cmake)"]
    B --> C["Build (ninja)"]
    C --> D["Libraries"]
    C --> E["Tools"]
    C --> F["Tests"]
    D --> G["libStablehloOps"]
    D --> H["libStablehloPasses"]
    E --> I["stablehlo-opt"]
    E --> J["stablehlo-translate"]
    F --> K["check-stablehlo-quick"]
    F --> L["check-stablehlo-slow"]
```

Key CMake options include:

| Option | Description | Default |
|--------|-------------|---------|
| `STABLEHLO_BUILD_EMBEDDED` | Build StableHLO as part of another project | OFF |
| `STABLEHLO_ENABLE_BINDINGS_PYTHON` | Enable Python bindings | OFF |
| `STABLEHLO_ENABLE_SANITIZER` | Enable a sanitizer (`address` for ASan) | OFF |
| `STABLEHLO_ENABLE_SPLIT_DWARF` | Enable split DWARF for faster builds | OFF |
| `STABLEHLO_ENABLE_LLD` | Use LLD as the linker for faster linking | OFF |

Sources: [CMakeLists.txt:45-51](), [CMakeLists.txt:79-83](), [CMakeLists.txt:154-168](), [cmake/SetupSanitizers.cmake:33-54]()

### Bazel Build System

The Bazel build system provides an alternative way to build StableHLO, particularly useful for projects that already use Bazel as their primary build system.

```mermaid
graph TD
    A["BUILD.bazel"] --> B["Configure (bazel)"]
    B --> C["Build (bazel build)"]
    C --> D["Libraries"]
    C --> E["Tools"]
    C --> F["Tests"]
    D --> G[":stablehlo_ops"]
    D --> H[":stablehlo_passes"]
    E --> I[":stablehlo-opt"]
    E --> J[":stablehlo-translate"]
    F --> K["//stablehlo/tests/..."]
```

The Bazel build system is defined in `BUILD.bazel` in the root directory and various BUILD files in subdirectories. It uses rules to generate code from TableGen files and build libraries and tools.

Sources: [BUILD.bazel:14-985](), [build_tools/github_actions/ci_build_bazel.sh:31-48]()

## Building StableHLO

### Using CMake

To build StableHLO with CMake:

1. First, build MLIR (if not already available):

```bash
MLIR_ENABLE_BINDINGS_PYTHON=OFF build_tools/build_mlir.sh <path/to/llvm-project> <path/to/llvm-build>
```

2. Then build StableHLO:

```bash
mkdir -p build && cd build
cmake .. -GNinja \
  -DCMAKE_BUILD_TYPE=Release \
  -DLLVM_ENABLE_ASSERTIONS=ON \
  -DMLIR_DIR=<path/to/llvm-build>/lib/cmake/mlir
ninja
```

For development, you might want to use additional options:

```bash
cmake .. -GNinja \
  -DSTABLEHLO_ENABLE_LLD=ON \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DLLVM_ENABLE_ASSERTIONS=ON \
  -DSTABLEHLO_ENABLE_SPLIT_DWARF=ON \
  -DCMAKE_CXX_COMPILER_LAUNCHER=ccache \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DMLIR_DIR=<path/to/llvm-build>/lib/cmake/mlir
```

Sources: [README.md:92-134](), [build_tools/build_mlir.sh:16-69]()

### Using Bazel

To build StableHLO with Bazel:

```bash
bazel build //...
```

To build and test specific targets:

```bash
bazel build //stablehlo/...
bazel test //stablehlo/tests/...
```

Bazel also supports incremental rebuilds based on changes since a specific commit:

```bash
bazel-diff generate-hashes -w <workspace> -b <bazel-path> <hashes.json>
bazel-diff get-impacted-targets -sh <start-hashes.json> -fh <final-hashes.json> -o <targets.txt>
bazel build --target_pattern_file=<targets.txt>
```

Sources: [build_tools/github_actions/ci_build_bazel.sh:31-99](), [.github/workflows/buildAndTestBazel.yml:66-83]()

## Command-line Tools

StableHLO provides several command-line tools for working with StableHLO programs.

### stablehlo-opt

The `stablehlo-opt` tool applies optimizations and transformations to StableHLO programs. It is built on MLIR's `mlir-opt` tool but includes StableHLO-specific passes and dialects.

```mermaid
graph TD
    A["Input MLIR"] --> B["stablehlo-opt"]
    B --> C["Transformation Passes"]
    C --> D["Output MLIR"]
    B --> E["Registered Components"]
    E --> F["StableHLO Dialect"]
    E --> G["CHLO Dialect"]
    E --> H["VHLO Dialect"]
    E --> I["Interpreter Dialect"]
    E --> J["Transformation Passes"]
```

The implementation registers all StableHLO passes and dialects, then uses MLIR's `MlirOptMain` to handle command line options and apply the requested transformations.

Example usage:

```bash
stablehlo-opt input.mlir -stablehlo-legalize-to-vhlo -o output.mlir
```

Sources: [stablehlo/tools/StablehloOptMain.cpp:16-50](), [stablehlo/transforms/Passes.h:17-194]()

### stablehlo-translate

The `stablehlo-translate` tool converts between different representations of StableHLO programs, particularly between MLIR textual format and bytecode serialization.

```mermaid
graph TD
    A["Input File"] --> B["stablehlo-translate"]
    B --> C["Conversion"]
    C --> D["Output File"]
    C --> E["Supported Formats"]
    E --> F["MLIR Text"]
    E --> G["MLIR Bytecode"]
```

Example usage:

```bash
stablehlo-translate input.mlir --mlir-to-bytecode -o output.bc
stablehlo-translate input.bc --bytecode-to-mlir -o output.mlir
```

This tool is crucial for StableHLO's serialization functionality, enabling portable artifacts for model exchange.

Sources: [BUILD.bazel:970-978]()

## StableHLO Passes

StableHLO includes a comprehensive set of transformation passes, defined in `stablehlo/transforms/Passes.td` and implemented in corresponding C++ files.

```mermaid
graph TD
    A["StableHLO Program"] --> B["Pass Categories"]
    B --> C["Legalization"]
    B --> D["Optimization"]
    B --> E["Shape Handling"]
    B --> F["Serialization"]
    C --> G["stablehlo-legalize-to-vhlo"]
    C --> H["vhlo-legalize-to-stablehlo"]
    C --> I["chlo-legalize-to-stablehlo"]
    D --> J["stablehlo-aggressive-simplification"]
    E --> K["stablehlo-refine-shapes"]
    E --> L["stablehlo-canonicalize-dynamism"]
    F --> M["vhlo-to-version"]
```

Key passes include:

| Pass | Description |
|------|-------------|
| `stablehlo-legalize-to-vhlo` | Converts StableHLO to VHLO for serialization |
| `vhlo-legalize-to-stablehlo` | Converts VHLO back to StableHLO after deserialization |
| `chlo-legalize-to-stablehlo` | Converts CHLO operations to StableHLO |
| `stablehlo-canonicalize-dynamism` | Converts dynamic ops to static ones when possible |
| `stablehlo-refine-shapes` | Refines shape information across a program |
| `stablehlo-aggressive-simplification` | Performs aggressive optimizations |

Pipeline passes are also available for common sequences:

| Pipeline | Description |
|----------|-------------|
| `stablehlo-deserialize` | Converts portable artifacts to StableHLO programs |
| `stablehlo-remove-dynamism` | Removes dynamism from programs using shape refinement |
| `stablehlo-lower-quant` | Decomposes quantized operations into primitive math |

Sources: [stablehlo/transforms/Passes.td:18-566](), [stablehlo/transforms/Passes.h:43-190](), [docs/generated/stablehlo_passes.md:3-504]()

## Testing Infrastructure

StableHLO includes a comprehensive testing infrastructure, organized into two main categories:

```mermaid
graph TD
    A["Test Targets"] --> B["check-stablehlo-quick"]
    A --> C["check-stablehlo-slow"]
    A --> D["check-stablehlo-ci"]
    B --> E["Unit Tests"]
    B --> F["Integration Tests"]
    C --> G["Long-running Tests"]
    D --> B
    D --> C
```

| Target | Description |
|--------|-------------|
| `check-stablehlo-quick` | Fast-running tests suitable for development |
| `check-stablehlo-slow` | Longer-running tests for thorough verification |
| `check-stablehlo-ci` | Comprehensive test suite for CI (includes both quick and slow) |

These targets can be run with CMake or Bazel:

```bash
# Using CMake
ninja check-stablehlo-quick

# Using Bazel
bazel test //stablehlo/tests/...
```

Sources: [CMakeLists.txt:203-218](), [build_tools/github_actions/ci_build_bazel.sh:31-48](), [.github/workflows/buildAndTestBazel.yml:66-83]()

## Python Bindings

StableHLO provides Python bindings for working with StableHLO programs in Python. These bindings are built on MLIR's Python binding infrastructure.

```mermaid
graph TD
    A["StableHLO C++ Implementation"] --> B["MLIR Python Binding Infrastructure"]
    B --> C["StableHLO Python Bindings"]
    C --> D["Python API"]
    D --> E["Python Applications"]
```

To enable Python bindings, configure CMake with:

```bash
cmake .. -GNinja -DSTABLEHLO_ENABLE_BINDINGS_PYTHON=ON
```

After building, you can use the bindings:

```python
from mlir.dialects import stablehlo
from mlir.ir import Context, Location
```

The Python bindings can also be installed as a wheel, which is available through GitHub releases:

```bash
pip install stablehlo -f https://github.com/openxla/stablehlo/releases/expanded_assets/dev-wheels
```

Sources: [CMakeLists.txt:190-193](), [README.md:150-182](), [stablehlo/integrations/python/setup.py:15-58]()

## Documentation Tools

The StableHLO project includes tools for generating documentation, particularly for passes and dialects:

```mermaid
graph TD
    A["TableGen Source"] --> B["Bazel Build"]
    B --> C["Generated Markdown"]
    C --> D["Generated Documentation"]
    A --> E["CMake Build"]
    E --> C
```

The documentation building process can be executed using the `ci_build_docs.sh` script:

```bash
./build_tools/github_actions/ci_build_docs.sh
```

This script builds documentation for:
- StableHLO passes
- StableHLO optimization passes
- Interpreter passes
- Linalg passes
- TOSA passes
- CHLO dialect

Sources: [build_tools/github_actions/ci_build_docs.sh:18-62](), [docs/_toc.yaml:13-71]()

## CI/CD Integration

StableHLO uses GitHub Actions for continuous integration, with separate workflows for CMake and Bazel builds. The CI system ensures that all changes pass tests before being merged.

```mermaid
graph TD
    A["GitHub Actions"] --> B["Build and Test (Bazel)"]
    A --> C["Build and Test (CMake)"]
    B --> D["Build All Targets"]
    B --> E["Build Changed Targets"]
    B --> F["Check Documentation"]
    C --> G["Build MLIR"]
    C --> H["Build StableHLO"]
    C --> I["Run Tests"]
```

The Bazel workflow supports differential builds, which only build and test targets affected by changes in a pull request, improving CI efficiency.

Sources: [.github/workflows/buildAndTestBazel.yml:15-89](), [build_tools/github_actions/ci_build_bazel.sh:15-99]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [build_tools/build_mlir.sh](build_tools/build_mlir.sh)
- [cmake/SetupSanitizers.cmake](cmake/SetupSanitizers.cmake)
- [docs/awesome.md](docs/awesome.md)
- [docs/images/assets/stablehlo_ecosystem.svg](docs/images/assets/stablehlo_ecosystem.svg)
- [docs/images/assets/stablehlo_ecosystem_dark.svg](docs/images/assets/stablehlo_ecosystem_dark.svg)
- [stablehlo/CMakeLists.txt](stablehlo/CMakeLists.txt)
- [stablehlo/api/CMakeLists.txt](stablehlo/api/CMakeLists.txt)
- [stablehlo/dialect/CMakeLists.txt](stablehlo/dialect/CMakeLists.txt)
- [stablehlo/dialect/ChloBytecode.cpp](stablehlo/dialect/ChloBytecode.cpp)
- [stablehlo/dialect/StablehloBytecode.cpp](stablehlo/dialect/StablehloBytecode.cpp)
- [stablehlo/integrations/python/setup.py](stablehlo/integrations/python/setup.py)
- [stablehlo/integrations/python/tests/CMakeLists.txt](stablehlo/integrations/python/tests/CMakeLists.txt)
- [stablehlo/reference/Axes.cpp](stablehlo/reference/Axes.cpp)
- [stablehlo/tests/ops_stablehlo_roundtrip.mlir](stablehlo/tests/ops_stablehlo_roundtrip.mlir)

</details>



This page documents StableHLO's CMake build system configuration, including build modes, configuration options, and how to build the project. CMake is the primary build system for StableHLO.

For information about the Bazel build system, see [Bazel Configuration](#7.2).

## Build Modes

StableHLO supports three distinct build modes that determine how it integrates with LLVM/MLIR:

1. **Standalone Mode**: Builds MLIR as part of StableHLO. This is the default when building StableHLO directly.
2. **External Mode**: StableHLO built as an external LLVM project (used by XLA/MHLO).
3. **Embedded Mode**: StableHLO built as part of another MLIR project (used by projects like torch-mlir).

### Build Mode Selection

```mermaid
flowchart TD
    Start["CMake Configuration Start"]
    CheckEmbed{"STABLEHLO_BUILD_EMBEDDED?"}
    CheckStandalone{"Is CMAKE_SOURCE_DIR = CMAKE_CURRENT_SOURCE_DIR<br/>or is MLIR_BINARY_DIR defined?"}
    SetStandalone["Set STABLEHLO_STANDALONE_BUILD=ON"]
    SetExternal["Set STABLEHLO_EXTERNAL_PROJECT_BUILD=ON"]
    SetEmbed["Use STABLEHLO_BUILD_EMBEDDED"]
    End["Continue CMake Configuration"]

    Start --> CheckEmbed
    CheckEmbed -->|"Yes"| SetEmbed --> End
    CheckEmbed -->|"No"| CheckStandalone
    CheckStandalone -->|"Yes"| SetStandalone --> End
    CheckStandalone -->|"No"| SetExternal --> End
```

Sources: [CMakeLists.txt:62-74]()

## CMake Options

StableHLO provides several CMake options to control the build configuration:

| Option | Default | Description |
|--------|---------|-------------|
| `STABLEHLO_BUILD_EMBEDDED` | OFF | Build StableHLO as part of another project |
| `STABLEHLO_ENABLE_BINDINGS_PYTHON` | OFF | Enables StableHLO Python bindings |
| `STABLEHLO_ENABLE_PYTHON_TF_TESTS` | OFF | Enables StableHLO to SavedModel tests requiring TF |
| `STABLEHLO_ENABLE_STRICT_BUILD` | OFF | Build with strict warnings and warnings as errors |
| `STABLEHLO_ENABLE_SANITIZER` | OFF | Enable a sanitizer [OFF, address] |
| `STABLEHLO_ENABLE_SPLIT_DWARF` | OFF | Enable split DWARF if the platform supports it |
| `STABLEHLO_ENABLE_LLD` | OFF | Use LLD as the linker if available |

### Configuration Dependencies

```mermaid
flowchart TD
    subgraph "Build Modes"
        Standalone["STABLEHLO_STANDALONE_BUILD"]
        External["STABLEHLO_EXTERNAL_PROJECT_BUILD"]
        Embedded["STABLEHLO_BUILD_EMBEDDED"]
    end

    subgraph "Feature Options"
        Python["STABLEHLO_ENABLE_BINDINGS_PYTHON"]
        TFTests["STABLEHLO_ENABLE_PYTHON_TF_TESTS"]
    end

    subgraph "Performance Options"
        StrictBuild["STABLEHLO_ENABLE_STRICT_BUILD"]
        Sanitizer["STABLEHLO_ENABLE_SANITIZER"]
        SplitDwarf["STABLEHLO_ENABLE_SPLIT_DWARF"]
        LLD["STABLEHLO_ENABLE_LLD"]
    end

    Standalone -->|"uses"| FindPackage["find_package(MLIR)"]
    External -->|"uses"| MLIRPaths["MLIR_MAIN_SRC_DIR and others"]
    Embedded -->|"uses"| ParentConfig["Parent project's configuration"]

    Python -->|"enables"| PythonBindings["Python binding generation"]
    Python -->|"conflicts with"| Sanitizer
    TFTests -->|"requires"| Python

    StrictBuild -->|"enables"| WarningFlags["LLVM_ENABLE_WARNINGS<br>LLVM_ENABLE_WERROR<br>LLVM_ENABLE_PEDANTIC"]
    Sanitizer -->|"adds"| CompileFlags["Sanitizer compiler flags"]
    Sanitizer -->|"adds"| LinkFlags["Sanitizer linker flags"]
    SplitDwarf -->|"enables"| DebugFormat["Split DWARF debug format"]
    LLD -->|"adds"| LinkOption["'-fuse-ld=lld' link option"]
```

Sources: [CMakeLists.txt:45-52](), [CMakeLists.txt:79-83](), [CMakeLists.txt:149-167](), [cmake/SetupSanitizers.cmake:33-54]()

## LLVM/MLIR Integration

The way StableHLO integrates with LLVM and MLIR depends on the build mode:

```mermaid
flowchart TD
    subgraph "StableHLO Project"
        direction TB
        StableHLODialects["StableHLO Dialects<br>(StableHLO, CHLO, VHLO)"]
        StableHLOLibs["StableHLO Libraries"]
        StableHLOTools["StableHLO Tools"]
    end

    subgraph "LLVM/MLIR"
        direction TB
        MLIRDialect["MLIR Dialect Infrastructure"]
        MLIRLibs["MLIR Libraries"]
        LLVMCore["LLVM Core"]
    end

    StandaloneConfig["Standalone Mode<br>CMakeLists.txt:98-112"]
    ExternalConfig["External Mode<br>CMakeLists.txt:85-96"]
    EmbeddedConfig["Embedded Mode<br>CMakeLists.txt:115-118"]

    StandaloneConfig -->|"builds MLIR<br>find_package(MLIR)"| LLVM
    ExternalConfig -->|"uses externally built MLIR<br>MLIR_MAIN_SRC_DIR"| LLVM
    EmbeddedConfig -->|"uses parent project's MLIR"| LLVM

    StableHLODialects -->|"depends on"| MLIRDialect
    StableHLOLibs -->|"depends on"| MLIRLibs
    MLIRLibs -->|"depends on"| LLVMCore

    BuildMLIR["build_mlir.sh<br>Script to build MLIR"] -->|"used in"| StandaloneConfig
```

When building in standalone mode, you can use the `build_mlir.sh` script to build MLIR before configuring StableHLO:

```bash
MLIR_ENABLE_BINDINGS_PYTHON=OFF build_tools/build_mlir.sh <path/to/llvm-project> <path/to/llvm-build>
```

Sources: [CMakeLists.txt:85-118](), [build_tools/build_mlir.sh:1-70](), [README.md:81-89]()

## Project Structure and Organization

StableHLO's CMake configuration organizes the project into a series of libraries and tools that are built from the source code. The main entry point is the root `CMakeLists.txt` file, which sets up the overall project configuration and includes subdirectories.

### Build Directory Structure

```mermaid
flowchart TD
    RootCMake["Root CMakeLists.txt"]
    StablehloDir["stablehlo/ (Source Directory)"]
    ExamplesDir["examples/ (Source Directory)"]

    RootCMake -->|"includes"| StablehloDir
    RootCMake -->|"includes"| ExamplesDir

    subgraph "Source Directories"
        StablehloDir -->|"contains"| ApiDir["api/"]
        StablehloDir -->|"contains"| ConversionsDir["conversions/"]
        StablehloDir -->|"contains"| DialectDir["dialect/"]
        StablehloDir -->|"contains"| IntegrationsDir["integrations/"]
        StablehloDir -->|"contains"| ReferenceDir["reference/"]
        StablehloDir -->|"contains"| TestsDir["tests/"]
        StablehloDir -->|"contains"| ToolsDir["tools/"]
        StablehloDir -->|"contains"| TransformsDir["transforms/"]
    end

    subgraph "Build Directories"
        BinDir["bin/ (STABLEHLO_TOOLS_DIR)"]
        LibDir["lib/ (LLVM_LIBRARY_OUTPUT_INTDIR)"]
        PythonDir["python_packages/stablehlo/"]
    end

    StablehloDir -->|"builds to"| LibDir
    ToolsDir -->|"builds to"| BinDir
    IntegrationsDir -->|"with Python enabled<br>builds to"| PythonDir
```

Key directories and variables set by the build system:
- `STABLEHLO_SOURCE_DIR`: Path to the source directory
- `STABLEHLO_BINARY_DIR`: Path to the build directory
- `STABLEHLO_TOOLS_DIR`: Path to the binary output directory (`bin/`)

Sources: [CMakeLists.txt:199-202](), [stablehlo/CMakeLists.txt:15-24]()

## Building with Python Support

To build StableHLO with Python bindings:

1. Set `STABLEHLO_ENABLE_BINDINGS_PYTHON=ON` when configuring CMake
2. Install Python dependencies:
   ```bash
   pip install -r ./llvm-project/mlir/python/requirements.txt
   ```

The Python bindings are built in the `python_packages/stablehlo/` directory in the build tree. After building, you can import the Python modules by adding this directory to your Python path:

```bash
PYTHONPATH="./build/python_packages/stablehlo" python3
```

> **Note**: Python bindings cannot be built with sanitizers enabled due to compatibility issues.

To build a Python wheel:

```bash
cd stablehlo/integrations/python
python setup.py bdist_wheel
```

Sources: [CMakeLists.txt:190-193](), [README.md:150-182](), [stablehlo/integrations/python/tests/CMakeLists.txt:1-40](), [cmake/SetupSanitizers.cmake:43-46](), [stablehlo/integrations/python/setup.py:1-58]()

## Platform-Specific Configurations

StableHLO's CMake configuration handles different platforms with specific flags:

### Windows (MSVC)
- Adds `-D_USE_MATH_DEFINES` to use mathematical constants
- Uses `/bigobj` to handle large object files with many sections

### Linux
- Supports LLD as the linker with `STABLEHLO_ENABLE_LLD=ON`
- Supports sanitizers and split DWARF debug format

When building on Linux, the following flags can be useful for development:
```cmake
-DSTABLEHLO_ENABLE_LLD=ON
-DCMAKE_BUILD_TYPE=RelWithDebInfo
-DLLVM_ENABLE_ASSERTIONS=ON
-DSTABLEHLO_ENABLE_SPLIT_DWARF=ON
-DCMAKE_CXX_COMPILER_LAUNCHER=ccache
-DCMAKE_C_COMPILER_LAUNCHER=ccache
-DCMAKE_EXPORT_COMPILE_COMMANDS=ON
```

Sources: [CMakeLists.txt:134-142](), [README.md:112-123]()

## Testing Infrastructure

StableHLO includes several testing targets:

- `check-stablehlo-ci`: Comprehensive testing (includes both quick and slow tests)
- `check-stablehlo-slow`: Slow tests that aren't expected to run during development
- `check-stablehlo-quick`: Fast tests intended for regular use during development
- `check-stablehlo-tests`: Runs the tests in `stablehlo/tests/`
- `check-stablehlo-python`: Runs Python tests

### Test Target Hierarchy

```mermaid
flowchart TD
    CI["check-stablehlo-ci<br>(All Tests)"] -->|"includes"| Quick["check-stablehlo-quick<br>(Fast Tests)"]
    CI -->|"includes"| Slow["check-stablehlo-slow<br>(Slow Tests)"]
    
    Quick -->|"includes"| Tests["check-stablehlo-tests<br>(Core Tests)"]
    Quick -->|"includes"| PythonTests["check-stablehlo-python<br>(Python Tests)"]
    
    PythonTests -->|"includes"| PyCheck["stablehlo-python-check"]
    PythonTests -->|"includes"| PyChlo["stablehlo-python-chlo"]
    PythonTests -->|"includes"| PySmoketest["stablehlo-python-smoketest"]
    PythonTests -->|"includes"| PyStablehlo["stablehlo-python-stablehlo"]
    PythonTests -->|"includes"| PyVhlo["stablehlo-python-vhlo"]
    PythonTests -->|"includes"| PyTestdata["stablehlo-python-testdata-generator"]
    
    OptionalTF["STABLEHLO_ENABLE_PYTHON_TF_TESTS=ON"] -->|"enables"| PySavedModel["stablehlo-python-stablehlo-to-saved-model"]
```

To run tests after building:
```bash
ninja check-stablehlo-tests
```

Sources: [CMakeLists.txt:203-218](), [stablehlo/integrations/python/tests/CMakeLists.txt:15-39](), [README.md:136-148]()

## Complete Build Example

A complete example of configuring and building StableHLO:

1. Clone the repositories:
   ```bash
   git clone https://github.com/openxla/stablehlo
   cd stablehlo && git clone https://github.com/llvm/llvm-project.git
   ```

2. Check out the correct LLVM commit:
   ```bash
   (cd llvm-project && git fetch && git checkout $(cat ../build_tools/llvm_version.txt))
   ```

3. Build MLIR:
   ```bash
   MLIR_ENABLE_BINDINGS_PYTHON=OFF build_tools/build_mlir.sh ${PWD}/llvm-project/ ${PWD}/llvm-build
   ```

4. Configure and build StableHLO:
   ```bash
   mkdir -p build && cd build
   
   cmake .. -GNinja \
     -DLLVM_ENABLE_LLD=ON \
     -DCMAKE_BUILD_TYPE=Release \
     -DLLVM_ENABLE_ASSERTIONS=ON \
     -DSTABLEHLO_ENABLE_BINDINGS_PYTHON=OFF \
     -DMLIR_DIR=${PWD}/../llvm-build/lib/cmake/mlir
   
   cmake --build .
   ```

5. Run tests:
   ```bash
   ninja check-stablehlo-tests
   ```

Sources: [README.md:35-146]()

## Sanitizer Configuration

StableHLO supports building with sanitizers through the `STABLEHLO_ENABLE_SANITIZER` option. Currently, the address sanitizer is supported:

```cmake
-DSTABLEHLO_ENABLE_SANITIZER=address
```

When enabled, this adds the following compiler and linker flags:
- `-fsanitize=address -fsanitize=undefined -fsanitize=leak -fno-omit-frame-pointer`

Note that sanitizers cannot be used when building Python bindings, as they are incompatible with the Python runtime.

Sources: [cmake/SetupSanitizers.cmake:33-54]()

## Library Organization

StableHLO is organized into several MLIR libraries, each defined in its respective subdirectory with its own `CMakeLists.txt`. The main dialect libraries include:

- `StablehloBase`: Common base functionality
- `StablehloBroadcastUtils`: Broadcasting utilities
- `ChloOps`: Client HLO dialect operations
- `StablehloRegister`: Registration for all dialects
- `StablehloAssemblyFormat`: Assembly format utilities
- `StablehloSerialization`: Serialization infrastructure
- `StablehloTypeInference`: Type inference utilities
- `StablehloOps`: StableHLO dialect operations
- `Version`: Version management
- `VhloOps`: VHLO (versioned HLO) dialect
- `VhloTypes`: VHLO types

The CMake configuration sets up the dependencies between these libraries appropriately.

Sources: [stablehlo/dialect/CMakeLists.txt:22-238]()

---

# Page: Bazel Configuration

# Bazel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildAndTestBazel.yml](.github/workflows/buildAndTestBazel.yml)
- [BUILD.bazel](BUILD.bazel)
- [build_tools/github_actions/ci_build_bazel.sh](build_tools/github_actions/ci_build_bazel.sh)
- [build_tools/github_actions/ci_build_docs.sh](build_tools/github_actions/ci_build_docs.sh)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/generated/stablehlo_passes.md](docs/generated/stablehlo_passes.md)
- [stablehlo/tools/StablehloOptMain.cpp](stablehlo/tools/StablehloOptMain.cpp)
- [stablehlo/transforms/CMakeLists.txt](stablehlo/transforms/CMakeLists.txt)
- [stablehlo/transforms/Passes.h](stablehlo/transforms/Passes.h)
- [stablehlo/transforms/Passes.td](stablehlo/transforms/Passes.td)

</details>



This document describes the Bazel build system configuration for the StableHLO repository. It covers the build structure, key targets, common build patterns, and CI integration. For information about CMake configuration, see [CMake Configuration](#7.1).

## Overview

StableHLO uses Bazel as its primary build system. Bazel provides a hermetic, reproducible build environment that enables efficient incremental builds and testing. The StableHLO Bazel configuration is designed to:

1. Build all StableHLO libraries, tools, and tests
2. Generate code through TableGen
3. Manage dependencies, particularly the LLVM/MLIR ecosystem
4. Support continuous integration

```mermaid
flowchart TD
    subgraph "Build System"
        bazel["Bazel Build System"]
        bazelisk["Bazelisk<br>(Bazel version manager)"]
        bazelrc["Bazel Configuration<br>(.bazelrc)"]
        workspace["WORKSPACE/MODULE.bazel<br>(External Dependencies)"]
        build["BUILD.bazel Files<br>(Target Definitions)"]
    end

    subgraph "Build Artifacts"
        libs["Libraries<br>(libstablehlo*.a)"]
        bins["Binaries<br>(stablehlo-*)"]
        headers["Generated Headers<br>(*.inc)"]
        docs["Generated Documentation<br>(*.md)"]
    end

    subgraph "CI Integration"
        github["GitHub Actions"]
        ci_script["ci_build_bazel.sh"]
        bazel_diff["bazel-diff<br>(Incremental CI)"]
    end

    bazelisk --> bazel
    bazelrc --> bazel
    workspace --> bazel
    build --> bazel
    
    bazel --> libs
    bazel --> bins
    bazel --> headers
    bazel --> docs
    
    github --> ci_script
    ci_script --> bazel
    bazel_diff --> ci_script
```

Sources: [BUILD.bazel:1-1401](), [.github/workflows/buildAndTestBazel.yml:1-89](), [build_tools/github_actions/ci_build_bazel.sh:1-100]()

## Project Structure

The StableHLO Bazel configuration follows standard Bazel conventions with the following key files:

- `BUILD.bazel`: Main build file containing target definitions
- `WORKSPACE.bazel` or `MODULE.bazel`: External dependency definitions
- `.bazelrc`: Configuration options and build settings
- `bazel-*`: Generated symlinks to build artifacts (ignored by version control)

Target naming in StableHLO follows a consistent pattern, with libraries grouped by functionality and appropriate visibility settings.

```mermaid
graph TD
    root["Root Directory"]
    build["BUILD.bazel"]
    stablehlo["stablehlo/"]
    dialect["stablehlo/dialect/"]
    transforms["stablehlo/transforms/"]
    reference["stablehlo/reference/"]
    conversions["stablehlo/conversions/"]
    integrations["stablehlo/integrations/"]
    
    root --> build
    root --> stablehlo
    stablehlo --> dialect
    stablehlo --> transforms
    stablehlo --> reference
    stablehlo --> conversions
    stablehlo --> integrations
    
    dialect --> dialect_build["BUILD.bazel"]
    transforms --> transforms_build["BUILD.bazel"]
    reference --> reference_build["BUILD.bazel"]
    conversions --> conversions_build["BUILD.bazel"]
    integrations --> integrations_build["BUILD.bazel"]
```

Sources: [BUILD.bazel:1-1401]()

## Key Build Targets

The StableHLO codebase has a large number of build targets, which can be categorized as follows:

### Core Libraries

These libraries form the core components of StableHLO:

| Target | Description | Key Dependencies |
|--------|-------------|------------------|
| `:base` | Core base components | MLIR IR, BytecodeInterface |
| `:stablehlo_ops` | StableHLO dialect operations | `:base`, MLIR dialects |
| `:chlo_ops` | CHLO dialect operations | `:base`, `:broadcast_utils` |
| `:vhlo_ops` | VHLO dialect operations | `:base`, `:version` |
| `:stablehlo_passes` | StableHLO transformation passes | StableHLO ops, MLIR passes |
| `:reference_api` | Reference interpreter API | Interpreter components |

### Generated Code Targets

StableHLO uses MLIR's TableGen extensively to generate code:

| Target | Description | Generated Files |
|--------|-------------|-----------------|
| `:stablehlo_ops_inc_gen` | StableHLO ops definitions | StablehloOps.cpp/h.inc |
| `:stablehlo_pass_inc_gen` | Pass declarations | Passes.h.inc, stablehlo_passes.md |
| `:stablehlo_enums_inc_gen` | Enum definitions | StablehloEnums.cpp/h.inc |
| `:stablehlo_types_inc_gen` | Type definitions | StablehloTypeDefs.cpp/h.inc |

### Binaries and Tools

StableHLO provides several command-line tools:

| Target | Description | Entry Point |
|--------|-------------|-------------|
| `stablehlo-opt` | StableHLO optimizer tool | StablehloOptMain.cpp |
| `stablehlo-translate` | StableHLO translation tool | StablehloTranslateMain.cpp |
| `stablehlo-interpreter` | StableHLO reference interpreter | StablehloInterpreterMain.cpp |

```mermaid
graph TD
    subgraph "Core Libraries"
        base["base"]
        stablehlo_ops["stablehlo_ops"]
        chlo_ops["chlo_ops"]
        vhlo_ops["vhlo_ops"]
        passes["stablehlo_passes"]
        ref_api["reference_api"]
    end

    subgraph "Generated Code"
        ops_inc["stablehlo_ops_inc_gen"]
        pass_inc["stablehlo_pass_inc_gen"]
        enums_inc["stablehlo_enums_inc_gen"]
    end

    subgraph "Tools"
        stablehlo_opt["stablehlo-opt"]
        stablehlo_translate["stablehlo-translate"]
        stablehlo_interpreter["stablehlo-interpreter"]
    end

    base --> stablehlo_ops
    base --> chlo_ops
    base --> vhlo_ops
    
    ops_inc --> stablehlo_ops
    pass_inc --> passes
    enums_inc --> stablehlo_ops
    
    stablehlo_ops --> passes
    chlo_ops --> passes
    vhlo_ops --> passes
    
    passes --> stablehlo_opt
    stablehlo_ops --> stablehlo_translate
    ref_api --> stablehlo_interpreter
```

Sources: [BUILD.bazel:33-785](), [stablehlo/tools/StablehloOptMain.cpp:1-50]()

## TableGen Integration

A significant part of the StableHLO build involves generating code using MLIR's TableGen tool. The Bazel configuration supports this through specialized rules:

- `td_library`: Defines TableGen definition files
- `gentbl_cc_library`: Generates C++ code from TableGen definitions
- `gentbl_filegroup`: Generates files (like documentation) from TableGen

```mermaid
flowchart LR
    subgraph "TableGen Inputs"
        td_files["*.td Files<br>(Operations, Passes, etc.)"]
        td_libs["td_library Targets"]
    end

    subgraph "TableGen Processing"
        tblgen["mlir-tblgen Tool"]
        gentbl["gentbl_cc_library Rule"]
    end

    subgraph "Generated Outputs"
        inc_files["*.inc Files<br>(C++ Implementation)"]
        h_files["*.h.inc Files<br>(C++ Headers)"]
        docs["*.md Files<br>(Documentation)"]
    end

    td_files --> td_libs
    td_libs --> gentbl
    gentbl --> tblgen
    tblgen --> inc_files
    tblgen --> h_files
    tblgen --> docs
```

Example TableGen target for passes:

```
gentbl_cc_library(
    name = "stablehlo_pass_inc_gen",
    strip_include_prefix = ".",
    tbl_outs = {
        "stablehlo/transforms/Passes.h.inc": [
            "-gen-pass-decls",
        ],
        "stablehlo/transforms/stablehlo_passes.md": [
            "-gen-pass-doc",
        ],
    },
    tblgen = "@llvm-project//mlir:mlir-tblgen",
    td_file = "stablehlo/transforms/Passes.td",
    deps = ["@llvm-project//mlir:PassBaseTdFiles"],
)
```

Sources: [BUILD.bazel:826-1103](), [stablehlo/transforms/CMakeLists.txt:15-42](), [stablehlo/transforms/Passes.td:1-566]()

## Building with Bazel

### Common Bazel Commands

| Command | Description |
|---------|-------------|
| `bazel build //...` | Build all targets |
| `bazel build //stablehlo/...` | Build all targets in the stablehlo directory |
| `bazel build :stablehlo_ops` | Build a specific target |
| `bazel test //...` | Run all tests |
| `bazel run //stablehlo/tools:stablehlo-opt` | Run the StableHLO optimizer tool |

### Special Build Configurations

StableHLO's Bazel setup includes special build configurations:

- `--config=asan`: Address Sanitizer for detecting memory errors
- `--config=ubsan`: Undefined Behavior Sanitizer for detecting undefined behavior

These can be used with build and test commands:

```
bazel build //... --config=asan --config=ubsan
bazel test //... --config=asan --config=ubsan
```

Sources: [build_tools/github_actions/ci_build_bazel.sh:31-35]()

## CI Integration

StableHLO's Bazel configuration is tightly integrated with its CI system on GitHub Actions.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        workflow["buildAndTestBazel.yml"]
        checkout["Checkout Repository"]
        bazelisk["Setup Bazelisk"]
        cache["Mount Bazel Cache"]
        build_test["Build and Test StableHLO"]
        build_docs["Build and Check Docs"]
    end

    subgraph "CI Scripts"
        ci_bazel["ci_build_bazel.sh"]
        ci_docs["ci_build_docs.sh"]
    end

    subgraph "Build Strategies"
        full_build["Full Build<br>(main branch)"]
        diff_build["Diff-Based Build<br>(pull requests)"]
    end

    workflow --> checkout
    checkout --> bazelisk
    bazelisk --> cache
    cache --> build_test
    build_test --> build_docs
    
    build_test --> ci_bazel
    build_docs --> ci_docs
    
    ci_bazel --> full_build
    ci_bazel --> diff_build
```

The CI configuration includes two main build strategies:

1. **Full Build**: Builds and tests all targets (used for main branch and scheduled builds)
   ```
   bazel build //... --config=asan --config=ubsan
   bazel test //... --config=asan --config=ubsan
   ```

2. **Diff-Based Build**: Builds and tests only targets affected by changes (used for pull requests)
   - Uses bazel-diff to identify changed targets between base commit and PR head
   - Builds and tests only affected targets to speed up CI

This approach makes CI efficient for both small PRs and comprehensive validation of the main branch.

Sources: [.github/workflows/buildAndTestBazel.yml:1-89](), [build_tools/github_actions/ci_build_bazel.sh:1-100](), [build_tools/github_actions/ci_build_docs.sh:1-63]()

## Documentation Generation

The Bazel configuration also handles generating documentation from TableGen files:

1. Pass documentation: Generated from TableGen pass definitions
2. Dialect documentation: Generated from TableGen operation definitions

The documentation generation is integrated with the build process and CI system to ensure generated documentation stays up-to-date.

```
bazel build :stablehlo_pass_inc_gen_filegroup  # Generates stablehlo_passes.md
```

This is used in CI to check that documentation is current:

```
./build_tools/github_actions/ci_build_docs.sh -c
```

Sources: [build_tools/github_actions/ci_build_docs.sh:1-63](), [docs/generated/stablehlo_passes.md:1-504](), [docs/_toc.yaml:1-72]()

## Dependency Management

StableHLO primarily depends on the LLVM project for MLIR infrastructure. The Bazel configuration manages this dependency through external repository rules in the WORKSPACE file.

Key external dependencies include:

- `@llvm-project//mlir`: MLIR libraries and tools
- `@llvm-project//llvm:Support`: LLVM support libraries

These dependencies are referenced in various target definitions throughout the BUILD.bazel file.

Example dependency in a cc_library target:

```
cc_library(
    name = "stablehlo_ops",
    # ...
    deps = [
        ":base",
        "@llvm-project//mlir:IR",
        "@llvm-project//mlir:Support",
        # ...
    ],
)
```

The Bazel lockfile mode is enforced during builds to ensure reproducible dependencies:

```
bazel build --lockfile_mode=error //...
```

Sources: [BUILD.bazel:33-785](), [build_tools/github_actions/ci_build_bazel.sh:33]()

## Conclusion

The Bazel configuration in StableHLO provides a comprehensive build system for building and testing all components of the codebase. It integrates with the MLIR/TableGen ecosystem for code generation, manages dependencies, and supports an efficient CI workflow. Understanding this configuration is essential for developers contributing to the project or integrating StableHLO into their own build systems.

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [build_tools/github_actions/ci_build_docs.sh](build_tools/github_actions/ci_build_docs.sh)
- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/generated/stablehlo_passes.md](docs/generated/stablehlo_passes.md)
- [stablehlo/reference/CMakeLists.txt](stablehlo/reference/CMakeLists.txt)
- [stablehlo/reference/Tensor.cpp](stablehlo/reference/Tensor.cpp)
- [stablehlo/reference/Tensor.h](stablehlo/reference/Tensor.h)
- [stablehlo/reference/Types.cpp](stablehlo/reference/Types.cpp)
- [stablehlo/tests/interpret/check.mlir](stablehlo/tests/interpret/check.mlir)
- [stablehlo/tests/interpret/printing.mlir](stablehlo/tests/interpret/printing.mlir)
- [stablehlo/tools/CMakeLists.txt](stablehlo/tools/CMakeLists.txt)
- [stablehlo/tools/StablehloLspServerMain.cpp](stablehlo/tools/StablehloLspServerMain.cpp)
- [stablehlo/tools/StablehloOptMain.cpp](stablehlo/tools/StablehloOptMain.cpp)
- [stablehlo/tools/StablehloTranslateMain.cpp](stablehlo/tools/StablehloTranslateMain.cpp)
- [stablehlo/transforms/CMakeLists.txt](stablehlo/transforms/CMakeLists.txt)
- [stablehlo/transforms/Passes.h](stablehlo/transforms/Passes.h)
- [stablehlo/transforms/Passes.td](stablehlo/transforms/Passes.td)

</details>



This page documents the command-line tools provided by StableHLO. These tools help developers work with StableHLO programs, enabling operations like interpreting code, serializing and deserializing programs, applying optimization passes, and providing IDE integration. For build system configuration, see [CMake Configuration](#7.1) and [Bazel Configuration](#7.2).

## Overview of Tools

StableHLO provides three main command-line tools:

| Tool | Purpose |
|------|---------|
| `stablehlo-translate` | Interpret StableHLO programs, serialize StableHLO to portable artifacts, and deserialize back |
| `stablehlo-opt` | Apply optimization passes to StableHLO programs |
| `stablehlo-lsp-server` | Provide Language Server Protocol (LSP) support for StableHLO in text editors |

### Tool Architecture Overview

```mermaid
graph TD
    subgraph "Command-line Tools"
        style translate fill:#f5f5f5,stroke:#333,stroke-width:1px
        style opt fill:#f5f5f5,stroke:#333,stroke-width:1px
        style lsp fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        translate["stablehlo-translate"]
        opt["stablehlo-opt"]
        lsp["stablehlo-lsp-server"]
    end
    
    subgraph "Core Components"
        style interp fill:#f5f5f5,stroke:#333,stroke-width:1px
        style serial fill:#f5f5f5,stroke:#333,stroke-width:1px
        style passes fill:#f5f5f5,stroke:#333,stroke-width:1px
        style editor fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        interp["Reference Interpreter"]
        serial["Serialization/Deserialization"]
        passes["Optimization Passes"]
        editor["Editor Integration"]
    end
    
    translate --> interp
    translate --> serial
    opt --> passes
    lsp --> editor
    
    subgraph "Library Dependencies"
        style refLibs fill:#f5f5f5,stroke:#333,stroke-width:1px
        style dialects fill:#f5f5f5,stroke:#333,stroke-width:1px
        style mlirCore fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        refLibs["Reference Libraries"]
        dialects["StableHLO Dialects"]
        mlirCore["MLIR Infrastructure"]
    end
    
    interp --> refLibs
    serial --> dialects
    passes --> dialects
    passes --> mlirCore
    editor --> dialects
    editor --> mlirCore
```

Sources: [stablehlo/tools/CMakeLists.txt:41-91]()

## stablehlo-translate

The `stablehlo-translate` tool serves three main purposes:

1. **Interpreter**: Run StableHLO programs using the reference interpreter
2. **Serialization**: Convert StableHLO programs to portable artifacts (bytecode)
3. **Deserialization**: Convert portable artifacts back to StableHLO programs

### Usage and Options

```
stablehlo-translate <operation> [options] [input file]
```

The main operations are:
- `--interpret`: Run the StableHLO reference interpreter
- `--serialize`: Convert StableHLO to a portable artifact
- `--deserialize`: Convert a portable artifact to StableHLO

Common options:
- `--probe-output-dir=<dir>`: Directory for storing instrumented tensor values
- `--strip-debuginfo`: Strip debug info from operations
- `--print-stablehlo-version`: Print the StableHLO version when deserializing
- `--target=<version>`: Target version for serialization
- `--args=<args>`: Arguments to pass to the interpreter
- `--interpreter-print-dense`: Print interpreter results as dense attributes

### Implementation Details

```mermaid
graph TD
    subgraph "stablehlo-translate Tool Components"
        style main fill:#f5f5f5,stroke:#333,stroke-width:1px
        style interp fill:#f5f5f5,stroke:#333,stroke-width:1px
        style serial fill:#f5f5f5,stroke:#333,stroke-width:1px
        style deserial fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        main["StablehloTranslateMain.cpp"]
        interp["Interpreter Registration"]
        serial["Serialization Registration"]
        deserial["Deserialization Registration"]
    end
    
    main --> interp
    main --> serial
    main --> deserial
    
    subgraph "Interpreter Components"
        style api fill:#f5f5f5,stroke:#333,stroke-width:1px
        style ops fill:#f5f5f5,stroke:#333,stroke-width:1px
        style tensor fill:#f5f5f5,stroke:#333,stroke-width:1px
        style check fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        api["StablehloReferenceApi"]
        ops["Reference Operations"]
        tensor["Tensor Implementation"]
        check["Check Operations"]
    end
    
    interp --> api
    api --> ops
    api --> tensor
    api --> check
    
    subgraph "Serialization Components"
        style vhlo fill:#f5f5f5,stroke:#333,stroke-width:1px
        style bytecode fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        vhlo["VHLO Dialect"]
        bytecode["Bytecode Serialization"]
    end
    
    serial --> vhlo
    serial --> bytecode
    deserial --> vhlo
    deserial --> bytecode
```

Sources: [stablehlo/tools/StablehloTranslateMain.cpp:16-353](), [stablehlo/tools/CMakeLists.txt:47-73]()

The `stablehlo-translate` tool is implemented in [stablehlo/tools/StablehloTranslateMain.cpp](), which registers three main translation operations:

1. **Interpret Registration** (lines 267-304):
   ```cpp
   TranslateFromMLIRRegistration interpretRegistration(
       "interpret", "Interpreter for StableHLO",
       [](ModuleOp module, raw_ostream &os) -> LogicalResult { ... });
   ```
   
2. **Serialize Registration** (lines 306-325):
   ```cpp
   TranslateFromMLIRRegistration serializeRegistration(
       "serialize", "Serialize StableHLO program into a portable artifact",
       [](ModuleOp module, raw_ostream &os) -> LogicalResult { ... });
   ```
   
3. **Deserialize Registration** (lines 327-346):
   ```cpp
   TranslateToMLIRRegistration deserializeRegistration(
       "deserialize", "Deserialize a portable artifact into a StableHLO program",
       [](llvm::StringRef input, mlir::MLIRContext *context) { ... });
   ```

The interpreter relies on the reference implementation in the `stablehlo/reference/` directory, particularly the tensor implementation in [stablehlo/reference/Tensor.cpp]() and the operations in [stablehlo/reference/Ops.cpp]().

### Examples

#### Interpreting a StableHLO Program

```bash
stablehlo-translate --interpret program.mlir
```

This command runs the program through the reference interpreter and outputs the results.

#### Interpreting with Dense Output Format

```bash
stablehlo-translate --interpret --interpreter-print-dense program.mlir
```

This produces output in a dense tensor format:

```
dense<[1, 2, -3, -4]> : tensor<4xi8>
```

rather than the default format:

```
tensor<4xi8> {
  [1, 2, -3, -4]
}
```

#### Serializing and Deserializing

```bash
# Serialize to a portable artifact
stablehlo-translate --serialize input.mlir > program.mlir.bc

# Deserialize back to StableHLO
stablehlo-translate --deserialize program.mlir.bc > output.mlir
```

Sources: [stablehlo/tests/interpret/printing.mlir:1-126](), [stablehlo/tests/interpret/check.mlir:1-61]()

## stablehlo-opt

The `stablehlo-opt` tool is used to apply optimization and transformation passes to StableHLO programs. It's built on MLIR's optimization infrastructure but specialized for the StableHLO dialect.

### Usage and Options

```
stablehlo-opt [passes] [options] [input file]
```

The tool accepts standard MLIR optimization flags plus StableHLO-specific passes. Common passes include:

| Pass | Description |
|------|-------------|
| `-chlo-legalize-to-stablehlo` | Convert CHLO operations to StableHLO |
| `-shape-legalize-to-stablehlo` | Convert shape dialect operations to StableHLO |
| `-stablehlo-canonicalize-dynamism` | Convert dynamic operations to static when possible |
| `-stablehlo-legalize-to-vhlo` | Convert StableHLO to VHLO for serialization |
| `-vhlo-legalize-to-stablehlo` | Convert VHLO back to StableHLO |
| `-stablehlo-refine-shapes` | Refine shapes throughout a program |
| `-stablehlo-aggressive-simplification` | Apply aggressive simplification to StableHLO operations |

### Implementation Details

```mermaid
graph TD
    subgraph "stablehlo-opt Architecture"
        style main fill:#f5f5f5,stroke:#333,stroke-width:1px
        style passReg fill:#f5f5f5,stroke:#333,stroke-width:1px
        style dialectReg fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        main["StablehloOptMain.cpp"]
        passReg["Pass Registration"]
        dialectReg["Dialect Registration"]
    end
    
    main --> passReg
    main --> dialectReg
    
    subgraph "Pass Categories"
        style stdPasses fill:#f5f5f5,stroke:#333,stroke-width:1px
        style stablePasses fill:#f5f5f5,stroke:#333,stroke-width:1px
        style optPasses fill:#f5f5f5,stroke:#333,stroke-width:1px
        style linalgPasses fill:#f5f5f5,stroke:#333,stroke-width:1px
        style tosaPasses fill:#f5f5f5,stroke:#333,stroke-width:1px
        style interpPasses fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        stdPasses["Standard MLIR Passes"]
        stablePasses["StableHLO Core Passes"]
        optPasses["Optimization Passes"]
        linalgPasses["Linalg Conversion Passes"]
        tosaPasses["TOSA Conversion Passes"]
        interpPasses["Interpreter Passes"]
    end
    
    passReg --> stdPasses
    passReg --> stablePasses
    passReg --> optPasses
    passReg --> linalgPasses
    passReg --> tosaPasses
    passReg --> interpPasses
    
    subgraph "Dialects"
        style stdDialects fill:#f5f5f5,stroke:#333,stroke-width:1px
        style stableDialects fill:#f5f5f5,stroke:#333,stroke-width:1px
        style checkDialect fill:#f5f5f5,stroke:#333,stroke-width:1px
        style interpDialect fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        stdDialects["Standard MLIR Dialects"]
        stableDialects["StableHLO Dialects"]
        checkDialect["Check Dialect"]
        interpDialect["Interpreter Dialect"]
    end
    
    dialectReg --> stdDialects
    dialectReg --> stableDialects
    dialectReg --> checkDialect
    dialectReg --> interpDialect
```

Sources: [stablehlo/tools/StablehloOptMain.cpp:16-50](), [stablehlo/transforms/Passes.td:1-566](), [stablehlo/tools/CMakeLists.txt:23-46]()

The `stablehlo-opt` tool is implemented in [stablehlo/tools/StablehloOptMain.cpp](), which:

1. Registers all passes:
   ```cpp
   mlir::registerAllPasses();
   mlir::hlo::registerAllTestPasses();
   mlir::stablehlo::registerPassPipelines();
   // ...and more
   ```

2. Registers all dialects:
   ```cpp
   mlir::DialectRegistry registry;
   mlir::registerAllDialects(registry);
   mlir::registerAllExtensions(registry);
   mlir::stablehlo::registerAllDialects(registry);
   // ...and more
   ```

3. Initializes the MLIR optimization driver with the registered passes and dialects.

The available passes are defined in [stablehlo/transforms/Passes.td](), which specifies the behavior and options for each pass.

### Examples

#### Canonicalizing Dynamism

```bash
stablehlo-opt --stablehlo-canonicalize-dynamism input.mlir -o output.mlir
```

This converts dynamic operations to static ones when possible, for example:

```mlir
%c = stablehlo.constant dense<16> : tensor<1xi32>
%0 = stablehlo.dynamic_broadcast_in_dim %cst, %c, dims = [] : (tensor<f32>, tensor<1xi32>) -> tensor<16xf32>

# becomes

%0 = stablehlo.broadcast_in_dim %cst, dims = [] : (tensor<f32>) -> tensor<16xf32>
```

#### Converting Between Dialects

```bash
# Convert CHLO to StableHLO
stablehlo-opt --chlo-legalize-to-stablehlo input.mlir -o output.mlir

# Convert StableHLO to VHLO for serialization
stablehlo-opt --stablehlo-legalize-to-vhlo input.mlir -o output.mlir

# Convert VHLO back to StableHLO after deserialization
stablehlo-opt --vhlo-legalize-to-stablehlo input.mlir -o output.mlir
```

#### Applying Multiple Passes

```bash
stablehlo-opt --stablehlo-canonicalize-dynamism --stablehlo-refine-shapes input.mlir -o output.mlir
```

This applies both the dynamism canonicalization and shape refinement passes in sequence.

Sources: [docs/generated/stablehlo_passes.md:1-504]()

## stablehlo-lsp-server

The `stablehlo-lsp-server` tool implements a Language Server Protocol (LSP) server for StableHLO, enabling integration with text editors and IDEs.

### Usage

```
stablehlo-lsp-server [lsp options]
```

The tool accepts standard LSP server options, which vary depending on the client (editor) being used.

### Implementation Details

```mermaid
graph TD
    subgraph "stablehlo-lsp-server Architecture"
        style main fill:#f5f5f5,stroke:#333,stroke-width:1px
        style lspServer fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        main["StablehloLspServerMain.cpp"]
        lspServer["MLIR LSP Server"]
    end
    
    main --> lspServer
    
    subgraph "Registered Components"
        style stdDialects fill:#f5f5f5,stroke:#333,stroke-width:1px
        style stablehloDialects fill:#f5f5f5,stroke:#333,stroke-width:1px
        style extensions fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        stdDialects["Standard MLIR Dialects"]
        stablehloDialects["StableHLO Dialects"]
        extensions["MLIR Extensions"]
    end
    
    lspServer --> stdDialects
    lspServer --> stablehloDialects
    lspServer --> extensions
    
    subgraph "LSP Features"
        style hover fill:#f5f5f5,stroke:#333,stroke-width:1px
        style completion fill:#f5f5f5,stroke:#333,stroke-width:1px
        style diags fill:#f5f5f5,stroke:#333,stroke-width:1px
        style highlight fill:#f5f5f5,stroke:#333,stroke-width:1px
        
        hover["Hover Information"]
        completion["Code Completion"]
        diags["Diagnostics"]
        highlight["Syntax Highlighting"]
    end
    
    lspServer --> hover
    lspServer --> completion
    lspServer --> diags
    lspServer --> highlight
```

Sources: [stablehlo/tools/StablehloLspServerMain.cpp:1-29](), [stablehlo/tools/CMakeLists.txt:76-90]()

The `stablehlo-lsp-server` tool is implemented in [stablehlo/tools/StablehloLspServerMain.cpp](), which:

1. Registers all dialects and extensions:
   ```cpp
   mlir::DialectRegistry registry;
   mlir::registerAllDialects(registry);
   mlir::registerAllExtensions(registry);
   mlir::stablehlo::registerAllDialects(registry);
   ```

2. Initializes the MLIR LSP server with the registered dialects:
   ```cpp
   return mlir::failed(mlir::MlirLspServerMain(argc, argv, registry));
   ```

### Editor Integration

The LSP server can be integrated with various text editors that support the Language Server Protocol, such as:

- Visual Studio Code
- Vim/Neovim (with appropriate plugins)
- Emacs (with appropriate plugins)
- Other LSP-compatible editors

Integration typically requires:
1. Installing the `stablehlo-lsp-server` so it's available in your PATH
2. Configuring your editor to use the server for `.mlir` files, especially those containing StableHLO code
3. Setting up language-specific settings in your editor

## Building the Tools

The command-line tools are built as part of the normal StableHLO build process, using either CMake or Bazel:

### CMake Build

```bash
mkdir build && cd build
cmake -G Ninja ..
ninja stablehlo-translate stablehlo-opt stablehlo-lsp-server
```

The tool binaries will be placed in the `build/bin/` directory.

### Bazel Build

```bash
bazel build //stablehlo/tools:stablehlo-translate //stablehlo/tools:stablehlo-opt //stablehlo/tools:stablehlo-lsp-server
```

The tool binaries will be placed in the `bazel-bin/stablehlo/tools/` directory.

Sources: [stablehlo/tools/CMakeLists.txt:1-90](), [BUILD.bazel:1-1500]()