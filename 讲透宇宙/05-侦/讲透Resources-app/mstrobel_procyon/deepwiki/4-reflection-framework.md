<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · page 4 Reflection Framework · fetched 2026-11-16 -->

# Reflection Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java](Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java](Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java)
- [README.md](README.md)

</details>



This page introduces the `procyon-reflection` module: its purpose, its design origin, and the capabilities it provides. Detailed documentation of the type system internals is in [Type System](#4.1), and documentation of runtime class generation is in [Dynamic Type Generation](#4.2). For information about using `procyon-reflection` as a foundation for expression tree compilation, see [Expressions Framework](#5).

---

## Purpose

The standard Java reflection API (`java.lang.reflect`) has limited support for generic type inspection. While it can retrieve raw `Class` objects and `ParameterizedType` representations, it provides no unified abstraction for constructing, comparing, or reasoning about generic types — particularly around wildcard capture, intersection bounds, erasure, and assignability.

`procyon-reflection` replaces this with a single type hierarchy rooted at `Type<T>`, modeled after .NET's `System.Reflection` and `System.Reflection.Emit` APIs. In addition to deep generic type inspection, the module includes code generation facilities (`TypeBuilder`, `MethodBuilder`, `CodeGenerator`) that allow new JVM classes to be synthesized at runtime. These facilities are used directly by `procyon-expressions` when compiling lambda expression trees into executable delegates.

---

## Motivation: Shortcomings of `java.lang.reflect`

The standard API surface provides `java.lang.reflect.Type`, `ParameterizedType`, `TypeVariable`, `WildcardType`, and `GenericArrayType` as separate, largely unrelated interfaces. There is no built-in way to:

- Determine whether `List<String>` is assignable to `Iterable<? extends CharSequence>`.
- Construct a new parameterized type from components (`Type.makeGenericType(...)`).
- Inspect the upper and lower bounds of a wildcard and navigate the type graph.
- Create a new class with generic parameters and emit bytecode into it.

`procyon-reflection` provides all of these. The following example demonstrates the core API:

```java
final Type<Map> map = Type.of(Map.class);
final Type<?> rawMap = map.getErasedType();
final Type<Map<String, Integer>> boundMap = map.makeGenericType(Types.String, Types.Integer);

System.out.println(map.getDeclaredMethods().get(1));      // public abstract V put(K, V)
System.out.println(rawMap.getDeclaredMethods().get(1));   // public abstract Object put(Object, Object)
System.out.println(boundMap.getDeclaredMethods().get(1)); // public abstract Integer put(String, Integer)
```

Sources: [README.md:17-45]()

---

## Module Layout

All public API classes live under the package `com.strobel.reflection`. Code generation classes are under the sub-package `com.strobel.reflection.emit`.

| Package | Key Classes |
|---|---|
| `com.strobel.reflection` | `Type`, `ReflectedType`, `ArrayType`, `CompoundType`, `WildcardType`, `GenericParameter`, `TypeBindings`, `TypeCache`, `Helper`, `Resolver` |
| `com.strobel.reflection.emit` | `TypeBuilder`, `MethodBuilder`, `ConstructorBuilder`, `FieldBuilder`, `GenericParameterBuilder`, `CodeGenerator`, `TypeBuilderInstantiation` |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:1-50](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:1-35]()

---

## High-Level Component Map

**Diagram: Type<T> hierarchy and supporting infrastructure**

