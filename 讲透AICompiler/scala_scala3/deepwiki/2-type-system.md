<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 2 Type System · fetched 2026-11-17 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/dotc/ast/Desugar.scala](compiler/src/dotty/tools/dotc/ast/Desugar.scala)
- [compiler/src/dotty/tools/dotc/ast/DesugarEnums.scala](compiler/src/dotty/tools/dotc/ast/DesugarEnums.scala)
- [compiler/src/dotty/tools/dotc/ast/TreeInfo.scala](compiler/src/dotty/tools/dotc/ast/TreeInfo.scala)
- [compiler/src/dotty/tools/dotc/ast/Trees.scala](compiler/src/dotty/tools/dotc/ast/Trees.scala)
- [compiler/src/dotty/tools/dotc/ast/tpd.scala](compiler/src/dotty/tools/dotc/ast/tpd.scala)
- [compiler/src/dotty/tools/dotc/ast/untpd.scala](compiler/src/dotty/tools/dotc/ast/untpd.scala)
- [compiler/src/dotty/tools/dotc/cc/Capability.scala](compiler/src/dotty/tools/dotc/cc/Capability.scala)
- [compiler/src/dotty/tools/dotc/cc/CaptureOps.scala](compiler/src/dotty/tools/dotc/cc/CaptureOps.scala)
- [compiler/src/dotty/tools/dotc/cc/CaptureSet.scala](compiler/src/dotty/tools/dotc/cc/CaptureSet.scala)
- [compiler/src/dotty/tools/dotc/cc/CheckCaptures.scala](compiler/src/dotty/tools/dotc/cc/CheckCaptures.scala)
- [compiler/src/dotty/tools/dotc/cc/SepCheck.scala](compiler/src/dotty/tools/dotc/cc/SepCheck.scala)
- [compiler/src/dotty/tools/dotc/cc/Setup.scala](compiler/src/dotty/tools/dotc/cc/Setup.scala)
- [compiler/src/dotty/tools/dotc/config/Config.scala](compiler/src/dotty/tools/dotc/config/Config.scala)
- [compiler/src/dotty/tools/dotc/core/Constraint.scala](compiler/src/dotty/tools/dotc/core/Constraint.scala)
- [compiler/src/dotty/tools/dotc/core/ConstraintHandling.scala](compiler/src/dotty/tools/dotc/core/ConstraintHandling.scala)
- [compiler/src/dotty/tools/dotc/core/Contexts.scala](compiler/src/dotty/tools/dotc/core/Contexts.scala)
- [compiler/src/dotty/tools/dotc/core/Definitions.scala](compiler/src/dotty/tools/dotc/core/Definitions.scala)
- [compiler/src/dotty/tools/dotc/core/Denotations.scala](compiler/src/dotty/tools/dotc/core/Denotations.scala)
- [compiler/src/dotty/tools/dotc/core/Flags.scala](compiler/src/dotty/tools/dotc/core/Flags.scala)
- [compiler/src/dotty/tools/dotc/core/GadtConstraint.scala](compiler/src/dotty/tools/dotc/core/GadtConstraint.scala)
- [compiler/src/dotty/tools/dotc/core/OrderingConstraint.scala](compiler/src/dotty/tools/dotc/core/OrderingConstraint.scala)
- [compiler/src/dotty/tools/dotc/core/PatternTypeConstrainer.scala](compiler/src/dotty/tools/dotc/core/PatternTypeConstrainer.scala)
- [compiler/src/dotty/tools/dotc/core/StdNames.scala](compiler/src/dotty/tools/dotc/core/StdNames.scala)
- [compiler/src/dotty/tools/dotc/core/SymDenotations.scala](compiler/src/dotty/tools/dotc/core/SymDenotations.scala)
- [compiler/src/dotty/tools/dotc/core/Symbols.scala](compiler/src/dotty/tools/dotc/core/Symbols.scala)
- [compiler/src/dotty/tools/dotc/core/TypeApplications.scala](compiler/src/dotty/tools/dotc/core/TypeApplications.scala)
- [compiler/src/dotty/tools/dotc/core/TypeComparer.scala](compiler/src/dotty/tools/dotc/core/TypeComparer.scala)
- [compiler/src/dotty/tools/dotc/core/TypeOps.scala](compiler/src/dotty/tools/dotc/core/TypeOps.scala)
- [compiler/src/dotty/tools/dotc/core/TypeUtils.scala](compiler/src/dotty/tools/dotc/core/TypeUtils.scala)
- [compiler/src/dotty/tools/dotc/core/TyperState.scala](compiler/src/dotty/tools/dotc/core/TyperState.scala)
- [compiler/src/dotty/tools/dotc/core/Types.scala](compiler/src/dotty/tools/dotc/core/Types.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/TreePickler.scala](compiler/src/dotty/tools/dotc/core/tasty/TreePickler.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/TreeUnpickler.scala](compiler/src/dotty/tools/dotc/core/tasty/TreeUnpickler.scala)
- [compiler/src/dotty/tools/dotc/core/unpickleScala2/Scala2Unpickler.scala](compiler/src/dotty/tools/dotc/core/unpickleScala2/Scala2Unpickler.scala)
- [compiler/src/dotty/tools/dotc/parsing/Parsers.scala](compiler/src/dotty/tools/dotc/parsing/Parsers.scala)
- [compiler/src/dotty/tools/dotc/parsing/Scanners.scala](compiler/src/dotty/tools/dotc/parsing/Scanners.scala)
- [compiler/src/dotty/tools/dotc/parsing/Tokens.scala](compiler/src/dotty/tools/dotc/parsing/Tokens.scala)
- [compiler/src/dotty/tools/dotc/printing/PlainPrinter.scala](compiler/src/dotty/tools/dotc/printing/PlainPrinter.scala)
- [compiler/src/dotty/tools/dotc/printing/Printer.scala](compiler/src/dotty/tools/dotc/printing/Printer.scala)
- [compiler/src/dotty/tools/dotc/printing/RefinedPrinter.scala](compiler/src/dotty/tools/dotc/printing/RefinedPrinter.scala)
- [compiler/src/dotty/tools/dotc/printing/Texts.scala](compiler/src/dotty/tools/dotc/printing/Texts.scala)
- [compiler/src/dotty/tools/dotc/reporting/ErrorMessageID.scala](compiler/src/dotty/tools/dotc/reporting/ErrorMessageID.scala)
- [compiler/src/dotty/tools/dotc/reporting/messages.scala](compiler/src/dotty/tools/dotc/reporting/messages.scala)
- [compiler/src/dotty/tools/dotc/transform/PostTyper.scala](compiler/src/dotty/tools/dotc/transform/PostTyper.scala)
- [compiler/src/dotty/tools/dotc/transform/Recheck.scala](compiler/src/dotty/tools/dotc/transform/Recheck.scala)
- [compiler/src/dotty/tools/dotc/transform/SyntheticMembers.scala](compiler/src/dotty/tools/dotc/transform/SyntheticMembers.scala)
- [compiler/src/dotty/tools/dotc/typer/Applications.scala](compiler/src/dotty/tools/dotc/typer/Applications.scala)
- [compiler/src/dotty/tools/dotc/typer/Checking.scala](compiler/src/dotty/tools/dotc/typer/Checking.scala)
- [compiler/src/dotty/tools/dotc/typer/ErrorReporting.scala](compiler/src/dotty/tools/dotc/typer/ErrorReporting.scala)
- [compiler/src/dotty/tools/dotc/typer/Implicits.scala](compiler/src/dotty/tools/dotc/typer/Implicits.scala)
- [compiler/src/dotty/tools/dotc/typer/Inferencing.scala](compiler/src/dotty/tools/dotc/typer/Inferencing.scala)
- [compiler/src/dotty/tools/dotc/typer/Namer.scala](compiler/src/dotty/tools/dotc/typer/Namer.scala)
- [compiler/src/dotty/tools/dotc/typer/ProtoTypes.scala](compiler/src/dotty/tools/dotc/typer/ProtoTypes.scala)
- [compiler/src/dotty/tools/dotc/typer/RefChecks.scala](compiler/src/dotty/tools/dotc/typer/RefChecks.scala)
- [compiler/src/dotty/tools/dotc/typer/Synthesizer.scala](compiler/src/dotty/tools/dotc/typer/Synthesizer.scala)
- [compiler/src/dotty/tools/dotc/typer/TypeAssigner.scala](compiler/src/dotty/tools/dotc/typer/TypeAssigner.scala)
- [compiler/src/dotty/tools/dotc/typer/Typer.scala](compiler/src/dotty/tools/dotc/typer/Typer.scala)
- [compiler/test/dotty/tools/dotc/reporting/CodeActionTest.scala](compiler/test/dotty/tools/dotc/reporting/CodeActionTest.scala)
- [tasty/src/dotty/tools/tasty/TastyFormat.scala](tasty/src/dotty/tools/tasty/TastyFormat.scala)
- [tests/neg-custom-args/i13026.check](tests/neg-custom-args/i13026.check)

