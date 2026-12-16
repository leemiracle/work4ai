<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 5 Bytecode Manipulation · fetched 2026-11-16 -->

# Bytecode Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalNameMappingTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/deobfuscation/transform/generic/IllegalNameMappingTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonAsciiNameFilter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonAsciiNameFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonJavaIdentifierNameFilter.java](recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeNonJavaIdentifierNameFilter.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java](recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformResult.java)
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java](recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java)
- [recaf-core/src/main/java/software/coley/recaf/util/Keywords.java](recaf-core/src/main/java/software/coley/recaf/util/Keywords.java)
- [recaf-core/src/main/java/software/coley/recaf/util/StringUtil.java](recaf-core/src/main/java/software/coley/recaf/util/StringUtil.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/DuplicateAnnotationRemovingVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/DuplicateAnnotationRemovingVisitor.java)
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java](recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java)
- [recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java](recaf-core/src/test/java/software/coley/recaf/services/deobfuscation/CycleRemovingTest.java)
- [recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java](recaf-core/src/test/java/software/coley/recaf/services/transform/TransformationApplierTest.java)
- [recaf-core/src/test/java/software/coley/recaf/util/StringUtilTest.java](recaf-core/src/test/java/software/coley/recaf/util/StringUtilTest.java)
- [recaf-ui/src/main/resources/syntax/java.json](recaf-ui/src/main/resources/syntax/java.json)

</details>



