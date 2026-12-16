<!-- source: DeepWiki mcp.deepwiki.com · repo UnderminersTeam/UndertaleModTool · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Models/UndertaleSequence.cs](UndertaleModLib/Models/UndertaleSequence.cs)
- [UndertaleModLib/Models/UndertaleTags.cs](UndertaleModLib/Models/UndertaleTags.cs)
- [UndertaleModLib/UndertaleBaseTypes.cs](UndertaleModLib/UndertaleBaseTypes.cs)
- [UndertaleModLib/UndertaleChunkTypes.cs](UndertaleModLib/UndertaleChunkTypes.cs)
- [UndertaleModLib/UndertaleChunks.cs](UndertaleModLib/UndertaleChunks.cs)
- [UndertaleModLib/UndertaleData.cs](UndertaleModLib/UndertaleData.cs)
- [UndertaleModLib/UndertaleIO.cs](UndertaleModLib/UndertaleIO.cs)
- [UndertaleModLib/UndertaleLists.cs](UndertaleModLib/UndertaleLists.cs)

</details>



This document provides a high-level overview of the fundamental systems that form the backbone of UndertaleModTool. It describes how GameMaker Studio data files are represented, parsed, and manipulated within the codebase. These core systems provide the foundation for all higher-level functionality, such as the GUI and CLI.

## Central Data Container

The `UndertaleData` class serves as the primary container for all GameMaker Studio data file content. It provides unified access to all game assets and maintains the hierarchical structure of the original file format.

```mermaid
graph TB
    subgraph "Root Container"
        UndertaleData["UndertaleData"]
        FORM["UndertaleChunkFORM"]
    end
    
    subgraph "Asset Collections (IList)"
        Sprites["Sprites"]
        Sounds["Sounds"]
        Code["Code"]
        Rooms["Rooms"]
        Objects["GameObjects"]
        Variables["Variables"]
        Functions["Functions"]
        Strings["Strings"]
    end
    
    subgraph "Metadata & Configuration"
        GeneralInfo["GeneralInfo"]
        Options["Options"]
        Language["Language"]
    end
    
    UndertaleData -- "contains" --> FORM
    UndertaleData -- "accesses via FORM" --> Sprites
    UndertaleData -- "accesses via FORM" --> Sounds
    UndertaleData -- "accesses via FORM" --> Code
    UndertaleData -- "accesses via FORM" --> Rooms
    UndertaleData -- "accesses via FORM" --> Objects
    UndertaleData -- "accesses via FORM" --> Variables
    UndertaleData -- "accesses via FORM" --> Functions
    UndertaleData -- "accesses via FORM" --> Strings
    UndertaleData -- "accesses via FORM" --> GeneralInfo
    UndertaleData -- "accesses via FORM" --> Options
    UndertaleData -- "accesses via FORM" --> Language
```

The `UndertaleData` class provides both string-based and type-based indexing via its `this[string resourceTypeName]` [UndertaleModLib/UndertaleData.cs:29-55]() and `this[Type resourceType]` [UndertaleModLib/UndertaleData.cs:63-93]() properties. This allows the system to dynamically access resource lists like `IList<UndertaleSprite>` or `IList<UndertaleGameObject>` by their class type or name.

**Sources:** [UndertaleModLib/UndertaleData.cs:22-179]()

## Chunk-based File Format System

GameMaker Studio data files use a hierarchical "IFF-like" chunk-based format. The `UndertaleChunkFORM` [UndertaleModLib/UndertaleChunks.cs:10-104]() is the root container that holds all other chunks. Each chunk represents a specific data type (e.g., `SPRT` for sprites, `CODE` for bytecode).

```mermaid
graph TD
    subgraph "IFF Structure"
        FORM["UndertaleChunkFORM (Root)"]
        GEN8["UndertaleChunkGEN8 (General Info)"]
        STRG["UndertaleChunkSTRG (Strings)"]
        CODE["UndertaleChunkCODE (Bytecode)"]
        SPRT["UndertaleChunkSPRT (Sprites)"]
        SEQN["UndertaleChunkSEQN (Sequences)"]
        TAGS["UndertaleChunkTAGS (Tags)"]
    end

    FORM --> GEN8
    FORM --> STRG
    FORM --> CODE
    FORM --> SPRT
    FORM --> SEQN
    FORM --> TAGS

    subgraph "Serialization Logic"
        Serialize["UndertaleChunk.Serialize()"]
        Unserialize["UndertaleChunk.Unserialize()"]
        Constructors["UndertaleChunkFORM.ChunkConstructors"]
    end

    Constructors -- "instantiates" --> FORM
```

