<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 8 Data Structures · fetched 2026-11-16 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)

</details>



This page documents the key data structures used throughout NebulaFD to represent game objects, animations, movements, and visual properties. These structures form the foundation of the decompiler's data model, particularly within the CCN format handler.

For information about chunk-based parsing and serialization, see [Chunk System](#4.1.2). For frame-level structures like layers and instances, see [Frame Components](#8.3). For image data structures, see [Image Data Model](#6.1).

## Object Properties

The `ObjectCommon` class (and its related `ObjectInfo` hierarchy) serves as the central container for object properties. It aggregates multiple sub-structures including animations, movements, alterable values, and type-specific data. This structure uses an offset-based deserialization strategy to conditionally load nested data structures based on format version and object type.

### Field Organization

The following table describes the primary fields in `ObjectCommon`:

| Field | Type | Purpose |
|-------|------|---------|
| `ObjectFlags` | `BitDict` | General object behavior (DisplayInFront, HasMovements, etc.) |
| `NewObjectFlags` | `BitDict` | Extended flags (VisibleAtStart, Obstacle types) |
| `PreferenceFlags` | `BitDict` | Editor preferences (OEPREFS_*) |
| `Qualifiers` | `short[8]` | Object qualifier assignments |
| `Identifier` | `string` | 4-character object identifier (e.g., "TE" for Text) |
| `BackColor` | `Color` | Background color for the object |
| `ObjectAnimations` | `ObjectAnimations` | Animation data collection |
| `ObjectMovements` | `ObjectMovements` | Movement data collection |
| `ObjectParagraphs` | `ObjectParagraphs` | Text paragraphs for String/Text objects |
| `ObjectCounter` | `ObjectCounter` | Counter-specific data (Min/Max, Display type) |
| `ObjectExtension` | `ObjectExtension` | Third-party plugin data |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:10-85]()

### Object Type Factory Pattern

The `ObjectCommon.ReadCCN` method implements a factory-like dispatch. It checks the `ObjectInfo.Header.Type` to determine if it should redirect parsing to specialized classes like `ObjectQuickBackdrop` or `ObjectBackdrop`. Furthermore, it uses the 4-character `Identifier` to route `DataOffset` parsing to specific components like `ObjectCounter` or `ObjectParagraphs`.

```mermaid
graph TD
    ReadCCN["ObjectCommon.ReadCCN()"]
    CheckType{"Type?"}
    
    ReadCCN --> CheckType
    CheckType -->|"Type 0"| QB["ObjectQuickBackdrop"]
    CheckType -->|"Type 1"| B["ObjectBackdrop"]
    CheckType -->|"Generic"| Generic["Continue Generic Parsing"]
    
    Generic --> GetOff["GetOffset Dispatch"]
    GetOff --> DataOff["DataOffset Routing"]
    
    DataOff -->|"ID: TE/QS"| Para["ObjectParagraphs"]
    DataOff -->|"ID: CN/SC/LI"| Count["ObjectCounter"]
    DataOff -->|"ID: SU"| SubApp["ObjectSubApplication"]
    
    style ReadCCN fill:#f9f9f9
    style CheckType fill:#f9f9f9
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:92-180]()

For details, see [Object Properties](#8.2).

## Animation System

The animation system uses a hierarchy where `ObjectAnimations` contains multiple `AnimationItem` instances, each containing a `DirectionBank`. A `DirectionBank` manages up to 32 directions, each holding a `DirectionItem` with timing and frame handles.

### Animation Hierarchy

```mermaid
graph TD
    ObjAnim["ObjectAnimations<br/>Collection of AnimationItems"]
    AnimItem["AnimationItem<br/>(e.g., Walking, Jumping)"]
    DirBank["DirectionBank<br/>(32 Directions)"]
    DirItem["DirectionItem<br/>(Speed, Repeat, Frames)"]
    ImgBank["ImageBank<br/>(Global Assets)"]
    
    ObjAnim --> AnimItem
    AnimItem --> DirBank
    DirBank --> DirItem
    DirItem -.->|"FrameHandles"| ImgBank
    
    style ObjAnim fill:#f9f9f9
    style DirBank fill:#f9f9f9
```

| Structure | Purpose |
|-----------|---------|
| `AnimationItem` | Represents a specific animation state (e.g., "Walking"). |
| `DirectionItem` | Contains `MinSpeed`, `MaxSpeed`, and `RepeatCount`. |
| `FrameHandles` | An array of `ushort` values pointing to images in the global bank. |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:73-75](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:26-28]()

For details, see [Animation System](#8.1).

## Movement System

Movements are defined within the `ObjectMovements` container. NebulaFD supports various movement types (Static, Bouncing Ball, Platform, etc.) via the `ObjectMovement` definition.

### Movement Resolution

In `ObjectCommon.ReadCCN`, the `MovementsOffset` is used to seek to the movement data. The system reads these definitions which include specific parameters for each movement type, such as speeds, accelerations, and path nodes for path-based movements.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:65-76](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:158-162]()

For details, see [Movement System](#8.4).

## Frame Components

Frame data structures represent the visual and structural layout of a game level. This includes dimensions, background settings, and the arrangement of object instances across layers.

### Frame Structure Bridge

```mermaid
graph LR
    Frame["Frame (CCN/MFA)"]
    Header["FrameHeader<br/>(Size, Color, Flags)"]
    Instances["FrameInstances<br/>(Object Placements)"]
    Layers["FrameLayers<br/>(Z-Order, Effects)"]
    
    Frame --> Header
    Frame --> Instances
    Frame --> Layers
    
    Instances --> Instance["FrameInstance<br/>(X, Y, ObjectHandle)"]
    Layers --> Layer["FrameLayer<br/>(Visible, FrameLayerEffect)"]
    
    style Frame fill:#f9f9f9
    style Header fill:#f9f9f9
```

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Placement | `FrameInstance` | Stores `PositionX`, `PositionY`, and the `ObjectInfo` handle. |
| Layering | `FrameLayer` | Manages visibility and `FrameLayerEffect` (ink effects/shaders). |
| Header | `FrameHeader` | Stores frame dimensions and `FramePalette`. |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs:23-45]()

For details, see [Frame Components](#8.3).

## Data Access Utilities

All structures utilize the `ByteReader` for binary deserialization, which provides specialized methods for Fusion-specific data types like colors and "Yuniversal" strings (auto-detecting Unicode vs ASCII).

| Method | Source | Purpose |
|--------|--------|---------|
| `ReadColor(type)` | [Nebula.Core/Memory/ByteReader.cs:227-238]() | Reads RGBA/BGRA color values. |
| `ReadAutoYuniversal()` | [Nebula.Core/Memory/ByteReader.cs:177-193]() | Reads strings based on `NebulaCore.Yunicode` state. |
| `ReadUShort()` | [Nebula.Core/Memory/ByteReader.cs:83]() | Standard 16-bit unsigned integer read. |

**Sources:** [Nebula.Core/Memory/ByteReader.cs:7-238]()

---

