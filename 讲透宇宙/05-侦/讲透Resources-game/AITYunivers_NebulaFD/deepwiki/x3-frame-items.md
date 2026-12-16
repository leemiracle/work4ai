<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · extra page Frame Items · fetched 2026-11-16 -->

# Frame Items

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs](Nebula.Core/Data/Chunks/FrameChunks/Frame.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs)

</details>



This page documents the `Frame` and `MFAObjectInfo` structures used in the CTF25 MFA format. In the MFA format, frames are bank-based items that contain frame dimensions, appearance settings, layer organization, and a specific hierarchy of object definitions known as Frame Items.

For information about the overall MFA package structure, see 4.2.1 Package Structure and Banks. For CCN's frame representation using chunks, see 4.1.3 Frame Chunks.

## Frame Class Overview

The `Frame` class ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20]()) serves as the primary container for frame data. While it supports CCN chunk-based reading, its `ReadMFA` and `WriteMFA` methods handle the sequential bank-based serialization required for MFA files.

### Frame Structure and Relationships

```mermaid
graph TB
    subgraph "Frame Entity [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs]"
        Frame["class Frame"]
    end

    subgraph "MFA Metadata [Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFrameInfo.cs]"
        MFAFrameInfo["MFAFrameInfo"]
        MFAFolders["MFAFolders"]
    end

    subgraph "Object Hierarchy [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/]"
        MFAObjectInfo["MFAObjectInfo"]
        MFAObjectLoader["MFAObjectLoader (Base)"]
        MFAActive["MFAActive"]
        MFAExtension["MFAExtensionObject"]
    end

    Frame -->|"contains"| MFAFrameInfo
    MFAFrameInfo -->|"contains"| MFAObjectInfo
    MFAFrameInfo -->|"contains"| MFAFolders
    MFAObjectInfo -->|"polymorphic"| MFAObjectLoader
    MFAObjectLoader <|-- MFAActive
    MFAObjectLoader <|-- MFAExtension
```
**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20-41](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:13-32]()

## MFA Object Information

The `MFAObjectInfo` class ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:13]()) represents the definition of an object within a frame. This is distinct from a `FrameInstance`, which represents a specific placement of an object.

### MFAObjectLoader Hierarchy
The MFA format uses a polymorphic loader pattern to handle different object types. The `ObjectType` field determines which `MFAObjectLoader` subclass is instantiated during `ReadMFA` ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:75-108]()).

| ObjectType ID | Class Name | Description |
| :--- | :--- | :--- |
| 0 | `MFAQuickBackdrop` | Simple geometric backdrop shapes |
| 1 | `MFABackdrop` | Static image backdrops |
| 2 | `MFAActive` | Dynamic animated objects |
| 3 | `MFAString` | Text display objects |
| 4 | `MFAQNA` | Question and Answer objects |
| 7 | `MFACounter` | Numeric display objects |
| 9 | `MFASubApplication` | Embedded sub-app frames |
| Default | `MFAExtensionObject` | Third-party MFX plugins |

**Sources:** [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:75-108](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:5]()

### Object Chunks
Inside `MFAObjectInfo`, additional data is stored in a mini-chunk list terminated by a `Last` chunk ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:63-73]()). These include:
*   **MFAAltFlags**: Stores alterable flags (boolean values) for the object ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:5]()).
*   **MFAObjectEffects**: Stores ink effects and shader parameters ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:37]()).
*   **MFACounterFlags**: Specific to counter objects ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:35]()).

## Data Flow: CCN to MFA Mapping

During the `WriteMFA` process in the `Frame` class, existing CCN `ObjectInfo` data is mapped into the MFA-specific `MFAObjectInfo` format.

### Mapping Logic
1.  **Object Identification**: The system iterates through `FrameInstances` and retrieves the corresponding `ObjectInfo` from the global `FrameItems` registry ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:172-176]()).
2.  **Flag Synchronization**: CCN flags are synchronized to MFA `ObjectFlags` using `SyncFlags()` ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:143-158]()).
3.  **Property Translation**: Common properties like `InkEffect`, `Transparent`, and `AntiAliasing` are copied directly ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:181-186]()).
4.  **Loader Initialization**: The correct `MFAObjectLoader` is created based on the CCN object type ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:202-230]()).

### Mapping Diagram

```mermaid
graph LR
    subgraph "CCN Space [ObjectInfo]"
        OI_Common["ObjectCommon<br/>(Properties/Values)"]
        OI_Header["OI Header<br/>(Type/Handle)"]
    end

    subgraph "Translation Logic [Frame.WriteMFA]"
        Map["Map CCN to MFA"]
    end

    subgraph "MFA Space [MFAObjectInfo]"
        MFA_OI["MFAObjectInfo"]
        MFA_Loader["MFAObjectLoader<br/>(Sub-type specific)"]
        MFA_Alt["MFAAltFlags"]
    end

    OI_Header --> Map
    OI_Common --> Map
    Map --> MFA_OI
    Map --> MFA_Loader
    Map --> MFA_Alt
```
**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:172-240](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:51-61]()

## Specialized Object Handling

### MFAExtensionObject
The `MFAExtensionObject` handles third-party plugins. It includes metadata such as `FileName`, `Magic` ID, and the raw `Data` buffer required by the plugin ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:7-15]()). 
*   **Version Handling**: The `WriteMFA` method adjusts the data offset based on the Fusion version (1.5 vs 2.5) ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:65-76]()).
*   **Hardcoded Fixes**: Specific logic exists for extensions like `INI++15.mfx` to ensure compatibility during decompilation ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:80-157]()).

### MFAAltFlags and MFAAltFlag
Alterable flags in MFA are stored as an array of `MFAAltFlag` objects within the `MFAAltFlags` chunk ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:7]()).
*   Each flag contains a `Name` (string) and a `Value` (boolean) ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs:7-8]()).
*   During `WriteMFA`, the `MFAAltFlags` chunk calculates its own size and writes its ID (`0x39`) before the payload ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:37-45]()).

**Sources:** [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:22-44](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:20-28](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs:20-25]()

---

