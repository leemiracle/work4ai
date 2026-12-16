<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/firrtl · page 2 FIRRTL IR and Core Components · fetched 2026-11-22 -->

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

