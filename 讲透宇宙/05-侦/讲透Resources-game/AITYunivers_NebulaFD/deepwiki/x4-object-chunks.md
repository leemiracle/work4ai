<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · extra page Object Chunks · fetched 2026-11-16 -->

# Object Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs](Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs](Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectBackdrop.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectBackdrop.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectQuickBackdrop.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectQuickBackdrop.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)

</details>



## Purpose and Scope

This page documents the object-related chunk structures in the CTF25 CCN format. Objects represent game entities such as counters, text, backdrops, and active objects placed in frames. The system uses a factory pattern and offset-based parsing to handle different object types with specialized property structures.

For information about the general chunk infrastructure, see [Chunk System](4.1.2). For frame-related chunks that reference object instances, see [Frame Chunks](4.1.3).

---

## Object Management and Registry

Object definitions are managed through a registry pattern where all objects in a frame are collected into a `FrameItems` container.

### FrameItems Registry
The `FrameItems` class acts as a central repository for all `ObjectInfo` definitions within a specific context. It maps object handles (unique IDs) to their respective `ObjectInfo` data structures.

| Class | Role | Key Member |
|-------|------|------------|
| `FrameItems` | Registry container for frame objects | `Dictionary<int, ObjectInfo> Items` |
| `ObjectHeaders` | Bulk loader for `ObjectInfo` headers | `ReadCCN` populates `NebulaCore.PackageData.FrameItems` |
| `ObjectNames` | Bulk loader for object names | Matches names to `FrameItems` via handle index |
| `ObjectShaders` | Bulk loader for object shaders | Matches shaders to `FrameItems` via handle index |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs:7-10](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs:20-47](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs:18-21]()

### Object Initialization Flow

```mermaid
graph TD
    subgraph "Registry Population"
        OH["ObjectHeaders (0x2253)"] -->|"Create ObjectInfo"| FI["FrameItems Registry"]
        ON["ObjectNames (0x2254)"] -->|"Assign Names"| FI
        OS["ObjectShaders (0x2255)"] -->|"Assign Shaders"| FI
    end

    subgraph "Object Structure"
        FI -->|"Contains"| OI["ObjectInfo"]
        OI -->|"Header"| OIH["ObjectInfoHeader"]
        OI -->|"Properties"| OC["ObjectCommon"]
        OI -->|"Shader"| OIS["ObjectInfoShader"]
    end
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs:16-48](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs:14-22](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs:14-30]()

---

## ObjectInfo Structure

The `ObjectInfo` class is the primary container for a single object definition. It is composed of several specialized chunks.

### ObjectInfoHeader
Stores basic identification and visual effect data.
- **Handle**: The unique identifier for the object.
- **Type**: The numeric type of the object (e.g., 0 for Quick Backdrop, 1 for Backdrop).
- **Ink Effects**: Handles transparency, anti-aliasing, and RGB coefficients.
- **BlendCoeff**: Controls object transparency (calculated as `255 - reader.ReadByte()`).

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:22-27](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:37-57]()

### ObjectInfoShader
Manages per-object shader assignments and parameters. It references the global `ShaderBank` to retrieve shader definitions.
- **ShaderHandle**: Index into the `ShaderBank`.
- **ShaderParameters**: An array of integer parameters used by the shader.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:9-10](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:20-30]()

---

## ObjectCommon and Properties Factory

`ObjectCommon` handles the bulk of object properties including movements, animations, and alterable values. It uses an internal offset-based system to navigate different data sections.

### Property Dispatching
The `ReadCCN` method in `ObjectCommon` acts as a dispatcher. If the object type is 0 or 1, it delegates to `ObjectQuickBackdrop` or `ObjectBackdrop`. Otherwise, it parses the standard `ObjectCommon` structure.

```mermaid
flowchart TD
    Start["ObjectCommon.ReadCCN"] --> TypeCheck{"Object Type?"}
    TypeCheck -->|"0"| QB["ObjectQuickBackdrop.ReadCCN"]
    TypeCheck -->|"1"| BD["ObjectBackdrop.ReadCCN"]
    TypeCheck -->|"Other"| Common["Parse ObjectCommon Offsets"]
    
    Common --> Offsets["Read 11 Offsets via GetOffset()"]
    Offsets --> Anim["Read ObjectAnimations"]
    Offsets --> Alts["Read Alterable Values/Strings/Names"]
    Offsets --> Mov["Read ObjectMovements"]
    Offsets --> Data["Read Type-Specific Data (Identifier-based)"]
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:94-104](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:110-140]()

### Identifier-Based Data Dispatch
The `DataOffset` points to type-specific structures. `ObjectCommon` uses the first two characters of the `Identifier` string to determine the data type:

| Identifier Prefix | Data Class | Description |
|-------------------|------------|-------------|
| "TE", "QS" | `ObjectParagraphs` | Text and Question/Answer objects |
| "CN", "SC", "LI" | `ObjectCounter` | Counters, Scores, and Lives |
| "FT" | `ObjectFormattedText` | Rich text objects |
| "SA" | `ObjectSubApplication` | Embedded sub-apps |
| *(None)* | `ObjectExtension` | Third-party extension data |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:167-185]()

---

## Type-Specific Data Structures

### ObjectCounter
Handles numeric and visual counters.
- **DisplayType**: Determines rendering (0: Hidden, 1: Numbers, 2: Vert Bar, 3: Horiz Bar, 4: Animation, 5: Text).
- **Padding**: Configures leading zeros and decimal padding for floats.
- **Frames**: Array of image handles for "Numbers" or "Animation" types.
- **Shape**: `ObjectShape` definition for bar-based counters.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs:11-33](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs:73-90]()

### ObjectParagraph and FormattedText
- **ObjectParagraph**: A single unit of text containing a `FontHandle`, `Color`, and the string `Value`. It uses `ReadYuniversal` to handle Unicode/ASCII transparency.
- **ObjectFormattedText**: Used for complex text objects, often containing multiple paragraphs.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:14-16](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:26-41]()

### ObjectSubApplication
Contains properties for embedded Fusion applications.
- **Width/Height**: Dimensions of the sub-app window.
- **System Flags**: `BitDict` for "MDI", "Popup", "Hidden", etc.
- **FrameIndex**: The specific frame to load from the target.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs:1-20]() (Inferred from standard structure)

---

## Flags and BitDicts

Objects utilize multiple `BitDict` structures to manage boolean properties efficiently.

| BitDict Name | Purpose | Key Flags |
|--------------|---------|-----------|
| `ObjectFlags` | General runtime behavior | `Background`, `HasMovements`, `HasAnimations`, `HasAlterables` |
| `NewObjectFlags` | Extended properties | `VisibleAtStart`, `ObstacleType` (Solid/Platform/Ladder) |
| `PreferenceFlags` | Engine-level optimizations | `OEPREFS_BACKSAVE`, `OEPREFS_GLOBAL`, `OEPREFS_INKEFFECTS` |
| `InkEffectFlags` | Rendering modifiers | `NotTransparent`, `AntiAliasing` |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:10-56](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:8-20]()

---