This page describes the bytecode manipulation system in Recaf, which provides programmatic control over Java bytecode transformation. It enables modification of bytecode for purposes like deobfuscation, optimization, and analysis. For information about assembling or disassembling bytecode, see the [Assembler System](#6).

## Core Components

The bytecode manipulation system is built around a transformation pipeline that applies a series of transformers to Java classes. The main components are:

```mermaid
graph TD
    User["User"] --> TransformationApplier["TransformationApplier"]
    TransformationApplier --> JvmTransformerContext["JvmTransformerContext"]
    JvmTransformerContext --> Transformers["JvmClassTransformers"]
    JvmTransformerContext --> ClassData["classData (Map)"]
    JvmTransformerContext --> Mappings["AggregatedMappings"]
    ClassData --> Node["ClassNode Representations"]
    ClassData --> Bytecode["Bytecode Representations"]
    
    Transformers --> Deobfuscators["Deobfuscation Transformers"]
    Transformers --> Optimizers["Optimization Transformers"]
    Transformers --> StructuralTransformers["Structural Transformers"]
    
    TransformationApplier --> TransformResult["JvmTransformResult"]
    TransformResult --> ModifiedClasses["Modified Classes"]
    TransformResult --> ResultMappings["Generated Mappings"]
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-75]()
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-90]()
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:18-61]()

### JvmClassTransformer Interface

The `JvmClassTransformer` interface defines the contract for transformers that operate on JVM bytecode. All bytecode transformers implement this interface. For implementation details on how these are applied, see [Transformation Pipeline](#5.1).

```mermaid
classDiagram
    class JvmClassTransformer {
        <<interface>>
        +setup(context, workspace)
        +transform(context, workspace, resource, bundle, initialClassState)
        +dependencies() Set~ClassTransformer~
        +name() String
    }
    
    JvmClassTransformer <|-- DeadCodeRemovingTransformer
    JvmClassTransformer <|-- IllegalNameMappingTransformer
    JvmClassTransformer <|-- IllegalSignatureRemovingTransformer
    
    IllegalNameMappingTransformer ..> DeadCodeRemovingTransformer : depends on
```

Key methods:
- `setup()`: Used for workspace-level setup before transformation begins [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:27-27]()]
- `transform()`: The main method that performs the actual bytecode transformation [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:58-60]()]
- `name()`: Returns a human-readable name for the transformer.

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmClassTransformer.java:18-61]()

### JvmTransformerContext

The `JvmTransformerContext` maintains state during transformation operations. It tracks modified classes, provides access to other transformers, and manages intermediate mappings. It also handles the conversion of `ClassNode` back to `byte[]`, including optional frame recomputation using `WorkspaceClassWriter` [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:114-124]()].

Key capabilities:
- **Node Tracking**: Stores `ClassNode` representations in `classData` map [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:52-52]()].
- **Mapping Support**: Uses `AggregatedMappings` to track name changes registered during transformation [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:89-89]()].
- **Frame Management**: Tracks classes requiring frame recomputation in `recomputeFrameClasses` [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:53-53]()].

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-155]()

### TransformationApplier

The `TransformationApplier` orchestrates the application of transformers. It resolves dependencies between transformers using a `TransformerQueue` and can parallelize transformation across classes if configured via `TransformationApplierConfig` [[recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:148-151]()].

```mermaid
sequenceDiagram
    participant Applier as TransformationApplier
    participant Queue as TransformerQueue
    participant Context as JvmTransformerContext
    participant Transformer as JvmClassTransformer
    
    Applier->>Queue: buildQueue(transformerClasses)
    Applier->>Context: new JvmTransformerContext(...)
    
    loop Setup Phase
        Applier->>Transformer: setup(context, workspace)
    end
    
    loop Transformation Passes (maxPasses)
        loop Per Class Bundle
            Applier->>Transformer: transform(context, workspace, ..., cls)
        end
    end
    
    Applier->>Context: buildChangeMap(inheritanceGraph)
    Context-->>Applier: Map<ClassPathNode, JvmClassInfo>
```

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:120-170]()

## Transformation Pipeline

The transformation pipeline processes classes through multiple "passes" if `maxPasses` is set greater than 1 [[recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:154-154]()]. This is useful for transformers that reveal new transformation opportunities (e.g., constant folding revealing dead code). For a deep dive into the pipeline architecture, see [Transformation Pipeline](#5.1).

## Deobfuscation Tools

Recaf provides specialized transformers for cleaning up obfuscated bytecode. These include:
- **Control Flow Cleanup**: Removing dead code and simplifying jumps.
- **Metadata Cleanup**: Stripping illegal signatures [[recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java:18-20]()] or duplicate annotations [[recaf-core/src/main/java/software/coley/recaf/util/visitors/DuplicateAnnotationRemovingVisitor.java:22-25]()].
- **String/Constant Recovery**: Constant folding and opaque predicate removal.

For details on specific tools and the deobfuscation UI, see [Deobfuscation Tools](#5.2).

## Mapping and Renaming

Renaming is a critical part of bytecode manipulation. Recaf supports:
- **Mapping Generation**: Creating new names based on strategies (e.g., using `IncludeKeywordNameFilter` to find members named after Java keywords [[recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java:21-21]()]).
- **Mapping Application**: Updating all references in the workspace to reflect new names.

For details on generating and applying renames, see [Mapping Generation](#5.3).

## Static Analysis Engine

Complex transformations, such as opaque predicate folding, rely on a static analysis engine to simulate code execution. This engine uses:
- **ReInterpreter**: A custom interpreter for bytecode analysis [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:21-21]()].
- **Lookups**: Interfaces for resolving field and method values during analysis (e.g., `GetStaticLookup`, `InvokeVirtualLookup`) [[recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:55-57]()].

For details on the analysis engine, see [Static Analysis Engine](#5.4).

Sources:
- [recaf-core/src/main/java/software/coley/recaf/services/transform/TransformationApplier.java:44-170]()
- [recaf-core/src/main/java/software/coley/recaf/services/transform/JvmTransformerContext.java:49-155]()
- [recaf-core/src/main/java/software/coley/recaf/services/mapping/gen/filter/IncludeKeywordNameFilter.java:21-77]()
- [recaf-core/src/main/java/software/coley/recaf/util/visitors/IllegalSignatureRemovingVisitor.java:18-79]()

---

