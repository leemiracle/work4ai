<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/firrtl · page 4 Annotation System · fetched 2026-11-22 -->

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

