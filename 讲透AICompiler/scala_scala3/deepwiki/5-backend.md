<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 5 Backend · fetched 2026-11-17 -->

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/backend/jvm/BCodeBodyBuilder.scala](compiler/src/dotty/tools/backend/jvm/BCodeBodyBuilder.scala)
- [compiler/src/dotty/tools/backend/jvm/BCodeHelpers.scala](compiler/src/dotty/tools/backend/jvm/BCodeHelpers.scala)
- [compiler/src/dotty/tools/backend/jvm/BCodeIdiomatic.scala](compiler/src/dotty/tools/backend/jvm/BCodeIdiomatic.scala)
- [compiler/src/dotty/tools/backend/jvm/BCodeSkelBuilder.scala](compiler/src/dotty/tools/backend/jvm/BCodeSkelBuilder.scala)
- [compiler/src/dotty/tools/backend/jvm/BCodeSyncAndTry.scala](compiler/src/dotty/tools/backend/jvm/BCodeSyncAndTry.scala)
- [compiler/src/dotty/tools/backend/jvm/BTypes.scala](compiler/src/dotty/tools/backend/jvm/BTypes.scala)
- [compiler/src/dotty/tools/backend/jvm/BackendUtils.scala](compiler/src/dotty/tools/backend/jvm/BackendUtils.scala)
- [compiler/src/dotty/tools/backend/jvm/CodeGen.scala](compiler/src/dotty/tools/backend/jvm/CodeGen.scala)
- [compiler/src/dotty/tools/backend/jvm/GenBCode.scala](compiler/src/dotty/tools/backend/jvm/GenBCode.scala)
- [compiler/src/dotty/tools/backend/jvm/GeneratedClassHandler.scala](compiler/src/dotty/tools/backend/jvm/GeneratedClassHandler.scala)
- [compiler/src/dotty/tools/backend/jvm/PostProcessor.scala](compiler/src/dotty/tools/backend/jvm/PostProcessor.scala)
- [compiler/src/dotty/tools/backend/jvm/PostProcessorFrontendAccess.scala](compiler/src/dotty/tools/backend/jvm/PostProcessorFrontendAccess.scala)
- [compiler/src/dotty/tools/backend/jvm/analysis/AsmAnalyzer.scala](compiler/src/dotty/tools/backend/jvm/analysis/AsmAnalyzer.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/BCodeRepository.scala](compiler/src/dotty/tools/backend/jvm/opt/BCodeRepository.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/BTypesFromClassfile.scala](compiler/src/dotty/tools/backend/jvm/opt/BTypesFromClassfile.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/BoxUnbox.scala](compiler/src/dotty/tools/backend/jvm/opt/BoxUnbox.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/CallGraph.scala](compiler/src/dotty/tools/backend/jvm/opt/CallGraph.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/ClosureOptimizer.scala](compiler/src/dotty/tools/backend/jvm/opt/ClosureOptimizer.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/CopyProp.scala](compiler/src/dotty/tools/backend/jvm/opt/CopyProp.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/InlineInfoAttribute.scala](compiler/src/dotty/tools/backend/jvm/opt/InlineInfoAttribute.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/Inliner.scala](compiler/src/dotty/tools/backend/jvm/opt/Inliner.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/InlinerHeuristics.scala](compiler/src/dotty/tools/backend/jvm/opt/InlinerHeuristics.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/LocalOpt.scala](compiler/src/dotty/tools/backend/jvm/opt/LocalOpt.scala)
- [compiler/src/dotty/tools/backend/jvm/opt/OptimizerWarning.scala](compiler/src/dotty/tools/backend/jvm/opt/OptimizerWarning.scala)
- [compiler/src/dotty/tools/dotc/core/Mode.scala](compiler/src/dotty/tools/dotc/core/Mode.scala)
- [compiler/src/dotty/tools/dotc/sbt/ExtractAPI.scala](compiler/src/dotty/tools/dotc/sbt/ExtractAPI.scala)
- [compiler/src/dotty/tools/dotc/sbt/ExtractDependencies.scala](compiler/src/dotty/tools/dotc/sbt/ExtractDependencies.scala)
- [compiler/src/dotty/tools/dotc/transform/Constructors.scala](compiler/src/dotty/tools/dotc/transform/Constructors.scala)
- [compiler/src/dotty/tools/dotc/transform/Mixin.scala](compiler/src/dotty/tools/dotc/transform/Mixin.scala)
- [compiler/src/dotty/tools/dotc/transform/MixinOps.scala](compiler/src/dotty/tools/dotc/transform/MixinOps.scala)
- [compiler/src/dotty/tools/dotc/transform/OverridingPairs.scala](compiler/src/dotty/tools/dotc/transform/OverridingPairs.scala)
- [compiler/src/dotty/tools/dotc/transform/PatternMatcher.scala](compiler/src/dotty/tools/dotc/transform/PatternMatcher.scala)
- [compiler/src/dotty/tools/dotc/transform/ResolveSuper.scala](compiler/src/dotty/tools/dotc/transform/ResolveSuper.scala)
- [compiler/src/dotty/tools/dotc/transform/patmat/Space.scala](compiler/src/dotty/tools/dotc/transform/patmat/Space.scala)
- [compiler/test/dotty/tools/backend/jvm/DottyBytecodeTests.scala](compiler/test/dotty/tools/backend/jvm/DottyBytecodeTests.scala)

