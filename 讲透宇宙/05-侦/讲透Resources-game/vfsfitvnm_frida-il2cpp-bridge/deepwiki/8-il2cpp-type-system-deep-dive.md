<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 8 IL2CPP Type System Deep Dive · fetched 2026-11-16 -->

# IL2CPP Type System Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/GameAssembly.cs](test/GameAssembly.cs)

</details>



This document explores the complexities of IL2CPP's type system through detailed analysis of real-world test cases and type hierarchies. The IL2CPP type system handles intricate scenarios including complex inheritance chains, generic type instantiation, method overload resolution, and nested type definitions.

Understanding these type system internals is crucial for advanced usage of frida-il2cpp-bridge, particularly when dealing with complex applications that use sophisticated .NET type patterns.

For basic API usage, see [Classes & Types](#5.2). For advanced generic handling, see [Generic Type Handling](#9.1).

## Complex Type Hierarchies in Practice

The [test/GameAssembly.cs]() file contains sophisticated type hierarchies that demonstrate IL2CPP's type system capabilities. These test cases reveal how IL2CPP handles real-world scenarios including deep inheritance chains, generic constraints, and complex method overload resolution.

### Test Case Overview

The test assembly defines multiple type hierarchy patterns:

| Pattern | Example Classes | Purpose |
|---------|----------------|---------|
| Basic Inheritance | `Class`, `Interface` | Basic class-interface relationship |
| Overload Resolution | `OverloadTest.Root` → `Child1` → `Child11` | Complex method dispatch |
| Generic Instantiation | `AbstractGenericClass<T,U>` variations | Generic type handling |
| Nested Types | `Class.InnerClass.InnerInnerClass` | Nested type resolution |
| Value Types | `Struct`, `EmptyStruct` | Struct handling |
| Enumerations | `Enum`, `LongEnum`, `EmptyEnum` | Enum type variations |

Sources:
- test/GameAssembly.cs:1-331

## Complex Inheritance Chains

The test assembly demonstrates sophisticated inheritance patterns that IL2CPP must handle correctly. The `OverloadTest` class family shows how method resolution works across inheritance hierarchies.

### OverloadTest Hierarchy Structure

```mermaid
classDiagram
    class "OverloadTest" {
        +int a
        +OverloadTest(int b)
        +int A(Child3 instance)
        +int A(Root instance)
        +int A(Child1 instance)
        +int A~T~(Child4~Child4~T~~ instance)
        +int A(Child41~Child1,Child2~ instance)
        +int B(Root a, Child1 b)
        +int B(Child1 a, Root b)
        +static int D(Child1 a)
        +int D(Root a)
    }
    
    class "OverloadTest.Nested" {
        +Nested(int b)
        +int A(Child2 instance)
        +new int C()
    }
    
    class "Root" {
    }
    
    class "Child1" {
    }
    
    class "Child11" {
    }
    
    class "Child2" {
    }
    
    class "Child3" {
    }
    
    class "Child31" {
    }
    
    class "Child311" {
    }
    
    class "Child4~T~" {
    }
    
    class "Child41~T,U~" {
    }
    
    "OverloadTest" <|-- "OverloadTest.Nested"
    "Root" <|-- "Child1"
    "Child1" <|-- "Child11"
    "Root" <|-- "Child2"
    "Root" <|-- "Child3"
    "Child3" <|-- "Child31"
    "Child31" <|-- "Child311"
    "Root" <|-- "Child4~T~"
    "Child4~T~" <|-- "Child41~T,U~"
```

This hierarchy tests IL2CPP's ability to resolve method overloads correctly when dealing with inheritance relationships, including scenarios where methods are overridden, hidden with `new`, or involve generic type parameters.

Sources:
- test/GameAssembly.cs:36-166

## Generic Type Instantiation Patterns

IL2CPP handles generic types through a sophisticated instantiation system. The test assembly demonstrates three distinct patterns of generic type usage that showcase different levels of type parameter resolution.

### Generic Instantiation Hierarchy

```mermaid
classDiagram
    class "AbstractGenericClass~T,U~" {
        <<abstract>>
    }
    
    class "PartiallyInflatedClass~T~" {
        +inherits AbstractGenericClass~T,String~
    }
    
    class "InflatedClass" {
        +inherits AbstractGenericClass~String,String~
    }
    
    "AbstractGenericClass~T,U~" <|-- "PartiallyInflatedClass~T~"
    "AbstractGenericClass~T,U~" <|-- "InflatedClass"
```

### Generic Type Resolution States

| Type | Generic Parameters | Resolution State | IL2CPP Behavior |
|------|-------------------|------------------|-----------------|
| `AbstractGenericClass<T,U>` | T, U unbound | Generic Definition | Creates template structure |
| `PartiallyInflatedClass<T>` | T unbound, U=String | Partially Inflated | Binds one parameter, keeps other generic |
| `InflatedClass` | T=String, U=String | Fully Inflated | Creates concrete type instance |

This pattern tests IL2CPP's ability to handle partial generic specialization, where some type parameters are bound while others remain generic.

Sources:
- test/GameAssembly.cs:168-181

## Method Inflation and Generic Resolution

The `MethodInflateTest` namespace demonstrates IL2CPP's method inflation system, where generic methods are specialized for specific type arguments. This process involves complex resolution logic for method overloads within generic class hierarchies.

### Method Inflation Test Hierarchy

```mermaid
classDiagram
    class "MethodInflateTest.Parent~ClassType~" {
        +static int A~T~()
        +static int A~T,U~()
        +static int B()
        +static int B~T~(T a)
        +static int B~T,U~()
        +static int C(ClassType a)
        +static int C~T~(T a)
        +static int C~T~(String a)
        +static int D(ClassType a)
    }
    
    class "MethodInflateTest.Child" {
        +static int A~T,U,V~()
        +inherits Parent~System.Object~
    }
    
    "MethodInflateTest.Parent~ClassType~" <|-- "MethodInflateTest.Child"
```

### Method Resolution Complexity

The test cases demonstrate several challenging scenarios:

| Method Pattern | Challenge | Example |
|---------------|-----------|---------|
| Generic Overloads | Multiple generic arities | `A<T>()` vs `A<T,U>()` vs `A<T,U,V>()` |
| Mixed Generic/Non-Generic | Generic and non-generic variants | `B()` vs `B<T>(T a)` vs `B<T,U>()` |
| Class Type Parameters | Methods using class generics | `C(ClassType a)` where `ClassType` is class parameter |
| Type Constraint Overloads | Same signature, different constraints | `C<T>(T a)` vs `C<T>(String a)` |

This complexity tests IL2CPP's ability to correctly resolve method calls when multiple generic and non-generic overloads exist within inherited generic classes.

Sources:
- test/GameAssembly.cs:286-330

## Nested Type Hierarchies

IL2CPP supports arbitrarily deep nested type definitions. The test assembly includes nested classes that demonstrate how IL2CPP handles type name resolution and member access across nested scopes.

### Nested Class Structure

```mermaid
classDiagram
    class "Class" {
        +static int sfield
        +int field
        +static Enum enumfield
        +void Method(bool* pointer, ref bool reference, bool[] array)
        +static void StaticGenericMethod~T,U~(T t, U u)
    }
    
    class "Class.InnerClass" {
    }
    
    class "Class.InnerClass.InnerInnerClass" {
    }
    
    "Class" +-- "Class.InnerClass"
    "Class.InnerClass" +-- "Class.InnerClass.InnerInnerClass"
```

### IL2CPP Test Classes

The test assembly includes specialized classes for testing IL2CPP bridge functionality:

```mermaid
classDiagram
    class "Il2CppClassTest" {
    }
    
    class "Il2CppClassTest.HierarchyTest" {
    }
    
    class "Il2CppClassTest.GenericsTest" {
        +inherits List~Int32~
    }
    
    class "Il2CppObjectTest" {
        +static int F
        +int G
        +static int A(int a)
        +int A(string a)
        +static int B()
        +static int C(int a)
        +int C()
    }
    
    class "Il2CppObjectTest.BaseTest" {
        +Il2CppObjectTest D()
    }
    
    class "Il2CppObjectTest.MemberLookupTest" {
        +new static int G
        +int H
        +new static void C()
        +static void D()
        +void D(int a)
    }
    
    "Il2CppClassTest" <|-- "Il2CppClassTest.HierarchyTest"
    "Il2CppClassTest" <|-- "Il2CppClassTest.GenericsTest"
    "Il2CppObjectTest" <|-- "Il2CppObjectTest.BaseTest"
    "Il2CppObjectTest" <|-- "Il2CppObjectTest.MemberLookupTest"
```

These specialized test classes validate frida-il2cpp-bridge's ability to correctly navigate nested type definitions and resolve member conflicts when methods or fields are hidden using the `new` keyword.

Sources:
- test/GameAssembly.cs:3-34, 193-259

## Value Type and Enumeration Handling

IL2CPP's type system includes sophisticated handling of value types and enumerations. The test assembly demonstrates various value type patterns that frida-il2cpp-bridge must handle correctly.

### Value Type Variations

```mermaid
classDiagram
    class "Struct" {
        <<struct>>
    }
    
    class "EmptyStruct" {
        <<struct>>
    }
    
    class "Enum" {
        <<enumeration>>
        First
        Second
        Third
    }
    
    class "LongEnum" {
        <<enumeration>>
        +underlying: ulong
        First
        Second
        Third
    }
    
    class "EmptyEnum" {
        <<enumeration>>
    }
```

### Enumeration Type Complexity

| Enumeration | Underlying Type | Usage Context | IL2CPP Considerations |
|-------------|----------------|---------------|---------------------|
| `Enum` | `int` (default) | Static field assignment | Default enum handling |
| `LongEnum` | `ulong` | Explicit underlying type | Size and alignment handling |
| `EmptyEnum` | `int` (default) | No defined values | Empty enum edge case |

The test demonstrates enum usage in static field initialization: `Class.enumfield = Enum.Second`, which tests IL2CPP's static constructor and enum value assignment mechanisms.

Sources:
- test/GameAssembly.cs:183-191, 261-278

## Complex Method Overload Resolution

The test assembly demonstrates challenging method overload scenarios that IL2CPP must resolve correctly. These cases test the type system's ability to handle complex parameter matching and inheritance relationships.

### Method Overload Resolution Flow

```mermaid
flowchart TD
    A["Method Call"] --> B["Find Declaring Type"]
    B --> C["Collect All Methods with Name"]
    C --> D["Filter by Parameter Count"]
    D --> E["Score Each Candidate"]
    E --> F["Check Inheritance Distance"]
    F --> G["Check Generic Constraints"]
    G --> H["Select Best Match"]
    H --> I["Invoke Selected Method"]
    
    subgraph "Scoring Criteria"
        J["Exact Type Match: Score 0"]
        K["Inheritance Match: Score > 0"]
        L["Generic Constraint: Score varies"]
        M["Boxing/Unboxing: Penalty"]
    end
    
    E --> J
    E --> K
    E --> L
    E --> M
```

### Complex Overload Test Cases

The `OverloadTest` class demonstrates several challenging scenarios:

| Method Group | Overload Challenge | Resolution Criteria |
|--------------|-------------------|-------------------|
| `A(...)` | Mixed inheritance and generics | `Child3` vs `Root` vs `Child1` vs `Child4<Root>` vs generic `Child4<Child4<T>>` |
| `B(...)` | Parameter order dependency | `B(Root, Child1)` vs `B(Child1, Root)` |
| `C(...)` | Optional parameters vs overloads | `C()` vs `C(int)` |
| `D(...)` | Static vs instance resolution | `static D(Child1)` vs `instance D(Root)` |
| `E(...)` | Deep inheritance chains | `E(Child11, Root)` vs `E(Root, Child1)` |

Sources:
- test/GameAssembly.cs:36-166

## Value Type Handling

IL2CPP treats value types (.NET structs) differently from reference types:

1. Value types are stored directly in the memory location, without an object header
2. When passed as parameters, they may be passed by value or by reference
3. When used as fields, they are embedded within the containing object's memory
4. Boxing occurs when value types need to be treated as reference types

frida-il2cpp-bridge handles these complexities by:

- Detecting when a type is a value type
- Properly handling memory layout differences
- Supporting boxing and unboxing operations
- Managing memory allocation for value type arrays

Sources:
- test/GameAssembly.cs:183-191

## Summary

Understanding IL2CPP internals is crucial for effectively using frida-il2cpp-bridge. The IL2CPP system creates native representations of .NET concepts, and the bridge provides JavaScript abstractions over these native structures.

By maintaining mappings between JavaScript objects and IL2CPP's native memory layout, frida-il2cpp-bridge enables powerful runtime analysis and manipulation capabilities for Unity applications.

For more information about advanced usage patterns such as generic type handling and value type operations, see [Generic Type Handling](#9.1) and [Value Type Boxing & Unboxing](#9.2).

---

