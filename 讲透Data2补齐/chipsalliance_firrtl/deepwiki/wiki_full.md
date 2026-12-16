# Page: Overview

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

# Page: FIRRTL IR and Core Components

# FIRRTL IR and Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/Compiler.scala](src/main/scala/firrtl/Compiler.scala)
- [src/main/scala/firrtl/Emitter.scala](src/main/scala/firrtl/Emitter.scala)
- [src/main/scala/firrtl/Mappers.scala](src/main/scala/firrtl/Mappers.scala)
- [src/main/scala/firrtl/PrimOps.scala](src/main/scala/firrtl/PrimOps.scala)
- [src/main/scala/firrtl/Utils.scala](src/main/scala/firrtl/Utils.scala)
- [src/main/scala/firrtl/Visitor.scala](src/main/scala/firrtl/Visitor.scala)
- [src/main/scala/firrtl/WIR.scala](src/main/scala/firrtl/WIR.scala)
- [src/main/scala/firrtl/annotations/Annotation.scala](src/main/scala/firrtl/annotations/Annotation.scala)
- [src/main/scala/firrtl/annotations/AnnotationUtils.scala](src/main/scala/firrtl/annotations/AnnotationUtils.scala)
- [src/main/scala/firrtl/annotations/JsonProtocol.scala](src/main/scala/firrtl/annotations/JsonProtocol.scala)
- [src/main/scala/firrtl/ir/IR.scala](src/main/scala/firrtl/ir/IR.scala)
- [src/test/scala/firrtl/JsonProtocolSpec.scala](src/test/scala/firrtl/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/AnnotationTests.scala](src/test/scala/firrtlTests/AnnotationTests.scala)
- [src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala](src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala](src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala)

</details>



This page provides a high-level overview of the FIRRTL (Flexible Intermediate Representation for RTL) core data structures and compiler components. It explains the fundamental building blocks that make up the FIRRTL IR (Intermediate Representation) and the key components that enable circuit transformations and code generation.

For details on the FIRRTL compilation process, see [FIRRTL Compilation Pipeline](#3). For specifics about the FIRRTL IR structure, see [FIRRTL IR Structure](#2.1). For information about emitters that convert FIRRTL to target formats, see [Emitters](#2.3).

## FIRRTL IR Overview

The FIRRTL IR is a hierarchical data structure designed to represent digital circuits in an abstract and flexible way. It serves as the central data model that all transforms operate on during the compilation process.

```mermaid
classDiagram
    FirrtlNode <|-- Circuit
    FirrtlNode <|-- DefModule
    FirrtlNode <|-- Statement
    FirrtlNode <|-- Expression
    FirrtlNode <|-- Type
    FirrtlNode <|-- Info
    
    Circuit --* "1..*" DefModule
    
    DefModule <|-- Module
    DefModule <|-- ExtModule
    
    Module --* "0..*" Port
    Module --* "1" Statement
    
    Statement <|-- DefWire
    Statement <|-- DefRegister
    Statement <|-- DefNode
    Statement <|-- DefMemory
    Statement <|-- Connect
    Statement <|-- Block
    Statement <|-- Conditionally
    
    Expression <|-- Reference
    Expression <|-- SubField
    Expression <|-- SubIndex
    Expression <|-- SubAccess
    Expression <|-- Mux
    Expression <|-- DoPrim
    Expression <|-- Literal
    
    Type <|-- GroundType
    Type <|-- AggregateType
    
    GroundType <|-- UIntType
    GroundType <|-- SIntType
    GroundType <|-- ClockType
    GroundType <|-- ResetType
    
    AggregateType <|-- BundleType
    AggregateType <|-- VectorType
    
    class FirrtlNode {
        +serialize(): String
    }
    
    class Circuit {
        +String name
        +Seq[DefModule] modules
        +String main
    }
    
    class DefModule {
        +String name
        +Seq[Port] ports
    }
    
    class Module {
        +Statement body
    }
```

**FIRRTL IR Class Hierarchy**

Sources: [src/main/scala/firrtl/ir/IR.scala:15-879](). [src/main/scala/firrtl/WIR.scala:1-379]().

The FIRRTL IR is defined as a set of case classes in Scala that represent different parts of a circuit. The base class is `FirrtlNode`, from which all other IR elements inherit. The main components include:

- `Circuit`: The top-level container representing an entire FIRRTL circuit
- `DefModule`: Base class for module definitions
- `Statement`: Represents operations within modules
- `Expression`: Represents values or references
- `Type`: Describes types of hardware elements
- `Info`: Provides source information for debugging and tracking

## Core Components

FIRRTL's core components work together to parse, transform, and emit circuit descriptions. The following diagram shows the main components and their interactions:

```mermaid
flowchart TD
    Source["FIRRTL Source"] --> Parser[Parser/Visitor]
    Parser --> IR["FIRRTL IR"]
    IR --> Transform[Transform Pipeline]
    CircuitState -- "Contains" --> IR
    CircuitState -- "Contains" --> Annotations[Annotations]
    
    Transform --> NewCircuitState[New CircuitState]
    NewCircuitState -- "Contains" --> LoweredIR[Lowered FIRRTL IR]
    NewCircuitState -- "Contains" --> UpdatedAnnos[Updated Annotations]
    
    LoweredIR --> Emitters[Emitters]
    Emitters --> Output[Output Formats]
    
    subgraph "Core Components"
        Parser
        CircuitState
        Transform
        Emitters
        Annotations
    end
    
    subgraph "Output Formats"
        Verilog
        SystemVerilog
        HighFIRRTL["High FIRRTL"]
        LowFIRRTL["Low FIRRTL"]
        ProtoBuf
    end
```

**FIRRTL Compiler Core Components**

Sources: [src/main/scala/firrtl/Compiler.scala:20-581](), [src/main/scala/firrtl/Visitor.scala:1-540](), [src/main/scala/firrtl/Emitter.scala:1-264]().

### Parser and IR Creation

The FIRRTL parsing process uses the Visitor pattern to construct the IR from FIRRTL source text:

1. An ANTLR4 grammar is used to parse the textual FIRRTL representation
2. The `Visitor` class traverses the parse tree and builds the corresponding IR classes
3. The result is a `Circuit` instance representing the entire parsed circuit

```mermaid
flowchart LR
    Source["FIRRTL Source Text"] --> ANTLR4["ANTLR4 Parser"]
    ANTLR4 --> ParseTree["Parse Tree"]
    ParseTree --> Visitor["Visitor"]
    Visitor --> IR["FIRRTL IR Circuit"]
    
    subgraph "Visitor Methods"
        visitCircuit
        visitModule
        visitStatement
        visitExpression
        visitType
    end
    
    visitCircuit --> Circuit
    visitModule --> DefModule
    visitStatement --> Statement
    visitExpression --> Expression
    visitType --> Type
```

**FIRRTL Parsing Process**

Sources: [src/main/scala/firrtl/Visitor.scala:17-540]().

The `Visitor` class provides methods like `visitCircuit`, `visitModule`, `visitStmt`, and `visitExp` to convert parse tree nodes into their corresponding IR objects. Source information is tracked through `Info` objects to preserve debugging capabilities.

### CircuitState

The `CircuitState` class is a central data structure that holds the current state of a circuit during compilation:

```scala
case class CircuitState(
  circuit: Circuit,        // The current circuit IR
  form: CircuitForm,       // The current circuit form (e.g., HighForm, LowForm)
  annotations: AnnotationSeq, // Annotations
  renames: Option[RenameMap] // Tracks renamed circuit components
)
```

`CircuitState` encapsulates everything needed during a transformation, including the circuit itself, its current form, annotations, and a rename map for tracking component renames.

Sources: [src/main/scala/firrtl/Compiler.scala:37-99]().

### Transforms

Transforms are the fundamental units of work in the FIRRTL compiler. Each transform:

1. Takes a `CircuitState` as input
2. Performs a specific transformation on the circuit
3. Returns a new `CircuitState` with the transformed circuit and potentially updated annotations

```scala
trait Transform extends TransformLike[CircuitState] with DependencyAPI[Transform] {
  def name: String
  def execute(state: CircuitState): CircuitState
  def transform(state: CircuitState): CircuitState
}
```

Sources: [src/main/scala/firrtl/Compiler.scala:258-352]().

Transforms are combined into a pipeline that progressively lowers a circuit from high-level FIRRTL to lower-level representations, ultimately reaching a form that can be emitted as Verilog or another target format.

### Emitters

Emitters are special transforms that convert FIRRTL IR into output formats like Verilog:

```scala
trait Emitter extends Transform {
  def emit(state: CircuitState, writer: Writer): Unit
  def outputSuffix: String
}
```

Sources: [src/main/scala/firrtl/Emitter.scala:15-263]().

FIRRTL provides various emitters for different output formats:
- `ChirrtlEmitter`: Emits FIRRTL in its highest form
- `HighFirrtlEmitter` and `MiddleFirrtlEmitter`: Emit intermediate forms
- `LowFirrtlEmitter`: Emits the lowest form of FIRRTL
- `VerilogEmitter` and `SystemVerilogEmitter`: Emit Verilog and SystemVerilog

The output of emitters is captured in `EmittedComponent` objects, which can be either `EmittedCircuit` (entire circuit in one file) or `EmittedModule` (individual modules).

## Annotations

Annotations are a key mechanism for configuring and customizing the FIRRTL compiler:

```mermaid
flowchart TD
    Annotation[Base Annotation Trait] --> NoTargetAnnotation
    Annotation --> SingleTargetAnnotation
    Annotation --> MultiTargetAnnotation
    
    NoTargetAnnotation --> A1["EmitCircuitAnnotation"]
    NoTargetAnnotation --> A2["EmitAllModulesAnnotation"]
    NoTargetAnnotation --> A3["CustomDefaultRegisterEmission"]
    
    SingleTargetAnnotation --> B1["DontTouchAnnotation"]
    SingleTargetAnnotation --> B2["PinAnnotation"]
    
    Annotations -->|Passed to| Transform
    Transform -->|May modify| Annotations
    Transform -->|Creates| RenameMap
    RenameMap -->|Used to update| Annotations
```

**Annotation System**

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:1-171](), [src/main/scala/firrtl/annotations/JsonProtocol.scala:1-366]().

Annotations provide a way to:
- Configure transforms (enable/disable features)
- Attach metadata to circuit components
- Specify compiler outputs (what formats to emit)
- Customize behavior throughout the compilation process

The annotation system includes:
- Base `Annotation` trait that all annotations extend
- `NoTargetAnnotation` for compiler-wide settings
- `SingleTargetAnnotation` targeting a specific circuit component
- `MultiTargetAnnotation` targeting multiple components
- `RenameMap` for tracking component renames during transformations
- `JsonProtocol` for serializing and deserializing annotations to/from JSON

## Primitive Operations (PrimOps)

FIRRTL defines a set of primitive operations that represent fundamental hardware operations:

```scala
abstract class PrimOp extends FirrtlNode {
  def serialize: String
  def propagateType(e: DoPrim): Type
}
```

Examples of primitive operations include:
- Arithmetic operations (`Add`, `Sub`, `Mul`, `Div`)
- Logical operations (`And`, `Or`, `Xor`)
- Comparison operations (`Lt`, `Leq`, `Gt`, `Geq`, `Eq`, `Neq`)
- Bit manipulation (`Bits`, `Head`, `Tail`, `Shl`, `Shr`)
- Type conversions (`AsUInt`, `AsSInt`, `AsClock`)

Sources: [src/main/scala/firrtl/PrimOps.scala:11-841]().

Each PrimOp knows how to determine the result type of the operation based on its inputs, which is essential for type propagation during compilation.

## Working IR (WIR)

The Working IR (WIR) extends the base FIRRTL IR with additional classes and functionality needed during the compilation process:

- `Kind` for tracking what kind of hardware element references refer to (e.g., `WireKind`, `RegKind`, `PortKind`)
- `Flow` for tracking the flow of data (`SourceFlow`, `SinkFlow`, `DuplexFlow`)
- Additional expression types like `WRef`, `WSubField`, `WSubIndex`, `WSubAccess`
- `WDefInstance` for module instantiations
- Memory-related constructs like `CDefMemory` and `CDefMPort`

Sources: [src/main/scala/firrtl/WIR.scala:1-379]().

## Utilities and Mappers

FIRRTL provides various utility functions and mappers for working with the IR:

- `Utils`: Common utility functions for FIRRTL IR manipulation
- `Mappers`: Type-safe mappers for traversing and transforming IR nodes

The mapper system allows for concise and type-safe transformations of the IR:

```scala
// Example of mapping over expressions in a statement
stmt.map(expression => expression.mapExpr(transformExp))
```

Sources: [src/main/scala/firrtl/Utils.scala:1-879](), [src/main/scala/firrtl/Mappers.scala:1-142]().

These utilities and mappers make it easier to write transforms that manipulate the FIRRTL IR in a safe and predictable way.

---

# Page: FIRRTL IR Structure

# FIRRTL IR Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/antlr4/FIRRTL.g4](src/main/antlr4/FIRRTL.g4)
- [src/main/scala/firrtl/Emitter.scala](src/main/scala/firrtl/Emitter.scala)
- [src/main/scala/firrtl/Mappers.scala](src/main/scala/firrtl/Mappers.scala)
- [src/main/scala/firrtl/Parser.scala](src/main/scala/firrtl/Parser.scala)
- [src/main/scala/firrtl/PrimOps.scala](src/main/scala/firrtl/PrimOps.scala)
- [src/main/scala/firrtl/Utils.scala](src/main/scala/firrtl/Utils.scala)
- [src/main/scala/firrtl/Visitor.scala](src/main/scala/firrtl/Visitor.scala)
- [src/main/scala/firrtl/WIR.scala](src/main/scala/firrtl/WIR.scala)
- [src/main/scala/firrtl/ir/IR.scala](src/main/scala/firrtl/ir/IR.scala)
- [src/main/scala/firrtl/ir/Serializer.scala](src/main/scala/firrtl/ir/Serializer.scala)
- [src/main/scala/firrtl/parser/Listener.scala](src/main/scala/firrtl/parser/Listener.scala)
- [src/test/scala/firrtlTests/ParserSpec.scala](src/test/scala/firrtlTests/ParserSpec.scala)
- [src/test/scala/firrtlTests/SerializerSpec.scala](src/test/scala/firrtlTests/SerializerSpec.scala)

</details>



## Purpose and Scope

This document describes the structure of the FIRRTL Intermediate Representation (IR), which is the core data structure used within the FIRRTL compiler. The IR is a hierarchical representation of hardware designs that serves as the foundation for all compiler transformations. Understanding this structure is essential for anyone working with the FIRRTL compiler, writing custom transformations, or extending the compiler capabilities.

