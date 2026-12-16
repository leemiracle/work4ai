<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 4 Type and Member Definitions · fetched 2026-11-16 -->

# Type and Member Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



## Purpose and Scope

This section covers the core metadata definition classes that represent types and their members in dnlib's in-memory object model. These classes (`TypeDef`, `MethodDef`, `FieldDef`, `PropertyDef`, `EventDef`, `GenericParam`) provide a high-level representation of .NET metadata table rows and are central to reading and manipulating assemblies.

For information about type signatures and the type system, see [Type System](#5). For information about type and member references that point to external assemblies, see [Type References and Specifications](#5.2) and [Member References](#5.3).

## Overview

Type and member definition classes are the primary representation of actual .NET code elements in memory. Each definition class corresponds to a metadata table:

| Class | Table | Purpose |
|-------|-------|---------|
| `TypeDef` | TypeDef | Represents a type (class, interface, struct, enum, delegate) |
| `MethodDef` | Method | Represents a method within a type |
| `FieldDef` | Field | Represents a field within a type |
| `PropertyDef` | Property | Represents a property within a type |
| `EventDef` | Event | Represents an event within a type |
| `GenericParam` | GenericParam | Represents a generic parameter (type or method level) |

These classes are **definitions** (the actual implementation), as opposed to **references** which point to types/members in other assemblies. A `TypeDef` represents a type defined in the current module, while a `TypeRef` represents a reference to a type that might be in another assembly.

**Sources:** [src/DotNet/TypeDef.cs:14-17](), [src/DotNet/MethodDef.cs:15-18](), [src/DotNet/FieldDef.cs:13-16]()

## Definition Classes Architecture

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        TypeDef["TypeDef<br/>(abstract)"]
        MethodDef["MethodDef<br/>(abstract)"]
        FieldDef["FieldDef<br/>(abstract)"]
        PropertyDef["PropertyDef<br/>(abstract)"]
        EventDef["EventDef<br/>(abstract)"]
        GenericParam["GenericParam<br/>(abstract)"]
    end
    
    subgraph "User-Created Implementations"
        TypeDefUser["TypeDefUser"]
        MethodDefUser["MethodDefUser"]
        FieldDefUser["FieldDefUser"]
        PropertyDefUser["PropertyDefUser"]
        EventDefUser["EventDefUser"]
        GenericParamUser["GenericParamUser"]
    end
    
    subgraph "Metadata Implementations"
        TypeDefMD["TypeDefMD"]
        MethodDefMD["MethodDefMD"]
        FieldDefMD["FieldDefMD"]
        PropertyDefMD["PropertyDefMD"]
        EventDefMD["EventDefMD"]
        GenericParamMD["GenericParamMD"]
    end
    
    TypeDef --> TypeDefUser
    TypeDef --> TypeDefMD
    MethodDef --> MethodDefUser
    MethodDef --> MethodDefMD
    FieldDef --> FieldDefUser
    FieldDef --> FieldDefMD
    PropertyDef --> PropertyDefUser
    PropertyDef --> PropertyDefMD
    EventDef --> EventDefUser
    EventDef --> EventDefMD
    GenericParam --> GenericParamUser
    GenericParam --> GenericParamMD
```

Each definition class has two concrete implementations:
- **User classes** (`*User`): Created programmatically by the user when constructing new assemblies
- **MD classes** (`*MD`): Created when reading existing assemblies from metadata tables

**Sources:** [src/DotNet/TypeDef.cs:1861-1931](), [src/DotNet/MethodDef.cs:1409-1531]()

## Type Containment Hierarchy

```mermaid
graph TB
    Module["ModuleDef"]
    TypeDef["TypeDef"]
    NestedType["Nested TypeDef"]
    MethodDef["MethodDef"]
    FieldDef["FieldDef"]
    PropertyDef["PropertyDef"]
    EventDef["EventDef"]
    ParamDef["ParamDef"]
    GenericParamType["GenericParam<br/>(Type-level)"]
    GenericParamMethod["GenericParam<br/>(Method-level)"]
    
    Module -->|"Types"| TypeDef
    TypeDef -->|"NestedTypes"| NestedType
    TypeDef -->|"Methods"| MethodDef
    TypeDef -->|"Fields"| FieldDef
    TypeDef -->|"Properties"| PropertyDef
    TypeDef -->|"Events"| EventDef
    TypeDef -->|"GenericParameters"| GenericParamType
    MethodDef -->|"ParamDefs"| ParamDef
    MethodDef -->|"GenericParameters"| GenericParamMethod
    PropertyDef -.->|"GetMethod/SetMethod"| MethodDef
    EventDef -.->|"AddMethod/RemoveMethod"| MethodDef
```

Types contain members, and members reference back to their declaring type through the `DeclaringType` property. Properties and events are metadata constructs that reference their accessor methods.

**Sources:** [src/DotNet/TypeDef.cs:224-252](), [src/DotNet/TypeDef.cs:420-432](), [src/DotNet/TypeDef.cs:436-464]()

## Key Interfaces

All definition classes implement several common interfaces that enable metadata manipulation:

```mermaid
graph LR
    subgraph "Core Interfaces"
        IMDTokenProvider["IMDTokenProvider"]
        ICodedToken["ICodedToken"]
        IMemberRef["IMemberRef"]
        IMemberDef["IMemberDef"]
        IHasCustomAttribute["IHasCustomAttribute"]
        IFullName["IFullName"]
    end
    
    subgraph "Definition Classes"
        TypeDef["TypeDef"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
        PropertyDef["PropertyDef"]
        EventDef["EventDef"]
    end
    
    IMDTokenProvider --> ICodedToken
    ICodedToken --> IMemberRef
    IMemberRef --> IMemberDef
    
    IMemberDef -.implements.-> TypeDef
    IMemberDef -.implements.-> MethodDef
    IMemberDef -.implements.-> FieldDef
    IMemberDef -.implements.-> PropertyDef
    IMemberDef -.implements.-> EventDef
    
    IHasCustomAttribute -.implements.-> TypeDef
    IFullName -.implements.-> TypeDef
```

Key interfaces include:

- **`IMDTokenProvider`**: Provides the metadata token (`MDToken`) and row ID (`Rid`) [src/DotNet/ICodedToken.cs:11-21]()
- **`IMemberDef`**: Identifies this as a member definition (vs reference) [src/DotNet/ICodedToken.cs:777-783]()
- **`IHasCustomAttribute`**: Provides access to custom attributes [src/DotNet/ICodedToken.cs:863-879]()
- **`IFullName`**: Provides the full name of the type/member [src/DotNet/ICodedToken.cs:669-680]()
- **`IMemberRef`**: Identifies what kind of member this is (type, method, field, etc.) [src/DotNet/ICodedToken.cs:710-771]()

**Sources:** [src/DotNet/TypeDef.cs:17](), [src/DotNet/MethodDef.cs:18](), [src/DotNet/ICodedToken.cs:777-792]()

## Lazy Loading Pattern

All definition classes loaded from metadata (`*MD` classes) use lazy initialization to improve performance. Properties are only loaded when first accessed:

```mermaid
graph LR
    Access["Property Access<br/>e.g., typeDef.Methods"]
    Check{"Is field<br/>initialized?"}
    Initialize["Initialize<br/>InitializeMethods()"]
    Return["Return<br/>cached value"]
    
    Access --> Check
    Check -->|No| Initialize
    Initialize --> Return
    Check -->|Yes| Return
```

This pattern is implemented using:
- Protected fields (e.g., `methods`, `fields`)
- Initialization check methods (e.g., `InitializeMethods()`)
- Virtual initialization methods that subclasses override

Example from `TypeDef`:

```
TypeDef.Methods property:
  → if (methods is null)
      InitializeMethods()
  → return methods

TypeDefMD.InitializeMethods():
  → Loads method RIDs from metadata
  → Creates LazyList<MethodDef>
```

**Sources:** [src/DotNet/TypeDef.cs:241-252](), [src/DotNet/TypeDef.cs:225-236](), [src/DotNet/MethodDef.cs:119-130]()

## TypeDef: Type Definition

`TypeDef` is the most important definition class, representing a complete type definition. Key properties:

| Property | Description |
|----------|-------------|
| `Name` | Type name (without namespace) |
| `Namespace` | Namespace containing the type |
| `Attributes` | Type attributes (visibility, layout, etc.) |
| `BaseType` | Base type (`ITypeDefOrRef`) |
| `Methods` | Collection of method definitions |
| `Fields` | Collection of field definitions |
| `Properties` | Collection of property definitions |
| `Events` | Collection of event definitions |
| `NestedTypes` | Collection of nested type definitions |
| `GenericParameters` | Generic type parameters |
| `Interfaces` | Implemented interfaces |

**Helper Properties:**
- `IsValueType`: Returns true for value types
- `IsEnum`: Returns true for enums
- `IsDelegate`: Returns true for delegates
- `IsNested`: Returns true if this is a nested type

**Sources:** [src/DotNet/TypeDef.cs:150-177](), [src/DotNet/TypeDef.cs:580-665](), [src/DotNet/TypeDef.cs:668-670]()

## MethodDef: Method Definition

`MethodDef` represents a method within a type. Key properties:

| Property | Description |
|----------|-------------|
| `Name` | Method name |
| `Signature` / `MethodSig` | Method signature |
| `Attributes` | Method attributes (access, virtual, etc.) |
| `ImplAttributes` | Implementation attributes (IL, native, etc.) |
| `Parameters` | Parameter list |
| `ParamDefs` | Parameter definitions (with metadata) |
| `Body` / `MethodBody` | Method body (CIL or native) |
| `GenericParameters` | Generic method parameters |
| `Overrides` | Method overrides |
| `DeclaringType` | Type that owns this method |

**Special Methods:**
- Static constructor: `.cctor`
- Instance constructor: `.ctor`

**Helper Properties:**
- `IsStatic`, `IsVirtual`, `IsAbstract`, `IsFinal`
- `IsConstructor`, `IsStaticConstructor`, `IsInstanceConstructor`
- `HasReturnType`: Returns true if method returns a value

**Sources:** [src/DotNet/MethodDef.cs:96-114](), [src/DotNet/MethodDef.cs:390-445](), [src/DotNet/MethodDef.cs:19-20]()

## FieldDef: Field Definition

`FieldDef` represents a field within a type. Key properties:

| Property | Description |
|----------|-------------|
| `Name` | Field name |
| `Signature` / `FieldSig` | Field signature |
| `Attributes` | Field attributes (access, static, etc.) |
| `FieldType` | Type of the field |
| `Constant` | Constant value (for const fields) |
| `InitialValue` | Initial value (for fields with RVA) |
| `FieldOffset` | Field offset (for explicit layout) |
| `MarshalType` | Marshal type (for P/Invoke) |

**Helper Properties:**
- `IsStatic`, `IsInitOnly` (readonly), `IsLiteral` (const)
- `HasConstant`, `HasFieldRVA`

**Sources:** [src/DotNet/FieldDef.cs:87-113](), [src/DotNet/FieldDef.cs:407-465]()

## PropertyDef and EventDef

### PropertyDef

Properties are metadata-only constructs that group getter and setter methods:

| Property | Description |
|----------|-------------|
| `Name` | Property name |
| `Type` / `PropertySig` | Property signature |
| `GetMethod` | First getter method |
| `SetMethod` | First setter method |
| `GetMethods` | All getter methods |
| `SetMethods` | All setter methods |
| `OtherMethods` | Other associated methods |

**Sources:** [src/DotNet/PropertyDef.cs:43-72](), [src/DotNet/PropertyDef.cs:156-226]()

### EventDef

Events are also metadata-only constructs that group event methods:

| Property | Description |
|----------|-------------|
| `Name` | Event name |
| `EventType` | Event type (delegate type) |
| `AddMethod` | Add accessor method |
| `RemoveMethod` | Remove accessor method |
| `InvokeMethod` | Invoke method (rarely used) |
| `OtherMethods` | Other associated methods |

**Sources:** [src/DotNet/EventDef.cs:40-68](), [src/DotNet/EventDef.cs:111-165]()

## GenericParam: Generic Parameters

`GenericParam` represents generic type or method parameters (e.g., `T` in `List<T>`):

| Property | Description |
|----------|-------------|
| `Name` | Parameter name (e.g., "T") |
| `Number` | Parameter position (0, 1, 2, ...) |
| `Owner` | Owning type or method (`ITypeOrMethodDef`) |
| `Flags` | Generic parameter attributes |
| `GenericParamConstraints` | Type constraints |

**Key Properties:**
- `DeclaringType`: Returns owner if it's a `TypeDef`
- `DeclaringMethod`: Returns owner if it's a `MethodDef`
- `IsCovariant`, `IsContravariant`: Variance flags
- `HasReferenceTypeConstraint`, `HasNotNullableValueTypeConstraint`: Constraint flags

**Sources:** [src/DotNet/GenericParam.cs:34-97](), [src/DotNet/GenericParam.cs:102-159]()

## Custom Attributes and Debug Information

All definition classes support custom attributes and custom debug information:

```mermaid
graph LR
    DefClass["Definition Class<br/>(TypeDef, MethodDef, etc.)"]
    CustomAttr["CustomAttributeCollection"]
    DebugInfo["IList&lt;PdbCustomDebugInfo&gt;"]
    
    DefClass -->|"CustomAttributes"| CustomAttr
    DefClass -->|"CustomDebugInfos"| DebugInfo
```

- **`CustomAttributes`**: Collection of custom attributes (from `[Attribute]` syntax)
- **`CustomDebugInfos`**: Collection of custom debug information from PDB files
- Both use lazy initialization when loaded from metadata

**Sources:** [src/DotNet/TypeDef.cs:466-505](), [src/DotNet/MethodDef.cs:269-303]()

## Creating New Definitions

To create new types and members programmatically, use the `*User` classes:

**Creating a TypeDef:**
```
var typeDef = new TypeDefUser("MyNamespace", "MyClass", 
    module.CorLibTypes.Object.TypeDefOrRef);
typeDef.Attributes = TypeAttributes.Public | TypeAttributes.Class;
```

**Creating a MethodDef:**
```
var method = new MethodDefUser("MyMethod", 
    MethodSig.CreateInstance(module.CorLibTypes.Void),
    MethodImplAttributes.IL,
    MethodAttributes.Public);
typeDef.Methods.Add(method);
```

**Creating a FieldDef:**
```
var field = new FieldDefUser("myField",
    new FieldSig(module.CorLibTypes.Int32),
    FieldAttributes.Private);
typeDef.Fields.Add(field);
```

**Sources:** [src/DotNet/TypeDef.cs:1861-1931](), [src/DotNet/MethodDef.cs:1409-1471](), [src/DotNet/FieldDef.cs:706-741]()

## Member Resolution

`TypeDef` provides methods to find members by name and signature:

| Method | Purpose |
|--------|---------|
| `FindMethod(name, sig)` | Finds method by name and signature |
| `FindMethods(name)` | Finds all methods with given name |
| `FindField(name, sig)` | Finds field by name and signature |
| `FindProperty(name)` | Finds property by name |
| `FindEvent(name)` | Finds event by name |
| `FindStaticConstructor()` | Finds `.cctor` method |
| `FindDefaultConstructor()` | Finds parameterless `.ctor` |

These methods respect access modifiers and private scope rules. They support signature comparison options through `SigComparerOptions`.

**Sources:** [src/DotNet/TypeDef.cs:962-1004](), [src/DotNet/TypeDef.cs:1126-1191]()

## Thread Safety

When compiled with `THREAD_SAFE`, all definition classes use read-write locks to protect lazy-initialized fields. This ensures thread-safe access when multiple threads read metadata concurrently.

```csharp
#if THREAD_SAFE
    readonly Lock theLock = Lock.Create();
#endif
```

Lock acquisition happens before checking initialization state and is released after initialization completes.

**Sources:** [src/DotNet/TypeDef.cs:23-25](), [src/DotNet/MethodDef.cs:27-29]()

## Summary

Type and member definition classes form the core of dnlib's in-memory metadata representation:

- **TypeDef** contains all members of a type
- **MethodDef** represents methods with optional CIL bodies
- **FieldDef** represents fields with optional constant values
- **PropertyDef** and **EventDef** are metadata constructs that reference methods
- **GenericParam** represents generic type/method parameters
- All classes use lazy loading for performance
- `*User` classes are for programmatic creation, `*MD` classes are for metadata reading

For detailed information on each class, see the child pages: [TypeDef: Type Definitions](#4.1), [MethodDef: Method Definitions](#4.2), [FieldDef, PropertyDef, and EventDef](#4.3), and [Generic Parameters and Custom Attributes](#4.4).

---

