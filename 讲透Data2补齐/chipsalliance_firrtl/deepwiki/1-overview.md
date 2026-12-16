<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/firrtl · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/configs/mergify_config.yml](.github/configs/mergify_config.yml)
- [.github/workflows/setup-oss-cad-suite/action.yml](.github/workflows/setup-oss-cad-suite/action.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)

</details>



FIRRTL (Flexible Intermediate Representation for RTL) is a compiler infrastructure that transforms hardware descriptions from high-level to lower-level representations suitable for hardware generation. This document provides an introduction to the FIRRTL compiler system, explaining its purpose, architecture, and how it fits into the hardware design ecosystem.

For detailed information about specific components, please refer to other sections of this documentation:
- For the FIRRTL IR structure, see [FIRRTL IR and Core Components](#2)
- For the compilation process, see [FIRRTL Compilation Pipeline](#3)
- For configuration via annotations, see [Annotation System](#4)

## What is FIRRTL?

FIRRTL is both a hardware intermediate representation (IR) language and a compiler framework. It was developed at UC Berkeley to facilitate the design of digital circuits by providing:

1. A clear, flexible intermediate representation for hardware
2. A transformation infrastructure to progressively lower abstraction levels
3. An extensible framework for custom optimizations and analyses
4. Multiple output formats (Verilog, SystemVerilog) for integration with existing hardware toolchains

FIRRTL serves as a crucial bridge between high-level hardware description languages like Chisel and lower-level implementation formats like Verilog.

Sources: [README.md]()

## System Architecture

The FIRRTL compiler follows a standard compiler architecture with specialized components for hardware design:

```mermaid
flowchart TD
    Source["FIRRTL Source"] --> Parser["Parser System"]
    Parser --> IR["FIRRTL IR"]
    IR --> Transforms["Transform Pipeline"]
    Transforms --> LoweredIR["Lowered FIRRTL IR"]
    LoweredIR --> Emitters["Emitters"]
    Emitters --> Output["Output Formats"]
    
    Output --> Verilog["Verilog"]
    Output --> SystemVerilog["SystemVerilog"]
    Output --> OtherFormats["Other Formats"]
    
    Annotations["Annotation System"] -->|"Configure"| Parser
    Annotations -->|"Control"| Transforms
    Annotations -->|"Direct"| Emitters
    
    subgraph "Core Components"
        IR
        Transforms
        Annotations
    end
```

Sources: [build.sbt:15-61](), [Makefile:8-31]()

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Parser | Converts FIRRTL source text into IR | Uses ANTLR4 grammar for parsing |
| IR (Intermediate Representation) | Core data structure representing circuits | Hierarchical structure of nodes |
| Transform Pipeline | Series of passes that modify and lower the IR | Organized in phases from high to low forms |
| Emitters | Convert the final IR to output formats | Support Verilog, SystemVerilog, etc. |
| Annotation System | Configure and customize the compilation process | Metadata that guides transformations |

Sources: [build.sbt:90-98](), [build.sc:107-192]()

## FIRRTL IR Structure

The FIRRTL IR represents hardware using a hierarchical structure of nodes. All elements derive from a common base class:

```mermaid
classDiagram
    FirrtlNode <|-- Circuit
    FirrtlNode <|-- DefModule
    FirrtlNode <|-- Statement
    FirrtlNode <|-- Expression
    FirrtlNode <|-- Type
    
    DefModule <|-- Module
    DefModule <|-- ExtModule
    
    Statement <|-- DefWire
    Statement <|-- DefRegister
    Statement <|-- DefMemory
    Statement <|-- Connect
    Statement <|-- Conditionally
    
    Expression <|-- Reference
    Expression <|-- SubField
    Expression <|-- Mux
    Expression <|-- DoPrim
    Expression <|-- Literal
    
    Type <|-- GroundType
    Type <|-- AggregateType
    
    GroundType <|-- UIntType
    GroundType <|-- SIntType
    GroundType <|-- ClockType
    
    AggregateType <|-- BundleType
    AggregateType <|-- VectorType
    
    class Circuit {
        "String name"
        "Seq[DefModule] modules"
        "String main"
    }
    
    class Module {
        "String name"
        "Seq[Port] ports"
        "Statement body"
    }
```

This class hierarchy enables the representation of complex hardware designs with various components, connections, and operations.

Sources: [build.sc:15-93]()

## Compilation Pipeline

The FIRRTL compilation process involves a series of transformations that progressively lower the abstraction level:

```mermaid
flowchart TD
    CircuitState["CircuitState"] --> HighForm["High FIRRTL Form"]
    HighForm --> ResolvedForm["Resolved Form"]
    ResolvedForm --> TypedForm["Typed Form"]
    TypedForm --> FlowForm["Flow-Resolved Form"]
    FlowForm --> WidthForm["Width-Inferred Form"]
    WidthForm --> PaddedForm["Padded Form"] 
    PaddedForm --> NoWhensForm["No Whens Form"]
    NoWhensForm --> FlatTypesForm["Flat Types Form"]
    FlatTypesForm --> OptimizedForm["Optimized Form"]
    OptimizedForm --> Output["Final Output"]
    
    subgraph "Key Transformations"
        ConstProp["Constant Propagation"]
        DeadCode["Dead Code Elimination"]
        Inline["Inline Instances"]
        MemRepl["Memory Replacement"]
        ZeroWidth["Zero Width Elimination"]
    end
    
    ConstProp --> OptimizedForm
    DeadCode --> OptimizedForm
    Inline --> ResolvedForm
    MemRepl --> FlatTypesForm
    ZeroWidth --> FlatTypesForm
```

Each transformation stage addresses specific aspects of the hardware design:

1. **High Form**: Initial parsed representation
2. **Resolved Form**: Resolves references and kinds
3. **Typed Form**: Infers and checks types
4. **Flow Form**: Resolves signal flows (source/sink)
5. **Width Form**: Determines bit widths for all expressions
6. **No Whens Form**: Eliminates conditional statements
7. **Flat Types Form**: Simplifies complex types
8. **Optimized Form**: Applies various optimizations

Sources: [build.sbt:63-90](), [.github/workflows/test.yml:1-132]()

## Annotation System

Annotations provide a powerful mechanism to configure and customize the FIRRTL compiler:

```mermaid
graph LR
    A["Annotations"] --> B["Types of Annotations"]
    B --> C["Transform Control"]
    B --> D["Circuit Metadata"]
    B --> E["Emit Instructions"]
    
    C --> C1["RunTransformAnnotation"]
    C --> C2["NoCircuitDedupAnnotation"]
    
    D --> D1["MemoryInitAnnotation"]
    D --> D2["DontTouchAnnotation"]
    
    E --> E1["EmitCircuitAnnotation"]
    E --> E2["EmitAllModulesAnnotation"]
    
    F["CircuitState"] --> G["RenameMap"]
    A --> F
    G --> H["Updated Annotations"]
```

Annotations serve several key purposes:
- Control which transformations are executed
- Provide metadata about circuit elements
- Guide the emission process
- Preserve information through transformations

Sources: [build.sbt:100-129]()

## Integration with Hardware Design Ecosystem

FIRRTL is a core component in the modern hardware design toolchain, particularly for open-source hardware development:

```mermaid
graph TD
    Chisel["Chisel HDL"] -->|"generates"| FIRRTL["FIRRTL IR"]
    OtherHDL["Other HDLs"] -->|"can target"| FIRRTL
    FIRRTL -->|"compiles to"| Verilog["Verilog"]
    FIRRTL -->|"compiles to"| SystemVerilog["SystemVerilog"]
    FIRRTL -->|"compiles to"| Other["Other Formats"]
    Verilog -->|"feeds into"| Synthesis["Synthesis Tools"]
    SystemVerilog -->|"feeds into"| Synthesis
    Synthesis -->|"produces"| Hardware["Hardware Implementation"]
```

FIRRTL can be leveraged in various ways:
- As a target for high-level hardware description languages (like Chisel)
- As a framework for implementing hardware optimizations
- As a compiler to generate industry-standard Verilog for implementation

Sources: [README.md:1-38]()

## Usage and Development

FIRRTL is built using Scala and can be used through:
- Command-line interface
- Programmatic API (for integration with other tools)
- SBT/Mill build tools for development

The project includes comprehensive testing infrastructure, including formal verification tools to ensure correctness of transformations.

Sources: [build.sbt:165-187](), [Makefile:22-39](), [.github/workflows/test.yml:66-95]()

## Status and Future Directions

As noted in the project's README, FIRRTL has been archived while development continues on CIRCT (Circuit IR Compilers and Tools), which is the next generation FIRRTL compiler based on LLVM. For current development, users are directed to:

- [CIRCT](https://github.com/llvm/circt) for the next-generation compiler
- [FIRRTL Spec](https://github.com/chipsalliance/firrtl-spec) for the language specification
- [Chisel](https://github.com/chipsalliance/chisel) for the high-level hardware construction language

Sources: [README.md:1-4]()

---