This page focuses specifically on the organization and relationships of the IR classes. For information about parsing FIRRTL source code into the IR, see [Parsers and Serializers](#2.2). For details about transformations of the IR during compilation, see [FIRRTL Compilation Pipeline](#3).

## IR Class Hierarchy

FIRRTL IR is organized as a tree structure of classes, all derived from the base trait `FirrtlNode`. The diagram below shows the primary class hierarchy:

```mermaid
classDiagram
    FirrtlNode <|-- Circuit
    FirrtlNode <|-- DefModule
    FirrtlNode <|-- Statement
    FirrtlNode <|-- Expression
    FirrtlNode <|-- Type
    FirrtlNode <|-- Width
    FirrtlNode <|-- Info
    
    DefModule <|-- Module
    DefModule <|-- ExtModule
    
    Statement <|-- DefWire
    Statement <|-- DefRegister
    Statement <|-- DefMemory
    Statement <|-- DefNode
    Statement <|-- Connect
    Statement <|-- Conditionally
    Statement <|-- Block
    
    Expression <|-- Reference
    Expression <|-- SubField
    Expression <|-- SubIndex
    Expression <|-- SubAccess
    Expression <|-- Mux
    Expression <|-- DoPrim
    Expression <|-- Literal
    
    Literal <|-- UIntLiteral
    Literal <|-- SIntLiteral
    Literal <|-- FixedLiteral
    
    Type <|-- GroundType
    Type <|-- AggregateType
    
    GroundType <|-- UIntType
    GroundType <|-- SIntType
    GroundType <|-- ClockType
    GroundType <|-- ResetType
    GroundType <|-- AsyncResetType
    GroundType <|-- AnalogType
    
    AggregateType <|-- BundleType
    AggregateType <|-- VectorType
    
    class FirrtlNode {
        +serialize(): String
    }
    
    class Circuit {
        +Info info
        +Seq[DefModule] modules
        +String main
    }
    
    class DefModule {
        +Info info
        +String name
        +Seq[Port] ports
    }
    
    class Module {
        +Statement body
    }
    
    class Statement {
        <<abstract>>
        +mapStmt()
        +mapExpr()
        +mapType()
        +foreachExpr()
        +foreachStmt()
    }
    
    class Expression {
        <<abstract>>
        +Type tpe
        +mapExpr()
        +mapType()
        +mapWidth()
        +foreachExpr()
        +foreachType()
    }
    
    class Type {
        <<abstract>>
        +mapType()
        +mapWidth()
    }
```

Sources: [src/main/scala/firrtl/ir/IR.scala:16-18](), [src/main/scala/firrtl/ir/IR.scala:319-427](), [src/main/scala/firrtl/ir/IR.scala:495-745]()

## Core IR Components

### Circuit

The `Circuit` class is the top-level container for a FIRRTL design. It holds:
- `info`: Source location information
- `modules`: A sequence of module definitions
- `main`: The name of the main (top-level) module

```mermaid
graph TD
    Circuit["Circuit"] --> |"contains"| Modules["Modules"]
    Circuit --> |"specifies"| Main["Main Module"]
    Modules --> |"can be"| RegularModule["Regular Module"]
    Modules --> |"can be"| ExternalModule["External Module"]
    RegularModule --> |"has"| Ports["Ports"]
    RegularModule --> |"has"| Body["Body (Statements)"]
    ExternalModule --> |"has"| ExtPorts["Ports"]
    ExternalModule --> |"has"| DefName["Defined Name"]
    ExternalModule --> |"can have"| Parameters["Parameters"]
    Body --> |"contains"| Statements["Statements"]
    Statements --> |"can refer to"| Expressions["Expressions"]
    Expressions --> |"have"| Types["Types"]
```

Sources: [src/main/scala/firrtl/ir/IR.scala:237-244]()

### Modules

FIRRTL supports two types of modules:

1. **Module**: Regular modules with ports and a body of statements
   ```scala
   case class Module(info: Info, name: String, ports: Seq[Port], body: Statement)
   ```

2. **ExtModule**: External modules (like Verilog modules) with ports but no body
   ```scala
   case class ExtModule(info: Info, name: String, ports: Seq[Port], defname: String, params: Seq[Param])
   ```

Each module contains ports, which define the module's interface:
```scala
case class Port(info: Info, name: String, direction: Direction, tpe: Type)
```

Sources: [src/main/scala/firrtl/ir/IR.scala:548-675]()

### Statements

Statements represent operations within a module. The most important statement subclasses include:

| Statement Class | Description | Example in FIRRTL |
|----------------|-------------|-------------------|
| `DefWire` | Declares a wire | `wire w: UInt<8>` |
| `DefRegister` | Declares a register | `reg r: UInt<8>, clock with: (reset => (reset, UInt(0)))` |
| `DefMemory` | Declares a memory | `mem m: {...}` |
| `DefNode` | Declares a node (constant) | `node n = add(a, b)` |
| `DefInstance` | Instantiates a module | `inst sub of Child` |
| `Connect` | Full connection | `w <= expr` |
| `PartialConnect` | Partial connection | `w <- expr` |
| `IsInvalid` | Invalidates a component | `w is invalid` |
| `Conditionally` | If-then-else | `when cond: ... else: ...` |
| `Block` | Groups statements | `{stmt1 stmt2 ...}` |
| `Stop` | Terminates simulation | `stop(clk, en, 0)` |
| `Print` | Prints during simulation | `printf(clk, en, "msg")` |

All statements provide `map` and `foreach` methods to traverse and transform their structure:

```scala
abstract class Statement extends FirrtlNode {
  def mapStmt(f: Statement => Statement): Statement
  def mapExpr(f: Expression => Expression): Statement
  def mapType(f: Type => Type): Statement
  // ...and more
  def foreachStmt(f: Statement => Unit): Unit
  def foreachExpr(f: Expression => Unit): Unit
  // ...and more
}
```

Sources: [src/main/scala/firrtl/ir/IR.scala:495-745]()

### Expressions

Expressions represent values and operations on values. The main categories are:

1. **References**:
   - `Reference`: Named reference (e.g., `w`)
   - `SubField`: Field access (e.g., `bundle.field`)
   - `SubIndex`: Static array access (e.g., `arr[0]`)
   - `SubAccess`: Dynamic array access (e.g., `arr[idx]`)

2. **Operations**:
   - `DoPrim`: Primitive operations (e.g., `add(a, b)`)
   - `Mux`: Conditional selection (e.g., `mux(cond, tval, fval)`)
   - `ValidIf`: Conditional validity (e.g., `validif(cond, value)`)

3. **Literals**:
   - `UIntLiteral`: Unsigned integer (e.g., `UInt<8>(42)`)
   - `SIntLiteral`: Signed integer (e.g., `SInt<8>(-5)`)
   - `FixedLiteral`: Fixed-point number

All expressions have a type and provide methods to traverse and transform their structure:

```scala
abstract class Expression extends FirrtlNode {
  def tpe: Type
  def mapExpr(f: Expression => Expression): Expression
  def mapType(f: Type => Type): Expression
  def mapWidth(f: Width => Width): Expression
  // ...and more
  def foreachExpr(f: Expression => Unit): Unit
  def foreachType(f: Type => Unit): Unit
  // ...and more
}
```

Sources: [src/main/scala/firrtl/ir/IR.scala:319-494](), [src/main/scala/firrtl/WIR.scala:56-75]()

### Types

FIRRTL has a rich type system with two main categories:

1. **Ground Types**: Basic types
   - `UIntType`: Unsigned integer (e.g., `UInt<8>`)
   - `SIntType`: Signed integer (e.g., `SInt<8>`)
   - `ClockType`: Clock signal (e.g., `Clock`)
   - `ResetType`: Reset signal (e.g., `Reset`)
   - `AsyncResetType`: Asynchronous reset (e.g., `AsyncReset`)
   - `AnalogType`: Bidirectional signal (e.g., `Analog<8>`)

2. **Aggregate Types**: Composite types
   - `BundleType`: Record with named fields (e.g., `{a: UInt<8>, b: SInt<8>}`)
   - `VectorType`: Array of elements (e.g., `UInt<8>[10]`)

Types may have associated bit widths:
- `IntWidth`: Specific width (e.g., `<8>`)
- `UnknownWidth`: Width to be inferred (e.g., no width specified)

```scala
abstract class Type extends FirrtlNode with UseSerializer {
  def mapType(f: Type => Type): Type
  def mapWidth(f: Width => Width): Type
}
```

Sources: [src/main/scala/firrtl/ir/IR.scala:743-952]()

### Source Info

FIRRTL IR includes source location information through the `Info` class:

- `NoInfo`: No source information
- `FileInfo`: Source file and line/column information (e.g., `@[File.scala 42:10]`)
- `MultiInfo`: Multiple pieces of source information

This information is used for error reporting and debugging:

```scala
abstract class Info extends FirrtlNode with UseSerializer {
  def ++(that: Info): Info
}
```

Sources: [src/main/scala/firrtl/ir/IR.scala:16-236]()

## Primitive Operations

FIRRTL includes many primitive operations defined in `PrimOps.scala`. These are used in `DoPrim` expressions:

| Category | Operations | Example in FIRRTL |
|----------|------------|-------------------|
| Arithmetic | `Add`, `Sub`, `Mul`, `Div`, `Rem` | `add(a, b)` |
| Comparison | `Lt`, `Leq`, `Gt`, `Geq`, `Eq`, `Neq` | `eq(a, b)` |
| Bitwise | `And`, `Or`, `Xor`, `Not` | `and(a, b)` |
| Shifts | `Shl`, `Shr`, `Dshl`, `Dshr` | `shl(a, 2)` |
| Type Conversion | `AsUInt`, `AsSInt`, `AsClock` | `asUInt(a)` |
| Bit Manipulation | `Cat`, `Bits`, `Head`, `Tail` | `bits(a, 7, 0)` |

Each primitive op implements type propagation rules to determine the result type:

```scala
abstract class PrimOp extends FirrtlNode {
  def serialize: String = this.toString
  def propagateType(e: DoPrim): Type
  // ...
}
```

Sources: [src/main/scala/firrtl/PrimOps.scala:11-597]()

## Example IR Structure

Below is an example showing how a simple FIRRTL program is represented as IR:

FIRRTL source:
```
circuit Example:
  module Example:
    input clock: Clock
    input reset: UInt<1>
    input in: UInt<8>
    output out: UInt<8>
    
    reg r: UInt<8>, clock with: (reset => (reset, UInt<8>(0)))
    node n = add(in, UInt<8>(1))
    when in > UInt<8>(5):
      r <= n
    else:
      r <= in
    out <= r
```

IR representation (simplified):
```scala
Circuit(
  info = NoInfo,
  modules = Seq(
    Module(
      info = NoInfo,
      name = "Example",
      ports = Seq(
        Port(NoInfo, "clock", Input, ClockType),
        Port(NoInfo, "reset", Input, UIntType(IntWidth(1))),
        Port(NoInfo, "in", Input, UIntType(IntWidth(8))),
        Port(NoInfo, "out", Output, UIntType(IntWidth(8)))
      ),
      body = Block(Seq(
        DefRegister(
          NoInfo,
          "r",
          UIntType(IntWidth(8)),
          Reference("clock", ClockType),
          Reference("reset", UIntType(IntWidth(1))),
          UIntLiteral(0, IntWidth(8))
        ),
        DefNode(
          NoInfo,
          "n",
          DoPrim(Add, Seq(
            Reference("in", UIntType(IntWidth(8))),
            UIntLiteral(1, IntWidth(8))
          ), Seq(), UIntType(IntWidth(9)))
        ),
        Conditionally(
          NoInfo,
          DoPrim(Gt, Seq(
            Reference("in", UIntType(IntWidth(8))),
            UIntLiteral(5, IntWidth(8))
          ), Seq(), UIntType(IntWidth(1))),
          Connect(
            NoInfo,
            Reference("r", UIntType(IntWidth(8))),
            Reference("n", UIntType(IntWidth(9)))
          ),
          Connect(
            NoInfo,
            Reference("r", UIntType(IntWidth(8))),
            Reference("in", UIntType(IntWidth(8)))
          )
        ),
        Connect(
          NoInfo,
          Reference("out", UIntType(IntWidth(8))),
          Reference("r", UIntType(IntWidth(8)))
        )
      ))
    )
  ),
  main = "Example"
)
```

Sources: [src/main/scala/firrtl/Parser.scala:72-136](), [src/main/scala/firrtl/Visitor.scala:17-538]()

## Traversing and Modifying the IR

FIRRTL provides several mechanisms for traversing and modifying the IR:

### Mappers

The `Mappers` object provides extension methods for mapping over different parts of the IR:

```scala
// Map over expressions in a statement
val newStmt = stmt.map { (expr: Expression) =>
  // Transform expression
  transformedExpr
}

// Map over types in an expression
val newExpr = expr.map { (tpe: Type) =>
  // Transform type
  transformedType
}
```

Examples:
```scala
// Double the width of all UInt types
def doubleWidth(t: Type): Type = t match {
  case UIntType(IntWidth(w)) => UIntType(IntWidth(w * 2))
  case other => other.mapType(doubleWidth)
}

// Apply the transformation to a statement
val transformed = stmt.map(doubleWidth)
```

Sources: [src/main/scala/firrtl/Mappers.scala:7-142]()

### Foreachers

Similar to mappers, "foreachers" allow traversing the IR without modifying it:

```scala
// Apply a function to each expression in a statement
stmt.foreachExpr { expr =>
  // Process expression
}

// Apply a function to each type in an expression
expr.foreachType { tpe =>
  // Process type
}
```

Example:
```scala
// Collect all references to registers
val regRefs = collection.mutable.Set.empty[String]
stmt.foreachExpr {
  case Reference(name, _, RegKind, _) => regRefs += name
  case _ => // Skip other expressions
}
```

Sources: [src/main/scala/firrtl/traversals/Foreachers.scala]()

## Serialization

The IR can be serialized back to FIRRTL text using the `Serializer`:

```scala
val str: String = Serializer.serialize(circuit)
```

Each IR node implements its own serialization logic:

```scala
// Example of serializing a UIntLiteral
case class UIntLiteral(value: BigInt, width: Width) extends Literal with UseSerializer {
  def tpe = UIntType(width)
  // ... methods ...
}

// The serializer handles it appropriately
private def s(node: Expression)(implicit b: StringBuilder, indent: Int): Unit = node match {
  // ... other cases ...
  case UIntLiteral(value, width) =>
    b ++= "UInt"; s(width); b ++= "(\"h"; b ++= value.toString(16); b ++= "\")"
  // ... more cases ...
}
```

Sources: [src/main/scala/firrtl/ir/Serializer.scala:1-543]()

## Parsing

The FIRRTL parser converts textual FIRRTL into the IR:

```scala
val circuit: Circuit = Parser.parse(firrtlText)
```

The parser uses ANTLR4 and a visitor pattern to construct the IR:

```scala
def parseCharStream(charStream: CharStream, infoMode: InfoMode): Circuit = {
  // Create parser and visitor
  val parser = {
    val lexer = new FIRRTLLexer(charStream)
    new FIRRTLParser(new CommonTokenStream(lexer))
  }
  val listener = new Listener(infoMode)
  
  // Parse and create circuit
  parser.addParseListener(listener)
  parser.circuit
  listener.getCircuit
}
```

Sources: [src/main/scala/firrtl/Parser.scala:24-70](), [src/main/scala/firrtl/Visitor.scala:17-538]()

## Conclusion

The FIRRTL IR is a hierarchical structure that represents hardware designs in the FIRRTL compiler. It consists of circuits, modules, statements, expressions, types, and other components, all derived from the `FirrtlNode` base trait. This structure provides a rich representation that can be traversed, transformed, and serialized during the compilation process.

Understanding the IR structure is essential for working with FIRRTL, writing custom transformations, and extending the compiler's capabilities.

---

# Page: Parsers and Serializers

# Parsers and Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/antlr4/FIRRTL.g4](src/main/antlr4/FIRRTL.g4)
- [src/main/scala/firrtl/Emitter.scala](src/main/scala/firrtl/Emitter.scala)
- [src/main/scala/firrtl/Mappers.scala](src/main/scala/firrtl/Mappers.scala)
- [src/main/scala/firrtl/Parser.scala](src/main/scala/firrtl/Parser.scala)
- [src/main/scala/firrtl/PrimOps.scala](src/main/scala/firrtl/PrimOps.scala)
- [src/main/scala/firrtl/Utils.scala](src/main/scala/firrtl/Utils.scala)
- [src/main/scala/firrtl/Visitor.scala](src/main/scala/firrtl/Visitor.scala)
- [src/main/scala/firrtl/WIR.scala](src/main/scala/firrtl/WIR.scala)
- [src/main/scala/firrtl/ir/IR.scala](src/main/scala/firrtl/ir/IR.scala)
- [src/main/scala/firrtl/ir/Serializer.scala](src/main/scala/firrtl/ir/Serializer.scala)
- [src/main/scala/firrtl/parser/Listener.scala](src/main/scala/firrtl/parser/Listener.scala)
- [src/test/scala/firrtlTests/ParserSpec.scala](src/test/scala/firrtlTests/ParserSpec.scala)
- [src/test/scala/firrtlTests/SerializerSpec.scala](src/test/scala/firrtlTests/SerializerSpec.scala)

</details>



This document describes the FIRRTL compiler's parsing and serialization subsystems, which are responsible for converting between textual FIRRTL representation and the internal Intermediate Representation (IR) data structures. For information about the IR structure itself, see [FIRRTL IR Structure](#2.1). For information about emission to target languages like Verilog, see [Emitters](#2.3).

## Overview

The FIRRTL compiler uses parsers to read source code and convert it into an internal representation, and serializers to convert the internal representation back into source code. These components enable reading FIRRTL source files, performing transformations on the IR data structure, and writing back to FIRRTL text format.

```mermaid
flowchart LR
    FIRRTL["FIRRTL Source Text"] --> Parser
    Parser --> IR["FIRRTL IR"]
    IR --> Transforms["Transform Pipeline"]
    IR --> Serializer
    Serializer --> FIRRTL
```

Sources: [src/main/scala/firrtl/Parser.scala](), [src/main/scala/firrtl/ir/Serializer.scala]()

## Parsing Process

The parsing process converts textual FIRRTL source code into the compiler's internal IR representation.

```mermaid
flowchart LR
    subgraph "Parsing Process"
        FIRRTL["FIRRTL Source"] --> Lexer["ANTLR4 Lexer"]
        Lexer --> Parser["ANTLR4 Parser"]
        Parser --> ParseTree["ANTLR Parse Tree"]
        ParseTree --> Visitor["FIRRTL Visitor"]
        Visitor --> IR["FIRRTL IR"]
    end
    
    InfoMode["InfoMode"] --> Visitor
```

Sources: [src/main/scala/firrtl/Parser.scala](), [src/main/scala/firrtl/Visitor.scala](), [src/main/antlr4/FIRRTL.g4]()

### ANTLR Grammar

FIRRTL uses ANTLR4 (ANother Tool for Language Recognition) to define its grammar and generate lexer and parser classes. The grammar is defined in [src/main/antlr4/FIRRTL.g4](), which specifies the syntax rules for the FIRRTL language.

Key grammar elements include:
- Circuit definitions
- Module and extmodule declarations
- Ports and parameters
- Statement types (wire, reg, mem, etc.)
- Expression syntax
- Type declarations

Sources: [src/main/antlr4/FIRRTL.g4]()

### Parser API

The `Parser` object provides several methods for parsing FIRRTL from different sources:

```mermaid
classDiagram
    class Parser {
        +parseFile(filename: String, infoMode: InfoMode): Circuit
        +parseString(text: String, infoMode: InfoMode): Circuit
        +parseCharStream(charStream: CharStream, infoMode: InfoMode): Circuit
        +parse(lines: Iterator[String], infoMode: InfoMode): Circuit
        +parse(text: String): Circuit
        +parseType(tpe: String): Type
        +parseExpression(expr: String): Expression
        +parseStatement(statement: String): Statement
        +parsePort(port: String): Port
        +parseDefModule(module: String): DefModule
        +parseInfo(info: String): Info
    }
```

Sources: [src/main/scala/firrtl/Parser.scala:26-150]()

### Visitor Pattern

After the ANTLR parser generates a parse tree, the `Visitor` class traverses the tree and constructs corresponding FIRRTL IR nodes. The visitor translates ANTLR's parse tree representation into the FIRRTL compiler's IR classes.

```mermaid
classDiagram
    class Visitor {
        -infoMode: InfoMode
        +visit(ctx: CircuitContext): Circuit
        +visitModule(ctx: ModuleContext): DefModule
        +visitPort(ctx: PortContext): Port
        +visitParameter(ctx: ParameterContext): Param
        +visitType(ctx: TypeContext): Type
        +visitField(ctx: FieldContext): Field
        +visitBlock(ctx: ModuleBlockContext): Statement
        +visitStmt(ctx: StmtContext): Statement
        +visitExp(ctx: ExpContext): Expression
        +visitInfo(ctx: Option[InfoContext], parentCtx: ParserRuleContext): Info
        -visitMem(ctx: StmtContext): Statement
    }
```

Sources: [src/main/scala/firrtl/Visitor.scala:17-539]()

### InfoMode

The `InfoMode` setting controls how source location information is handled during parsing:

```mermaid
flowchart TD
    InfoMode["InfoMode"] --> UseInfo["UseInfo: Use info as specified in source"]
    InfoMode --> IgnoreInfo["IgnoreInfo: Discard all info"]
    InfoMode --> GenInfo["GenInfo: Generate info from filename"]
    InfoMode --> AppendInfo["AppendInfo: Append filename to existing info"]
```

Sources: [src/main/scala/firrtl/Parser.scala:205-214]()

## Serialization Process

The serialization process converts FIRRTL IR back to textual form.

```mermaid
flowchart LR
    subgraph "Serialization Process"
        IR["FIRRTL IR"] --> Serializer
        Serializer --> Text["FIRRTL Text"]
    end
    
    subgraph "IR Node Types"
        Circuit["Circuit"]
        Module["Module/ExtModule"]
        Statement["Statement"]
        Expression["Expression"]
        Type["Type"]
        Width["Width"]
        Info["Info"]
    end
    
    Circuit --> Serializer
    Module --> Serializer
    Statement --> Serializer
    Expression --> Serializer
    Type --> Serializer
    Width --> Serializer
    Info --> Serializer
```

Sources: [src/main/scala/firrtl/ir/Serializer.scala:15-72]()

### Serializer API

The `Serializer` object provides methods to convert FIRRTL IR nodes back to their textual representation:

```mermaid
classDiagram
    class Serializer {
        +version: Version
        +serialize(node: FirrtlNode): String
        +serialize(node: FirrtlNode, indent: Int): String
        +lazily(node: FirrtlNode): Iterable[String]
        +lazily(node: FirrtlNode, indent: Int): Iterable[String]
        +serialize(con: Constraint): String
    }
```

Sources: [src/main/scala/firrtl/ir/Serializer.scala:15-79]()

### Serializer Implementation Details

The serializer handles different node types with specific serialization methods:

1. For simple nodes like `Expression`, `Type`, and `Width`, the serializer directly converts them to strings.

2. For complex nodes like `Statement`, `DefModule`, and `Circuit`, the serializer:
   - Handles indentation and newlines correctly
   - Supports lazy serialization for large circuits (to avoid memory problems)
   - Flattens nested control structures (like when statements)

The serializer also supports custom serialization for user-defined node types through the `serialize` method on `FirrtlNode`.

```mermaid
flowchart TD
    Serialize["serialize(node)"] --> NodeType{"Node Type?"}
    NodeType -->|"Simple (Expr, Type, etc.)"| Direct["Direct serialization"]
    NodeType -->|"Complex (Stmt, Module, Circuit)"| Complex["Complex serialization"]
    
    Complex --> Lazy["Lazy serialization?"]
    Lazy -->|"Yes"| LazyIt["Return iterable of strings"]
    Lazy -->|"No"| Eager["Eager serialization"]
    
    Eager --> Result["Concatenated String"]
    LazyIt --> Iterator["String Iterator"]
```

Sources: [src/main/scala/firrtl/ir/Serializer.scala:30-72](), [src/main/scala/firrtl/ir/Serializer.scala:127-251]()

### Custom Serialization

FIRRTL supports custom serialization for user-defined IR nodes through the `UseSerializer` trait. Any class extending this trait will use the `Serializer` for its string representation.

```mermaid
classDiagram
    FirrtlNode <|-- UseSerializer
    UseSerializer : +serialize(): String
```

Sources: [src/main/scala/firrtl/ir/IR.scala:21-23](), [src/test/scala/firrtlTests/SerializerSpec.scala:12-35]()

## Use Cases and Examples

### Parsing FIRRTL Source Text

```scala
// Parse from a string
val circuitString = """
circuit Top :
  module Top :
    input x : UInt<1>
    output y : UInt<1>
    y <= x
"""
val circuit = Parser.parse(circuitString)

// Parse from a file
val circuit = Parser.parseFile("path/to/file.fir", Parser.UseInfo)

// Parse specific components
val type = Parser.parseType("UInt<8>")
val expr = Parser.parseExpression("add(x, y)")
val stmt = Parser.parseStatement("wire w : UInt<8>")
```

Sources: [src/test/scala/firrtlTests/ParserSpec.scala:96-143]()

### Serializing IR to FIRRTL Text

```scala
// Serialize a circuit
val circuitString = Serializer.serialize(circuit)

// Serialize with indentation
val moduleString = Serializer.serialize(module, 2)  // 2 levels of indentation

// Lazy serialization (for large circuits)
val chunks: Iterable[String] = Serializer.lazily(circuit)
val circuitString = chunks.mkString
```

Sources: [src/test/scala/firrtlTests/SerializerSpec.scala:92-117]()

## Integration with Compiler Pipeline

The parser and serializer components are integral parts of the FIRRTL compiler pipeline:

```mermaid
flowchart LR
    FirrtlText["FIRRTL Text"] --> Parser
    Parser --> Circuit["Circuit IR"]
    Circuit --> Transformations["Transformation Pipeline"]
    Transformations --> TransformedCircuit["Transformed Circuit IR"]
    TransformedCircuit --> Serializer
    TransformedCircuit --> Emitters["Emitters"]
    Serializer --> OutputFirrtl["Output FIRRTL Text"]
    Emitters --> OutputFormats["Output Formats (Verilog, etc.)"]
```

Sources: [src/main/scala/firrtl/Parser.scala](), [src/main/scala/firrtl/ir/Serializer.scala](), [src/main/scala/firrtl/Emitter.scala]()

## Error Handling

Both the parser and serializer include error handling mechanisms:

1. **Parser Exceptions**:
   - `ParserException`: Base class for parser errors
   - `ParameterNotSpecifiedException`: Required parameter not found
   - `ParameterRedefinedException`: Parameter defined multiple times
   - `SyntaxErrorsException`: Generic syntax errors
   - `UnsupportedVersionException`: Unsupported FIRRTL version

2. **Serializer Error Handling**:
   - The serializer generally does not throw exceptions but may produce invalid FIRRTL if the IR is inconsistent

Sources: [src/main/scala/firrtl/Parser.scala:15-22](), [src/test/scala/firrtlTests/ParserSpec.scala:379-408]()

## Version Compatibility

The serializer maintains a version number to ensure compatibility:

```mermaid
classDiagram
    class Version {
        +major: Int
        +minor: Int
        +patch: Int
        +serialize(): String
        +incompatible(that: Version): Boolean
    }
```

When parsing a FIRRTL file with a version specified, the parser will check that the version is compatible with the current serializer version.

Sources: [src/main/scala/firrtl/ir/Serializer.scala:9-13](), [src/main/scala/firrtl/parser/Listener.scala:29-37](), [src/test/scala/firrtlTests/ParserSpec.scala:96-183]()

---

# Page: Emitters

# Emitters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/EmissionOption.scala](src/main/scala/firrtl/EmissionOption.scala)
- [src/main/scala/firrtl/Emitter.scala](src/main/scala/firrtl/Emitter.scala)
- [src/main/scala/firrtl/Mappers.scala](src/main/scala/firrtl/Mappers.scala)
- [src/main/scala/firrtl/PrimOps.scala](src/main/scala/firrtl/PrimOps.scala)
- [src/main/scala/firrtl/Utils.scala](src/main/scala/firrtl/Utils.scala)
- [src/main/scala/firrtl/Visitor.scala](src/main/scala/firrtl/Visitor.scala)
- [src/main/scala/firrtl/WIR.scala](src/main/scala/firrtl/WIR.scala)
- [src/main/scala/firrtl/annotations/MemoryInitAnnotation.scala](src/main/scala/firrtl/annotations/MemoryInitAnnotation.scala)
- [src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala](src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala)
- [src/main/scala/firrtl/ir/IR.scala](src/main/scala/firrtl/ir/IR.scala)
- [src/test/scala/firrtlTests/MemoryInitSpec.scala](src/test/scala/firrtlTests/MemoryInitSpec.scala)
- [src/test/scala/firrtlTests/VerilogEmitterTests.scala](src/test/scala/firrtlTests/VerilogEmitterTests.scala)

</details>



## Overview

Emitters are components in the FIRRTL compiler that handle the final stage of the compilation process, converting the intermediate representation (IR) to various output formats. They serve as the bridge between the transformed IR and the actual output files that can be used for synthesis, simulation, or further processing. This document covers the architecture, types, and usage of emitters in the FIRRTL compiler.

For information about the overall FIRRTL transformation process, see [FIRRTL Compilation Pipeline](#3). For details about the IR structure that emitters operate on, see [FIRRTL IR Structure](#2.1).

Sources: [src/main/scala/firrtl/Emitter.scala:1-264](). [src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala:1-80]()

## Emitter Architecture

Emitters in FIRRTL are implementations of the `Emitter` trait, which defines the core functionality necessary to generate output files from FIRRTL IR. The emitters work with the final form of the IR after all transformations have been applied.

```mermaid
classDiagram
    class Emitter {
        <<trait>>
        +emit(state: CircuitState, writer: Writer): Unit
    }
    
    class SeqTransform {
        <<trait>>
    }
    
    class FirrtlEmitter {
        <<class>>
    }
    
    class VerilogEmitter {
        <<class>>
        -outputSuffix: String = ".v"
        +getRenderer(module: Module): ModuleRenderer
    }
    
    class SystemVerilogEmitter {
        <<class>>
        -outputSuffix: String = ".sv"
    }
    
    class ChirrtlEmitter {
        <<class>>
        -outputSuffix: String = ".fir"
    }
    
    class HighFirrtlEmitter {
        <<class>>
        -outputSuffix: String = ".hi.fir"
    }
    
    class MiddleFirrtlEmitter {
        <<class>>
        -outputSuffix: String = ".mid.fir"
    }
    
    class LowFirrtlEmitter {
        <<class>>
        -outputSuffix: String = ".lo.fir"
    }
    
    class ProtoEmitter {
        <<class>>
        +outputSuffix: String = ".pb"
    }
    
    class Btor2Emitter {
        <<class>>
        -outputSuffix: String = ".btor2"
    }
    
    class SMTLibEmitter {
        <<class>>
        -outputSuffix: String = ".smt2"
    }
    
    class RtlilEmitter {
        <<class>>
        -outputSuffix: String = ".il"
    }
    
    Emitter <|-- FirrtlEmitter
    Emitter <|-- SeqTransform
    
    SeqTransform <|-- VerilogEmitter
    VerilogEmitter <|-- SystemVerilogEmitter
    
    FirrtlEmitter <|-- ChirrtlEmitter
    FirrtlEmitter <|-- HighFirrtlEmitter
    FirrtlEmitter <|-- MiddleFirrtlEmitter
    FirrtlEmitter <|-- LowFirrtlEmitter
    FirrtlEmitter <|-- ProtoEmitter
    
    Emitter <|-- Btor2Emitter
    Emitter <|-- SMTLibEmitter
    Emitter <|-- RtlilEmitter
```

The base `Emitter` trait requires implementing the `emit` method, which takes a `CircuitState` (containing the IR) and a `Writer` to output the generated code. Each specific emitter implementation contains the logic to transform FIRRTL IR constructs into the corresponding target language constructs.

Sources: [src/main/scala/firrtl/Emitter.scala:15-28](), [src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala:78-98]()

## Types of Emitters

FIRRTL supports various emitters that can produce different output formats:

### FIRRTL Emitters

These emitters output FIRRTL at different levels of abstraction:

- **ChirrtlEmitter**: Emits CHIRRTL (Chisel IR), the highest level of abstraction
- **MinimumHighFirrtlEmitter**: Emits a minimal version of High FIRRTL
- **HighFirrtlEmitter**: Emits High FIRRTL
- **MiddleFirrtlEmitter**: Emits Middle FIRRTL
- **LowFirrtlEmitter**: Emits Low FIRRTL
- **LowFirrtlOptimizedEmitter**: Emits optimized Low FIRRTL

### Verilog-Based Emitters

- **VerilogEmitter**: Emits standard Verilog
- **SystemVerilogEmitter**: Emits SystemVerilog with additional features

### Specialized Emitters

- **Btor2Emitter**: Emits the BTOR2 format used by formal verification tools
- **SMTLibEmitter**: Emits SMTLib format for SMT solvers
- **RtlilEmitter**: Emits RTLIL format used by Yosys

### Protocol Buffer Emitters

- **ProtoEmitter**: Emits FIRRTL in Protocol Buffer format at different levels

Sources: [src/main/scala/firrtl/Emitter.scala:27-106](), [src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala:78-80]()

## Emission Process

The emission process converts FIRRTL IR into the target format. This diagram illustrates how emitters fit into the overall FIRRTL compilation flow:

```mermaid
flowchart TD
    A["FIRRTL Source"] --> B["Parser"]
    B --> C["FIRRTL IR"]
    C --> D["Transform Pipeline"]
    D --> E["Lowered FIRRTL IR"]
    E --> F["Emitters"]
    F --> G1["Verilog (.v)"]
    F --> G2["SystemVerilog (.sv)"]
    F --> G3["FIRRTL (.fir)"]
    F --> G4["Protocol Buffer (.pb)"]
    F --> G5["Other Formats"]
    
    H["Annotations"] --> |"Control"| F
    
    subgraph "Emission Process"
        F --> I["1. Process Circuit IR"]
        I --> J["2. Generate Target Code"]
        J --> K["3. Write to Output File"]
    end
```

The emission process typically involves:

1. **Traversing the IR circuit**: Walking through the module hierarchy, statements, and expressions
2. **Converting IR constructs**: Translating each FIRRTL construct to the equivalent in the target language
3. **Handling complex elements**: Special handling for memories, registers, and module instantiations
4. **Applying annotations**: Modifying the output based on emission annotations

Sources: [src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala:139-223](), [src/main/scala/firrtl/Utils.scala:787-857]()

## Emission Annotations

Emission is controlled through annotations in FIRRTL. These annotations specify which emitter to use and how to emit the circuit.

```mermaid
classDiagram
    class EmitAnnotation {
        <<trait>>
        +emitter: Class[_ <: Emitter]
    }
    
    class EmitCircuitAnnotation {
        <<class>>
        +emitter: Class[_ <: Emitter]
    }
    
    class EmitAllModulesAnnotation {
        <<class>>
        +emitter: Class[_ <: Emitter]
    }
    
    class EmittedComponent {
        <<abstract class>>
        +name: String
        +value: String
        +outputSuffix: String
    }
    
    class EmittedCircuit {
        <<abstract class>>
    }
    
    class EmittedModule {
        <<abstract class>>
    }
    
    class EmittedAnnotation {
        <<trait>>
        +value: EmittedComponent
        +baseFileName(): String
    }
    
    class CustomFileEmission {
        <<trait>>
        +getBytes: Array[Byte]
        +baseFileName(): String
    }
    
    EmitAnnotation <|-- EmitCircuitAnnotation
    EmitAnnotation <|-- EmitAllModulesAnnotation
    
    EmittedComponent <|-- EmittedCircuit
    EmittedComponent <|-- EmittedModule
    
    EmittedAnnotation o-- EmittedComponent
    EmittedAnnotation <|-- CustomFileEmission
```

### Key Emission Annotations

1. **EmitCircuitAnnotation**: Emits the entire circuit to a single file
   - Command-line option: `--emit-circuit <format>`

2. **EmitAllModulesAnnotation**: Emits each module to a separate file
   - Command-line option: `--emit-modules <format>`

3. **EmittedAnnotation**: Used by emitters to return the emitted code

4. **CustomFileEmission**: Base trait for annotations that emit to custom files

Sources: [src/main/scala/firrtl/Emitter.scala:18-213]()

## Memory Initialization and Customization

FIRRTL provides several annotations for customizing memory initialization in the emitted code:

```mermaid
classDiagram
    class MemoryEmissionOption {
        <<trait>>
        +initValue: MemoryInitValue
    }
    
    class MemoryInitValue {
        <<trait>>
    }
    
    class MemoryInitAnnotation {
        <<trait>>
        +target: ReferenceTarget
        +isRandomInit: Boolean
    }
    
    class MemoryRandomInitAnnotation {
        <<class>>
        +target: ReferenceTarget
    }
    
    class MemoryScalarInitAnnotation {
        <<class>>
        +target: ReferenceTarget
        +value: BigInt
    }
    
    class MemoryArrayInitAnnotation {
        <<class>>
        +target: ReferenceTarget
        +values: Seq[BigInt]
    }
    
    class MemoryFileInlineAnnotation {
        <<class>>
        +target: ReferenceTarget
        +filename: String
        +hexOrBinary: FileType
    }
    
    class MemorySynthInit {
        <<object>>
    }
    
    class MemoryNoSynthInit {
        <<object>>
    }
    
    MemoryEmissionOption <|-- MemoryInitAnnotation
    MemoryInitAnnotation <|-- MemoryRandomInitAnnotation
    MemoryInitAnnotation <|-- MemoryScalarInitAnnotation
    MemoryInitAnnotation <|-- MemoryArrayInitAnnotation
    MemoryInitAnnotation <|-- MemoryFileInlineAnnotation
```

### Memory Initialization Options

1. **MemoryRandomInitAnnotation**: Randomly initialize memory (default behavior)
2. **MemoryScalarInitAnnotation**: Initialize all memory entries with the same value
3. **MemoryArrayInitAnnotation**: Initialize memory with specific values
4. **MemoryFileInlineAnnotation**: Initialize memory from a file using `$readmemh` or `$readmemb`

### Synthesis Control

1. **MemorySynthInit**: Forces memory initialization to be included in synthesis
2. **MemoryNoSynthInit**: Ensures memory initialization is only included in simulation

Sources: [src/main/scala/firrtl/annotations/MemoryInitAnnotation.scala:1-74](), [src/main/scala/firrtl/EmissionOption.scala:1-77](), [src/test/scala/firrtlTests/MemoryInitSpec.scala:1-247]()

## Register Initialization Customization

Similar to memories, FIRRTL also provides options for customizing register initialization:

```mermaid
flowchart TD
    A["Register"] -->|"Default"| B["Random Init in ifndef SYNTHESIS"]
    A -->|"CustomDefaultRegisterEmission"| C["Custom Initialization"]
    C -->|"useInitAsPreset=true"| D["Use Reset Value as Preset"]
    C -->|"disableRandomization=true"| E["Disable Random Initialization"]
```

The `CustomDefaultRegisterEmission` annotation controls:
- Whether to use the reset value as a preset
- Whether to disable random initialization of registers

Sources: [src/main/scala/firrtl/EmissionOption.scala:14-19](), [src/main/scala/firrtl/Emitter.scala:197-210]()

## Example Usage

### Emitting Verilog from the Command Line

```
firrtl --input-file circuit.fir --emit-circuit verilog
```

### Using Annotations for Memory Initialization

```scala
// Initialize memory 'm' with zeros
val memRef = CircuitTarget("MyCircuit").module("MyModule").ref("m")
val annotations = Seq(MemoryScalarInitAnnotation(memRef, 0))
```

### Emitting a Specific Module to a File

```scala
val annotations = Seq(
  EmitAllModulesAnnotation(classOf[VerilogEmitter])
)
```

Sources: [src/main/scala/firrtl/Emitter.scala:26-159](), [src/test/scala/firrtlTests/MemoryInitSpec.scala:52-77]()

## Integration with FIRRTL Compiler

Emitters integrate with the FIRRTL compiler through the `FirrtlCompiler` class, which executes a series of transforms followed by an emitter. The emitter is determined by annotations provided to the compiler.

```mermaid
flowchart TD
    A["FirrtlCompiler"] --> B["Execute Transforms"]
    B --> C["Lower IR to Target Form"]
    C --> D["Determine Emitter from Annotations"]
    D --> E["Execute Emitter"]
    E --> F["Generate Output Files"]
    
    G["EmitCircuitAnnotation\nEmitAllModulesAnnotation"] -->|"Control"| D
```

The choice of emitter determines the final output format and also affects what prerequisites must be run before the emitter can operate. For example, the Verilog emitter requires the IR to be in Low Form, while the HighFirrtlEmitter only requires the IR to be in High Form.

Sources: [src/main/scala/firrtl/backends/verilog/VerilogEmitter.scala:84-86]()

---

# Page: FIRRTL Compilation Pipeline

# FIRRTL Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/Compiler.scala](src/main/scala/firrtl/Compiler.scala)
- [src/main/scala/firrtl/LoweringCompilers.scala](src/main/scala/firrtl/LoweringCompilers.scala)
- [src/main/scala/firrtl/annotations/Annotation.scala](src/main/scala/firrtl/annotations/Annotation.scala)
- [src/main/scala/firrtl/annotations/AnnotationUtils.scala](src/main/scala/firrtl/annotations/AnnotationUtils.scala)
- [src/main/scala/firrtl/annotations/JsonProtocol.scala](src/main/scala/firrtl/annotations/JsonProtocol.scala)
- [src/test/scala/firrtl/JsonProtocolSpec.scala](src/test/scala/firrtl/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/AnnotationTests.scala](src/test/scala/firrtlTests/AnnotationTests.scala)
- [src/test/scala/firrtlTests/AttachSpec.scala](src/test/scala/firrtlTests/AttachSpec.scala)
- [src/test/scala/firrtlTests/CompilerTests.scala](src/test/scala/firrtlTests/CompilerTests.scala)
- [src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala](src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala](src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala)

</details>



The FIRRTL Compilation Pipeline is the core transformation process that converts a FIRRTL circuit through various lowering steps until it reaches its target form. This document explains the architecture and operation of the compilation pipeline, including circuit states, transformation passes, and how the system orchestrates these components to generate output formats like Verilog. For information about specific transformations applied during compilation, see [Lowering Transformations](#3.2) and for details about the FIRRTL IR structure upon which the pipeline operates, see [FIRRTL IR Structure](#2.1).

## Compilation Pipeline Architecture

The FIRRTL compilation pipeline consists of a series of transformations that progressively lower a circuit from higher forms (more abstract) to lower forms (more concrete). This process is managed by compiler implementations that orchestrate the transformation sequence.

### Pipeline Overview

```mermaid
flowchart TD
    Circuit["FIRRTL Circuit"] --> |"Create Initial"| CircuitState
    CircuitState --> Transform1["Transform 1"]
    Transform1 --> |"Updated Circuit & Annotations"| CircuitState2["CircuitState"]
    CircuitState2 --> Transform2["Transform 2"]
    Transform2 --> |"Updated Circuit & Annotations"| CircuitState3["CircuitState"]
    CircuitState3 --> TransformN["Transform N"]
    TransformN --> |"Updated Circuit & Annotations"| FinalState["Final CircuitState"]
    FinalState --> |"Emitter Transform"| Output["Output Format (Verilog, etc.)"]
    
    Annotations --> |"Configure"| CircuitState
    RenameMap --> |"Track Changes"| CircuitState2
    RenameMap --> |"Track Changes"| CircuitState3
```

Sources: [src/main/scala/firrtl/Compiler.scala:21-94](https://github.com/chipsalliance/firrtl), [src/main/scala/firrtl/Compiler.scala:257-351]()

## Circuit State

The `CircuitState` class is the fundamental unit passed between transformations in the pipeline. It encapsulates all the necessary information about the circuit at each stage of compilation.

```mermaid
classDiagram
    class CircuitState {
        +Circuit circuit
        +CircuitForm form
        +AnnotationSeq annotations
        +Option[RenameMap] renames
        +emittedComponents()
        +resolvePaths()
        +getAnnotationsOf()
    }
    
    CircuitState "1" --> "1" Circuit: contains
    CircuitState "1" --> "1" CircuitForm: has form
    CircuitState "1" --> "*" Annotation: has annotations
    CircuitState "1" --> "0..1" RenameMap: tracks renames
```

Sources: [src/main/scala/firrtl/Compiler.scala:28-99]()

The `CircuitState` contains:
- The current FIRRTL circuit being processed
- The current form of the circuit (High, Mid, Low)
- Annotations that provide metadata and configuration
- A `RenameMap` that tracks how circuit components have been renamed during transformations

## Circuit Forms

FIRRTL defines several circuit forms representing different levels of abstraction:

```mermaid
flowchart LR
    ChirrtlForm["ChirrtlForm (Highest)"] --> HighForm
    HighForm --> MidForm
    MidForm --> LowForm["LowForm (Lowest)"]
    
    subgraph "Form Characteristics"
        HighForm["HighForm
        * Original FIRRTL spec
        * Complex types allowed"]
        
        MidForm["MidForm
        * Explicit widths
        * Single connection per element
        * No whens"]
        
        LowForm["LowForm
        * No aggregate types
        * Explicit truncations
        * Ready for emission"]
    end
```

Sources: [src/main/scala/firrtl/Compiler.scala:101-210](), [src/main/scala/firrtl/LoweringCompilers.scala:11-81]()

The circuit forms represent an ordering from high to low:

| Form | Description | Output Suffix |
|------|-------------|---------------|
| ChirrtlForm | The form emitted by Chisel, includes memory constructs like `cmem`, `smem`, and `mport` | .fir |
| HighForm | The standard FIRRTL as specified in the FIRRTL paper | .hi.fir |
| MidForm | Lower form with explicit widths, no whens, and single connections | .mid.fir |
| LowForm | Lowest form with no aggregate types and explicit truncations | .lo.fir |

## Transforms

Transforms are the workhorses of the FIRRTL compiler. Each transform takes a `CircuitState` as input and produces a new `CircuitState` as output, potentially modifying the circuit, annotations, or both.

```mermaid
classDiagram
    class Transform {
        <<trait>>
        +String name
        #execute(state: CircuitState): CircuitState
        +runTransform(state: CircuitState): CircuitState
        +transform(state: CircuitState): CircuitState
        +prepare(state: CircuitState): CircuitState
        +invalidates(a: Transform): Boolean
    }
    
    class SeqTransform {
        +transforms: Seq[Transform]
        +execute(state: CircuitState): CircuitState
    }
    
    Transform <|-- SeqTransform
```

Sources: [src/main/scala/firrtl/Compiler.scala:257-387]()

Each transform has:
- Input and output circuit forms
- Dependencies on other transforms
- Logic to transform the circuit
- Ability to propagate and modify annotations

The `runTransform` method handles annotation propagation via `RenameMap`:

```mermaid
flowchart TD
    Input["Input CircuitState"] --> Prepare["prepare()"]
    Prepare --> Execute["execute()"]
    Execute --> |"CircuitState with updated circuit"| Propagate["Transform.remapAnnotations()"]
    Propagate --> |"CircuitState with updated annotations"| Output["Output CircuitState"]
```

Sources: [src/main/scala/firrtl/Compiler.scala:341-351](), [src/main/scala/firrtl/Compiler.scala:214-254]()

## Compiler Orchestration

The `Compiler` trait orchestrates the transformation process by running a sequence of transforms in order.

```mermaid
classDiagram
    class Compiler {
        <<trait>>
        +Emitter emitter
        +Seq[Transform] transforms
        +execute(state: CircuitState): CircuitState
        +compile(state: CircuitState, writer: Writer, customTransforms: Seq[Transform]): CircuitState
        +compileAndEmit(state: CircuitState, customTransforms: Seq[Transform]): CircuitState
    }
    
    class VerilogCompiler {
        +VerilogEmitter emitter
        +Seq[Transform] transforms
    }
    
    class HighFirrtlCompiler {
        +HighFirrtlEmitter emitter
        +Seq[Transform] transforms
    }
    
    class MiddleFirrtlCompiler {
        +MiddleFirrtlEmitter emitter
        +Seq[Transform] transforms
    }
    
    class LowFirrtlCompiler {
        +LowFirrtlEmitter emitter
        +Seq[Transform] transforms
    }
    
    Compiler <|-- VerilogCompiler
    Compiler <|-- HighFirrtlCompiler
    Compiler <|-- MiddleFirrtlCompiler
    Compiler <|-- LowFirrtlCompiler
```

Sources: [src/main/scala/firrtl/Compiler.scala:496-581](), [src/main/scala/firrtl/LoweringCompilers.scala:108-180]()

The FIRRTL codebase provides several compilers that target different output forms:

| Compiler | Target Form | Primary Use Case |
|----------|-------------|------------------|
| HighFirrtlCompiler | HighForm | Generating High FIRRTL output |
| MiddleFirrtlCompiler | MidForm | Generating Mid FIRRTL output |
| LowFirrtlCompiler | LowForm | Generating Low FIRRTL output |
| VerilogCompiler | LowForm + Optimizations | Generating Verilog output |
| SystemVerilogCompiler | LowForm + Optimizations | Generating SystemVerilog output |

Each compiler implementation specifies:
1. The sequence of transforms to run
2. The emitter to use for generating output

For example, the `VerilogCompiler` uses the `LowFormOptimized` form and the `VerilogEmitter`:

```
class VerilogCompiler extends Compiler {
  val emitter = new VerilogEmitter
  def transforms: Seq[Transform] = Forms.LowFormOptimized.map(_.getObject())
}
```

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:153-161]()

## Transformation Sequence

The compilation process involves a specific sequence of transforms to lower a circuit from its initial form to the target form:

```mermaid
flowchart TD
    ChirrtlForm["ChirrtlForm"] --> |"ChirrtlToHighFirrtl"| HighForm["HighForm"]
    HighForm --> |"ResolveKinds/InferTypes/ResolveFlows"| ResolvedForm["Resolved High Form"]
    ResolvedForm --> |"DedupModules"| DedupedForm["Deduped High Form"]
    DedupedForm --> |"HighFirrtlToMiddleFirrtl"| MidForm["MidForm"]
    MidForm --> |"MiddleFirrtlToLowFirrtl"| LowForm["LowForm"]
    LowForm --> |"LowFirrtlOptimization"| OptimizedForm["Optimized Low Form"]
    OptimizedForm --> |"Emitter"| Output["Output Code"]
    
    subgraph "High to Mid Transformations"
        direction LR
        H2M1["ExpandConnects"]
        H2M2["RemoveAccesses"]
        H2M3["RemoveWhen"]
        H2M4["CheckInitialization"]
    end
    
    subgraph "Mid to Low Transformations"
        direction LR
        M2L1["LowerTypes"]
        M2L2["ResolveKinds"]
        M2L3["InferWidths"]
    end
    
    subgraph "Optimizations"
        direction LR
        OPT1["CommonSubexpressionElimination"]
        OPT2["ConstantPropagation"]
        OPT3["DeadCodeElimination"]
    end
    
    HighFirrtlToMiddleFirrtl -.-> H2M1
    MiddleFirrtlToLowFirrtl -.-> M2L1
    LowFirrtlOptimization -.-> OPT1
```

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:18-106](), [src/main/scala/firrtl/Compiler.scala:414-435]()

## Annotation Handling During Compilation

Annotations are a crucial part of the FIRRTL compilation pipeline. They provide metadata, configuration options, and carry information between transforms.

```mermaid
flowchart LR
    Annotation["Annotation"] --> |"update(RenameMap)"| NewAnnotations["Updated Annotations"]
    
    subgraph "Annotation Types"
        direction TB
        NoTargetAnno["NoTargetAnnotation"]
        SingleTargetAnno["SingleTargetAnnotation"]
        MultiTargetAnno["MultiTargetAnnotation"]
    end
    
    Annotation --- NoTargetAnno
    Annotation --- SingleTargetAnno
    Annotation --- MultiTargetAnno
    
    subgraph "During Transformation"
        direction TB
        Transform["Transform"]
        RenameMap["RenameMap"]
        CircuitState["CircuitState"]
    end
    
    Transform --> |"creates"| RenameMap
    CircuitState --> |"contains"| Annotation
    Transform --> |"updates"| CircuitState
    RenameMap --> |"used to update"| Annotation
```

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:14-168](), [src/main/scala/firrtl/Compiler.scala:214-254]()

As transforms modify the circuit, they must also update annotations to reflect those changes. This happens through:

1. The `RenameMap` class, which tracks how components have been renamed
2. The `update` method on annotations, which uses the `RenameMap` to create new annotations
3. The `propagateAnnotations` method, which applies the `RenameMap` to all annotations

The `Transform.remapAnnotations` method ensures that annotations are properly updated after each transform:

```
def remapAnnotations(after: CircuitState, logger: Logger): CircuitState = {
  val remappedAnnotations = propagateAnnotations(after.annotations, after.renames)
  CircuitState(after.circuit, after.form, remappedAnnotations, None)
}
```

Sources: [src/main/scala/firrtl/Compiler.scala:215-224]()

## CircuitState Lifecycle

The `CircuitState` follows a specific lifecycle through the compilation pipeline:

```mermaid
stateDiagram-v2
    [*] --> InitialState: Parse FIRRTL
    InitialState --> PreparedState: prepare()
    PreparedState --> TransformedState: execute()
    TransformedState --> AnnotationsRemapped: remapAnnotations()
    AnnotationsRemapped --> NextTransform: Next Transform
    NextTransform --> PreparedState: prepare()
    AnnotationsRemapped --> FinalState: Final Transform Complete
    FinalState --> [*]: Emit Output
```

Sources: [src/main/scala/firrtl/Compiler.scala:348-350](), [src/main/scala/firrtl/Compiler.scala:37-73]()

During this process:
1. The original circuit and annotations are used to create the initial `CircuitState`
2. Each transform prepares the state (e.g., resolving path targets)
3. The transform executes on the prepared state, producing a new circuit
4. Annotations are remapped using the `RenameMap` generated by the transform
5. The resulting state is passed to the next transform
6. After the final transform, the state contains the final circuit and annotations

## JSON Serialization of Annotations

The FIRRTL compiler includes a JSON serialization mechanism for annotations, allowing them to be saved to and loaded from files.

```mermaid
flowchart LR
    Annotations["Annotations"] --> |"JsonProtocol.serialize"| JSON["JSON String"]
    JSON --> |"JsonProtocol.deserialize"| Annotations
    
    subgraph "Serialization Process"
        direction TB
        GetTags["Extract Type Tags"]
        CreateFormat["Create JSON Format"]
        Serialize["Write to JSON"]
    end
    
    JsonProtocol["JsonProtocol"] --> GetTags
    GetTags --> CreateFormat
    CreateFormat --> Serialize
```

Sources: [src/main/scala/firrtl/annotations/JsonProtocol.scala:29-404]()

The `JsonProtocol` object provides methods for serializing and deserializing annotations, with special handling for complex types and references to FIRRTL IR components.

## Summary

The FIRRTL Compilation Pipeline provides a flexible framework for transforming hardware designs from higher-level representations to lower-level ones, ultimately producing output formats like Verilog. The key components of this system are:

1. **CircuitState**: Contains the circuit being transformed, its form, and annotations
2. **Transforms**: Perform specific modifications to the circuit
3. **Compilers**: Orchestrate sequences of transforms to achieve specific outcomes
4. **Annotations**: Provide configuration and track metadata through transformations
5. **RenameMap**: Tracks how circuit components change during transformations

This architecture allows for modular development of transformations that can be composed into different compilation flows for various backend targets.

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/Compiler.scala](src/main/scala/firrtl/Compiler.scala)
- [src/main/scala/firrtl/LoweringCompilers.scala](src/main/scala/firrtl/LoweringCompilers.scala)
- [src/main/scala/firrtl/annotations/Annotation.scala](src/main/scala/firrtl/annotations/Annotation.scala)
- [src/main/scala/firrtl/annotations/AnnotationUtils.scala](src/main/scala/firrtl/annotations/AnnotationUtils.scala)
- [src/main/scala/firrtl/annotations/JsonProtocol.scala](src/main/scala/firrtl/annotations/JsonProtocol.scala)
- [src/test/scala/firrtl/JsonProtocolSpec.scala](src/test/scala/firrtl/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/AnnotationTests.scala](src/test/scala/firrtlTests/AnnotationTests.scala)
- [src/test/scala/firrtlTests/AttachSpec.scala](src/test/scala/firrtlTests/AttachSpec.scala)
- [src/test/scala/firrtlTests/CompilerTests.scala](src/test/scala/firrtlTests/CompilerTests.scala)
- [src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala](src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala](src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala)

