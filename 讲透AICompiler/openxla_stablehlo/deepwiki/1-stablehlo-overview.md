<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/stablehlo · page 1 StableHLO Overview · fetched 2026-11-17 -->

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

