<!-- source: DeepWiki mcp.deepwiki.com · repo djkaty/Il2CppInspector · page 3 Type System · fetched 2026-11-16 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/Reflection/Assembly.cs](Il2CppInspector.Common/Reflection/Assembly.cs)
- [Il2CppInspector.Common/Reflection/CustomAttributeData.cs](Il2CppInspector.Common/Reflection/CustomAttributeData.cs)
- [Il2CppInspector.Common/Reflection/EventInfo.cs](Il2CppInspector.Common/Reflection/EventInfo.cs)
- [Il2CppInspector.Common/Reflection/FieldInfo.cs](Il2CppInspector.Common/Reflection/FieldInfo.cs)
- [Il2CppInspector.Common/Reflection/MemberInfo.cs](Il2CppInspector.Common/Reflection/MemberInfo.cs)
- [Il2CppInspector.Common/Reflection/MethodBase.cs](Il2CppInspector.Common/Reflection/MethodBase.cs)
- [Il2CppInspector.Common/Reflection/MethodInfo.cs](Il2CppInspector.Common/Reflection/MethodInfo.cs)
- [Il2CppInspector.Common/Reflection/ParameterInfo.cs](Il2CppInspector.Common/Reflection/ParameterInfo.cs)
- [Il2CppInspector.Common/Reflection/PropertyInfo.cs](Il2CppInspector.Common/Reflection/PropertyInfo.cs)
- [Il2CppInspector.Common/Reflection/TypeInfo.cs](Il2CppInspector.Common/Reflection/TypeInfo.cs)
- [Il2CppInspector.Common/Reflection/TypeModel.cs](Il2CppInspector.Common/Reflection/TypeModel.cs)
- [Il2CppInspector.Common/Reflection/TypeRef.cs](Il2CppInspector.Common/Reflection/TypeRef.cs)
- [Il2CppTests/TestGenerics.cs](Il2CppTests/TestGenerics.cs)

</details>



The Type System in Il2CppInspector provides a comprehensive .NET-like reflection model that represents the structure and metadata of IL2CPP binaries. It serves as a core abstraction layer that allows the inspection, analysis, and manipulation of types, methods, fields, and other members from IL2CPP-compiled applications.