Chunks are instantiated using a central registry of constructors in `ChunkConstructors` [UndertaleModLib/UndertaleChunks.cs:27-64](). The system handles complex padding requirements between chunks, which vary based on GameMaker versions [UndertaleModLib/UndertaleChunkTypes.cs:38-47]().

For details, see [Data Models and File Format Processing](#2.1).

**Sources:** [UndertaleModLib/UndertaleChunks.cs:10-131](), [UndertaleModLib/UndertaleChunkTypes.cs:10-131]()

## Binary I/O and Serialization System

The I/O system uses `UndertaleReader` and `UndertaleWriter` to handle binary data. A key architectural feature is the `UndertaleResourceById<T, ChunkT>` [UndertaleModLib/UndertaleIO.cs:26-172]() system, which manages cross-asset references using IDs (pointers) that are patched during the `PostUnserialize` [UndertaleModLib/UndertaleIO.cs:111-142]() phase.

```mermaid
graph LR
    subgraph "I/O Entities"
        Reader["UndertaleReader"]
        Writer["UndertaleWriter"]
        Ref["UndertaleResourceRef"]
        ById["UndertaleResourceById"]
    end

    subgraph "Lifecycle"
        Unserialize["Unserialize()"]
        PostUnserialize["PostUnserialize()"]
        Serialize["Serialize()"]
    end

    Reader -- "triggers" --> Unserialize
    Unserialize -- "requests update" --> Ref
    Ref -- "resolves pointer" --> PostUnserialize
    ById -- "implements" --> Ref
```

The system supports specialized list types like `UndertaleSimpleList<T>` [UndertaleModLib/UndertaleLists.cs:81-148]() and `UndertaleObservableList<T>` [UndertaleModLib/UndertaleLists.cs:14-76]() to facilitate UI binding while maintaining serialization efficiency.

**Sources:** [UndertaleModLib/UndertaleIO.cs:19-172](), [UndertaleModLib/UndertaleLists.cs:1-148]()

## GML Processing Pipeline

The code processing system handles GameMaker Language (GML) bytecode, assembly, and high-level decompiled source. It centers around `UndertaleCode` models and `UndertaleInstruction` objects.

*   **Decompilation:** Converts bytecode in `UndertaleChunkCODE` into high-level GML.
*   **Compilation:** Converts GML or assembly back into `UndertaleInstruction` chains.
*   **Reference Chains:** Variables and functions are linked via reference chains that the `UndertaleWriter` uses to build the `VARI` and `FUNC` chunks.

For details, see [GML Decompilation and Compilation System](#2.2).

**Sources:** [UndertaleModLib/UndertaleChunks.cs:51-53](), [UndertaleModLib/UndertaleData.cs:146-148]()

## Asset Management Systems

Specialized systems manage complex assets like textures and sequences. For example, `UndertaleSequence` [UndertaleModLib/Models/UndertaleSequence.cs:11-135]() manages tracks, keyframes, and broadcast messages. The system also handles modern GameMaker features like `UndertaleTags` [UndertaleModLib/Models/UndertaleTags.cs:11-82](), which allows associating strings with any `UndertaleNamedResource`.

For details, see [Asset Management Systems](#2.3).

**Sources:** [UndertaleModLib/Models/UndertaleSequence.cs:11-168](), [UndertaleModLib/Models/UndertaleTags.cs:11-73]()

## Project System

The project system, centered around `ProjectContext`, allows users to work with game assets in a serialized, file-system-friendly format rather than a single binary blob. Assets that implement `IProjectAsset` [UndertaleModLib/Models/UndertaleSequence.cs:216-221]() can generate `ISerializableProjectAsset` instances for export and import.

For details, see [Project System](#2.4).

**Sources:** [UndertaleModLib/Models/UndertaleSequence.cs:208-230]()

---