```mermaid
graph TD
    TypeAbstract["Type&lt;T&gt;\n(abstract base class)"]
    ReflectedType["ReflectedType&lt;T&gt;\n(wraps Class&lt;?&gt;)"]
    ArrayType["ArrayType&lt;T&gt;\n(component element type)"]
    CompoundType["CompoundType&lt;T&gt;\n(intersection bounds)"]
    WildcardType["WildcardType&lt;T&gt;\n(? extends / ? super)"]
    GenericParameter["GenericParameter&lt;T&gt;\n(type variable)"]
    TypeBuilder["TypeBuilder&lt;T&gt;\n(in-progress generated class)"]
    GenericParameterBuilder["GenericParameterBuilder&lt;T&gt;\n(generic param for TypeBuilder)"]
    TypeBuilderInstantiation["TypeBuilderInstantiation&lt;T&gt;\n(parameterized TypeBuilder)"]

    TypeAbstract --> ReflectedType
    TypeAbstract --> ArrayType
    TypeAbstract --> CompoundType
    TypeAbstract --> WildcardType
    TypeAbstract --> GenericParameter
    TypeAbstract --> TypeBuilder
    TypeAbstract --> GenericParameterBuilder
    TypeAbstract --> TypeBuilderInstantiation

    Resolver["Resolver\n(java.lang.reflect -> Type hierarchy)"]
    TypeCache["TypeCache\n(Key -> Type instance map)"]
    Helper["Helper\n(isSubtype, isAssignable,\ncapture, erasure, glb)"]
    TypeBindings["TypeBindings\n(generic param -> type arg mapping)"]

    Resolver --> ReflectedType
    Resolver --> TypeCache
    TypeCache --> TypeAbstract
    Helper --> TypeAbstract
    TypeBindings --> TypeAbstract
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:44-106](), [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java:27-35](), [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java:24-43](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:25-51](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java:26-35]()

---

## Key Entry Points

**Diagram: How callers obtain and use Type instances**

```mermaid
flowchart LR
    UserCode["User / Library Code"]

    subgraph "Obtain a Type"
        TypeOf["Type.of(Class&lt;T&gt;)"]
        TypeForName["Type.forName(String)"]
        TypeMakeGeneric["type.makeGenericType(Type...)"]
        TypeMakeArray["type.makeArrayType()"]
        TypeMakeWildcard["Type.makeWildcard() /\nType.makeExtendsWildcard(Type) /\nType.makeSuperWildcard(Type)"]
    end

    subgraph "Inspect Members"
        GetMethod["type.getMethod(name, Type...)"]
        GetField["type.getField(name)"]
        GetConstructor["type.getConstructor(Type...)"]
        GetMembers["type.getMembers()"]
    end

    subgraph "Type Queries"
        IsAssignable["type.isAssignableFrom(Type)"]
        IsSubType["type.isSubTypeOf(Type)"]
        GetTypeArgs["type.getTypeArguments()"]
        GetErasedClass["type.getErasedClass()"]
    end

    subgraph "Generate a Type"
        TypeBuilderNew["new TypeBuilder(name, modifiers, ...)"]
        MethodBuilderNew["typeBuilder.defineMethod(...)"]
        CreateType["typeBuilder.createType()"]
    end

    UserCode --> TypeOf & TypeForName
    TypeOf & TypeForName --> TypeMakeGeneric & TypeMakeArray & TypeMakeWildcard
    TypeMakeGeneric --> GetMethod & GetField & IsAssignable & GetTypeArgs
    UserCode --> TypeBuilderNew --> MethodBuilderNew --> CreateType
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:76-92](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:742-835](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:534-557]()

---

## Relationship to Other Modules

`procyon-reflection` sits between `procyon-core` (which supplies utilities like `VerifyArgument`, `Fences`, and collections) and the two dependent modules that consume it.

```mermaid
graph LR
    Core["procyon-core\n(utilities, Freezable, collections)"]
    Reflection["procyon-reflection\nType&lt;T&gt; hierarchy\nTypeBuilder / CodeGenerator"]
    Expressions["procyon-expressions\nLambdaCompiler uses TypeBuilder\nto emit delegate classes"]
    CompilerTools["procyon-compilertools\nMetadataSystem uses Type&lt;T&gt;\nfor type resolution"]

    Core --> Reflection
    Reflection --> Expressions
    Reflection --> CompilerTools
```

The `Resolver` class is the bridge between the raw `java.lang.reflect` API and the `Type<T>` hierarchy: it walks `Class<?>`, `ParameterizedType`, `TypeVariable`, and `WildcardType` instances from the JDK and produces corresponding `ReflectedType`, `GenericParameter`, and `WildcardType` instances that are cached in a process-wide `TypeCache`.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:40-175](), [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java:27-80]()

---

## Sub-Pages

| Page | Coverage |
|---|---|
| [Type System (4.1)](#4.1) | `Type<T>` and all its concrete subtypes, `Resolver`, `TypeCache`, `TypeBindings`, `Helper` (subtype and assignability logic, capture conversion, erasure) |
| [Dynamic Type Generation (4.2)](#4.2) | `TypeBuilder`, `MethodBuilder`, `ConstructorBuilder`, `FieldBuilder`, `GenericParameterBuilder`, `CodeGenerator` for bytecode emission, `TypeBuilderInstantiation`, and the `ExpressionContext` thread-local |

---

