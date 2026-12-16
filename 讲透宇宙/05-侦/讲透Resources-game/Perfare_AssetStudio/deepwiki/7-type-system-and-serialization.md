<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/AssetStudio · page 7 Type System and Serialization · fetched 2026-11-16 -->

# Type System and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AssetStudio/Classes/MonoBehaviour.cs](AssetStudio/Classes/MonoBehaviour.cs)
- [AssetStudio/Classes/MonoScript.cs](AssetStudio/Classes/MonoScript.cs)
- [AssetStudio/Classes/Object.cs](AssetStudio/Classes/Object.cs)
- [AssetStudio/TypeTreeHelper.cs](AssetStudio/TypeTreeHelper.cs)
- [AssetStudio/TypeTreeNode.cs](AssetStudio/TypeTreeNode.cs)
- [AssetStudioUtility/MonoBehaviourConverter.cs](AssetStudioUtility/MonoBehaviourConverter.cs)
- [AssetStudioUtility/TypeDefinitionConverter.cs](AssetStudioUtility/TypeDefinitionConverter.cs)

</details>



This document explains how AssetStudio handles Unity's type system and serialization processes. It covers the core components for deserializing Unity assets, reading type data from serialized files, and reconstructing object structures. For information about MonoBehaviour-specific handling, see [MonoBehaviour and Script Assets](#7.2).

## Core Components Overview

The type system in AssetStudio provides a framework for reading and interpreting serialized Unity asset data through several key components:

```mermaid
classDiagram
    class "TypeTree" {
        +List~TypeTreeNode~ m_Nodes
    }
    
    class "TypeTreeNode" {
        +string m_Type
        +string m_Name
        +int m_ByteSize
        +int m_Index
        +int m_TypeFlags
        +int m_Version
        +int m_MetaFlag
        +int m_Level
        +uint m_TypeStrOffset
        +uint m_NameStrOffset
        +ulong m_RefTypeHash
    }
    
    class "TypeTreeHelper" {
        +string ReadTypeString(TypeTree, ObjectReader)
        +OrderedDictionary ReadType(TypeTree, ObjectReader)
        -object ReadValue(List~TypeTreeNode~, BinaryReader, ref int)
        -List~TypeTreeNode~ GetNodes(List~TypeTreeNode~, int)
    }
    
    class "Object" {
        +SerializedFile assetsFile
        +ObjectReader reader
        +SerializedType serializedType
        +string Dump()
        +OrderedDictionary ToType()
    }
    
    class "TypeDefinitionConverter" {
        +List~TypeTreeNode~ ConvertToTypeTreeNodes()
        -List~TypeTreeNode~ TypeRefToTypeTreeNodes(TypeReference, string, int, bool)
    }

    Object --> TypeTreeHelper : uses
    TypeTreeHelper --> TypeTree : processes
    TypeTree *-- TypeTreeNode : contains
    TypeDefinitionConverter --> TypeTreeNode : creates
```

Sources: [AssetStudio/TypeTreeNode.cs:8-31](), [AssetStudio/TypeTreeHelper.cs:9-326](), [AssetStudio/Classes/Object.cs:5-78](), [AssetStudioUtility/TypeDefinitionConverter.cs:10-291]()

## Serialization Format and Type Structure

Unity's serialized assets follow a hierarchical structure. Each field in a serialized object is represented by a node in a tree, with each node containing type information, name, and metadata.

```mermaid
graph TD
    subgraph "Serialized Binary Data"
        BinaryData["Binary File Data"]
    end
    
    subgraph "Deserialization Process"
        ObjectReader["ObjectReader"]
        SerializedType["SerializedType"]
        TypeTree["TypeTree"]
        TypeTreeNodes["TypeTreeNodes"]
    end
    
    subgraph "Deserialized Objects"
        UnityObject["Unity Object"]
        Fields["Object Fields"]
        Values["Field Values"]
    end
    
    BinaryData --> ObjectReader
    ObjectReader --> SerializedType
    SerializedType --> TypeTree
    TypeTree --> TypeTreeNodes
    TypeTreeNodes --> Fields
    ObjectReader --> Values
    Fields --> UnityObject
    Values --> UnityObject
```

