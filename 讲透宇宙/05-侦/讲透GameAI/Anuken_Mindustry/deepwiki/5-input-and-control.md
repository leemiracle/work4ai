<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 5 Input and Control · fetched 2026-11-12 -->

# Input and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/assets/bundles/bundle.properties
- core/assets/icons/icons.properties
- core/assets/logicids.dat
- core/src/mindustry/ai/UnitCommand.java
- core/src/mindustry/ai/UnitStance.java
- core/src/mindustry/ai/types/BuilderAI.java
- core/src/mindustry/ai/types/CommandAI.java
- core/src/mindustry/ai/types/FlyingAI.java
- core/src/mindustry/ai/types/GroundAI.java
- core/src/mindustry/ai/types/RepairAI.java
- core/src/mindustry/ai/types/SuicideAI.java
- core/src/mindustry/content/Blocks.java
- core/src/mindustry/content/Fx.java
- core/src/mindustry/content/UnitTypes.java
- core/src/mindustry/entities/Damage.java
- core/src/mindustry/entities/bullet/BulletType.java
- core/src/mindustry/entities/comp/BuildingComp.java
- core/src/mindustry/entities/comp/BulletComp.java
- core/src/mindustry/entities/comp/UnitComp.java
- core/src/mindustry/entities/units/AIController.java
- core/src/mindustry/entities/units/WeaponMount.java
- core/src/mindustry/graphics/Pal.java
- core/src/mindustry/input/Binding.java
- core/src/mindustry/input/DesktopInput.java
- core/src/mindustry/input/InputHandler.java
- core/src/mindustry/input/MobileInput.java
- core/src/mindustry/logic/LAccess.java
- core/src/mindustry/type/UnitType.java
- core/src/mindustry/type/Weapon.java
- core/src/mindustry/world/Block.java
- core/src/mindustry/world/blocks/defense/turrets/Turret.java
- gradle.properties

</details>



## Purpose and Scope

This page documents the input handling system that translates player actions into game commands across desktop and mobile platforms. It covers the abstraction layer that unifies different input methods, building placement mechanics, unit command systems, and how raw input events become concrete game actions.