</details>



## Purpose and Scope

This document provides an overview of Scala 3's type system architecture, including type representations, type checking operations, and the core algorithms that power type inference and subtyping. The type system is the largest and most complex subsystem in the compiler.

For information about specific subsystems:
- Type representations and the Type hierarchy: see [Type Representations](#2.1)
- The type checking process and Typer component: see [Type Checking](#2.2)
- Subtyping algorithms and constraint solving: see [Type Comparison and Constraints](#2.3)
- Implicit search and given resolution: see [Implicits and Given Resolution](#2.4)
- Pattern matching type operations: see [Pattern Matching](#2.5)
- Capture checking for the capture calculus: see [Capture Checking](#2.6)

## Type System Architecture

The type system consists of several interconnected components that work together to perform type checking, inference, and validation.

```mermaid
graph TB
    subgraph "Type Representations"
        Type["Type [core/Types.scala]"]
        ProxyType["ProxyType [core/Types.scala]"]
        GroundType["GroundType [core/Types.scala]"]
        NamedType["NamedType [core/Types.scala]"]
        SingletonType["SingletonType [core/Types.scala]"]
    end
    
    subgraph "Type Checking Orchestration"
        Typer["Typer [typer/Typer.scala]"]
        TypeAssigner["TypeAssigner [typer/TypeAssigner.scala]"]
        Namer["Namer [typer/Namer.scala]"]
        Context["Context [core/Contexts.scala]"]
    end
    
    subgraph "Type Operations"
        TypeComparer["TypeComparer [core/TypeComparer.scala]"]
        TypeOps["TypeOps [core/TypeOps.scala]"]
        TypeApplications["TypeApplications [core/TypeApplications.scala]"]
        Constraint["Constraint [core/Constraints.scala]"]
    end
    
    subgraph "Type Checking Subsystems"
        Implicits["Implicits [typer/Implicits.scala]"]
        Applications["Applications [typer/Applications.scala]"]
        Checking["Checking [typer/Checking.scala]"]
        Inferencing["Inferencing [typer/Inferencing.scala]"]
    end
    
    Type --> ProxyType
    Type --> GroundType
    ProxyType --> NamedType
    ProxyType --> SingletonType
    
    Typer --> TypeAssigner
    Typer --> TypeComparer
    Typer --> Implicits
    Typer --> Applications
    Context -.provides.-> Typer
    Namer -.creates symbols for.-> Typer
    
    TypeComparer --> Constraint
    TypeComparer --> TypeOps
    Applications --> TypeOps
    Applications --> TypeApplications
    
    Typer --> Checking
    Typer --> Inferencing
    TypeComparer --> Inferencing
```

**Sources:** [compiler/src/dotty/tools/dotc/core/Types.scala:50-97](), [compiler/src/dotty/tools/dotc/typer/Typer.scala:163-173](), [compiler/src/dotty/tools/dotc/core/TypeComparer.scala:33-38]()

## Type Hierarchy

The `Type` class is the root of a hierarchy representing all possible types. Types are divided into `ProxyType` (delegating to an underlying type) and `GroundType` (concrete type constructors).

```mermaid
graph TB
    Type["Type [core/Types.scala]"]
    
    subgraph "ProxyType - Delegating Types"
        ProxyType["ProxyType"]
        NamedType["NamedType"]
        TypeRef["TypeRef"]
        TermRef["TermRef"]
        SingletonType["SingletonType"]
        ThisType["ThisType"]
        SuperType["SuperType"]
        ConstantType["ConstantType"]
        TypeParamRef["TypeParamRef"]
        RefinedType["RefinedType"]
        AppliedType["AppliedType"]
        TypeBounds["TypeBounds"]
        AnnotatedType["AnnotatedType"]
        TypeVar["TypeVar"]
        CapturingType["CapturingType"]
    end
    
    subgraph "GroundType - Concrete Constructors"
        GroundType["GroundType"]
        AndType["AndType"]
        OrType["OrType"]
        MethodType["MethodType"]
        PolyType["PolyType"]
        ClassInfo["ClassInfo"]
        NoType["NoType"]
        WildcardType["WildcardType"]
    end
    
    Type --> ProxyType
    Type --> GroundType
    
    ProxyType --> NamedType
    ProxyType --> SingletonType
    ProxyType --> TypeParamRef
    ProxyType --> RefinedType
    ProxyType --> AppliedType
    ProxyType --> TypeBounds
    ProxyType --> AnnotatedType
    ProxyType --> TypeVar
    ProxyType --> CapturingType
    
    NamedType --> TypeRef
    NamedType --> TermRef
    SingletonType --> ThisType
    SingletonType --> SuperType
    SingletonType --> ConstantType
    
    GroundType --> AndType
    GroundType --> OrType
    GroundType --> MethodType
    GroundType --> PolyType
    GroundType --> ClassInfo
    GroundType --> NoType
    GroundType --> WildcardType
```

**Key Type Classes:**

| Type Class | Purpose | Location |
|------------|---------|----------|
| `Type` | Abstract base class for all types | [compiler/src/dotty/tools/dotc/core/Types.scala:98]() |
| `NamedType` | Types referenced by name (TypeRef, TermRef) | [compiler/src/dotty/tools/dotc/core/Types.scala:61]() |
| `SingletonType` | Types representing single values | [compiler/src/dotty/tools/dotc/core/Types.scala:63]() |
| `AppliedType` | Type applications `F[A, B]` | [compiler/src/dotty/tools/dotc/core/Types.scala:74]() |
| `AndType` / `OrType` | Intersection and union types | [compiler/src/dotty/tools/dotc/core/Types.scala:84-85]() |
| `MethodType` | Method types (parameters → result) | [compiler/src/dotty/tools/dotc/core/Types.scala:87]() |
| `PolyType` | Polymorphic types `[T] → result` | [compiler/src/dotty/tools/dotc/core/Types.scala:86]() |
| `TypeBounds` | Type bounds `>: L <: H` | [compiler/src/dotty/tools/dotc/core/Types.scala:75]() |

**Sources:** [compiler/src/dotty/tools/dotc/core/Types.scala:61-97]()

## Core Type System Components

### Typer: Type Checking Orchestration

The `Typer` class orchestrates the type checking process, transforming untyped trees into typed trees.

**Key Methods and Mixins:**

| Entity | Purpose | Location |
|--------|---------|----------|
| `Typer` | Main class for typechecking trees via `typed` | [compiler/src/dotty/tools/dotc/typer/Typer.scala:163]() |
| `Applications` | Handles method application and argument adaptation | [compiler/src/dotty/tools/dotc/typer/Applications.scala:42]() |
| `Implicits` | Logic for implicit search and given resolution | [compiler/src/dotty/tools/dotc/typer/Implicits.scala:43]() |
| `Checking` | Validates bounds and performs safety checks | [compiler/src/dotty/tools/dotc/typer/Checking.scala:47]() |

**Sources:** [compiler/src/dotty/tools/dotc/typer/Typer.scala:163-173]()

### TypeComparer: Subtyping and Type Equality

The `TypeComparer` class implements the core subtyping relation (`<:<`) and type equality checks. It manages the `Constraint` system for type inference.

```mermaid
graph TB
    topLevelSubType["topLevelSubType(tp1, tp2)"]
    isSubType["isSubType(tp1, tp2)"]
    recur["recur(tp1, tp2)"]
    
    subgraph "Constraint Management"
        Constraint["Constraint [core/Constraint.scala]"]
        addBound["gadtAddBound [core/TypeComparer.scala]"]
    end
    
    topLevelSubType --> isSubType
    isSubType --> recur
    recur --> addBound
    addBound --> Constraint
```

**Key Algorithms:**
- **Subtype checking**: `topLevelSubType` is the main entry point for comparing two types [compiler/src/dotty/tools/dotc/core/TypeComparer.scala:141]().
- **Constraint solving**: Type variables are instantiated based on bounds accumulated in the `TyperState` [compiler/src/dotty/tools/dotc/core/TypeComparer.scala:42-43]().
- **GADT constraints**: Handles constraints inferred for pattern matching [compiler/src/dotty/tools/dotc/core/TypeComparer.scala:134-135]().

**Sources:** [compiler/src/dotty/tools/dotc/core/TypeComparer.scala:33-150]()

### Symbol and Denotation System

Types are connected to definitions through symbols. A `Symbol` has a `SymDenotation` which contains its type information (`info`) and flags.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `SymDenotation` | Represents the contents of a definition (name, flags, info) | [compiler/src/dotty/tools/dotc/core/SymDenotations.scala:35]() |
| `Definitions` | Standard types and symbols (e.g., `Any`, `Int`, `FunctionN`) | [compiler/src/dotty/tools/dotc/core/Definitions.scala:44]() |

**Sources:** [compiler/src/dotty/tools/dotc/core/SymDenotations.scala:35-41](), [compiler/src/dotty/tools/dotc/core/Definitions.scala:44-45]()

## Type System Extensions

### Capture Checking (Experimental)

The capture checking system tracks capabilities and ensures soundness for the capture calculus. It is implemented in the `cc` package.

| Component | Purpose | Location |
|-----------|---------|----------|
| `CheckCaptures` | The main capture checking phase | [compiler/src/dotty/tools/dotc/cc/CheckCaptures.scala:39]() |
| `CapturingType` | Represents a type with a capture set `T^{cs}` | [compiler/src/dotty/tools/dotc/core/Types.scala:81]() |

**Sources:** [compiler/src/dotty/tools/dotc/cc/CheckCaptures.scala:39-43](), [compiler/src/dotty/tools/dotc/core/Types.scala:81]()

### Match Types

Match types allow type-level pattern matching. They are represented as `MatchType` in the hierarchy and are reduced during subtyping if they are concrete.

**Sources:** [compiler/src/dotty/tools/dotc/core/Types.scala:80](), [compiler/src/dotty/tools/dotc/core/TypeComparer.scala:27]()

### Summary

The Scala 3 type system is a unification of traditional object-oriented types and advanced functional features like type lambdas, match types, and capture sets. It relies on the `Typer` to drive checking and the `TypeComparer` to enforce the subtype lattice.

**Sources:** [compiler/src/dotty/tools/dotc/core/Types.scala:50-97](), [compiler/src/dotty/tools/dotc/typer/Typer.scala:163-173]()

---

