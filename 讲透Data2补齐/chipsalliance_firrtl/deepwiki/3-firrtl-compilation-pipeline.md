<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/firrtl · page 3 FIRRTL Compilation Pipeline · fetched 2026-11-22 -->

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

