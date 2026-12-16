<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 6 Type System · fetched 2026-11-16 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)

</details>



This page documents CFR's type system, which represents Java types at all levels of complexity from primitives to parameterized generics. The type system handles type inference during bytecode analysis, generic type binding and resolution, type hierarchy navigation, and import generation.

For information about how types are used in expressions, see [Expression System](#8). For method signatures and prototypes, see [Methods and Prototypes](#5.2).

## Purpose and Scope

CFR's type system serves three primary functions:

1.  **Type Representation**: Models the complete Java type hierarchy including primitives, reference types, arrays, generics, wildcards, and intersection types.
2.  **Type Inference**: Dynamically tracks and refines types during bytecode analysis using `InferredJavaType` with sophisticated clash resolution.
3.  **Generic Type Resolution**: Binds generic type parameters to concrete types through `GenericTypeBinder` and manages type hierarchies via `BindingSuperContainer`.

The type system is pervasive throughout CFR, used by the bytecode analysis pipeline ([Bytecode Analysis Pipeline](#4)), expression evaluation ([Expression System](#8)), and output generation ([Output Generation](#9)).

## Type Hierarchy

### Core Type Interface

The `JavaTypeInstance` interface defines the contract for all types in CFR.

Title: JavaTypeInstance Hierarchy
```mermaid
graph TB
    subgraph "Code Entity Space"
        JavaTypeInstance["JavaTypeInstance<br/>(interface)"]
        
        RawJavaType["RawJavaType<br/>(enum)"]
        JavaRefTypeInstance["JavaRefTypeInstance<br/>(class)"]
        JavaArrayTypeInstance["JavaArrayTypeInstance<br/>(class)"]
        JavaGenericBaseInstance["JavaGenericBaseInstance<br/>(interface)"]
        JavaIntersectionTypeInstance["JavaIntersectionTypeInstance<br/>(class)"]
        
        JavaGenericRefTypeInstance["JavaGenericRefTypeInstance"]
        JavaGenericPlaceholderTypeInstance["JavaGenericPlaceholderTypeInstance"]
        JavaWildcardTypeInstance["JavaWildcardTypeInstance"]
    end

    JavaTypeInstance --> RawJavaType
    JavaTypeInstance --> JavaRefTypeInstance
    JavaTypeInstance --> JavaArrayTypeInstance
    JavaTypeInstance --> JavaIntersectionTypeInstance
    JavaTypeInstance --> JavaGenericBaseInstance
    
    JavaGenericBaseInstance --> JavaGenericRefTypeInstance
    JavaGenericBaseInstance --> JavaGenericPlaceholderTypeInstance
    JavaGenericBaseInstance --> JavaWildcardTypeInstance
    
    JavaGenericRefTypeInstance -.-> |"wraps"| JavaRefTypeInstance
```
**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:11-100](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java:1-22]()

| Method | Purpose |
| :--- | :--- |
| `getStackType()` | Returns JVM stack type (INT, LONG, FLOAT, DOUBLE, REF, VOID) via `StackType` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:17]() |
| `isComplexType()` | Whether this is a reference type vs primitive [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:19]() |
| `getDeGenerifiedType()` | Strips all generic information (e.g., `Set<Set<?>>` → `Set`) [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:41]() |
| `getRawName()` | Returns fully qualified type name [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:53]() |
| `getBindingSupers()` | Returns type hierarchy information via `BindingSuperContainer` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:61]() |
| `implicitlyCastsTo()` | Tests assignment compatibility per JLS 5.1.2 [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:63]() |

### Primitive Types: RawJavaType

`RawJavaType` is an enum representing Java's primitive types plus special internal types used during analysis [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:19-32]().

Each primitive type knows its JVM `StackType`, boxed name, and valid integer ranges for narrowing (e.g., `BYTE` ranges from -128 to 127) [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:21-24](). It handles implicit casting rules (e.g., `CHAR` to `INT`) via a static `implicitCasts` map [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:48-54]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:19-188]()

### Reference Types: JavaRefTypeInstance

`JavaRefTypeInstance` represents classes and interfaces. It manages:
*   **Inner Class Detection**: Automatically detects inner classes by looking for `$` separators and populates `InnerClassInfo` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:41-55]().
*   **Type Hierarchy**: Lazily loads and caches `BindingSuperContainer` to track inheritance [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:32]().
*   **Annotations**: Supports type-use annotations via `getAnnotatedInstance()` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:84-119]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25-120]()