Sources: [AssetStudio/Classes/Object.cs:5-78](), [AssetStudio/TypeTreeHelper.cs:9-326]()

## Type Reading Process

The `TypeTreeHelper` class is responsible for reading serialized data according to the type structure defined in the `TypeTree`. It provides two main methods:

1. `ReadTypeString` - Returns a human-readable string representation of the data
2. `ReadType` - Returns the data as an `OrderedDictionary` of field name/value pairs

These methods traverse the nodes in the `TypeTree` and read values from the binary stream accordingly.

```mermaid
sequenceDiagram
    participant Object as "Object"
    participant TypeTreeHelper as "TypeTreeHelper"
    participant TypeTree as "TypeTree"
    participant Reader as "ObjectReader"
    
    Object->>TypeTreeHelper: Dump(TypeTree)
    TypeTreeHelper->>TypeTree: Get m_Nodes
    TypeTreeHelper->>Reader: Reset()
    
    loop For each node
        TypeTreeHelper->>TypeTree: Get node type info
        TypeTreeHelper->>Reader: Read value based on type
    end
    
    TypeTreeHelper-->>Object: Return formatted string
    
    Object->>TypeTreeHelper: ToType(TypeTree)
    TypeTreeHelper->>TypeTree: Get m_Nodes
    TypeTreeHelper->>Reader: Reset()
    
    loop For each node
        TypeTreeHelper->>TypeTree: Get node type info
        TypeTreeHelper->>Reader: Read value based on type
    end
    
    TypeTreeHelper-->>Object: Return OrderedDictionary
```

Sources: [AssetStudio/TypeTreeHelper.cs:11-183](), [AssetStudio/Classes/Object.cs:36-70]()

## Reading Different Types

The `TypeTreeHelper` handles different types differently based on their classification:

| Type Category | Examples | Handling Method |
|---------------|----------|----------------|
| Primitive Types | bool, int, float | Read directly from binary stream |
| Strings | string | Read aligned string with size prefix |
| Arrays | List<T>, T[] | Read size then iterate through elements |
| Maps | Dictionary<K,V> | Read key-value pairs |
| Classes | Custom classes | Read fields recursively |
| Unity-specific Types | Vector3, Quaternion | Special handling based on type |

Sources: [AssetStudio/TypeTreeHelper.cs:185-306]()

## Type Node Structure

Each `TypeTreeNode` represents a field in the type hierarchy and contains essential information:

```mermaid
classDiagram
    class "TypeTreeNode" {
        +string m_Type
        +string m_Name
        +int m_Level
        +int m_MetaFlag
    }
    
    note for TypeTreeNode "m_Type: Field type (e.g., 'int', 'string')\nm_Name: Field name\nm_Level: Nesting level in hierarchy\nm_MetaFlag: Special flags (e.g., alignment)"
```

The `m_Level` property represents the nesting level of the field in the hierarchy, which is used to determine parent-child relationships between nodes.

Sources: [AssetStudio/TypeTreeNode.cs:8-31]()

## Type Definition Conversion

For MonoBehaviour and scriptable objects, AssetStudio needs to convert .NET type definitions to `TypeTree` structures. This is handled by the `TypeDefinitionConverter` class.

