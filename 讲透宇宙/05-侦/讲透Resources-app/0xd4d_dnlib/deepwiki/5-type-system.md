<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 5 Type System · fetched 2026-11-16 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/ExportedType.cs](src/DotNet/ExportedType.cs)
- [src/DotNet/IType.cs](src/DotNet/IType.cs)
- [src/DotNet/MemberRef.cs](src/DotNet/MemberRef.cs)
- [src/DotNet/MethodSpec.cs](src/DotNet/MethodSpec.cs)
- [src/DotNet/TypeRef.cs](src/DotNet/TypeRef.cs)
- [src/DotNet/TypeSig.cs](src/DotNet/TypeSig.cs)
- [src/DotNet/TypeSpec.cs](src/DotNet/TypeSpec.cs)

</details>



## Purpose and Scope

This document describes dnlib's type system, which provides in-memory representations of .NET types, type signatures, and type references. The type system is the foundation for representing all type information in .NET assemblies, from simple primitive types to complex generic instantiations.

This page provides a high-level overview of the type system architecture. For detailed information about specific components:
- Type signatures (the `TypeSig` hierarchy) are covered in [Type Signatures (TypeSig Hierarchy)](#5.1)
- Type references (`TypeRef`, `TypeSpec`, `ExportedType`) are covered in [Type References and Specifications](#5.2)
- Member references (`MemberRef`, `MethodSpec`) are covered in [Member References](#5.3)

For information about resolution (converting references to definitions), see [Resolution and Import System](#6).

---

## Core Type System Components

The dnlib type system consists of three primary categories of types:

| Category | Purpose | Key Classes | Metadata Table |
|----------|---------|-------------|----------------|
| **Type Signatures** | In-memory representation of type usage | `TypeSig`, `CorLibTypeSig`, `GenericInstSig`, `PtrSig`, etc. | TypeSpec (indirectly) |
| **Type References** | References to types (possibly external) | `TypeRef`, `TypeSpec`, `ExportedType` | TypeRef, TypeSpec, ExportedType |
| **Type Definitions** | Actual type implementations | `TypeDef` | TypeDef |

**Sources:** [src/DotNet/TypeSig.cs:1-250](), [src/DotNet/TypeRef.cs:1-50](), [src/DotNet/IType.cs:1-73]()

---

## Type System Architecture

The following diagram shows the relationships between the major type system components:

```mermaid
graph TB
    subgraph "Type Signatures - In-Memory Representation"
        TypeSig["TypeSig<br/>(abstract base)"]
        LeafSig["LeafSig<br/>(terminal types)"]
        NonLeafSig["NonLeafSig<br/>(wrapper types)"]
        
        TypeSig --> LeafSig
        TypeSig --> NonLeafSig
        
        LeafSig --> TypeDefOrRefSig["TypeDefOrRefSig<br/>(wraps ITypeDefOrRef)"]
        LeafSig --> GenericSig["GenericSig<br/>(GenericVar/GenericMVar)"]
        LeafSig --> GenericInstSig["GenericInstSig<br/>(List&lt;int&gt;)"]
        LeafSig --> FnPtrSig["FnPtrSig<br/>(function pointer)"]
        
        NonLeafSig --> PtrSig["PtrSig<br/>(pointer)"]
        NonLeafSig --> ByRefSig["ByRefSig<br/>(by reference)"]
        NonLeafSig --> ArraySigBase["ArraySigBase<br/>(arrays)"]
        NonLeafSig --> ModifierSig["ModifierSig<br/>(C modifiers)"]
    end
    
    subgraph "Type References - Cross-Module Types"
        ITypeDefOrRef["ITypeDefOrRef<br/>(interface)"]
        TypeRef["TypeRef<br/>(external type ref)"]
        TypeSpec["TypeSpec<br/>(wraps TypeSig)"]
        ExportedType["ExportedType<br/>(type forwarding)"]
        TypeDef["TypeDef<br/>(actual definition)"]
        
        ITypeDefOrRef -.implemented by.-> TypeRef
        ITypeDefOrRef -.implemented by.-> TypeSpec
        ITypeDefOrRef -.implemented by.-> TypeDef
    end
    
    subgraph "Member References"
        MemberRef["MemberRef<br/>(field/method ref)"]
        MethodSpec["MethodSpec<br/>(generic method)"]
    end
    
    TypeDefOrRefSig -.contains.-> ITypeDefOrRef
    TypeSpec -.contains.-> TypeSig
    GenericInstSig -.contains.-> TypeSig
    PtrSig -.wraps.-> TypeSig
    ByRefSig -.wraps.-> TypeSig
    ArraySigBase -.wraps.-> TypeSig
    
    TypeRef -.resolves to.-> TypeDef
    TypeSpec -.resolves to.-> TypeDef
    ExportedType -.resolves to.-> TypeDef
    
    MemberRef -.references.-> ITypeDefOrRef
    MethodSpec -.references.-> IMethodDefOrRef
```

**Sources:** [src/DotNet/TypeSig.cs:7-35](), [src/DotNet/TypeRef.cs:15](), [src/DotNet/TypeSpec.cs:15](), [src/DotNet/ExportedType.cs:14]()

---

## The IType Interface

All types in dnlib implement the `IType` interface, which provides a common abstraction for working with types regardless of their concrete implementation:

```mermaid
graph LR
    IType["IType"]
    
    IType --> TypeSig["TypeSig<br/>(signatures)"]
    IType --> TypeRef["TypeRef<br/>(references)"]
    IType --> TypeDef["TypeDef<br/>(definitions)"]
    IType --> TypeSpec["TypeSpec<br/>(specifications)"]
    IType --> ExportedType["ExportedType<br/>(forwarded types)"]
    
    IType -.provides.-> Properties["• TypeName<br/>• Namespace<br/>• FullName<br/>• ReflectionFullName<br/>• AssemblyQualifiedName<br/>• IsValueType<br/>• IsPrimitive<br/>• ScopeType<br/>• DefinitionAssembly"]
```

The `IType` interface provides key properties:

| Property | Description | Example |
|----------|-------------|---------|
| `TypeName` | Simple type name | `"String"` |
| `Namespace` | Type namespace | `"System"` |
| `FullName` | Complete type name | `"System.String"` |
| `ReflectionFullName` | Reflection-compatible name | `"System.String"` |
| `AssemblyQualifiedName` | Name with assembly | `"System.String, mscorlib, Version=..."` |
| `ScopeType` | Root type defining scope | The `TypeDef` or `TypeRef` |
| `DefinitionAssembly` | Assembly containing type | The `IAssembly` reference |
| `IsValueType` | Is value type | `true` for structs |
| `IsPrimitive` | Is primitive type | `true` for int, bool, etc. |

**Sources:** [src/DotNet/IType.cs:4-72]()

---

## Type Signatures vs. Type References

A key distinction in dnlib's type system is between **type signatures** and **type references**:

### Type Signatures (TypeSig)

Type signatures represent the **syntactic structure** of how types are used in signatures, fields, local variables, etc. They form a tree structure describing type modifiers and composition.

**Key characteristics:**
- Represent type **usage** patterns (e.g., "pointer to int", "array of string")
- Form a compositional hierarchy (wrappers around base types)
- Stored in `#Blob` heap in metadata
- Do not directly map to metadata tables

**Example:** `int**[]` (array of pointers to pointers to int) is represented as:
```
SZArraySig → PtrSig → PtrSig → CorLibTypeSig(Int32)
```

### Type References (TypeRef, TypeSpec, ExportedType)

Type references represent **references to actual types**, which may be defined in other modules or assemblies.

**Key characteristics:**
- Each has a metadata table row (TypeRef, TypeSpec, ExportedType)
- Can be **resolved** to a `TypeDef` (the actual type definition)
- Used when referencing types across module boundaries
- `TypeSpec` wraps a `TypeSig` for generic instantiations

**Example:** A reference to `List<int>` from `mscorlib` is represented as:
```
TypeSpec → GenericInstSig → (ClassSig → TypeRef("List`1")) + [CorLibTypeSig(Int32)]
```

**Sources:** [src/DotNet/TypeSig.cs:38-249](), [src/DotNet/TypeRef.cs:15-289](), [src/DotNet/TypeSpec.cs:15-254]()

---

## Type Signature Hierarchy Overview

The `TypeSig` class hierarchy in [src/DotNet/TypeSig.cs:7-35]() is organized into two major branches:

### Leaf Signatures (LeafSig)

Leaf signatures are **terminal nodes** in the type tree—they don't wrap other types. The `Next` property always returns `null`.

| Class | Element Type | Description | Example |
|-------|--------------|-------------|---------|
| `CorLibTypeSig` | Varies | Core library primitives | `System.Int32`, `System.String` |
| `ClassSig` | `Class` | Reference types | Class references |
| `ValueTypeSig` | `ValueType` | Value types | Struct references |
| `GenericVar` | `Var` | Generic type parameter | `T` in `List<T>` |
| `GenericMVar` | `MVar` | Generic method parameter | `T` in `Method<T>()` |
| `GenericInstSig` | `GenericInst` | Generic instantiation | `List<int>` |
| `FnPtrSig` | `FnPtr` | Function pointer | Unmanaged function pointer |
| `SentinelSig` | `Sentinel` | Vararg sentinel | Marks end of fixed params |

### Non-Leaf Signatures (NonLeafSig)

Non-leaf signatures **wrap** another type signature. The `Next` property returns the wrapped type.

| Class | Element Type | Description | Example |
|-------|--------------|-------------|---------|
| `PtrSig` | `Ptr` | Unmanaged pointer | `int*` |
| `ByRefSig` | `ByRef` | Managed reference | `ref int` in C# |
| `SZArraySig` | `SZArray` | Single-dim array (zero-based) | `int[]` |
| `ArraySig` | `Array` | Multi-dimensional array | `int[,]` |
| `CModReqdSig` | `CModReqd` | Required C modifier | `volatile int` |
| `CModOptSig` | `CModOpt` | Optional C modifier | Custom modifiers |
| `PinnedSig` | `Pinned` | Pinned type | Pinned local variables |

For detailed information on each type signature class, see [Type Signatures (TypeSig Hierarchy)](#5.1).

**Sources:** [src/DotNet/TypeSig.cs:7-35](), [src/DotNet/TypeSig.cs:469-477](), [src/DotNet/TypeSig.cs:907-921]()

---

## Type Reference Components

### TypeRef - External Type References

`TypeRef` represents a reference to a type defined in another module or assembly. It has:

- **ResolutionScope**: Where to find the type (`AssemblyRef`, `ModuleRef`, or nested `TypeRef`)
- **Namespace**: Type namespace
- **Name**: Type name
- **Resolve()**: Method to find the corresponding `TypeDef`

**Example usage:**
```
TypeRef for System.String:
  - ResolutionScope: AssemblyRef("mscorlib")
  - Namespace: "System"
  - Name: "String"
```

### TypeSpec - Generic Instantiations

`TypeSpec` wraps a `TypeSig` to represent generic type instantiations and complex type constructs that don't fit in `TypeRef`.

**Common uses:**
- Generic instantiations: `List<int>`, `Dictionary<string, int>`
- Array types: `int[]`, `string[,]`
- Pointer types: `int*`
- Generic parameters: `T`, `!0`

### ExportedType - Type Forwarding

`ExportedType` enables type forwarding, where a type's implementation has moved to a different assembly but the original assembly still exports the type for compatibility.

**Properties:**
- **TypeDefId**: Token of the original TypeDef
- **TypeName/TypeNamespace**: Type identification
- **Implementation**: Where the type is now located (`AssemblyRef` or `FileDef`)
- **IsForwarder**: Indicates this is a forwarded type

For detailed information, see [Type References and Specifications](#5.2).

**Sources:** [src/DotNet/TypeRef.cs:15-289](), [src/DotNet/TypeSpec.cs:15-254](), [src/DotNet/ExportedType.cs:14-601]()

---

## Member Reference Components

### MemberRef - Field and Method References

`MemberRef` represents a reference to a field or method, possibly in an external assembly.

**Key properties:**
- **Class**: The declaring type (`IMemberRefParent`)
- **Name**: Member name
- **Signature**: `FieldSig` or `MethodSig`
- **IsFieldRef**: True if this references a field
- **IsMethodRef**: True if this references a method
- **Resolve()**: Returns `FieldDef` or `MethodDef`

### MethodSpec - Generic Method Instantiations

`MethodSpec` represents an instantiation of a generic method with specific type arguments.

**Properties:**
- **Method**: The generic method (`IMethodDefOrRef`)
- **Instantiation**: `GenericInstMethodSig` containing type arguments

**Example:**
```
MethodSpec for List<int>.ToArray<int>():
  - Method: MemberRef(List<T>.ToArray<TOutput>)
  - Instantiation: GenericInstMethodSig([System.Int32])
```

For detailed information, see [Member References](#5.3).

**Sources:** [src/DotNet/MemberRef.cs:14-389](), [src/DotNet/MethodSpec.cs:14-258]()

---

## Type System Data Flow

The following diagram illustrates how type information flows through dnlib during assembly reading and writing:

```mermaid
flowchart TB
    subgraph Read["Reading Assembly"]
        BlobHeap["#Blob Heap<br/>(type signatures)"]
        TypeRefTable["TypeRef Table<br/>(external refs)"]
        TypeSpecTable["TypeSpec Table<br/>(generic types)"]
        
        BlobHeap --> ParseSig["SignatureReader<br/>parses blob"]
        TypeRefTable --> CreateTypeRef["Create TypeRef<br/>instances"]
        TypeSpecTable --> CreateTypeSpec["Create TypeSpec<br/>instances"]
        
        ParseSig --> TypeSigTree["TypeSig tree<br/>(in-memory)"]
        CreateTypeSpec --> TypeSigTree
    end
    
    subgraph Memory["In-Memory Model"]
        TypeSigTree --> TypeDefMD["TypeDefMD/MethodDefMD<br/>(lazy-loaded)"]
        CreateTypeRef --> Resolution["Resolution<br/>(TypeRef → TypeDef)"]
        TypeDefMD --> ManipulateAPI["Client API<br/>Manipulation"]
    end
    
    subgraph Write["Writing Assembly"]
        ManipulateAPI --> MetadataWriter["Metadata Writer"]
        MetadataWriter --> SerializeSig["Serialize TypeSig<br/>to blob"]
        MetadataWriter --> WriteTypeRef["Write TypeRef rows"]
        MetadataWriter --> WriteTypeSpec["Write TypeSpec rows"]
        
        SerializeSig --> OutputBlob["Output #Blob"]
        WriteTypeRef --> OutputTables["Output Tables"]
        WriteTypeSpec --> OutputTables
    end
    
    Resolution -.provides.-> ManipulateAPI
```

**Key processes:**

1. **Reading**: Blob signatures are parsed into `TypeSig` trees; table rows become `TypeRef`/`TypeSpec` instances
2. **Memory**: Type information is manipulated through dnlib's API; references can be resolved to definitions
3. **Writing**: Type signatures are serialized back to blobs; table rows are written with correct tokens

**Sources:** [src/DotNet/TypeSig.cs:1-50](), [src/DotNet/TypeRef.cs:1-50](), [src/DotNet/TypeSpec.cs:149-210]()

---

## Working with Types - Common Patterns

### Checking Type Identity

```csharp
// Check if a TypeSig is a specific corlib type
if (typeSig.IsCorLibType && typeSig.ToCorLibTypeSig().ElementType == ElementType.String) {
    // This is System.String
}

// Remove modifiers and pinned to get the actual type
TypeSig actualType = typeSig.RemovePinnedAndModifiers();
```

### Navigating Type Structure

```csharp
// For non-leaf types, get the wrapped type
TypeSig innerType = ptrSig.Next;  // PtrSig wraps another type

// For generic instantiations
if (typeSig is GenericInstSig gis) {
    ClassOrValueTypeSig genericType = gis.GenericType;  // List<T>
    IList<TypeSig> args = gis.GenericArguments;  // [int]
}
```

### Type Resolution

```csharp
// Resolve a TypeRef to its TypeDef
TypeRef typeRef = ...;
TypeDef typeDef = typeRef.Resolve();

// Resolve a MemberRef to a FieldDef or MethodDef
MemberRef memberRef = ...;
IMemberForwarded member = memberRef.Resolve();
if (member is MethodDef methodDef) {
    // It's a method
}
```

**Sources:** [src/DotNet/TypeSig.cs:252-467](), [src/DotNet/TypeRef.cs:233-268](), [src/DotNet/MemberRef.cs:311-367]()

---

## Type System Metadata Tables

The type system spans multiple metadata tables:

| Metadata Table | RID Token | Purpose | dnlib Class |
|----------------|-----------|---------|-------------|
| TypeDef | 0x02 | Type definitions | `TypeDef` |
| TypeRef | 0x01 | Type references | `TypeRef` |
| TypeSpec | 0x1B | Generic types & signatures | `TypeSpec` |
| MemberRef | 0x0A | Field/method references | `MemberRef` |
| MethodSpec | 0x2B | Generic method instantiations | `MethodSpec` |
| ExportedType | 0x27 | Type forwarding | `ExportedType` |

**Coded tokens** that can reference types:
- **TypeDefOrRef**: Can be `TypeDef`, `TypeRef`, or `TypeSpec`
- **MemberRefParent**: Can be `TypeDef`, `TypeRef`, `ModuleRef`, `MethodDef`, or `TypeSpec`
- **ResolutionScope**: Can be `Module`, `ModuleRef`, `AssemblyRef`, or `TypeRef`

**Sources:** [src/DotNet/TypeSig.cs:54-62](), [src/DotNet/TypeRef.cs:31-49](), [src/DotNet/TypeSpec.cs:26-41]()

---

## Type Signature Element Types

Each `TypeSig` subclass corresponds to a specific `ElementType` from the ECMA-335 specification:

| ElementType | Value | TypeSig Class | Description |
|-------------|-------|---------------|-------------|
| `End` | 0x00 | - | Marks end of list |
| `Void` | 0x01 | `CorLibTypeSig` | System.Void |
| `Boolean` | 0x02 | `CorLibTypeSig` | System.Boolean |
| `Char` | 0x03 | `CorLibTypeSig` | System.Char |
| `I1` | 0x04 | `CorLibTypeSig` | System.SByte |
| `U1` | 0x05 | `CorLibTypeSig` | System.Byte |
| `I2` | 0x06 | `CorLibTypeSig` | System.Int16 |
| `U2` | 0x07 | `CorLibTypeSig` | System.UInt16 |
| `I4` | 0x08 | `CorLibTypeSig` | System.Int32 |
| `U4` | 0x09 | `CorLibTypeSig` | System.UInt32 |
| `I8` | 0x0A | `CorLibTypeSig` | System.Int64 |
| `U8` | 0x0B | `CorLibTypeSig` | System.UInt64 |
| `R4` | 0x0C | `CorLibTypeSig` | System.Single |
| `R8` | 0x0D | `CorLibTypeSig` | System.Double |
| `String` | 0x0E | `CorLibTypeSig` | System.String |
| `Ptr` | 0x0F | `PtrSig` | Unmanaged pointer |
| `ByRef` | 0x10 | `ByRefSig` | Managed reference |
| `ValueType` | 0x11 | `ValueTypeSig` | Value type |
| `Class` | 0x12 | `ClassSig` | Reference type |
| `Var` | 0x13 | `GenericVar` | Generic type param |
| `Array` | 0x14 | `ArraySig` | Multi-dim array |
| `GenericInst` | 0x15 | `GenericInstSig` | Generic instantiation |
| `SZArray` | 0x1D | `SZArraySig` | Single-dim array |
| `FnPtr` | 0x1B | `FnPtrSig` | Function pointer |
| `Object` | 0x1C | `CorLibTypeSig` | System.Object |
| `MVar` | 0x1E | `GenericMVar` | Generic method param |
| `CModReqd` | 0x1F | `CModReqdSig` | Required modifier |
| `CModOpt` | 0x20 | `CModOptSig` | Optional modifier |
| `Pinned` | 0x45 | `PinnedSig` | Pinned local |

**Sources:** [src/DotNet/TypeSig.cs:38-53](), [src/DotNet/TypeSig.cs:528-596]()

---

## Summary

The dnlib type system provides a comprehensive representation of .NET types with clear separation of concerns:

- **Type Signatures** (`TypeSig`) represent the compositional structure of types as they appear in signatures
- **Type References** (`TypeRef`, `TypeSpec`, `ExportedType`) represent cross-module type references with resolution capability
- **Member References** (`MemberRef`, `MethodSpec`) represent references to fields and methods
- The **`IType` interface** provides a unified way to work with all type representations

This architecture enables dnlib to faithfully represent the complex type system of .NET metadata while providing a usable API for inspection and manipulation.

For detailed information on specific components, see:
- [Type Signatures (TypeSig Hierarchy)](#5.1)
- [Type References and Specifications](#5.2)
- [Member References](#5.3)

---

