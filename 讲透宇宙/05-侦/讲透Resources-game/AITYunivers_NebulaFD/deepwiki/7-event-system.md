<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 7 Event System · fetched 2026-11-16 -->

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.resources/ObjectIcons/MMFApplication.png](.resources/ObjectIcons/MMFApplication.png)
- [.resources/ObjectIcons/Switch.png](.resources/ObjectIcons/Switch.png)
- [.resources/ObjectIcons/XboxOneExtension.png](.resources/ObjectIcons/XboxOneExtension.png)
- [Nebula.Core/Data/Chunks/AppChunks/BinaryFile.cs](Nebula.Core/Data/Chunks/AppChunks/BinaryFile.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/EventGroup.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/EventGroup.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs)

</details>



The Event System in NebulaFD is responsible for parsing, transforming, and serializing the logic of a Clickteam Fusion application. It manages the transition from binary instruction streams (found in CCN and MFA formats) into a structured object hierarchy that represents conditions, actions, and their associated parameters.

### Hierarchy and Container Structure

The system is organized into a nested hierarchy that mirrors the Clickteam Fusion Event Editor structure. The root container for a frame's logic is the `FrameEvents` chunk, which acts as a registry for all event-related data within that specific frame.

| Entity | Code Entity | Role |
| :--- | :--- | :--- |
| **Event List** | `FrameEvents` | High-level container for a frame. Manages `Qualifiers`, `EventGroups`, and the master `Events` list. |
| **Event Line** | `Event` | A single line in the event editor. Contains a list of `Conditions` and `Actions`. |
| **Logic Base** | `ACEventBase` | Shared base class for Conditions and Actions, handling common metadata like `ObjectType` and `Num`. |
| **Logic Unit** | `Condition` / `Action` | Specific logical instructions (e.g., "Start of Frame", "Set Counter"). |
| **Instruction Data** | `Parameter` | The arguments for a condition or action (e.g., specific objects, values, or strings). |

#### Event Architecture Overview
This diagram shows the relationship between the primary event containers and the logic units.

```mermaid
graph TD
    subgraph "Event Container Space"
        FE["FrameEvents (Chunk)"]
        E["Event"]
        EG["EventGroup"]
    end

    subgraph "Logic Entity Space"
        ACEB["ACEventBase"]
        COND["Condition"]
        ACT["Action"]
        PARAM["Parameter"]
    end

    FE -->|"List&lt;Event&gt;"| E
    FE -->|"EventGroup[]"| EG
    E -->|"List&lt;Condition&gt;"| COND
    E -->|"List&lt;Action&gt;"| ACT
    COND --|> ACEB
    ACT --|> ACEB
    ACEB -->|"Parameter[]"| PARAM
```
Sources: [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:8-28](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs:6-28](), [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:10-44]()

### FrameEvents Container

`FrameEvents` (ID `0x333D`) is the primary chunk responsible for reading the event block. It handles format-specific logic, such as reading the `QualifierJumptable` and managing `EventGroups` (folders) in MFA format.

*   **CCN Reading**: Uses identifiers like `ER>>`, `ERes`, and `ERev` to segment event data [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:67-127]().
*   **MFA Reading**: Uses identifiers like `Evts`, `Rems` (Comments), and `SPRG` (Groups) [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:140-174]().
*   **Qualifier Management**: Stores `Qualifier` objects which map groups of objects to a single event reference [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:18-18]().

### The Event Class

The `Event` class represents a single row in the Event Editor. It contains the core flags that determine how the event is processed by the Fusion runtime.

*   **Event Flags**: Manages properties such as `Once`, `Repeat`, `HasChildren`, and `Grouped` via a `BitDict` [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs:8-25]().
*   **Serialization**: Handles the complex task of calculating event sizes (which are written as negative shorts in Fusion) during `WriteMFA` [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs:156-178]().

### ACEventBase Logic

`ACEventBase` provides the foundation for both `Condition` and `Action`. It defines how logic units identify themselves and reference other parts of the application.

*   **Identification**: Uses `ObjectType` (the type of object the event belongs to) and `Num` (the opcode/ID of the specific condition or action) [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:36-37]().
*   **Object Resolution**: The `GetObject()` method resolves the `ObjectInfo` associated with the event, handling the differences between CCN direct indexing and MFA handle-based indexing [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:66-74]().
*   **Metadata Mapping**: Includes helper methods like `GetGlobalValueName()` and `GetMenuItemName()` to translate raw IDs into human-readable strings for tools and debuggers [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:76-171]().

#### Data Mapping: Logic to Application State
This diagram illustrates how `ACEventBase` entities resolve their targets within the broader `PackageData` structure.

```mermaid
graph LR
    subgraph "ACEventBase Entity"
        ACE["ACEventBase"]
        OI["ObjectInfo (ID)"]
        PARAM_I["Parameter (Int)"]
    end

    subgraph "Global Application State"
        PD["PackageData"]
        GVN["GlobalValueNames"]
        FI["FrameItems"]
        MB["MenuBar"]
    end

    ACE -->|"GetObject()"| FI
    ACE -->|"GetGlobalValueName()"| GVN
    ACE -->|"GetMenuItemName()"| MB
    FI -.-> PD
    GVN -.-> PD
    MB -.-> PD
```
Sources: [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:66-74](), [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:76-89](), [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:150-171]()

### Child Pages

For detailed technical documentation on the implementation of logic units and their data, see the following child pages:

*   **[Conditions and Actions](#7.1)**: Details the `Condition` and `Action` classes, the `Fix()` transformation pipeline for opcode remapping, and version-specific branching logic.
*   **[Event Parameters](#7.2)**: Covers the `Parameter` base class and its many specialized implementations (Object, Position, Create, Expression, etc.) used to store event arguments.

Sources: [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:1-10]()

---

