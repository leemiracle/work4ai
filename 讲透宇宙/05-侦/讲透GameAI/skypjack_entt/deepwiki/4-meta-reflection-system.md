<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 4 Meta Reflection System · fetched 2026-11-12 -->

# Meta Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/meta.md
- src/entt/meta/factory.hpp
- src/entt/meta/meta.hpp
- src/entt/meta/node.hpp
- src/entt/meta/policy.hpp
- src/entt/meta/utility.hpp
- test/entt/meta/meta_any.cpp
- test/entt/meta/meta_data.cpp
- test/entt/meta/meta_func.cpp
- test/entt/meta/meta_handle.cpp
- test/entt/meta/meta_type.cpp
- test/entt/meta/meta_utility.cpp

</details>



## Purpose and Scope

The Meta Reflection System provides runtime type introspection and manipulation capabilities for C++ types in EnTT. This system is non-intrusive (no modification of reflected types required), macro-free, and supports reflecting data members, functions, constructors, base classes, and conversion functions. Users can query type information, invoke functions, and manipulate data at runtime through a unified interface.

This page provides an architectural overview of the reflection system. For detailed information on specific aspects:
- Type registration and runtime resolution: see [Type Registration and Resolution](#4.1)
- Working with type-erased values: see [Meta Any and Type Operations](#4.2)
- Container and pointer support: see [Container and Pointer Traits](#4.3)
- Return policies and context management: see [Policies and Context Management](#4.4)

## System Architecture

The reflection system operates in two distinct phases: a **registration phase** (typically at startup) where type metadata is collected, and a **runtime phase** where this metadata is queried and used.

### Component Overview

```mermaid
graph TB
    subgraph "Registration Phase"
        UserCode["User Registration Code"]
        Factory["meta_factory&lt;Type&gt;"]
    end
    
    subgraph "Metadata Storage"
        Context["meta_context<br/>Global Type Database"]
        TypeNode["meta_type_node<br/>Type Metadata"]
        Descriptor["meta_type_descriptor<br/>Members & Functions"]
    end
    
    subgraph "Runtime Query Phase"
        Resolve["resolve&lt;T&gt;()<br/>resolve(id)"]
        MetaType["meta_type<br/>Type Interface"]
        MetaData["meta_data<br/>Data Member"]
        MetaFunc["meta_func<br/>Function"]
    end
    
    subgraph "Runtime Values"
        MetaAny["meta_any<br/>Type-Erased Value"]
        MetaHandle["meta_handle<br/>Instance Wrapper"]
    end
    
    UserCode -->|"creates"| Factory
    Factory -->|"populates"| Context
    Context -->|"stores"| TypeNode
    TypeNode -->|"contains"| Descriptor
    
    Resolve -->|"queries"| Context
    Resolve -->|"returns"| MetaType
    MetaType -->|"provides access to"| MetaData
    MetaType -->|"provides access to"| MetaFunc
    
    MetaData -->|"returns"| MetaAny
    MetaFunc -->|"returns"| MetaAny
    MetaFunc -->|"accepts"| MetaHandle
```

**Sources:** [src/entt/meta/meta.hpp:1-1600](), [src/entt/meta/factory.hpp:1-600](), [src/entt/meta/node.hpp:1-300]()

### Registration Phase Architecture

During registration, the `meta_factory<Type>` class template is used to build metadata for types. This metadata is stored in a global `meta_context` database, indexed by type identifiers.

```mermaid
graph LR
    subgraph "Factory API"
        Type["meta_factory&lt;MyType&gt;"]
        TypeReg[".type(id, name)"]
        DataReg[".data&lt;member&gt;(id)"]
        FuncReg[".func&lt;function&gt;(id)"]
        CtorReg[".ctor&lt;Args...&gt;()"]
        BaseReg[".base&lt;Base&gt;()"]
        ConvReg[".conv&lt;To&gt;()"]
    end
    
    subgraph "Internal Storage Nodes"
        DataNode["meta_data_node"]
        FuncNode["meta_func_node"]
        CtorNode["meta_ctor_node"]
        BaseNode["meta_base_node"]
        ConvNode["meta_conv_node"]
    end
    
    Type --> TypeReg
    Type --> DataReg
    Type --> FuncReg
    Type --> CtorReg
    Type --> BaseReg
    Type --> ConvReg
    
    DataReg -.creates.-> DataNode
    FuncReg -.creates.-> FuncNode
    CtorReg -.creates.-> CtorNode
    BaseReg -.creates.-> BaseNode
    ConvReg -.creates.-> ConvNode
```

**Sources:** [src/entt/meta/factory.hpp:153-503](), [src/entt/meta/node.hpp:64-149]()

## Core Components

### meta_factory

The `meta_factory<Type>` class template is the primary interface for registering type metadata. It provides a fluent API that returns itself from all member functions, enabling method chaining.

| Method | Purpose | Example |
|--------|---------|---------|
| `type(id, name)` | Assigns identifier and optional name | `.type("MyClass"_hs, "MyClass")` |
| `data<Member>(id)` | Registers data member or property | `.data<&MyType::value>("value"_hs)` |
| `func<Function>(id)` | Registers member or free function | `.func<&MyType::compute>("compute"_hs)` |
| `ctor<Args...>()` | Registers constructor | `.ctor<int, double>()` |
| `base<Base>()` | Registers base class relationship | `.base<BaseClass>()` |
| `conv<To>()` | Registers conversion function | `.conv<int>()` |
| `traits(value)` | Sets user-defined trait flags | `.traits(my_traits::serializable)` |
| `custom<T>(args)` | Attaches custom user data | `.custom<char>('x')` |

**Sources:** [src/entt/meta/factory.hpp:158-503]()

### meta_type

The `meta_type` class represents a reflected type at runtime. It provides methods to query type properties and access registered metadata.

```mermaid
graph TB
    MetaType["meta_type"]
    
    Properties["Type Properties<br/>• id()<br/>• name()<br/>• size_of()<br/>• is_arithmetic()<br/>• is_class()<br/>• is_pointer()"]
    
    Access["Metadata Access<br/>• data(id)<br/>• func(id)<br/>• base()<br/>• construct(args)"]
    
    TypeOps["Type Operations<br/>• can_cast(other)<br/>• can_convert(other)<br/>• from_void(ptr)"]
    
    MetaType --> Properties
    MetaType --> Access
    MetaType --> TypeOps
```

**Sources:** [src/entt/meta/meta.hpp:1141-1500]()

### meta_any

The `meta_any` class is a type-erased container that wraps values of any type while maintaining their meta type information. It extends `entt::any` with reflection-aware operations.

Key capabilities:
- **Type conversion**: `allow_cast<T>()` attempts conversion through registered conversion functions or base class casts
- **Member access**: `get(id)` and `set(id, value)` for data members
- **Function invocation**: `invoke(id, args...)` for member functions
- **Container proxies**: `as_sequence_container()` and `as_associative_container()` for reflected containers
- **Dereferencing**: `operator*()` for pointer-like types

**Sources:** [src/entt/meta/meta.hpp:158-637]()

### meta_data and meta_func

These classes represent reflected data members and functions respectively.

```mermaid
graph LR
    subgraph "meta_data Operations"
        DataType["type()"]
        DataGet["get(instance)"]
        DataSet["set(instance, value)"]
        DataTraits["is_const()<br/>is_static()"]
    end
    
    subgraph "meta_func Operations"
        FuncRet["ret()"]
        FuncArg["arg(index)"]
        FuncInvoke["invoke(instance, args)"]
        FuncTraits["is_const()<br/>is_static()<br/>arity()"]
    end
```

**Sources:** [src/entt/meta/meta.hpp:784-1140]()

## Type Metadata Storage

Internally, the reflection system stores metadata in a hierarchical node structure managed by `meta_context`.

### Storage Architecture

```mermaid
graph TB
    Context["meta_context<br/>std::map&lt;id_type, unique_ptr&lt;meta_type_node&gt;&gt;"]
    
    TypeNode["meta_type_node<br/>• type_info* info<br/>• id_type id<br/>• const char* name<br/>• meta_traits traits<br/>• size_of<br/>• default_constructor<br/>• conversion_helper<br/>• from_void"]
    
    Descriptor["meta_type_descriptor<br/>• vector&lt;meta_ctor_node&gt; ctor<br/>• vector&lt;meta_base_node&gt; base<br/>• vector&lt;meta_conv_node&gt; conv<br/>• vector&lt;meta_data_node&gt; data<br/>• vector&lt;meta_func_node&gt; func"]
    
    DataNode["meta_data_node<br/>• id, name<br/>• traits<br/>• set, get function pointers<br/>• custom data"]
    
    FuncNode["meta_func_node<br/>• id, name<br/>• traits<br/>• invoke function pointer<br/>• next (overload chain)<br/>• custom data"]
    
    Context -->|"contains"| TypeNode
    TypeNode -->|"owns unique_ptr to"| Descriptor
    Descriptor -->|"contains vector of"| DataNode
    Descriptor -->|"contains vector of"| FuncNode
```

**Sources:** [src/entt/meta/node.hpp:126-149](), [src/entt/meta/context.hpp:1-100]()

### Type Traits System

The `meta_traits` enum defines both built-in and user-defined type characteristics:

| Trait Category | Flags | Usage |
|----------------|-------|-------|
| **Type Classification** | `is_arithmetic`, `is_integral`, `is_signed`, `is_array`, `is_enum`, `is_class`, `is_pointer` | Automatically set based on C++ type traits |
| **Member Classification** | `is_const`, `is_static` | Set for data members and functions |
| **Special Properties** | `is_pointer_like`, `is_sequence_container`, `is_associative_container` | Set based on trait specializations |
| **User-Defined** | Upper 16 bits available | Custom application-specific traits |

**Sources:** [src/entt/meta/node.hpp:29-61]()

## Registration and Resolution Flow

### Complete Registration Example

```mermaid
sequenceDiagram
    participant User as User Code
    participant Factory as meta_factory<MyClass>
    participant Context as meta_context
    participant Storage as meta_type_node
    
    User->>Factory: meta_factory<MyClass>{}
    Factory->>Storage: setup_node_for<MyClass>()
    Factory->>Context: emplace(type_hash, node)
    
    User->>Factory: .type("MyClass"_hs)
    Factory->>Storage: node.id = hash
    
    User->>Factory: .data<&MyClass::value>("value"_hs)
    Factory->>Storage: descriptor->data.push_back(data_node)
    
    User->>Factory: .func<&MyClass::compute>("compute"_hs)
    Factory->>Storage: descriptor->func.push_back(func_node)
    
    User->>Factory: .ctor<int>()
    Factory->>Storage: descriptor->ctor.push_back(ctor_node)
```

**Sources:** [src/entt/meta/factory.hpp:134-503](), [src/entt/meta/node.hpp:214-271]()

### Runtime Resolution Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Resolve as resolve<T>()
    participant Context as meta_context
    participant Type as meta_type
    participant Data as meta_data
    
    User->>Resolve: resolve<MyClass>()
    Resolve->>Context: find(type_hash<MyClass>)
    Context-->>Resolve: meta_type_node*
    Resolve-->>User: meta_type
    
    User->>Type: .data("value"_hs)
    Type->>Context: look_for<data>(node, id)
    Context-->>Type: meta_data_node*
    Type-->>User: meta_data
    
    User->>Data: .get(instance)
    Data->>Data: invoke getter function
    Data-->>User: meta_any
```

**Sources:** [src/entt/meta/resolve.hpp:1-100](), [src/entt/meta/node.hpp:167-186]()

## Helper Utilities

The reflection system provides helper functions for common operations:

| Utility | Purpose | File |
|---------|---------|------|
| `meta_dispatch<Policy>(value)` | Wraps a value as `meta_any` with specified policy | [src/entt/meta/utility.hpp:167-191]() |
| `meta_arg<TypeList>(index)` | Gets the meta type of the i-th type in a type list | [src/entt/meta/utility.hpp:250-265]() |
| `meta_setter<Type, Member>` | Internal function to set data member values | [src/entt/meta/utility.hpp:275-306]() |
| `meta_getter<Type, Member>` | Internal function to get data member values | [src/entt/meta/utility.hpp:308-360]() |
| `meta_invoke<Type, Func>` | Internal function to invoke member/free functions | [src/entt/meta/utility.hpp:206-227]() |
| `meta_construct<Type, Args...>` | Internal function to construct instances | [src/entt/meta/utility.hpp:229-238]() |
| `forward_as_meta(value)` | Creates non-owning `meta_any` reference | [src/entt/meta/meta.hpp:646-660]() |

**Sources:** [src/entt/meta/utility.hpp:1-400]()

## Policy System

Return value policies control how values are wrapped when returned from functions or data member access:

```mermaid
graph LR
    subgraph "Policy Types"
        AsValue["as_value_t<br/>Returns by value (copy/move)"]
        AsVoid["as_void_t<br/>Discards return value"]
        AsRef["as_ref_t<br/>Returns non-const reference"]
        AsCRef["as_cref_t<br/>Returns const reference"]
        AsIs["as_is_t<br/>Preserves value category"]
    end
    
    subgraph "Default Behaviors"
        DataDefault["data() uses as_value_t"]
        FuncDefault["func() uses as_value_t"]
    end
    
    AsValue -.used by.-> DataDefault
    AsValue -.used by.-> FuncDefault
```

Policies are specified as template parameters when registering members:
- `factory.data<&Type::member, as_ref_t>("member")` returns references
- `factory.func<&Type::method, as_void_t>("method")` discards return value

**Sources:** [src/entt/meta/policy.hpp:1-75](), [src/entt/meta/utility.hpp:167-191]()

## Meta Context

The `meta_context` class provides the storage backend for all type metadata. By default, a global context is used via `locator<meta_ctx>`, but users can create and manage separate contexts for isolation.

```mermaid
graph TB
    Locator["locator&lt;meta_ctx&gt;<br/>Global context accessor"]
    
    Context1["meta_context #1<br/>(default global)"]
    Context2["meta_context #2<br/>(user-managed)"]
    
    Types1["Type metadata set A"]
    Types2["Type metadata set B"]
    
    Locator -->|"provides access to"| Context1
    Context1 --> Types1
    Context2 --> Types2
```

**Sources:** [src/entt/meta/context.hpp:1-100](), [src/entt/locator/locator.hpp:1-200]()

## Summary

The Meta Reflection System in EnTT provides:

1. **Two-phase operation**: Compile-time registration via `meta_factory`, runtime querying via `resolve()`
2. **Type-erased storage**: `meta_any` wraps values while preserving type information
3. **Complete type metadata**: Data members, functions, constructors, base classes, conversions
4. **Non-intrusive design**: No macros, no modification to reflected types
5. **Flexible policies**: Control how values are returned from operations
6. **Container support**: Built-in reflection for sequence and associative containers
7. **Context isolation**: Support for multiple independent reflection databases

For implementation details on specific features, refer to the related sub-pages listed at the beginning of this document.

**Sources:** [src/entt/meta/meta.hpp:1-1600](), [src/entt/meta/factory.hpp:1-600](), [src/entt/meta/node.hpp:1-300](), [docs/md/meta.md:1-500]()

---