For information about how the reflection system works within this type system, see [Reflection System](#3.1). For details on C++ type representation, see [C++ Type Representation](#3.2).

## Architecture Overview

The Type System mirrors the .NET reflection API while providing specific adaptations for IL2CPP's unique characteristics.

```mermaid
classDiagram
    class TypeModel {
        +Assemblies: List~Assembly~
        +TypesByDefinitionIndex: TypeInfo[]
        +TypesByReferenceIndex: TypeInfo[]
        +TypesByFullName: Dictionary~string, TypeInfo~
        +GetType(string): TypeInfo
        +GetGenericMethod(string, TypeInfo[]): MethodBase
    }
    
    class TypeInfo {
        +Definition: Il2CppTypeDefinition
        +BaseType: TypeInfo
        +DeclaredFields: ReadOnlyCollection~FieldInfo~
        +DeclaredMethods: ReadOnlyCollection~MethodInfo~
        +DeclaredProperties: ReadOnlyCollection~PropertyInfo~
        +DeclaredEvents: ReadOnlyCollection~EventInfo~
        +IsGenericType: bool
        +IsGenericTypeDefinition: bool
        +ElementType: TypeInfo
        +MakeGenericType(): TypeInfo
    }
    
    class MemberInfo {
        +Name: string
        +DeclaringType: TypeInfo
        +CustomAttributes: IEnumerable~CustomAttributeData~
    }
    
    TypeModel --> Assembly: contains
    TypeModel --> TypeInfo: indexes
    MemberInfo <|-- TypeInfo
    TypeInfo --> TypeInfo: BaseType
    TypeInfo --> FieldInfo: contains
    TypeInfo --> MethodInfo: contains
    TypeInfo --> PropertyInfo: contains
    TypeInfo --> EventInfo: contains
```

Sources: [Il2CppInspector.Common/Reflection/TypeModel.cs:15-356](), [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-2519](), [Il2CppInspector.Common/Reflection/MemberInfo.cs:12-48]()

## Core Components

### TypeModel

The `TypeModel` serves as the central repository for all type information extracted from an IL2CPP binary. It contains:

- References to all assemblies in the application
- Indices for accessing types by definition index, reference index, or name
- Methods for resolving various type references and generic arguments

```mermaid
graph TD
    subgraph "TypeModel Indexes"
        TypesByDefinitionIndex["TypesByDefinitionIndex"]
        TypesByReferenceIndex["TypesByReferenceIndex"]
        TypesByFullName["TypesByFullName"]
        MethodsByDefinitionIndex["MethodsByDefinitionIndex"]
    end
    
    TypeModel --> TypesByDefinitionIndex
    TypeModel --> TypesByReferenceIndex
    TypeModel --> TypesByFullName
    TypeModel --> MethodsByDefinitionIndex
    TypeModel --> Assemblies["Assemblies List"]
    TypeModel --> GenericMethods["Generic Methods Dictionary"]
```

Sources: [Il2CppInspector.Common/Reflection/TypeModel.cs:15-176]()

### TypeInfo

The `TypeInfo` class represents individual types in the IL2CPP binary and provides access to their members, attributes, and other metadata. It models both concrete types and type parameters (generic types).

Key properties and capabilities include:
- Access to declared members (fields, methods, properties, events)
- Inheritance and interface implementation relationships
- Generic type handling (parameters, arguments, instantiation)
- Type flags (IsClass, IsInterface, IsEnum, etc.)

Sources: [Il2CppInspector.Common/Reflection/TypeInfo.cs:19-737]()

### Member Representation

The type system includes specialized classes for representing various members:

| Member Type | Class | Description |
|-------------|-------|-------------|
| Methods | `MethodBase`, `MethodInfo` | Represent methods with parameters, return types, and implementation flags |
| Fields | `FieldInfo` | Represent fields with their types, attributes, and memory offsets |
| Properties | `PropertyInfo` | Represent properties with their getter/setter methods |
| Events | `EventInfo` | Represent events with add/remove/raise methods |
| Parameters | `ParameterInfo` | Represent method parameters with their types and default values |
| Attributes | `CustomAttributeData` | Represent custom attributes applied to members |

Sources: [Il2CppInspector.Common/Reflection/MethodBase.cs:16-344](), [Il2CppInspector.Common/Reflection/FieldInfo.cs:14-158](), [Il2CppInspector.Common/Reflection/PropertyInfo.cs:13-91](), [Il2CppInspector.Common/Reflection/EventInfo.cs:12-77](), [Il2CppInspector.Common/Reflection/ParameterInfo.cs:14-137](), [Il2CppInspector.Common/Reflection/CustomAttributeData.cs:12-80]()

## Generic Type Support

The type system provides robust handling of generic types and methods, which are a key component of modern .NET applications.

```mermaid
graph TD
    subgraph "Generic Types"
        GenericTypeDefinition["Generic Type Definition (List<T>)"]
        GenericParameter["Generic Parameter (T)"]
        ConstructedGenericType["Constructed Generic Type (List<int>)"]
    end
    
    GenericTypeDefinition -- "GetGenericArguments()" --> GenericParameter
    GenericTypeDefinition -- "MakeGenericType([int])" --> ConstructedGenericType
    ConstructedGenericType -- "GetGenericArguments()" --> ConcreteType["Concrete Type (int)"]
```

The type system distinguishes between:
- **Generic Type Definitions**: Base templates like `List<T>` 
- **Generic Type Parameters**: Placeholders like `T`
- **Constructed Generic Types**: Concrete instantiations like `List<int>`

Key properties and methods:
- `IsGenericType`: Indicates if a type is generic (either definition or constructed)
- `IsGenericTypeDefinition`: True for generic type definitions (`List<T>`)
- `IsGenericParameter`: True for generic type parameters (`T`)
- `GetGenericArguments()`: Returns type parameters or arguments
- `MakeGenericType()`: Creates a constructed generic type

Similar functionality exists for generic methods through `IsGenericMethod`, `IsGenericMethodDefinition`, and `MakeGenericMethod()`.

Sources: [Il2CppInspector.Common/Reflection/TypeInfo.cs:96-663](), [Il2CppInspector.Common/Reflection/MethodBase.cs:60-211](), [Il2CppTests/TestGenerics.cs:19-147]()

## Type References and Lazy Loading

The type system uses lazy loading through the `TypeRef` class to efficiently handle type references:

```mermaid
classDiagram
    class TypeRef {
        -TypeModel model
        -int referenceIndex
        -int definitionIndex
        -TypeInfo typeInfo
        +TypeInfo Value
        +FromReferenceIndex(): TypeRef
        +FromDefinitionIndex(): TypeRef
        +FromTypeInfo(): TypeRef
    }
    TypeRef --> TypeModel: references
    TypeRef --> TypeInfo: resolves to
```

This mechanism allows for:
- Efficient memory usage by deferring type loading until needed
- Handling of circular references between types
- Consistent type identity (ensuring the same type instance is used throughout)

Sources: [Il2CppInspector.Common/Reflection/TypeRef.cs:9-40]()

## Internal Type Resolution

The type system resolves various IL2CPP type references into `TypeInfo` objects:

```mermaid
graph TD
    Il2CppType["Il2CppType (TypeRef)"]
    
    Il2CppType -- "IL2CPP_TYPE_CLASS" --> ClassType["Class/Struct TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_GENERICINST" --> GenericInstance["Generic Instance TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_ARRAY" --> ArrayType["Array TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_PTR" --> PointerType["Pointer TypeInfo"]
    Il2CppType -- "IL2CPP_TYPE_VAR/MVAR" --> GenericParameter["Generic Parameter TypeInfo"]
    Il2CppType -- "Primitive Types" --> PrimitiveType["Primitive TypeInfo"]
```

Key resolution methods:
- `resolveTypeReference`: Converts IL2CPP type references to `TypeInfo` objects
- `GetTypeFromVirtualAddress`: Resolves types by their virtual memory address
- `GetGenericParameterType`: Resolves generic type parameters

Sources: [Il2CppInspector.Common/Reflection/TypeModel.cs:186-296]()

## Integration with IL2CPP Internal Structures

The type system interfaces directly with IL2CPP's internal structures:

- `Il2CppTypeDefinition`: Raw type definitions from IL2CPP metadata
- `Il2CppMethodDefinition`: Raw method definitions
- `Il2CppFieldDefinition`: Raw field definitions
- `Il2CppGenericClass`, `Il2CppGenericInst`: Generic type instantiation data
- `Il2CppArrayType`: Array type data

These low-level structures are wrapped by the type system's reflection-like API, providing a more accessible interface for inspection and analysis.

Sources: [Il2CppInspector.Common/Reflection/TypeInfo.cs:21-22](), [Il2CppInspector.Common/Reflection/MethodBase.cs:19](), [Il2CppInspector.Common/Reflection/FieldInfo.cs:17]()

## Assembly Organization

Types are organized into assemblies that mirror the structure of the original .NET application:

```mermaid
graph TD
    TypeModel --> Assembly1["Assembly (mscorlib.dll)"]
    TypeModel --> Assembly2["Assembly (UnityEngine.dll)"]
    TypeModel --> Assembly3["Assembly (Game.dll)"]
    
    Assembly1 --> Types1["Defined Types"]
    Assembly2 --> Types2["Defined Types"]
    Assembly3 --> Types3["Defined Types"]
```

Each `Assembly` provides:
- A collection of defined types
- Methods to look up types by name
- Access to assembly-level metadata

Sources: [Il2CppInspector.Common/Reflection/Assembly.cs:11-87](), [Il2CppInspector.Common/Reflection/TypeModel.cs:18]()

## Usage

The type system is used by:

1. **Output generators** that produce C# code stubs, C++ scaffolding, and Python scripts
2. **Analysis components** that examine type hierarchies, method implementations, etc.
3. **Plugin system extensions** that need to access type information

It provides a foundation for understanding and interacting with the structure of IL2CPP binaries in a way that's familiar to .NET developers.

## Conclusion

The Type System forms the backbone of Il2CppInspector, providing a comprehensive representation of IL2CPP binaries in a familiar .NET reflection-like model. It bridges the gap between the low-level IL2CPP implementation and high-level analysis tools, enabling effective reverse engineering of IL2CPP applications.

---