</details>



## Purpose and Scope

The Backend is the final major component of the Scala 3 compiler pipeline, responsible for generating executable output from the compiler's transformed and type-erased intermediate representation. The backend takes trees that have been processed through all frontend and middle-end transformations (parsing, type checking, pattern matching, erasure, lambda lifting) and produces either JVM bytecode (`.class` files) or Scala.js IR (`.sjsir` files).

This document covers the common infrastructure, concepts, and preparation phases that apply to all backend targets. For details on specific backend implementations, see:
- [JVM Backend](#5.1)
- [Scala.js Backend](#5.2)

For information about the transformations that prepare code for the backend (erasure, lambda lifting, etc.), see [Transformations](#4).

---

## Backend Pipeline Overview

```mermaid
graph TB
    subgraph "Pre-Backend State"
        Erasure["Erasure Phase<br/>transform.Erasure"]
        TypeErasure["Type Erasure Logic<br/>core.TypeErasure"]
        LambdaLift["LambdaLift Phase<br/>Closure conversion"]
        LazyVals["LazyVals Phase<br/>Thread-safe initialization"]
    end
    
    subgraph "Validation"
        TreeChecker["TreeChecker<br/>AST validation<br/>-Ycheck"]
    end
    
    subgraph "Signature Generation"
        GenericSigs["GenericSignatures<br/>Java interop metadata"]
    end
    
    subgraph "Backend Dispatch"
        Pickler["Pickler Phase<br/>TASTY generation"]
        BackendChoice{Backend<br/>Selection}
    end
    
    subgraph "JVM Backend"
        GenBCode["GenBCode Phase<br/>JVM bytecode emission"]
        ASM["ASM Library<br/>ClassWriter"]
        ClassFiles["Output:<br/>.class files"]
    end
    
    subgraph "Scala.js Backend"
        GenSJSIR["GenSJSIR Phase<br/>JS IR generation"]
        SJSIR["Output:<br/>.sjsir files"]
    end
    
    Erasure --> LambdaLift
    TypeErasure -.provides erasure logic.-> Erasure
    LambdaLift --> LazyVals
    LazyVals --> TreeChecker
    TreeChecker --> Pickler
    
    GenericSigs -.generates metadata for.-> GenBCode
    
    Pickler --> BackendChoice
    BackendChoice -->|JVM target| GenBCode
    BackendChoice -->|Scala.js target| GenSJSIR
    
    GenBCode --> ASM
    ASM --> ClassFiles
    GenSJSIR --> SJSIR
```

**Backend Pipeline Stages**

The backend receives trees after several critical transformation phases:

1.  **Erasure**: Types are erased to their JVM representation
2.  **Lambda Lifting**: Nested functions are lifted to top-level classes
3.  **Lazy Vals**: Lazy initialization is implemented with synchronization
4.  **Validation**: `TreeChecker` verifies AST invariants
5.  **TASTY Pickling**: Typed abstract syntax trees are serialized
6.  **Code Generation**: Backend-specific bytecode/IR emission

Sources: [compiler/src/dotty/tools/dotc/transform/Erasure.scala:41-144](), [compiler/src/dotty/tools/dotc/core/TypeErasure.scala:77-306](), [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:43-139]()

---

## Pre-Backend Tree State

### Erasure Invariants

After the `Erasure` phase, all trees must satisfy specific invariants that make them suitable for code generation. The `TreeChecker` validates these properties using the `-Ycheck` compiler flag.

**Valid Erased Types**

Erased types are limited to a specific set of constructs that can be directly represented in the target runtime:

| Type Category | Description | Example |
|---------------|-------------|---------|
| `ErasedValueType` | Semi-erased value classes | `ErasedValueType(IntBox, Int)` |
| `TypeRef` (class) | References to classes | `TypeRef(_, scala.Int)` |
| `TermRef` | References to terms | `TermRef(prefix, symbol)` |
| `JavaArrayType` | Array types | `Array[String]` |
| `MethodType` | Method signatures | `(Int, String) => Boolean` |
| `ThisType`/`SuperType` | Self/super references | `this`, `super` |

**Prohibited After Erasure**

- Generic type parameters (replaced by bounds)
- Higher-kinded types (replaced by eta-expansion)
- Refinement types (erased to base class)
- Union/intersection types (erased to LUB/GLB)

The erasure checker validates this using `isErasedType`:

```scala
// From TypeErasure.scala
def isErasedType(tp: Type)(using Context): Boolean = tp match {
  case _: ErasedValueType => true
  case tp: TypeRef => 
    sym.isClass && 
    (!erasureDependsOnArgs(sym) || sym.isDerivedValueClass) &&
    !defn.specialErasure.contains(sym) &&
    !defn.isSyntheticFunctionClass(sym)
  // ... other valid erased types
}
```

Sources: [compiler/src/dotty/tools/dotc/core/TypeErasure.scala:128-153](), [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:152-201]()

### Erasure Transformations

```mermaid
graph LR
    subgraph "Scala Types"
        Generic["Generic Types<br/>List[T], F[_]"]
        Union["Union Types<br/>A | B"]
        ValueClass["Value Classes<br/>class V(x: Int) extends AnyVal"]
        HigherKind["Higher-Kinded<br/>[F[_]] => F[Int]"]
    end
    
    subgraph "Erasure Process"
        Erase["erasure()<br/>TypeErasure.scala"]
        ValueErase["valueErasure()<br/>Semi-erase VCs"]
        FullErase["fullErasure()<br/>Complete erasure"]
    end
    
    subgraph "Erased Representation"
        Object["java.lang.Object"]
        Primitive["Primitive Types<br/>int, double, boolean"]
        Array["Arrays<br/>Object[] or int[]"]
        EVT["ErasedValueType<br/>V$unboxed"]
    end
    
    Generic --> Erase
    Union --> Erase
    HigherKind --> Erase
    ValueClass --> ValueErase
    
    Erase --> Object
    ValueErase --> EVT
    EVT --> FullErase
    FullErase --> Primitive
    
    Erase --> Array
    Erase --> Primitive
```

**Erasure Rules**

The `TypeErasure` object provides three main erasure functions:

| Function | Purpose | Use Case |
|----------|---------|----------|
| `erasure(tp)` | Standard erasure | Normal class references |
| `valueErasure(tp)` | Semi-erasure | Preserves `ErasedValueType` for value classes |
| `fullErasure(tp)` | Complete erasure | Value classes → underlying type |

**Type Parameter Erasure**

Generic type parameters are erased according to their bounds:

- Unbounded parameters (`T`) → `Object`
- Primitive-bounded (`T <: Int`) → primitive type
- Class-bounded (`T <: String`) → that class
- Multi-bounded (`T <: A & B`) → erased LUB of bounds

Sources: [compiler/src/dotty/tools/dotc/core/TypeErasure.scala:216-255](), [compiler/src/dotty/tools/dotc/transform/Erasure.scala:189-201]()

---

## Boxing and Adaptation

The `Erasure.Boxing` object implements the complex logic for adapting values between different type representations at runtime.

```mermaid
graph TB
    subgraph "Adaptation Operations"
        Box["box(tree)<br/>Primitive → Boxed"]
        Unbox["unbox(tree, pt)<br/>Boxed → Primitive"]
        Cast["cast(tree, pt)<br/>Type assertion"]
        Adapt["adaptToType(tree, pt)<br/>Full adaptation"]
    end
    
    subgraph "Special Cases"
        EVTBox["ErasedValueType<br/>wrapping"]
        UnitBox["Unit → BoxedUnit"]
        ArrayCast["Array conversions"]
    end
    
    subgraph "Runtime Helpers"
        BoxesRunTime["scala.runtime.BoxesRunTime"]
        RefClasses["IntRef, ObjectRef, etc."]
    end
    
    Adapt --> Box
    Adapt --> Unbox
    Adapt --> Cast
    
    Box --> EVTBox
    Box --> UnitBox
    Box --> BoxesRunTime
    
    Unbox --> EVTBox
    Unbox --> UnitBox
    
    Cast --> ArrayCast
    Cast --> EVTBox
```

**Boxing Strategy**

The boxing logic handles multiple scenarios:

1.  **Primitive Boxing**: `Int` → `java.lang.Integer`
2.  **Value Class Boxing**: `class V(x: Int)` → `new V(x)`
3.  **Closure Adaptation**: Lambda parameter/return type adaptation
4.  **Unit Handling**: `()` → `BoxedUnit.UNIT` (constant)

**Optimization: Box-Unbox Elimination**

The `safelyRemovableUnboxArg` function detects and eliminates redundant box-unbox pairs:

```
box(unbox(x)) → x  // when safe
```

This optimization is critical for performance in code with many primitive operations.

Sources: [compiler/src/dotty/tools/dotc/transform/Erasure.scala:241-327](), [compiler/src/dotty/tools/dotc/transform/Erasure.scala:385-407]()

### Closure Adaptation

When creating closures (lambdas), the implementation method may have a different signature than the SAM (Single Abstract Method) being implemented:

```scala
// Implementation method signature
def $anonfun(x: Int): String = ...

// SAM signature after erasure
def apply(x: Object): Object
```

The `adaptClosure` method determines whether a bridge method is needed or if runtime adaptation suffices:

**Strategy Decision Tree**:
1.  If signatures match exactly → no bridge needed
2.  If `FunctionN` and specialized variant exists → use specialized interface
3.  If unit-returning → use `JProcedureN` interface
4.  Otherwise → generate bridge method

Sources: [compiler/src/dotty/tools/dotc/transform/Erasure.scala:439-508]()

---

## Generic Signature Generation

For Java interoperability, the compiler generates generic signatures that preserve type parameter information in bytecode. These signatures follow the JVM specification §4.3.4.

```mermaid
graph TB
    subgraph "Scala 3 Generics"
        TypeParams["class C[T <: Number, U]"]
        Methods["def m[X](x: X): List[X]"]
        Bounds["T <: A & B & C"]
    end
    
    subgraph "GenericSignatures"
        JavaSig["javaSig(sym, info)<br/>GenericSignatures.scala"]
        PolyParam["polyParamSig<br/>Type parameters"]
        BoundsSig["boundsSig<br/>Bounds encoding"]
        ClassSig["classSig<br/>Class references"]
    end
    
    subgraph "JVM Signature Strings"
        ClassSig_Out["<T:Ljava/lang/Number;U:Ljava/lang/Object;>"]
        MethodSig_Out["<X:Ljava/lang/Object;>(TX;)Lscala/collection/immutable/List<TX;>;"]
    end
    
    TypeParams --> JavaSig
    Methods --> JavaSig
    Bounds --> JavaSig
    
    JavaSig --> PolyParam
    JavaSig --> BoundsSig
    JavaSig --> ClassSig
    
    PolyParam --> ClassSig_Out
    BoundsSig --> ClassSig_Out
    ClassSig --> MethodSig_Out
```

**Signature Components**

| Scala Construct | JVM Signature | Example |
|-----------------|---------------|---------|
| Type parameter | `T:upper_bound` | `T:Ljava/lang/Number;` |
| Parameterized class | `Lpath<args>;` | `Lscala/List<Ljava/lang/String;>;` |
| Wildcard upper bound | `+Ltype;` | `+Ljava/lang/Number;` |
| Wildcard lower bound | `-Ltype;` | `-Ljava/lang/Integer;` |
| Unbounded wildcard | `*` | `Lscala/List<*>;` |

**Signature Generation Process**

The `javaSig` function builds signatures recursively:

1.  **Sanitize Names**: Ensure valid Java identifiers
2.  **Handle Type Parameters**: Shadow detection and renaming
3.  **Process Bounds**: Convert Scala bounds to JVM format
4.  **Flatten Intersections**: Multiple bounds → interface list
5.  **Special Cases**: Value classes, arrays, primitives

**Intersection Type Handling**

Scala intersection types (`A & B`) are encoded as:
- First member becomes the class reference
- Additional members become interface bounds

Example: `class C[T <: Serializable & Comparable[T]]`
→ Signature: `<T::Ljava/io/Serializable;:Ljava/lang/Comparable<TT;>;>`

Sources: [compiler/src/dotty/tools/dotc/transform/GenericSignatures.scala:28-418]()

---

## Tree Validation

The `TreeChecker` phase validates AST invariants after each compiler phase when running with `-Ycheck:phase`. This is critical for ensuring the backend receives well-formed trees.

```mermaid
graph TB
    subgraph "Validation Checks"
        TypeCheck["Type Checking<br/>Retype all trees"]
        OwnerCheck["Owner Validation<br/>Symbol owners correct"]
        ErasedCheck["Erasure Check<br/>assertErased()"]
        SelectCheck["Select Validity<br/>Member access valid"]
    end
    
    subgraph "Specific Validations"
        NoOrphans["checkNoOrphans<br/>No orphan type params"]
        JavaClass["assertIdentNotJavaClass<br/>No Java classes as values"]
        SymbolMatch["Member symbols match<br/>qualifier types"]
    end
    
    subgraph "Failures"
        TreeError["Tree validation error"]
        Report["Detailed error report"]
    end
    
    TypeCheck --> OwnerCheck
    OwnerCheck --> ErasedCheck
    ErasedCheck --> SelectCheck
    
    ErasedCheck --> NoOrphans
    SelectCheck --> SymbolMatch
    
    TypeCheck --> JavaClass
    
    NoOrphans --> TreeError
    JavaClass --> TreeError
    SymbolMatch --> TreeError
    TreeError --> Report
```

**Critical Invariants**

After erasure, the checker validates:

1.  **Erased Types Only**: All types are valid erased types
2.  **Fixed Symbols**: Term references have stable symbol denotations
3.  **No Type Trees**: Except in specific positions (TypeApply args, ValDef tpt, etc.)
4.  **Owner Chains**: Every symbol's owner matches context owner
5.  **Member Access**: Select nodes reference accessible members

**Example Checks**

```scala
// Check that types are erased
def assertErased(tp: Type, tree: Tree)(using Context): Unit = {
  assert(
    isErasedType(tp) || 
    isAllowed(cls, sourceName),
    s"The type $tp is illegal after erasure"
  )
}

// Check Java class usage
def assertIdentNotJavaClass(tree: Tree): Unit = {
  assert(
    !tree.symbol.isAllOf(JavaModule),
    "Java class can't be used as value"
  )
}
```

Sources: [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:43-232](), [compiler/src/dotty/tools/dotc/transform/Erasure.scala:175-201]()

---

## Backend Target Selection

The compiler selects the appropriate backend based on compilation settings and target platform:

```mermaid
graph TB
    CompilerSettings["Compiler Settings"]
    
    JVMTarget["JVM Target<br/>-Xtarget:jvm<br/>(default)"]
    JSTarget["Scala.js Target<br/>-scalajs flag"]
    
    PicklerPhase["Pickler Phase<br/>Generate TASTY"]
    
    GenBCodePhase["GenBCode Phase<br/>JVM bytecode generation"]
    GenSJSIRPhase["GenSJSIR Phase<br/>Scala.js IR generation"]
    
    ClassFiles[".class files<br/>JVM bytecode"]
    SJSIRFiles[".sjsir files<br/>Scala.js IR"]
    
    CompilerSettings --> JVMTarget
    CompilerSettings --> JSTarget
    
    JVMTarget --> PicklerPhase
    JSTarget --> PicklerPhase
    
    PicklerPhase --> GenBCodePhase
    PicklerPhase --> GenSJSIRPhase
    
    GenBCodePhase --> ClassFiles
    GenSJSIRPhase --> SJSIRFiles
```

**Backend Configuration**

Both backends receive the same pre-processed AST but generate different output formats:

| Backend | Output Format | Primary Use Case |
|---------|---------------|------------------|
| **GenBCode** | JVM `.class` files | Standard Scala/Java interop |
| **GenSJSIR** | Scala.js `.sjsir` files | JavaScript transpilation |

The TASTY pickler runs before both backends, ensuring separate compilation compatibility across all targets.

Sources: [compiler/src/dotty/tools/dotc/transform/Erasure.scala:141-144]()

---

## JVM Backend Overview

The JVM backend (detailed in [JVM Backend](#5.1)) is implemented by the `GenBCode` phase [compiler/src/dotty/tools/backend/jvm/GenBCode.scala:28-31](). Key responsibilities:

-   **Bytecode Emission**: Generates JVM bytecode via ASM library [compiler/src/dotty/tools/backend/jvm/BCodeBodyBuilder.scala:8-9]()
-   **Optimization**: Switch statement generation, constant folding
-   **Interoperability**: Generic signatures for Java compatibility
-   **Static Analysis**: Null safety, reachability analysis

The backend uses the ASM library's `ClassWriter` to build bytecode incrementally, allowing fine-grained control over JVM instructions.

---

## Scala.js Backend Overview

The Scala.js backend (detailed in [Scala.js Backend](#5.2)) is implemented by the `GenSJSIR` phase. Key responsibilities:

-   **IR Generation**: Produces Scala.js intermediate representation
-   **JavaScript Semantics**: Adapts to JavaScript type system
-   **Optimization**: Dead code elimination, inlining
-   **Interop**: JavaScript interoperability features

The Scala.js IR is subsequently processed by the Scala.js linker to produce optimized JavaScript.

---

## Code Generation Best Practices

### Efficiency Considerations

1.  **Minimize Boxing**: The backend attempts to use primitive types when possible
2.  **Static Methods**: Static methods avoid allocating receivers
3.  **Specialized Interfaces**: `Function0$mcI$sp` for primitive-returning lambdas
4.  **Switch Optimization**: Pattern matches on sealed types → table/lookupswitch

### Memory Management

The compiler includes optimizations to reduce memory pressure:

-   **Lazy Val Nulling**: Private fields used only in lazy initializers are nulled after use
-   **Closure Minimization**: Free variable sets are minimized during lambda lifting
-   **Value Class Unboxing**: Value classes avoid allocation when possible

Example from lazy val optimization:

```scala
// Before nulling optimization
lazy val x = expensiveObject.process()

// After (conceptually)
lazy val x = {
  val result = expensiveObject.process()
  expensiveObject = null  // null out if only used here
  result
}
```

Sources: [compiler/src/dotty/tools/dotc/transform/LazyVals.scala:52-58](), [compiler/src/dotty/tools/dotc/transform/CollectNullableFields.scala:14-26]()

---

## Common Backend Infrastructure

### MegaPhase Architecture

Many backend-related transformations use the `MegaPhase` architecture, which combines multiple mini-phases into a single tree traversal for efficiency:

```mermaid
graph LR
    subgraph "MegaPhase"
        Phase1["MiniPhase 1<br/>e.g. ExtensionMethods"]
        Phase2["MiniPhase 2<br/>e.g. LazyVals"]
        Phase3["MiniPhase 3<br/>e.g. Getters"]
    end
    
    Tree["Input Tree"]
    Transformed["Transformed Tree"]
    
    Tree --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Transformed
    
    Note["Single traversal<br/>with multiple transforms"]
    Phase2 -.-> Note
```

Each mini-phase can define `prepare` and `transform` hooks for different tree node types, allowing modular transformation logic while maintaining efficiency.

Sources: [compiler/src/dotty/tools/dotc/transform/MegaPhase.scala:18-142]()

### Tree Copying

Backend phases use special tree copiers that maintain phase-specific information:

-   `cpyBetweenPhases`: Used when copying trees across phase boundaries
-   `cpy`: Standard tree copier within a phase

This ensures that symbol denotations and types remain consistent as trees are transformed.

---

## Summary

The backend receives trees that have been:
1.  Type-erased to JVM-compatible representations
2.  Transformed to eliminate closures via lambda lifting
3.  Validated for correctness via TreeChecker
4.  Enriched with generic signatures for Java interop

From this normalized representation, the compiler can generate either JVM bytecode or Scala.js IR, depending on the target platform. The modular design allows adding new backends without changing the frontend or middle-end transformations.

For implementation details on specific backends, see:
-   [JVM Backend](#5.1) for JVM bytecode generation
-   [Scala.js Backend](#5.2) for JavaScript code generation

Sources: [compiler/src/dotty/tools/dotc/transform/Erasure.scala:41-202](), [compiler/src/dotty/tools/dotc/core/TypeErasure.scala:77-578](), [compiler/src/dotty/tools/dotc/transform/TreeChecker.scala:43-232](), [compiler/src/dotty/tools/dotc/transform/GenericSignatures.scala:28-418]()

---