### Array Types: JavaArrayTypeInstance

`JavaArrayTypeInstance` wraps any `JavaTypeInstance` with a specific number of dimensions [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:18-25](). It supports:
*   **Varargs**: Can be tweaked to report as varargs for method parameters [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:31-38]().
*   **Recursive Stripping**: Can remove one or all dimensions to find the underlying element type [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:158-168]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:17-228]()

## Generic Types and Binding

### JavaGenericRefTypeInstance

Represents parameterized types (e.g., `List<String>`). It wraps a `JavaRefTypeInstance` and a list of type arguments [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:28-32]().
*   **Binding**: The `getBoundInstance()` method uses a `GenericTypeBinder` to replace placeholders with concrete types [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:164-173]().
*   **Wildcard Detection**: Checks for the presence of wildcards (e.g., `? extends T`) [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:146-151]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:25-186]()

### JavaGenericPlaceholderTypeInstance

Represents type variables (e.g., `T`). It tracks the class/method scope where it was defined using a `ConstantPool` reference [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:19-27]().
*   **Foreign Detection**: `hasForeignUnbound()` determines if a placeholder is valid in the current context or if it belongs to an outer class/method, which helps in de-obfuscation and erasure decisions [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:104-114]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:18-245]()

### GenericTypeBinder

`GenericTypeBinder` is the engine for resolving generics. It maintains a mapping from parameter names to `JavaTypeInstance` [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:16]().

Title: Generic Binding Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        MethodCall["Call: List&lt;String&gt; x = method(str)"]
        Inference["Inference: T must be String"]
    end

    subgraph "Code Entity Space"
        GenericTypeBinder["GenericTypeBinder<br/>nameToBoundType"]
        Placeholder["JavaGenericPlaceholderTypeInstance<br/>'T'"]
        BoundType["JavaRefTypeInstance<br/>'String'"]
    end

    MethodCall --> |"triggers"| GenericTypeBinder
    GenericTypeBinder --> |"maps"| Placeholder
    Placeholder --> |"to"| BoundType
    GenericTypeBinder --> |"getBindingFor()"| Inference
```
**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:15-111](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:41-43]()

## Type Inference and Resolution

### InferredJavaType: Dynamic Tracking

`InferredJavaType` allows multiple expressions to share a single type pointer. As bytecode analysis progresses, the type can be "tightened" or refined [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:15-38]().

It uses an internal delegation model (`IJTInternal`) [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:71-109]():
*   **Implementation**: `IJTInternal_Impl` holds the actual type and its source (e.g., `LITERAL`, `FUNCTION`) [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:441-465]().
*   **Clash Handling**: `IJTInternal_Clash` is created when incompatible types meet (e.g., a variable used as both `Integer` and `String`). It attempts to find a common supertype using `getMatches()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:111-155]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:15-187]()

### Type Clash Resolution

The `collapseTypeClash()` method implements the logic for finding the least common supertype [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:190-204](). It uses `BindingSuperContainer` to find the intersection of all superclasses and interfaces of the clashing types [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:133-155]().

For details, see [Type Inference and Resolution](#6.3).

## Type Hierarchy Management

### BindingSuperContainer

`BindingSuperContainer` maps a class to all its superclasses and interfaces, preserving generic bindings [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:10-24](). It categorizes relationships into `IDENTITY`, `EXTENSION`, or `INTERFACE` [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:12-16]().

This is critical for:
*   **Assignment Checks**: `containsBase()` checks if a type is assignable to another [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:55-58]().
*   **Anonymous Class Naming**: `getMostLikelyAnonymousType()` identifies the best base type to display for an anonymous class [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-92]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:10-102]()

### Integration with Constructor Analysis

The type system works with `CreationCollector` to resolve types during object instantiation [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:38-70](). For anonymous inner classes, `ConstructorInvokationAnonymousInner` uses the type system to reconcile arguments passed to the base constructor versus captured variables [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:141-151]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:133-160](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:61-92]()

***

For detailed information on specific subsystems, see the child pages:
*   [Type Hierarchy](#6.1) — Detailed documentation of `JavaTypeInstance` implementations.
*   [Generic Types and Binding](#6.2) — Deep dive into `GenericTypeBinder` and placeholders.
*   [Type Inference and Resolution](#6.3) — Technical details of the `InferredJavaType` delegation and clash logic.
*   [Type Usage and Imports](#6.4) — How types are collected for import generation and hierarchy management.

---