```mermaid
flowchart TD
    subgraph "TypeDefinitionConversion"
        TypeDef["TypeDefinition\n(from Assembly)"]
        BaseTypes["Base Types Stack"]
        FieldsList["Fields List"]
        Nodes["TypeTreeNodes"]
        
        TypeDef --> BaseTypes
        BaseTypes --> |"Filter\nSerializable Fields"| FieldsList
        FieldsList --> |"Convert\nField Types"| Nodes
    end
    
    subgraph "FieldTypeProcessing"
        FieldType["Field Type"]
        
        FieldType --> |"IsPrimitive"| Primitive["Map to Unity Primitive"]
        FieldType --> |"IsString"| String["Add String Node"]
        FieldType --> |"IsEnum"| Enum["Add SInt32 Node"]
        FieldType --> |"IsList/IsArray"| Array["Add Array Nodes + Element Type"]
        FieldType --> |"IsUnityEngineObject"| PPtr["Add PPtr Nodes"]
        FieldType --> |"IsSerializableUnityClass"| UnityClass["Add Special Unity Type"]
        FieldType --> |"Other Class/Struct"| Class["Add Class + Recurse"]
    end
    
    FieldsList --> FieldType
```

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:10-290]()

## Type Alignment and Serialization Rules

Unity's serialization requires certain types to be aligned in memory. The `TypeTreeNode` contains an `m_MetaFlag` that indicates whether a type requires alignment:

```mermaid
flowchart LR
    Type["Type Reference"] --> IsStruct{"Is Struct?"}
    Type --> RequiresAlignment{"Requires\nAlignment?"}
    
    IsStruct --> |"Yes"| SetAlign["Set Align Flag"]
    RequiresAlignment --> |"Yes"| SetAlign
    
    subgraph "Types Requiring Alignment"
        Boolean["Boolean"]
        Char["Char"]
        Int16["Int16"]
        UInt16["UInt16"] 
        SByte["SByte"]
        Byte["Byte"]
        Collections["Some Collections"]
    end
```

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:142-155](), [AssetStudioUtility/TypeDefinitionConverter.cs:166-172]()

## Unity-Specific Types

AssetStudio includes special handling for Unity's built-in types:

| Unity Type | Handling Method |
|------------|----------------|
| UnityEngine.Object references | Converted to PPtr nodes |
| AnimationCurve | Custom node structure |
| Gradient | Custom node structure |
| Color32 | Custom node structure |
| Matrix4x4 | Custom node structure |

Sources: [AssetStudioUtility/TypeDefinitionConverter.cs:251-279]()

## Using Type Information

Unity Objects in AssetStudio provide methods to utilize type information:

1. `Dump()` - Convert serialized data to a human-readable string format
2. `ToType()` - Convert serialized data to an OrderedDictionary
3. `GetRawData()` - Return the raw binary data

These methods are used throughout AssetStudio to display and export asset data.

Sources: [AssetStudio/Classes/Object.cs:36-76]()

## Reading Serialized Data Example

When an object is loaded, its serialized data is read using the following process:

```mermaid
sequenceDiagram
    participant Application
    participant Object as "Object"
    participant TypeTreeHelper as "TypeTreeHelper"
    participant Reader as "ObjectReader"
    
    Application->>Object: Dump()
    Note over Object: Check if serializedType.m_Type exists
    
    Object->>TypeTreeHelper: ReadTypeString(serializedType.m_Type, reader)
    TypeTreeHelper->>Reader: Reset()
    
    loop For each node in m_Type.m_Nodes
        TypeTreeHelper->>Reader: Read specific type
        Note over TypeTreeHelper: Format value based on type
    end
    
    TypeTreeHelper-->>Object: Return formatted string
    Object-->>Application: Return formatted data
```

Sources: [AssetStudio/TypeTreeHelper.cs:11-26](), [AssetStudio/Classes/Object.cs:36-43]()

## Summary

AssetStudio's type system and serialization handling provides a flexible framework for deserializing Unity's binary asset formats. The system uses type trees to represent the hierarchical structure of serialized objects and provides utilities for reading, interpreting, and converting this data into usable formats.

The core components (`TypeTree`, `TypeTreeNode`, `TypeTreeHelper`, and `TypeDefinitionConverter`) work together to handle the complex task of interpreting serialized binary data according to Unity's serialization rules and type system.

---