</details>



## Purpose and Scope

This document explains the architecture of the FIRRTL compiler, focusing on how transforms are organized, sequenced, and executed. It covers the core components of the compiler infrastructure, the transformation pipeline, and the annotation system that enables customization of the compilation process. For specific information about the lowering transformations, see [Lowering Transformations](#3.2), and for details on the annotation system, see [Annotation System](#4).

## Core Components of the Compiler

The FIRRTL compiler is built around a modular transformation system where individual transformations (or "transforms") operate on a circuit's intermediate representation (IR). Let's examine the key components:

```mermaid
classDiagram
    class CircuitState {
        +Circuit circuit
        +CircuitForm form
        +AnnotationSeq annotations
        +Option[RenameMap] renames
        +emittedComponents()
        +getEmittedCircuit()
        +resolvePaths()
    }
    
    class Transform {
        <<trait>>
        +String name
        +CircuitForm inputForm
        +CircuitForm outputForm
        #execute(CircuitState): CircuitState
        +runTransform(CircuitState): CircuitState
        +prerequisites: Seq[Dependency]
        +invalidates(Transform): Boolean
    }
    
    class SeqTransform {
        +Seq[Transform] transforms
        +runTransforms(CircuitState): CircuitState
        +execute(CircuitState): CircuitState
    }
    
    class Compiler {
        <<trait>>
        +Emitter emitter
        +Seq[Transform] transforms
        +execute(CircuitState): CircuitState
        +compile(CircuitState, Seq[Transform]): CircuitState
    }
    
    class CircuitForm {
        <<sealed abstract class>>
        +compare(CircuitForm): Int
        +String outputSuffix
    }
    
    class Emitter {
        <<trait>>
        +String outputSuffix
        +emit(CircuitState, Writer): Unit
    }
    
    CircuitForm <|-- ChirrtlForm
    CircuitForm <|-- HighForm
    CircuitForm <|-- MidForm
    CircuitForm <|-- LowForm
    CircuitForm <|-- UnknownForm
    
    Transform <|-- SeqTransform
    Transform <|-- Emitter
    Transform <|-- Compiler
    
    Compiler --> Emitter: has
    Compiler --> Transform: has sequence of
    SeqTransform --> Transform: contains
```

Sources: [src/main/scala/firrtl/Compiler.scala:37-91, 101-210, 257-371, 495-581]()

### CircuitState

`CircuitState` encapsulates the current state of a circuit during compilation:

```scala
case class CircuitState(
  circuit: Circuit,
  form: CircuitForm,
  annotations: AnnotationSeq,
  renames: Option[RenameMap]
)
```

Key properties:
- `circuit`: The FIRRTL abstract syntax tree
- `form`: The current circuit form (e.g., High, Mid, Low)
- `annotations`: Circuit annotations for customizing compilation
- `renames`: Tracks how components have been renamed during transforms

Sources: [src/main/scala/firrtl/Compiler.scala:37-91]()

### CircuitForm

FIRRTL defines several circuit forms representing different levels of abstraction:

```scala
sealed abstract class CircuitForm(private val value: Int) extends Ordered[CircuitForm]
```

The forms are ordered from highest level (ChirrtlForm, value=3) to lowest level (LowForm, value=0):

| Form | Value | Description |
|------|-------|-------------|
| ChirrtlForm | 3 | Chisel-generated FIRRTL, highest level |
| HighForm | 2 | High-level FIRRTL (typed, but with complex features) |
| MidForm | 1 | Mid-level FIRRTL (no whens, single connections) |
| LowForm | 0 | Low-level FIRRTL (flat types, simplified) |
| UnknownForm | -1 | Used when form may not have changed |

Each lower form adds more restrictions and simplifications to the circuit.

Sources: [src/main/scala/firrtl/Compiler.scala:101-210]()

### Transform

The fundamental unit of operation in the FIRRTL compiler:

```scala
trait Transform extends TransformLike[CircuitState] with DependencyAPI[Transform] {
  def inputForm: CircuitForm
  def outputForm: CircuitForm
  protected def execute(state: CircuitState): CircuitState
  final def runTransform(state: CircuitState): CircuitState
}
```

A transform takes a `CircuitState` and returns a modified `CircuitState`. The `inputForm` and `outputForm` define the circuit forms this transform expects and produces.

Sources: [src/main/scala/firrtl/Compiler.scala:257-353]()

### SeqTransform

A composite transform composed of a sequence of smaller transforms:

```scala
abstract class SeqTransform extends Transform with SeqTransformBased {
  def execute(state: CircuitState): CircuitState = {
    val ret = runTransforms(state)
    CircuitState(ret.circuit, outputForm, ret.annotations, ret.renames)
  }
}
```

SeqTransform simplifies building larger transforms from smaller ones.

Sources: [src/main/scala/firrtl/Compiler.scala:362-371]()

### Compiler

Orchestrates the transformation process:

```scala
trait Compiler extends Transform with DependencyAPIMigration {
  def emitter: Emitter
  def transforms: Seq[Transform]
  final override def execute(state: CircuitState): CircuitState
  def compile(state: CircuitState, customTransforms: Seq[Transform]): CircuitState
}
```

A compiler defines a sequence of transforms plus an emitter, applying each transform in sequence.

Sources: [src/main/scala/firrtl/Compiler.scala:495-581]()

## Transform Execution Pipeline

The FIRRTL compiler executes transforms in a pipeline that progressively lowers circuits from higher to lower forms.

```mermaid
flowchart TD
    input["Input FIRRTL Source"] --> parse["Parse FIRRTL to Circuit"]
    parse --> initialState["Create Initial CircuitState"]
    initialState --> compiler["Compiler"]
    
    subgraph compiler["Compiler Execution"]
        direction TB
        begin["Begin Compilation"] --> iterate["For each transform"]
        iterate --> check["Check inputForm compatibility"]
        check --> prepare["Transform.prepare(state)"]
        prepare --> execute["Transform.execute(state)"]
        execute --> updateAnnotations["Update annotations with RenameMap"]
        updateAnnotations --> next["Next transform or finish"]
        next --> |"More transforms"| iterate
        next --> |"Done"| finish["Return final CircuitState"]
    end
    
    compiler --> emit["Emitter produces output format"]
    emit --> output["Output (Verilog, FIRRTL, etc)"]
    
    style compiler fill:#f5f5f5,stroke:#333,stroke-width:1px
    style initialState fill:#f5f5f5,stroke:#333,stroke-width:1px
    style emit fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/main/scala/firrtl/Compiler.scala:348-352, 495-581]()

### Transform Execution Flow

When running a transform:

1. The compiler checks if the circuit's current form is compatible with the transform's `inputForm`
2. It calls `prepare(state)` which can perform pre-processing (like resolving annotation targets)
3. It calls `execute(state)` which contains the transform's core logic
4. It updates annotations based on any RenameMap changes
5. It returns the new CircuitState for the next transform

The key method that implements this flow is `runTransform`:

```scala
final def runTransform(state: CircuitState): CircuitState = {
  val result = execute(prepare(state))
  Transform.remapAnnotations(result, logger)
}
```

Sources: [src/main/scala/firrtl/Compiler.scala:348-352]()

### Concrete Compilers

FIRRTL provides several predefined compiler implementations:

| Compiler | Description | Output |
|----------|-------------|--------|
| HighFirrtlCompiler | Parses and processes to High FIRRTL | High FIRRTL |
| MiddleFirrtlCompiler | Processes to Mid FIRRTL | Mid FIRRTL |
| LowFirrtlCompiler | Processes to Low FIRRTL | Low FIRRTL |
| VerilogCompiler | Full compilation | Verilog |
| SystemVerilogCompiler | Full compilation | SystemVerilog |
| MinimumVerilogCompiler | Less optimized compilation | Minimal Verilog |

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:128-180]()

### Core Transform Sequences

The FIRRTL compiler organizes transforms into logical sequences:

```mermaid
flowchart TB
    ChirrtlForm --> |"ChirrtlToHighFirrtl"| HighForm
    HighForm --> |"ResolveAndCheck"| HighFormResolved
    HighFormResolved --> |"HighFirrtlToMiddleFirrtl"| MidForm
    MidForm --> |"MiddleFirrtlToLowFirrtl"| LowForm
    LowForm --> |"LowFirrtlOptimization"| LowFormOptimized
    LowFormOptimized --> |"Emitter"| Output
    
    subgraph vCompiler["VerilogCompiler"]
        ChirrtlToHighFirrtl
        ResolveAndCheck
        HighFirrtlToMiddleFirrtl
        MiddleFirrtlToLowFirrtl
        LowFirrtlOptimization
    end
```

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:18-106]()

## Annotation System

Annotations customize and configure the compilation process. They're a key component of the FIRRTL compiler architecture.

```mermaid
classDiagram
    class Annotation {
        <<trait>>
        +update(RenameMap): Seq[Annotation]
        +serialize(): String
        +getTargets(): Seq[Target]
    }
    
    class NoTargetAnnotation {
        <<trait>>
        +update(RenameMap): Seq[NoTargetAnnotation]
    }
    
    class SingleTargetAnnotation {
        <<trait>>
        +T target
        +duplicate(T): Annotation
        +update(RenameMap): Seq[Annotation]
    }
    
    class MultiTargetAnnotation {
        <<trait>>
        +Seq[Seq[Target]] targets
        +duplicate(Seq[Seq[Target]]): Annotation
        +update(RenameMap): Seq[Annotation]
        +flat(): AnnotationSeq
    }
    
    class DeletedAnnotation {
        +String xFormName
        +Annotation anno
        +serialize(): String
    }
    
    Annotation <|-- NoTargetAnnotation
    Annotation <|-- SingleTargetAnnotation
    Annotation <|-- MultiTargetAnnotation
    NoTargetAnnotation <|-- DeletedAnnotation
```

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:14-170]()

### Annotation Lifecycle

Annotations follow a specific lifecycle during compilation:

1. **Creation**: Annotations are created from command-line arguments, annotation files, or programmatically
2. **Processing**: Transforms can read annotations to customize their behavior
3. **Update**: When circuit components are renamed, annotations are updated via their `update` method
4. **Propagation**: Updated annotations are passed to the next transform
5. **Serialization**: Final annotations can be serialized to JSON for persistence

Sources: [src/main/scala/firrtl/Compiler.scala:214-254](), [src/main/scala/firrtl/annotations/JsonProtocol.scala:239-265]()

### Annotation Update Mechanism

When a transform renames circuit components, annotations targeting those components must be updated:

```scala
def propagateAnnotations(resAnno: AnnotationSeq, renameOpt: Option[RenameMap]): AnnotationSeq = {
  // Implementation that calls each annotation's update method with the RenameMap
}
```

This mechanism ensures annotations remain valid throughout the compilation process, even as components are renamed, merged, or expanded.

Sources: [src/main/scala/firrtl/Compiler.scala:214-254]()

## Advanced Concepts

### RenameMap

The `RenameMap` class tracks how components are renamed during transformations. It's crucial for updating annotations:

```scala
val renamed = anno.update(renames)  // Called on each annotation
```

When a transform modifies the circuit (e.g., splitting a wire into multiple components), it must update the RenameMap to record these changes so annotations can be properly updated.

Sources: [src/main/scala/firrtl/Compiler.scala:214-254]()

### Dependency API

The FIRRTL compiler uses a dependency system to determine transform execution order:

```scala
override def prerequisites: Seq[Dependency[Transform]]
override def optionalPrerequisites: Seq[Dependency[Transform]]
override def optionalPrerequisiteOf: Seq[Dependency[Transform]]
override def invalidates(a: Transform): Boolean
```

These methods define:
- What transforms must run before this one
- What transforms may run before this one
- What transforms may run after this one
- What transforms this one invalidates (requiring them to run again)

Sources: [src/main/scala/firrtl/Compiler.scala:284-335]()

### CircuitState Management

`CircuitState` provides methods to manage emitted components, handle deleted annotations, and resolve target paths:

```scala
def emittedComponents: Seq[EmittedComponent]
def deletedAnnotations: Seq[Annotation]
def resolvePaths(targets: Seq[CompleteTarget]): CircuitState
```

These methods are used by transforms and compilers to manage the compilation state.

Sources: [src/main/scala/firrtl/Compiler.scala:43-90]()

## Summary

The FIRRTL compiler architecture is centered around a modular transformation system where each transform operates on a circuit IR, progressively lowering it from high to low forms. The system uses:

1. **CircuitState** to represent the current state of compilation
2. **Transform** as the basic unit of operation
3. **Compiler** to orchestrate transform execution
4. **Annotations** to customize and configure compilation
5. **RenameMap** to track component changes
6. **Dependency API** to manage transform ordering

This architecture allows for flexibility in defining compilation pipelines, inserting custom transforms, and controlling the compilation process through annotations.

Sources: [src/main/scala/firrtl/Compiler.scala](), [src/main/scala/firrtl/LoweringCompilers.scala](), [src/main/scala/firrtl/annotations/Annotation.scala]()

---

# Page: Lowering Transformations

# Lowering Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/LoweringCompilers.scala](src/main/scala/firrtl/LoweringCompilers.scala)
- [src/main/scala/firrtl/passes/CheckInitialization.scala](src/main/scala/firrtl/passes/CheckInitialization.scala)
- [src/main/scala/firrtl/passes/CheckWidths.scala](src/main/scala/firrtl/passes/CheckWidths.scala)
- [src/main/scala/firrtl/passes/ExpandWhens.scala](src/main/scala/firrtl/passes/ExpandWhens.scala)
- [src/main/scala/firrtl/passes/InferWidths.scala](src/main/scala/firrtl/passes/InferWidths.scala)
- [src/main/scala/firrtl/passes/ZeroWidth.scala](src/main/scala/firrtl/passes/ZeroWidth.scala)
- [src/test/resources/passes/ExpandWhens/ExpandWhens.fir](src/test/resources/passes/ExpandWhens/ExpandWhens.fir)
- [src/test/scala/firrtl/testutils/LeanTransformSpec.scala](src/test/scala/firrtl/testutils/LeanTransformSpec.scala)
- [src/test/scala/firrtlTests/AttachSpec.scala](src/test/scala/firrtlTests/AttachSpec.scala)
- [src/test/scala/firrtlTests/CheckInitializationSpec.scala](src/test/scala/firrtlTests/CheckInitializationSpec.scala)
- [src/test/scala/firrtlTests/CompilerTests.scala](src/test/scala/firrtlTests/CompilerTests.scala)
- [src/test/scala/firrtlTests/ExpandWhensSpec.scala](src/test/scala/firrtlTests/ExpandWhensSpec.scala)
- [src/test/scala/firrtlTests/WidthSpec.scala](src/test/scala/firrtlTests/WidthSpec.scala)
- [src/test/scala/firrtlTests/ZeroWidthTests.scala](src/test/scala/firrtlTests/ZeroWidthTests.scala)

</details>



FIRRTL's lowering transformations are a series of passes that progressively transform a circuit from high-level representations to lower-level forms suitable for hardware implementation. This document explains the key transformations in the lowering pipeline, their purposes, and how they prepare a circuit for eventual emission to target formats like Verilog.

## FIRRTL Forms and Lowering Pipeline

FIRRTL circuits exist in several forms representing different levels of abstraction, each more concrete than the previous:

```mermaid
flowchart TD
    ChirrtlForm["ChirrtlForm
    (Chisel IR)"] --> HighForm
    HighForm --> MidForm
    MidForm --> LowForm
    LowForm --> OptimizedLowForm

    subgraph "High to Middle"
        ExpandConnects["ExpandConnects"]
        RemoveAccesses["RemoveAccesses"]
        ExpandWhens["ExpandWhens
        (Remove conditionals)"]
    end

    subgraph "Middle to Low"
        LowerTypes["LowerTypes
        (Flatten aggregate types)"]
        ZeroWidth["ZeroWidth
        (Handle zero-width signals)"]
    end

    subgraph "Low to Optimized"
        ConstProp["ConstantPropagation"]
        DCE["DeadCodeElimination"]
    end

    style ChirrtlForm stroke-width:2px
    style HighForm stroke-width:2px
    style MidForm stroke-width:2px
    style LowForm stroke-width:2px
    style OptimizedLowForm stroke-width:2px
```

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:1-181]()

### Form Definitions

- **ChirrtlForm**: Initial input from Chisel, contains Chisel-specific constructs
- **HighForm**: Working representation with resolved kinds, types, and flows
- **MidForm**: Has expanded connects, no more dynamic accesses, and no when statements
- **LowForm**: All aggregate types expanded to ground types
- **OptimizedLowForm**: Optimized for emission to target languages

### Form Transitions

The key transform classes implementing these transitions are:

```mermaid
classDiagram
    class Transform {
        +execute(CircuitState): CircuitState
    }
    
    Transform <|-- CoreTransform
    CoreTransform <|-- ChirrtlToHighFirrtl
    CoreTransform <|-- HighFirrtlToMiddleFirrtl
    CoreTransform <|-- MiddleFirrtlToLowFirrtl
    CoreTransform <|-- LowFirrtlOptimization
    
    class ChirrtlToHighFirrtl {
        +inputForm: ChirrtlForm
        +outputForm: HighForm
    }
    class HighFirrtlToMiddleFirrtl {
        +inputForm: HighForm
        +outputForm: MidForm
    }
    class MiddleFirrtlToLowFirrtl {
        +inputForm: MidForm
        +outputForm: LowForm
    }
    class LowFirrtlOptimization {
        +inputForm: LowForm
        +outputForm: LowForm
    }
```

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:11-106]()

## Key Lowering Transformations

### ExpandWhens

The `ExpandWhens` transformation is one of the most critical lowering steps, as it removes conditional statements and converts them to multiplexers.

```mermaid
flowchart TD
    Start["FIRRTL with 'when' statements"] --> Input[/"Input Circuit"/]
    Input --> Prepare["Create Netlists & Defaults"]
    Prepare --> RecurseWhen["Process 'when' statements recursively"]
    RecurseWhen --> CreateMux["Create muxes for conditional assignments"]
    CreateMux --> VoidCheck["Check for uninitialized values (WVoid)"]
    VoidCheck --> MemNodes["Memoize generated nodes"]
    MemNodes --> Result[/"Output Circuit (no 'when' statements)"/]
    
    style Start stroke-width:2px
    style Result stroke-width:2px
```

How ExpandWhens works:
1. Creates netlists to track connections in each conditional scope
2. Processes when statements recursively, creating separate netlists for each branch
3. For each reference with different assignments in different conditions:
   - Creates a multiplexer with the condition as select
   - Uses defaults for paths where a reference isn't assigned
4. Generates and memoizes nodes to hold created expressions
5. Replaces conditional blocks with direct connections

Example transformation:
```
# Before
wire x : UInt<1>
when cond:
  x <= a
else:
  x <= b

# After
wire x : UInt<1>
node _T = mux(cond, a, b)
x <= _T
```

Sources: [src/main/scala/firrtl/passes/ExpandWhens.scala:17-43](), [src/main/scala/firrtl/passes/ExpandWhens.scala:98-202](), [src/test/scala/firrtlTests/ExpandWhensSpec.scala:1-168]()

### ZeroWidth

The `ZeroWidth` transformation handles signals with zero bit width, which don't exist in actual hardware but can appear in FIRRTL from parameterization.

Key operations:
- Removes zero-width wire/register declarations
- Replaces zero-width expressions with appropriate constants
- Removes zero-width fields from bundles
- Converts zero-width memories to wire bundles
- Handles special cases like Cat, Andr, and Dshl operations

Sources: [src/main/scala/firrtl/passes/ZeroWidth.scala:12-209](), [src/test/scala/firrtlTests/ZeroWidthTests.scala:1-346]()

### InferWidths

Width inference is essential for determining the precise bit widths of all signals in the design. It uses constraint solving to determine the minimum width required for each signal.

```mermaid
flowchart TD
    Start["Circuit with unknown widths"] --> CreateConstraints["Create width constraints"]
    CreateConstraints --> SolveConstraints["Solve constraints"]
    SolveConstraints --> ApplyWidths["Apply solved widths to circuit"]
    
    subgraph "Key Constraint Types"
        Geq["Width ≥ Expression"]
        Max["Width = max(w1, w2, ...)"]
        Add["Width = w1 + w2"]
        Sub["Width = w1 - w2"]
    end
    
    CreateConstraints --> Geq
    CreateConstraints --> Max
    CreateConstraints --> Add
    CreateConstraints --> Sub
```

The width inference algorithm:
1. Creates constraints for each expression and connection in the circuit
2. Solves the constraint system to find minimum valid widths
3. Applies the solved widths to all expressions in the circuit

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:15-277](), [src/test/scala/firrtlTests/WidthSpec.scala:1-161]()

### CheckWidths

After width inference, the `CheckWidths` pass verifies that all widths are valid:

- Checks that all expressions have inferred widths
- Ensures no width exceeds the maximum allowed (1,000,000 bits)
- Verifies correct widths for specific operations (e.g., bits, head, tail)
- Confirms that attach statements connect signals of equal width
- Verifies multi-bit signals aren't cast to Clock or AsyncReset

Sources: [src/main/scala/firrtl/passes/CheckWidths.scala:14-228]()

## Handling Initialization and Special Cases

### CheckInitialization

After expanding when statements, the `CheckInitialization` pass ensures all signals are properly initialized. It looks for `WVoid` values inserted by `ExpandWhens` that indicate potentially uninitialized paths.

```mermaid
flowchart TD
    Start["Expanded Circuit"] --> FindVoids["Find expressions with WVoid"]
    FindVoids --> TraceVoids["Trace origin of uninitialized values"]
    TraceVoids --> ThrowErrors["Report RefNotInitializedException"]
    
    style Start stroke-width:2px
```

This pass prevents latches (unintentional state elements) that would form from uninitialized paths.

Sources: [src/main/scala/firrtl/passes/CheckInitialization.scala:12-97](), [src/test/scala/firrtlTests/CheckInitializationSpec.scala:1-109]()

### Analog Types and Attaches

Special handling is needed for analog types (inout connections):
- `ExpandWhens` consolidates attach statements
- Zero-width analog signals are handled specially
- Invalid markers are removed from attached analog signals

Sources: [src/test/scala/firrtlTests/AttachSpec.scala:10-393]()

## The Complete Lowering Pipeline

The entire lowering process is defined by the transform dependency graph in the Forms object:

```mermaid
flowchart LR
    ChirrtlForm --> |"ResolveKinds
    InferTypes"| MinimalHighForm
    MinimalHighForm --> |"ResolveFlows
    CheckFlows"| WorkingIR
    WorkingIR --> |"CheckHighForm
    ResolveKinds
    InferTypes"| Resolved
    Resolved --> |"ExpandWhens
    CheckInitialization"| Deduped
    Deduped --> |"PullMuxes
    ExpandConnects
    RemoveAccesses"| MidForm
    MidForm --> |"LowerTypes
    ZeroWidth"| LowForm
    LowForm --> |"ConstantPropagation
    DeadCodeElimination"| LowFormOptimized
    
    style ChirrtlForm stroke-width:2px
    style LowFormOptimized stroke-width:2px
```

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:41-106](), [src/test/scala/firrtlTests/CompilerTests.scala:54-105]()

## Usage Examples

Various compiler variants apply different sequences of transformations:

- **HighFirrtlCompiler**: Transforms to HighForm
- **MiddleFirrtlCompiler**: Transforms to MidForm
- **LowFirrtlCompiler**: Transforms to LowForm
- **VerilogCompiler**: Transforms to optimized LowForm and emits Verilog
- **SystemVerilogCompiler**: Same as VerilogCompiler but with SystemVerilog output

Sources: [src/main/scala/firrtl/LoweringCompilers.scala:107-180](), [src/test/scala/firrtlTests/CompilerTests.scala:21-171]()

## Summary

FIRRTL's lowering transformations systematically reduce the abstraction level of a hardware design from a high-level representation to a concrete, low-level form suitable for hardware implementation. These transformations handle challenges like conditional statements, width inference, type transformations, and initialization checking that bridge the gap between a flexible design description and the rigid requirements of hardware description languages.

---

# Page: Type Handling and Width Inference

# Type Handling and Width Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/passes/CheckChirrtl.scala](src/main/scala/firrtl/passes/CheckChirrtl.scala)
- [src/main/scala/firrtl/passes/CheckWidths.scala](src/main/scala/firrtl/passes/CheckWidths.scala)
- [src/main/scala/firrtl/passes/InferTypes.scala](src/main/scala/firrtl/passes/InferTypes.scala)
- [src/main/scala/firrtl/passes/InferWidths.scala](src/main/scala/firrtl/passes/InferWidths.scala)
- [src/main/scala/firrtl/passes/Inline.scala](src/main/scala/firrtl/passes/Inline.scala)
- [src/main/scala/firrtl/passes/LowerTypes.scala](src/main/scala/firrtl/passes/LowerTypes.scala)
- [src/main/scala/firrtl/passes/RemoveAccesses.scala](src/main/scala/firrtl/passes/RemoveAccesses.scala)
- [src/main/scala/firrtl/passes/Uniquify.scala](src/main/scala/firrtl/passes/Uniquify.scala)
- [src/main/scala/firrtl/passes/ZeroWidth.scala](src/main/scala/firrtl/passes/ZeroWidth.scala)
- [src/test/scala/firrtl/testutils/LeanTransformSpec.scala](src/test/scala/firrtl/testutils/LeanTransformSpec.scala)
- [src/test/scala/firrtlTests/CheckSpec.scala](src/test/scala/firrtlTests/CheckSpec.scala)
- [src/test/scala/firrtlTests/ChirrtlSpec.scala](src/test/scala/firrtlTests/ChirrtlSpec.scala)
- [src/test/scala/firrtlTests/InlineInstancesTests.scala](src/test/scala/firrtlTests/InlineInstancesTests.scala)
- [src/test/scala/firrtlTests/LowerTypesSpec.scala](src/test/scala/firrtlTests/LowerTypesSpec.scala)
- [src/test/scala/firrtlTests/UnitTests.scala](src/test/scala/firrtlTests/UnitTests.scala)
- [src/test/scala/firrtlTests/WidthSpec.scala](src/test/scala/firrtlTests/WidthSpec.scala)
- [src/test/scala/firrtlTests/ZeroWidthTests.scala](src/test/scala/firrtlTests/ZeroWidthTests.scala)

</details>



This wiki page explains how FIRRTL handles types and infers signal widths during compilation. This is a critical part of the FIRRTL compiler that enables correct hardware generation with appropriate bit widths. This page covers the type system hierarchy, type inference, width inference, width checking, and type lowering mechanisms used in the compiler.

For information about memory handling, see [Memory Management](#3.5), and for details on optimizations that use type information, see [Optimization Passes](#3.4).

## Type System Overview

The FIRRTL IR uses a hierarchical type system to represent different kinds of hardware values. 

```mermaid
classDiagram
    Type <|-- GroundType
    Type <|-- AggregateType
    
    GroundType <|-- UIntType
    GroundType <|-- SIntType
    GroundType <|-- ClockType
    GroundType <|-- ResetType
    GroundType <|-- AsyncResetType
    GroundType <|-- AnalogType
    
    AggregateType <|-- BundleType
    AggregateType <|-- VectorType
    
    class Type {
        <<abstract>>
        +mapType(f: Type => Type): Type
    }
    
    class GroundType {
        +Width width
    }
    
    class UIntType {
        +Width width
    }
    
    class SIntType {
        +Width width
    }
    
    class BundleType {
        +Seq[Field] fields
    }
    
    class VectorType {
        +Type elementType
        +Int size
    }
```

Sources: [src/main/scala/firrtl/passes/InferTypes.scala:11-97](), [src/main/scala/firrtl/passes/CheckWidths.scala:12-228]()

### Width Representation

Widths are represented by the `Width` class hierarchy, which allows for both concrete fixed widths and symbolic widths used during inference:

```mermaid
classDiagram
    Width <|-- IntWidth
    Width <|-- VarWidth
    
    class Width {
        <<abstract>>
    }
    
    class IntWidth {
        +BigInt width
    }
    
    class VarWidth {
        +String name
    }
```

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:65-164]()

## Type Inference Process

Type handling and width inference are sequential parts of the FIRRTL compilation pipeline:

```mermaid
flowchart TD
    A["Parse Circuit"] --> B["ResolveKinds"]
    B --> C["InferTypes"]
    C --> D["ResolveFlows"]
    D --> E["InferWidths"]
    E --> F["CheckWidths"]
    F --> G["PadWidths"]
    G --> H["ExpandConnects"]
    H --> I["LowerTypes"]
    I --> J["RemoveAccesses"]
```

Sources: [src/test/scala/firrtlTests/ChirrtlSpec.scala:10-28](), [src/test/scala/firrtlTests/WidthSpec.scala:22-26]()

### Basic Type Inference

The `InferTypes` pass is responsible for determining the type of each expression and statement in the circuit. It works by:

1. Setting the types of module ports based on their declared types
2. Inferring the types of module instances 
3. Setting the types of registers, wires, and nodes
4. Propagating types through expressions based on operations

The type inference system uses a lookup table to track types of named references:

```scala
def infer_types_e(types: TypeLookup)(e: Expression): Expression = 
  e.map(infer_types_e(types)) match {
    case e: WRef       => e.copy(tpe = types(e.name))
    case e: WSubField  => e.copy(tpe = field_type(e.expr.tpe, e.name))
    case e: WSubIndex  => e.copy(tpe = sub_type(e.expr.tpe))
    case e: WSubAccess => e.copy(tpe = sub_type(e.expr.tpe))
    case e: DoPrim     => PrimOps.set_primop_type(e)
    case e: Mux        => e.copy(tpe = mux_type_and_widths(e.tval, e.fval))
    // ... and more cases
  }
```

Sources: [src/main/scala/firrtl/passes/InferTypes.scala:47-57]()

### Width Inference

After basic types are inferred, the `InferWidths` pass determines the precise bit widths for all signals. Width inference uses a constraint-based approach:

#### Constraint Collection

The width inference pass traverses the circuit and collects width constraints:

1. From literal values: Literals have explicit minimum widths (e.g., 9 requires at least 4 bits)
2. From connections: The width of the sink must accommodate the width of the source
3. From operations: Each operation has specific width rules (e.g., addition requires max(w1,w2)+1 bits)

```mermaid
flowchart LR
    A["Visit Expression"] --> B{Expression Type}
    B -->|"Connect"| C["Add Width Constraint:<br>sink_width >= source_width"]
    B -->|"Add/Sub"| D["Add Width Constraint:<br>result_width = max(w1,w2)+1"]
    B -->|"Multiply"| E["Add Width Constraint:<br>result_width = w1+w2"]
    B -->|"Mux"| F["Add Width Constraint:<br>result_width = max(true_width,false_width)"]
```

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:79-122](), [src/test/scala/firrtlTests/UnitTests.scala:144-164]()

#### Constraint Solving

After collecting all constraints, a `ConstraintSolver` resolves them to find the minimal set of widths that satisfies all constraints:

```scala
private def addTypeConstraints(r1: ReferenceTarget, r2: ReferenceTarget)
                              (t1: Type, t2: Type)
                              (implicit constraintSolver: ConstraintSolver): Unit = (t1, t2) match {
  case (UIntType(w1), UIntType(w2)) => 
    constraintSolver.addGeq(w1, w2, r1.prettyPrint(""), r2.prettyPrint(""))
  case (SIntType(w1), SIntType(w2)) => 
    constraintSolver.addGeq(w1, w2, r1.prettyPrint(""), r2.prettyPrint(""))
  // ... more type cases
}
```

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:79-114]()

### Width Checking

After widths are inferred, the `CheckWidths` pass verifies that all widths are valid:

1. No negative widths
2. No widths exceeding the maximum allowed (default: 1,000,000 bits)
3. Special width rules (e.g., bit extraction indices within range)

```scala
def check_width_e_leaf(info: Info, target: Target, expr: Expression): Unit = {
  expr match {
    case e @ UIntLiteral(v, w: IntWidth) if math.max(1, v.bitLength) > w.width =>
      if (w.width > 0 || (w.width == 0 && v != 0)) { // UInt<0>(0) is allowed
        errors.append(new WidthTooSmall(info, target.serialize, v))
      }
    case e @ DoPrim(op, Seq(a, b), _, tpe) =>
      (op, a.tpe, b.tpe) match {
        case (Dshl, at, bt) if (hasWidth(at) && bitWidth(bt) >= DshlMaxWidth) =>
          errors.append(new DshlTooBig(info, target.serialize))
        // ... more cases
      }
    // ... more expr cases
  }
}
```

Sources: [src/main/scala/firrtl/passes/CheckWidths.scala:120-155](), [src/test/scala/firrtlTests/WidthSpec.scala:52-97]()

## Special Width Cases

### Literals

Literals have specific width requirements based on their values:

| Literal | UInt Minimum Width | SInt Minimum Width |
|---------|-------------------|-------------------|
| -4      | N/A               | 3                 |
| -2      | N/A               | 2                 |
| -1      | N/A               | 1                 |
| 0       | 1                 | 1                 |
| 1       | 1                 | 2                 |
| 2       | 2                 | 3                 |
| 4       | 3                 | 4                 |

Sources: [src/test/scala/firrtlTests/WidthSpec.scala:28-50]()

### Zero-Width Signals

Zero-width signals (e.g., `UInt<0>`) represent values that carry no information. The `ZeroWidth` pass handles them specially:

1. Removes connections to/from zero-width signals
2. Replaces expressions containing zero-width signals
3. Deletes declarations of zero-width signals

```scala
private def removeZero(t: Type): Option[Type] = t match {
  case GroundType(IntWidth(ZERO)) => None
  case BundleType(fields) =>
    fields.map(f => (f, removeZero(f.tpe))).collect {
      case (Field(name, flip, _), Some(t)) => Field(name, flip, t)
    } match {
      case Nil => None
      case seq => Some(BundleType(seq))
    }
  // ... more cases
}
```

Sources: [src/main/scala/firrtl/passes/ZeroWidth.scala:108-119](), [src/test/scala/firrtlTests/ZeroWidthTests.scala:12-225]()

## Type Lowering

The FIRRTL compiler includes passes to lower complex types to simpler forms.

### LowerTypes

The `LowerTypes` pass flattens aggregate types (bundles and vectors) into ground types:

```mermaid
flowchart LR
    A["{a: UInt<4>, b: {c: UInt<2>}}"] --> B["a_a: UInt<4><br>a_b_c: UInt<2>"]
    C["UInt<8>[4]"] --> D["array_0: UInt<8><br>array_1: UInt<8><br>array_2: UInt<8><br>array_3: UInt<8>"]
```

The pass uses a consistent naming convention to flatten types:
- Bundle fields: `parent_field`
- Vector elements: `parent_index`

Sources: [src/main/scala/firrtl/passes/LowerTypes.scala:46-61](), [src/test/scala/firrtlTests/LowerTypesSpec.scala:40-132]()

### Name Uniquification

When lowering types, name collisions can occur. For example, both `a.b` and `a_b` would flatten to `a_b`. To handle this, FIRRTL uniquifies names:

```mermaid
flowchart TD
    A["Original Circuit"] --> B["Uniquify Names"]
    B --> C["Lower Types"]
    C --> D["Flattened Circuit"]
    
    subgraph "Example"
    E["wire x: {a: UInt, b_c: UInt}<br>wire x_b: UInt"] --> F["wire x_a: UInt<br>wire x_b_c: UInt<br>wire x_b_0: UInt"]
    end
```

Sources: [src/main/scala/firrtl/passes/Uniquify.scala:34-368]()

## Width Inference for Common Operations

Different operations in FIRRTL have specific width inference rules:

| Operation | Result Width |
|-----------|-------------|
| Add/Subtract | max(width1, width2) + 1 |
| Multiply | width1 + width2 |
| Compare (eq, lt, gt, etc.) | 1 (always) |
| Bit Extract (bits) | highIndex - lowIndex + 1 |
| Concatenate (cat) | width1 + width2 |
| Shift Left (shl) | width1 + shiftAmount |
| Shift Right (shr) | width1 - shiftAmount |

Sources: [src/test/scala/firrtlTests/UnitTests.scala:121-142](), [src/test/scala/firrtlTests/WidthSpec.scala:98-142]()

## Handling Complex Expressions

For complex expressions, FIRRTL recursively applies width inference:

```mermaid
flowchart TD
    A["add(a, mul(b, c))"] --> B["add_width = max(a_width, mul_width) + 1"]
    B --> C["mul_width = b_width + c_width"]
    C --> D["Final width calculation"]
```

When a statement uses aggregate types, the width constraints are collected for each ground-type component:

```scala
case c: Connect =>
  val n = get_size(c.loc.tpe)
  val locs = create_exps(c.loc)
  val exps = create_exps(c.expr)
  (locs.zip(exps)).foreach {
    case (loc, exp) =>
      to_flip(flow(loc)) match {
        case Default => addTypeConstraints(Target.asTarget(mt)(loc), Target.asTarget(mt)(exp))(loc.tpe, exp.tpe)
        case Flip    => addTypeConstraints(Target.asTarget(mt)(exp), Target.asTarget(mt)(loc))(exp.tpe, loc.tpe)
      }
  }
```

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:129-141]()

## Integration with the Annotation System

Width inference can be customized using annotations. The `WidthGeqConstraintAnnotation` allows users to specify additional width constraints:

```scala
case class WidthGeqConstraintAnnotation(loc: ReferenceTarget, exp: ReferenceTarget) extends Annotation {
  def update(renameMap: RenameMap): Seq[WidthGeqConstraintAnnotation] = {
    // (implementation details)
  }
}
```

This annotation adds a constraint that `loc`'s width must be greater than or equal to `exp`'s width.

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:21-41]()

## Summary

Type handling and width inference are essential parts of the FIRRTL compiler:

1. **Type Inference** establishes the basic types of all components
2. **Width Inference** determines bit-precise widths for all signals
3. **Width Checking** validates that all widths are legal
4. **Type Lowering** transforms aggregate types into ground types

This system ensures that FIRRTL circuits are well-typed and have correct signal widths before being converted to Verilog or other target formats.

Sources: [src/main/scala/firrtl/passes/InferWidths.scala:16-277](), [src/main/scala/firrtl/passes/CheckWidths.scala:14-227](), [src/main/scala/firrtl/passes/LowerTypes.scala:36-568]()

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/analyses/InstanceGraph.scala](src/main/scala/firrtl/analyses/InstanceGraph.scala)
- [src/main/scala/firrtl/analyses/InstanceKeyGraph.scala](src/main/scala/firrtl/analyses/InstanceKeyGraph.scala)
- [src/main/scala/firrtl/annotations/transforms/EliminateTargetPaths.scala](src/main/scala/firrtl/annotations/transforms/EliminateTargetPaths.scala)
- [src/main/scala/firrtl/transforms/CheckCombLoops.scala](src/main/scala/firrtl/transforms/CheckCombLoops.scala)
- [src/main/scala/firrtl/transforms/ConstantPropagation.scala](src/main/scala/firrtl/transforms/ConstantPropagation.scala)
- [src/main/scala/firrtl/transforms/DeadCodeElimination.scala](src/main/scala/firrtl/transforms/DeadCodeElimination.scala)
- [src/main/scala/firrtl/transforms/Dedup.scala](src/main/scala/firrtl/transforms/Dedup.scala)
- [src/main/scala/firrtl/transforms/OptimizationAnnotations.scala](src/main/scala/firrtl/transforms/OptimizationAnnotations.scala)
- [src/main/scala/firrtl/transforms/TopWiring.scala](src/main/scala/firrtl/transforms/TopWiring.scala)
- [src/test/scala/firrtl/testutils/FirrtlSpec.scala](src/test/scala/firrtl/testutils/FirrtlSpec.scala)
- [src/test/scala/firrtlTests/CheckCombLoopsSpec.scala](src/test/scala/firrtlTests/CheckCombLoopsSpec.scala)
- [src/test/scala/firrtlTests/ConstantPropagationTests.scala](src/test/scala/firrtlTests/ConstantPropagationTests.scala)
- [src/test/scala/firrtlTests/DCETests.scala](src/test/scala/firrtlTests/DCETests.scala)
- [src/test/scala/firrtlTests/analyses/InstanceKeyGraphSpec.scala](src/test/scala/firrtlTests/analyses/InstanceKeyGraphSpec.scala)
- [src/test/scala/firrtlTests/annotationTests/EliminateTargetPathsSpec.scala](src/test/scala/firrtlTests/annotationTests/EliminateTargetPathsSpec.scala)
- [src/test/scala/firrtlTests/annotationTests/MorphismSpec.scala](src/test/scala/firrtlTests/annotationTests/MorphismSpec.scala)
- [src/test/scala/firrtlTests/transforms/DedupTests.scala](src/test/scala/firrtlTests/transforms/DedupTests.scala)
- [src/test/scala/firrtlTests/transforms/TopWiringTest.scala](src/test/scala/firrtlTests/transforms/TopWiringTest.scala)

</details>



This page documents the key optimization passes in the FIRRTL compiler. These passes perform critical transformations that improve circuit performance, reduce area, and eliminate redundancy. For information about the overall compilation process, see [FIRRTL Compilation Pipeline](#3).

FIRRTL implements several major optimization passes including constant propagation, dead code elimination, module deduplication, and combinational loop checking. Each pass can be controlled through the annotation system to preserve specific circuit behavior when needed.

## Overview of Optimization in the Compilation Flow

Optimization passes are transforms that modify the circuit to improve its quality without changing its functionality. These passes run after the circuit has been lowered to a suitable form (typically Low FIRRTL) and before emission to the target language.

```mermaid
flowchart TD
    LF["Lowered FIRRTL"] --> CP["Constant Propagation"]
    CP --> DCE["Dead Code Elimination"]
    DCE --> Dedup["Module Deduplication"]
    Dedup --> CCL["Check Combinational Loops"]
    CCL --> OtherOpt["Other Optimizations"]
    OtherOpt --> Emit["Emitters (Verilog, etc.)"]
    
    A[Annotations] -->|"Control"| CP
    A -->|"Control"| DCE
    A -->|"Control"| Dedup
    A -->|"Control"| CCL
```

Sources: [src/main/scala/firrtl/transforms/ConstantPropagation.scala:184-202](), [src/main/scala/firrtl/transforms/DeadCodeElimination.scala:35-52]()

## Constant Propagation

The `ConstantPropagation` transform identifies constant values in the circuit and propagates them throughout, replacing variables with their constant values. This allows simplification of expressions, elimination of unnecessary operations, and can expose more opportunities for other optimizations.

```mermaid
flowchart LR
    subgraph "Before Constant Propagation"
        B_wire["Wire x = UInt(1)"]
        B_node["Node y = x"]
        B_out["Output z = y"]
    end
    
    subgraph "After Constant Propagation"
        A_wire["Wire x = UInt(1)"]
        A_node["Node y = UInt(1)"]
        A_out["Output z = UInt(1)"]
    end
    
    B_wire --> A_wire
    B_node --> A_node
    B_out --> A_out
```

Key features of the constant propagation pass:

1. **Arithmetic Simplification**: Folds constant arithmetic operations (add, subtract, etc.)
2. **Boolean Logic Optimization**: Simplifies AND, OR, XOR, and other boolean operations
3. **Comparison Optimization**: Resolves constant comparisons (e.g., `x < 0` is always false for unsigned values)
4. **Cross-Module Propagation**: Propagates constants across module boundaries
5. **Register Constant Propagation**: Identifies registers with constant values or self-loops
6. **Mux Optimization**: Simplifies multiplexers with constant conditions

The transform is controlled by the `NoConstantPropagationAnnotation` which, when present, disables constant propagation. Additionally, specific operations can be excluded from folding through `DisableFold` annotations.

Sources: [src/main/scala/firrtl/transforms/ConstantPropagation.scala:185-230](), [src/main/scala/firrtl/transforms/ConstantPropagation.scala:498-527](), [src/main/scala/firrtl/transforms/ConstantPropagation.scala:207-214]()

## Dead Code Elimination

Dead Code Elimination (DCE) removes circuit components that don't contribute to outputs or have side effects. This includes unused wires, registers, nodes, and even entire modules that are instantiated but whose outputs are never used.

```mermaid
flowchart TD
    subgraph "Dependency Graph Construction"
        CS["Circuit Sinks\n(outputs, prints, stops)"]
        DG["Build Dependency Graph"]
        LN["Find Live Nodes"]
        DN["Mark Dead Nodes"]
        
        CS --> DG
        DG --> LN
        LN --> DN
    end
    
    subgraph "Dead Code Removal"
        RW["Remove Dead Wires"]
        RR["Remove Dead Registers"]
        RN["Remove Dead Nodes"]
        RP["Remove Dead Ports"]
        RM["Remove Dead Modules"]
        
        DN --> RW
        RW --> RR
        RR --> RN
        RN --> RP
        RP --> RM
    end
```

DCE works by:

1. Building a dependency graph of the entire circuit
2. Starting from "sinks" (circuit outputs, simulation constructs like `printf` and `stop`)
3. Traversing the graph to find all live (reachable) nodes
4. Removing everything else

Components marked with `DontTouchAnnotation` are preserved even if seemingly unused. DCE can be disabled completely using the `NoDCEAnnotation`.

The transform preserves module deduplication by treating all instances of the same module as a single entity. External modules are treated as black boxes with side effects unless marked with `OptimizableExtModuleAnnotation`.

Sources: [src/main/scala/firrtl/transforms/DeadCodeElimination.scala:35-52](), [src/main/scala/firrtl/transforms/DeadCodeElimination.scala:178-211](), [src/main/scala/firrtl/transforms/DeadCodeElimination.scala:320-389]()

## Module Deduplication

The `DedupModules` transform identifies structurally identical modules and replaces them with a single implementation, updating all references. This reduces redundancy and can significantly decrease circuit size.

```mermaid
flowchart TD
    subgraph "Module Deduplication Process"
        Hash["Hash Each Module Structure"]
        Group["Group Modules by Hash"]
        Select["Select Representative Module"]
        Rename["Update Instance References"]
        
        Hash --> Group
        Group --> Select
        Select --> Rename
    end
    
    subgraph "Before Deduplication"
        M1["Module A\nfunction X"]
        M2["Module B\nfunction X\n(identical structure)"]
        T1["Top.inst1: A"]
        T2["Top.inst2: B"]
    end
    
    subgraph "After Deduplication"
        DM["Module A\nfunction X"]
        DT1["Top.inst1: A"]
        DT2["Top.inst2: A"]
    end
    
    Rename --> DM
    Rename --> DT1
    Rename --> DT2
```

The deduplication process:

1. Builds a graph of module instance dependencies
2. Linearizes this graph to process modules from leaf to root
3. Computes structural hashes of each module
4. Groups modules with identical hashes
5. Selects one representative module from each group
6. Updates all instance references to point to the deduplicated modules

Modules can be excluded from deduplication using the `NoDedupAnnotation`. The entire process can be disabled with `NoCircuitDedupAnnotation`.

The transform creates `DedupedResult` annotations to track which modules were deduplicated into which, allowing annotations to be updated correctly.

Sources: [src/main/scala/firrtl/transforms/Dedup.scala:82-114](), [src/main/scala/firrtl/transforms/Dedup.scala:460-485](), [src/main/scala/firrtl/transforms/Dedup.scala:33-43]()

## Combinational Loop Checking

The `CheckCombLoops` transform analyzes the circuit to detect combinational logic loops, which can cause oscillations or undefined behavior in hardware. This is an analysis pass rather than an optimization, but it's typically run as part of the optimization phase.

```mermaid
flowchart TD
    subgraph "Combinational Loop Detection"
        BG["Build Connection Graph"]
        SCCs["Find Strongly Connected Components"]
        Check["Check for Non-Trivial SCCs"]
        Report["Report Loops"]
        
        BG --> SCCs
        SCCs --> Check
        Check --> Report
    end
    
    subgraph "Connection Examples"
        Valid["Valid: A → B → C"]
        Invalid["Invalid: A → B → C → A"]
    end
```

The transform:

1. Creates a dependency graph of combinational logic connections
2. Finds strongly connected components (SCCs) in the graph
3. Reports a `CombLoopException` if any non-trivial SCCs are found

Combinational loops can be allowed (but not recommended) by using the `DontCheckCombLoopsAnnotation`.

Sources: [src/main/scala/firrtl/transforms/CheckCombLoops.scala:101-114](), [src/main/scala/firrtl/transforms/CheckCombLoops.scala:238-353]()

## Other Important Optimization Passes

### TopWiring Transform

The `TopWiringTransform` provides a way to expose internal signals to the top level of a design. While not strictly an optimization, it's used alongside optimization passes to aid in debugging and testing.

```mermaid
flowchart TD
    subgraph "TopWiring Process"
        ID["Identify Targeted Components"]
        Trace["Trace Path to Top"]
        Add["Add Ports to Modules"]
        Connect["Create Connections"]
        
        ID --> Trace
        Trace --> Add
        Add --> Connect
    end
```

This transform is controlled by `TopWiringAnnotation` which specifies which internal signals should be exposed to the top level.

Sources: [src/main/scala/firrtl/transforms/TopWiring.scala:33-43](), [src/main/scala/firrtl/transforms/TopWiring.scala:334-364]()

### Path Elimination

The `EliminateTargetPaths` system helps with handling paths in hierarchical designs. It assists other optimizations by providing a way to make hierarchical targets local, which can be important for preserving annotations through deduplication and other transformations.

Sources: [src/main/scala/firrtl/annotations/transforms/EliminateTargetPaths.scala:46-73]()

## Controlling Optimizations with Annotations

FIRRTL provides several annotations to control optimization behavior:

| Annotation | Purpose |
|------------|---------|
| `NoConstantPropagationAnnotation` | Disables constant propagation |
| `NoDCEAnnotation` | Disables dead code elimination |
| `NoDedupAnnotation` | Prevents a specific module from being deduplicated |
| `NoCircuitDedupAnnotation` | Disables deduplication for the entire circuit |
| `DontTouchAnnotation` | Prevents a component from being optimized away by DCE |
| `DontCheckCombLoopsAnnotation` | Disables combinational loop checking |
| `OptimizableExtModuleAnnotation` | Allows DCE to optimize an external module |

Example of using annotations to control optimization:

```scala
// Disable DCE for the entire circuit
val annotations = Seq(NoDCEAnnotation)

// Prevent a specific register from being optimized away
val dontTouchAnno = DontTouchAnnotation(CircuitTarget("Top").module("MyModule").ref("myRegister"))
```

Sources: [src/main/scala/firrtl/transforms/OptimizationAnnotations.scala:10-68](), [src/main/scala/firrtl/transforms/ConstantPropagation.scala:208-214](), [src/main/scala/firrtl/transforms/Dedup.scala:25-43]()

## Interplay Between Optimization Passes

Optimization passes are often interdependent, with one pass enabling opportunities for others:

```mermaid
flowchart TD
    CP["Constant Propagation"] -->|"Exposes unused code"| DCE["Dead Code Elimination"]
    DCE -->|"Simplifies structure"| Dedup["Module Deduplication"]
    Dedup -->|"May expose constants"| CP
    CP -->|"Simplifies logic"| CCL["Check Combinational Loops"]
```

The order of passes matters:
1. Constant propagation often exposes dead code that DCE can remove
2. DCE can simplify modules, making deduplication more effective
3. Deduplication may enable more constant propagation as instances are consolidated
4. Simplifications can affect combinational loop analysis

These optimizations work together to produce more efficient circuits while preserving functionality.

Sources: [src/main/scala/firrtl/transforms/ConstantPropagation.scala:188-202](), [src/main/scala/firrtl/transforms/DeadCodeElimination.scala:41-52]()

## Common Optimizations in Action

### Constant Folding

```
// Before optimization
wire a : UInt<1>
a <= UInt<1>(1)
wire b : UInt<1>
b <= UInt<1>(0)
wire c : UInt<1>
c <= and(a, b)
output out : UInt<1>
out <= c

// After constant propagation
wire a : UInt<1>
a <= UInt<1>(1)
wire b : UInt<1>
b <= UInt<1>(0)
wire c : UInt<1>
c <= UInt<1>(0)
output out : UInt<1>
out <= UInt<1>(0)

// After dead code elimination
output out : UInt<1>
out <= UInt<1>(0)
```

Sources: [src/test/scala/firrtlTests/ConstantPropagationTests.scala:512-533]()

### Module Deduplication

```
// Before deduplication
module A:
  output x: UInt<1>
  x <= UInt(1)

module B:  // Structurally identical to A
  output x: UInt<1>
  x <= UInt(1)
  
module Top:
  inst a1 of A
  inst b1 of B
  
// After deduplication
module A:
  output x: UInt<1>
  x <= UInt(1)
  
module Top:
  inst a1 of A
  inst b1 of A
```

Sources: [src/test/scala/firrtlTests/transforms/DedupTests.scala:26-48]()

## Performance Considerations

Optimization passes can significantly impact both compilation time and generated circuit quality:

1. **Constant propagation** is very effective for reducing expressions but can be computation-intensive for large circuits.
2. **DCE** generally provides good performance improvements with minimal compilation overhead.
3. **Module deduplication** works best on designs with repeated structural patterns.
4. **Combinational loop checking** can be time-consuming for complex circuits but prevents critical functional issues.

For very large designs, selectively disabling certain optimizations with annotations can improve compilation time at the expense of circuit quality.

Sources: [src/main/scala/firrtl/transforms/ConstantPropagation.scala:565-588](), [src/main/scala/firrtl/transforms/DeadCodeElimination.scala:320-369]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/Namespace.scala](src/main/scala/firrtl/Namespace.scala)
- [src/main/scala/firrtl/passes/memlib/CreateMemoryAnnotations.scala](src/main/scala/firrtl/passes/memlib/CreateMemoryAnnotations.scala)
- [src/main/scala/firrtl/passes/memlib/DumpMemoryAnnotations.scala](src/main/scala/firrtl/passes/memlib/DumpMemoryAnnotations.scala)
- [src/main/scala/firrtl/passes/memlib/InferReadWrite.scala](src/main/scala/firrtl/passes/memlib/InferReadWrite.scala)
- [src/main/scala/firrtl/passes/memlib/MemConf.scala](src/main/scala/firrtl/passes/memlib/MemConf.scala)
- [src/main/scala/firrtl/passes/memlib/ReplaceMemMacros.scala](src/main/scala/firrtl/passes/memlib/ReplaceMemMacros.scala)
- [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala](src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala)
- [src/main/scala/firrtl/passes/memlib/ResolveMaskGranularity.scala](src/main/scala/firrtl/passes/memlib/ResolveMaskGranularity.scala)
- [src/main/scala/firrtl/passes/memlib/ResolveMemoryReference.scala](src/main/scala/firrtl/passes/memlib/ResolveMemoryReference.scala)
- [src/test/scala/firrtlTests/InferReadWriteSpec.scala](src/test/scala/firrtlTests/InferReadWriteSpec.scala)
- [src/test/scala/firrtlTests/ReplSeqMemTests.scala](src/test/scala/firrtlTests/ReplSeqMemTests.scala)

</details>



## Purpose and Scope

This document describes the memory management system in the FIRRTL compiler. It covers how the compiler handles, transforms, and optimizes memory elements in hardware designs. This includes memory inference, optimization, replacement with blackboxes, and configuration generation for memory compilers. For information about black box handling specifically, see [Black Box Management](#3.6).

## Overview of Memory Management

The FIRRTL compiler includes a sophisticated memory management system that transforms abstract memory declarations into optimized implementations. This process involves several key steps: inferring combined read-write ports, resolving mask granularity, memory deduplication, and ultimately replacing memories with appropriate implementation modules.

```mermaid
flowchart TD
    A["Memory Declaration (DefMemory)"] --> B["InferReadWrite"]
    B --> C["ResolveMaskGranularity"]
    C --> D["ResolveMemoryReference (Deduplication)"]
    D --> E["ReplaceMemMacros"]
    E --> F["Memory Blackbox + Wrapper"]
    E --> G["Memory Configuration File"]
    
    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:153-164]()

## Memory Representation

In the FIRRTL intermediate representation, memories are initially represented as `DefMemory` nodes within the IR. As they pass through the memory management pipeline, they are annotated with additional information and eventually transformed into `DefAnnotatedMemory` instances that contain implementation details.

### Memory Port Types

FIRRTL supports several types of memory ports, each with specific semantics:

```mermaid
classDiagram
    class MemPort {
        <<abstract>>
        +String name
    }
    MemPort <|-- ReadPort
    MemPort <|-- WritePort
    MemPort <|-- MaskedWritePort
    MemPort <|-- ReadWritePort
    MemPort <|-- MaskedReadWritePort
    
    class ReadPort {
        +name = "read"
    }
    class WritePort {
        +name = "write"
    }
    class MaskedWritePort {
        +name = "mwrite"
    }
    class ReadWritePort {
        +name = "rw"
    }
    class MaskedReadWritePort {
        +name = "mrw"
    }
```

Sources: [src/main/scala/firrtl/passes/memlib/MemConf.scala:6-13]()

## Memory Inference and Optimization

### Read-Write Port Inference

The `InferReadWrite` pass examines memories with separate read and write ports and determines if they can be combined into a single read-write port. This optimization is applied when:

1. The read and write enable signals are mutually exclusive
2. The ports share the same clock
3. The memory has a read latency greater than 0 (typically for sequential memories)

```mermaid
flowchart TD
    A["Separate Read/Write Ports"] --> B{"Are enables\nmutually exclusive?"}
    B -->|"Yes"| C{"Same clock?"}
    B -->|"No"| F["Keep separate ports"]
    C -->|"Yes"| D{"Read latency > 0?"}
    C -->|"No"| F
    D -->|"Yes"| E["Combine into ReadWrite Port"]
    D -->|"No"| F
```

The technical implementation involves:

1. Analyzing product terms of enable signals to find complementary expressions
2. Checking for shared clock domains
3. For memories with `readUnderWrite = Undefined`, optimizing when addresses are the same
4. Creating new connections for the inferred read-write ports

Sources: [src/main/scala/firrtl/passes/memlib/InferReadWrite.scala:25-169](), [src/test/scala/firrtlTests/InferReadWriteSpec.scala:53-106]()

### Mask Granularity Resolution

For memories with write masks, the `ResolveMaskGranularity` pass determines:

1. Whether a mask is actually needed (checks if mask signals are redundant with enable signals)
2. The granularity of the mask (bit-level vs. byte-level or other granularity)

```mermaid
flowchart TD
    A["Memory with potential masks"] --> B{"All mask bits = enable?"}
    B -->|"Yes"| C["No mask needed (redundant)"]
    B -->|"No"| D["Calculate mask granularity"]
    D --> E["maskGran = dataWidth / maskBits"]
    E --> F["Annotate memory with maskGran"]
```

The mask granularity is calculated as:
- `maskGran = dataWidth / maskBits`

This value indicates how many data bits each mask bit controls. For example:
- `maskGran = 1`: Bit-level masking (each bit can be masked individually)
- `maskGran = 8`: Byte-level masking (mask controls 8 bits at a time)

Sources: [src/main/scala/firrtl/passes/memlib/ResolveMaskGranularity.scala:87-118]()

## Memory Deduplication

The `ResolveMemoryReference` pass identifies structurally equivalent memories and creates references between them to enable deduplication. Two memories are considered equivalent if they have the same:

1. Depth
2. Width
3. Port types
4. Mask granularity (if applicable)

The pass creates a mapping between equivalent memories, allowing them to share a single implementation. This optimization reduces resource usage when multiple identical memories are used.

The `NoDedupMemAnnotation` can be used to prevent specific memories from being deduplicated.

```mermaid
flowchart TD
    A["Multiple similar memories"] --> B["Compare structure"]
    B --> C{"Equivalent structure?"}
    C -->|"Yes"| D{"Has NoDedupMemAnnotation?"}
    C -->|"No"| F["Keep separate"]
    D -->|"No"| E["Create memory reference"]
    D -->|"Yes"| F
    E --> G["Share implementation"]
```

Sources: [src/main/scala/firrtl/passes/memlib/ResolveMemoryReference.scala:18-87](), [src/test/scala/firrtlTests/ReplSeqMemTests.scala:254-416]()

## Memory Replacement

The `ReplaceMemMacros` pass is responsible for replacing memory definitions with implementation modules. This process involves:

1. Creating blackbox modules that represent the actual memory implementations
2. Creating wrapper modules that adapt between the FIRRTL representation and the blackbox interface
3. Generating configuration information for external memory compilers

```mermaid
flowchart TD
    M["DefAnnotatedMemory"] --> N["Create blackbox module"]
    M --> O["Create wrapper module"]
    N --> P["Add to module list"]
    O --> P
    M --> Q["Add to config info"]
    Q --> R["Generate memory config"]
```

### Memory Wrapper Generation

For each memory, the system generates:

1. A blackbox module representing the actual memory implementation
2. A wrapper module that adapts between the FIRRTL representation and the blackbox interface

The wrapper handles:
- Converting between bundled and flattened types
- Managing masks based on the mask granularity
- Adapting between different port types

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemMacros.scala:30-322]()

### Memory Configuration

The memory configuration is generated for external memory compilers to use. Each memory is described by a `MemConf` object containing:

- Name
- Depth
- Width
- Port types and counts
- Mask granularity

```
name mem_0_ext depth 7 width 16 ports read,write 
```

The configuration is written to a file specified by the `ReplSeqMemAnnotation`.

Sources: [src/main/scala/firrtl/passes/memlib/MemConf.scala:48-101]()

## Memory Management Transform Pipeline

The complete memory management pipeline is implemented as a sequence of transforms in the `ReplSeqMem` class:

1. `LegalizeConnectsOnly`: Prepares the circuit for memory transformation
2. `ToMemIR`: Converts memory representations
3. `ResolveMaskGranularity`: Resolves mask details
4. `RenameAnnotatedMemoryPorts`: Handles port naming
5. `CreateMemoryAnnotations`: Creates annotations for memories
6. `ResolveMemoryReference`: Deduplicates memories
7. `ReplaceMemMacros`: Replaces memories with implementations
8. `WiringTransform`: Handles wiring for the replaced memories
9. `DumpMemoryAnnotations`: Generates final memory descriptions

This sequence ensures that memories are properly analyzed, optimized, and replaced with appropriate implementations.

```mermaid
flowchart TD
    A["Circuit with Memories"] --> B["LegalizeConnectsOnly"]
    B --> C["ToMemIR"]
    C --> D["ResolveMaskGranularity"]
    D --> E["RenameAnnotatedMemoryPorts"]
    E --> F["CreateMemoryAnnotations"]
    F --> G["ResolveMemoryReference"]
    G --> H["ReplaceMemMacros"]
    H --> I["WiringTransform"]
    I --> J["DumpMemoryAnnotations"]
    J --> K["Circuit with Memory Blackboxes"]
    
    L["Configuration File\n(for external tools)"] --- J
```

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:118-164]()

## Configuring Memory Management

The memory management system can be configured using annotations:

### ReplSeqMemAnnotation

This annotation triggers the `ReplSeqMem` transform and specifies the output configuration file.

```
--repl-seq-mem -c:<circuit>:-o:<outputFile>
```

### InferReadWriteAnnotation

This annotation enables the inference of read-write ports.

```
--infer-rw
```

### NoDedupMemAnnotation

This annotation prevents specific memories from being deduplicated.

```scala
NoDedupMemAnnotation(ComponentName("mem_name", ModuleName("module_name", CircuitName("circuit_name"))))
```

### GenVerilogMemBehaviorModelAnno

This annotation controls whether Verilog behavior models are generated for the memories.

```
--gen-mem-verilog <blackbox|full>
```

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:47-103](), [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:128-151]()

## Example Memory Transformation

To understand how the memory management system works in practice, let's trace through a simplified example:

1. Original memory declaration:
```
smem mem : UInt<32>[128]
read mport r = mem[addr_r], clock
write mport w = mem[addr_w], clock
```

2. After InferReadWrite (assuming mutually exclusive enables):
```
smem mem : UInt<32>[128]
readwrite mport rw = mem[addr], clock
```

3. After ReplaceMemMacros:
```
inst mem_ext of mem_ext
inst mem_wrapper of mem_wrapper
mem_wrapper.rw.addr <= addr
mem_wrapper.rw.en <= en
mem_wrapper.rw.clk <= clock
mem_wrapper.rw.wmode <= wmode
rdata <= mem_wrapper.rw.rdata
mem_wrapper.rw.wdata <= wdata
```

4. Generated configuration file:
```
name mem_ext depth 128 width 32 ports rw
```

This example shows how a simple memory is transformed through the pipeline, resulting in a blackbox implementation with a wrapper and a configuration description.

Sources: [src/test/scala/firrtlTests/ReplSeqMemTests.scala:84-119]()

## Conclusion

The FIRRTL memory management system provides a sophisticated framework for optimizing, transforming, and implementing memory elements in hardware designs. By analyzing memory usage patterns, it can apply optimizations like read-write port inference and memory deduplication to reduce resource usage. The system also enables integration with external memory compilers through configuration generation, allowing for target-specific memory implementations.

---

# Page: Black Box Management

# Black Box Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/passes/memlib/CreateMemoryAnnotations.scala](src/main/scala/firrtl/passes/memlib/CreateMemoryAnnotations.scala)
- [src/main/scala/firrtl/passes/memlib/DumpMemoryAnnotations.scala](src/main/scala/firrtl/passes/memlib/DumpMemoryAnnotations.scala)
- [src/main/scala/firrtl/passes/memlib/MemConf.scala](src/main/scala/firrtl/passes/memlib/MemConf.scala)
- [src/main/scala/firrtl/passes/memlib/ReplaceMemMacros.scala](src/main/scala/firrtl/passes/memlib/ReplaceMemMacros.scala)
- [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala](src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala)
- [src/main/scala/firrtl/passes/memlib/ResolveMaskGranularity.scala](src/main/scala/firrtl/passes/memlib/ResolveMaskGranularity.scala)
- [src/main/scala/firrtl/passes/memlib/ResolveMemoryReference.scala](src/main/scala/firrtl/passes/memlib/ResolveMemoryReference.scala)
- [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala](src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala)
- [src/main/scala/firrtl/util/BackendCompilationUtilities.scala](src/main/scala/firrtl/util/BackendCompilationUtilities.scala)
- [src/test/resources/blackboxes/ParameterizedViaHeaderAdderExtModule.v](src/test/resources/blackboxes/ParameterizedViaHeaderAdderExtModule.v)
- [src/test/resources/blackboxes/VerilogHeaderFile.vh](src/test/resources/blackboxes/VerilogHeaderFile.vh)
- [src/test/scala/firrtlTests/ReplSeqMemTests.scala](src/test/scala/firrtlTests/ReplSeqMemTests.scala)
- [src/test/scala/firrtlTests/transforms/BlackBoxSourceHelperSpec.scala](src/test/scala/firrtlTests/transforms/BlackBoxSourceHelperSpec.scala)

</details>



This document explains how the FIRRTL compiler manages external Verilog modules (black boxes) during the compilation process. It covers both general black box source handling and the specialized handling of memory black boxes.

For information about memory transformation (which leverages black box mechanisms), see [Memory Management](#3.5).

## Introduction to Black Boxes

Black boxes in FIRRTL represent external modules with behavior defined outside the FIRRTL ecosystem, typically in Verilog. They allow FIRRTL circuits to interface with pre-existing IP blocks, vendor-specific modules, or hand-optimized implementations.

```mermaid
flowchart TD
    A["FIRRTL Circuit"] --> B["ExtModule Declarations"]
    B --> C["BlackBoxSourceHelper"]
    
    D["BlackBox Sources"] --> |"Resource"| C
    E["Inline Verilog"] --> |"Inline Text"| C
    F["File System"] --> |"Path"| C
    
    C --> G["Target Directory"]
    C --> H["File List"]
    
    G --> I["Verilog Files"]
    
    style A stroke-width:2px
    style C stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala:53-141]()

## Black Box Source Management

The `BlackBoxSourceHelper` transform is responsible for collecting black box sources from various locations and copying them to a target directory for downstream tools like Verilator.

### Black Box Annotations

Black boxes are managed through several annotation types:

| Annotation Type | Description | Usage |
|---------------|------------|-------|
| `BlackBoxTargetDirAnno` | Specifies target directory for black box sources | Used to set where Verilog files are written |
| `BlackBoxResourceAnno` | References a resource on the classpath | For black boxes included with FIRRTL |
| `BlackBoxInlineAnno` | Contains the text of a black box module | For dynamically generated black boxes |
| `BlackBoxPathAnno` | Points to a file in the file system | For referencing existing Verilog files |
| `BlackBoxResourceFileNameAnno` | Specifies name of the file list | Defaults to `firrtl_black_box_resource_files.f` |

Sources: [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala:12-42]()

### Source Collection Process

The `BlackBoxSourceHelper` transform follows these steps:

1. Collect black box annotations and determine the target directory
2. Process `BlackBoxResourceAnno` by copying resources to the target directory
3. Process `BlackBoxPathAnno` by copying files to the target directory
4. Process `BlackBoxInlineAnno` by writing text to files in the target directory
5. Generate a file list referencing all non-header Verilog files
6. Return the unchanged circuit state

```mermaid
sequenceDiagram
    participant FirrtlCompiler as "FIRRTL Compiler"
    participant BBHelper as "BlackBoxSourceHelper"
    participant FS as "File System"
    
    FirrtlCompiler ->> BBHelper: "CircuitState with annotations"
    BBHelper ->> BBHelper: "Collect annotations"
    
    loop For each BlackBoxResourceAnno
        BBHelper ->> BBHelper: "Find resource"
        BBHelper ->> FS: "Write to target directory"
    end
    
    loop For each BlackBoxPathAnno
        BBHelper ->> FS: "Copy file to target directory"
    end
    
    loop For each BlackBoxInlineAnno
        BBHelper ->> FS: "Write text to file"
    end
    
    BBHelper ->> FS: "Generate file list"
    BBHelper ->> FirrtlCompiler: "Return unchanged CircuitState"
```

Sources: [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala:73-142]()

### File List Generation

A key feature of the black box management system is generating a file list (`firrtl_black_box_resource_files.f` by default) that can be used by Verilog simulators:

- Only non-header files (*.v) are included in the file list
- Header files (*.vh, *.svh, *.h) are excluded but still copied to the target directory
- The file list ends with a newline character for compatibility with simulators
- The file list contains canonical paths to avoid duplication issues

Sources: [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala:126-139](), [src/test/scala/firrtlTests/transforms/BlackBoxSourceHelperSpec.scala:196-210]()

## Memory Replacement with Black Boxes

FIRRTL provides a specialized mechanism to replace memory modules with black boxes through the `ReplSeqMem` transform.

### Memory to Black Box Conversion

The `ReplSeqMem` transform performs the following steps:

1. Collects memory instances in the circuit
2. Creates black box replacements for memory modules
3. Generates memory configurations
4. Emits Verilog models for memory black boxes
5. Handles de-duplication of memory modules

```mermaid
flowchart TD
    A["Sequential Memory"] --> B["ReplSeqMem Transform"]
    B --> C["External Memory Module\n(Black Box)"]
    B --> D["Memory Wrapper"]
    B --> E["Memory Configuration"]
    
    F["ReplSeqMemAnnotation"] --> B
    G["NoDedupMemAnnotation"] --> B
    H["GenVerilogMemBehaviorModelAnno"] --> B

    D --> |"interfaces with"| C
    E --> |"configures"| C
    
    I["BlackBoxSourceHelper"] --> J["Memory Verilog Files"]
    C --> I
```

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:118-165]()

### Memory Configuration

Memory configurations are generated through the `MemConf` class and specify:

- Memory name
- Depth
- Width
- Port configuration (read, write, read-write)
- Mask granularity (for masked memories)

These configurations are written to a file specified by the `ReplSeqMemAnnotation`.

Sources: [src/main/scala/firrtl/passes/memlib/MemConf.scala:48-64]()

### Memory Black Box Generation

When the `GenVerilogMemBehaviorModelAnno` annotation is present, the system generates Verilog models for memory black boxes:

- Models can be either full behavioral models or black boxes only
- For behavioral models, includes randomization features for verification
- Handles different types of ports (read, write, read-write)
- Supports masked writing at different granularities

Sources: [src/main/scala/firrtl/passes/memlib/DumpMemoryAnnotations.scala:18-141]()

### Memory De-duplication

The `ResolveMemoryReference` transform identifies identical memories that can be deduplicated:

- Compares memory definitions ignoring names and info fields
- Allows preventing deduplication with `NoDedupMemAnnotation`
- Creates references between identical memory instances

This ensures that only one black box is created for each unique memory configuration, reducing the number of generated modules.

Sources: [src/main/scala/firrtl/passes/memlib/ResolveMemoryReference.scala:18-87]()

## Integration in the FIRRTL Pipeline

The black box management system integrates with the FIRRTL compilation pipeline in several ways.

### BlackBoxSourceHelper Placement

The `BlackBoxSourceHelper` transform is designed to run late in the compilation pipeline:

- It has no prerequisites
- It does not invalidate any other transforms
- It should run after memory transformations
- It's typically among the last transforms to execute before emission

This ensures that all black boxes (including those created by memory transformations) are processed.

Sources: [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala:65-71]()

### Memory Transform Sequence

The `ReplSeqMem` transform includes a sequence of transforms that handle memory replacement:

```mermaid
flowchart LR
    A["ReplSeqMem"] --> B["LegalizeConnectsOnly"]
    B --> C["ToMemIR"]
    C --> D["ResolveMaskGranularity"]
    D --> E["RenameAnnotatedMemoryPorts"]
    E --> F["CreateMemoryAnnotations"]
    F --> G["ResolveMemoryReference"]
    G --> H["ReplaceMemMacros"]
    H --> I["WiringTransform"]
    I --> J["DumpMemoryAnnotations"]
```

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:153-164]()

### Error Handling

The black box management system includes several error handling mechanisms:

- `BlackBoxNotFoundException` for when resources or files can't be found
- Validation of memory configurations and parameters
- Checks for unsupported memory types (e.g., masked memories with complex types)

Sources: [src/main/scala/firrtl/transforms/BlackBoxSourceHelper.scala:44-51](), [src/main/scala/firrtl/passes/memlib/ReplaceMemMacros.scala:23-24]()

## Command Line Interface

The black box management system can be configured through the FIRRTL command line interface:

| Option | Description |
|--------|-------------|
| `--repl-seq-mem -c:<circuit>:-i:<file>:-o:<file>` | Replace sequential memories and generate a configuration file |
| `--gen-mem-verilog <blackbox\|full>` | Generate Verilog model for memories (either blackbox only or full behavioral model) |

Sources: [src/main/scala/firrtl/passes/memlib/ReplaceMemTransform.scala:128-151]()

## Common Use Cases

### Using External Verilog Modules

To include an external Verilog module:

1. Define the module interface in FIRRTL using `extmodule`
2. Create a `BlackBoxPathAnno` or `BlackBoxResourceAnno` pointing to the Verilog implementation
3. Add a `BlackBoxTargetDirAnno` to specify where to copy the files
4. Run the FIRRTL compiler with the `BlackBoxSourceHelper` transform

### Replacing Memories with Custom Implementations

To replace memories with custom black boxes:

1. Add the `ReplSeqMemAnnotation` with the circuit name and output config file
2. Optionally add `NoDedupMemAnnotation` to prevent memory deduplication
3. Run the FIRRTL compiler with the `ReplSeqMem` transform
4. Use the generated configuration file to create custom memory implementations

Sources: [src/test/scala/firrtlTests/ReplSeqMemTests.scala:85-119](), [src/test/scala/firrtlTests/ReplSeqMemTests.scala:254-299]()

---

# Page: Annotation System

# Annotation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/Compiler.scala](src/main/scala/firrtl/Compiler.scala)
- [src/main/scala/firrtl/annotations/Annotation.scala](src/main/scala/firrtl/annotations/Annotation.scala)
- [src/main/scala/firrtl/annotations/AnnotationUtils.scala](src/main/scala/firrtl/annotations/AnnotationUtils.scala)
- [src/main/scala/firrtl/annotations/JsonProtocol.scala](src/main/scala/firrtl/annotations/JsonProtocol.scala)
- [src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala](src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala)
- [src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala](src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala)
- [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala](src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala)
- [src/main/scala/firrtl/stage/FirrtlAnnotations.scala](src/main/scala/firrtl/stage/FirrtlAnnotations.scala)
- [src/main/scala/firrtl/stage/FirrtlCli.scala](src/main/scala/firrtl/stage/FirrtlCli.scala)
- [src/main/scala/firrtl/stage/package.scala](src/main/scala/firrtl/stage/package.scala)
- [src/main/scala/firrtl/transforms/CustomRadixTransform.scala](src/main/scala/firrtl/transforms/CustomRadixTransform.scala)
- [src/test/scala/firrtl/JsonProtocolSpec.scala](src/test/scala/firrtl/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/AnnotationTests.scala](src/test/scala/firrtlTests/AnnotationTests.scala)
- [src/test/scala/firrtlTests/UtilsSpec.scala](src/test/scala/firrtlTests/UtilsSpec.scala)
- [src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala](src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala](src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala)
- [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala](src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala)
- [src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala](src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala)

</details>



The Annotation System is a core framework within the FIRRTL compiler that enables metadata attachment to FIRRTL circuits and ensures this metadata properly propagates through compiler transformations. Annotations allow for customizing compiler behavior, tracking circuit components through transformations, and facilitating communication between compilation passes.

For information about specific annotation types and their usage, see [Annotation Types and Usage](#4.1).

## Architecture Overview

```mermaid
graph TD
    A["Annotations"] --> |"stored in"| B["AnnotationSeq"]
    B --> |"part of"| C["CircuitState"]
    C --> |"input to"| D["Transform.execute()"]
    D --> |"produces"| E["New CircuitState"]
    D --> |"generates"| F["RenameMap"]
    F --> |"passed to"| G["Annotation.update()"]
    G --> |"produces"| H["Updated Annotations"]
    H --> |"stored in"| E
    I["JsonProtocol"] --> |"serializes/deserializes"| A
    
    classDef coreClass fill:#f9f;
    class B,C,F,G coreClass;
```

The Annotation System is built around several key components:

1. **Annotations**: Base trait for all annotation types
2. **AnnotationSeq**: Container holding all annotations
3. **CircuitState**: Holds a circuit alongside its annotations
4. **RenameMap**: Tracks how circuit components are renamed during transformations
5. **Transform.propagateAnnotations**: Updates annotations when circuit changes

Sources: [src/main/scala/firrtl/Compiler.scala:20-254](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/Compiler.scala#L20-L254), [src/main/scala/firrtl/annotations/Annotation.scala:14-171](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/Annotation.scala#L14-L171)

## Annotation Class Hierarchy

```mermaid
classDiagram
    class Annotation {
        <<trait>>
        +update(renames: RenameMap): Seq[Annotation]
        +serialize(): String
        +getTargets(): Seq[Target]
        -extractComponents(ls: Traversable[_]): Traversable[Target]
        -dedup(): Option[(Any, Annotation, ReferenceTarget)]
    }
    
    class NoTargetAnnotation {
        <<trait>>
        +update(renames: RenameMap): Seq[NoTargetAnnotation]
        +getTargets(): Seq[Target]
    }
    
    class SingleTargetAnnotation~T extends Named~ {
        <<trait>>
        +target: T
        +duplicate(n: T): Annotation
        +update(renames: RenameMap): Seq[Annotation]
    }
    
    class MultiTargetAnnotation {
        <<trait>>
        +targets: Seq[Seq[Target]]
        +duplicate(n: Seq[Seq[Target]]): Annotation
        +update(renames: RenameMap): Seq[Annotation]
        +flat(): AnnotationSeq
    }
    
    class DeletedAnnotation {
        +xFormName: String
        +anno: Annotation
        +serialize(): String
    }
    
    Annotation <|-- NoTargetAnnotation
    Annotation <|-- SingleTargetAnnotation
    Annotation <|-- MultiTargetAnnotation
    NoTargetAnnotation <|-- DeletedAnnotation
```

This hierarchy shows the core annotation types in FIRRTL:

- **Annotation**: Base trait defining core functionality, including the `update` method for handling component renames
- **NoTargetAnnotation**: For annotations that don't target any specific circuit components
- **SingleTargetAnnotation**: For annotations targeting a single named component
- **MultiTargetAnnotation**: For annotations targeting multiple components
- **DeletedAnnotation**: Represents an annotation deleted by a transform

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:14-171](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/Annotation.scala#L14-L171)

## Core Components

### AnnotationSeq

`AnnotationSeq` is a wrapper around a sequence of annotations that provides a consistent interface for annotation collections:

```scala
class AnnotationSeq private (underlying: Seq[Annotation]) {
  def toSeq: Seq[Annotation] = underlying
}

object AnnotationSeq {
  def apply(xs: Seq[Annotation]): AnnotationSeq = new AnnotationSeq(xs)
}
```

This class is used throughout the FIRRTL compiler as the standard container for annotations.

Source: [src/main/scala/firrtl/Compiler.scala:21-26](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/Compiler.scala#L21-L26)

### CircuitState

`CircuitState` holds a circuit, its form, annotations, and an optional `RenameMap`:

```scala
case class CircuitState(
  circuit: Circuit,
  form: CircuitForm,
  annotations: AnnotationSeq,
  renames: Option[RenameMap]) {

  def emittedCircuitOption: Option[EmittedCircuit]
  def getEmittedCircuit: EmittedCircuit
  def emittedComponents: Seq[EmittedComponent]
  def deletedAnnotations: Seq[Annotation]
  def resolvePaths(targets: Seq[CompleteTarget]): CircuitState
  def resolvePathsOf(annoClasses: Class[_]*): CircuitState
  def getAnnotationsOf(annoClasses: Class[_]*): AnnotationSeq
}
```

Key methods include:
- `emittedComponents`: Extract emitted components from annotations
- `resolvePathsOf`: Resolve paths for annotations of specific classes
- `getAnnotationsOf`: Get annotations of specific classes

Source: [src/main/scala/firrtl/Compiler.scala:37-91](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/Compiler.scala#L37-L91)

## Annotation Types

### Base Annotation Trait

The base `Annotation` trait defines the core functionality:

```scala
trait Annotation extends Product {
  def update(renames: RenameMap): Seq[Annotation]
  def serialize: String = this.toString
  def getTargets: Seq[Target]
  private[firrtl] def dedup: Option[(Any, Annotation, ReferenceTarget)] = None
}
```

Key methods:
- `update`: Updates the annotation when components are renamed
- `getTargets`: Returns all targets referenced by the annotation
- `serialize`: Provides a string representation of the annotation
- `dedup`: Used for annotation deduplication (when modules are deduplicated)

Source: [src/main/scala/firrtl/annotations/Annotation.scala:14-57](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/Annotation.scala#L14-L57)

### NoTargetAnnotation

`NoTargetAnnotation` is for annotations that don't target any specific circuit component:

```scala
trait NoTargetAnnotation extends Annotation {
  def update(renames: RenameMap): Seq[NoTargetAnnotation] = Seq(this)
  override def getTargets: Seq[Target] = Seq.empty
}
```

Since these annotations don't target any component, their `update` method simply returns the annotation itself and `getTargets` returns an empty sequence.

Source: [src/main/scala/firrtl/annotations/Annotation.scala:62-66](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/Annotation.scala#L62-L66)

### SingleTargetAnnotation

`SingleTargetAnnotation` is for annotations that target a single circuit component:

```scala
trait SingleTargetAnnotation[T <: Named] extends Annotation {
  val target: T
  override def getTargets: Seq[Target] = Seq(target)
  def duplicate(n: T): Annotation
  def update(renames: RenameMap): Seq[Annotation] = {
    // Complex update logic omitted
  }
}
```

Key aspects:
- `target`: The circuit component targeted by the annotation
- `duplicate`: Creates a new instance of the annotation with a different target
- `update`: Updates the annotation based on renames (complex logic handles various cases)

Source: [src/main/scala/firrtl/annotations/Annotation.scala:68-113](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/Annotation.scala#L68-L113)

### MultiTargetAnnotation

`MultiTargetAnnotation` is for annotations that target multiple circuit components:

```scala
trait MultiTargetAnnotation extends Annotation {
  def targets: Seq[Seq[Target]]
  override def getTargets: Seq[Target] = targets.flatten
  def duplicate(n: Seq[Seq[Target]]): Annotation
  def update(renames: RenameMap): Seq[Annotation] = Seq(duplicate(targets.map(ts => ts.flatMap(renames(_)))))
  def flat(): AnnotationSeq
}
```

Key aspects:
- `targets`: Contains a nested sequence of targets
- `duplicate`: Creates a new instance with different targets
- `update`: Creates a new annotation with all targets updated based on renames
- `flat`: Creates multiple annotations by "flattening" when targets are renamed to multiple targets

Source: [src/main/scala/firrtl/annotations/Annotation.scala:115-162](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/Annotation.scala#L115-L162)

## Annotation Propagation

The Transform class includes crucial logic for propagating annotations during transforms:

```mermaid
flowchart TD
    A["Transform.runTransform(state)"] --> B["Transform.prepare(state)"]
    B --> C["Transform.execute(state)"]
    C --> D["Result CircuitState"]
    D --> E["Transform.remapAnnotations(result, logger)"]
    E --> F["propagateAnnotations(annos, renames)"]
    F --> G["For each annotation"]
    G --> H{"Has renames?"}
    H -- "Yes" --> I["anno.update(renames)"]
    H -- "No" --> J["Keep original anno"]
    I --> K["Add to result, avoiding duplicates"]
    J --> L["Add to result"]
    K --> M["Final annotated CircuitState"]
    L --> M
```

The propagation happens in two key methods:

1. `Transform.remapAnnotations`: Calls `propagateAnnotations` with the annotations and renames

2. `Transform.propagateAnnotations`: Updates each annotation using its `update` method with the provided `RenameMap`

This ensures that annotations remain correctly attached to their targeted components even as those components are transformed or renamed.

Sources: [src/main/scala/firrtl/Compiler.scala:215-254](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/Compiler.scala#L215-L254), [src/main/scala/firrtl/Compiler.scala:341-351](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/Compiler.scala#L341-L351)

## Targeting System

FIRRTL provides two targeting systems to reference circuit components:

```mermaid
classDiagram
    class Named {
        <<trait>>
        +serialize(): String
    }
    
    class CircuitName {
        +name: String
        +serialize(): String
    }
    
    class ModuleName {
        +name: String
        +circuit: CircuitName
        +serialize(): String
    }
    
    class ComponentName {
        +name: String
        +module: ModuleName
        +serialize(): String
    }
    
    class Target {
        <<trait>>
        +serialize(): String
        +toNamed(): Named
    }
    
    class CircuitTarget {
        +circuit: String
        +toNamed(): CircuitName
        +module(m: String): ModuleTarget
    }
    
    class ModuleTarget {
        +circuit: String
        +module: String
        +toNamed(): ModuleName
        +ref(r: String): ReferenceTarget
    }
    
    class ReferenceTarget {
        +circuit: String
        +module: String
        +ref: String
        +component: TargetToken
        +toNamed(): ComponentName
    }
    
    Named <|-- CircuitName
    Named <|-- ModuleName
    Named <|-- ComponentName
    
    Target <|-- CircuitTarget
    CircuitTarget <|-- ModuleTarget
    ModuleTarget <|-- ReferenceTarget
```

### Legacy Named System

The legacy system uses `CircuitName`, `ModuleName`, and `ComponentName` classes, which form a hierarchy:

- `CircuitName`: References a circuit by name
- `ModuleName`: References a module within a circuit
- `ComponentName`: References a component within a module

### Modern Target System

The modern system uses `CircuitTarget`, `ModuleTarget`, `InstanceTarget`, and `ReferenceTarget`:

- `CircuitTarget`: References a circuit
- `ModuleTarget`: References a module
- `InstanceTarget`: References a module instance
- `ReferenceTarget`: References a component

The modern system provides greater precision for targeting components, especially across module instances.

## Annotation Serialization

The `JsonProtocol` object handles serialization and deserialization of annotations to/from JSON format:

```mermaid
flowchart LR
    A["Annotations"] --> B["JsonProtocol.serialize()"]
    B --> C["JSON String"]
    C --> D["JsonProtocol.deserialize()"]
    D --> E["Annotations"]
    
    F["Annotation Types"] --> G["Custom Serializers"]
    G --> B
    G --> D
```

Key methods include:

- `serialize`: Converts annotations to a JSON string
- `deserialize`: Converts a JSON string back to annotations
- `serializeTry`: Version of `serialize` with error handling
- `deserializesTry`: Version of `deserialize` with error handling
- `serializeRecover`: Attempts to serialize all annotations, replacing ones that fail with `UnserializeableAnnotation`

The `JsonProtocol` object includes numerous custom serializers for different FIRRTL types, ensuring that even complex objects can be properly serialized.

Sources: [src/main/scala/firrtl/annotations/JsonProtocol.scala:29-404](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/annotations/JsonProtocol.scala#L29-L404)

## Annotation Usage Example

Here's how annotations can be used to customize compiler behavior:

```scala
// 1. Define a custom annotation
case class MyCustomAnnotation(target: ReferenceTarget, value: Int) 
  extends SingleTargetAnnotation[ReferenceTarget] {
  
  def duplicate(newTarget: ReferenceTarget): Annotation = copy(target = newTarget)
}

// 2. Create the annotation
val anno = MyCustomAnnotation(
  CircuitTarget("Top").module("MyModule").ref("myWire"),
  42
)

// 3. Add to an AnnotationSeq
val annos = AnnotationSeq(Seq(anno))

// 4. Create a CircuitState with the annotation
val state = CircuitState(circuit, form, annos)

// 5. Access the annotation in a transform
def execute(state: CircuitState): CircuitState = {
  val myAnnos = state.annotations.collect { 
    case a: MyCustomAnnotation => a 
  }
  
  // Use the annotations to customize the transform
  // ...
  
  // Return updated state
  state.copy(circuit = newCircuit)
}
```

## Common Annotation Types

FIRRTL includes several built-in annotation types:

| Annotation Type | Purpose | Source File |
|-----------------|---------|-------------|
| `EmitCircuitAnnotation` | Specify circuit emission format | `firrtl/EmitterAnnotations.scala` |
| `RunFirrtlTransformAnnotation` | Specify a transform to run | `firrtl/stage/FirrtlAnnotations.scala` |
| `NoCircuitDedupAnnotation` | Disable circuit deduplication | `firrtl/transforms/DedupAnnotations.scala` |
| `DontTouchAnnotation` | Prevent optimization of a component | `firrtl/transforms/DontTouchAnnotation.scala` |
| `FirrtlCircuitAnnotation` | Contain a FIRRTL circuit | `firrtl/stage/FirrtlAnnotations.scala` |
| `InfoModeAnnotation` | Specify info mode for parsing | `firrtl/stage/FirrtlAnnotations.scala` |
| `NoCommonSubexpressionEliminationAnnotation` | Disable CSE | `firrtl/passes/CommonSubexpressionElimination.scala` |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:15-407](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/stage/FirrtlAnnotations.scala#L15-L407), [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala:12-13](https://github.com/chipsalliance/firrtl/blob/main/src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala#L12-L13)

## Best Practices

When working with the Annotation System, follow these practices:

1. **Choose the Right Base Class**:
   - Use `NoTargetAnnotation` for compiler-wide settings
   - Use `SingleTargetAnnotation` for annotating individual components
   - Use `MultiTargetAnnotation` for annotations that relate multiple components

2. **Implement `update` Correctly**:
   - If you extend the base traits, the `update` method is implemented for you
   - For custom update behavior, ensure you handle all rename scenarios

3. **Make Annotations Serializable**:
   - Ensure custom annotations can be serialized to/from JSON
   - For complex types, use `HasSerializationHints` to provide additional type information

4. **Leverage `CircuitState` Methods**:
   - Use `getAnnotationsOf` to retrieve specific annotation types
   - Use `resolvePathsOf` to resolve paths for specific annotation classes

5. **Testing Annotations**:
   - Test annotation propagation through relevant transforms
   - Verify that annotations update correctly when targeted components are renamed

Sources: [src/test/scala/firrtlTests/AnnotationTests.scala:30-650](https://github.com/chipsalliance/firrtl/blob/main/src/test/scala/firrtlTests/AnnotationTests.scala#L30-L650), [src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala:1-90](https://github.com/chipsalliance/firrtl/blob/main/src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala#L1-L90)

---

# Page: Annotation Types and Usage

# Annotation Types and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/Compiler.scala](src/main/scala/firrtl/Compiler.scala)
- [src/main/scala/firrtl/annotations/Annotation.scala](src/main/scala/firrtl/annotations/Annotation.scala)
- [src/main/scala/firrtl/annotations/AnnotationUtils.scala](src/main/scala/firrtl/annotations/AnnotationUtils.scala)
- [src/main/scala/firrtl/annotations/JsonProtocol.scala](src/main/scala/firrtl/annotations/JsonProtocol.scala)
- [src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala](src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala)
- [src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala](src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala)
- [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala](src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala)
- [src/main/scala/firrtl/stage/FirrtlAnnotations.scala](src/main/scala/firrtl/stage/FirrtlAnnotations.scala)
- [src/main/scala/firrtl/stage/FirrtlCli.scala](src/main/scala/firrtl/stage/FirrtlCli.scala)
- [src/main/scala/firrtl/stage/package.scala](src/main/scala/firrtl/stage/package.scala)
- [src/main/scala/firrtl/transforms/CustomRadixTransform.scala](src/main/scala/firrtl/transforms/CustomRadixTransform.scala)
- [src/test/scala/firrtl/JsonProtocolSpec.scala](src/test/scala/firrtl/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/AnnotationTests.scala](src/test/scala/firrtlTests/AnnotationTests.scala)
- [src/test/scala/firrtlTests/UtilsSpec.scala](src/test/scala/firrtlTests/UtilsSpec.scala)
- [src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala](src/test/scala/firrtlTests/annotationTests/JsonProtocolSpec.scala)
- [src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala](src/test/scala/firrtlTests/passes/InferTypesFlowsAndKindsSpec.scala)
- [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala](src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala)
- [src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala](src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala)

</details>



This document explains the FIRRTL annotation system, which provides a mechanism to attach metadata to circuit components and control compiler behavior throughout the transformation process. Annotations are used to customize compilation, preserve information through transformations, and enable precise control over how circuits are modified and emitted.

For information about the overall annotation system within the FIRRTL compilation pipeline, see [Annotation System](#4).

## Core Annotation Types

The FIRRTL annotation system is built on a hierarchical structure of types, each serving different purposes.

```mermaid
classDiagram
    class Annotation {
        <<trait>>
        +update(renames: RenameMap): Seq[Annotation]
        +serialize(): String
        +getTargets(): Seq[Target]
    }
    class NoTargetAnnotation {
        <<trait>>
        +update(renames: RenameMap): Seq[NoTargetAnnotation]
    }
    class SingleTargetAnnotation~T~ {
        <<trait>>
        +target: T
        +duplicate(n: T): Annotation
    }
    class MultiTargetAnnotation {
        <<trait>>
        +targets: Seq[Seq[Target]]
        +duplicate(n: Seq[Seq[Target]]): Annotation
    }
    
    Annotation <|-- NoTargetAnnotation
    Annotation <|-- SingleTargetAnnotation
    Annotation <|-- MultiTargetAnnotation
    
    class DeletedAnnotation {
        +xFormName: String
        +anno: Annotation
    }
    
    NoTargetAnnotation <|-- DeletedAnnotation
    
    class FirrtlOption {
        <<trait>>
    }
    
    NoTargetAnnotation <|-- FirrtlOption
    
    class HasSerializationHints {
        <<trait>>
        +typeHints: Seq[Class[_]]
    }
    
    Annotation <|-- HasSerializationHints
```

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:14-57](). [src/main/scala/firrtl/annotations/Annotation.scala:62-66](). [src/main/scala/firrtl/annotations/Annotation.scala:69-113](). [src/main/scala/firrtl/annotations/Annotation.scala:116-162](). [src/main/scala/firrtl/stage/package.scala:17-20]().

### Base Annotation Trait

All annotations extend the `Annotation` trait, which defines the fundamental interface:

```scala
trait Annotation extends Product {
  def update(renames: RenameMap): Seq[Annotation]
  def serialize: String = this.toString
  def getTargets: Seq[Target]
}
```

The key method is `update`, which determines how an annotation responds when circuit components are renamed during transformations.

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:14-57]().

### NoTargetAnnotation

`NoTargetAnnotation` is for annotations that don't target specific circuit components:

```scala
trait NoTargetAnnotation extends Annotation {
  def update(renames: RenameMap): Seq[NoTargetAnnotation] = Seq(this)
}
```

These annotations typically configure global compiler behavior and pass through transforms unchanged. Examples include:

- Compiler configuration options (`FirrtlOption`)
- Optimization settings (`NoCommonSubexpressionEliminationAnnotation`)
- Command-line flags

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:62-66](). [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala:12]().

### SingleTargetAnnotation

`SingleTargetAnnotation` targets a single named component in the circuit:

```scala
trait SingleTargetAnnotation[T <: Named] extends Annotation {
  val target: T
  def duplicate(n: T): Annotation
}
```

When the targeted component is renamed during transformation, the annotation updates to refer to the new name using the `duplicate` method. Examples include:

- `DontTouchAnnotation` - prevents components from being modified
- Component metadata annotations

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:69-113](). [src/test/scala/firrtlTests/AnnotationTests.scala:491-496]().

### MultiTargetAnnotation

`MultiTargetAnnotation` can target multiple components and handles updates for all of them:

```scala
trait MultiTargetAnnotation extends Annotation {
  def targets: Seq[Seq[Target]]
  def duplicate(n: Seq[Seq[Target]]): Annotation
}
```

This is useful for annotations that establish relationships between multiple components.

Sources: [src/main/scala/firrtl/annotations/Annotation.scala:116-162]().

## Targeting Circuit Components

Annotations use the Target API to specify which components they target. This allows precise referencing of everything from entire circuits to specific fields within a module instance.

```mermaid
classDiagram
    class Target {
        <<abstract>>
        +serialize(): String
    }
    
    class GenericTarget {
        +circuit: String
        +module: Option[String]
        +path: Seq[~Instance, OfModule~]
        +ref: Option[String]
        +component: Seq[TargetToken]
    }
    
    class CircuitTarget {
        +circuit: String
    }
    
    class ModuleTarget {
        +circuit: String
        +module: String
    }
    
    class InstanceTarget {
        +circuit: String
        +module: String
        +path: Seq[~Instance, OfModule~]
        +instance: String
        +ofModule: String
    }
    
    class ReferenceTarget {
        +circuit: String
        +module: String
        +path: Seq[~Instance, OfModule~]
        +ref: String
        +component: Seq[TargetToken]
    }
    
    Target <|-- GenericTarget
    GenericTarget <|-- CircuitTarget
    GenericTarget <|-- ModuleTarget
    GenericTarget <|-- InstanceTarget
    GenericTarget <|-- ReferenceTarget
    
    class IsModule {
        <<trait>>
    }
    class IsMember {
        <<trait>>
    }
    class CompleteTarget {
        <<trait>>
    }
    
    IsModule <|-- CircuitTarget
    IsModule <|-- ModuleTarget
    IsModule <|-- InstanceTarget
    
    IsMember <|-- ReferenceTarget
    IsMember <|-- InstanceTarget
    
    CompleteTarget <|-- CircuitTarget
    CompleteTarget <|-- ModuleTarget
    CompleteTarget <|-- InstanceTarget
    CompleteTarget <|-- ReferenceTarget
```

Sources: [src/main/scala/firrtl/annotations/JsonProtocol.scala:95-157]().

### Target Types

- **CircuitTarget**: Refers to an entire circuit (`~Circuit`)
- **ModuleTarget**: Refers to a module in a circuit (`~Circuit|Module`)
- **InstanceTarget**: Refers to an instance of a module (`~Circuit|Module/Instance:ModType`)
- **ReferenceTarget**: Refers to a component within a module (`~Circuit|Module>component`)

Targets can be serialized to strings and deserialized back into Target objects, allowing annotations to be saved and loaded.

Sources: [src/main/scala/firrtl/annotations/JsonProtocol.scala:95-157]().

## Annotation Lifecycle

Annotations travel through the FIRRTL compilation process, being created, updated, and sometimes deleted as the circuit is transformed.

```mermaid
flowchart TD
    A["Input Annotations"] --> B["CircuitState"]
    B --> C["Transform"]
    C --> D["Transform Reads Annotations"]
    D --> E["Transform Modifies Circuit"]
    E --> F["Create RenameMap"]
    F --> G["Update Annotations via update()"]
    G --> H["New CircuitState"]
    H --> I{"More Transforms?"}
    I -- Yes --> C
    I -- No --> J["Final CircuitState"]
    J --> K["Emission with Annotations"]
    
    L["Command Line Options"] --> A
    M["Annotation Files (.anno.json)"] --> A
    N["Programmatic API"] --> A
```

Sources: [src/main/scala/firrtl/Compiler.scala:214-254](). [src/main/scala/firrtl/Compiler.scala:348-351]().

### Creation

Annotations may be created from:
1. Command-line options through `FirrtlCli` options
2. Annotation files (`.anno.json`) loaded via `JsonProtocol.deserialize`
3. Programmatically when building a circuit
4. By transforms during compilation

Sources: [src/main/scala/firrtl/stage/FirrtlCli.scala:15-34](). [src/main/scala/firrtl/annotations/JsonProtocol.scala:290-292]().

### Propagation Through Transforms

The `runTransform` method in `Transform` is responsible for propagating annotations:

1. The transform receives a `CircuitState` containing annotations
2. It applies its transformation to create a new state
3. The `remapAnnotations` method updates annotations with the rename map
4. The result is a new `CircuitState` with updated annotations

```scala
final def runTransform(state: CircuitState): CircuitState = {
  val result = execute(prepare(state))
  Transform.remapAnnotations(result, logger)
}
```

Sources: [src/main/scala/firrtl/Compiler.scala:348-351](). [src/main/scala/firrtl/Compiler.scala:214-254]().

### RenameMap and Component Changes

The `RenameMap` is crucial for annotation propagation. It tracks how components are renamed during transformations:

```mermaid
flowchart LR
    subgraph "Example: Renaming"
        A["Target: ~Circuit|Module>wire"] --> B["RenameMap"]
        B --> C["Seq(~Circuit|Module>wire_renamed)"]
        D["Original Annotation"] --> E["update()"]
        E --> F["Updated Annotation"]
        B --> E
    end
    
    subgraph "Example: Splitting"
        G["Target: ~Circuit|Module>bundle"] --> H["RenameMap"]
        H --> I["Seq(~Circuit|Module>bundle_field1, ~Circuit|Module>bundle_field2)"]
        J["Original Annotation"] --> K["update()"]
        K --> L["Multiple Annotations"]
        H --> K
    end
    
    subgraph "Example: Deletion"
        M["Target: ~Circuit|Module>deadcode"] --> N["RenameMap"]
        N --> O["Empty Seq()"]
        P["Original Annotation"] --> Q["update()"]
        Q --> R["DeletedAnnotation"]
        N --> Q
    end
```

When circuit components change:
- **Rename**: Component gets a new name → Annotation updates to reference the new name
- **Split**: Component is broken into pieces → Annotation may generate multiple annotations
- **Delete**: Component is removed → Annotation may be deleted or wrapped in a `DeletedAnnotation`

Sources: [src/main/scala/firrtl/Compiler.scala:214-254](). [src/main/scala/firrtl/annotations/Annotation.scala:166-168]().

## Common Annotation Categories

FIRRTL uses annotations for many purposes across the compilation process. Here are the main categories:

### Transform Control Annotations

These annotations influence which transforms run and how they behave:

| Annotation | Purpose |
|------------|---------|
| `RunFirrtlTransformAnnotation` | Explicitly runs a specified transform |
| `NoCircuitDedupAnnotation` | Disables module deduplication |
| `NoCommonSubexpressionEliminationAnnotation` | Disables CSE optimization |
| `CurrentFirrtlStateAnnotation` | Indicates transforms already run |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:214-234](). [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala:12](). [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:373-376]().

### Circuit Metadata Annotations

These annotations provide additional information about circuit components:

| Annotation | Purpose |
|------------|---------|
| `DontTouchAnnotation` | Prevents modification of the targeted component |
| `MemoryInitAnnotation` | Provides initial memory contents |
| `PinAnnotation` | Marks signals to be preserved as ports |
| `CustomRadixDefAnnotation` | Specifies custom signal display formats |

Sources: [src/test/scala/firrtlTests/AnnotationTests.scala:507-508](). [src/main/scala/firrtl/transforms/CustomRadixTransform.scala:19-20]().

### Emitter Configuration Annotations

These annotations control code generation:

| Annotation | Purpose |
|------------|---------|
| `EmitCircuitAnnotation` | Emits the entire circuit |
| `EmitAllModulesAnnotation` | Emits each module separately |
| `OutputFileAnnotation` | Specifies the output file |
| `EmittedCircuitAnnotation` | Carries emitted circuit output |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:107-122](). [src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala:42-47]().

## Working with Annotations

### Writing Custom Annotations

To create a custom annotation:

1. Choose the appropriate base trait:
   - `NoTargetAnnotation` for global settings
   - `SingleTargetAnnotation` for targeting one component
   - `MultiTargetAnnotation` for targeting multiple components

2. Implement the required methods:
   - For `SingleTargetAnnotation`: implement `duplicate()`
   - For `MultiTargetAnnotation`: implement `targets` and `duplicate()`

3. Add serialization support if needed:
   - Implement `HasSerializationHints` if your annotation contains complex types

Example custom annotation:

```scala
case class MyCustomAnnotation(target: ReferenceTarget, value: String) 
    extends SingleTargetAnnotation[ReferenceTarget] {
  def duplicate(newTarget: ReferenceTarget) = copy(target = newTarget)
}
```

Sources: [src/test/scala/firrtlTests/AnnotationTests.scala:491-496](). [src/main/scala/firrtl/annotations/Annotation.scala:20-26]().

### Serialization & Deserialization

Annotations are serialized to JSON via the `JsonProtocol` object:

```scala
// Serialize annotations to a JSON string
val jsonString = JsonProtocol.serialize(annotations)

// Deserialize JSON back to annotations
val annotations = JsonProtocol.deserialize(jsonString)
```

The `JsonProtocol` class handles complex types like `Circuit`, `Statement`, and `Expression` through custom serializers.

For annotations with complex types, implement `HasSerializationHints`:

```scala
case class ComplexAnnotation(param: MyComplexType) 
    extends NoTargetAnnotation with HasSerializationHints {
  def typeHints = Seq(param.getClass)
}
```

Sources: [src/main/scala/firrtl/annotations/JsonProtocol.scala:238-244](). [src/main/scala/firrtl/annotations/JsonProtocol.scala:290-292](). [src/test/scala/firrtl/JsonProtocolSpec.scala:23-26]().

### Debugging Annotations

When working with annotations, these techniques can help with debugging:

1. Inspect the current annotations in `CircuitState.annotations`
2. Check for deleted annotations in `CircuitState.deletedAnnotations`
3. Trace how annotations propagate by examining rename maps
4. Use `JsonProtocol.serializeRecover` to serialize annotations that might otherwise fail

```scala
// Safely serialize annotations, wrapping problematic ones in UnserializeableAnnotation
val safeJson = JsonProtocol.serializeRecover(annotations)
```

Sources: [src/main/scala/firrtl/Compiler.scala:59-60](). [src/main/scala/firrtl/annotations/JsonProtocol.scala:271-282]().

## Custom Command-Line Annotations

FIRRTL's command-line interface relies heavily on annotations. Custom annotations can integrate with the command-line interface by implementing `HasShellOptions`:

```mermaid
flowchart TD
    A["Command Line Args"] --> B["ShellOption"]
    B --> C["toAnnotationSeq()"]
    C --> D["Annotation Objects"]
    D --> E["FirrtlStage"]
    E --> F["Transformed Circuit"]
```

Example of a command-line annotation definition:

```scala
case object MyCustomFlag extends NoTargetAnnotation with HasShellOptions {
  val options = Seq(
    new ShellOption[Unit](
      longOption = "my-custom-flag",
      toAnnotationSeq = _ => Seq(this),
      helpText = "Enables my custom behavior"
    )
  )
}
```

Sources: [src/main/scala/firrtl/stage/FirrtlCli.scala:15-38](). [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala:22-28]().

## Annotation Examples

Here are some common annotation usage patterns:

### Preventing Optimization of a Component

```scala
// Create a DontTouchAnnotation for a specific target
val dontTouchAnnotation = DontTouchAnnotation(
  CircuitTarget("MyCircuit").module("MyModule").ref("mySignal")
)
```

### Configuring the Emitter

```scala
// Emit the circuit as Verilog
val emitAnnotation = EmitCircuitAnnotation(classOf[VerilogEmitter])

// Specify an output file
val outputFileAnnotation = OutputFileAnnotation("mydesign.v")
```

### Adding Custom Metadata

```scala
// Custom annotation to specify timing constraints
case class TimingConstraintAnnotation(
  target: ReferenceTarget, 
  maxDelay: Double
) extends SingleTargetAnnotation[ReferenceTarget] {
  def duplicate(newTarget: ReferenceTarget) = copy(target = newTarget)
}
```

Sources: [src/test/scala/firrtlTests/AnnotationTests.scala:91](). [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:107-122]().

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/LoweringCompilers.scala](src/main/scala/firrtl/LoweringCompilers.scala)
- [src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala](src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala)
- [src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala](src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala)
- [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala](src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala)
- [src/main/scala/firrtl/stage/FirrtlAnnotations.scala](src/main/scala/firrtl/stage/FirrtlAnnotations.scala)
- [src/main/scala/firrtl/stage/FirrtlCli.scala](src/main/scala/firrtl/stage/FirrtlCli.scala)
- [src/main/scala/firrtl/stage/package.scala](src/main/scala/firrtl/stage/package.scala)
- [src/main/scala/firrtl/transforms/CustomRadixTransform.scala](src/main/scala/firrtl/transforms/CustomRadixTransform.scala)
- [src/test/scala/firrtlTests/AttachSpec.scala](src/test/scala/firrtlTests/AttachSpec.scala)
- [src/test/scala/firrtlTests/CompilerTests.scala](src/test/scala/firrtlTests/CompilerTests.scala)
- [src/test/scala/firrtlTests/UtilsSpec.scala](src/test/scala/firrtlTests/UtilsSpec.scala)
- [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala](src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala)
- [src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala](src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala)

</details>



The FIRRTL compiler provides a robust command-line interface (CLI) for transforming hardware descriptions from high-level to lower-level representations. This page documents how to use the FIRRTL command-line tool, including available options, formats, and configuration mechanisms. For information about programmatic use of FIRRTL, see the Compiler Architecture page ([3.1](#3.1)).

## Overview

The FIRRTL command-line interface allows users to:
- Compile FIRRTL source code to various output formats (Verilog, SystemVerilog, etc.)
- Apply specific transformations to the FIRRTL circuit
- Configure the compilation process through annotations
- Control optimization levels and passes

```mermaid
flowchart TD
    CommandLine["Command Line Arguments"] --> FirrtlMain
    FirrtlMain --> AnnotationSystem["Annotation Collection"]
    AnnotationSystem --> Transformations["Transformation Pipeline"]
    Transformations --> Emission["Output Emission"]
    Emission --> OutputFile["Generated Files"]
    
    subgraph "Core Components"
        FirrtlMain["FirrtlMain/FirrtlStage"]
        FirrtlCli["FirrtlCli"]
        AnnotationClasses["FirrtlAnnotations"]
    end
    
    FirrtlCli -- "defines options" --> FirrtlMain
    AnnotationClasses -- "creates from args" --> AnnotationSystem
```

Sources: [src/main/scala/firrtl/stage/FirrtlCli.scala:1-38](), [src/main/scala/firrtl/stage/package.scala:1-43](), [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala:1-130]()

## Basic Usage

The FIRRTL compiler is invoked through the `firrtl` command with various options:

```
firrtl -i input.fir -o output -X <compiler> [options]
```

Where:
- `-i` specifies the input FIRRTL file
- `-o` specifies the output filename (without extension)
- `-X` selects the compiler/emitter to use

## Input Options

FIRRTL supports multiple ways to provide input for compilation:

| Option | Description | Example |
|--------|-------------|---------|
| `-i`, `--input-file` | Specify a FIRRTL (.fir) or ProtoBuf (.pb) input file | `-i circuit.fir` |
| `-I`, `--input-directory` | Read protobuf files from a directory | `-I protobuf/` |
| `--firrtl-source` | Provide FIRRTL code directly as a string | `--firrtl-source "circuit Top: module Top: input a: UInt<1>"` |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:34-101]()

## Output Options

You can control the output of the FIRRTL compiler using these options:

| Option | Description | Example |
|--------|-------------|---------|
| `-o`, `--output-file` | Specify the output file name | `-o mydesign` |
| `-E` | Emit circuit in specified format | `-E verilog` |
| `-e` | Emit each module in a separate file | `-e verilog` |
| `-P` | Emit circuit in Protocol Buffer format | `-P high` |
| `-p` | Emit each module in separate Protocol Buffer files | `-p high` |
| `--info-mode` | Control source info handling | `--info-mode=ignore` |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:104-161](), [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala:180-291]()

## Compiler Selection

FIRRTL supports multiple compiler targets that determine how the circuit is processed:

```mermaid
flowchart LR
    ChirrtlForm[ChirrtlForm] -->|"-X none"| HighForm
    HighForm[HighForm] -->|"-X high"| MidForm
    MidForm[MidForm] -->|"-X middle"| LowForm[LowForm]
    LowForm -->|"-X low"| LowFormOpt["LowFormOptimized"]
    LowForm -->|"-X verilog"| Verilog
    LowFormOpt -->|"-X sverilog"| SystemVerilog
    
    subgraph "Verilog Variants"
        Verilog["Verilog Emitter"]
        MVerilog["Minimum Verilog Emitter (-X mverilog)"]
        SystemVerilog["SystemVerilog Emitter"]
    end
```

The `-X` option specifies the compiler to use:

| Compiler Option | Description | Output Extension |
|-----------------|-------------|------------------|
| `none` | CHIRRTL (Chisel IR) form | `.fir` |
| `mhigh` | Minimal High FIRRTL form | `.mhi.fir` |
| `high` | High FIRRTL form | `.hi.fir` |
| `middle` | Middle FIRRTL form | `.mid.fir` |
| `low` | Low FIRRTL form | `.lo.fir` |
| `verilog` | Standard Verilog | `.v` |
| `mverilog` | Minimum Verilog (less optimized) | `.v` |
| `sverilog` | SystemVerilog | `.sv` |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:187-234](), [src/main/scala/firrtl/LoweringCompilers.scala:110-180](), [src/main/scala/firrtl/backends/firrtl/FirrtlEmitter.scala:53-59](), [src/main/scala/firrtl/backends/proto/ProtoBufEmitter.scala:100-147]()

## Transform Options

Transformations can be enabled or disabled with specific options:

| Option | Description |
|--------|-------------|
| `--no-dce` | Disable dead code elimination |
| `--no-cse` | Disable common subexpression elimination |
| `--dont-fold <primop>` | Disable folding of specific primitive operations |
| `--allow-unrecognized-annotations` | Permit annotation files to contain unrecognized annotations |
| `--start-from <form>` | Start compilation from a specific form, skipping earlier transforms |
| `--custom-transforms <class>` | Run specific custom transforms during compilation |
| `--change-name-case <lower|upper>` | Convert all FIRRTL names to specified case |

Sources: [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:330-408](), [src/main/scala/firrtl/passes/CommonSubexpressionElimination.scala:11-69]()

## Custom Radix Options

FIRRTL supports generating custom radix configurations for waveform viewers:

| Option | Description |
|--------|-------------|
| `--wave-viewer-script <format>` | Generate scripts/config for waveform viewers (e.g., json) |

Sources: [src/main/scala/firrtl/transforms/CustomRadixTransform.scala:18-115](), [src/test/scala/firrtlTests/transforms/CustomRadixTransformSpec.scala:1-129]()

## Annotation Files

Annotations can be loaded from JSON files to configure the compilation without lengthy command-line arguments:

```
firrtl -i input.fir -o output -X verilog --annotation-file my-annotations.json
```

Annotations provide more fine-grained control over the compilation process than is possible through command-line options alone.

## Examples

Here are some common usage examples:

### Basic Verilog Compilation

```
firrtl -i mydesign.fir -o mydesign -X verilog
```

This compiles the FIRRTL file `mydesign.fir` to Verilog, outputting to `mydesign.v`.

### Emitting Every Module to a Separate File

```
firrtl -i mydesign.fir -e verilog
```

This emits each module in the design to a separate Verilog file.

### Emitting Multiple Formats

```
firrtl -i mydesign.fir -E high -E verilog
```

This emits both high FIRRTL (`mydesign.hi.fir`) and Verilog (`mydesign.v`) outputs.

### Using Protocol Buffer Format

```
firrtl -i mydesign.fir -P high
```

This emits a high FIRRTL circuit as a Protocol Buffer file (`mydesign.hi.pb`).

Sources: [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala:188-254]()

## Advanced Usage

### Running Custom Transforms

```
firrtl -i mydesign.fir -X verilog --custom-transforms "my.package.MyTransform"
```

This runs a custom transform specified by its fully qualified class name.

### Starting from a Specific Form

```
firrtl -i mydesign.fir -X verilog --start-from high
```

This starts compilation from high FIRRTL form, skipping earlier transforms.

### Generating Wave Viewer Configuration

```
firrtl -i mydesign.fir -X verilog --wave-viewer-script json
```

This generates a JSON configuration file for waveform viewers with custom radix information.

## Debugging and Help

| Option | Description |
|--------|-------------|
| `--help` | Display help message with all available options |
| `--show-registrations` | Show all registered transforms and libraries |
| `--info-mode` | Control source file info handling (`use`, `ignore`, `gen`, `append`) |

Sources: [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala:163-186](), [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala:442-460]()

## Relationship with Annotations

The command-line interface ultimately translates options into annotations, which configure the FIRRTL compiler pipeline:

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> |"parsed by"| Shell["Shell/FirrtlCli"]
    Shell --> |"creates"| Annotations["Annotations"]
    Annotations --> |"configure"| Stage["FirrtlStage"]
    Stage --> |"runs"| Phases["Phases"]
    Phases --> |"execute"| Transforms["Transforms"]
    Transforms --> |"produce"| Output["Output Files"]
    
    subgraph "Annotation Types"
        InputAnnotations["Input Annotations\n- FirrtlFileAnnotation\n- FirrtlSourceAnnotation"]
        CompilerAnnotations["Compiler Annotations\n- RunFirrtlTransformAnnotation"]
        TransformAnnotations["Transform Annotations\n- NoCommonSubexpressionEliminationAnnotation"]
        OutputAnnotations["Output Annotations\n- OutputFileAnnotation\n- EmitCircuitAnnotation"]
    end
    
    Annotations --- InputAnnotations
    Annotations --- CompilerAnnotations
    Annotations --- TransformAnnotations
    Annotations --- OutputAnnotations
```

Sources: [src/main/scala/firrtl/stage/FirrtlCli.scala:13-38](), [src/main/scala/firrtl/stage/package.scala:21-42](), [src/main/scala/firrtl/stage/FirrtlAnnotations.scala:14-408]()

## Deprecated Options

Several older options from previous FIRRTL versions have been deprecated:

| Deprecated Option | Replacement |
|-------------------|-------------|
| `--top-name`, `-tn` | Use `-o` for output file naming |
| `--split-modules`, `-fsm` | Use `-e` to emit one file per module |
| `--compiler` | Use `-X` or a target emitter directly |

Sources: [src/test/scala/firrtlTests/stage/FirrtlMainSpec.scala:461-485]()

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/configs/mergify_config.yml](.github/configs/mergify_config.yml)
- [.github/workflows/setup-oss-cad-suite/action.yml](.github/workflows/setup-oss-cad-suite/action.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.install_verilator.sh](.install_verilator.sh)
- [.install_yosys.sh](.install_yosys.sh)
- [.mergify.yml](.mergify.yml)
- [.run_formal_checks.sh](.run_formal_checks.sh)
- [.scalafmt.conf](.scalafmt.conf)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [scripts/formal_equiv.sh](scripts/formal_equiv.sh)

</details>



This page documents the build system, testing infrastructure, and development workflow for the FIRRTL compiler. It provides technical details on how to build, test, and contribute to the FIRRTL project. For information about the compiler architecture, see [FIRRTL Compilation Pipeline](#3), and for annotation systems, see [Annotation System](#4).

## Build Systems

FIRRTL supports two build systems: SBT (Simple Build Tool) and Mill. SBT is the primary build system used for development and CI/CD, while Mill provides an alternative build experience.

### SBT Configuration

SBT is configured with a modular settings approach. The main settings are organized into logical groups:

```mermaid
flowchart TD
    subgraph "SBT Build Configuration"
        commonSettings["commonSettings"] --> firrtlSettings["firrtlSettings"]
        firrtlSettings --> |configures| firrtlProject["firrtl project"]
        
        protobufSettings["protobufSettings"] --> firrtlProject
        antlrSettings["antlrSettings"] --> firrtlProject
        assemblySettings["assemblySettings"] --> firrtlProject
        publishSettings["publishSettings"] --> firrtlProject
        docSettings["docSettings"] --> firrtlProject
        mimaSettings["mimaSettings"] --> firrtlProject
    end
    
    firrtlProject --> benchmark["benchmark project"]
    firrtlProject --> fuzzer["fuzzer project"]
    firrtlProject --> jqf["jqf project"]
```

Key SBT settings include:

- **Version configuration**: Scala 2.12.17 and 2.13.10 are supported cross-versions
- **Dependency management**: Libraries such as scopt, json4s, and others
- **Plugin configuration**: Antlr4 for grammar parsing, Protobuf for serialization
- **Assembly configuration**: For creating standalone JAR files

Sources:
[build.sbt:1-186]()
[project/plugins.sbt:1-33]()
[project/build.properties:1-2]()

### Mill Configuration

Mill provides an alternative build system with similar configurations but a different syntax:

```mermaid
flowchart TD
    firrtlCross["firrtl Cross Module"] --> config["Configuration Functions"]
    
    subgraph "Configuration Functions"
        ivyDeps["ivyDeps()"] 
        publishVersion["publishVersion()"]
        generatedSources["generatedSources()"]
        antlr4Source["generatedAntlr4Source()"]
        protoSource["generatedProtoSources()"]
    end
    
    firrtlCross --> test["test module"]
```

Mill configuration handles:
- Cross-compilation for Scala 2.12 and 2.13
- Dependency management similar to SBT
- Code generation from Antlr and Protobuf
- Test configuration

Sources:
[build.sc:1-324]()

## Development Environment Setup

A proper development environment requires:

1. **JDK 8** (or higher)
2. **Scala** (2.12.17 or 2.13.10)
3. **SBT** (1.8.2) or **Mill**
4. For formal verification: **Yosys** or **OSS CAD Suite**

For CI environments and formal verification, FIRRTL provides scripts to set up required tools:

- `.install_yosys.sh` - Installs Yosys for formal verification
- `.install_verilator.sh` - Installs Verilator for simulation
- GitHub Actions workflows include setup for the OSS CAD Suite

Sources:
[.install_yosys.sh:1-12]()
[.install_verilator.sh:1-19]()
[.github/workflows/setup-oss-cad-suite/action.yml:1-14]()

## Building FIRRTL

### SBT Build Process

```mermaid
flowchart LR
    source["Source Code"] --> sbt["SBT Build Tools"]
    
    subgraph "SBT Build Flow"
        compile["compile"] --> test["test"]
        test --> assembly["assembly"]
        test --> publishLocal["publishLocal"]
    end
    
    sbt --> |generates| jar["firrtl.jar"]
    sbt --> |unit tests| testResults["Test Results"]
    sbt --> |documentation| docs["ScalaDoc"]
```

Common SBT commands:

- `sbt compile` - Compiles the FIRRTL code
- `sbt test` - Runs the test suite
- `sbt assembly` - Creates a standalone JAR at `./utils/bin/firrtl.jar`
- `sbt "runMain firrtl.stage.FirrtlMain [args]"` - Runs FIRRTL directly

Sources:
[build.sbt:74-78](), [build.sbt:80-90]()

### Mill Build Process

Mill provides similar commands:

- `mill firrtl[2.12.17].compile` - Compiles for Scala 2.12
- `mill firrtl[2.13.10].compile` - Compiles for Scala 2.13
- `mill firrtl[2.13.10].test` - Runs tests for Scala 2.13

Sources:
[build.sc:14-324]()

## Testing Framework

The FIRRTL testing infrastructure combines ScalaTest-based unit testing with formal verification.

```mermaid
flowchart TD
    subgraph "FIRRTL Testing Framework"
        direction LR
        scalatest["ScalaTest Suite"] --> unitTests["Unit Tests"]
        scalatest --> integrationTests["Integration Tests"]
        formalTests["Formal Verification"] --> yosysEquiv["Yosys Equivalence Check"]
        fuzzTests["Fuzzing"] --> jqfFuzz["JQF Fuzzing"]
    end
    
    unitTests --> results["Test Results"]
    integrationTests --> results
    yosysEquiv --> formalResults["Formal Verification Results"]
    jqfFuzz --> fuzzResults["Fuzzing Results"]
```

### Unit and Integration Testing

FIRRTL uses ScalaTest for unit and integration testing. The test dependencies are defined in:

- SBT: `"org.scalatest" %% "scalatest" % "3.2.14" % "test"`
- Mill: `ivy"org.scalatest::scalatest:3.2.14"`

Test cases are run with:
- `sbt test` - Runs all tests
- `sbt "testOnly firrtl.PackageName*"` - Runs specific test suites

Sources:
[build.sbt:30-34](), [build.sc:68-79]()

### Formal Verification

FIRRTL includes formal verification using Yosys to ensure correctness between versions. The formal equivalence testing:

1. Compiles the same design with two different FIRRTL versions
2. Uses Yosys to formally prove the outputs are equivalent

This is particularly useful for ensuring that optimizations and transformations don't change circuit behavior.

The formal verification scripts:
- `scripts/formal_equiv.sh` - Compares FIRRTL output between two git revisions
- `.run_formal_checks.sh` - Used by CI to validate pull requests

Sources:
[scripts/formal_equiv.sh:1-71](), [.run_formal_checks.sh:1-30]()

### Fuzzing

FIRRTL includes JQF-based fuzzing support for finding bugs through randomized testing:

- `fuzzer` project for running fuzzing tests
- JQF integration for guided fuzzing

Commands for fuzzing:
- `sbt "fuzzer/jqfFuzz [test class] [test method]"`
- `sbt "fuzzer/jqfRepro [test class] [test method]"`

Sources:
[build.sbt:210-259]()

## Continuous Integration

FIRRTL uses GitHub Actions for CI/CD, defined in `.github/workflows/test.yml`.

```mermaid
flowchart TD
    pr["Pull Request"] --> |triggers| ci["CI Workflow"]
    
    subgraph "CI Workflow"
        test["SBT Test"]
        millTest["Mill Sanity Check"]
        equiv["Formal Equivalence"]
    end
    
    ci --> testResults["All Tests Passed"]
    push["Push to Master/Release Branch"] --> |triggers| publish["Publish Workflow"]
    publish --> sonatype["Sonatype Repository"]
```

Key CI steps:
1. **Compile and test** - Both Scala 2.12 and 2.13
2. **Mill validation** - Ensures Mill build works
3. **Formal equivalence** - On selected designs (RocketCore, FPU, etc.)
4. **Publication** - For pushes to main branches

The CI configuration includes:
- Cross-version testing for Scala 2.12 and 2.13
- Documentation generation
- Build artifact creation
- Binary compatibility checks using MiMa

Sources:
[.github/workflows/test.yml:1-132]()

## Publishing and Release Process

FIRRTL uses `sbt-ci-release` for publishing to Sonatype. The release workflow:

1. Merging to main branches triggers CI
2. CI builds and tests the code
3. For tagged releases, artifacts are published to Sonatype

The publish configuration is defined in `publishSettings` in `build.sbt`.

Binary compatibility is maintained and checked using MiMa, which ensures API stability:
- `sbt mimaReportBinaryIssues` - Reports any binary incompatibilities

Sources:
[build.sbt:100-129](), [build.sbt:63-65]()

## Code Style and Formatting

FIRRTL uses Scalafmt for code formatting, configured in `.scalafmt.conf`:

- 120 character line length
- Standard formatting rules
- Configured via `.scalafmt.conf`

Formatting is checked in CI for PRs and can be run locally:
- `sbt scalafmtCheckAll` - Checks formatting
- `sbt scalafmtAll` - Formats all files

Sources:
[.scalafmt.conf:1-27]()

## Documentation Generation

FIRRTL uses ScalaDoc with customized settings for API documentation:

- ScalaUnidoc plugin combines all documentation
- Custom ScalaDoc settings in `docSettings`
- Documentation links to the source code on GitHub

Commands:
- `sbt doc` - Generates documentation
- `sbt unidoc` - Generates unified documentation

Sources:
[build.sbt:131-162]()

---

# Page: Build Configuration

# Build Configuration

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



## Purpose and Scope

This document details the build tools and configuration used in the FIRRTL (Flexible Intermediate Representation for RTL) project. It covers how to configure, build, and test the FIRRTL compiler using multiple build systems, including SBT (Scala Build Tool), Mill, and Make. For information about the testing framework specifically, see [Testing Framework](#5.2).

## Build Systems Overview

FIRRTL supports multiple build systems to accommodate different user preferences and build environments.

```mermaid
flowchart TD
    A["FIRRTL Project"] --> B["SBT Build System"]
    A --> C["Mill Build System"]
    A --> D["Make"]
    
    B --> E["sbt.version=1.8.2"]
    B --> F["Cross-Scala Versions"]
    B --> G["SBT Plugins"]
    
    C --> H["Mill Cross Modules"]
    C --> I["Protobuf/ANTLR Support"]
    
    D --> J["Make Targets"]
    D --> K["Integration with SBT"]
    
    F --> L["Scala 2.12.17"]
    F --> M["Scala 2.13.10"]
    
    G --> N["sbt-assembly"]
    G --> O["sbt-protobuf"]
    G --> P["sbt-antlr4"]
    G --> Q["sbt-unidoc"]
    G --> R["sbt-buildinfo"]
    G --> S["sbt-ci-release"]
    G --> T["sbt-mima-plugin"]
    
    J --> U["build"]
    J --> V["clean"]
    J --> W["test-scala"]
    J --> X["regress"]
```

Sources: [build.sbt:5-61](), [build.sc:14-20](), [project/build.properties:1-2](), [Makefile:11-39]()

## SBT Configuration

SBT (Scala Build Tool) is the primary build system for FIRRTL. It's configured through multiple configuration blocks in `build.sbt`.

### SBT Version and Basic Settings

FIRRTL uses SBT version 1.8.2 as specified in `project/build.properties`. The project supports cross-compilation for Scala 2.12.17 and 2.13.10.

```mermaid
classDiagram
    class "build.properties" {
        sbt.version = 1.8.2
    }
    
    class "commonSettings" {
        organization = edu.berkeley.cs
        scalaVersion = 2.12.17
        crossScalaVersions = [2.13.10, 2.12.17]
    }
    
    class "firrtlSettings" {
        name = firrtl
        version = 1.6-SNAPSHOT
        scalacOptions = [...]
        javacOptions = [...]
        libraryDependencies = [...]
        resolvers = [...]
    }
    
    "build.properties" -- "firrtlSettings" : configures
    "commonSettings" -- "firrtlSettings" : included in
```

Sources: [build.sbt:5-61](), [project/build.properties:1-2]()

### Key SBT Settings and Dependencies

The `firrtlSettings` block in `build.sbt` defines the core project configuration:

| Setting | Value/Purpose |
|---------|---------------|
| name | firrtl |
| version | 1.6-SNAPSHOT |
| scalaVersion | 2.12.17 (default) |
| crossScalaVersions | 2.13.10, 2.12.17 |
| scalacOptions | Compiler flags to enable warnings and language features |
| javacOptions | Java 8 compatibility |

#### Core Dependencies

FIRRTL depends on multiple libraries for different functionalities:

| Dependency | Purpose |
|------------|---------|
| scala-reflect | Scala reflection API |
| scalatest | Testing framework |
| scopt | Command-line option parsing |
| moultingyaml | YAML parsing |
| json4s-native | JSON processing |
| commons-text | Text manipulation utilities |
| data-class | Data class generation |
| os-lib | File and OS operations |

Sources: [build.sbt:16-61]()

### SBT Plugins

FIRRTL uses several SBT plugins to extend build functionality:

```mermaid
flowchart TD
    A["plugins.sbt"] --> B["sbt-site"]
    A --> C["sbt-buildinfo"]
    A --> D["sbt-unidoc"]
    A --> E["sbt-scoverage"]
    A --> F["sbt-assembly"]
    A --> G["sbt-antlr4"]
    A --> H["sbt-protobuf"]
    A --> I["sbt-scalafix"]
    A --> J["sbt-api-mappings"]
    A --> K["sbt-scalafmt"]
    A --> L["sbt-mima-plugin"]
    A --> M["sbt-ci-release"]
    
    B --> B1["Generates project site"]
    C --> C1["Generates build info classes"]
    D --> D1["Scala API documentation"]
    E --> E1["Code coverage reports"]
    F --> F1["Creates deployable JARs"]
    G --> G1["ANTLR4 parser integration"]
    H --> H1["Protocol Buffers support"]
    I --> I1["Automated code fixing"]
    J --> J1["API documentation links"]
    K --> K1["Code formatting"]
    L --> L1["Binary compatibility checking"]
    M --> M1["CI-based publishing"]
```

Sources: [project/plugins.sbt:1-34](), [build.sbt:3-187]()

### Special Configuration Blocks

FIRRTL defines several specialized configuration blocks for specific purposes:

#### ANTLR Configuration

```
antlrSettings = Seq(
  Antlr4 / antlr4GenVisitor := true,
  Antlr4 / antlr4GenListener := true,
  Antlr4 / antlr4PackageName := Option("firrtl.antlr"),
  Antlr4 / antlr4Version := "4.9.3",
  Antlr4 / javaSource := (Compile / sourceManaged).value
)
```

Sources: [build.sbt:92-98]()

#### Protobuf Configuration

```
protobufSettings = Seq(
  ProtobufConfig / version := ("3.18.3"),
  ProtobufConfig / sourceDirectory := baseDirectory.value / "src" / "main" / "proto",
  ProtobufConfig / protobufRunProtoc := (args => com.github.os72.protocjar.Protoc.runProtoc("-v351" +: args.toArray))
)
```

Sources: [build.sbt:67-72]()

#### Assembly Configuration

Assembly configurations for creating deployable JARs:

```
assemblySettings = Seq(
  assembly / assemblyJarName := "firrtl.jar",
  assembly / test := {},
  assembly / assemblyOutputPath := file("./utils/bin/firrtl.jar")
)
```

Sources: [build.sbt:74-78](), [build.sbt:80-90]()

## Mill Build System

Mill is provided as an alternative build system. It's configured through `build.sc` and offers cross-version Scala builds similar to SBT.

```mermaid
flowchart TD
    A["build.sc"] --> B["firrtl CrossModule"]
    B --> C["Scala 2.12.17 Module"]
    B --> D["Scala 2.13.10 Module"]
    
    C --> E["Dependencies"]
    C --> F["ANTLR Generation"]
    C --> G["Protobuf Generation"]
    
    D --> E
    D --> F
    D --> G
    
    E --> E1["scala-reflect"]
    E --> E2["scopt"]
    E --> E3["moultingyaml"]
    E --> E4["json4s-native"]
    E --> E5["commons-text"]
    E --> E6["data-class"]
    E --> E7["protobuf-java"]
    E --> E8["os-lib"]
    
    F --> F1["ANTLR 4.9.3"]
    G --> G1["Protobuf 3.15.6"]
```

Sources: [build.sc:14-324]()

### Mill Cross Modules

Mill configuration defines a cross-module for different Scala versions:

```
object firrtl extends mill.Cross[firrtlCrossModule]("2.12.17", "2.13.10")

class firrtlCrossModule(val crossScalaVersion: String)
    extends CrossSbtModule
    with ScalafmtModule
    with PublishModule
    with BuildInfo {
    // Configuration
}
```

Sources: [build.sc:14-20]()

### Mill-specific Features

#### Automatic Tool Detection

Mill includes logic to detect and use system-installed tools (ANTLR4 and Protoc) if available, downloading them automatically otherwise:

```
def protocPath = T.persistent {
  // Attempts to find system protoc
  // Downloads appropriate version if not found
}

def antlr4Path = T.persistent {
  // Attempts to find system antlr4
  // Downloads appropriate version if not found
}
```

Sources: [build.sc:107-157](), [build.sc:195-296]()

## Makefile Integration

The project includes a Makefile with targets for common operations, integrating with SBT for the actual build process.

| Target | Description |
|--------|-------------|
| build | Alias for build-scala |
| clean | Clean all build artifacts |
| specification | Build the FIRRTL specification |
| regress | Run regression tests |
| build-scala | Build the Scala JAR file |
| test-scala | Run Scala tests |
| jenkins-build | Build target for CI |

Sources: [Makefile:11-39]()

## Continuous Integration

FIRRTL uses GitHub Actions for continuous integration, defined in `.github/workflows/test.yml`.

```mermaid
flowchart TD
    A["GitHub Actions CI"] --> B["Test Job"]
    A --> C["Mill Check Job"]
    A --> D["Formal Equivalence Job"]
    A --> E["Publish Job"]
    
    B --> B1["Runs on Ubuntu"]
    B --> B2["Scala 2.12 and 2.13"]
    B --> B3["SBT Tests"]
    B --> B4["Format Checking"]
    B --> B5["Binary Compatibility"]
    
    C --> C1["Mill Compile Check"]
    
    D --> D1["Formal Verification"]
    D --> D2["Design Tests"]
    
    E --> E1["Only on Push to Main Branches"]
    E --> E2["Uses sbt-ci-release"]
```

Sources: [.github/workflows/test.yml:1-132]()

### CI Configuration

The CI workflow runs on multiple tasks:

1. **Test**: Runs SBT tests on both Scala 2.12 and 2.13
2. **Mill**: Verifies compilation with Mill
3. **Equiv**: Runs formal equivalence checks
4. **Publish**: Publishes to Maven repositories on push to main branches

The workflow uses the "all_tests_passed" sentinel job to simplify branch protection and Mergify integration.

Sources: [.github/workflows/test.yml:15-132](), [.github/configs/mergify_config.yml:1-8]()

## Binary Compatibility

FIRRTL uses the Migration Manager for Scala (MiMa) to ensure binary compatibility between releases:

```
mimaSettings = Seq(
  mimaPreviousArtifacts := Set("edu.berkeley.cs" %% "firrtl" % "1.6.0-RC2")
)
```

This checks that new releases maintain binary compatibility with previous releases, which is important for library consumers.

Sources: [build.sbt:63-65]()

## Publishing Configuration

FIRRTL is published to Maven repositories. The publishing configuration is defined in the `publishSettings` block:

```
publishSettings = Seq(
  publishMavenStyle := true,
  Test / publishArtifact := false,
  pomIncludeRepository := { x => false },
  // Additional settings for license, developers, etc.
  publishTo := {
    // Logic to determine Sonatype repository based on version
  }
)
```

Sources: [build.sbt:100-129]()

## Documentation Generation

FIRRTL uses ScalaDoc for API documentation, with additional configuration for better output:

```
docSettings = Seq(
  Compile / doc := (ScalaUnidoc / doc).value,
  autoAPIMappings := true,
  Compile / doc / scalacOptions ++= Seq(
    // Various options for documentation generation
  )
)
```

Sources: [build.sbt:131-162]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/firrtl/passes/CheckChirrtl.scala](src/main/scala/firrtl/passes/CheckChirrtl.scala)
- [src/main/scala/firrtl/passes/RemoveAccesses.scala](src/main/scala/firrtl/passes/RemoveAccesses.scala)
- [src/test/scala/firrtlTests/CheckSpec.scala](src/test/scala/firrtlTests/CheckSpec.scala)
- [src/test/scala/firrtlTests/ChirrtlSpec.scala](src/test/scala/firrtlTests/ChirrtlSpec.scala)
- [src/test/scala/firrtlTests/IntegrationSpec.scala](src/test/scala/firrtlTests/IntegrationSpec.scala)
- [src/test/scala/firrtlTests/LowerTypesSpec.scala](src/test/scala/firrtlTests/LowerTypesSpec.scala)
- [src/test/scala/firrtlTests/StringSpec.scala](src/test/scala/firrtlTests/StringSpec.scala)
- [src/test/scala/firrtlTests/UnitTests.scala](src/test/scala/firrtlTests/UnitTests.scala)
- [src/test/scala/firrtlTests/execution/SimpleExecutionTest.scala](src/test/scala/firrtlTests/execution/SimpleExecutionTest.scala)
- [src/test/scala/firrtlTests/execution/VerilogExecution.scala](src/test/scala/firrtlTests/execution/VerilogExecution.scala)
- [src/test/scala/firrtlTests/options/phases/GetIncludesSpec.scala](src/test/scala/firrtlTests/options/phases/GetIncludesSpec.scala)
- [src/test/scala/firrtlTests/transforms/LegalizeReductions.scala](src/test/scala/firrtlTests/transforms/LegalizeReductions.scala)

</details>



This document describes the testing framework used in the FIRRTL compiler to validate correctness of compiler passes, transformations, circuit generation, and end-to-end functionality. The framework provides utilities for everything from unit testing individual passes to executing compiled Verilog in simulation.

## Overview

The FIRRTL testing framework is built on top of ScalaTest and provides specialized test base classes, utilities, and fixtures to simplify testing of circuit transformations. It supports a variety of testing methodologies, from simple unit tests to end-to-end execution tests.

```mermaid
classDiagram
    AnyFlatSpec <|-- FirrtlFlatSpec
    FirrtlFlatSpec <|-- UnitTests
    FirrtlFlatSpec <|-- CheckSpec
    FirrtlFlatSpec <|-- IntegrationSpec
    AnyPropSpec <|-- FirrtlPropSpec
    FirrtlPropSpec <|-- SimpleExecutionTest
    TestExecution <|-- VerilogExecution
    SimpleExecutionTest <.. VerilogExecution
    
    class FirrtlFlatSpec {
        +compileToVerilog(input)
        +executeTest(input, expected, passes)
    }
    class UnitTests {
        +executeTest(input, expected, transforms)
        +execute(input, transforms)
    }
    class TestExecution {
        <<interface>>
        +runEmittedDUT(circuit, testDir)
    }
    class VerilogExecution {
        +runEmittedDUT(circuit, testDir)
    }
    class SimpleExecutionTest {
        +body: String
        +commands: Seq[SimpleTestCommand]
    }
```

Sources: [src/test/scala/firrtlTests/UnitTests.scala:13-424](), [src/test/scala/firrtlTests/execution/SimpleExecutionTest.scala:50-86](), [src/test/scala/firrtlTests/execution/VerilogExecution.scala:15-37]()

## Test Base Classes

### FirrtlFlatSpec

The primary base class for most FIRRTL tests, extending ScalaTest's `AnyFlatSpec` with FIRRTL-specific utilities. This class provides the foundation for writing declarative test specifications.

### UnitTests

Extends `FirrtlFlatSpec` and provides methods for executing transforms on FIRRTL circuits and checking the results:

```scala
// Execute a sequence of transforms and check if output contains expected strings
executeTest(input: String, expected: Seq[String], transforms: Seq[Transform])

// Execute a sequence of transforms and check if output matches expected circuit
executeTest(input: String, expected: String, transforms: Seq[Transform])

// Just run the transforms and return the CircuitState
execute(input: String, transforms: Seq[Transform]): CircuitState
```

Example:
```scala
"Simple compound expressions" should "be split" in {
  val passes = Seq(
    ToWorkingIR,
    ResolveKinds,
    InferTypes,
    ResolveFlows,
    new InferWidths,
    SplitExpressions
  )
  val input = """circuit Top :
    |  module Top :
    |    input a : UInt<32>
    |    input b : UInt<32>
    |    input d : UInt<32>
    |    output c : UInt<1>
    |    c <= geq(add(a, b),d)""".stripMargin
  val check = Seq(
    "node _GEN_0 = add(a, b)",
    "c <= geq(_GEN_0, d)"
  )
  executeTest(input, check, passes)
}
```

Sources: [src/test/scala/firrtlTests/UnitTests.scala:13-35]()

### FirrtlPropSpec

A base class for property-based testing using ScalaTest's PropSpec style.

### SimpleExecutionTest

A base class for writing execution-driven tests with a sequence of test operations:

```scala
abstract class SimpleExecutionTest extends FirrtlPropSpec {
  this: TestExecution =>
  
  // Circuit body to test
  val body: String
  
  // Test operations to perform
  def commands: Seq[SimpleTestCommand]
}
```

The `SimpleTestCommand` trait has several implementations:
- `Step(n)`: Advance the simulation by n clock cycles
- `Poke(expression, value)`: Set a value in the circuit
- `Expect(expression, value)`: Check that an expression has an expected value
- `Invalidate(expression)`: Invalidate a signal

Example:
```scala
class RegisterTest extends SimpleExecutionTest with VerilogExecution {
  val body = "reg r : UInt<8>, clock with: (reset => (reset, UInt<8>(0)))"
  val commands = Seq(
    Poke("r", 3),
    Step(1),
    Expect("r", 3)
  )
}
```

Sources: [src/test/scala/firrtlTests/execution/SimpleExecutionTest.scala:10-86]()

## Test Execution Framework

### TestExecution

A trait that defines the interface for executing tests:

```scala
trait TestExecution {
  def runEmittedDUT(c: Circuit, testDir: File): Unit
}
```

### VerilogExecution

Implements `TestExecution` to run tests in Verilog simulation:

```scala
trait VerilogExecution extends TestExecution {
  def runEmittedDUT(c: Circuit, testDir: File): Unit = {
    // Compile to Verilog, run with Verilator
    verilogToCpp(c.main, testDir, Nil, harness) #&&
      cppToExe(c.main, testDir) ! loggingProcessLogger
    assert(executeExpectingSuccess(c.main, testDir))
  }
}
```

```mermaid
flowchart TD
    A["Test Circuit (FIRRTL IR)"] --> B["FirrtlStage"]
    B --> C["Verilog Output"]
    C --> D["Verilator Compilation"]
    D --> E["C++ Simulation"]
    E --> F["Simulation Results"]
    
    subgraph "VerilogExecution.runEmittedDUT"
        B
        C
        D
        E
    end
    
    subgraph "SimpleExecutionTest.property"
        A
        F
    end
```

Sources: [src/test/scala/firrtlTests/execution/VerilogExecution.scala:15-37](), [src/test/scala/firrtlTests/execution/SimpleExecutionTest.scala:19-21]()

## Types of Tests

### Unit Tests

Unit tests verify the behavior of individual FIRRTL passes or transforms. They typically:
1. Start with a FIRRTL IR circuit
2. Apply one or more transforms
3. Check that the output matches expectations

Example:
```scala
"Connecting bundles of different types" should "throw an exception" in {
  val passes = Seq(ToWorkingIR, CheckHighForm, ResolveKinds, InferTypes, CheckTypes)
  val input = """circuit Unit :
    |  module Unit :
    |    input y: {a : UInt<1>}
    |    output x: {a : UInt<1>, b : UInt<1>}
    |    x <= y""".stripMargin
  intercept[CheckTypes.InvalidConnect] {
    passes.foldLeft(parse(input)) { (c: Circuit, p: Pass) =>
      p.run(c)
    }
  }
}
```

Sources: [src/test/scala/firrtlTests/UnitTests.scala:47-61]()

### CheckSpec Tests

The `CheckSpec` class contains tests that validate the correctness checking passes of FIRRTL work properly. These tests verify that invalid FIRRTL constructs are properly caught by the compiler.

Examples include validating:
- Memories with flips in the data type throw exceptions
- Registers with flips throw exceptions
- Instance loops are detected
- Port uniqueness is enforced

Sources: [src/test/scala/firrtlTests/CheckSpec.scala:24-684]()

### Integration Tests

Integration tests combine multiple transforms to test broader functionality. Examples include:

```scala
class GCDExecutionTest extends ExecutionTest("GCDTester", "/integration")
class MemExecutionTest extends ExecutionTest("MemTester", "/integration")
```

Sources: [src/test/scala/firrtlTests/IntegrationSpec.scala:12-15]()

### Execution Tests

Execution tests compile FIRRTL to Verilog and then run the Verilog in simulation:

```scala
class GCDExecutionTest extends ExecutionTest("GCDTester", "/integration")
```

```mermaid
flowchart TD
    A["FIRRTL Source (.fir file)"] --> B["Parse to IR"]
    B --> C["Apply Transformations"]
    C --> D["Emit Verilog"]
    D --> E["Compile with Verilator"]
    E --> F["Run Simulation"]
    F --> G["Check Test Results"]
    
    subgraph "ExecutionTest"
        A
        B
        C
        D
        E
        F
        G
    end
```

Sources: [src/test/scala/firrtlTests/IntegrationSpec.scala:12-54]()

### Equivalence Tests

Equivalence tests verify that optimizations maintain the semantics of the circuit:

```scala
abstract class CommonSubexprEliminationEquivTest(name: String, dir: String)
    extends EquivalenceTest(Seq(firrtl.passes.CommonSubexpressionElimination), name, dir)
    
class OpsCommonSubexprEliminationTest extends CommonSubexprEliminationEquivTest("Ops", "/regress")
```

Sources: [src/test/scala/firrtlTests/IntegrationSpec.scala:62-74]()

### Property-based Tests

Property-based tests use ScalaCheck to generate random inputs and verify that properties hold:

```scala
property("Firrtl Format Strings with Unicode chars should emit as legal Verilog Strings") {
  forAll(genString) { str =>
    val verilogStr = StringLit(str).verilogFormat.verilogEscape
    assert(isValidVerilogString(verilogStr))
    assert(isValidVerilogFormat(verilogStr))
  }
}
```

Sources: [src/test/scala/firrtlTests/StringSpec.scala:54-122]()

## Testing Utilities

### Backend Compilation Utilities

The framework uses a set of utilities for compiling FIRRTL to Verilog and then using Verilator to compile and run the Verilog:

```scala
// Compile Verilog to C++ using Verilator
verilogToCpp(name, dir, extraCppSources, harness)

// Compile C++ to executable
cppToExe(name, dir)

// Run the executable and check the exit code
executeExpectingSuccess(name, dir)
```

These functions are typically used together to run end-to-end tests.

Sources: [src/test/scala/firrtlTests/IntegrationSpec.scala:50-52](), [src/test/scala/firrtlTests/transforms/LegalizeReductions.scala:74-76]()

### FirrtlCheckers

The framework provides matchers and checkers for validating FIRRTL circuit properties:

```scala
// Check if a circuit contains a tree matching a pattern
result should containTree { case DefWire(_, "_array_index", `ut16`) => true }
```

Sources: [src/test/scala/firrtlTests/UnitTests.scala:395-396]()

## Test Directory Structure

Test resources for execution tests are typically organized in directories:

```
/test_run_dir/      - Base directory for test artifacts
/src/test/resources/ - Source files for tests
  /integration/     - Files for integration tests
  /features/        - Files for feature tests
  /regress/         - Files for regression tests
```

The test code creates temporary directories within `test_run_dir` to run individual tests:

```scala
val testDir = createTestDirectory("GCDTesterSplitEmission")
```

Sources: [src/test/scala/firrtlTests/IntegrationSpec.scala:21](), [src/test/scala/firrtlTests/options/phases/GetIncludesSpec.scala:21-26]()

## Writing Effective Tests

### Best Practices

1. **Unit Test Organization**:
   - Use ScalaTest's style: `"Operation X" should "do Y" in { ... }`
   - Group related tests in the same test class

2. **Test Isolation**:
   - Each test should be independent and not rely on state from other tests
   - Use temporary directories for each test to avoid conflicts

3. **Error Testing**:
   - Use `intercept[ExceptionType] { ... }` to test that invalid inputs throw appropriate exceptions

4. **Transform Testing**:
   - Test transforms both individually and as part of a sequence
   - Test both positive cases (transform works correctly) and negative cases (invalid inputs)

5. **Reuse Utility Functions**:
   - Leverage the test utilities and base classes to simplify test writing

### Example Pattern: Transform Testing

```scala
val passes = Seq(ToWorkingIR, CheckHighForm, ResolveKinds, InferTypes, CheckTypes)
val input = """circuit Test : 
  module Test : 
    // FIRRTL code here
"""
val expected = """// Expected output"""

// Method 1: Using execute helper
executeTest(input, expected, passes)

// Method 2: Manual application
val result = passes.foldLeft(parse(input)) { (c: Circuit, p: Pass) =>
  p.run(c)
}
result should be(parse(expected))
```

Sources: [src/test/scala/firrtlTests/UnitTests.scala:14-33](), [src/test/scala/firrtlTests/LowerTypesSpec.scala:21-37]()

## Testing Framework in Context

The FIRRTL testing framework is an essential component of the FIRRTL compiler development process. It ensures that:

1. Individual passes and transforms work correctly
2. Combinations of transforms maintain semantics
3. The compiler handles edge cases appropriately
4. Generated Verilog is correct and executable

By providing a variety of testing approaches, from unit tests to end-to-end execution tests, the framework facilitates comprehensive testing of all aspects of the compiler.

Sources: [src/test/scala/firrtlTests/UnitTests.scala](), [src/test/scala/firrtlTests/CheckSpec.scala](), [src/test/scala/firrtlTests/IntegrationSpec.scala](), [src/test/scala/firrtlTests/execution/SimpleExecutionTest.scala](), [src/test/scala/firrtlTests/execution/VerilogExecution.scala]()

---

# Page: CI/CD and Formal Verification

# CI/CD and Formal Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/configs/mergify_config.yml](.github/configs/mergify_config.yml)
- [.github/workflows/setup-oss-cad-suite/action.yml](.github/workflows/setup-oss-cad-suite/action.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.install_verilator.sh](.install_verilator.sh)
- [.install_yosys.sh](.install_yosys.sh)
- [.mergify.yml](.mergify.yml)
- [.run_formal_checks.sh](.run_formal_checks.sh)
- [.scalafmt.conf](.scalafmt.conf)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [scripts/formal_equiv.sh](scripts/formal_equiv.sh)

</details>



This document describes the continuous integration, continuous delivery, and formal verification processes used in the FIRRTL compiler project. It covers the GitHub Actions workflows, automated PR merging with Mergify, formal equivalence checking using Yosys, and the build and release processes.

For information about the testing framework itself, see [Testing Framework](#5.2).

## 1. CI/CD Pipeline Overview

The FIRRTL project uses GitHub Actions for continuous integration and automated publishing. The pipeline ensures that all code changes are thoroughly tested, formally verified when necessary, and automatically published when merged to the main branch.

```mermaid
flowchart TB
    PR["Pull Request"] --> GHActions["GitHub Actions"]
    Push["Push to Branch"] --> GHActions
    
    subgraph "CI Process"
        GHActions --> SBTTest["sbt test"]
        GHActions --> MillCheck["Mill Sanity Check"]
        GHActions --> FormalEquiv["Formal Equivalence"]
        
        SBTTest --> AllTestsPassed["all_tests_passed"]
        MillCheck --> AllTestsPassed
        FormalEquiv --> AllTestsPassed
    end
    
    AllTestsPassed --> MergifyCheck["Mergify Check"]
    MergifyCheck --> |"Approved + CI Passed"| AutoMerge["Auto Merge"]
    AutoMerge --> |"Push to Main Branch"| Publish["Publish to Sonatype"]
    
    subgraph "Release Process"
        Publish --> MavenCentral["Maven Central"]
    end
```

The CI process runs several parallel jobs to validate changes:
- SBT tests for both Scala 2.12 and 2.13
- Mill build system sanity check
- Formal equivalence verification for hardware designs

When all tests pass and the PR is approved, Mergify can automatically merge the changes. For pushes to main branches, a publish job releases artifacts to Maven Central.

Sources: [.github/workflows/test.yml:1-132](), [.mergify.yml:1-110]()

## 2. GitHub Actions Configuration

The project uses GitHub Actions for automated testing and publishing. The main workflow file defines several jobs:

```mermaid
classDiagram
    class "GitHub Actions" {
        test()
        mill()
        equiv()
        all_tests_passed()
        publish()
    }
    
    class "test" {
        Matrix: Scala 2.12, 2.13
        Steps: checkout, setup, test, unidoc
    }
    
    class "equiv" {
        Matrix: RocketCore, FPU, ICache, Ops, AddNot
        Steps: checkout, setup, formal_equiv
    }
    
    class "mill" {
        Matrix: Scala 2.12, 2.13
        Steps: checkout, setup, compile
    }
    
    class "all_tests_passed" {
        Dependencies: test, mill, equiv
    }
    
    class "publish" {
        Dependencies: all_tests_passed
        Trigger: push event
        Steps: checkout, setup, ci-release
    }
    
    "GitHub Actions" --> "test"
    "GitHub Actions" --> "mill"
    "GitHub Actions" --> "equiv"
    "GitHub Actions" --> "all_tests_passed"
    "GitHub Actions" --> "publish"
    
    "test" --> "all_tests_passed"
    "mill" --> "all_tests_passed"
    "equiv" --> "all_tests_passed"
    "all_tests_passed" --> "publish"
```

Key components of the GitHub Actions workflow:

| Job | Purpose | Matrix | Trigger |
|-----|---------|--------|---------|
| test | Run SBT tests, check formatting, and verify documentation | Scala 2.12/2.13 | PR/Push |
| mill | Verify compilation with Mill | Scala 2.12/2.13 | PR/Push |
| equiv | Run formal equivalence checks | RocketCore, FPU, ICache, Ops, AddNot | PR/Push |
| all_tests_passed | Sentinel job for branch protection | - | After other jobs |
| publish | Publish artifacts to Maven Central | - | Push to main branch |

The `test` job runs unit tests, checks code formatting (for Scala 2.12), generates documentation, and verifies binary compatibility. The `mill` job ensures the project builds correctly with the Mill build system. The `equiv` job runs formal verification checks on selected hardware designs.

Sources: [.github/workflows/test.yml:1-132]()

## 3. Automated PR Management with Mergify

Mergify automates PR management, including merging and backporting. The configuration specifies conditions for automatic merging and rules for backporting changes to older release branches.

```mermaid
flowchart TD
    PR["Pull Request"] --> Conditions["Merge Conditions"]
    
    subgraph "Mergify Rules"
        Conditions --> |"Tests Passed + Approved + Labeled"| Queue["Merge Queue"]
        Queue --> |"Squash and Merge"| Merged["Merged PR"]
        
        Merged --> |"Has Milestone 1.5.x"| Backport15["Backport to 1.5.x"]
        Merged --> |"Has Milestone 1.4.x"| Backport14["Backport to 1.4.x and 1.5.x"]
        Merged --> |"Has Milestone 1.3.x"| Backport13["Backport to 1.3.x, 1.4.x, and 1.5.x"]
    end
```

Mergify's automatic merge conditions:
- CI tests must pass ("all tests passed" status)
- At least one approved review
- No requested changes
- PR must be targeted to 1.6.x branch
- PR must have "Please Merge" label
- PR must not have "DO NOT MERGE" or "bp-conflict" labels

The backporting process automatically creates PRs for older branches based on milestone labels, facilitating maintenance of multiple release branches.

Sources: [.mergify.yml:1-110](), [.github/configs/mergify_config.yml:1-7]()

## 4. Formal Verification Process

The FIRRTL project uses formal verification to ensure that compiler changes don't alter the functional behavior of generated Verilog. This is particularly important for a compiler that transforms hardware descriptions.

```mermaid
flowchart TB
    subgraph "Formal Verification Process"
        CheckoutBase["Checkout Base (Target Branch)"] --> GenerateBase["Generate Base Verilog"]
        CheckoutPR["Checkout PR Branch"] --> GeneratePR["Generate PR Verilog"]
        
        GenerateBase --> Compare["Compare Verilog Files"]
        GeneratePR --> Compare
        
        Compare --> |"Files Identical"| Success["Success: Functionally Equivalent"]
        Compare --> |"Files Different"| YosysFormal["Run Yosys Formal Equivalence"]
        
        YosysFormal --> |"Proved Equivalent"| Success
        YosysFormal --> |"Not Equivalent"| Failure["Failure: Functional Change"]
    end
    
    subgraph "Yosys Formal Flow"
        ReadV1["Read Base Verilog"] --> RenameTop1["Rename to top1"]
        ReadV2["Read PR Verilog"] --> RenameTop2["Rename to top2"]
        
        RenameTop1 --> Process1["Process & Flatten"]
        RenameTop2 --> Process2["Process & Flatten"]
        
        Process1 --> EquivMake["Make Equivalence Model"]
        Process2 --> EquivMake
        
        EquivMake --> EquivCheck["Run Equivalence Checks"]
        EquivCheck --> EquivStatus["Assert Equivalence"]
    end
```

The formal verification process:

1. For each design under test (DUT):
   - Check out the base branch (PR target)
   - Generate Verilog using FIRRTL compiler
   - Check out the PR branch
   - Generate Verilog using FIRRTL compiler
   - Compare the generated Verilog files

2. If the files are identical, the test passes
3. If the files differ, Yosys formal equivalence checking is used:
   - Both Verilog files are processed and flattened
   - An equivalence model is created
   - Sequential and combinational equivalence is verified
   - If proven equivalent, the test passes; otherwise, it fails

The CI runs formal verification on selected hardware designs:
- RocketCore: A RISC-V CPU core
- FPU: Floating Point Unit
- ICache: Instruction Cache
- Ops: Various operators
- AddNot: Simple adder with NOT operation

Sources: [scripts/formal_equiv.sh:1-71](), [.run_formal_checks.sh:1-29](), [.github/workflows/test.yml:66-95]()

## 5. Build Systems and CI Integration

The FIRRTL project supports two build systems: SBT (primary) and Mill (alternative). Both are integrated into the CI pipeline to ensure compatibility.

```mermaid
flowchart TB
    subgraph "Build Systems"
        SBT["SBT Build (Primary)"]
        Mill["Mill Build (Alternative)"]
    end
    
    subgraph "CI Jobs"
        SBTTest["sbt test Job"]
        MillTest["mill compile Job"]
    end
    
    subgraph "Common Tasks"
        Compile["Compile"]
        Test["Run Tests"]
        ScalaFmt["Check Formatting"]
        BinCompat["Binary Compatibility"]
        Doc["Generate Documentation"]
        Assembly["Create JAR"]
        Publish["Publish Artifacts"]
    end
    
    SBT --> Compile
    SBT --> Test
    SBT --> ScalaFmt
    SBT --> BinCompat
    SBT --> Doc
    SBT --> Assembly
    SBT --> Publish
    
    Mill --> Compile
    Mill --> Test
    
    SBTTest --> SBT
    MillTest --> Mill
```

### 5.1. SBT Configuration

SBT is configured with multiple settings and plugins for different aspects of the build process:

| Setting Group | Purpose | Key Plugins |
|--------------|---------|-------------|
| commonSettings | Basic project settings | - |
| firrtlSettings | FIRRTL-specific settings | - |
| protobufSettings | Protocol buffer configuration | sbt-protobuf |
| assemblySettings | JAR assembly configuration | sbt-assembly |
| antlrSettings | ANTLR parser generation | sbt-antlr4 |
| publishSettings | Maven publishing configuration | sbt-ci-release |
| docSettings | Documentation generation | sbt-site, sbt-unidoc |
| mimaSettings | Binary compatibility checking | sbt-mima-plugin |

The CI process uses these SBT tasks:
- `scalafmtCheckAll`: Verifies code formatting
- `unidoc`: Generates unified documentation
- `test`: Runs all tests
- `mimaReportBinaryIssues`: Checks binary compatibility
- `ci-release`: Publishes artifacts (only on push to main branch)

Sources: [build.sbt:1-198](), [project/plugins.sbt:1-34](), [project/build.properties:1-2]()

### 5.2. Mill Configuration

Mill is configured as an alternative build system with similar capabilities:

```scala
firrtl extends mill.Cross[firrtlCrossModule]("2.12.17", "2.13.10")

class firrtlCrossModule(val crossScalaVersion: String)
    extends CrossSbtModule
    with ScalafmtModule
    with PublishModule
    with BuildInfo {
  // Configuration similar to SBT
}
```

The CI runs a basic Mill compilation check with:
```bash
mill _[$SCALA_VERSION].compile
```

This ensures that the project can be built with either build system, providing flexibility for users.

Sources: [build.sc:1-324]()

## 6. Publishing Process

The FIRRTL project uses `sbt-ci-release` for automated publishing to Maven Central. This plugin integrates with GitHub Actions to publish artifacts when changes are pushed to main branches.

```mermaid
flowchart TB
    Push["Push to Main Branch"] --> CIRelease["sbt ci-release"]
    
    subgraph "Publishing Process"
        CIRelease --> CrossVersions["Cross-Version Build"]
        CrossVersions --> SignArtifacts["Sign Artifacts"]
        SignArtifacts --> SonatypeStaging["Upload to Sonatype Staging"]
        SonatypeStaging --> CloseStagingRepo["Close Staging Repository"]
        CloseStagingRepo --> ReleaseStagingRepo["Release Staging Repository"]
        ReleaseStagingRepo --> MavenCentral["Available on Maven Central"]
    end
```

The publishing process:

1. The `publish` job runs when code is pushed to a main branch (master, 1.6.x, etc.)
2. It uses `sbt ci-release`, which:
   - Determines the version based on git tags
   - Builds artifacts for all supported Scala versions (2.12, 2.13)
   - Signs artifacts with GPG
   - Uploads to Sonatype's staging repository
   - Closes and releases the staging repository

The published artifacts include:
- The main FIRRTL library JAR
- Source JAR
- Javadoc/Scaladoc JAR
- POM file with dependency information

This process ensures that new releases are automatically available to users through Maven Central.

Sources: [build.sbt:100-129](), [.github/workflows/test.yml:107-132]()

## 7. Binary Compatibility Checking

The project uses the Migration Manager (MiMa) to ensure binary compatibility between releases. This is important for maintaining a stable API for users of the FIRRTL library.

```mermaid
flowchart LR
    PR["Pull Request"] --> MiMaCheck["MiMa Binary Compatibility Check"]
    
    subgraph "MiMa Process"
        MiMaCheck --> LoadPrevious["Load Previous Version Classes"]
        LoadPrevious --> LoadCurrent["Load Current Version Classes"]
        LoadCurrent --> Compare["Compare Public APIs"]
        Compare --> ReportIssues["Report Incompatibilities"]
    end
    
    ReportIssues --> |"No Issues"| Pass["CI Passes"]
    ReportIssues --> |"Incompatible Changes"| Fail["CI Fails"]
```

The MiMa configuration specifies the previous version to check against:

```scala
lazy val mimaSettings = Seq(
  mimaPreviousArtifacts := Set("edu.berkeley.cs" %% "firrtl" % "1.6.0-RC2")
)
```

This ensures that changes don't break compatibility with existing code that depends on the FIRRTL library.

Sources: [build.sbt:63-65](), [project/plugins.sbt:29](), [.github/workflows/test.yml:45-46]()