For information about specific building mechanics and block configuration, see [Building and Schematic System](#5.2). For details on the UI fragments that display input state, see [User Interface](#11).

---

## Input System Architecture

The input system uses a platform abstraction pattern where `InputHandler` provides the common interface and data structures, while `DesktopInput` and `MobileInput` implement platform-specific behavior.

**High-Level Input Flow**

```mermaid
graph TB
    subgraph "Platform Input Sources"
        KeyMouse["Keyboard & Mouse<br/>(Desktop)"]
        Touch["Touch & Gestures<br/>(Mobile)"]
    end
    
    subgraph "Input Handler Layer"
        InputHandler["InputHandler<br/>(Abstract Base)"]
        DesktopInput["DesktopInput<br/>extends InputHandler"]
        MobileInput["MobileInput<br/>extends InputHandler"]
    end
    
    subgraph "Input State Management"
        BuildPlans["BuildPlan Queues<br/>linePlans, selectPlans"]
        Selection["Unit Selection<br/>selectedUnits[]"]
        CommandMode["Command Mode State<br/>commandMode, commandRect"]
        BlockState["Block Placement<br/>block, rotation"]
    end
    
    subgraph "UI Fragments"
        BlockInv["BlockInventoryFragment<br/>Item I/O"]
        BlockConfig["BlockConfigFragment<br/>Building Config"]
        PlanConfig["PlanConfigFragment<br/>Plan Editing"]
    end
    
    subgraph "Game Actions"
        BuildActions["Building Placement<br/>Call.beginPlace()"]
        UnitCommands["Unit Commands<br/>Call.commandUnits()"]
        BlockConfig2["Block Configuration<br/>Call.tileConfig()"]
    end
    
    KeyMouse --> DesktopInput
    Touch --> MobileInput
    DesktopInput --> InputHandler
    MobileInput --> InputHandler
    
    InputHandler --> BuildPlans
    InputHandler --> Selection
    InputHandler --> CommandMode
    InputHandler --> BlockState
    
    InputHandler --> BlockInv
    InputHandler --> BlockConfig
    InputHandler --> PlanConfig
    
    BuildPlans --> BuildActions
    Selection --> UnitCommands
    BlockState --> BlockConfig2
```

Sources: [core/src/mindustry/input/InputHandler.java:51-156](), [core/src/mindustry/input/DesktopInput.java:30-77](), [core/src/mindustry/input/MobileInput.java:32-86]()

---

## InputHandler Base Class

`InputHandler` serves as the abstract foundation for all input processing. It maintains shared state and provides common functionality for both desktop and mobile platforms.

### Core Responsibilities

| Responsibility | Data Structure | Purpose |
|----------------|----------------|---------|
| Build Planning | `linePlans`, `selectPlans`, `lastPlans` | Queue and manage building placement plans [core/src/mindustry/input/InputHandler.java:103-105]() |
| Unit Control | `selectedUnits`, `controlGroups[]` | Track selected units and control group assignments [core/src/mindustry/input/InputHandler.java:110-117]() |
| Command Mode | `commandMode`, `commandRect`, `commandBuildings` | RTS-style unit commanding state [core/src/mindustry/input/InputHandler.java:112-115]() |
| Block State | `block`, `rotation`, `isBuilding` | Current block placement configuration [core/src/mindustry/input/InputHandler.java:88-94]() |
| UI Integration | `inv`, `config`, `planConfig` | Fragment instances for input-related UI [core/src/mindustry/input/InputHandler.java:123-125]() |

**InputHandler Class Structure**

```mermaid
classDiagram
    class InputHandler {
        <<abstract>>
        +Block block
        +int rotation
        +boolean isBuilding
        +Seq~BuildPlan~ linePlans
        +Seq~BuildPlan~ selectPlans
        +Queue~BuildPlan~ lastPlans
        +Seq~Unit~ selectedUnits
        +IntSeq[] controlGroups
        +boolean commandMode
        +BlockInventoryFragment inv
        +BlockConfigFragment config
        +PlanConfigFragment planConfig
        +update()
        +drawTop()
        +drawBottom()
        #isPlacing() boolean
        #validPlace(x,y,block,rotation) boolean
    }
    
    class DesktopInput {
        +int selectX, selectY
        +PlaceMode mode
        +boolean panning
        +Cursor cursorType
        +float panScale, panSpeed
        +keyDown(key) boolean
        +touchDown(x,y,button) boolean
        +mouseMoved(x,y) boolean
    }
    
    class MobileInput {
        +Vec2 movement, targetPos
        +boolean selecting
        +boolean lineMode, schematicMode
        +float edgePan
        +Teamc target
        +pan(x,y,deltaX,deltaY)
        +tap(x,y,count) boolean
        +fling(velocityX,velocityY) boolean
    }
    
    InputHandler <|-- DesktopInput
    InputHandler <|-- MobileInput
```

Sources: [core/src/mindustry/input/InputHandler.java:51-131](), [core/src/mindustry/input/DesktopInput.java:30-64](), [core/src/mindustry/input/MobileInput.java:32-86]()

### Input Lock System

The `inputLocks` sequence contains predicates that can disable input processing. When any function returns true, input is locked.

```mermaid
graph LR
    Input["Player Input"] --> CheckLocks{"Check inputLocks[]"}
    CheckLocks -->|"Any true"| Blocked["Input Blocked"]
    CheckLocks -->|"All false"| Process["Process Input"]
    
    Cutscene["renderer.isCutscene()"] --> CheckLocks
    Logic["logicCutscene"] --> CheckLocks
```

Sources: [core/src/mindustry/input/InputHandler.java:86]()

---

## Desktop Input Implementation

`DesktopInput` provides keyboard and mouse-based controls optimized for precision and speed. It supports advanced features like line placement, schematic manipulation, and camera panning.

### Key Features

**Placement Modes**

```mermaid
stateDiagram-v2
    [*] --> none
    none --> placing: Select Block
    none --> breaking: Hold Break Key
    
    placing --> none: Cancel
    placing --> placing: Place Block
    breaking --> none: Release Key
    
    none --> selecting: Drag Select
    selecting --> none: Release
```

| Mode | Trigger | Behavior |
|------|---------|----------|
| `none` | Default state | Hover over existing plans [core/src/mindustry/input/DesktopInput.java:168]() |
| `placing` | Block selected | Draw placement indicators, validate positions [core/src/mindustry/input/DesktopInput.java:156]() |
| `breaking` | Hold `Binding.deconstructBlock` | Show break selection area [core/src/mindustry/input/DesktopInput.java:134]() |

Sources: [core/src/mindustry/input/DesktopInput.java:30-77](), [core/src/mindustry/input/PlaceMode.java]()

### Mouse and Keyboard Mapping

**Core Input Bindings**

```mermaid
graph LR
    subgraph "Mouse Actions"
        LeftClick["Left Click"] --> Place["Place Block/<br/>Select Unit"]
        RightClick["Right Click"] --> Break["Break Block"]
        MiddleClick["Middle Click"] --> Copy["Copy Config"]
        Scroll["Scroll Wheel"] --> Zoom["Zoom Camera"]
    end
    
    subgraph "Keyboard Shortcuts"
        Shift["Shift + Drag"] --> Line["Line Placement"]
        Ctrl["Ctrl + Click"] --> Rotate["Rotate Block"]
        KeyG["G"] --> CommandToggle["Toggle Command Mode"]
        Key1to0["1-0"] --> ControlGroup["Select Control Group"]
    end
    
    subgraph "Camera Control"
        WASD["WASD"] --> Pan["Pan Camera"]
        KeyT["T"] --> PanMode["Toggle Pan Mode"]
        KeyC["C"] --> DetachCam["Detach Camera"]
    end
```

Sources: [core/src/mindustry/input/DesktopInput.java:80-121](), [core/src/mindustry/input/Binding.java]()

### Line Placement System

Desktop input supports efficient multi-block placement by dragging lines. The system calculates intermediate positions and validates each placement.

**Line Placement Process**

```mermaid
sequenceDiagram
    participant Player
    participant DesktopInput
    participant PlaceLine
    participant BuildPlan
    
    Player->>DesktopInput: Hold Shift + Drag
    DesktopInput->>DesktopInput: Set selectX, selectY
    DesktopInput->>PlaceLine: calculateLine(start, end)
    PlaceLine->>PlaceLine: Bresenham algorithm
    loop For each position
        PlaceLine->>BuildPlan: Create plan at position
        BuildPlan->>DesktopInput: Add to linePlans
    end
    Player->>DesktopInput: Release Mouse
    DesktopInput->>DesktopInput: Commit linePlans to unit queue
```

Sources: [core/src/mindustry/input/DesktopInput.java:134-148](), [core/src/mindustry/input/PlaceLine.java]()

### Pan and Zoom Controls

| Control | Default Binding | Behavior |
|---------|----------------|----------|
| Pan Camera | Middle Mouse Drag / WASD | Move camera view [core/src/mindustry/input/DesktopInput.java:45-47]() |
| Pan Speed | `panSpeed = 4.5f` | Normal pan velocity [core/src/mindustry/input/DesktopInput.java:47]() |
| Boost Speed | `panBoostSpeed = 15f` | Hold shift for faster pan [core/src/mindustry/input/DesktopInput.java:47]() |
| Pan Scale | `panScale = 0.005f` | Mouse drag sensitivity [core/src/mindustry/input/DesktopInput.java:47]() |
| Detach Camera | `detachCamera` toggle | Follow player or free camera |

Sources: [core/src/mindustry/input/DesktopInput.java:45-47]()

---

## Mobile Input Implementation

`MobileInput` adapts the control scheme for touchscreens, using gestures and context-sensitive tap behaviors. It includes edge panning and simplified placement controls.

### Touch Gesture System

**Gesture Recognition Pipeline**

```mermaid
graph TB
    Touch["Touch Event"] --> Detector["GestureDetector"]
    
    Detector --> Tap["tap(x,y,count)"]
    Detector --> Pan["pan(x,y,deltaX,deltaY)"]
    Detector --> Fling["fling(velocityX,velocityY)"]
    Detector --> Zoom["zoom(initialDist,dist)"]
    Detector --> Pinch["pinch(...)"]
    
    Tap --> CheckContext{"Context?"}
    CheckContext -->|"Unit"| SelectUnit["Select/Command Unit"]
    CheckContext -->|"Building"| ConfigBuilding["Open Config"]
    CheckContext -->|"Empty"| PlaceBlock["Place Block"]
    
    Pan --> EdgeCheck{"Near Edge?"}
    EdgeCheck -->|"Yes"| EdgePan["Pan Camera"]
    EdgeCheck -->|"No"| UnitMove["Move Unit Target"]
    
    Fling --> UnitFling["Unit Movement Command"]
    Zoom --> CameraZoom["Adjust Camera Zoom"]
```

Sources: [core/src/mindustry/input/MobileInput.java:32-86](), [core/src/mindustry/input/InputHandler.java:99]()

### Context-Sensitive Tap Behavior

Mobile input uses a single tap for multiple actions depending on what is touched.

```mermaid
graph TD
    Tap["Player Taps Screen"] --> Check["checkTargets(x,y)"]
    
    Check --> FindUnit{"Find Unit<br/>at position?"}
    FindUnit -->|"Yes"| IsEnemy{"Enemy Unit?"}
    IsEnemy -->|"Yes"| SetTarget["Set as attack target"]
    IsEnemy -->|"No"| SelectUnit2["Select friendly unit"]
    
    FindUnit -->|"No"| FindBuilding{"Find Building<br/>at position?"}
    FindBuilding -->|"Yes"| IsEnemyBuilding{"Enemy Building?"}
    IsEnemyBuilding -->|"Yes"| AttackBuilding["Set as attack target"]
    IsEnemyBuilding -->|"No"| ConfigOrMove{"Double Tap?"}
    ConfigOrMove -->|"Yes"| OpenConfig["Open configuration"]
    ConfigOrMove -->|"No"| MoveToBuilding["Move to building"]
    
    FindBuilding -->|"No"| EmptyTile["Empty tile: Place block or move"]
```

Sources: [core/src/mindustry/input/MobileInput.java:90-107]()

---

## Build Planning System

Both input implementations share a common build planning system that queues block placements and removals.

### BuildPlan Data Structure

`BuildPlan` represents a queued construction or deconstruction task.

| Field | Type | Purpose |
|-------|------|---------|
| `x`, `y` | `int` | Tile coordinates [core/src/mindustry/input/Placement.java]() |
| `rotation` | `short` | Block rotation (0-3) [core/src/mindustry/input/Placement.java]() |
| `block` | `Block` | Block type to place [core/src/mindustry/input/Placement.java]() |
| `breaking` | `boolean` | True if this is a removal plan [core/src/mindustry/input/Placement.java]() |
| `config` | `Object` | Configuration data for block [core/src/mindustry/input/Placement.java]() |

```mermaid
classDiagram
    class BuildPlan {
        +int x, y
        +short rotation
        +Block block
        +boolean breaking
        +Object config
        +Block originalBlock
        +set(x,y,rotation,block)
    }
    
    class InputHandler {
        +Seq~BuildPlan~ linePlans
        +Seq~BuildPlan~ selectPlans
        +Queue~BuildPlan~ lastPlans
    }
    
    class Unit {
        +Queue~BuildPlan~ plans
    }
    
    InputHandler --> BuildPlan: manages
    Unit --> BuildPlan: executes
```

Sources: [core/src/mindustry/input/Placement.java](), [core/src/mindustry/input/InputHandler.java:103-105]()

---

## Command Mode and Unit Control

Command mode enables RTS-style control of multiple units simultaneously.

### Selection and Grouping

| System | Field | Purpose |
|-------------|------|---------|
| Selected Units | `selectedUnits` | Currently selected units for commanding [core/src/mindustry/input/InputHandler.java:110]() |
| Control Groups | `controlGroups` | Units saved to hotkeys (1-0) [core/src/mindustry/input/InputHandler.java:117]() |
| Command Mode | `commandMode` | Whether RTS control mode is active [core/src/mindustry/input/InputHandler.java:112]() |
| Selection Rect | `commandRect` | State of the selection rectangle [core/src/mindustry/input/InputHandler.java:113]() |

Sources: [core/src/mindustry/input/InputHandler.java:109-117]()

---

## Input State Management

The input system maintains stateful components that persist across frames.

### Rotation and Building

Block rotation is managed separately from placement to allow orientation before confirmation.

| Field | Type | Purpose |
|-------|------|---------|
| `rotation` | `int` | Current rotation (0-3) [core/src/mindustry/input/InputHandler.java:90]() |
| `isBuilding` | `boolean` | Whether the player is in building mode [core/src/mindustry/input/InputHandler.java:94]() |
| `droppingItem` | `boolean` | Whether player is dropping items [core/src/mindustry/input/InputHandler.java:91]() |

Sources: [core/src/mindustry/input/InputHandler.java:88-94]()

---

## Performance Considerations

The input system uses spatial indexing to maintain responsiveness.

### Spatial Indexing

`InputHandler` uses QuadTrees to index build plans for fast spatial lookups.

| Structure | Purpose |
|-----------|---------|
| `playerPlanTree` | Spatial index of current player build plans [core/src/mindustry/input/InputHandler.java:120]() |
| `selectPlanTree` | Spatial index of plans being selected/dragged [core/src/mindustry/input/InputHandler.java:121]() |

Sources: [core/src/mindustry/input/InputHandler.java:120-121](), [core/src/mindustry/input/InputHandler.java:148-149]()

For details, see [Input Handling System](#5.1) and [Building and Schematic System](#5.2).

---

