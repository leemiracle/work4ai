# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README-zh_CN.md
- README.md

</details>



DragonBonesJS is a JavaScript/TypeScript runtime library that provides 2D skeletal animation capabilities across multiple game engines and web frameworks. The library implements the DragonBones animation format with a unified core system and specialized adapters for different rendering engines.

## Purpose and Multi-Framework Support

DragonBonesJS serves as a comprehensive skeletal animation solution with multi-framework architecture:

- **Unified Core Engine**: Single animation system that works across all supported frameworks
- **Framework Adapters**: Specialized integrations for Egret, PixiJS, Phaser, Hilo, and Cocos Creator
- **Skeletal Animation System**: Complete support for bones, slots, skins, IK constraints, and path constraints
- **Animation Control**: Advanced playback with blending, fading, and timeline manipulation
- **Performance Optimization**: Object pooling system (`BaseObject`) and efficient memory management
- **Build System**: CLI tools (`dbr`) for generating framework-specific distributions

### Supported Frameworks

| Framework | Version Support | Integration Type |
|-----------|----------------|------------------|
| Egret | 4.x+ | `EgretFactory`, `EgretArmatureDisplay` |
| PixiJS | 4.x+ | `PixiFactory`, `PixiArmatureDisplay` |
| Phaser | 2.x, 3.x | `PhaserFactory`, `PhaserArmatureDisplay` |
| Cocos Creator | 1.x+ | `CocosFactory`, `CocosArmatureComponent` |
| Hilo | 1.x+ | `HiloFactory`, `HiloArmatureDisplay` |

For detailed integration guides, see [Engine Integrations](#3).

Sources: [README.md:6-11](), [README-zh_CN.md:7-12]()

## Repository Architecture

DragonBonesJS follows a modular architecture that separates core animation logic from framework-specific implementations and includes comprehensive build tooling.

### Overall Repository Structure

```mermaid
graph TB
    subgraph "Core DragonBones Runtime"
        CORE["DragonBones/src/<br/>Core Animation System"]
        POOLING["BaseObject<br/>Object Pooling System"]
        PARSERS["ObjectDataParser<br/>BinaryDataParser"]
    end
    
    subgraph "Framework Integrations"
        EGRET["Egret/4.x/src/<br/>EgretFactory, EgretSlot"]
        PIXI["Pixi/4.x/src/<br/>PixiFactory, PixiSlot"]
        PHASER["Phaser/3.x/src/<br/>PhaserFactory, PhaserSlot"]
        COCOS["Cocos/1.x/src/<br/>CocosFactory, CocosSlot"]
        HILO["Hilo/1.x/src/<br/>HiloFactory, HiloSlot"]
    end
    
    subgraph "Build & Distribution"
        CLI["dbr CLI Tool<br/>npm global package"]
        BUILD["Build Scripts<br/>TypeScript compilation"]
        OUTPUTS["Framework Outputs<br/>dragonBones.js files"]
    end
    
    subgraph "Demo Applications"
        DEMOS["Framework Demos<br/>Usage Examples"]
    end
    
    CORE --> EGRET
    CORE --> PIXI
    CORE --> PHASER
    CORE --> COCOS
    CORE --> HILO
    
    POOLING --> CORE
    PARSERS --> CORE
    
    BUILD --> OUTPUTS
    CLI --> BUILD
    
    OUTPUTS --> DEMOS
```

### Core Animation System Architecture

```mermaid
graph TB
    subgraph "Data Pipeline"
        RAW["Raw DragonBones Data<br/>JSON/Binary formats"]
        PARSERS["DataParser<br/>ObjectDataParser<br/>BinaryDataParser"]
        DATA_MODEL["Data Models<br/>DragonBonesData<br/>ArmatureData<br/>AnimationData"]
    end
    
    subgraph "Runtime Animation System"
        FACTORY["BaseFactory<br/>Object Creation"]
        ARMATURE["Armature<br/>Skeletal Structure"]
        ANIMATION["Animation<br/>AnimationState<br/>TimelineState"]
        WORLD_CLOCK["WorldClock<br/>Time Management"]
    end
    
    subgraph "Rendering Layer"
        SLOTS["Slot System<br/>Display Management"]
        CONSTRAINTS["Constraint System<br/>IKConstraint, PathConstraint"]
        EVENTS["Event System<br/>Animation Events"]
    end
    
    subgraph "Framework Adaptation"
        PROXY["IArmatureProxy<br/>Framework Interface"]
        DISPLAY["Framework Display Objects<br/>egret.DisplayObject<br/>PIXI.DisplayObject<br/>cc.Node"]
    end
    
    RAW --> PARSERS
    PARSERS --> DATA_MODEL
    DATA_MODEL --> FACTORY
    FACTORY --> ARMATURE
    ARMATURE --> ANIMATION
    ARMATURE --> SLOTS
    ARMATURE --> CONSTRAINTS
    
    WORLD_CLOCK --> ANIMATION
    ANIMATION --> EVENTS
    
    ARMATURE --> PROXY
    PROXY --> DISPLAY
    SLOTS --> DISPLAY
```

The architecture consists of four main layers:

1. **Data Pipeline**: Parses animation data from JSON or binary formats into runtime data models
2. **Runtime Animation System**: Core animation engine with time management and object creation
3. **Rendering Layer**: Manages visual elements, constraints, and events
4. **Framework Adaptation**: Provides engine-specific implementations and display object integration

Sources: [README.md:3-11](), [DragonBones/src/dragonBones/core/DragonBones.ts:283-353](), [DragonBones/src/dragonBones/factory/BaseFactory.ts:46-166]()

## Key Components

### Animation Processing Flow

The following diagram illustrates how animations are processed and rendered in the DragonBonesJS system:

```mermaid
sequenceDiagram
    participant Game as "Game Loop"
    participant DragonBones as "DragonBones"
    participant WorldClock as "WorldClock"
    participant Armature as "Armature"
    participant Animation as "Animation"
    participant TimelineState as "TimelineState"
    participant Bone as "Bone/Slot"
    
    Game->>DragonBones: advanceTime(passedTime)
    DragonBones->>WorldClock: advanceTime(passedTime)
    WorldClock->>Armature: advanceTime(passedTime)
    Armature->>Animation: advanceTime(passedTime)
    
    loop For each AnimationState
        Animation->>TimelineState: update(passedTime)
        TimelineState->>TimelineState: _onArriveAtFrame()
        TimelineState->>TimelineState: _onUpdateFrame()
        TimelineState->>Bone: blend(weight)
    end
    
    Armature->>Bone: update()
    Bone->>Bone: updateGlobalTransformMatrix()
    
    Note over Armature,Bone: Updates complete, ready to render
```

Sources: [DragonBones/src/dragonBones/animation/AnimationState.ts:38-335](), [DragonBones/src/dragonBones/animation/Animation.ts:38-168](), [DragonBones/src/dragonBones/animation/TimelineState.ts:27-66]()

### Component Relationships

```mermaid
classDiagram
    class BaseObject {
        +returnToPool()
        +_onClear()
        +static borrowObject()
    }
    
    class DragonBones {
        +WorldClock clock
        +advanceTime(passedTime)
        +bufferEvent(event)
    }
    
    class Armature {
        +name: string
        +animation: Animation
        +display: IArmatureProxy
        +getBone(name)
        +getSlot(name)
        +advanceTime(passedTime)
    }
    
    class Animation {
        +play(animationName)
        +fadeIn(animationName)
        +timeScale: number
    }
    
    class Bone {
        +name: string
        +global: Transform
        +updateGlobalTransform()
    }
    
    class Slot {
        +name: string
        +displayIndex: number
        +_updateDisplay()
    }
    
    class AnimationState {
        +name: string
        +layer: number
        +currentTime: number
        +advanceTime(passedTime)
    }
    
    class TimelineState {
        +update(passedTime)
        +_onArriveAtFrame()
        +_onUpdateFrame()
    }
    
    class BaseFactory {
        +parseDragonBonesData()
        +buildArmature()
        +replaceSlotDisplay()
    }
    
    BaseObject <|-- DragonBones
    BaseObject <|-- Armature
    BaseObject <|-- Animation
    BaseObject <|-- Bone
    BaseObject <|-- Slot
    BaseObject <|-- AnimationState
    BaseObject <|-- TimelineState
    BaseObject <|-- BaseFactory
    
    Armature *-- Animation
    Armature *-- "0..*" Bone
    Armature *-- "0..*" Slot
    Animation *-- "0..*" AnimationState
    AnimationState *-- "0..*" TimelineState
    Bone *-- "0..*" Bone: children
```

The core components of DragonBonesJS include:

1. **DragonBones**: Central manager that handles the animation system's main loop and event dispatching
2. **Armature**: Represents a skeletal animation unit containing bones, slots, and animations
3. **Animation**: Manages animation states and their playback within an armature
4. **Bone**: Represents the skeletal structure of an armature, handling transformations
5. **Slot**: Contains the visual elements (displays) attached to bones
6. **TimelineState**: Tracks the animation timeline for specific properties
7. **BaseFactory**: Creates armatures and handles resource management

Sources: [DragonBones/src/dragonBones/armature/Armature.ts:42-123](), [DragonBones/src/dragonBones/armature/Bone.ts:43-109](), [DragonBones/src/dragonBones/armature/Slot.ts:164-261](), [DragonBones/src/dragonBones/animation/Animation.ts:38-96]()

## Memory Management

DragonBonesJS implements an efficient object pooling system through the `BaseObject` class. Instead of creating and destroying objects repeatedly, the system recycles objects to reduce garbage collection overhead. Key memory optimization features include:

- **Object Pooling**: All major system classes inherit from `BaseObject` to enable pooling
- **Frame Caching**: Supports caching of animation frames to improve performance
- **Texture Atlas Management**: Efficiently manages texture references to reduce memory usage

The memory management workflow:

1. Objects are borrowed using `BaseObject.borrowObject()`
2. When no longer needed, objects are returned to the pool via `returnToPool()`
3. Objects are cleaned through their `_onClear()` method when returned to the pool

Sources: [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:27-87](), [DragonBones/src/dragonBones/core/DragonBones.ts:287-352]()

## Data Parsing System

DragonBonesJS can parse animation data from JSON or binary formats. The data parsing system includes:

- **ObjectDataParser**: Parses JSON format animation data
- **BinaryDataParser**: Parses binary format animation data (more efficient)
- **BaseFactory**: Provides methods to parse data and build armatures

The data structure follows a hierarchical pattern:

```
DragonBonesData
├── ArmatureData
│   ├── BoneData
│   ├── SlotData
│   ├── SkinData
│   └── AnimationData
│       ├── BoneTimelines
│       ├── SlotTimelines
│       └── ConstraintTimelines
└── TextureAtlasData
    └── TextureData
```

Sources: [DragonBones/src/dragonBones/parser/DataParser.ts:27-182](), [DragonBones/src/dragonBones/parser/ObjectDataParser.ts:35-185](), [DragonBones/src/dragonBones/parser/BinaryDataParser.ts:27-141]()

## Build System and Distribution

DragonBonesJS includes a comprehensive build system that generates framework-specific runtime libraries using a global CLI tool.

### CLI Tool Usage

The `dbr` (DragonBones Runtime) CLI tool generates framework-specific builds:

```bash
# Install globally
npm install -g dragonbones-runtime

# Generate framework-specific builds
dbr egret@4.1.0           # Egret framework
dbr pixijs@4.6.2          # PixiJS framework  
dbr phaser@2.6.2          # Phaser framework
dbr phaser-ce@2.7.0       # Phaser Community Edition
dbr hilo@1.1.6            # Hilo framework

# Specify output directory
dbr egret@4.1.0 -o ./egret-db-out

# Use alternative npm registry
dbr phaser@2.6.2 -r taobao
```

### Build Output Structure

Each framework build generates:
- `dragonBones.js` - Compiled runtime library
- `dragonBones.d.ts` - TypeScript definitions
- Framework-specific adapters and factories

### Basic Usage Pattern

A typical workflow for using DragonBonesJS involves:

1. **Install and build** using the `dbr` CLI tool for your target framework
2. **Create a factory** specific to your engine (`EgretFactory`, `PixiFactory`, etc.)
3. **Parse animation data** using `factory.parseDragonBonesData()` and `factory.parseTextureAtlasData()`
4. **Build armatures** from parsed data using `factory.buildArmature()`
5. **Play animations** using the `armature.animation.play()` interface
6. **Add display objects** to your game scene
7. **Advance time** through `DragonBones.clock.advanceTime()` or framework-specific update loops

For detailed setup instructions, see [Getting Started](#1.2).
For framework-specific implementations, see [Engine Integrations](#3).

Sources: [README-zh_CN.md:21-40](), [DragonBones/src/dragonBones/factory/BaseFactory.ts:46-168]()

## Versioning and Compatibility

DragonBonesJS follows semantic versioning with the current version being 5.7.000. The library supports animation data from DragonBones Pro and is compatible with various data format versions. For details about specific versions and their features, refer to the release notes.

Sources: [DragonBones/src/dragonBones/core/DragonBones.ts:287](), [docs/DragonBones_4.7_release_notes_zh.md:1-44]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/animation/Animation.ts
- DragonBones/src/dragonBones/animation/AnimationState.ts
- DragonBones/src/dragonBones/animation/BaseTimelineState.ts
- DragonBones/src/dragonBones/animation/TimelineState.ts
- DragonBones/src/dragonBones/armature/Armature.ts
- DragonBones/src/dragonBones/armature/Bone.ts
- DragonBones/src/dragonBones/armature/Slot.ts
- DragonBones/src/dragonBones/core/DragonBones.ts
- DragonBones/src/dragonBones/factory/BaseFactory.ts
- DragonBones/src/dragonBones/model/AnimationData.ts
- DragonBones/src/dragonBones/model/ArmatureData.ts
- DragonBones/src/dragonBones/model/DragonBonesData.ts
- DragonBones/src/dragonBones/parser/BinaryDataParser.ts
- DragonBones/src/dragonBones/parser/DataParser.ts
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts
- README-zh_CN.md
- README.md

</details>



DragonBonesJS is a skeletal animation framework that provides a comprehensive system for rendering and animating 2D skeleton-based animations in web and game applications. This document describes the core architecture of DragonBonesJS, explaining how its components interact to create flexible and efficient animation systems.

For information about installing and using DragonBonesJS, see [Getting Started](#1.2).

## Core System Overview

DragonBonesJS follows a modular architecture that separates animation logic from rendering implementation, allowing it to integrate with multiple rendering engines while maintaining a consistent animation core.

```mermaid
graph TD
    subgraph "Core Animation System"
        DB["DragonBones"]
        WC["WorldClock"]
        ARM["Armature"]
        BONE["Bone"]
        SLOT["Slot"]
        ANIM["Animation"]
        AS["AnimationState"]
        TS["TimelineState"]
        CON["Constraint"]
    end
    
    subgraph "Object Management"
        BO["BaseObject"]
    end
    
    subgraph "Factory System"
        BF["BaseFactory"]
        EF["EgretFactory"]
        PF["PhaserFactory"]
        PIX["PixiFactory"]
        CF["CocosFactory"]
        HF["HiloFactory"]
    end
    
    subgraph "Data Structure"
        DBD["DragonBonesData"]
        AD["ArmatureData"]
        ANIMD["AnimationData"]
        TD["TimelineData"]
    end
    
    DB --> WC
    DB -.-> BO
    ARM -.-> BO
    BONE -.-> BO
    SLOT -.-> BO
    ANIM -.-> BO
    AS -.-> BO
    TS -.-> BO
    CON -.-> BO
    
    DB --> ARM
    ARM --> BONE
    ARM --> SLOT
    ARM --> ANIM
    ARM --> CON
    ANIM --> AS
    AS --> TS
    
    BF -.-> BO
    BF --> EF
    BF --> PF
    BF --> PIX
    BF --> CF
    BF --> HF
    
    BF --> DBD
    DBD --> AD
    AD --> ANIMD
    ANIMD --> TD
```

Sources: 
- DragonBones/src/dragonBones/core/DragonBones.ts:286-352
- DragonBones/src/dragonBones/core/BaseObject.ts
- DragonBones/src/dragonBones/armature/Armature.ts:42-881

## Object Pooling and Memory Management

To optimize performance, DragonBonesJS employs an object pooling system based on the `BaseObject` class. This reduces garbage collection overhead by recycling objects rather than creating and destroying them frequently.

```mermaid
sequenceDiagram
    participant Application
    participant BaseObject
    participant ObjectPool
    participant Animation
    
    Application->>BaseObject: borrowObject(ObjectClass)
    BaseObject->>ObjectPool: Check pool
    
    alt Object available in pool
        ObjectPool-->>BaseObject: Return existing object
    else Create new
        BaseObject->>ObjectPool: Create new instance
        ObjectPool-->>BaseObject: Return new object
    end
    
    BaseObject-->>Application: Return object
    
    Note over Application,Animation: Use Animation Object
    
    Application->>Animation: returnToPool()
    Animation->>BaseObject: _onClear()
    Animation->>ObjectPool: Return to pool
```

This object pooling system is crucial for achieving smooth animations without performance issues, especially on mobile devices or when animating multiple characters simultaneously.

Sources:
- DragonBones/src/dragonBones/core/BaseObject.ts:181-305
- DragonBones/src/dragonBones/core/DragonBones.ts:340-344

## Animation System Architecture

The animation system is the heart of DragonBonesJS, controlling how skeletons are animated over time.

```mermaid
graph TD
    subgraph "Time Management"
        WC["WorldClock"]
        DB["DragonBones"]
    end
    
    subgraph "Animation Control"
        ARM["Armature"]
        ANIM["Animation"]
        AS["AnimationState"]
    end
    
    subgraph "Animation Timelines"
        TS["TimelineState"]
        BTS["BoneTimelineState"]
        STS["SlotTimelineState"]
        CTS["ConstraintTimelineState"]
        ATS["ActionTimelineState"]
    end
    
    subgraph "Transformation Targets"
        BONE["Bone"]
        SLOT["Slot"]
        CON["Constraint"]
    end
    
    WC -->|"advanceTime()"| DB
    DB -->|"advanceTime()"| ARM
    ARM -->|"advanceTime()"| ANIM
    ANIM -->|"advanceTime()"| AS
    AS --> TS
    
    TS --> BTS & STS & CTS & ATS
    
    BTS -->|"update/blend"| BONE
    STS -->|"update/blend"| SLOT
    CTS -->|"update/blend"| CON
    ATS -->|"event triggers"| DB
```

The animation system flows from the `WorldClock` down to individual timeline states that modify bones, slots, and constraints. This hierarchical structure allows for modular animation control and efficient updates.

Sources:
- DragonBones/src/dragonBones/animation/Animation.ts:38-753
- DragonBones/src/dragonBones/animation/AnimationState.ts:38-1304
- DragonBones/src/dragonBones/animation/TimelineState.ts:27-847

## Animation Update Process

The animation update process has a specific flow that ensures all components are updated in the correct order:

```mermaid
sequenceDiagram
    participant Game as Game Loop
    participant WC as WorldClock
    participant DB as DragonBones
    participant ARM as Armature
    participant ANIM as Animation
    participant AS as AnimationState
    participant TS as TimelineState
    participant BS as BoneSystem
    participant SS as SlotSystem
    
    Game->>WC: advanceTime(passedTime)
    WC->>DB: advanceTime(passedTime)
    DB->>ARM: advanceTime(passedTime)
    ARM->>ANIM: advanceTime(passedTime)
    ANIM->>AS: advanceTime(passedTime)
    AS->>TS: update(passedTime)
    
    TS->>BS: update bones
    Note over BS: Bones updated in parent-child order
    
    BS->>SS: update slots
    Note over SS: Slots updated after bones
    
    DB->>DB: dispatchEvents()
    Note over DB: Events dispatched after update
```

This strictly ordered update process ensures dependencies are resolved properly (e.g., child bones receive updated transformations from their parents).

Sources:
- DragonBones/src/dragonBones/core/DragonBones.ts:304-331
- DragonBones/src/dragonBones/animation/WorldClock.ts
- DragonBones/src/dragonBones/armature/Armature.ts:704-789

## Data Structure

DragonBonesJS uses a hierarchical data structure to represent skeletons and their animations:

```mermaid
graph TD
    DBD["DragonBonesData"] --> AD["ArmatureData"]
    AD --> BD["BoneData"]
    AD --> SD["SlotData"]
    AD --> SKIND["SkinData"]
    AD --> ANIMD["AnimationData"]
    AD --> CD["ConstraintData"]
    
    BD --> BTD["BoneType (Bone/Surface)"]
    CD --> IKD["IKConstraintData"]
    CD --> PCD["PathConstraintData"]
    
    SKIND --> DD["DisplayData"]
    DD --> ID["ImageDisplayData"]
    DD --> MD["MeshDisplayData"]
    DD --> ARMD["ArmatureDisplayData"]
    DD --> BBD["BoundingBoxDisplayData"]
    DD --> PDD["PathDisplayData"]
    
    ANIMD --> TD["TimelineData"]
    TD --> FD["FrameData"]
```

This data structure allows for efficient storage and retrieval of animation data, with a clear separation between different components of the skeleton.

Sources:
- DragonBones/src/dragonBones/model/DragonBonesData.ts:38-118
- DragonBones/src/dragonBones/model/ArmatureData.ts:34-290
- DragonBones/src/dragonBones/model/AnimationData.ts:34-404
- DragonBones/src/dragonBones/model/DisplayData.ts:27-379

## Factory System

The factory system is responsible for creating armatures and loading animation data:

```mermaid
graph TD
    subgraph "BaseFactory System"
        BF["BaseFactory"]
        DP["DataParser"]
        OP["ObjectDataParser"]
        BP["BinaryDataParser"]
    end
    
    subgraph "Engine-Specific Factories"
        EF["EgretFactory"]
        PF["PhaserFactory"]
        PIX["PixiFactory"]
        CF["CocosFactory"]
        HF["HiloFactory"]
    end
    
    subgraph "Creation Methods"
        BD["buildArmature()"]
        PD["parseData()"]
        CTA["createTextureAtlasData()"]
    end
    
    BF --> DP
    DP --> OP
    DP --> BP
    
    BF --> BD
    BF --> PD
    BF --> CTA
    
    BF --> EF
    BF --> PF
    BF --> PIX
    BF --> CF
    BF --> HF
    
    EF --> EAD["EgretArmatureDisplay"]
    PF --> PAD["PhaserArmatureDisplay"]
    PIX --> PIXAD["PixiArmatureDisplay"]
    CF --> CAD["CocosArmatureDisplay"]
    HF --> HAD["HiloArmatureDisplay"]
```

The `BaseFactory` provides common functionality for creating and managing armatures, while engine-specific factories implement rendering details for each supported game engine.

Sources:
- DragonBones/src/dragonBones/factory/BaseFactory.ts:46-763
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts:35-1244
- DragonBones/src/dragonBones/parser/BinaryDataParser.ts:27-320

## Armature Structure

A visual representation of the armature structure:

```mermaid
graph TD
    ARM["Armature"] --> BONE["Bone"]
    ARM --> SLOT["Slot"]
    ARM --> ANIM["Animation"]
    ARM --> CON["Constraint"]
    
    BONE --> CHILD_BONE["Child Bones"]
    BONE --> SLOTS["Associated Slots"]
    
    SLOT --> DF["DisplayFrame"]
    SLOT --> RA["RawDisplay"]
    SLOT --> MA["MeshDisplay"]
    SLOT --> CA["ChildArmature"]
    
    CON --> IK["IKConstraint"]
    CON --> PATH["PathConstraint"]
    
    ANIM --> AS["AnimationState"]
    AS --> BTS["BoneTimelineState"]
    AS --> STS["SlotTimelineState"]
    AS --> CTS["ConstraintTimelineState"]
```

The armature serves as the container for all elements of a skeleton, including bones, slots for visual elements, constraints for advanced posing, and animations.

Sources:
- DragonBones/src/dragonBones/armature/Armature.ts:42-881
- DragonBones/src/dragonBones/armature/Bone.ts:43-583
- DragonBones/src/dragonBones/armature/Slot.ts:164-1017
- DragonBones/src/dragonBones/armature/Constraint.ts:27-849

## Engine Integration

DragonBonesJS can be integrated with multiple game engines through its factory and display system:

| Engine | Factory Class | Display Class | Key Features |
|--------|--------------|---------------|-------------|
| Egret | EgretFactory | EgretArmatureDisplay | Full integration with Egret Engine |
| Pixi | PixiFactory | PixiArmatureDisplay | Integration with PixiJS renderer |
| Phaser | PhaserFactory | PhaserArmatureDisplay | Integration with Phaser game framework |
| Cocos | CocosFactory | CocosArmatureDisplay | Integration with Cocos Creator/Cocos2d-x |
| Hilo | HiloFactory | HiloArmatureDisplay | Integration with Hilo engine |

Each engine integration implements the specific rendering logic required for that engine, while leveraging the common animation core.

Sources:
- Egret/4.x/out/dragonBones.js:1-400
- Pixi/4.x/out/dragonBones.js:1-400

## Event System

DragonBonesJS includes an event system to notify applications of animation events:

```mermaid
sequenceDiagram
    participant APP as Application
    participant DB as DragonBones
    participant ARM as Armature
    participant AS as AnimationState
    participant ATS as ActionTimelineState
    
    AS->>ATS: update frame
    ATS->>DB: bufferEvent(EventObject)
    Note over DB: Events buffered during update
    
    DB->>ARM: dispatchEvent(EventObject)
    ARM->>APP: onEvent handler
    
    Note over APP: Handle animation events
    Note over APP: (frame events, sound events, etc.)
```

The event system supports various event types including animation start/complete, frame events, and sound triggers, allowing applications to synchronize game logic with animations.

Sources:
- DragonBones/src/dragonBones/core/DragonBones.ts:334-338
- DragonBones/src/dragonBones/animation/TimelineState.ts:32-257

## Constraint System

DragonBonesJS supports advanced posing through its constraint system:

```mermaid
graph TD
    CON["Constraint"] --> IK["IKConstraint"]
    CON --> PATH["PathConstraint"]
    
    IK --> TARGET["Target Bone"]
    IK --> BONE["Constrained Bone"]
    
    PATH --> CURVE["Path Curve"]
    PATH --> BONES["Constrained Bones"]
    
    subgraph "IK Parameters"
        BEND["bendPositive"]
        WEIGHT["weight"]
    end
    
    subgraph "Path Parameters"
        POS["position"]
        SPACING["spacing"]
        ROT["rotateOffset"]
        RMIX["rotateMix"]
        TMIX["translateMix"]
    end
    
    IK --> BEND
    IK --> WEIGHT
    
    PATH --> POS
    PATH --> SPACING
    PATH --> ROT
    PATH --> RMIX
    PATH --> TMIX
```

Constraints provide powerful tools for creating more natural animations with inverse kinematics and path following capabilities.

Sources:
- DragonBones/src/dragonBones/armature/Constraint.ts:27-849

## Conclusion

DragonBonesJS provides a robust architecture for 2D skeletal animations with a clear separation between animation logic and rendering. Its modular design allows integration with multiple game engines while maintaining a consistent animation system. The object pooling system ensures efficient memory usage, and the constraint system provides powerful tools for creating complex animations.

For information about specific engine integrations, see [Engine Integrations](#3).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .npmignore
- README-zh_CN.md
- README.md
- builds/cli.js
- package.json
- package.json.js

</details>



This document covers the initial setup and basic usage of the DragonBones JavaScript runtime system. It focuses on installation of the CLI tools, framework selection, and generating framework-specific builds. For detailed framework integration patterns, see [Engine Integrations](#3). For information about the core animation system architecture, see [Core Animation System](#2).

## Installation and Setup

DragonBones provides a global CLI tool for generating framework-specific runtime builds. The system is distributed as an npm package that installs the `dbr` command-line interface.

### Global Installation

Install the DragonBones runtime tools globally using npm:

```bash
npm install -g dragonbones-runtime
```

This installs the `dbr` CLI tool, which is the primary interface for generating framework-specific DragonBones runtime files.

**CLI Tool Architecture:**

```mermaid
graph TD
    NPM["npm install -g dragonbones-runtime"]
    CLI["dbr CLI Tool"]
    CONFIG["Configuration Parser"]
    
    subgraph "Framework Builders"
        EGRET_BUILDER["BuildEgret"]
        HILO_BUILDER["BuildHilo"] 
        PHASER_BUILDER["BuildPhaser"]
        PIXI_BUILDER["BuildPixi"]
    end
    
    subgraph "Build Process"
        DOWNLOAD["Framework Download"]
        COMPILE["TypeScript Compilation"]
        OUTPUT["Generated Runtime Files"]
    end
    
    NPM --> CLI
    CLI --> CONFIG
    CONFIG --> EGRET_BUILDER
    CONFIG --> HILO_BUILDER
    CONFIG --> PHASER_BUILDER
    CONFIG --> PIXI_BUILDER
    
    EGRET_BUILDER --> DOWNLOAD
    HILO_BUILDER --> DOWNLOAD
    PHASER_BUILDER --> DOWNLOAD
    PIXI_BUILDER --> DOWNLOAD
    
    DOWNLOAD --> COMPILE
    COMPILE --> OUTPUT
```

Sources: [package.json:22-25](), [builds/cli.js:1-60]()

## Framework Selection and CLI Usage

The `dbr` tool generates framework-specific DragonBones runtime files. It supports multiple target frameworks and versions through a unified command interface.

### Supported Frameworks

| Framework | Command Pattern | Example |
|-----------|----------------|---------|
| Egret | `dbr egret@<version>` | `dbr egret@4.1.0` |
| PixiJS | `dbr pixijs@<version>` | `dbr pixijs@4.6.2` |
| Phaser | `dbr phaser@<version>` | `dbr phaser@2.6.2` |
| Phaser CE | `dbr phaser-ce@<version>` | `dbr phaser-ce@2.7.0` |
| Hilo | `dbr hilo@<version>` | `dbr hilo@1.1.6` |

### Basic Command Structure

```bash
dbr <framework>@<version> [options]
```

**Available Options:**
- `-o <directory>`: Specify output directory (default: `dragonbones-out`)
- `-r <registry>`: Specify npm registry (default: `npm`)

**Command Processing Flow:**

```mermaid
graph TB
    INPUT["Command Input"]
    PARSE["Argument Parser"]
    VALIDATE["Version Validation"]
    
    subgraph "Framework Detection"
        EGRET_CASE["case: 'egret'"]
        HILO_CASE["case: 'hilo'"]
        PHASER_CASE["case: 'phaser'/'phaser-ce'"]
        PIXI_CASE["case: 'pixijs'"]
    end
    
    subgraph "Build Configuration"
        CONFIG_OBJ["config object"]
        OUT_FOLDER["outFolder"]
        VERSION["version"]
        REGISTRY["registry"]
    end
    
    INPUT --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> EGRET_CASE
    VALIDATE --> HILO_CASE
    VALIDATE --> PHASER_CASE
    VALIDATE --> PIXI_CASE
    
    EGRET_CASE --> CONFIG_OBJ
    HILO_CASE --> CONFIG_OBJ
    PHASER_CASE --> CONFIG_OBJ
    PIXI_CASE --> CONFIG_OBJ
    
    CONFIG_OBJ --> OUT_FOLDER
    CONFIG_OBJ --> VERSION
    CONFIG_OBJ --> REGISTRY
```

Sources: [builds/cli.js:8-32](), [builds/cli.js:34-59](), [README-zh_CN.md:24-28]()

## Basic Workflow

### Step 1: Generate Runtime Files

Choose your target framework and version, then run the appropriate command:

```bash
# Generate Egret 4.1.0 runtime
dbr egret@4.1.0

# Generate PixiJS 4.6.2 runtime with custom output directory
dbr pixijs@4.6.2 -o ./my-project/libs

# Generate Phaser 2.6.2 runtime using Taobao registry
dbr phaser@2.6.2 -r taobao
```

### Step 2: Understand Output Structure

The CLI tool generates framework-specific runtime files in the specified output directory:

```
dragonbones-out/
├── dragonBones.js       # Main runtime library
├── dragonBones.d.ts     # TypeScript definitions
└── dragonBones.min.js   # Minified version (if available)
```

**Build Process Architecture:**

```mermaid
graph LR
    subgraph "Source Components"
        CORE_SRC["DragonBones/src/"]
        FRAMEWORK_SRC["Framework Integration Sources"]
    end
    
    subgraph "Build Pipeline"
        TSC["TypeScript Compiler"]
        UGLIFY["uglify-js Minifier"]
        COPY["File Copy Operations"]
    end
    
    subgraph "Output Files"
        JS_FILE["dragonBones.js"]
        DTS_FILE["dragonBones.d.ts"] 
        MIN_FILE["dragonBones.min.js"]
    end
    
    CORE_SRC --> TSC
    FRAMEWORK_SRC --> TSC
    TSC --> JS_FILE
    TSC --> DTS_FILE
    JS_FILE --> UGLIFY
    UGLIFY --> MIN_FILE
    
    COPY --> JS_FILE
    COPY --> DTS_FILE
    COPY --> MIN_FILE
```

Sources: [package.json:26-36](), [builds/cli.js:13-16](), [.npmignore:7-21]()

### Step 3: Registry Configuration

For regions with restricted npm access, specify alternative registries:

**Available Registries:**
- `npm`: https://registry.npmjs.org/ (default)
- `taobao`: https://registry.npm.taobao.org/
- `cnpm`: http://r.cnpmjs.org/

```bash
# Use Taobao registry for faster downloads in China
dbr phaser@2.6.2 -r taobao
```

Sources: [README-zh_CN.md:33-40](), [builds/cli.js:31]()

## Framework Integration Setup

After generating the runtime files, integrate them into your project according to your chosen framework:

| Framework | Integration Guide |
|-----------|-------------------|
| Egret | See [Egret Integration](#3.1) |
| PixiJS | See [PixiJS Integration](#3.2) |
| Phaser | See [Phaser Integration](#3.3) |
| Cocos Creator | See [Cocos Creator Integration](#3.4) |
| Hilo | See [Multi-Framework Support](#3.5) |

## Version Compatibility

The CLI tool validates framework versions using semantic versioning. Invalid versions will cause the build process to exit:

```bash
# This will fail - invalid version format
dbr egret@latest

# This will succeed - valid semantic version
dbr egret@4.1.0
```

**Version Validation Process:**

```mermaid
graph TD
    VERSION_INPUT["Version Input"]
    SEMVER_CHECK["semver.valid() Check"]
    VALID["Valid Version"]
    INVALID["Invalid Version"]
    EXIT["Process Exit"]
    CONTINUE["Continue Build"]
    
    VERSION_INPUT --> SEMVER_CHECK
    SEMVER_CHECK --> VALID
    SEMVER_CHECK --> INVALID
    VALID --> CONTINUE
    INVALID --> EXIT
```

Sources: [builds/cli.js:18-26]()

## Next Steps

Once you have generated the framework-specific runtime files:

1. **Framework Integration**: Follow the specific integration guide for your chosen framework in [Engine Integrations](#3)
2. **Animation Data**: Learn about loading and parsing DragonBones animation data in [Animation Data Structure](#2.1)
3. **Examples and Demos**: Explore working examples in [Demos and Examples](#5)
4. **Advanced Features**: Understand constraints, performance optimization, and advanced animation techniques in the [Core Animation System](#2)

For build system customization and CLI tool development, see [Build System and Tools](#4).

Sources: [README.md:6-11](), [README.md:16-17]()

---

# Page: Core Animation System

# Core Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/animation/Animation.ts
- DragonBones/src/dragonBones/animation/AnimationState.ts
- DragonBones/src/dragonBones/animation/BaseTimelineState.ts
- DragonBones/src/dragonBones/animation/TimelineState.ts
- DragonBones/src/dragonBones/armature/Armature.ts
- DragonBones/src/dragonBones/armature/Bone.ts
- DragonBones/src/dragonBones/armature/Slot.ts
- DragonBones/src/dragonBones/core/DragonBones.ts
- DragonBones/src/dragonBones/factory/BaseFactory.ts
- DragonBones/src/dragonBones/model/AnimationData.ts
- DragonBones/src/dragonBones/model/ArmatureData.ts
- DragonBones/src/dragonBones/model/DragonBonesData.ts
- DragonBones/src/dragonBones/parser/BinaryDataParser.ts
- DragonBones/src/dragonBones/parser/DataParser.ts
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts

</details>



The Core Animation System is the central component of DragonBonesJS that powers all skeletal animations. It provides the fundamental functionality for controlling and updating animation playback, blending between animations, and applying transformations to bones and slots. This page documents the architecture and key components of this system.

For information about specific engine integrations, see [Engine Integrations](#3). For details on animation data structure, see [Animation Data Structure](#2.1).

## System Overview

The animation system transforms static armature data into animated skeletons by interpolating between keyframes and applying the results to bones and slots. It manages playback controls, animation mixing, and timeline progression.

Core Animation System Architecture
```mermaid
classDiagram
    class Animation {
        +timeScale: number
        +_animationStates: Array~AnimationState~
        +_blendStates: Map~Map~BlendState~~
        +playConfig(animationConfig) AnimationState
        +fadeIn(animationName) AnimationState
        +advanceTime(passedTime)
    }
    
    class AnimationState {
        +actionEnabled: boolean
        +displayControl: boolean
        +playTimes: number
        +timeScale: number
        +layer: number
        +_boneTimelines: Array~TimelineState~
        +_slotTimelines: Array~TimelineState~
        +_actionTimeline: ActionTimelineState
        +advanceTime(passedTime)
    }
    
    class TimelineState {
        +dirty: boolean
        +playState: number
        +currentTime: number
        +target: BaseObject
        +update(passedTime)
        +init(armature, animationState, timelineData)
    }
    
    class ActionTimelineState {
        +_onCrossFrame(frameIndex)
    }
    
    class BoneAllTimelineState {
        +blend(isDirty)
        +_rd: Array~number~
    }
    
    class SlotDisplayTimelineState {
        +_onArriveAtFrame()
    }
    
    Animation "1" --* "0..*" AnimationState
    AnimationState "1" --* "0..*" TimelineState
    AnimationState "1" --> "1" ActionTimelineState
    TimelineState <|-- ActionTimelineState
    TimelineState <|-- BoneAllTimelineState
    TimelineState <|-- SlotDisplayTimelineState
```

Sources: [DragonBones/src/dragonBones/animation/Animation.ts:38-623](), [DragonBones/src/dragonBones/animation/AnimationState.ts:38-850](), [DragonBones/src/dragonBones/animation/TimelineState.ts:27-1537](), [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:27-586]()

## Key Components

### Animation Class

The `Animation` class is the main interface for animation control attached to each `Armature` instance. It manages a collection of `AnimationState` objects and handles time advancement, animation switching, and blending.

Key responsibilities:
- Playing/stopping animations
- Fading between animations
- Controlling global playback speed
- Updating animations each frame

```mermaid
sequenceDiagram
    participant Game as "Game Loop"
    participant DragonBones as "DragonBones"
    participant Armature as "Armature"
    participant Animation as "Animation"
    participant AnimState as "AnimationState"
    participant Timeline as "TimelineState"
    
    Game->>DragonBones: advanceTime(passedTime)
    DragonBones->>Armature: advanceTime(passedTime)
    Armature->>Animation: advanceTime(passedTime)
    
    loop For each AnimationState
        Animation->>AnimState: advanceTime(passedTime)
        AnimState->>Timeline: update(passedTime)
        Timeline->>Timeline: _onArriveAtFrame()
        Timeline->>Timeline: _onUpdateFrame()
    end
    
    AnimState-->>Animation: Return with updated bone/slot states
```

Sources: [DragonBones/src/dragonBones/animation/Animation.ts](), [DragonBones/src/dragonBones/armature/Armature.ts:312-313]()

### AnimationState

An `AnimationState` represents a single playing animation that can have its own settings. Each time an animation is played, a new `AnimationState` is created to track its progress.

Key properties:
- `playTimes`: How many times the animation should play (0 for infinite loops)
- `timeScale`: Individual playback speed
- `weight`: Used for blending with other animations
- `fadeInTime`: Duration for smoothly transitioning into this animation
- `layer`: Priority level for blending (higher layers take precedence)

```mermaid
classDiagram
    class AnimationState {
        +actionEnabled: boolean
        +additive: boolean
        +displayControl: boolean
        +playTimes: number
        +timeScale: number
        +weight: number
        +fadeInTime: number
        +layer: number
        +name: string
        +group: string
        -_timelineArray: Array~TimelineState~
        +advanceTime(passedTime)
        +play()
        +stop()
        +fadeOut(time)
    }
```

Sources: [DragonBones/src/dragonBones/animation/AnimationState.ts:38-335]()

### Timeline System

The timeline system is the core of animation playback, with various specialized timeline states for manipulating different aspects of an armature. The actual class hierarchy uses intermediate base classes for value interpolation:

Timeline Class Hierarchy
```mermaid
classDiagram
    class TimelineState {
        +dirty: boolean
        +playState: number
        +currentTime: number
        +target: BaseObject
        +_frameArray: Int16Array
        +_timelineArray: Uint16Array
        +update(passedTime)
        +_onArriveAtFrame()*
        +_onUpdateFrame()*
        +_setCurrentTime(passedTime) boolean
    }
    
    class TweenTimelineState {
        +_isTween: boolean
        +_tweenProgress: number
        +_updateTweenProgress()
    }
    
    class SingleValueTimelineState {
        +_result: number
        +_onUpdateFrame()
    }
    
    class DoubleValueTimelineState {
        +_resultA: number
        +_resultB: number
        +_onUpdateFrame()
    }
    
    class MutilpleValueTimelineState {
        +_valueCount: number
        +_rd: Array~number~
        +_onUpdateFrame()
    }
    
    class ActionTimelineState {
        +_onCrossFrame(frameIndex)
        +setCurrentTime(value)
    }
    
    class BoneAllTimelineState {
        +blend(isDirty)
        +fadeOut()
    }
    
    class SlotColorTimelineState {
        +_current: Array~number~
        +_difference: Array~number~
        +_result: Array~number~
    }
    
    TimelineState <|-- TweenTimelineState
    TimelineState <|-- ActionTimelineState
    TweenTimelineState <|-- SingleValueTimelineState
    TweenTimelineState <|-- DoubleValueTimelineState
    TweenTimelineState <|-- MutilpleValueTimelineState
    MutilpleValueTimelineState <|-- BoneAllTimelineState
    TweenTimelineState <|-- SlotColorTimelineState
```

Sources: [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:27-586](), [DragonBones/src/dragonBones/animation/TimelineState.ts:27-1537]()

## Animation Update Process

When a game calls `advanceTime()` on a `DragonBones` instance, the animation system updates through a cascading process that coordinates time advancement, timeline updates, and transform calculations:

Animation Update Flow
```mermaid
flowchart TD
    A["DragonBones.advanceTime(passedTime)"] --> B["WorldClock.advanceTime(passedTime)"]
    B --> C["Armature.advanceTime(passedTime)"]
    C --> D["Animation.advanceTime(passedTime)"]
    
    D --> E["Reset BlendStates"]
    D --> F["Loop AnimationStates"]
    
    F --> G["AnimationState.advanceTime(passedTime, cacheFrameRate)"]
    G --> H["Update timeline dirty flags"]
    G --> I["Loop timelines in AnimationState"]
    
    I --> J["TimelineState.update(passedTime)"]
    J --> K["TimelineState._setCurrentTime(passedTime)"]
    K --> L["TimelineState._onArriveAtFrame()"]
    K --> M["TimelineState._onUpdateFrame()"]
    
    L --> N["Process frame data"]
    M --> O["Interpolate values"]
    
    N --> P["Apply to target (Bone/Slot/Constraint)"]
    O --> P
    
    subgraph "Timeline Categories"
        Q["_boneTimelines[]"]
        R["_slotTimelines[]"] 
        S["_constraintTimelines[]"]
        T["_actionTimeline"]
        U["_zOrderTimeline"]
    end
    
    I --> Q
    I --> R
    I --> S
    I --> T
    I --> U
    
    P --> V["Bone.updateGlobalTransform()"]
    P --> W["Slot.update()"]
    P --> X["Constraint.update()"]
```

The update process handles:
- Time scaling and inherited time scales
- Animation blending through `BlendState` objects
- Frame caching for performance optimization
- Proper ordering of bone/slot/constraint updates

Sources: [DragonBones/src/dragonBones/core/DragonBones.ts:304-331](), [DragonBones/src/dragonBones/armature/Armature.ts:295-350](), [DragonBones/src/dragonBones/animation/Animation.ts:172-266](), [DragonBones/src/dragonBones/animation/AnimationState.ts:675-848]()

## Animation Blending

The animation system supports blending multiple animations through a sophisticated `BlendState` system that manages weighted animation combinations and smooth transitions.

Animation Blending Architecture
```mermaid
flowchart TD
    A["Animation._blendStates: Map<Map<BlendState>>"] --> B["BlendState categories"]
    
    B --> C["BONE_TRANSFORM"]
    B --> D["BONE_ALPHA"] 
    B --> E["SURFACE"]
    B --> F["SLOT_ALPHA"]
    B --> G["SLOT_Z_INDEX"]
    
    subgraph "BlendState Properties"
        H["target: BaseObject"]
        I["blendWeight: number"]
        J["dirty: number"]
    end
    
    C --> H
    D --> H
    E --> H
    
    subgraph "Blending Process"
        K["Timeline.blend(isDirty)"]
        L["Calculate blend weight"]
        M["Apply weighted values"]
        N["Mark target dirty"]
    end
    
    H --> K
    K --> L
    L --> M
    M --> N
    
    subgraph "Animation Layering"
        O["Higher layer = higher priority"]
        P["Weight distribution per layer"]
        Q["Fade in/out over time"]
    end
```

The blending process works through these stages:

1. **BlendState Management**: Each animatable property gets a `BlendState` that tracks multiple animations affecting it
2. **Layer Priority**: Animations with higher `layer` values get weight allocation first
3. **Weight Distribution**: Remaining weight (up to 1.0) is distributed among lower priority animations
4. **Timeline Blending**: Each timeline's `blend()` method applies its values proportional to its animation's weight
5. **Dirty Tracking**: The `dirty` counter tracks how many animations are affecting each property

### Blend Weight Calculation

```typescript
// From AnimationState._updateBoneAndSlotTimelines()
const blendState = this._armature.animation.getBlendState(
    BlendState.BONE_TRANSFORM, 
    bone.name, 
    bone
);
```

Timeline blending combines values based on the `dirty` state:
- `dirty === 1`: First animation sets the value directly
- `dirty > 1`: Subsequent animations add their weighted contribution

Sources: [DragonBones/src/dragonBones/animation/Animation.ts:188-193](), [DragonBones/src/dragonBones/animation/AnimationState.ts:369-494](), [DragonBones/src/dragonBones/animation/TimelineState.ts:324-354]()

## Timeline Types

The animation system supports various timeline types defined in the `TimelineType` enum to control different aspects of the armature:

| Timeline Type | Enum Value | Purpose | Target | Implementation Class |
|---------------|------------|---------|--------|---------------------|
| Action | 0 | Triggers events and actions | Armature | `ActionTimelineState` |
| ZOrder | 1 | Updates global display sorting | Armature | `ZOrderTimelineState` |
| BoneAll | 10 | Updates translation, rotation, scale and skew | Bone | `BoneAllTimelineState` |
| BoneTranslate | 11 | Updates only position | Bone | `BoneTranslateTimelineState` |
| BoneRotate | 12 | Updates only rotation and skew | Bone | `BoneRotateTimelineState` |
| BoneScale | 13 | Updates only scale | Bone | `BoneScaleTimelineState` |
| SlotDisplay | 20 | Changes display objects | Slot | `SlotDisplayTimelineState` |
| SlotColor | 21 | Updates color transform | Slot | `SlotColorTimelineState` |
| SlotDeform | 22 | Updates mesh deformation | Slot | `SlotDeformTimelineState` |
| SlotZIndex | 23 | Updates slot rendering order | Slot | `SlotZIndexTimelineState` |
| SlotAlpha | 24 | Updates slot alpha | Slot | `AlphaTimelineState` |
| IKConstraint | 30 | Updates IK constraints | Constraint | `IKConstraintTimelineState` |
| AnimationProgress | 40 | Controls sub-animation progress | Animation | `AnimationProgressTimelineState` |
| AnimationWeight | 41 | Controls sub-animation weight | Animation | `AnimationWeightTimelineState` |
| AnimationParameter | 42 | Controls sub-animation parameters | Animation | `AnimationParametersTimelineState` |
| Surface | 50 | Updates surface deformation | Surface | `SurfaceTimelineState` |
| BoneAlpha | 60 | Updates bone alpha | Bone | `AlphaTimelineState` |

Sources: [DragonBones/src/dragonBones/core/DragonBones.ts:137-160](), [DragonBones/src/dragonBones/animation/TimelineState.ts:27-1537]()

## Memory Management and Object Pooling

The animation system uses extensive object pooling through the `BaseObject` class to minimize garbage collection and improve performance. All animation-related objects inherit from `BaseObject` and participate in the pooling system.

Object Pooling Lifecycle
```mermaid
sequenceDiagram
    participant Animation
    participant BaseObject as "BaseObject (static)"
    participant AnimState as "AnimationState"
    participant Timeline as "TimelineState"
    participant DragonBones
    
    Animation->>BaseObject: borrowObject(AnimationState)
    BaseObject-->>Animation: return pooled/new AnimationState
    Animation->>AnimState: init(armature, animationData, config)
    
    AnimState->>BaseObject: borrowObject(BoneAllTimelineState)
    BaseObject-->>AnimState: return pooled/new timeline
    AnimState->>Timeline: init(armature, animationState, timelineData)
    
    Note over AnimState,Timeline: Animation runs...
    
    Animation->>AnimState: fadeOut() / remove
    AnimState->>Timeline: returnToPool()
    Timeline->>BaseObject: add to pool
    
    AnimState->>DragonBones: bufferObject(animationState)
    DragonBones->>AnimState: returnToPool() (next frame)
    AnimState->>BaseObject: add to pool
```

### Pooling Infrastructure

The `BaseObject` system provides several key methods:
- `BaseObject.borrowObject<T>(objectConstructor)`: Gets an object from pool or creates new
- `object.returnToPool()`: Returns object to pool after calling `_onClear()`
- `BaseObject.clearPool()`: Empties all object pools
- `DragonBones.bufferObject(object)`: Delays pool return until next frame

### Memory Optimization Features

1. **Delayed Cleanup**: Objects are buffered and returned to pools during the next frame to avoid mid-update cleanup
2. **Automatic Cleanup**: When `AnimationState` objects are cleared, they automatically return all their timeline objects
3. **Pool Reuse**: Frequently created objects like timelines are heavily reused across animations

Sources: [DragonBones/src/dragonBones/core/BaseObject.ts](), [DragonBones/src/dragonBones/animation/AnimationState.ts:251-334](), [DragonBones/src/dragonBones/core/DragonBones.ts:340-343]()

## Animation Playback Controls

The Animation class provides methods to control animation playback:

```typescript
// Play an animation
armature.animation.play("walk");

// Play with options
armature.animation.fadeIn("run", 0.3, 1, 0, "move");

// Control playback
armature.animation.timeScale = 0.5; // Half speed
armature.animation.stop("walk"); // Stop specific animation
armature.animation.reset(); // Stop all animations
```

More advanced options can be configured using AnimationConfig:

```typescript
const config = new dragonBones.AnimationConfig();
config.name = "jump";
config.fadeInTime = 0.2;
config.duration = 0.5;
config.playTimes = 1;
config.timeScale = 1.2;
armature.animation.playConfig(config);
```

Sources: [DragonBones/src/dragonBones/animation/Animation.ts:304-623]()

## Animation Events and Actions

The animation system generates events through the `ActionTimelineState` and dispatches them via the `DragonBones` event system. Events are processed as `EventObject` instances and can trigger various actions.

### Event Types

| Event Constant | Description | Triggered By |
|----------------|-------------|--------------|
| `EventObject.START` | Animation begins playing | Animation state start |
| `EventObject.LOOP_COMPLETE` | Single loop completes | Loop boundary crossing |
| `EventObject.COMPLETE` | Animation finishes all loops | Final loop completion |
| `EventObject.FADE_IN` | Fade-in process starts | Animation fade-in |
| `EventObject.FADE_IN_COMPLETE` | Fade-in process completes | Fade-in completion |
| `EventObject.FADE_OUT` | Fade-out process starts | Animation fade-out |
| `EventObject.FADE_OUT_COMPLETE` | Fade-out process completes | Fade-out completion |
| `EventObject.FRAME_EVENT` | Custom frame event | Action timeline frame |
| `EventObject.SOUND_EVENT` | Sound event | Action timeline frame |

### Action Processing

Event Processing Flow
```mermaid
flowchart TD
    A["ActionTimelineState._onCrossFrame(frameIndex)"] --> B["Read frame actions from _frameArray"]
    B --> C["Loop through actionCount"]
    
    C --> D{"action.type"}
    D -->|"ActionType.Play"| E["Create EventObject"]
    D -->|"ActionType.Frame"| F["Create FRAME_EVENT"]
    D -->|"ActionType.Sound"| G["Create SOUND_EVENT"]
    
    E --> H["armature._bufferAction(eventObject, true)"]
    F --> I["armature._dragonBones.bufferEvent(eventObject)"]
    G --> I
    
    H --> J["Process in Armature.advanceTime()"]
    I --> K["Process in DragonBones.advanceTime()"]
    
    K --> L["armature.eventDispatcher.dispatchDBEvent()"]
    K --> M["dragonBones.eventManager.dispatchDBEvent()"]
```

### Event Data Structure

Events carry comprehensive information about the animation context:
- `eventObject.time`: Precise timing of the event
- `eventObject.animationState`: Reference to the triggering animation
- `eventObject.armature`: Reference to the armature
- `eventObject.bone/slot`: Specific bone or slot if applicable
- `eventObject.data`: Custom event data from the animation

Events are buffered during animation updates and dispatched at the end of each frame to ensure consistent timing and avoid mid-update state changes.

Sources: [DragonBones/src/dragonBones/animation/TimelineState.ts:32-264](), [DragonBones/src/dragonBones/core/DragonBones.ts:315-330](), [DragonBones/src/dragonBones/armature/Armature.ts:352-385]()

## Integration with Armature System

The animation system tightly integrates with the armature structure:

```mermaid
classDiagram
    class Armature {
        +animation: Animation
        +getBone(name)
        +getSlot(name)
        +advanceTime(passedTime)
    }
    
    class Animation {
        +play(animationName)
        +fadeIn(animationName)
        +timeScale: number
    }
    
    class Bone {
        +name: string
        +global: Transform
        +updateGlobalTransform()
    }
    
    class Slot {
        +name: string
        +displayIndex: number
        +updateTransform()
    }
    
    Armature "1" *-- "1" Animation
    Armature "1" *-- "1..*" Bone
    Armature "1" *-- "1..*" Slot
```

The update flow coordinates transformations across the entire armature hierarchy:

1. Animation updates timelines
2. Timelines update bone/slot local properties
3. Bones calculate global transformations (parents before children)
4. Slots update display properties

Sources: [DragonBones/src/dragonBones/armature/Armature.ts:42-608](), [DragonBones/src/dragonBones/armature/Bone.ts:43-487](), [DragonBones/src/dragonBones/armature/Slot.ts:140-706]()

## Performance Considerations

- **Timeline Caching**: Timelines can be cached to reduce calculation overhead for frequently used animations
- **Animation Reuse**: The same animation data can be shared across multiple armatures
- **Object Pooling**: Minimizes garbage collection by reusing animation objects
- **Frame Skipping**: The system correctly handles dropped frames by calculating the appropriate state for the current time

Sources: [DragonBones/src/dragonBones/animation/Animation.ts:195-228](), [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:92-161]()

---

# Page: Animation Data Structure

# Animation Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/animation/Animation.ts
- DragonBones/src/dragonBones/animation/AnimationState.ts
- DragonBones/src/dragonBones/animation/BaseTimelineState.ts
- DragonBones/src/dragonBones/animation/TimelineState.ts
- DragonBones/src/dragonBones/armature/Armature.ts
- DragonBones/src/dragonBones/armature/Bone.ts
- DragonBones/src/dragonBones/armature/Slot.ts
- DragonBones/src/dragonBones/core/DragonBones.ts
- DragonBones/src/dragonBones/factory/BaseFactory.ts
- DragonBones/src/dragonBones/model/AnimationData.ts
- DragonBones/src/dragonBones/model/ArmatureData.ts
- DragonBones/src/dragonBones/model/DragonBonesData.ts
- DragonBones/src/dragonBones/parser/BinaryDataParser.ts
- DragonBones/src/dragonBones/parser/DataParser.ts
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts

</details>



This page documents the core animation data structure used in DragonBonesJS to represent skeletal animations. The animation data structure is responsible for storing and organizing all the animation-related information, including keyframes, timelines, and cached animation states.

For information about how to use animations at runtime, see [Core Animation System](#2).

## Data Hierarchy

The animation data in DragonBonesJS follows a hierarchical structure that mirrors the organization of a typical skeletal animation system:

```mermaid
classDiagram
    class "DragonBonesData" {
        +boolean autoSearch
        +number frameRate
        +string version
        +string name
        +ArmatureData stage
        +Array~string~ armatureNames
        +Map~ArmatureData~ armatures
        +Array~number~ frameIndices
        +Array~number~ cachedFrames
        +ArrayBuffer binary
        +Int16Array intArray
        +Float32Array floatArray
        +Int16Array frameIntArray
        +Float32Array frameFloatArray
        +Int16Array frameArray
        +Uint16Array timelineArray
        +Int16Array colorArray
        +UserData userData
        +addArmature()
        +getArmature()
    }
    
    class "ArmatureData" {
        +ArmatureType type
        +number frameRate
        +number cacheFrameRate
        +number scale
        +string name
        +Rectangle aabb
        +Array~string~ animationNames
        +Array~BoneData~ sortedBones
        +Array~SlotData~ sortedSlots
        +Array~ActionData~ defaultActions
        +Array~ActionData~ actions
        +Map~BoneData~ bones
        +Map~SlotData~ slots
        +Map~ConstraintData~ constraints
        +Map~SkinData~ skins
        +Map~AnimationData~ animations
        +SkinData defaultSkin
        +AnimationData defaultAnimation
        +CanvasData canvas
        +UserData userData
        +DragonBonesData parent
        +sortBones()
        +cacheFrames()
        +addAnimation()
    }
    
    class "AnimationData" {
        +number frameIntOffset
        +number frameFloatOffset
        +number frameOffset
        +AnimationBlendType blendType
        +number frameCount
        +number playTimes
        +number duration
        +number scale
        +number fadeInTime
        +number cacheFrameRate
        +string name
        +Array~boolean~ cachedFrames
        +Map~TimelineData[]~ boneTimelines
        +Map~TimelineData[]~ slotTimelines
        +Map~TimelineData[]~ constraintTimelines
        +Map~TimelineData[]~ animationTimelines
        +Map~number[]~ boneCachedFrameIndices
        +Map~number[]~ slotCachedFrameIndices
        +TimelineData actionTimeline
        +TimelineData zOrderTimeline
        +ArmatureData parent
        +addBoneTimeline()
        +addSlotTimeline()
        +getBoneTimelines()
    }
    
    class "TimelineData" {
        +TimelineType type
        +number offset
        +number frameIndicesOffset
    }

    DragonBonesData "1" *-- "many" ArmatureData : contains
    ArmatureData "1" *-- "many" AnimationData : contains
    AnimationData "1" *-- "many" TimelineData : contains
```

Sources: DragonBones/src/dragonBones/model/DragonBonesData.ts:38-202, DragonBones/src/dragonBones/model/ArmatureData.ts:34-368, DragonBones/src/dragonBones/model/AnimationData.ts:34-305

## Binary Data Structure

DragonBonesJS uses several array buffers to efficiently store animation data. This binary structure is used both for performance optimization and to reduce memory usage.

```mermaid
graph LR
    DragonBonesData --> intArray["intArray (Int16Array)"]
    DragonBonesData --> floatArray["floatArray (Float32Array)"]
    DragonBonesData --> frameIntArray["frameIntArray (Int16Array)"]
    DragonBonesData --> frameFloatArray["frameFloatArray (Float32Array)"]
    DragonBonesData --> frameArray["frameArray (Int16Array)"]
    DragonBonesData --> timelineArray["timelineArray (Uint16Array)"]
    DragonBonesData --> colorArray["colorArray (Int16Array)"]
```

These arrays store the actual animation data values, which are accessed using offsets defined in the `BinaryOffset` enum:

| Array Type | Purpose |
| --- | --- |
| `intArray` | General purpose integer values |
| `floatArray` | General purpose floating point values |
| `frameIntArray` | Integer values specific to frames |
| `frameFloatArray` | Floating point values specific to frames |
| `frameArray` | Frame data including positions and durations |
| `timelineArray` | Timeline data including frame counts and offsets |
| `colorArray` | Color transform data for visual elements |

Sources: DragonBones/src/dragonBones/model/DragonBonesData.ts:111-139, DragonBones/src/dragonBones/core/DragonBones.ts:27-55

## Timeline System

Animations in DragonBonesJS are structured as collections of timelines. Each timeline controls a specific property of a bone, slot, or constraint over time.

```mermaid
graph TD
    subgraph "Timeline Types"
        BoneTimelines["Bone Timelines"] --> BoneAll["BoneAll (Position/Rotation/Scale)"]
        BoneTimelines --> BoneTranslate["BoneTranslate (Position)"]
        BoneTimelines --> BoneRotate["BoneRotate (Rotation)"]
        BoneTimelines --> BoneScale["BoneScale (Scale)"]
        
        SlotTimelines["Slot Timelines"] --> SlotDisplay["SlotDisplay (Visible Element)"]
        SlotTimelines --> SlotColor["SlotColor (Tint/Alpha)"]
        SlotTimelines --> SlotZIndex["SlotZIndex (Depth)"]
        
        ConstraintTimelines["Constraint Timelines"] --> IKConstraint["IKConstraint"]
        ConstraintTimelines --> PathConstraint["PathConstraint"]
        
        SpecialTimelines["Special Timelines"] --> ActionTimeline["ActionTimeline (Events/Actions)"]
        SpecialTimelines --> ZOrderTimeline["ZOrderTimeline (Layer Sorting)"]
    end
    
    AnimationData --- BoneTimelines
    AnimationData --- SlotTimelines
    AnimationData --- ConstraintTimelines
    AnimationData --- SpecialTimelines
```

Each timeline type is mapped to a numerical constant in the `TimelineType` enum:

| Timeline Type | Value | Purpose |
| --- | --- | --- |
| `Action` | 0 | Triggers events and actions |
| `ZOrder` | 1 | Changes display object stacking order |
| `BoneAll` | 10 | Controls all bone transformation properties |
| `BoneTranslate` | 11 | Controls bone position |
| `BoneRotate` | 12 | Controls bone rotation |
| `BoneScale` | 13 | Controls bone scaling |
| `SlotDisplay` | 20 | Controls which display object is shown |
| `SlotColor` | 21 | Controls slot color/alpha transformations |
| `SlotZIndex` | 23 | Controls slot draw order |
| `IKConstraint` | 30 | Controls inverse kinematics constraints |

Sources: DragonBones/src/dragonBones/core/DragonBones.ts:137-160, DragonBones/src/dragonBones/animation/TimelineState.ts:27-266, DragonBones/src/dragonBones/animation/AnimationState.ts:336-476

## Frame Structure

Each timeline consists of keyframes, which are stored in the frame arrays. The exact structure of a frame depends on its timeline type, but all frames share some common properties:

```mermaid
graph TD
    subgraph "Frame Structure"
        FramePosition["Frame Position (Time)"]
        TweenType["Tween Type (None/Linear/Curve/Quad)"]
        FrameValues["Frame Values (Property-specific)"]
        CurveSamples["Curve Samples (Optional)"]
    end
    
    Frame --> FramePosition
    Frame --> TweenType
    Frame --> FrameValues
    Frame -- "if tweening" --> CurveSamples
```

Different types of frames store different values:

| Frame Type | Values Stored |
| --- | --- |
| `BoneTransform` | x, y, rotation, skew, scaleX, scaleY |
| `SlotDisplay` | displayIndex |
| `SlotColor` | alpha, red, green, blue multipliers and offsets |
| `ActionFrame` | actionCount, actionIndices |

Sources: DragonBones/src/dragonBones/parser/BinaryDataParser.ts:141-184, DragonBones/src/dragonBones/animation/TimelineState.ts:596-811

## Frame Indices and Caching System

DragonBonesJS implements a frame caching system to improve performance during animation playback. This system works by:

1. Creating frame indices for efficient lookup
2. Caching calculated transformation matrices
3. Reusing cached values instead of recalculating

```mermaid
graph LR
    subgraph "Frame Caching System"
        ArmatureData -- "cacheFrames()" --> CacheFrameRate["Set Cache Frame Rate"]
        AnimationData -- "cacheFrames()" --> CachedFrameCount["Calculate Cached Frame Count"]
        CachedFrameCount --> AllocateIndices["Allocate Indices Arrays"]
        AllocateIndices --> BoneCachedIndices["Bone Cached Indices"]
        AllocateIndices --> SlotCachedIndices["Slot Cached Indices"]
    end
```

The frame indices are created when a timeline is initialized:

```mermaid
sequenceDiagram
    participant TimelineState
    participant Animation
    participant ArmatureData
    participant DragonBonesData
    
    TimelineState->>TimelineState: init()
    TimelineState->>TimelineState: _parseBinaryTimeline()
    TimelineState->>DragonBonesData: Access frameIndices
    TimelineState->>TimelineState: Calculate frameIndicesOffset
    TimelineState->>DragonBonesData: Store frame indices
    Animation->>ArmatureData: cacheFrames(frameRate)
    ArmatureData->>AnimationData: cacheFrames(cacheFrameRate)
    AnimationData->>AnimationData: Generate cache arrays
```

Sources: DragonBones/src/dragonBones/animation/BaseTimelineState.ts:163-177, DragonBones/src/dragonBones/model/AnimationData.ts:235-264, DragonBones/src/dragonBones/model/ArmatureData.ts:269-317

## Animation Properties

The `AnimationData` class stores a variety of properties that define how an animation should play:

| Property | Type | Purpose |
| --- | --- | --- |
| `name` | string | Unique identifier for the animation |
| `frameCount` | number | Total number of frames in the animation |
| `playTimes` | number | Number of times to play (0 = loop infinitely) |
| `duration` | number | Length of animation in seconds |
| `fadeInTime` | number | Time to transition in when starting animation |
| `scale` | number | Playback speed multiplier |
| `cacheFrameRate` | number | Frame rate used for caching (0 = no caching) |
| `blendType` | AnimationBlendType | How animation blends with others |
| `frameIntOffset` | number | Offset into `frameIntArray` for this animation |
| `frameFloatOffset` | number | Offset into `frameFloatArray` for this animation |
| `frameOffset` | number | Offset into `frameArray` for this animation |
| `cachedFrames` | Array<boolean> | Flags indicating which frames are cached |
| `boneCachedFrameIndices` | Map<Array<number>> | Cache indices for each bone |
| `slotCachedFrameIndices` | Map<Array<number>> | Cache indices for each slot |

Sources: DragonBones/src/dragonBones/model/AnimationData.ts:42-147, DragonBones/src/dragonBones/parser/BinaryDataParser.ts:186-329

## Data Parsing Process

When loading animation data, DragonBonesJS parses it from either JSON or binary format into the internal data structures:

```mermaid
graph TD
    subgraph "Data Parser Classes"
        DataParser["DataParser (Abstract)"]
        ObjectDataParser["ObjectDataParser"]
        BinaryDataParser["BinaryDataParser"]
        
        DataParser --> ObjectDataParser
        ObjectDataParser --> BinaryDataParser
    end
    
    subgraph "Parsing Process"
        JSONData["JSON Raw Data"]
        BinaryData["Binary Raw Data"]
        DragonBonesData["DragonBonesData"]
        ArmatureData["ArmatureData"]
        AnimationData["AnimationData"]
        TimelineData["TimelineData"]
        
        JSONData -- "ObjectDataParser.parseDragonBonesData()" --> DragonBonesData
        BinaryData -- "BinaryDataParser.parseDragonBonesData()" --> DragonBonesData
        DragonBonesData -- "_parseArmature()" --> ArmatureData
        ArmatureData -- "_parseAnimation()" --> AnimationData
        AnimationData -- "_parseBinaryTimeline()" --> TimelineData
    end
```

The `ObjectDataParser` handles JSON format data while `BinaryDataParser` extends it to handle binary format data with optimized storage:

```mermaid
sequenceDiagram
    participant Factory as BaseFactory
    participant ObjectParser as ObjectDataParser
    participant BinaryParser as BinaryDataParser
    participant Animation as AnimationData
    
    Factory->>ObjectParser: parseDragonBonesData(jsonData)
    ObjectParser->>ObjectParser: _parseArmature(rawArmature)
    ObjectParser->>ObjectParser: _parseAnimation(rawAnimation)
    ObjectParser->>Animation: Create AnimationData
    
    Factory->>BinaryParser: parseDragonBonesData(binaryData)
    BinaryParser->>BinaryParser: _parseAnimation(rawAnimation)
    BinaryParser->>BinaryParser: _parseBinaryTimeline(type, offset)
    BinaryParser->>Animation: Create optimized TimelineData
    
    loop For each timeline type
        ObjectParser->>Animation: addBoneTimeline(name, timeline)
        ObjectParser->>Animation: addSlotTimeline(name, timeline)
        ObjectParser->>Animation: addConstraintTimeline(name, timeline)
    end
```

Sources: DragonBones/src/dragonBones/parser/DataParser.ts:27-402, DragonBones/src/dragonBones/parser/ObjectDataParser.ts:35-2319, DragonBones/src/dragonBones/parser/BinaryDataParser.ts:27-406

## Binary Format Memory Layout

Animation data is stored efficiently using typed arrays with specific memory layouts. The binary format follows this general structure:

| Array | Offset | Content |
| --- | --- | --- |
| `timelineArray` | `TimelineScale` | Timeline scale value |
| `timelineArray` | `TimelineOffset` | Timeline data offset |
| `timelineArray` | `TimelineKeyFrameCount` | Number of keyframes |
| `timelineArray` | `TimelineFrameValueCount` | Number of values per frame |
| `timelineArray` | `TimelineFrameValueOffset` | Offset to frame values |
| `timelineArray` | `TimelineFrameOffset` | Offset to frame data |
| `frameArray` | `FramePosition` | Frame position (time) |
| `frameArray` | `FrameTweenType` | Tweening type |
| `frameArray` | `FrameTweenEasingOrCurveSampleCount` | Easing value or curve sample count |
| `frameArray` | `FrameCurveSamples` | Bezier curve control points (if any) |

Specific offsets are defined in the `BinaryOffset` enum:

```typescript
export const enum BinaryOffset {
    WeigthBoneCount = 0,
    WeigthFloatOffset = 1,
    // ...
    TimelineScale = 0,
    TimelineOffset = 1,
    TimelineKeyFrameCount = 2,
    TimelineFrameValueCount = 3,
    TimelineFrameValueOffset = 4,
    TimelineFrameOffset = 5,
    // ...
    FramePosition = 0,
    FrameTweenType = 1,
    // ...
}
```

Sources: DragonBones/src/dragonBones/core/DragonBones.ts:27-55, DragonBones/src/dragonBones/animation/BaseTimelineState.ts:163-177

## Summary

The Animation Data Structure in DragonBonesJS is a comprehensive system designed for efficient storage and playback of skeletal animations. It organizes data hierarchically from `DragonBonesData` down to individual timelines and frames, using a binary storage format for performance. The system includes features for frame caching, property animation through typed timelines, and flexible animation control through properties like blending and fading.

This data structure forms the foundation upon which the runtime animation system operates, providing all the necessary information to animate armatures with bones, slots, and constraints over time.

---

# Page: Armature and Bone System

# Armature and Bone System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/animation/Animation.ts
- DragonBones/src/dragonBones/animation/AnimationState.ts
- DragonBones/src/dragonBones/animation/BaseTimelineState.ts
- DragonBones/src/dragonBones/animation/TimelineState.ts
- DragonBones/src/dragonBones/armature/Armature.ts
- DragonBones/src/dragonBones/armature/Bone.ts
- DragonBones/src/dragonBones/armature/Slot.ts
- DragonBones/src/dragonBones/core/DragonBones.ts
- DragonBones/src/dragonBones/factory/BaseFactory.ts
- DragonBones/src/dragonBones/model/AnimationData.ts
- DragonBones/src/dragonBones/model/ArmatureData.ts
- DragonBones/src/dragonBones/model/DragonBonesData.ts
- DragonBones/src/dragonBones/parser/BinaryDataParser.ts
- DragonBones/src/dragonBones/parser/DataParser.ts
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts

</details>



The Armature and Bone System forms the skeletal foundation of DragonBonesJS animations. This system provides the structural framework for skeletal animations, defining how bones are organized, connected, and manipulated to create character movement and deformation.

## Core Components Overview

The skeletal system in DragonBonesJS consists of four primary components that work together:

**Armature and Bone System Core Components**

```mermaid
classDiagram
    class Armature {
        +_animation: Animation
        +_bones: Array~Bone~
        +_slots: Array~Slot~
        +_constraints: Array~Constraint~
        +_armatureData: ArmatureData
        +getBone(name): Bone
        +getSlot(name): Slot
        +advanceTime(passedTime): void
        +_addBone(value): void
        +_addSlot(value): void
        +_sortZOrder(slotIndices, offset): void
    }
    
    class Bone {
        +animationPose: Transform
        +offsetMode: OffsetMode
        +_transformDirty: boolean
        +_childrenTransformDirty: boolean
        +_boneData: BoneData
        +_parent: Bone
        +updateGlobalTransform(): void
        +invalidUpdate(): void
        +_updateAlpha(): void
    }
    
    class Surface {
        +_deformVertices: Array~number~
        +_getGlobalTransformMatrix(x, y): Matrix
        +_updateVertices(): void
    }
    
    class Slot {
        +displayController: string
        +_displayFrames: Array~DisplayFrame~
        +_display: any
        +_childArmature: Armature
        +_slotData: SlotData
        +update(cacheFrameIndex): void
        +_setDisplayIndex(value, isAnimation): void
        +_updateDisplay(): void
        +_updateDisplayData(): void
    }
    
    Armature --> "0..*" Bone: "_bones"
    Armature --> "0..*" Slot: "_slots"
    Bone <|-- Surface
    Bone --> "0..*" Bone: children
    Slot --> "0..1" Armature: "_childArmature"
```

Sources:
- DragonBones/src/dragonBones/armature/Armature.ts:42-181
- DragonBones/src/dragonBones/armature/Bone.ts:43-107
- DragonBones/src/dragonBones/armature/Slot.ts:164-261

## Armature

The `Armature` class is the central component of the skeletal animation system. It serves as a container for bones, slots, and constraints, managing their relationships and coordinating their updates.

**Armature System Architecture**

```mermaid
graph TD
    subgraph "Armature Runtime"
        Armature["Armature"]
        Animation["_animation: Animation"]
        Bones["_bones: Array&lt;Bone&gt;"]
        Slots["_slots: Array&lt;Slot&gt;"]
        Constraints["_constraints: Array&lt;Constraint&gt;"]
        ArmatureData["_armatureData: ArmatureData"]
    end
    
    Armature --> Animation
    Armature --> Bones
    Armature --> Slots
    Armature --> Constraints
    Armature --> ArmatureData
    
    subgraph "External Systems"
        WorldClock["WorldClock"]
        IArmatureProxy["IArmatureProxy"]
        DragonBones["_dragonBones: DragonBones"]
    end
    
    WorldClock --> |"advanceTime(passedTime)"| Armature
    Armature --> |"_proxy.dbUpdate()"| IArmatureProxy
    Armature --> |"bufferEvent()"| DragonBones
```
</old_str>

<old_str>
### Bone Inheritance System

The `BoneData` class defines inheritance flags that control how child bones receive transformations from their parents. These flags are processed in `_updateGlobalTransformMatrix()`:

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `inheritTranslation` | Whether to inherit parent position | Used in parent matrix transformation |
| `inheritRotation` | Whether to inherit parent rotation | Controls rotation addition from parent |
| `inheritScale` | Whether to inherit parent scaling | Affects scale multiplication |
| `inheritReflection` | Whether to inherit parent mirror/flip | Used with flip calculations |

The inheritance logic handles complex cases including:
- **Surface bones**: Use `_getGlobalTransformMatrix()` for deformation-aware transforms
- **Flip handling**: DragonBones coordinate system adjustments via `DragonBones.yDown`
- **Matrix concatenation**: Parent transforms applied via `globalTransformMatrix.concat(parentMatrix)`

Sources:
- [DragonBones/src/dragonBones/armature/Bone.ts:173-303]()
- [DragonBones/src/dragonBones/parser/ObjectDataParser.ts:486-489]()
</old_str>
<new_str>
### Armature Creation and Initialization

Armatures are created via `BaseFactory` using the `buildArmature()` method, which handles the complete setup process including bone and slot creation.

**Armature Factory Creation Process**

```mermaid
sequenceDiagram
    participant Factory as "BaseFactory"
    participant Armature
    participant Animation
    participant Bone
    participant Slot
    
    Factory->>Armature: "init(armatureData, proxy, display, dragonBones)"
    Armature->>Animation: "init(this)"
    Factory->>Factory: "_buildBones(dataPackage, armature)"
    Factory->>Bone: "init(boneData, armature)"
    Bone->>Armature: "_addBone(this)"
    Factory->>Factory: "_buildSlots(dataPackage, armature)"
    Factory->>Slot: "init(slotData, armature, rawDisplay, meshDisplay)"
    Slot->>Armature: "_addSlot(this)"
    Factory-->>Factory: "return armature"
```

The key methods in the creation process:
- `BaseFactory._buildBones()` creates all bones from `ArmatureData.sortedBones`
- `BaseFactory._buildSlots()` creates all slots with their display data
- `Armature.init()` establishes the connection to the animation system
- Each bone and slot calls the respective `_addBone()` and `_addSlot()` methods

Sources:
- [DragonBones/src/dragonBones/armature/Armature.ts:274-291]()
- [DragonBones/src/dragonBones/factory/BaseFactory.ts:168-172]()
- [DragonBones/src/dragonBones/factory/BaseFactory.ts:177-202]()
</old_str>

<old_str>
## Surface

The `Surface` class extends `Bone` to provide mesh deformation capabilities. It creates a deformable grid for complex animations like facial expressions or cloth simulation through the `_getGlobalTransformMatrix(x, y)` method.

**Surface Class Structure**

```mermaid
classDiagram
    class Bone {
        +updateGlobalTransform(): void
        +invalidUpdate(): void
        +_updateGlobalTransformMatrix(isCache): void
    }
    
    class Surface {
        +_bone: Bone
        +_deformVertices: Array~number~
        +_helpMatrix: Matrix
        +_getGlobalTransformMatrix(x, y): Matrix
        +_updateVertices(): void
    }
    
    class SurfaceData {
        +segmentX: number
        +segmentY: number
        +geometry: GeometryData
    }
    
    Bone <|-- Surface
    Surface --> SurfaceData: "_boneData (as SurfaceData)"
    Surface --> Bone: "_bone"
```

Key features of surfaces:
- **Grid-based deformation**: Uses `segmentX` and `segmentY` to create a deformable mesh grid
- **Position-specific transforms**: `_getGlobalTransformMatrix(x, y)` provides transforms for specific mesh positions
- **Vertex management**: `_deformVertices` stores deformation data for mesh animation

Sources:
- [DragonBones/src/dragonBones/parser/ObjectDataParser.ts:501-508]()
</old_str>
<new_str>
## Bone System

The `Bone` class represents transformable joints in the skeletal hierarchy. Each bone maintains transform states and propagates changes to child bones through the `_updateGlobalTransformMatrix()` method.

**Bone Class Structure**

```mermaid
classDiagram
    class Bone {
        +animationPose: Transform
        +offsetMode: OffsetMode
        +_transformDirty: boolean
        +_childrenTransformDirty: boolean
        +_boneData: BoneData
        +_parent: Bone
        +_cachedFrameIndices: Array~number~
        +updateGlobalTransform(): void
        +invalidUpdate(): void
        +_updateAlpha(): void
        +_updateGlobalTransformMatrix(isCache): void
    }
    
    class BoneData {
        +name: string
        +parent: BoneData
        +length: number
        +inheritTranslation: boolean
        +inheritRotation: boolean
        +inheritScale: boolean
        +inheritReflection: boolean
        +type: BoneType
        +transform: Transform
    }
    
    class OffsetMode {
        <<enumeration>>
        None
        Additive
        Override
    }
    
    class BoneType {
        <<enumeration>>
        Bone
        Surface
    }
    
    Bone --> BoneData: "_boneData"
    Bone --> OffsetMode: "offsetMode"
    BoneData --> BoneType: "type"
    Bone --> Bone: "_parent"
```
</old_str>

<old_str>
## Slots

The `Slot` class manages display objects attached to bones. Slots handle display switching, nested armatures, and visual properties through a frame-based display system.

**Slot and DisplayFrame System**

```mermaid
classDiagram
    class Slot {
        +displayController: string
        +_displayFrames: Array~DisplayFrame~
        +_display: any
        +_childArmature: Armature
        +_slotData: SlotData
        +_displayIndex: number
        +_animationDisplayIndex: number
        +update(cacheFrameIndex): void
        +_setDisplayIndex(value, isAnimation): void
        +_updateDisplay(): void
        +_updateDisplayData(): void
        +_updateGlobalTransformMatrix(isCache): void
    }
    
    class DisplayFrame {
        +rawDisplayData: DisplayData
        +displayData: DisplayData
        +textureData: TextureData
        +display: any
        +deformVertices: Array~number~
        +updateDeformVertices(): void
        +getGeometryData(): GeometryData
        +getBoundingBox(): BoundingBoxData
    }
    
    class DisplayType {
        <<enumeration>>
        Image
        Armature
        Mesh
        BoundingBox
        Path
    }
    
    Slot --> "0..*" DisplayFrame: "_displayFrames"
    Slot --> "0..1" Armature: "_childArmature"
    DisplayFrame --> DisplayType: "displayData.type"
```

### Slot Display Management

Slots manage multiple display objects through the `_displayFrames` array:

- **Display switching**: `_setDisplayIndex()` changes the visible display
- **Child armatures**: Nested armatures are handled via `_childArmature` 
- **Deformation support**: `DisplayFrame.deformVertices` stores mesh deformation data
- **Visual properties**: Color transforms, blend modes, and z-ordering

The `displayController` property allows animation states to control which slots are affected by specific animations.

Sources:
- [DragonBones/src/dragonBones/armature/Slot.ts:164-330]()
- [DragonBones/src/dragonBones/armature/Slot.ts:27-139]()
- [DragonBones/src/dragonBones/armature/Slot.ts:598-627]()
- [DragonBones/src/dragonBones/core/DragonBones.ts:74-80]()
</old_str>
<new_str>
### Bone Transformation System

The bone transformation system manages transform inheritance through the `_updateGlobalTransformMatrix()` method. Each bone maintains several transform states that are combined during updates:

- **`global`**: Final computed world transform
- **`origin`**: Base pose from bone data
- **`offset`**: User-applied modifications  
- **`animationPose`**: Current animation values

**Bone Transform Update Process**

```mermaid
flowchart TD
    A["Bone.update(cacheFrameIndex)"] --> B{"`_transformDirty || _childrenTransformDirty?`"}
    B -- Yes --> C["`updateGlobalTransform()`"]
    C --> D["`_updateGlobalTransformMatrix(isCache)`"]
    D --> E["Combine origin + offset + animationPose"]
    E --> F["Apply parent matrix if inherit flags set"]
    F --> G["`_transformDirty = false`"]
    G --> H["Invalidate children transforms"]
    H --> I["Update child bones recursively"]
    B -- No --> J["Skip update"]
    
    subgraph "Transform Combination"
        E
        F
    end
    
    subgraph "Dirty Flag Management"
        G
        H
    end
```

The `offsetMode` property controls how transforms are combined:
- `OffsetMode.Additive`: `global = origin + offset + animationPose`
- `OffsetMode.None`: `global = origin + animationPose` (ignores offset)
- `OffsetMode.Override`: `global = offset` (ignores inheritance)

Sources:
- [DragonBones/src/dragonBones/armature/Bone.ts:109-303]()
- [DragonBones/src/dragonBones/armature/Bone.ts:324-380]()
- [DragonBones/src/dragonBones/core/DragonBones.ts:67-70]()

Key features of the Armature class:

- **Animation Management**: Each armature has an animation instance that controls the playback of animations
- **Bone Management**: Maintains a hierarchy of bones that form the skeleton
- **Slot Management**: Manages slots that display visual elements attached to bones
- **Constraint System**: Handles constraints like IK (Inverse Kinematics) for advanced skeletal control
- **Update Cycle**: Processes animation updates and propagates them through the skeletal hierarchy
- **Event System**: Dispatches events during animation playback

### Armature Creation and Initialization

Armatures are typically created via a factory:

```typescript
// Created via factory
const armatureDisplay = factory.buildArmatureDisplay("armatureName");
const armature = armatureDisplay.armature;
```

The initialization process connects the armature to its data, creates bones and slots, and prepares the animation system:

```mermaid
sequenceDiagram
    participant Factory as BaseFactory
    participant Armature
    participant Bone as Bones
    participant Slot as Slots
    participant Animation
    
    Factory->>Armature: init(armatureData, proxy, display, dragonBones)
    Armature->>Animation: init(armature)
    Factory->>Bone: init(boneData, armature)
    Factory->>Slot: init(slotData, armature, rawDisplay, meshDisplay)
    Bone->>Armature: _addBone(bone)
    Slot->>Armature: _addSlot(slot)
    Factory->>Armature: return armature instance
```

Sources:
- DragonBones/src/dragonBones/armature/Armature.ts:274-291
- DragonBones/src/dragonBones/factory/BaseFactory.ts:168-183
- DragonBones/src/dragonBones/factory/BaseFactory.ts:177-266

## Bone System

Bones are the fundamental building blocks of the skeleton. Each bone represents a transformable joint in the armature and can have child bones to form a hierarchical structure.

```mermaid
classDiagram
    class Bone {
        +offsetMode: OffsetMode
        +name: string
        +global: Transform
        +origin: Transform
        +offset: Transform
        +animationPose: Transform
        +_transformDirty: boolean
        +_childrenTransformDirty: boolean
        +updateGlobalTransform()
        +invalidUpdate()
    }
    
    class BoneData {
        +name: string
        +parent: BoneData
        +length: number
        +inheritTranslation: boolean
        +inheritRotation: boolean
        +inheritScale: boolean
        +inheritReflection: boolean
        +type: BoneType
    }
    
    class Transform {
        +x: number
        +y: number
        +rotation: number
        +skew: number
        +scaleX: number
        +scaleY: number
        +toMatrix(matrix)
        +fromMatrix(matrix)
    }
    
    class BoneType {
        <<enumeration>>
        Bone
        Surface
    }
    
    class OffsetMode {
        <<enumeration>>
        None
        Additive
        Override
    }
    
    Bone --> BoneData: references
    Bone --> Transform: uses for positioning
    BoneData --> BoneType: defines type
    Bone --> OffsetMode: controls transform mode
```

### Bone Transformation System

The bone transformation system handles how bones move and affect their children. Each bone maintains several transform states:

- **Global**: The absolute position in world space
- **Origin**: The base pose from the armature data
- **Offset**: Additional transformations applied to the bone
- **Animation Pose**: Transformations from the current animation

When a bone is transformed, it propagates the changes to its children in a process called "global transform update".

```mermaid
flowchart TD
    A[Parent Bone Updates] --> B{Is _transformDirty?}
    B -- Yes --> C[Update Global Transform]
    C --> D[Matrix Calculation]
    D --> E[Apply Parent Transformations]
    E --> F[Set _transformDirty to false]
    F --> G[Set children's _transformDirty to true]
    G --> H[Update Child Bones]
    B -- No --> I[Skip Update]
    
    subgraph "Global Transform Calculation"
        D
        E
    end
    
    subgraph "Propagation to Children"
        F
        G
        H
    end
```

Sources:
- DragonBones/src/dragonBones/armature/Bone.ts:43-108
- DragonBones/src/dragonBones/armature/Bone.ts:109-269
- DragonBones/src/dragonBones/core/DragonBones.ts:67-70

## Animation Integration

The armature system integrates with timeline-based animation through `AnimationState` and various `TimelineState` subclasses. Each animated property gets its own timeline that targets specific bones or slots.

**Animation Timeline System**

```mermaid
classDiagram
    class Armature {
        +_animation: Animation
        +advanceTime(passedTime): void
    }
    
    class Animation {
        +timeScale: number
        +_animationStates: Array~AnimationState~
        +play(animationName): AnimationState
        +fadeIn(animationName): AnimationState
        +advanceTime(passedTime): void
    }
    
    class AnimationState {
        +name: string
        +timeScale: number
        +_boneTimelines: Array~TimelineState~
        +_slotTimelines: Array~TimelineState~
        +_updateBoneAndSlotTimelines(): void
        +advanceTime(passedTime, cacheFrameRate): void
    }
    
    class TimelineState {
        +target: BaseObject
        +currentTime: number
        +update(passedTime): void
        +blend(isDirty): void
    }
    
    class BoneAllTimelineState {
        +blend(isDirty): void
    }
    
    class SlotDisplayTimelineState {
        +_onArriveAtFrame(): void
    }
    
    Armature --> Animation: "_animation"
    Animation --> "0..*" AnimationState: "_animationStates"
    AnimationState --> "0..*" TimelineState: "_boneTimelines, _slotTimelines"
    TimelineState <|-- BoneAllTimelineState
    TimelineState <|-- SlotDisplayTimelineState
```

### Timeline State Types

The animation system uses specialized timeline classes for different properties:

| Timeline Class | Target | Purpose |
|---------------|--------|---------|
| `BoneAllTimelineState` | Bone | All transform properties (translate, rotate, scale) |
| `BoneTranslateTimelineState` | Bone | Position only |
| `BoneRotateTimelineState` | Bone | Rotation and skew |
| `SlotDisplayTimelineState` | Slot | Display switching |
| `SlotColorTimelineState` | Slot | Color transforms |
| `SurfaceTimelineState` | Surface | Mesh deformation |

During animation updates, timeline states call their `blend()` method to apply values to their targets' `animationPose` properties.

Sources:
- [DragonBones/src/dragonBones/animation/Animation.ts:38-100]()
- [DragonBones/src/dragonBones/animation/AnimationState.ts:369-494]()
- [DragonBones/src/dragonBones/animation/TimelineState.ts:291-355]()
- [DragonBones/src/dragonBones/animation/TimelineState.ts:358-500]()

## Update Cycle

The armature update cycle is coordinated through `Armature.advanceTime()`, which processes animations and propagates transforms through the skeletal hierarchy.

**Armature Update Sequence**

```mermaid
sequenceDiagram
    participant WorldClock
    participant Armature
    participant Animation
    participant Bone
    participant Slot
    
    WorldClock->>Armature: "advanceTime(passedTime)"
    Note over Armature: "_lockUpdate = true"
    Armature->>Animation: "advanceTime(passedTime)"
    Animation-->>Armature: "Timeline states updated"
    
    Note over Armature: "Sort slots if _slotsDirty"
    
    loop "For each bone in _bones"
        Armature->>Bone: "update(_cacheFrameIndex)"
        Bone->>Bone: "updateGlobalTransform()"
        Note over Bone: "_transformDirty = false"
    end
    
    loop "For each slot in _slots"
        Armature->>Slot: "update(_cacheFrameIndex)"
        Slot->>Slot: "_updateDisplayData()"
        Slot->>Slot: "_updateDisplay()"
        Slot->>Slot: "_updateGlobalTransformMatrix(isCache)"
    end
    
    Note over Armature: "_lockUpdate = false"
```

### Update Cycle Details

The `Armature.advanceTime()` method follows this sequence:

1. **Animation Update**: `_animation.advanceTime()` updates all timeline states
2. **Slot Sorting**: If `_slotsDirty`, sorts slots by z-index via `Armature._onSortSlots()`
3. **Alpha Update**: If `_alphaDirty`, propagates alpha values through hierarchy
4. **Bone Updates**: Each bone calls `update(_cacheFrameIndex)` to update transforms
5. **Slot Updates**: Each slot calls `update(_cacheFrameIndex)` to update displays

The `_cacheFrameIndex` is used for frame caching optimizations when `cacheFrameRate > 0`.

Sources:
- [DragonBones/src/dragonBones/armature/Armature.ts:295-350]()
- [DragonBones/src/dragonBones/armature/Armature.ts:314-339]()
- [DragonBones/src/dragonBones/animation/Animation.ts:172-266]()

## Engine Integration

The armature system uses the `IArmatureProxy` interface to integrate with different rendering engines. Each framework provides specific implementations of armature displays and slots.

**Engine Adaptation Pattern**

```mermaid
graph TD
    subgraph "Core DragonBones"
        Armature
        Slot
        IArmatureProxy["IArmatureProxy interface"]
    end
    
    subgraph "Framework Implementations"
        EgretArmatureDisplay["EgretArmatureDisplay"]
        EgretSlot["EgretSlot"]
        PixiArmatureDisplay["PixiArmatureDisplay"] 
        PixiSlot["PixiSlot"]
        PhaserArmatureDisplay["PhaserArmatureDisplay"]
        PhaserSlot["PhaserSlot"]
    end
    
    subgraph "Framework APIs"
        EgretDisplayObject["egret.DisplayObjectContainer"]
        PixiDisplayObject["PIXI.DisplayObject"]
        PhaserGameObject["Phaser.GameObject"]
    end
    
    Armature --> IArmatureProxy: "_proxy"
    IArmatureProxy <|-- EgretArmatureDisplay
    IArmatureProxy <|-- PixiArmatureDisplay 
    IArmatureProxy <|-- PhaserArmatureDisplay
    
    Slot <|-- EgretSlot
    Slot <|-- PixiSlot
    Slot <|-- PhaserSlot
    
    EgretArmatureDisplay --> EgretDisplayObject
    PixiArmatureDisplay --> PixiDisplayObject
    PhaserArmatureDisplay --> PhaserGameObject
```

### Framework Integration Points

Each framework adapter implements:

- **IArmatureProxy methods**: `dbInit()`, `dbUpdate()`, `dbClear()` for armature lifecycle
- **Slot extensions**: Framework-specific rendering methods like `_updateFrame()`, `_updateMesh()`
- **Display management**: Converting DragonBones display objects to framework objects
- **Transform application**: Applying computed transforms to framework display objects

The core `Armature` and `Bone` classes remain unchanged across frameworks, ensuring consistent behavior.

Sources:
- [DragonBones/src/dragonBones/armature/Armature.ts:288-289]()
- [DragonBones/src/dragonBones/armature/Slot.ts:332-348]()

## Armature-Bone Relationship

The relationship between armatures and bones forms a tree structure. The armature serves as the root, with bones branching out in parent-child hierarchies.

```mermaid
graph TD
    Armature[("Armature")] --- Bone1["Root Bone"]
    Bone1 --- Bone2["Child Bone 1"]
    Bone1 --- Bone3["Child Bone 2"]
    Bone2 --- Bone4["Grandchild Bone 1"]
    Bone2 --- Bone5["Grandchild Bone 2"]
    Bone3 --- Bone6["Grandchild Bone 3"]
    
    Bone1 --- Slot1["Slot 1"]
    Bone2 --- Slot2["Slot 2"]
    Bone3 --- Slot3["Slot 3"]
    Bone4 --- Slot4["Slot 4"]

    style Armature fill:#f9f9f9
    style Bone1 fill:#f9f9f9
    style Bone2 fill:#f9f9f9
    style Bone3 fill:#f9f9f9
    style Bone4 fill:#f9f9f9
    style Bone5 fill:#f9f9f9
    style Bone6 fill:#f9f9f9
    style Slot1 fill:#f9f9f9
    style Slot2 fill:#f9f9f9
    style Slot3 fill:#f9f9f9
    style Slot4 fill:#f9f9f9
```

Key aspects of this relationship:

- **Parent-Child Hierarchy**: Bones form a parent-child tree structure
- **Transform Inheritance**: Child bones inherit transformations from their parents based on inheritance flags
- **Slot Attachment**: Slots are attached to bones and move with them
- **Update Propagation**: Updates flow down the hierarchy from parent to children

Sources:
- DragonBones/src/dragonBones/armature/Armature.ts:211-215
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts:332-361

## Animation Integration

The armature and bone system is tightly integrated with the animation system. The animation system uses timelines to animate properties of bones and slots.

```mermaid
classDiagram
    class Armature {
        +animation: Animation
        +advanceTime(passedTime)
    }
    
    class Animation {
        +timeScale: number
        +play(animationName)
        +fadeIn(animationName)
        +advanceTime(passedTime)
    }
    
    class AnimationState {
        +name: string
        +timeScale: number
        +playTimes: number
        +currentTime: number
        +addBoneTimeline(name, timeline)
        +addSlotTimeline(name, timeline)
    }
    
    class TimelineState {
        +playState: number
        +currentTime: number
        +target: BaseObject
        +update(passedTime)
    }
    
    class BoneTimelineState {
        +blend(isDirty)
    }
    
    Armature --> "1" Animation: has
    Animation --> "0..*" AnimationState: manages
    AnimationState --> "0..*" TimelineState: controls
    TimelineState <|-- BoneTimelineState
```

When an animation is played, it creates timeline states for the affected bones and slots. During each update cycle, the timeline states calculate the new transformation values and apply them to the bones and slots.

Sources:
- DragonBones/src/dragonBones/animation/Animation.ts:38-161
- DragonBones/src/dragonBones/animation/AnimationState.ts:38-108
- DragonBones/src/dragonBones/animation/TimelineState.ts:291-354

## Update Cycle

The update cycle is where the armature processes animations and updates the skeleton. This cycle is typically driven by a game loop or animation system.

```mermaid
sequenceDiagram
    participant Game as Game Loop
    participant Armature
    participant Animation
    participant Bone
    participant Slot
    
    Game->>Armature: advanceTime(passedTime)
    Note over Armature: Update starts
    Armature->>Animation: advanceTime(passedTime)
    Animation->>Armature: Return updated states
    
    loop For each bone
        Armature->>Bone: update(cacheFrameIndex)
        Bone->>Bone: updateGlobalTransform()
    end
    
    loop For each slot
        Armature->>Slot: update(cacheFrameIndex)
        Slot->>Slot: updateDisplay()
        Slot->>Slot: updateGlobalTransformMatrix()
    end
    
    Note over Armature: Update complete
```

The update process follows these key steps:

1. The game loop calls `advanceTime()` on the armature
2. The armature updates its animation system
3. Animation timelines compute new transform values for bones and slots
4. Bones update their global transforms in hierarchical order
5. Slots update their displays and transforms
6. The visual representation is updated to reflect the new state

Sources:
- DragonBones/src/dragonBones/armature/Armature.ts:295-313
- DragonBones/src/dragonBones/armature/Armature.ts:340-349
- DragonBones/src/dragonBones/animation/Animation.ts:172-266

## Engine Integration

The armature and bone system is designed to be engine-agnostic, with specific adapters for different rendering engines like Egret, Pixi, Phaser, etc.

```mermaid
graph TD
    subgraph "Core DragonBones"
        Armature[("Armature")]
        Bone["Bone"]
        Slot["Slot"]
    end
    
    subgraph "Engine Integration"
        EgretArmatureDisplay["EgretArmatureDisplay"]
        EgretSlot["EgretSlot"]
        PixiArmatureDisplay["PixiArmatureDisplay"]
        PixiSlot["PixiSlot"]
        PhaserArmatureDisplay["PhaserArmatureDisplay"]
        PhaserSlot["PhaserSlot"]
    end
    
    Armature --> EgretArmatureDisplay & PixiArmatureDisplay & PhaserArmatureDisplay: adapts to
    Slot --> EgretSlot & PixiSlot & PhaserSlot: adapts to
```

Each engine adapter implements the rendering methods specific to that engine, while the core armature and bone system remains consistent across all platforms.

Sources:
- Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:55-108
- Egret/4.x/src/dragonBones/egret/EgretSlot.ts:34-76

## Conclusion

The Armature and Bone System forms the structural foundation of DragonBonesJS animations. It provides a flexible and powerful framework for creating complex skeletal animations with features like:

- Hierarchical bone structure with parent-child relationships
- Transformation systems with inheritance controls
- Integration with animation timelines
- Support for mesh deformation through surfaces
- Slot system for attaching visual elements to bones
- Engine-agnostic design with specific adapters for various rendering engines

This system enables developers to create sophisticated character animations while maintaining performance through optimizations like object pooling, transform caching, and efficient update propagation.

---

# Page: Timeline and Animation States

# Timeline and Animation States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/animation/Animation.ts
- DragonBones/src/dragonBones/animation/AnimationState.ts
- DragonBones/src/dragonBones/animation/BaseTimelineState.ts
- DragonBones/src/dragonBones/animation/TimelineState.ts
- DragonBones/src/dragonBones/armature/Armature.ts
- DragonBones/src/dragonBones/armature/Bone.ts
- DragonBones/src/dragonBones/armature/Slot.ts
- DragonBones/src/dragonBones/core/DragonBones.ts
- DragonBones/src/dragonBones/factory/BaseFactory.ts
- DragonBones/src/dragonBones/model/AnimationData.ts
- DragonBones/src/dragonBones/model/ArmatureData.ts
- DragonBones/src/dragonBones/model/DragonBonesData.ts
- DragonBones/src/dragonBones/parser/BinaryDataParser.ts
- DragonBones/src/dragonBones/parser/DataParser.ts
- DragonBones/src/dragonBones/parser/ObjectDataParser.ts

</details>



This document covers the timeline and animation state system in DragonBones, which manages the playback of skeletal animations through a hierarchical structure of timeline states. This system handles frame interpolation, property animation, and the coordination of multiple animated properties across bones, slots, and constraints.

For information about the animation data structures and parsing, see [Animation Data Structure](#2.1). For details about the armature and bone runtime components, see [Armature and Bone System](#2.2).

## Overview

The timeline and animation state system forms the core of DragonBones' animation playback engine. It operates on a two-level hierarchy: `AnimationState` objects manage high-level animation playback and contain collections of `TimelineState` objects that handle the animation of specific properties like bone transforms, slot colors, and constraint parameters.

```mermaid
graph TB
    subgraph "Animation Playback Layer"
        AS["AnimationState<br/>High-level animation control"]
        ATS["ActionTimelineState<br/>Master timeline"]
    end
    
    subgraph "Property Timeline Layer"
        BTS["BoneAllTimelineState<br/>Bone transforms"]
        SCTS["SlotColorTimelineState<br/>Slot colors"]
        ZDTS["ZOrderTimelineState<br/>Display order"]
        IKTS["IKConstraintTimelineState<br/>IK constraints"]
    end
    
    subgraph "Runtime Components"
        Bone["Bone<br/>Transform target"]
        Slot["Slot<br/>Display target"]
        Constraint["Constraint<br/>IK/Path target"]
    end
    
    AS --> ATS
    AS --> BTS
    AS --> SCTS
    AS --> ZDTS
    AS --> IKTS
    
    BTS --> Bone
    SCTS --> Slot
    IKTS --> Constraint
```

Sources: [DragonBones/src/dragonBones/animation/AnimationState.ts:38-600](), [DragonBones/src/dragonBones/animation/TimelineState.ts:27-265]()

## AnimationState: High-Level Animation Control

The `AnimationState` class manages the playback of a single animation, containing multiple timeline states for different animated properties. It handles animation layering, blending, fade in/out, and playback control.

### Core Properties and Lifecycle

| Property | Type | Purpose |
|----------|------|---------|
| `playTimes` | `number` | Number of times to play (0 = loop) |
| `timeScale` | `number` | Playback speed multiplier |
| `_fadeState` | `number` | Fade state (-1: in, 0: complete, 1: out) |
| `_weightResult` | `number` | Final blending weight |
| `layer` | `number` | Blending layer priority |

```mermaid
stateDiagram-v2
    [*] --> FadeIn: "playConfig()"
    FadeIn --> Playing: "fade complete"
    Playing --> FadeOut: "fadeOut() or auto"
    FadeOut --> Complete: "fade complete"
    Complete --> [*]: "disposed"
    
    Playing --> Playing: "advanceTime()"
    FadeIn --> FadeIn: "advanceTime()"
    FadeOut --> FadeOut: "advanceTime()"
```

Sources: [DragonBones/src/dragonBones/animation/AnimationState.ts:194-335](), [DragonBones/src/dragonBones/animation/AnimationState.ts:671-800]()

### Timeline State Management

The `AnimationState` manages collections of timeline states organized by type:

```mermaid
graph LR
    subgraph "AnimationState Timeline Collections"
        BT["_boneTimelines<br/>Bone transforms"]
        BBT["_boneBlendTimelines<br/>Bone alpha/surface"]
        ST["_slotTimelines<br/>Slot display/color"]
        SBT["_slotBlendTimelines<br/>Slot z-index/alpha"]
        CT["_constraintTimelines<br/>IK/Path constraints"]
        AT["_animationTimelines<br/>Child animations"]
    end
    
    BT --> BoneAllTimelineState
    BBT --> AlphaTimelineState
    ST --> SlotColorTimelineState
    SBT --> SlotZIndexTimelineState
    CT --> IKConstraintTimelineState
    AT --> AnimationTimelineState
```

Sources: [DragonBones/src/dragonBones/animation/AnimationState.ts:229-236](), [DragonBones/src/dragonBones/animation/AnimationState.ts:369-494]()

## TimelineState: Property Animation Engine

The `TimelineState` base class provides the framework for animating specific properties over time. All timeline states inherit from this class and implement property-specific animation logic.

### Core Timeline State Interface

```mermaid
classDiagram
    class TimelineState {
        <<abstract>>
        +dirty: boolean
        +playState: number
        +currentTime: number
        +target: BaseObject
        +_setCurrentTime(passedTime)
        +_onArriveAtFrame()* 
        +_onUpdateFrame()*
        +init(armature, animationState, timelineData)
        +update(passedTime)
    }
    
    class ActionTimelineState {
        +_onCrossFrame(frameIndex)
        +update(passedTime)
    }
    
    class BoneAllTimelineState {
        +_valueCount: 6
        +blend(isDirty)
        +fadeOut()
    }
    
    class SlotColorTimelineState {
        +_current: Array~number~
        +_difference: Array~number~
        +_result: Array~number~
        +update(passedTime)
    }
    
    TimelineState <|-- ActionTimelineState
    TimelineState <|-- BoneAllTimelineState  
    TimelineState <|-- SlotColorTimelineState
```

Sources: [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:27-350](), [DragonBones/src/dragonBones/animation/TimelineState.ts:27-850]()

### Timeline State Types

DragonBones supports multiple specialized timeline state types for different animation properties:

| Timeline State Class | Animated Property | Target Type | Value Count |
|---------------------|------------------|-------------|-------------|
| `ActionTimelineState` | Events/Actions | Armature | N/A |
| `ZOrderTimelineState` | Display Order | Armature | N/A |
| `BoneAllTimelineState` | Full Transform | Bone | 6 (x,y,rot,skew,scX,scY) |
| `BoneTranslateTimelineState` | Translation | Bone | 2 (x,y) |
| `BoneRotateTimelineState` | Rotation | Bone | 2 (rot,skew) |
| `BoneScaleTimelineState` | Scale | Bone | 2 (scX,scY) |
| `SlotDisplayTimelineState` | Display Index | Slot | 1 |
| `SlotColorTimelineState` | Color Transform | Slot | 8 (RGBA multiplier/offset) |
| `AlphaTimelineState` | Alpha | Bone/Slot | 1 |
| `SurfaceTimelineState` | Mesh Deform | Surface | Variable |

Sources: [DragonBones/src/dragonBones/animation/TimelineState.ts:27-1500]()

## Animation Update Lifecycle

The animation system follows a precise update cycle that processes time, evaluates frames, and applies property changes to runtime objects.

### Frame-by-Frame Update Process

```mermaid
sequenceDiagram
    participant WC as "WorldClock"
    participant AS as "AnimationState"
    participant TS as "TimelineState"
    participant Target as "Bone/Slot/Constraint"
    
    WC->>AS: "advanceTime(passedTime)"
    AS->>AS: "calculate blend weights"
    
    loop "for each timeline"
        AS->>TS: "advanceTime(passedTime, cacheFrameRate)"
        TS->>TS: "_setCurrentTime(passedTime)"
        
        alt "frame crossed"
            TS->>TS: "_onArriveAtFrame()"
            TS->>TS: "load frame data"
        end
        
        alt "tweening"
            TS->>TS: "_onUpdateFrame()"
            TS->>TS: "interpolate values"
        end
        
        TS->>TS: "blend(isDirty)"
        TS->>Target: "apply animated values"
    end
```

Sources: [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:92-161](), [DragonBones/src/dragonBones/animation/AnimationState.ts:1062-1150]()

### Time Calculation and Frame Indexing

Timeline states use a sophisticated time calculation system that handles:

- **Play Times**: Loop count and completion detection
- **Time Scale**: Speed adjustment per timeline
- **Time Offset**: Phase shifting for complex animations
- **Frame Indices**: Mapping continuous time to discrete keyframes

```mermaid
graph TD
    PT["passedTime * timeScale + timeOffset"] --> CT["currentTime"]
    CT --> PI["playIndex = floor(currentTime / duration)"]
    CT --> FT["frameTime = currentTime % duration"]
    FT --> FI["frameIndex = frameTime * frameRate"]
    FI --> KF["keyframe lookup"]
    
    KF --> AF["_onArriveAtFrame()"]
    KF --> UF["_onUpdateFrame()"]
```

Sources: [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:92-161](), [DragonBones/src/dragonBones/animation/TimelineState.ts:69-260]()

## Frame Data and Interpolation

Timeline states read animation data from packed binary arrays and perform interpolation between keyframes using various easing curves.

### Binary Data Layout

The animation system uses several packed arrays for efficient data storage:

| Array Type | Content | Element Size |
|------------|---------|--------------|
| `frameArray` | Frame positions and flags | Int16 |
| `frameIntArray` | Integer frame values | Int16 |
| `frameFloatArray` | Float frame values | Float32 |
| `timelineArray` | Timeline metadata | Uint16 |
| `colorArray` | Color values | Int16/Uint16 |

```mermaid
graph LR
    subgraph "Frame Data Access Pattern"
        TO["timelineData.offset"] --> FA["frameArray[frameOffset]"]
        FA --> FP["framePosition"]
        FA --> TV["tweenType"]
        FA --> EC["easingOrCurveSampleCount"]
        
        FVO["frameValueOffset"] --> FIA["frameIntArray[valueOffset]"]
        FVO --> FFA["frameFloatArray[valueOffset]"]
        
        CO["colorOffset"] --> CA["colorArray[colorOffset]"]
    end
```

Sources: [DragonBones/src/dragonBones/animation/TimelineState.ts:667-720](), [DragonBones/src/dragonBones/animation/BaseTimelineState.ts:200-350]()

### Interpolation and Blending

Timeline states implement specialized blending logic for different property types:

```mermaid
graph TD
    subgraph "Bone Transform Blending"
        BTS["BoneAllTimelineState"] --> APT["animationPose.transform"]
        APT --> BW["blendWeight application"]
        BW --> GT["global.transform"]
    end
    
    subgraph "Slot Color Blending"
        SCTS["SlotColorTimelineState"] --> CT["colorTransform"]
        CT --> FP["fadeProgress calculation"]
        FP --> CR["color.result"]
    end
    
    subgraph "Display Index (No Blend)"
        SDTS["SlotDisplayTimelineState"] --> DI["displayIndex"]
        DI --> SD["slot._setDisplayIndex()"]
    end
```

Sources: [DragonBones/src/dragonBones/animation/TimelineState.ts:324-354](), [DragonBones/src/dragonBones/animation/TimelineState.ts:755-810](), [DragonBones/src/dragonBones/animation/TimelineState.ts:641-653]()

## Integration with Armature System

Timeline states work closely with the armature's bone and slot hierarchy to apply animated transformations and maintain proper update order.

### Target Object Relationships

```mermaid
graph TB
    subgraph "Animation Targets"
        BS["BlendState<br/>Blending wrapper"]
        Bone["Bone<br/>Transform object"]
        Slot["Slot<br/>Display object"]
        Constraint["Constraint<br/>IK/Path solver"]
    end
    
    subgraph "Timeline States"
        BATS["BoneAllTimelineState<br/>timeline.target = blendState"]
        SCTS["SlotColorTimelineState<br/>timeline.target = slot"]
        IKTS["IKConstraintTimelineState<br/>timeline.target = constraint"]
    end
    
    BATS --> BS
    BS --> Bone
    SCTS --> Slot
    IKTS --> Constraint
    
    subgraph "Update Flow"
        Bone --> Bone_Update["bone.update()"]
        Slot --> Slot_Update["slot.update()"]
        Constraint --> Constraint_Update["constraint.update()"]
    end
```

Sources: [DragonBones/src/dragonBones/animation/AnimationState.ts:402-458](), [DragonBones/src/dragonBones/animation/TimelineState.ts:324-354](), [DragonBones/src/dragonBones/animation/TimelineState.ts:555-586]()

The timeline and animation state system provides the foundation for DragonBones' skeletal animation capabilities, enabling smooth interpolation between keyframes while maintaining efficient performance through binary data layouts and specialized timeline implementations for different property types.

---

# Page: Constraint System

# Constraint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/armature/Constraint.ts
- DragonBones/src/dragonBones/armature/Surface.ts
- DragonBones/src/dragonBones/model/DisplayData.ts
- Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts
- Egret/4.x/src/dragonBones/egret/EgretSlot.ts

</details>



The Constraint System in DragonBonesJS provides mechanisms for creating complex animations by dynamically calculating bone positions and rotations based on defined rules. This system extends the capabilities of skeletal animation beyond simple keyframe-based animations, enabling more realistic and responsive character movements.

## Overview

The DragonBonesJS constraint system consists of two primary constraint types:

1. **IK Constraints** (Inverse Kinematics): Controls bones to reach towards a target point
2. **Path Constraints**: Forces bones to follow a predefined path

These constraints allow for more advanced animation techniques while reducing the need for manual keyframe animation, resulting in more natural movements with less effort.

Sources: [DragonBones/src/dragonBones/armature/Constraint.ts:1-64]()

## Constraint Architecture

The constraint system is built on a hierarchy of classes that define how constraints behave and interact with the armature.

```mermaid
classDiagram
    BaseObject <|-- Constraint
    Constraint <|-- IKConstraint
    Constraint <|-- PathConstraint
    Constraint --> "1" ConstraintData : "_constraintData"
    Constraint --> "1" Armature : "_armature"
    Constraint --> "1" Bone : "_target"
    Constraint --> "1" Bone : "_root"
    PathConstraint --> "1" Slot : "_pathSlot"
    PathConstraint --> "*" Bone : "_bones"
    
    class BaseObject {
        +returnToPool()
        +_onClear()
    }
    
    class Constraint {
        #_helpMatrix: Matrix
        #_helpTransform: Transform
        #_helpPoint: Point
        +_constraintData: ConstraintData
        #_armature: Armature
        +_target: Bone
        +_root: Bone
        #_bone: Bone
        +init(constraintData, armature): void
        +update(): void
        +invalidUpdate(): void
        +name: string
    }
    
    class IKConstraint {
        +_bendPositive: boolean
        +_weight: number
        -_computeA(): void
        -_computeB(): void
    }
    
    class PathConstraint {
        +dirty: boolean
        +pathOffset: number
        +position: number
        +spacing: number
        +rotateOffset: number
        +rotateMix: number
        +translateMix: number
        -_pathSlot: Slot
        -_bones: Array~Bone~
        -_spaces: Array~number~
        -_positions: Array~number~
        -_curves: Array~number~
        -_boneLengths: Array~number~
        -_pathGlobalVertices: Array~number~
        -_updatePathVertices(): void
        -_computeBezierCurve(): void
        +addCurvePosition(): void
    }
```

Sources: [DragonBones/src/dragonBones/armature/Constraint.ts:27-64](), [DragonBones/src/dragonBones/armature/Constraint.ts:67-90](), [DragonBones/src/dragonBones/armature/Constraint.ts:230-276]()

### Base Constraint Class

All constraints inherit from the abstract `Constraint` class, which provides:

| Property | Type | Description |
|----------|------|-------------|
| `_helpMatrix` | Matrix | Static helper matrix for calculations |
| `_helpTransform` | Transform | Static helper transform object |
| `_helpPoint` | Point | Static helper point for transformations |
| `_constraintData` | ConstraintData | Timeline state data for the constraint |
| `_armature` | Armature | Reference to the owning armature |
| `_target` | Bone | Target bone (used for bone sorting) |
| `_root` | Bone | Root bone (used for bone sorting) |
| `_bone` | Bone | Optional affected bone |

The abstract methods that all constraint implementations must provide:
- `init(constraintData: ConstraintData, armature: Armature): void`
- `update(): void` - Applies the constraint calculations
- `invalidUpdate(): void` - Marks bones for recalculation

Sources: [DragonBones/src/dragonBones/armature/Constraint.ts:27-64]()

## IK Constraint

Inverse Kinematics (IK) constraints calculate bone rotations to make a bone chain reach a target position. This is particularly useful for character limbs that need to interact with the environment, such as feet touching the ground or hands grabbing objects.

```mermaid
graph TD
    subgraph "IK Constraint System"
        Root["Root Bone"] --> Bone1["Bone"]
        Bone1 --> Bone2["End Bone"]
        
        Target["Target"]
        
        IK["IK Constraint"]
        IK -.controls.-> Root
        IK -.controls.-> Bone1
        IK -.reaches for.-> Target
    end

    style Root fill:white
    style Bone1 fill:white
    style Bone2 fill:white
    style Target fill:white
    style IK fill:white
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `_bendPositive` | boolean | Determines the bend direction (true = positive, false = negative) |
| `_weight` | number | Influence of the constraint (0 to 1) |
| `_target` | Bone | Target bone to reach towards |
| `_root` | Bone | The root bone of the IK chain |
| `_bone` | Bone | Optional intermediate bone in a multi-bone IK chain |

### IK Constraint Types

The `IKConstraint` class supports two configurations based on whether `_bone` is null:

1. **Single Bone IK** (`_bone === null`): Uses `_computeA()` method
2. **Two Bone IK** (`_bone !== null`): Uses `_computeB()` method

### Computation Methods

**`_computeA()` - Single Bone IK**
- Calculates rotation for `_root` bone to point toward `_target`
- Uses `Math.atan2()` to determine angle between root and target positions
- Applies `_weight` to blend the constraint effect
- Handles negative scale transformations

**`_computeB()` - Two Bone IK**
- Solves for both `_root` and `_bone` positions using triangle geometry
- Calculates intermediate position using law of cosines
- Uses `_bendPositive` to determine joint bending direction
- Checks parent transformation matrix determinant for coordinate system orientation
- Applies complex mathematical calculations involving bone lengths and positions

The `_computeB()` method handles edge cases where:
- Target is unreachable (too far or too close)
- Bones are collinear
- Parent bone has flipped coordinate system

Sources: [DragonBones/src/dragonBones/armature/Constraint.ts:93-183](), [DragonBones/src/dragonBones/armature/Constraint.ts:206-224]()

## Path Constraint

Path constraints force bones to follow a predefined path, allowing for complex animations such as characters following a curved road or objects moving along a predetermined trajectory.

```mermaid
graph LR
    subgraph "Path Constraint System"
        direction TB
        PathDisplay["Path Display<br>(Defines the path)"]
        
        Bone1["Bone 1"]
        Bone2["Bone 2"]
        Bone3["Bone 3"]
        
        PathConstraint["Path Constraint"]
        
        PathConstraint --controls--> Bone1
        PathConstraint --controls--> Bone2
        PathConstraint --controls--> Bone3
        PathConstraint --follows--> PathDisplay
    end

    style PathDisplay fill:white
    style Bone1 fill:white
    style Bone2 fill:white
    style Bone3 fill:white
    style PathConstraint fill:white
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `position` | number | Position along the path (0-1 for percentage mode) |
| `spacing` | number | Spacing between bones along the path |
| `rotateOffset` | number | Additional rotation offset |
| `rotateMix` | number | Weight of rotation application (0-1) |
| `translateMix` | number | Weight of translation application (0-1) |
| `_pathSlot` | Slot | The slot containing the path data |
| `_bones` | Array<Bone> | The bones constrained to the path |

### Configuration Modes

Path constraints support several different configuration modes:

#### Position Modes (PositionMode enum)
- `Fixed`: Position is in world units
- `Percent`: Position is a percentage of the path length (0-1)

#### Spacing Modes (SpacingMode enum)
- `Length`: Spacing is in world units
- `Fixed`: Fixed spacing between bones
- `Percent`: Spacing is a percentage of the path length

#### Rotate Modes (RotateMode enum)
- `Tangent`: Bones rotate to follow the path tangent
- `Chain`: Only the first bone rotates
- `ChainScale`: First bone rotates and scales based on the path length

### Path Calculation

Path constraints support complex path calculations including:

1. Standard paths defined by vertex points
2. Bezier curves for smooth movements
3. Automatic calculation of tangents for rotation along the path

The system calculates the positions of bones along the path based on the specified position, spacing, and various modes.

Sources: [DragonBones/src/dragonBones/armature/Constraint.ts:227-834]()

## Integration with Animation System

Constraints are integrated into the DragonBonesJS animation system through the armature update cycle, which ensures that constraints are properly applied before rendering.

```mermaid
sequenceDiagram
    participant WorldClock
    participant Armature
    participant Bone
    participant Constraint
    participant Display
    
    WorldClock->>Armature: advanceTime(passedTime)
    Armature->>Bone: updateByConstraint()
    Note over Bone: Update base transforms
    Armature->>Constraint: update()
    Constraint->>Bone: updateGlobalTransform()
    Note over Bone: Apply constraint transforms
    Armature->>Display: update()
    Note over Display: Render the final result
```

### Update Process

1. The `WorldClock` advances time for all registered armatures
2. Each `Armature` updates its bones' base transformations
3. Constraints are updated, modifying the bone transformations
4. The final bone positions are used to update the visual display

This process ensures that constraints are correctly applied before rendering, allowing for dynamic adjustments to animations at runtime.

Sources: [Egret/4.x/out/dragonBones.js:46-72](), [DragonBones/src/dragonBones/armature/Constraint.ts:56-58]()

## Usage and Implementation

Constraints are defined in the armature data and automatically initialized when an armature is created. Each constraint is associated with specific bones and targets, which are resolved during the initialization process.

The typical flow for constraint processing is:

1. **Initialization**: Set up constraints with target and affected bones
2. **Update**: Calculate new bone transformations based on constraints
3. **Application**: Apply calculated transformations to bones
4. **Rendering**: Display the resulting armature

Each constraint updates during the animation frame cycle, ensuring that the constraints are continuously applied as the animation progresses.

Sources: [DragonBones/src/dragonBones/armature/Constraint.ts:185-202](), [DragonBones/src/dragonBones/armature/Constraint.ts:636-668]()

## Conclusion

The Constraint System in DragonBonesJS provides powerful tools for creating more dynamic and complex animations with less manual keyframing. By leveraging IK and Path constraints, animators can achieve natural character movements and complex motion paths, while developers can create responsive interactive animations that adapt to runtime conditions.

These constraints form a key part of the DragonBonesJS animation pipeline, enabling both artistic expression and programmatic control over skeletal animations.

---

# Page: Object Pooling and Performance

# Object Pooling and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/animation/WorldClock.ts
- DragonBones/src/dragonBones/core/BaseObject.ts

</details>



This document covers the performance optimization systems in DragonBones, specifically the object pooling mechanism implemented through `BaseObject` and the centralized time management provided by `WorldClock`. These systems work together to minimize memory allocation overhead and optimize animation update cycles for high-performance skeletal animation rendering.

For information about the animation data structures and timeline systems that utilize these performance optimizations, see [Timeline and Animation States](#2.3).

## BaseObject Pooling System

The `BaseObject` class serves as the foundation for all DragonBones objects and implements a sophisticated object pooling system to reduce garbage collection pressure and improve performance during intensive animation operations.

### Object Pool Architecture

```mermaid
graph TB
    subgraph "BaseObject Static Pool Management"
        POOLS_MAP["_poolsMap<br/>Map<Array<BaseObject>>"]
        MAX_COUNT_MAP["_maxCountMap<br/>Map<number>"]
        DEFAULT_MAX["_defaultMaxCount: 3000"]
    end
    
    subgraph "Object Lifecycle"
        NEW_OBJECT["new ObjectConstructor()"]
        BORROW["borrowObject()<br/>Get from pool"]
        USE["Object in use<br/>_isInPool: false"]
        RETURN["returnToPool()<br/>_onClear() called"]
        POOLED["Object in pool<br/>_isInPool: true"]
    end
    
    subgraph "Pool Operations"
        SET_MAX["setMaxCount()<br/>Configure pool size"]
        CLEAR_POOL["clearPool()<br/>Empty pools"]
        RETURN_OBJECT["_returnObject()<br/>Internal pooling logic"]
    end
    
    POOLS_MAP --> BORROW
    MAX_COUNT_MAP --> RETURN_OBJECT
    DEFAULT_MAX --> RETURN_OBJECT
    
    NEW_OBJECT --> USE
    BORROW --> USE
    USE --> RETURN
    RETURN --> RETURN_OBJECT
    RETURN_OBJECT --> POOLED
    POOLED --> BORROW
    
    SET_MAX --> MAX_COUNT_MAP
    CLEAR_POOL --> POOLS_MAP
```

Sources: [DragonBones/src/dragonBones/core/BaseObject.ts:36-185]()

### Pool Management Implementation

The pooling system uses class-based pools where each object type maintains its own pool. The system tracks pool sizes and enforces maximum limits to prevent excessive memory usage:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Object Creation | `borrowObject<T>()` | Retrieves cached instance or creates new one |
| Object Disposal | `returnToPool()` | Cleans object state and returns to pool |
| Pool Configuration | `setMaxCount()` | Sets maximum cached objects per class |
| Pool Cleanup | `clearPool()` | Empties cached objects for memory management |

The pool implementation includes safety checks to prevent double-pooling and enforces size limits defined in `_maxCountMap` or the default maximum of 3000 objects per pool.

Sources: [DragonBones/src/dragonBones/core/BaseObject.ts:42-57](), [DragonBones/src/dragonBones/core/BaseObject.ts:144-156](), [DragonBones/src/dragonBones/core/BaseObject.ts:76-104]()

## WorldClock Time Management

The `WorldClock` class provides centralized time management for all animation objects, implementing efficient batch updates and time scaling capabilities for performance optimization.

### WorldClock Architecture

```mermaid
graph TB
    subgraph "WorldClock Instance"
        TIME["time: number<br/>Current animation time"]
        TIME_SCALE["timeScale: number<br/>Speed multiplier"]
        SYSTEM_TIME["_systemTime: number<br/>Last update timestamp"]
        ANIMATABLES["_animatebles: Array<IAnimatable>"]
    end
    
    subgraph "IAnimatable Objects"
        ARMATURE1["Armature 1<br/>implements IAnimatable"]
        ARMATURE2["Armature 2<br/>implements IAnimatable"]
        ARMATURE3["Armature 3<br/>implements IAnimatable"]
        NESTED_CLOCK["Nested WorldClock<br/>implements IAnimatable"]
    end
    
    subgraph "Update Cycle"
        ADVANCE_TIME["advanceTime(passedTime)<br/>Central update method"]
        CALCULATE_DELTA["Calculate time delta<br/>Auto or manual"]
        APPLY_SCALE["Apply timeScale<br/>Speed modification"]
        UPDATE_OBJECTS["Update all IAnimatable<br/>Batch processing"]
        COMPACT_ARRAY["Compact _animatebles<br/>Remove null entries"]
    end
    
    ANIMATABLES --> ARMATURE1
    ANIMATABLES --> ARMATURE2
    ANIMATABLES --> ARMATURE3
    ANIMATABLES --> NESTED_CLOCK
    
    ADVANCE_TIME --> CALCULATE_DELTA
    CALCULATE_DELTA --> APPLY_SCALE
    APPLY_SCALE --> UPDATE_OBJECTS
    UPDATE_OBJECTS --> COMPACT_ARRAY
    
    UPDATE_OBJECTS --> ARMATURE1
    UPDATE_OBJECTS --> ARMATURE2
    UPDATE_OBJECTS --> ARMATURE3
    UPDATE_OBJECTS --> NESTED_CLOCK
```

Sources: [DragonBones/src/dragonBones/animation/WorldClock.ts:38-68](), [DragonBones/src/dragonBones/animation/WorldClock.ts:97-155]()

### Time Update Optimization

The `advanceTime()` method implements several performance optimizations:

1. **Automatic Time Calculation**: When `passedTime` is -1, the system automatically calculates the delta from the previous frame
2. **Time Scale Application**: Global speed control without modifying individual animation timers
3. **Array Compaction**: Efficiently removes null entries from the `_animatebles` array during updates to maintain cache performance
4. **Batch Processing**: Updates all registered objects in a single pass

The array compaction algorithm [DragonBones/src/dragonBones/animation/WorldClock.ts:125-154]() uses in-place reorganization to maintain performance while handling object removal without immediately resizing the array.

Sources: [DragonBones/src/dragonBones/animation/WorldClock.ts:97-155]()

## Performance Integration

### Object Lifecycle in Animation Context

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Factory as "BaseFactory"
    participant BaseObject as "BaseObject Pool"
    participant WorldClock as "WorldClock"
    participant Armature as "Armature Objects"
    
    App->>Factory: buildArmature()
    Factory->>BaseObject: borrowObject<Armature>()
    BaseObject-->>Factory: Cached or new instance
    Factory->>WorldClock: add(armature)
    WorldClock->>Armature: Register for updates
    
    loop Animation Updates
        App->>WorldClock: advanceTime(deltaTime)
        WorldClock->>Armature: advanceTime(scaledDelta)
        Armature-->>WorldClock: Animation state updated
    end
    
    App->>Factory: removeArmature()
    Factory->>WorldClock: remove(armature)
    Factory->>Armature: returnToPool()
    Armature->>BaseObject: Pool for reuse
```

Sources: [DragonBones/src/dragonBones/animation/WorldClock.ts:192-196](), [DragonBones/src/dragonBones/animation/WorldClock.ts:210-216](), [DragonBones/src/dragonBones/core/BaseObject.ts:181-184]()

### Performance Characteristics

| System | Optimization | Impact |
|--------|-------------|--------|
| `BaseObject` pooling | Reduces object allocation | Minimizes GC pressure during animation |
| `WorldClock` batching | Single update pass for all objects | Reduces per-frame overhead |
| Array compaction | In-place null removal | Maintains cache locality |
| Time scale caching | Pre-calculated time deltas | Avoids repeated scaling calculations |

The combination of object pooling and centralized time management creates a performance profile suitable for games requiring 60+ FPS animation with multiple skeletal characters.

## Configuration and Best Practices

### Pool Size Management

Configure pool sizes based on expected object usage patterns:

```typescript
// Set maximum cached objects for specific classes
BaseObject.setMaxCount(Armature, 50);        // Limit armature instances
BaseObject.setMaxCount(AnimationState, 200); // Higher limit for animation states

// Set global default for all object types
BaseObject.setMaxCount(null, 1000);
```

### WorldClock Hierarchy

For complex applications, `WorldClock` instances can be nested to create independent time domains:

- Main game clock for normal gameplay
- UI animation clock for interface elements  
- Effect clock for special time-scaled effects (bullet time, slow motion)

Each `WorldClock` can have different `timeScale` values while sharing the same underlying object pools.

Sources: [DragonBones/src/dragonBones/core/BaseObject.ts:76-104](), [DragonBones/src/dragonBones/animation/WorldClock.ts:237-254]()

---

# Page: Engine Integrations

# Engine Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Egret/4.x/src/dragonBones/egret/EgretFactory.ts
- Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts
- Hilo/1.x/README.md
- Hilo/1.x/out/dragonBones.d.ts
- Hilo/1.x/src/dragonBones/hilo/HiloArmatureDisplay.ts
- Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts
- Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts
- Hilo/1.x/tsconfig.json
- Hilo/Demos/README.md
- Phaser/2.x/out/dragonBones.d.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserArmatureDisplay.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserSlot.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserSlotDisplay.ts
- Phaser/2.x/tsconfig.json
- Pixi/4.x/src/dragonBones/pixi/PixiArmatureDisplay.ts
- Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts
- Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts
- Pixi/4.x/src/dragonBones/pixi/PixiTextureAtlasData.ts
- Pixi/4.x/tsconfig.json
- ThreeJS/Current/tsconfig.json

</details>



DragonBones provides integration adapters for multiple JavaScript game engines and rendering frameworks. These integrations enable DragonBones skeletal animations to work seamlessly with each framework's rendering pipeline, display object model, and event systems. The integration layer acts as a bridge between the framework-agnostic DragonBones core and the specific APIs of each target engine.

For information about the core animation system that these integrations wrap, see [Core Animation System](#2). For details about the build tools that generate framework-specific bundles, see [Build System and Tools](#4).

## Integration Architecture

The DragonBones integration system follows a consistent adapter pattern across all supported frameworks. Each integration provides framework-specific implementations of core DragonBones interfaces while maintaining API compatibility.

```mermaid
graph TB
    subgraph "DragonBones Core"
        BF["BaseFactory"]
        S["Slot"]
        IA["IArmatureProxy"]
        TAD["TextureAtlasData"]
    end
    
    subgraph "Egret Integration"
        EF["EgretFactory"]
        ES["EgretSlot"]
        EAD["EgretArmatureDisplay"]
        ETAD["EgretTextureAtlasData"]
    end
    
    subgraph "PixiJS Integration"
        PF["PixiFactory"]
        PS["PixiSlot"]
        PAD["PixiArmatureDisplay"]
        PTAD["PixiTextureAtlasData"]
    end
    
    subgraph "Phaser Integration"
        PhF["PhaserFactory"]
        PhS["PhaserSlot"]
        PhAD["PhaserArmatureDisplay"]
        PhTAD["PhaserTextureAtlasData"]
    end
    
    subgraph "Hilo Integration"
        HF["HiloFactory"]
        HS["HiloSlot"]
        HAD["HiloArmatureDisplay"]
        HTAD["HiloTextureAtlasData"]
    end
    
    BF -.-> EF
    BF -.-> PF
    BF -.-> PhF
    BF -.-> HF
    
    S -.-> ES
    S -.-> PS
    S -.-> PhS
    S -.-> HS
    
    IA -.-> EAD
    IA -.-> PAD
    IA -.-> PhAD
    IA -.-> HAD
    
    TAD -.-> ETAD
    TAD -.-> PTAD
    TAD -.-> PhTAD
    TAD -.-> HTAD
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:39-224](), [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:35-184](), [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:35-199](), [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:35-205]()

## Core Integration Components

Each framework integration implements four primary components that work together to provide complete DragonBones functionality within the target engine.

### Factory Pattern Implementation

The factory system provides a unified interface for creating armatures and managing DragonBones instances across different rendering engines.

```mermaid
graph LR
    subgraph "Factory Responsibilities"
        BDF["buildArmatureDisplay()"]
        BA["buildArmature()"]
        GTD["getTextureDisplay()"]
        BTAD["_buildTextureAtlasData()"]
        BS["_buildSlot()"]
    end
    
    subgraph "Framework Implementations"
        EF["EgretFactory"]
        PF["PixiFactory"] 
        PhF["PhaserFactory"]
        HF["HiloFactory"]
    end
    
    BDF --> EF
    BDF --> PF
    BDF --> PhF
    BDF --> HF
    
    BA --> EF
    BA --> PF
    BA --> PhF
    BA --> HF
    
    GTD --> EF
    GTD --> PF
    GTD --> PhF
    GTD --> HF
```

Each factory extends `BaseFactory` and implements framework-specific object creation:

- **Clock Management**: Integrates with framework timing systems
- **Global Instance**: Provides singleton factory access via static `factory` property
- **Event Management**: Creates framework-compatible event managers
- **Display Creation**: Builds framework-specific armature displays

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:63-69](), [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:51-57](), [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:62-68](), [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:58-64]()

### Slot System Integration

Slots handle the rendering of individual armature components within each framework's display pipeline.

```mermaid
graph TB
    subgraph "Slot Lifecycle"
        UD["_updateDisplay()"]
        UF["_updateFrame()"]
        UT["_updateTransform()"]
        UC["_updateColor()"]
        UBM["_updateBlendMode()"]
    end
    
    subgraph "Framework Display Objects"
        ED["egret.Bitmap / egret.Mesh"]
        PD["PIXI.Sprite / PIXI.mesh.Mesh"]
        PhD["Phaser.Sprite / PhaserSlotDisplay"]
        HD["Hilo.Bitmap"]
    end
    
    UD --> ED
    UD --> PD  
    UD --> PhD
    UD --> HD
    
    UF --> ED
    UF --> PD
    UF --> PhD
    UF --> HD
```

Each slot implementation manages:

- **Display Object Creation**: Framework-specific sprite/mesh objects
- **Transform Updates**: Converting DragonBones transforms to framework transforms
- **Texture Mapping**: Binding texture atlas data to display objects
- **Z-Order Management**: Handling depth sorting within display containers
- **Mesh Support**: Advanced geometry rendering where supported

Sources: [Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts:35-407](), [Phaser/2.x/src/dragonBones/phaser/PhaserSlot.ts:35-244](), [Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts:35-199]()

## Framework-Specific Implementations

### Egret Integration

Egret integration provides comprehensive support including mesh rendering and engine version compatibility.

| Component | Implementation | Key Features |
|-----------|---------------|--------------|
| `EgretFactory` | [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:39]() | Engine version detection, WebGL mesh support |
| `EgretSlot` | Core slot functionality | Bitmap and mesh rendering |
| `EgretArmatureDisplay` | Display container | Event management, debug rendering |
| `EgretTextureAtlasData` | [Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts:35]() | Egret texture management, disposal handling |

**Engine Version Support**: The Egret integration detects engine version compatibility at [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:28]() and provides mesh support detection at [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:87-95]().

**Clock Integration**: Uses Egret's timing system via `egret.startTick()` at [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:81]() for animation updates.

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:39-224](), [Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts:35-149]()

### PixiJS Integration

PixiJS integration offers the most advanced rendering features including full mesh support and version compatibility across PixiJS v3 and v4.

```mermaid
graph LR
    subgraph "PixiJS Display Pipeline"
        PS["PixiSlot"]
        PD["PIXI.Sprite"]
        PM["PIXI.mesh.Mesh"]
        PAD["PixiArmatureDisplay"]
    end
    
    subgraph "Transform Handling"
        UV3["_updateTransformV3()"]
        UV4["_updateTransformV4()"]
    end
    
    PS --> PD
    PS --> PM
    PS --> UV3
    PS --> UV4
    PAD --> PS
```

**Mesh Support**: Advanced geometry rendering with skinned vertex deformation at [Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts:183-352]().

**Version Compatibility**: Automatic detection and handling of PixiJS v3/v4 differences at [Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts:48]().

**Blend Modes**: Comprehensive blend mode mapping at [Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts:104-148]().

Sources: [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:35-184](), [Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts:35-407](), [Pixi/4.x/src/dragonBones/pixi/PixiArmatureDisplay.ts:28-218]()

### Phaser Integration

Phaser integration supports Phaser 2.x with custom slot display implementation and signal-based event handling.

| Feature | Implementation | Notes |
|---------|---------------|-------|
| **Factory Init** | [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:43-51]() | Requires `Phaser.Game` instance |
| **Event System** | [Phaser/2.x/src/dragonBones/phaser/PhaserArmatureDisplay.ts:210-241]() | Uses `Phaser.Signal` |
| **Slot Display** | [Phaser/2.x/src/dragonBones/phaser/PhaserSlotDisplay.ts:37]() | Custom transform handling |
| **Mesh Support** | [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:78-82]() | Not supported |

**Initialization Pattern**: Unlike other integrations, Phaser requires explicit initialization with a game instance via `PhaserFactory.init()`.

**Transform Compatibility**: Custom `PhaserSlotDisplay` extends `Phaser.Image` with skew support at [Phaser/2.x/src/dragonBones/phaser/PhaserSlotDisplay.ts:71-89]().

Sources: [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:35-199](), [Phaser/2.x/src/dragonBones/phaser/PhaserSlot.ts:35-244](), [Phaser/2.x/src/dragonBones/phaser/PhaserSlotDisplay.ts:37-164]()

### Hilo Integration

Hilo integration provides basic 2D rendering support with simplified feature set.

```mermaid
graph TB
    subgraph "Hilo Components"
        HF["HiloFactory"]
        HS["HiloSlot"]
        HAD["HiloArmatureDisplay"]
        HB["Hilo.Bitmap"]
    end
    
    subgraph "Limitations"
        NM["No Mesh Support"]
        NBM["Limited Blend Modes"]
        ST["Simple Transforms"]
    end
    
    HF --> HS
    HS --> HB
    HAD --> HS
    HS --> NM
    HS --> NBM
    HS --> ST
```

**Simplified Feature Set**: 
- No mesh support at [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:78-82]()
- Basic blend mode handling at [Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts:102-104]()
- Manual clock management at [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:42-44]()

**Event System**: Uses Hilo's event system with limited target support at [Hilo/1.x/src/dragonBones/hilo/HiloArmatureDisplay.ts:86-98]().

Sources: [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:35-205](), [Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts:35-199](), [Hilo/1.x/src/dragonBones/hilo/HiloArmatureDisplay.ts:28-132]()

## Build System Integration

Each framework integration uses TypeScript configuration files to compile framework-specific bundles that include the DragonBones core with the appropriate integration layer.

```mermaid
graph TB
    subgraph "Build Inputs"
        CORE["DragonBones Core Sources"]
        EI["Egret Integration"]
        PI["PixiJS Integration"] 
        PhI["Phaser Integration"]
        HI["Hilo Integration"]
    end
    
    subgraph "Build Configs"
        ETC["Egret tsconfig.json"]
        PTC["Pixi tsconfig.json"]
        PhTC["Phaser tsconfig.json"]
        HTC["Hilo tsconfig.json"]
    end
    
    subgraph "Build Outputs"
        EO["Egret/out/dragonBones.js"]
        PO["Pixi/out/dragonBones.js"]
        PhO["Phaser/out/dragonBones.js"]
        HO["Hilo/out/dragonBones.js"]
    end
    
    CORE --> ETC
    EI --> ETC
    ETC --> EO
    
    CORE --> PTC
    PI --> PTC
    PTC --> PO
    
    CORE --> PhTC
    PhI --> PhTC
    PhTC --> PhO
    
    CORE --> HTC
    HI --> HTC
    HTC --> HO
```

**Compilation Strategy**: Each `tsconfig.json` specifies the core DragonBones files followed by framework-specific integration files, producing a single bundled output at [Pixi/4.x/tsconfig.json:16](), [Phaser/2.x/tsconfig.json:16](), [Hilo/1.x/tsconfig.json:15]().

**Shared Core**: All integrations reference the same core DragonBones source files from `../../DragonBones/src/` ensuring consistency across frameworks.

**Output Structure**: Each integration produces a standalone `dragonBones.js` file and corresponding TypeScript declarations in the `out/` directory.

Sources: [Pixi/4.x/tsconfig.json:1-80](), [Phaser/2.x/tsconfig.json:1-82](), [Hilo/1.x/tsconfig.json:1-79](), [ThreeJS/Current/tsconfig.json:1-79]()

---

# Page: Egret Integration

# Egret Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/src/dragonBones/armature/Constraint.ts
- DragonBones/src/dragonBones/armature/Surface.ts
- DragonBones/src/dragonBones/model/DisplayData.ts
- Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts
- Egret/4.x/src/dragonBones/egret/EgretFactory.ts
- Egret/4.x/src/dragonBones/egret/EgretSlot.ts
- Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts
- Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserArmatureDisplay.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserSlotDisplay.ts
- Pixi/4.x/src/dragonBones/pixi/PixiArmatureDisplay.ts
- Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts
- Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts
- Pixi/4.x/src/dragonBones/pixi/PixiTextureAtlasData.ts

</details>



This document covers DragonBones integration with the Egret HTML5 game engine. The Egret integration provides a complete rendering adapter that allows DragonBones skeletal animations to work seamlessly within Egret's display object system.

For information about other framework integrations, see [PixiJS Integration](#3.2), [Phaser Integration](#3.3), and [Cocos Creator Integration](#3.4). For details on the core animation system that all integrations use, see [Core Animation System](#2).

## Architecture Overview

The Egret integration follows the standard DragonBones framework adapter pattern, implementing the required interfaces to bridge between DragonBones core and Egret's rendering system.

### Integration Components

```mermaid
graph TB
    subgraph "DragonBones Core"
        BaseFactory["BaseFactory"]
        Slot["Slot"]
        IArmatureProxy["IArmatureProxy"]
        TextureAtlasData["TextureAtlasData"]
    end
    
    subgraph "Egret Integration"
        EgretFactory["EgretFactory"]
        EgretSlot["EgretSlot"]
        EgretArmatureDisplay["EgretArmatureDisplay"]
        EgretTextureAtlasData["EgretTextureAtlasData"]
        EgretTextureData["EgretTextureData"]
    end
    
    subgraph "Egret Engine"
        DisplayObjectContainer["egret.DisplayObjectContainer"]
        Bitmap["egret.Bitmap"]
        Mesh["egret.Mesh"]
        Texture["egret.Texture"]
        Event["egret.Event"]
    end
    
    BaseFactory -.-> EgretFactory
    Slot -.-> EgretSlot
    IArmatureProxy -.-> EgretArmatureDisplay
    TextureAtlasData -.-> EgretTextureAtlasData
    
    EgretArmatureDisplay --> DisplayObjectContainer
    EgretSlot --> Bitmap
    EgretSlot --> Mesh
    EgretTextureData --> Texture
    EgretArmatureDisplay --> Event
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:39-224](), [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:55-438](), [Egret/4.x/src/dragonBones/egret/EgretSlot.ts:34-609]()

## Factory System

### EgretFactory

The `EgretFactory` class extends `BaseFactory` and serves as the main entry point for creating DragonBones armatures in Egret applications.

```mermaid
graph LR
    EgretFactory["EgretFactory"] --> DragonBones["DragonBones Instance"]
    EgretFactory --> buildArmatureDisplay["buildArmatureDisplay()"]
    EgretFactory --> getTextureDisplay["getTextureDisplay()"]
    buildArmatureDisplay --> EgretArmatureDisplay["EgretArmatureDisplay"]
    getTextureDisplay --> Bitmap["egret.Bitmap"]
    DragonBones --> WorldClock["clock.add()"]
```

Key factory methods:
- `buildArmatureDisplay()` - Creates armatures with automatic clock management
- `getTextureDisplay()` - Creates standalone texture displays
- `_buildTextureAtlasData()` - Handles texture atlas creation
- `_buildSlot()` - Creates `EgretSlot` instances with `egret.Bitmap` and `egret.Mesh`

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:171-180](), [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:195-207](), [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:128-136]()

### Global Factory Instance

```typescript
// Access the global factory
const factory = dragonBones.EgretFactory.factory;

// Create an armature with automatic clock management
const armatureDisplay = factory.buildArmatureDisplay("armatureName", "dragonBonesName");
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:63-69](), [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:171-180]()

## Display System

### EgretArmatureDisplay

The `EgretArmatureDisplay` class implements `IArmatureProxy` and extends `egret.DisplayObjectContainer`, providing the main container for DragonBones armatures.

```mermaid
graph TB
    EgretArmatureDisplay["EgretArmatureDisplay"] --> DisplayObjectContainer["egret.DisplayObjectContainer"]
    EgretArmatureDisplay --> IArmatureProxy["IArmatureProxy"]
    
    subgraph "Core Methods"
        dbInit["dbInit()"]
        dbUpdate["dbUpdate()"]
        dbClear["dbClear()"]
    end
    
    subgraph "Event System"
        dispatchDBEvent["dispatchDBEvent()"]
        addDBEventListener["addDBEventListener()"]
        EgretEvent["EgretEvent"]
    end
    
    subgraph "Rendering Features"
        BatchRendering["Batch Rendering"]
        DebugDraw["Debug Drawing"]
        BoundsCalculation["Bounds Calculation"]
    end
    
    EgretArmatureDisplay --> dbInit
    EgretArmatureDisplay --> dbUpdate
    EgretArmatureDisplay --> dbClear
    EgretArmatureDisplay --> dispatchDBEvent
    EgretArmatureDisplay --> BatchRendering
    EgretArmatureDisplay --> DebugDraw
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:55-438](), [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:35-51]()

### EgretSlot

The `EgretSlot` class handles individual display objects within the armature, supporting both normal textures and mesh rendering.

```mermaid
graph TB
    EgretSlot["EgretSlot"] --> Slot["Slot"]
    
    subgraph "Display Objects"
        rawDisplay["_rawDisplay (egret.Bitmap)"]
        meshDisplay["_meshDisplay (egret.Mesh)"]
        renderDisplay["_renderDisplay"]
    end
    
    subgraph "Rendering Modes"
        BatchMode["Batch Mode"]
        NormalMode["Normal Mode"]
    end
    
    subgraph "Transform Updates"
        updateTransformV4["_updateTransformV4()"]
        updateTransformV5["_updateTransformV5()"]
        identityTransform["_identityTransform()"]
    end
    
    EgretSlot --> rawDisplay
    EgretSlot --> meshDisplay
    EgretSlot --> BatchMode
    EgretSlot --> NormalMode
    EgretSlot --> updateTransformV4
    EgretSlot --> updateTransformV5
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretSlot.ts:34-609](), [Egret/4.x/src/dragonBones/egret/EgretSlot.ts:561-590](), [Egret/4.x/src/dragonBones/egret/EgretSlot.ts:592-607]()

## Performance Optimizations

### Batch Rendering

The Egret integration includes sophisticated batch rendering support for improved performance. When enabled, display objects are rendered through Egret's `GroupNode` system rather than individual display objects.

```mermaid
graph LR
    subgraph "Batch Mode Enabled"
        GroupNode["egret.sys.GroupNode"]
        BitmapNode["egret.sys.BitmapNode"]
        MeshNode["egret.sys.MeshNode"]
        MatrixCache["Matrix Caching"]
    end
    
    subgraph "Normal Mode"
        DisplayObject["egret.DisplayObject"]
        AddChild["addChild()"]
        Transform["Transform Updates"]
    end
    
    _batchEnabled{"_batchEnabled"} --> GroupNode
    _batchEnabled --> DisplayObject
    GroupNode --> BitmapNode
    GroupNode --> MeshNode
    GroupNode --> MatrixCache
```

Key batch rendering features:
- `_batchEnabled` flag controls rendering mode
- `GroupNode.drawData` array manages render nodes
- Matrix operations performed directly on render nodes
- `disableBatch()` method for fallback when needed

Sources: [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:64](), [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:283-314](), [Egret/4.x/src/dragonBones/egret/EgretSlot.ts:117-123]()

### Version Compatibility

The integration handles differences between Egret v4 and v5 through runtime detection and method assignment:

```typescript
// Version detection
export const isV5 = Number(egret.Capabilities.engineVersion.substr(0, 3)) >= 5.1;

// Method assignment based on version
if (isV5) {
    this._updateTransform = this._updateTransformV5;
} else {
    this._updateTransform = this._updateTransformV4;
}
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:28](), [Egret/4.x/src/dragonBones/egret/EgretSlot.ts:63-68]()

## Texture Management

### EgretTextureAtlasData and EgretTextureData

The texture system handles Egret-specific texture creation and management:

```mermaid
graph TB
    EgretTextureAtlasData["EgretTextureAtlasData"] --> TextureAtlasData["TextureAtlasData"]
    EgretTextureData["EgretTextureData"] --> TextureData["TextureData"]
    
    subgraph "Texture Creation"
        renderTexture["renderTexture: egret.Texture"]
        bitmapData["bitmapData: egret.BitmapData"]
        initData["$initData()"]
    end
    
    subgraph "Properties"
        region["region"]
        rotated["rotated"]
        scale["scale"]
    end
    
    EgretTextureAtlasData --> renderTexture
    EgretTextureData --> renderTexture
    renderTexture --> bitmapData
    renderTexture --> initData
    initData --> region
    initData --> rotated
    initData --> scale
```

The texture system automatically handles:
- Texture atlas subdivision
- Rotated texture support
- Scale factor application via `egret.$TextureScaleFactor`
- Memory management with `disposeEnabled` flag

Sources: [Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts:75-126](), [Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts:87-118]()

## Event System Integration

### EgretEvent

DragonBones events are wrapped in `EgretEvent` objects that extend `egret.Event`:

```mermaid
graph LR
    EventObject["dragonBones.EventObject"] --> EgretEvent["EgretEvent"]
    EgretEvent --> egretEvent["egret.Event"]
    EgretEvent --> data["event.data"]
    data --> eventObject["EventObject"]
    
    dispatchDBEvent["dispatchDBEvent()"] --> createEvent["egret.Event.create()"]
    createEvent --> dispatchEvent["super.dispatchEvent()"]
    dispatchEvent --> releaseEvent["egret.Event.release()"]
```

Event handling methods:
- `dispatchDBEvent()` - Dispatches DragonBones events as Egret events
- `addDBEventListener()` - Adds event listeners using Egret's system
- `hasDBEventListener()` - Checks for existing listeners

Sources: [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:35-51](), [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:244-249](), [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:259-267]()

## Debug Features

The integration provides comprehensive debug drawing capabilities including bone visualization and bounding box display:

```mermaid
graph TB
    debugDraw["debugDraw"] --> DebugDrawer["_debugDrawer: egret.Sprite"]
    DebugDrawer --> BoneDrawing["Bone Visualization"]
    DebugDrawer --> BoundingBoxes["Bounding Box Display"]
    
    BoneDrawing --> LineStyle["graphics.lineStyle()"]
    BoneDrawing --> DrawLines["moveTo/lineTo()"]
    BoundingBoxes --> Rectangle["drawRect()"]
    BoundingBoxes --> Ellipse["drawEllipse()"]
    BoundingBoxes --> Polygon["Polygon vertices"]
```

Debug features include:
- Real-time bone structure visualization
- Bounding box rendering for collision detection
- Support for rectangle, ellipse, and polygon bounding boxes
- Dynamic show/hide based on `DragonBones.debugDraw` or instance `debugDraw` flags

Sources: [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:96-223](), [Egret/4.x/src/dragonBones/egret/EgretArmatureDisplay.ts:164-218]()

---

# Page: PixiJS Integration

# PixiJS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Hilo/1.x/README.md
- Hilo/1.x/out/dragonBones.d.ts
- Hilo/1.x/src/dragonBones/hilo/HiloArmatureDisplay.ts
- Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts
- Hilo/1.x/tsconfig.json
- Hilo/Demos/README.md
- Phaser/2.x/out/dragonBones.d.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserSlot.ts
- Phaser/2.x/tsconfig.json
- Pixi/4.x/tsconfig.json
- Pixi/5.x/README.md
- Pixi/5.x/libs/pixi.js-legacy.d.ts
- Pixi/5.x/out/dragonBones.d.ts
- Pixi/5.x/out/dragonBones.js
- Pixi/5.x/out/dragonBones.min.js
- Pixi/5.x/package-lock.json
- Pixi/5.x/package.json
- Pixi/5.x/src/dragonBones/pixi/PixiArmatureDisplay.ts
- Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts
- Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts
- Pixi/5.x/src/dragonBones/pixi/PixiTextureAtlasData.ts
- ThreeJS/Current/tsconfig.json

</details>



This document covers the PixiJS engine integration for DragonBones, which provides a complete adapter layer between the DragonBones core animation system and the PixiJS rendering framework. The integration enables DragonBones skeletal animations to render using PixiJS display objects and participate in the PixiJS scene graph.

For information about other engine integrations, see [Phaser Integration](#3.3), [Cocos Creator Integration](#3.4), and [Multi-Framework Support](#3.5). For core animation concepts, see [Core Animation System](#2).

## Architecture Overview

The PixiJS integration follows the adapter pattern established across all DragonBones engine integrations. It provides PixiJS-specific implementations of the core factory, display, slot, and texture management classes.

```mermaid
graph TB
    subgraph "DragonBones Core"
        BaseFactory["BaseFactory"]
        Slot["Slot"]
        TextureAtlasData["TextureAtlasData"]
        IArmatureProxy["IArmatureProxy"]
    end
    
    subgraph "PixiJS Integration"
        PixiFactory["PixiFactory"]
        PixiSlot["PixiSlot"]
        PixiTextureAtlasData["PixiTextureAtlasData"]
        PixiArmatureDisplay["PixiArmatureDisplay"]
    end
    
    subgraph "PixiJS Engine"
        PIXISprite["PIXI.Sprite"]
        PIXIDisplayObject["PIXI.DisplayObject"]
        PIXITexture["PIXI.Texture"]
        PIXITicker["PIXI.Ticker"]
    end
    
    BaseFactory --> PixiFactory
    Slot --> PixiSlot
    TextureAtlasData --> PixiTextureAtlasData
    IArmatureProxy --> PixiArmatureDisplay
    
    PixiFactory --> PIXIDisplayObject
    PixiSlot --> PIXISprite
    PixiTextureAtlasData --> PIXITexture
    PixiArmatureDisplay --> PIXISprite
    
    PixiFactory --> PIXITicker
```

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:35-212](), [Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts:35-405](), [Pixi/5.x/src/dragonBones/pixi/PixiArmatureDisplay.ts:28-28]()

## Core Integration Classes

### PixiFactory

The `PixiFactory` class serves as the primary entry point for creating DragonBones armatures that render with PixiJS. It extends `BaseFactory` and provides PixiJS-specific object creation methods.

| Method | Purpose | Returns |
|--------|---------|---------|
| `buildArmatureDisplay()` | Creates a complete armature with automatic clock management | `PixiArmatureDisplay` |
| `getTextureDisplay()` | Creates a standalone PixiJS sprite from texture data | `PIXI.Sprite` |
| `factory` (static) | Global singleton factory instance | `PixiFactory` |

The factory integrates with `PIXI.Ticker.shared` for automatic animation updates when `useSharedTicker` is enabled.

```mermaid
graph LR
    PixiFactory --> DragonBones["DragonBones instance"]
    PixiFactory --> PixiArmatureDisplay
    PixiFactory --> PIXITicker["PIXI.Ticker.shared"]
    
    DragonBones --> WorldClock["WorldClock"]
    PIXITicker --> WorldClock
```

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:64-83](), [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:87-99](), [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:165-174]()

### PixiSlot

The `PixiSlot` class handles the rendering of individual bone attachments (images, meshes) using PixiJS display objects. It manages the display pipeline for both normal sprites and mesh geometry.

Key responsibilities:
- **Display Management**: Creates and manages `PIXI.Sprite` and `PIXI.SimpleMesh` objects
- **Transform Updates**: Handles position, rotation, scale, and skew transformations
- **Blend Modes**: Maps DragonBones blend modes to `PIXI.BLEND_MODES`
- **Color Transforms**: Applies tint and alpha modifications
- **Mesh Rendering**: Supports deformable mesh geometry with skinning

```mermaid
graph TB
    PixiSlot --> PIXISprite["PIXI.Sprite (normal textures)"]
    PixiSlot --> PIXISimpleMesh["PIXI.SimpleMesh (geometry)"]
    
    PixiSlot --> updateFrame["_updateFrame()"]
    PixiSlot --> updateMesh["_updateMesh()"]
    PixiSlot --> updateTransform["_updateTransform()"]
    
    updateFrame --> normalDisplay["Normal texture display"]
    updateFrame --> meshDisplay["Mesh geometry display"]
    
    updateMesh --> weightData["Bone weights"]
    updateMesh --> deformVertices["Deform vertices"]
```

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts:160-263](), [Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts:265-350](), [Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts:379-400]()

### PixiArmatureDisplay

The `PixiArmatureDisplay` class serves as the root container for an armature's display hierarchy. It extends `PIXI.Sprite` and implements `IArmatureProxy` to bridge the DragonBones armature system with PixiJS.

Features:
- **Debug Rendering**: Draws bone structures and bounding boxes when debug mode is enabled
- **Event Dispatching**: Implements DragonBones event system using PixiJS event model
- **Container Management**: Acts as the parent container for all slot displays

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiArmatureDisplay.ts:40-55](), [Pixi/5.x/src/dragonBones/pixi/PixiArmatureDisplay.ts:59-144]()

## Object Creation Flow

The PixiJS integration follows a specific creation pattern that instantiates the appropriate PixiJS display objects for each DragonBones component.

```mermaid
sequenceDiagram
    participant User
    participant PixiFactory
    participant PixiArmatureDisplay
    participant PixiSlot
    participant PIXISprite
    
    User->>PixiFactory: buildArmatureDisplay(name)
    PixiFactory->>PixiArmatureDisplay: new PixiArmatureDisplay()
    PixiFactory->>PixiSlot: _buildSlot()
    PixiSlot->>PIXISprite: new PIXI.Sprite()
    PixiSlot->>PIXISprite: new PIXI.SimpleMesh()
    PixiFactory-->>User: PixiArmatureDisplay
```

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:112-122](), [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:124-132]()

## Texture Management

The PixiJS integration provides specialized texture handling through `PixiTextureAtlasData` and `PixiTextureData` classes that wrap PixiJS texture objects.

### Texture Atlas Integration

```mermaid
graph LR
    PIXIBaseTexture["PIXI.BaseTexture"] --> PixiTextureAtlasData
    PixiTextureAtlasData --> PixiTextureData1["PixiTextureData (region 1)"]
    PixiTextureAtlasData --> PixiTextureData2["PixiTextureData (region 2)"]
    PixiTextureAtlasData --> PixiTextureDataN["PixiTextureData (region N)"]
    
    PixiTextureData1 --> PIXITexture1["PIXI.Texture"]
    PixiTextureData2 --> PIXITexture2["PIXI.Texture"]
    PixiTextureDataN --> PIXITextureN["PIXI.Texture"]
```

The texture atlas automatically creates `PIXI.Texture` instances for each texture region when the `renderTexture` property is set.

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiTextureAtlasData.ts:70-96](), [Pixi/5.x/src/dragonBones/pixi/PixiTextureAtlasData.ts:101-117]()

## Animation Integration

The PixiJS integration provides two modes for animation updates:

### Shared Ticker Mode (Default)
When `useSharedTicker` is true, the factory automatically registers with `PIXI.Ticker.shared` for frame updates.

```mermaid
graph LR
    PIXITicker["PIXI.Ticker.shared"] --> clockHandler["_clockHandler()"]
    clockHandler --> DragonBonesInstance["DragonBones.advanceTime()"]
    DragonBonesInstance --> WorldClock["WorldClock"]
    WorldClock --> Armature1["Armature 1"]
    WorldClock --> Armature2["Armature 2"]
    WorldClock --> ArmatureN["Armature N"]
```

### Manual Mode
When `useSharedTicker` is false, applications must manually call `PixiFactory.advanceTime()` each frame.

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:38-47](), [Pixi/5.x/src/dragonBones/pixi/PixiFactory.ts:93-95]()

## Version Compatibility

The PixiSlot implementation includes version-specific transform handling to support both PixiJS v3 and v4+ APIs:

| PixiJS Version | Transform Method | Skew Handling |
|----------------|------------------|---------------|
| v3.x | `_updateTransformV3()` | `transform.skew` |
| v4.x+ | `_updateTransformV4()` | `-transform.skew` |

The appropriate method is selected automatically based on `PIXI.VERSION[0]`.

Sources: [Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts:48-48](), [Pixi/5.x/src/dragonBones/pixi/PixiSlot.ts:356-400]()

## Build Configuration

The PixiJS integration is built using TypeScript with specific configuration for ES5 output and declaration file generation. The build process creates both unminified and minified versions of the runtime.

| Output File | Purpose |
|-------------|---------|
| `dragonBones.js` | Development build with readable code |
| `dragonBones.min.js` | Production build with minification |
| `dragonBones.d.ts` | TypeScript definitions |

Sources: [Pixi/5.x/tsconfig.json:15-16](), [Pixi/5.x/package.json:6-6]()

---

# Page: Phaser Integration

# Phaser Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Phaser/3.x/out/dragonBones.js
- Phaser/3.x/out/dragonBones.min.js
- Phaser/3.x/package-lock.json
- Phaser/3.x/package.json
- Phaser/3.x/src/dragonBones/phaser/Factory.ts
- Phaser/3.x/src/dragonBones/phaser/display/Slot.ts
- Phaser/3.x/src/dragonBones/phaser/display/SlotMesh.ts
- Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesFile.ts
- Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts
- Phaser/3.x/tsconfig.json
- Phaser/Demos/libs/dragonBones/dragonBones.js
- Phaser/Demos/libs/dragonBones/dragonBones.min.js

</details>



This page covers the DragonBones integration with the Phaser 3.x game framework. The integration provides a complete solution for displaying and animating DragonBones skeletal animations within Phaser games, including asset loading, rendering pipeline integration, and game object management.

For information about other framework integrations, see [Multi-Framework Support](#3.5). For core animation concepts, see [Core Animation System](#2).

## Architecture Overview

The Phaser integration follows a plugin-based architecture that extends Phaser's scene system with DragonBones functionality. The integration provides custom file loaders, display objects, and a factory system for creating animated armatures.

```mermaid
graph TB
    subgraph "Phaser Game Framework"
        Scene["Phaser.Scene"]
        LoaderPlugin["Phaser.Loader.LoaderPlugin"]
        DisplayList["Phaser.DisplayList"]
        UpdateList["Phaser.UpdateList"]
        Pipeline["Phaser.Renderer.WebGL"]
    end
    
    subgraph "DragonBones Plugin System"
        DBPlugin["DragonBonesScenePlugin"]
        DBFactory["Factory"]
        DBInstance["DragonBones"]
        EventDispatcher["util.EventDispatcher"]
    end
    
    subgraph "Asset Loading"
        DBFile["DragonBonesFile"]
        FileTypes["plugin.FileTypes"]
        CustomCache["cache.custom.dragonbone"]
    end
    
    subgraph "Display Objects"
        ArmatureDisplay["display.ArmatureDisplay"]
        SlotImage["display.SlotImage"]
        SlotSprite["display.SlotSprite"]
        SlotMesh["display.SlotMesh"]
        Slot["display.Slot"]
    end
    
    subgraph "Rendering Pipeline"
        TextureTintPipeline["pipeline.TextureTintPipeline"]
        SkewComponent["util.SkewComponent"]
        TransformMatrix["util.TransformMatrix"]
    end
    
    Scene --> DBPlugin
    LoaderPlugin --> DBFile
    DBPlugin --> DBFactory
    DBPlugin --> DBInstance
    DBInstance --> EventDispatcher
    
    DBFile --> CustomCache
    DBFactory --> ArmatureDisplay
    ArmatureDisplay --> DisplayList
    ArmatureDisplay --> Slot
    
    Slot --> SlotImage
    Slot --> SlotSprite
    Slot --> SlotMesh
    
    SlotMesh --> TextureTintPipeline
    SlotImage --> SkewComponent
    SlotSprite --> SkewComponent
    
    DBInstance --> UpdateList
```

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:1-118](), [Phaser/3.x/src/dragonBones/phaser/Factory.ts:1-86](), [Phaser/3.x/tsconfig.json:23-86]()

## Plugin System Integration

The DragonBones integration is implemented as a Phaser scene plugin through the `DragonBonesScenePlugin` class. This plugin automatically registers file loaders, game object factories, and manages the DragonBones runtime instance.

### Plugin Registration and Initialization

```mermaid
graph LR
    subgraph "Plugin Lifecycle"
        Constructor["DragonBonesScenePlugin()"]
        Boot["boot()"]
        Start["start()"]
        Update["update()"]
        Shutdown["shutdown()"]
        Destroy["destroy()"]
    end
    
    subgraph "Registration"
        GameObjectReg["registerGameObject()"]
        FileTypeReg["registerFileType()"]
        CustomCache["cache.addCustom()"]
        PipelineReg["renderer.addPipeline()"]
    end
    
    Constructor --> Boot
    Boot --> Start
    Start --> Update
    
    Constructor --> CustomCache
    Constructor --> PipelineReg
    Constructor --> GameObjectReg
    Constructor --> FileTypeReg
    
    GameObjectReg --> CreateDragonBonesHandler["CreateDragonBonesRegisterHandler"]
    GameObjectReg --> CreateArmatureHandler["CreateArmatureRegisterHandler"]
    FileTypeReg --> DragonBoneFileHandler["DragonBoneFileRegisterHandler"]
```

The plugin registers several key components during initialization:

| Component | Purpose | Registration Method |
|-----------|---------|-------------------|
| Custom Cache | Stores parsed DragonBones data | `game.cache.addCustom("dragonbone")` |
| File Loader | Handles multi-file asset loading | `registerFileType("dragonbone")` |
| Game Objects | Factory methods for creating armatures | `registerGameObject("armature")` |
| Render Pipeline | WebGL rendering support | `renderer.addPipeline()` |

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:6-25](), [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:97-116]()

## Asset Loading System

The DragonBones integration provides a specialized multi-file loader that handles the three required asset types: texture atlas image, atlas JSON data, and bone data (JSON or binary).

### DragonBonesFile Multi-File Loader

```mermaid
graph TD
    subgraph "File Loading Process"
        LoadCall["scene.load.dragonbone()"]
        DBFile["DragonBonesFile"]
        MultiFile["Phaser.Loader.MultiFile"]
    end
    
    subgraph "Individual File Types"
        ImageFile["ImageFile<br/>(texture)"]
        JSONFile["JSONFile<br/>(atlas)"]
        BoneFile["JSONFile/BinaryFile<br/>(bone data)"]
    end
    
    subgraph "Cache Storage"
        TextureCache["scene.textures"]
        JSONCache["scene.cache.json"]
        DragonBoneCache["scene.cache.custom.dragonbone"]
    end
    
    LoadCall --> DBFile
    DBFile --> MultiFile
    DBFile --> ImageFile
    DBFile --> JSONFile
    DBFile --> BoneFile
    
    ImageFile --> TextureCache
    JSONFile --> JSONCache
    BoneFile --> DragonBoneCache
```

The `DragonBonesFile` class automatically detects file types based on XHR settings and creates appropriate loaders:

- **Texture File**: PNG/JPG image containing the sprite atlas
- **Atlas File**: JSON describing texture regions and metadata  
- **Bone File**: JSON or binary data containing skeleton and animation data

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesFile.ts:1-92](), [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesFile.ts:21-39]()

## Display Object Hierarchy

The Phaser integration implements a hierarchy of display objects that map DragonBones concepts to Phaser's rendering system.

### Display Class Structure

```mermaid
graph TB
    subgraph "Phaser Base Classes"
        GameObject["Phaser.GameObjects.GameObject"]
        Container["Phaser.GameObjects.Container"]
        Image["Phaser.GameObjects.Image"]
        Sprite["Phaser.GameObjects.Sprite"]
        Mesh["Phaser.GameObjects.Mesh"]
    end
    
    subgraph "DragonBones Display Classes"
        ArmatureDisplay["display.ArmatureDisplay"]
        DisplayContainer["display.DisplayContainer"]
        SlotImage["display.SlotImage"]
        SlotSprite["display.SlotSprite"]
        SlotMesh["display.SlotMesh"]
    end
    
    subgraph "DragonBones Core"
        IArmatureProxy["IArmatureProxy"]
        Armature["Armature"]
        Slot["display.Slot"]
    end
    
    Container --> DisplayContainer
    Container --> ArmatureDisplay
    Image --> SlotImage
    Sprite --> SlotSprite
    Mesh --> SlotMesh
    
    ArmatureDisplay --> IArmatureProxy
    ArmatureDisplay --> Armature
    
    SlotImage --> Slot
    SlotSprite --> Slot
    SlotMesh --> Slot
    
    DisplayContainer --> Slot
```

### Slot Rendering Responsibilities

The `Slot` class serves as the bridge between DragonBones animation data and Phaser display objects:

| Method | Purpose | Phaser Integration |
|--------|---------|-------------------|
| `_updateTransform()` | Apply bone transformations | Sets position, rotation, scale on display object |
| `_updateColor()` | Apply color transforms | Uses `setAlpha()` and `setTint()` |
| `_updateBlendMode()` | Set blend modes | Maps to `Phaser.BlendModes` |
| `_updateFrame()` | Update texture/mesh data | Sets texture frame or mesh geometry |
| `_updateZOrder()` | Manage display depth | Uses `setDepth()` for z-ordering |

Sources: [Phaser/3.x/src/dragonBones/phaser/display/Slot.ts:1-323](), [Phaser/3.x/src/dragonBones/phaser/display/Slot.ts:303-321]()

## Factory Pattern and Object Creation

The `Factory` class extends `BaseFactory` to provide Phaser-specific object creation and management.

### Factory Creation Flow

```mermaid
graph TD
    subgraph "Factory Methods"
        BuildArmatureDisplay["buildArmatureDisplay()"]
        BuildDragonBonesData["buildDragonBonesData()"]
        BuildArmature["_buildArmature()"]
        BuildSlot["_buildSlot()"]
        BuildTextureAtlas["_buildTextureAtlasData()"]
    end
    
    subgraph "Data Processing"
        ParseDragonBonesData["parseDragonBonesData()"]
        ParseTextureAtlasData["parseTextureAtlasData()"]
        CacheAccess["scene.cache.custom.dragonbone"]
    end
    
    subgraph "Object Creation"
        ArmatureDisplay["new display.ArmatureDisplay()"]
        SlotPlaceholder["createSlotDisplayPlaceholder()"]
        MeshPlaceholder["createMeshDisplayPlaceholder()"]
    end
    
    BuildArmatureDisplay --> BuildDragonBonesData
    BuildDragonBonesData --> CacheAccess
    BuildDragonBonesData --> ParseDragonBonesData
    BuildDragonBonesData --> ParseTextureAtlasData
    
    BuildArmatureDisplay --> BuildArmature
    BuildArmature --> ArmatureDisplay
    BuildArmature --> BuildSlot
    BuildSlot --> SlotPlaceholder
    BuildSlot --> MeshPlaceholder
```

The factory handles several key responsibilities:

1. **Data Retrieval**: Accesses cached bone and texture data from Phaser's cache system
2. **Parsing**: Converts raw JSON/binary data into DragonBones data structures
3. **Object Creation**: Instantiates Phaser-compatible display objects
4. **Texture Management**: Links texture atlases with Phaser's texture system

Sources: [Phaser/3.x/src/dragonBones/phaser/Factory.ts:25-55](), [Phaser/3.x/src/dragonBones/phaser/Factory.ts:57-73]()

## Rendering Pipeline Integration

The Phaser integration includes custom rendering pipeline support for advanced features like mesh deformation and skew transforms.

### Custom Pipeline Components

```mermaid
graph LR
    subgraph "Rendering Pipeline"
        TextureTintPipeline["pipeline.TextureTintPipeline"]
        SkewComponent["util.SkewComponent"]
        TransformMatrix["util.TransformMatrix"]
        EventDispatcher["util.EventDispatcher"]
    end
    
    subgraph "Phaser Renderer"
        WebGLRenderer["Phaser.Renderer.WebGL"]
        GameObject["Phaser.GameObject"]
        Pipeline["Phaser.Renderer.WebGL.Pipeline"]
    end
    
    subgraph "DragonBones Objects"
        SlotMesh["display.SlotMesh"]
        SlotImage["display.SlotImage"]
        SlotSprite["display.SlotSprite"]
    end
    
    WebGLRenderer --> TextureTintPipeline
    TextureTintPipeline --> Pipeline
    
    SlotMesh --> TextureTintPipeline
    SlotImage --> SkewComponent
    SlotSprite --> SkewComponent
    
    SkewComponent --> TransformMatrix
    GameObject --> SkewComponent
```

### Mesh Rendering

The `SlotMesh` class provides specialized support for deformable mesh animations:

- **Vertex Management**: Maintains separate `fakeVertices`, `fakeUvs`, and `fakeIndices` arrays
- **Pipeline Integration**: Uses `PhaserTextureTintPipeline` for WebGL rendering
- **Dynamic Updates**: Reconstructs vertex arrays during animation updates

Sources: [Phaser/3.x/src/dragonBones/phaser/display/SlotMesh.ts:1-48](), [Phaser/3.x/src/dragonBones/phaser/display/Slot.ts:215-301]()

## Usage Patterns

### Basic Armature Creation

The plugin provides convenient factory methods accessible through the scene:

```typescript
// Create armature through scene plugin
const armature = this.scene.dragonbone.createArmature(
    "armatureName", 
    "dragonBonesName", 
    "skinName", 
    "atlasTextureName"
);

// Armature is automatically added to display list and update clock
```

### Asset Loading

```typescript
// Load DragonBones assets
this.load.dragonbone(
    "character",           // key
    "character.png",       // texture URL
    "character.json",      // atlas URL  
    "character_ske.json"   // bone data URL
);
```

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:27-34](), [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:101-103]()

# Phaser Integration

This page covers the DragonBones integration with the Phaser 3.x game framework. The integration provides a complete solution for displaying and animating DragonBones skeletal animations within Phaser games, including asset loading, rendering pipeline integration, and game object management.

For information about other framework integrations, see [Multi-Framework Support](#3.5). For core animation concepts, see [Core Animation System](#2).

## Architecture Overview

The Phaser integration follows a plugin-based architecture that extends Phaser's scene system with DragonBones functionality. The integration provides custom file loaders, display objects, and a factory system for creating animated armatures.

```mermaid
graph TB
    subgraph "Phaser Game Framework"
        Scene["Phaser.Scene"]
        LoaderPlugin["Phaser.Loader.LoaderPlugin"]
        DisplayList["Phaser.DisplayList"]
        UpdateList["Phaser.UpdateList"]
        Pipeline["Phaser.Renderer.WebGL"]
    end
    
    subgraph "DragonBones Plugin System"
        DBPlugin["DragonBonesScenePlugin"]
        DBFactory["Factory"]
        DBInstance["DragonBones"]
        EventDispatcher["util.EventDispatcher"]
    end
    
    subgraph "Asset Loading"
        DBFile["DragonBonesFile"]
        FileTypes["plugin.FileTypes"]
        CustomCache["cache.custom.dragonbone"]
    end
    
    subgraph "Display Objects"
        ArmatureDisplay["display.ArmatureDisplay"]
        SlotImage["display.SlotImage"]
        SlotSprite["display.SlotSprite"]
        SlotMesh["display.SlotMesh"]
        Slot["display.Slot"]
    end
    
    subgraph "Rendering Pipeline"
        TextureTintPipeline["pipeline.TextureTintPipeline"]
        SkewComponent["util.SkewComponent"]
        TransformMatrix["util.TransformMatrix"]
    end
    
    Scene --> DBPlugin
    LoaderPlugin --> DBFile
    DBPlugin --> DBFactory
    DBPlugin --> DBInstance
    DBInstance --> EventDispatcher
    
    DBFile --> CustomCache
    DBFactory --> ArmatureDisplay
    ArmatureDisplay --> DisplayList
    ArmatureDisplay --> Slot
    
    Slot --> SlotImage
    Slot --> SlotSprite
    Slot --> SlotMesh
    
    SlotMesh --> TextureTintPipeline
    SlotImage --> SkewComponent
    SlotSprite --> SkewComponent
    
    DBInstance --> UpdateList
```

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:1-118](), [Phaser/3.x/src/dragonBones/phaser/Factory.ts:1-86](), [Phaser/3.x/tsconfig.json:23-86]()

## Plugin System Integration

The DragonBones integration is implemented as a Phaser scene plugin through the `DragonBonesScenePlugin` class. This plugin automatically registers file loaders, game object factories, and manages the DragonBones runtime instance.

### Plugin Registration and Initialization

```mermaid
graph LR
    subgraph "Plugin Lifecycle"
        Constructor["DragonBonesScenePlugin()"]
        Boot["boot()"]
        Start["start()"]
        Update["update()"]
        Shutdown["shutdown()"]
        Destroy["destroy()"]
    end
    
    subgraph "Registration"
        GameObjectReg["registerGameObject()"]
        FileTypeReg["registerFileType()"]
        CustomCache["cache.addCustom()"]
        PipelineReg["renderer.addPipeline()"]
    end
    
    Constructor --> Boot
    Boot --> Start
    Start --> Update
    
    Constructor --> CustomCache
    Constructor --> PipelineReg
    Constructor --> GameObjectReg
    Constructor --> FileTypeReg
    
    GameObjectReg --> CreateDragonBonesHandler["CreateDragonBonesRegisterHandler"]
    GameObjectReg --> CreateArmatureHandler["CreateArmatureRegisterHandler"]
    FileTypeReg --> DragonBoneFileHandler["DragonBoneFileRegisterHandler"]
```

The plugin registers several key components during initialization:

| Component | Purpose | Registration Method |
|-----------|---------|-------------------|
| Custom Cache | Stores parsed DragonBones data | `game.cache.addCustom("dragonbone")` |
| File Loader | Handles multi-file asset loading | `registerFileType("dragonbone")` |
| Game Objects | Factory methods for creating armatures | `registerGameObject("armature")` |
| Render Pipeline | WebGL rendering support | `renderer.addPipeline()` |

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:6-25](), [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:97-116]()

## Asset Loading System

The DragonBones integration provides a specialized multi-file loader that handles the three required asset types: texture atlas image, atlas JSON data, and bone data (JSON or binary).

### DragonBonesFile Multi-File Loader

```mermaid
graph TD
    subgraph "File Loading Process"
        LoadCall["scene.load.dragonbone()"]
        DBFile["DragonBonesFile"]
        MultiFile["Phaser.Loader.MultiFile"]
    end
    
    subgraph "Individual File Types"
        ImageFile["ImageFile<br/>(texture)"]
        JSONFile["JSONFile<br/>(atlas)"]
        BoneFile["JSONFile/BinaryFile<br/>(bone data)"]
    end
    
    subgraph "Cache Storage"
        TextureCache["scene.textures"]
        JSONCache["scene.cache.json"]
        DragonBoneCache["scene.cache.custom.dragonbone"]
    end
    
    LoadCall --> DBFile
    DBFile --> MultiFile
    DBFile --> ImageFile
    DBFile --> JSONFile
    DBFile --> BoneFile
    
    ImageFile --> TextureCache
    JSONFile --> JSONCache
    BoneFile --> DragonBoneCache
```

The `DragonBonesFile` class automatically detects file types based on XHR settings and creates appropriate loaders:

- **Texture File**: PNG/JPG image containing the sprite atlas
- **Atlas File**: JSON describing texture regions and metadata  
- **Bone File**: JSON or binary data containing skeleton and animation data

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesFile.ts:1-92](), [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesFile.ts:21-39]()

## Display Object Hierarchy

The Phaser integration implements a hierarchy of display objects that map DragonBones concepts to Phaser's rendering system.

### Display Class Structure

```mermaid
graph TB
    subgraph "Phaser Base Classes"
        GameObject["Phaser.GameObjects.GameObject"]
        Container["Phaser.GameObjects.Container"]
        Image["Phaser.GameObjects.Image"]
        Sprite["Phaser.GameObjects.Sprite"]
        Mesh["Phaser.GameObjects.Mesh"]
    end
    
    subgraph "DragonBones Display Classes"
        ArmatureDisplay["display.ArmatureDisplay"]
        DisplayContainer["display.DisplayContainer"]
        SlotImage["display.SlotImage"]
        SlotSprite["display.SlotSprite"]
        SlotMesh["display.SlotMesh"]
    end
    
    subgraph "DragonBones Core"
        IArmatureProxy["IArmatureProxy"]
        Armature["Armature"]
        Slot["display.Slot"]
    end
    
    Container --> DisplayContainer
    Container --> ArmatureDisplay
    Image --> SlotImage
    Sprite --> SlotSprite
    Mesh --> SlotMesh
    
    ArmatureDisplay --> IArmatureProxy
    ArmatureDisplay --> Armature
    
    SlotImage --> Slot
    SlotSprite --> Slot
    SlotMesh --> Slot
    
    DisplayContainer --> Slot
```

### Slot Rendering Responsibilities

The `Slot` class serves as the bridge between DragonBones animation data and Phaser display objects:

| Method | Purpose | Phaser Integration |
|--------|---------|-------------------|
| `_updateTransform()` | Apply bone transformations | Sets position, rotation, scale on display object |
| `_updateColor()` | Apply color transforms | Uses `setAlpha()` and `setTint()` |
| `_updateBlendMode()` | Set blend modes | Maps to `Phaser.BlendModes` |
| `_updateFrame()` | Update texture/mesh data | Sets texture frame or mesh geometry |
| `_updateZOrder()` | Manage display depth | Uses `setDepth()` for z-ordering |

Sources: [Phaser/3.x/src/dragonBones/phaser/display/Slot.ts:1-323](), [Phaser/3.x/src/dragonBones/phaser/display/Slot.ts:303-321]()

## Factory Pattern and Object Creation

The `Factory` class extends `BaseFactory` to provide Phaser-specific object creation and management.

### Factory Creation Flow

```mermaid
graph TD
    subgraph "Factory Methods"
        BuildArmatureDisplay["buildArmatureDisplay()"]
        BuildDragonBonesData["buildDragonBonesData()"]
        BuildArmature["_buildArmature()"]
        BuildSlot["_buildSlot()"]
        BuildTextureAtlas["_buildTextureAtlasData()"]
    end
    
    subgraph "Data Processing"
        ParseDragonBonesData["parseDragonBonesData()"]
        ParseTextureAtlasData["parseTextureAtlasData()"]
        CacheAccess["scene.cache.custom.dragonbone"]
    end
    
    subgraph "Object Creation"
        ArmatureDisplay["new display.ArmatureDisplay()"]
        SlotPlaceholder["createSlotDisplayPlaceholder()"]
        MeshPlaceholder["createMeshDisplayPlaceholder()"]
    end
    
    BuildArmatureDisplay --> BuildDragonBonesData
    BuildDragonBonesData --> CacheAccess
    BuildDragonBonesData --> ParseDragonBonesData
    BuildDragonBonesData --> ParseTextureAtlasData
    
    BuildArmatureDisplay --> BuildArmature
    BuildArmature --> ArmatureDisplay
    BuildArmature --> BuildSlot
    BuildSlot --> SlotPlaceholder
    BuildSlot --> MeshPlaceholder
```

The factory handles several key responsibilities:

1. **Data Retrieval**: Accesses cached bone and texture data from Phaser's cache system
2. **Parsing**: Converts raw JSON/binary data into DragonBones data structures
3. **Object Creation**: Instantiates Phaser-compatible display objects
4. **Texture Management**: Links texture atlases with Phaser's texture system

Sources: [Phaser/3.x/src/dragonBones/phaser/Factory.ts:25-55](), [Phaser/3.x/src/dragonBones/phaser/Factory.ts:57-73]()

## Rendering Pipeline Integration

The Phaser integration includes custom rendering pipeline support for advanced features like mesh deformation and skew transforms.

### Custom Pipeline Components

```mermaid
graph LR
    subgraph "Rendering Pipeline"
        TextureTintPipeline["pipeline.TextureTintPipeline"]
        SkewComponent["util.SkewComponent"]
        TransformMatrix["util.TransformMatrix"]
        EventDispatcher["util.EventDispatcher"]
    end
    
    subgraph "Phaser Renderer"
        WebGLRenderer["Phaser.Renderer.WebGL"]
        GameObject["Phaser.GameObject"]
        Pipeline["Phaser.Renderer.WebGL.Pipeline"]
    end
    
    subgraph "DragonBones Objects"
        SlotMesh["display.SlotMesh"]
        SlotImage["display.SlotImage"]
        SlotSprite["display.SlotSprite"]
    end
    
    WebGLRenderer --> TextureTintPipeline
    TextureTintPipeline --> Pipeline
    
    SlotMesh --> TextureTintPipeline
    SlotImage --> SkewComponent
    SlotSprite --> SkewComponent
    
    SkewComponent --> TransformMatrix
    GameObject --> SkewComponent
```

### Mesh Rendering

The `SlotMesh` class provides specialized support for deformable mesh animations:

- **Vertex Management**: Maintains separate `fakeVertices`, `fakeUvs`, and `fakeIndices` arrays
- **Pipeline Integration**: Uses `PhaserTextureTintPipeline` for WebGL rendering
- **Dynamic Updates**: Reconstructs vertex arrays during animation updates

Sources: [Phaser/3.x/src/dragonBones/phaser/display/SlotMesh.ts:1-48](), [Phaser/3.x/src/dragonBones/phaser/display/Slot.ts:215-301]()

## Usage Patterns

### Basic Armature Creation

The plugin provides convenient factory methods accessible through the scene:

```typescript
// Create armature through scene plugin
const armature = this.scene.dragonbone.createArmature(
    "armatureName", 
    "dragonBonesName", 
    "skinName", 
    "atlasTextureName"
);

// Armature is automatically added to display list and update clock
```

### Asset Loading

```typescript
// Load DragonBones assets
this.load.dragonbone(
    "character",           // key
    "character.png",       // texture URL
    "character.json",      // atlas URL  
    "character_ske.json"   // bone data URL
);
```

Sources: [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:27-34](), [Phaser/3.x/src/dragonBones/phaser/plugin/DragonBonesPlugin.ts:101-103]()

---

# Page: Cocos Creator Integration

# Cocos Creator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cocos/1.x/README.md
- Cocos/1.x/out/dragonBones.d.ts
- Cocos/1.x/out/dragonBones.js
- Cocos/1.x/out/dragonBones.min.js
- Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts
- Cocos/1.x/src/dragonBones/cocos/CocosAsset.ts
- Cocos/1.x/src/dragonBones/cocos/CocosFactory.ts
- Cocos/1.x/src/dragonBones/cocos/CocosSlot.ts
- Cocos/Demos/.gitignore
- Cocos/Demos/README.md
- Cocos/Demos/assets/Script/DragHelper.ts
- Cocos/Demos/assets/Script/EyeTracking.ts
- Cocos/Demos/assets/Script/InverseKinematics.ts
- Cocos/Demos/assets/Script/MultiTextureAltas.ts

</details>



This document details how to integrate and use DragonBonesJS with Cocos Creator game engine. The Cocos Creator integration module provides specialized implementations of the core DragonBones interfaces, making it possible to create and animate skeletal animations within Cocos Creator projects. For information about the core animation system that powers these integrations, see [Core Animation System](#2).

## Architecture Overview

The DragonBonesJS Cocos Creator integration establishes a bridge between the core DragonBones animation system and the Cocos Creator engine through specialized classes and components.

```mermaid
graph TD
    subgraph "DragonBones Core System"
        BaseObject["BaseObject"]
        BaseFactory["BaseFactory"]
        Armature["Armature"]
        Slot["Slot"]
        Animation["Animation"]
        WorldClock["WorldClock"]
        EventDispatcher["EventDispatcher"]
    end

    subgraph "Cocos Integration Layer"
        CocosFactory["CocosFactory"]
        CocosArmatureComponent["CocosArmatureComponent"]
        CocosSlot["CocosSlot"]
        CocosTextureAtlasData["CocosTextureAtlasData"]
        DragonBonesAsset["DragonBonesAsset"]
    end

    subgraph "Cocos Creator Engine"
        CCNode["cc.Node"]
        CCComponent["cc.Component"]
        CCSprite["cc.Sprite"]
        CCAsset["cc.Asset"]
        CCEventTarget["cc.EventTarget"]
    end

    BaseFactory --> CocosFactory
    Slot --> CocosSlot
    BaseObject --> DragonBonesAsset
    CCComponent --> CocosArmatureComponent
    CCAsset --> DragonBonesAsset
    
    CocosFactory --> CocosArmatureComponent
    CocosFactory --> CocosSlot
    CocosFactory --> CocosTextureAtlasData
    
    CocosArmatureComponent --> Armature
    CocosArmatureComponent --> CCNode
    CocosArmatureComponent --> Animation
    
    CocosSlot --> CCSprite
    WorldClock --> Armature
    EventDispatcher --> CCEventTarget
```

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosFactory.ts](), [Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts](), [Cocos/1.x/src/dragonBones/cocos/CocosSlot.ts](), [Cocos/1.x/src/dragonBones/cocos/CocosAsset.ts]()

## Key Components

The Cocos Creator integration consists of several key components that work together to provide a seamless experience:

### Component Relationships

```mermaid
classDiagram
    class BaseFactory {
        +parseDragonBonesData()
        +parseTextureAtlasData()
        +buildArmature()
    }
    
    class CocosFactory {
        -_dragonBonesInstance: DragonBones
        +factory: CocosFactory
        +buildArmatureComponent()
        +getTextureDisplay()
        +soundEventManager
    }
    
    class CCComponent {
        +node: cc.Node
        +update()
    }
    
    class CocosArmatureComponent {
        +_armature: Armature
        +animation: Animation
        +dbInit()
        +dbClear()
        +dbUpdate()
        +dispatchDBEvent()
    }
    
    class Slot {
        #_display: any
        #_childArmature: Armature
        +displayIndex: number
    }
    
    class CocosSlot {
        -_renderDisplay: cc.Node
        #_updateBlendMode()
        #_updateColor()
        #_updateFrame()
        #_updateMesh()
    }
    
    class CCAsset {
        +uuid: string
    }
    
    class DragonBonesAsset {
        +dragonBonesData: string
        +textureAtlases: string[]
        +textures: cc.Texture2D[]
    }
    
    BaseFactory <|-- CocosFactory
    CCComponent <|-- CocosArmatureComponent
    Slot <|-- CocosSlot
    CCAsset <|-- DragonBonesAsset
```

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosFactory.ts](), [Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts](), [Cocos/1.x/src/dragonBones/cocos/CocosSlot.ts](), [Cocos/1.x/src/dragonBones/cocos/CocosAsset.ts]()

### CocosFactory

The `CocosFactory` class is the entry point for creating DragonBones objects in Cocos Creator. It extends the core `BaseFactory` class and provides methods for parsing DragonBones data, creating armatures, and building armature components.

Key features:
- Implemented as a singleton pattern accessible via `dragonBones.CocosFactory.factory`
- Creates and manages a persistent node in the scene for DragonBones events and updates
- Provides Cocos-specific implementation of DragonBones factory methods
- Manages the global event manager for sound events

```typescript
// Example of obtaining the factory singleton
const factory = dragonBones.CocosFactory.factory;
```

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosFactory.ts:44-295]()

### CocosArmatureComponent

The `CocosArmatureComponent` is a Cocos Creator component that wraps a DragonBones armature. It implements the `IArmatureProxy` interface and provides integration with the Cocos component system.

Key features:
- Decorated with Cocos Creator component decorators for editor integration
- Implements event dispatching through Cocos Creator's event system
- Provides properties exposed in the editor for controlling animations
- Manages the lifecycle of DragonBones armatures within Cocos nodes

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts:23-203]()

### CocosSlot

The `CocosSlot` class handles the rendering of DragonBones slots using Cocos Creator's sprite system. It extends the core `Slot` class and provides implementations for rendering, updating meshes, and managing visual properties.

Key features:
- Renders slots using Cocos Creator's sprite and node system
- Supports mesh deformation for complex animations
- Implements blending modes using Cocos Creator's rendering capabilities
- Handles color transformations and opacity

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosSlot.ts:24-531]()

### DragonBonesAsset

The `DragonBonesAsset` class is a custom asset type for storing DragonBones data in Cocos Creator. It extends `cc.Asset` and includes properties for storing skeleton data, texture atlas data, and texture references.

Key features:
- Extends Cocos Creator's asset system
- Stores DragonBones data in a format compatible with Cocos Creator
- Maintains references to texture atlas data and textures
- Integrates with Cocos Creator's asset pipeline

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosAsset.ts:23-41](), [Cocos/Demos/packages/dragonbones/editor/dragonbones-asset.js:42-64]()

## Asset Pipeline

The DragonBones integration includes a custom asset pipeline that handles importing and processing DragonBones files in Cocos Creator.

```mermaid
graph TD
    SKE["dragon_ske.json\n(Skeleton Data)"]
    TEX["dragon_tex.json\n(Texture Atlas Data)"]
    PNG["dragon_tex.png\n(Texture)"]
    
    subgraph "Asset Pipeline"
        META["DragonBonesMeta"]
        ASSET["DragonBonesAsset"]
    end
    
    subgraph "Runtime"
        FACTORY["CocosFactory"]
        COMPONENT["CocosArmatureComponent"]
    end
    
    SKE --> META
    TEX --> META
    PNG --> META
    
    META --> ASSET
    ASSET --> FACTORY
    
    FACTORY --> COMPONENT
```

The asset pipeline works as follows:
1. DragonBones files (skeleton data, texture atlas data, textures) are imported into the project
2. `DragonBonesMeta` processes these files and creates a `DragonBonesAsset`
3. At runtime, `CocosFactory` uses the `DragonBonesAsset` to create armatures and components

Sources: [Cocos/Demos/packages/dragonbones/editor/dragonbones-meta.js:31-85]()

## Project Setup

To use DragonBones in a Cocos Creator project, you need to set up your project structure correctly.

### Project Structure

```
Your project
    |-- assets
        |-- Scene
            |-- ...
        |-- Script
            |-- dragonBones
                |-- dragonBones.js    // DragonBones library
            |-- ...
        |-- resources
            |-- dragonBones files     // Your animation files
            |-- ...
    |-- declaration
        |-- dragonBones.d.ts         // TypeScript declarations
        |-- ...
    |-- creator.d.ts
    |-- tsconfig.json
```

**Important**: You should remove all DragonBones declarations from the creator.d.ts file to avoid conflicts.

Sources: [Cocos/Demos/README.md:1-28](), [Cocos/1.x/README.md:1-26]()

## Usage Examples

### Loading DragonBones Assets and Creating Armatures

```typescript
// Load resources
const resources = [
    cc.url.raw("resources/dragon/dragon_ske.json"),
    cc.url.raw("resources/dragon/dragon_tex.json"),
    cc.url.raw("resources/dragon/dragon_tex.png")
];

cc.loader.load(resources, (err, assets) => {
    // Parse data
    const factory = dragonBones.CocosFactory.factory;
    factory.parseDragonBonesData(cc.loader.getRes(resources[0]));
    factory.parseTextureAtlasData(cc.loader.getRes(resources[1]), cc.loader.getRes(resources[2]));
    
    // Create armature
    const armatureComponent = factory.buildArmatureComponent("armatureName");
    this.node.addChild(armatureComponent.node);
    
    // Play animation
    armatureComponent.animation.play("animationName");
});
```

Sources: [Cocos/Demos/assets/Script/MultiTextureAltas.ts:9-71]()

### Event Handling

```typescript
armatureComponent.addDBEventListener(dragonBones.EventObject.COMPLETE, event => {
    console.log("Animation complete:", event.eventObject.animationState.name);
}, this);
```

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts:113-119]()

### Multi-Texture Atlas Support

DragonBones for Cocos supports multiple texture atlases, allowing you to use different resolution textures for the same armature:

```typescript
// Parse data with different names
factory.parseDragonBonesData(dragonBonesData, "hd", 1.0);
factory.parseDragonBonesData(dragonBonesData, "sd", 0.5);

// Parse texture atlases with different names
factory.parseTextureAtlasData(hdAtlasData, hdTexture, "hd", 1.0);
factory.parseTextureAtlasData(sdAtlasData, sdTexture, "sd", 2.0);

// Create armature with specific data and texture atlas
const armatureHD = factory.buildArmatureComponent("armatureName", "hd", null, "hd");
const armatureSD = factory.buildArmatureComponent("armatureName", "hd", null, "sd");
```

Sources: [Cocos/Demos/assets/Script/MultiTextureAltas.ts:15-26]()

## Advanced Features

### Mesh Deformation

The Cocos integration supports mesh deformation for complex animations. The `CocosSlot` class handles mesh rendering and updates:

```typescript
protected _updateMesh(): void {
    // Implementation handles mesh vertices and UVs transformations
    // for deformation-based animations
}
```

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosSlot.ts:287-444]()

### Blend Modes

The integration supports various blend modes for visual effects:

| Blend Mode | Description |
|------------|-------------|
| Normal     | Standard blending |
| Add        | Additive blending |
| Multiply   | Multiplicative blending |
| Screen     | Screen blending |
| Darken     | Darker of source and destination |
| Lighten    | Lighter of source and destination |
| Difference | Difference between source and destination |
| HardLight  | Hard light blending |
| Overlay    | Overlay blending |

The implementation of blend modes is handled in the `_updateBlendMode` method:

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosSlot.ts:101-149]()

### Inverse Kinematics

The integration supports inverse kinematics for realistic character animation. This is demonstrated in the InverseKinematics demo:

```typescript
private _updateFoot(): void {
    // Set floor board bone offset
    const minRadian = -25.0 * dragonBones.Transform.DEG_RAD;
    const maxRadian = 25.0 * dragonBones.Transform.DEG_RAD;
    let circleRadian = Math.atan2(this._circleBone.global.y, this._circleBone.global.x);

    // Calculate and apply offset rotation
    this._offsetRotation = Math.min(Math.max(circleRadian, minRadian), maxRadian);
    this._floorBoardBone.offset.rotation = this._offsetRotation;
    this._floorBoardBone.invalidUpdate();
    
    // Update foot bones based on the offset
    // ...
}
```

Sources: [Cocos/Demos/assets/Script/InverseKinematics.ts:96-120]()

## Editor Integration

The DragonBones integration includes editor support for Cocos Creator through custom asset types and property inspectors:

- The `CocosArmatureComponent` includes editor decorators for property inspection and manipulation
- The `DragonBonesAsset` class defines the asset structure for DragonBones data in Cocos Creator
- The `DragonBonesMeta` class handles importing and processing DragonBones files

```typescript
@ccclass("CocosArmatureComponent")
@executeInEditMode
@disallowMultiple
@playOnFocus
@menu("DragonBones/Armature")
@executeInEditMode
@help("https://github.com/DragonBones/")
export class CocosArmatureComponent extends cc.Component implements IArmatureProxy {
    // Property decorators for editor integration
    @property({
        type: DragonBonesAsset,
        displayName: "DragonBones",
        tooltip: "DragonBones Asset",
        visible: true,
    })
    public _dragonBonesAsset: DragonBonesAsset | null = null;
    
    // More properties for editor...
}
```

Sources: [Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts:48-55](), [Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts:143-147](), [Cocos/Demos/packages/dragonbones/editor/dragonbones-meta.js:31-85]()

## Conclusion

The DragonBones Cocos integration provides a complete solution for using skeletal animations in Cocos Creator. It bridges the core DragonBones animation system with Cocos Creator's component-based architecture, offering specialized implementations for rendering, event handling, and asset management.

Through the `CocosFactory`, `CocosArmatureComponent`, `CocosSlot`, and `DragonBonesAsset` classes, developers can easily create, control, and animate DragonBones armatures in their Cocos Creator projects, with support for advanced features like mesh deformation, inverse kinematics, and multi-texture atlas configurations.

---

# Page: Multi-Framework Support

# Multi-Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Egret/4.x/src/dragonBones/egret/EgretFactory.ts
- Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts
- Hilo/1.x/README.md
- Hilo/1.x/out/dragonBones.d.ts
- Hilo/1.x/src/dragonBones/hilo/HiloArmatureDisplay.ts
- Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts
- Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts
- Hilo/1.x/tsconfig.json
- Hilo/Demos/README.md
- Phaser/2.x/out/dragonBones.d.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserArmatureDisplay.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserSlot.ts
- Phaser/2.x/src/dragonBones/phaser/PhaserSlotDisplay.ts
- Phaser/2.x/tsconfig.json
- Pixi/4.x/src/dragonBones/pixi/PixiArmatureDisplay.ts
- Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts
- Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts
- Pixi/4.x/src/dragonBones/pixi/PixiTextureAtlasData.ts
- Pixi/4.x/tsconfig.json
- ThreeJS/Current/tsconfig.json

</details>



This page explains the common patterns DragonBones uses to integrate with multiple game engines and rendering frameworks. DragonBones follows a consistent architecture that makes it adaptable to different frameworks while maintaining a unified core animation system.

For specific integration details, see individual framework pages: [Egret Integration](#3.1), [PixiJS Integration](#3.2), [Phaser Integration](#3.3), and [Cocos Creator Integration](#3.4).

## Framework Integration Pattern

All DragonBones framework integrations follow a consistent architecture pattern. This pattern separates the core animation logic from framework-specific rendering and display management, allowing the same animation data and logic to work across different engines.

Framework Integration Architecture:
```mermaid
graph TB
    subgraph "Core DragonBones"
        CORE_FACTORY["BaseFactory"]
        CORE_SLOT["Slot"]
        CORE_ARMATURE["Armature"]
        CORE_PROXY["IArmatureProxy"]
        CORE_TEXTURE["TextureAtlasData"]
    end
    
    subgraph "Framework Adapters"
        EGRET_FACTORY["EgretFactory"]
        PIXI_FACTORY["PixiFactory"]
        PHASER_FACTORY["PhaserFactory"]
        HILO_FACTORY["HiloFactory"]
        
        EGRET_SLOT["EgretSlot"]
        PIXI_SLOT["PixiSlot"] 
        PHASER_SLOT["PhaserSlot"]
        HILO_SLOT["HiloSlot"]
        
        EGRET_DISPLAY["EgretArmatureDisplay"]
        PIXI_DISPLAY["PixiArmatureDisplay"]
        PHASER_DISPLAY["PhaserArmatureDisplay"]
        HILO_DISPLAY["HiloArmatureDisplay"]
    end
    
    subgraph "Framework Engines"
        EGRET_ENGINE["egret.DisplayObjectContainer"]
        PIXI_ENGINE["PIXI.DisplayObject"]
        PHASER_ENGINE["Phaser.GameObject"]
        HILO_ENGINE["Hilo.Container"]
    end
    
    CORE_FACTORY --> EGRET_FACTORY
    CORE_FACTORY --> PIXI_FACTORY
    CORE_FACTORY --> PHASER_FACTORY
    CORE_FACTORY --> HILO_FACTORY
    
    CORE_SLOT --> EGRET_SLOT
    CORE_SLOT --> PIXI_SLOT
    CORE_SLOT --> PHASER_SLOT
    CORE_SLOT --> HILO_SLOT
    
    CORE_PROXY --> EGRET_DISPLAY
    CORE_PROXY --> PIXI_DISPLAY
    CORE_PROXY --> PHASER_DISPLAY
    CORE_PROXY --> HILO_DISPLAY
    
    EGRET_DISPLAY --> EGRET_ENGINE
    PIXI_DISPLAY --> PIXI_ENGINE
    PHASER_DISPLAY --> PHASER_ENGINE
    HILO_DISPLAY --> HILO_ENGINE
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:39](), [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:35](), [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:35](), [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:35]()

## Required Integration Components

Each framework integration must implement four core components that bridge the DragonBones animation system with the target framework's rendering capabilities:

| Component | Purpose | Base Class | Implements |
|-----------|---------|------------|------------|
| Factory | Creates armatures and manages data | `BaseFactory` | Framework-specific object creation |
| ArmatureDisplay | Display container for armatures | Framework display object | `IArmatureProxy` |
| Slot | Manages individual display objects | `Slot` | Framework-specific rendering |
| TextureAtlasData | Manages texture atlases | `TextureAtlasData` | Framework texture handling |

### Factory Component

The factory serves as the main entry point for each framework integration. It extends `BaseFactory` and provides framework-specific implementations for creating armatures and managing resources.

Common Factory Pattern:
```mermaid
classDiagram
    class BaseFactory {
        #_buildArmature()
        #_buildSlot()
        #_buildTextureAtlasData()
        +buildArmatureDisplay()
    }
    
    class EgretFactory {
        +static factory
        -static _dragonBonesInstance
        -static _clockHandler()
        +buildArmatureDisplay()
        +getTextureDisplay()
    }
    
    class PixiFactory {
        +static factory
        -static _dragonBonesInstance
        -static _clockHandler()
        +buildArmatureDisplay()
        +getTextureDisplay()
    }
    
    class PhaserFactory {
        +static factory
        +static init()
        +buildArmatureDisplay()
        +getTextureDisplay()
    }
    
    BaseFactory <|-- EgretFactory
    BaseFactory <|-- PixiFactory
    BaseFactory <|-- PhaserFactory
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:39-223](), [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:35-184](), [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:35-199]()

### ArmatureDisplay Component

The armature display component implements `IArmatureProxy` and serves as the bridge between DragonBones armatures and framework display objects. It handles event management, lifecycle, and debug rendering.

Key Methods Across Frameworks:
```mermaid
classDiagram
    class IArmatureProxy {
        <<interface>>
        +dbInit(armature)
        +dbClear()
        +dbUpdate()
        +dispose()
        +armature
        +animation
    }
    
    class EgretArmatureDisplay {
        -_armature: Armature
        +dbInit(armature)
        +dbClear()
        +dbUpdate()
        +dispatchDBEvent()
        +addDBEventListener()
    }
    
    class PixiArmatureDisplay {
        -_armature: Armature
        +dbInit(armature)
        +dbClear()
        +dbUpdate()
        +dispatchDBEvent()
        +emit()
    }
    
    IArmatureProxy <|.. EgretArmatureDisplay
    IArmatureProxy <|.. PixiArmatureDisplay
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:78-84](), [Pixi/4.x/src/dragonBones/pixi/PixiArmatureDisplay.ts:28-217]()

### Slot Component

Slots manage the rendering of individual display objects within an armature. Each framework implements slot-specific rendering logic, transform updates, and texture management.

Common Slot Responsibilities:
- Display object lifecycle management
- Transform and color updates
- Texture frame updates
- Blend mode handling
- Z-order management

Sources: [Pixi/4.x/src/dragonBones/pixi/PixiSlot.ts:35-407](), [Phaser/2.x/src/dragonBones/phaser/PhaserSlot.ts:35-244](), [Hilo/1.x/src/dragonBones/hilo/HiloSlot.ts:35-199]()

### TextureAtlasData Component

This component manages texture atlases and individual texture data for each framework's texture system. It handles texture creation, region mapping, and resource management.

Sources: [Egret/4.x/src/dragonBones/egret/EgretTextureAtlasData.ts:35-149](), [Pixi/4.x/src/dragonBones/pixi/PixiTextureAtlasData.ts:35-118]()

## Framework Integration Flow

All framework integrations follow a consistent usage pattern, making it easy to switch between frameworks or support multiple frameworks in the same project:

Common Integration Flow:
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Factory as "FrameworkFactory"
    participant DragonBones as "DragonBones"
    participant ArmatureDisplay as "FrameworkArmatureDisplay"
    
    App->>Factory: FrameworkFactory.factory
    Factory->>DragonBones: Create instance (if first access)
    Factory->>DragonBones: Setup timing integration
    App->>Factory: parseDragonBonesData(data)
    App->>Factory: parseTextureAtlasData(atlas, texture)
    App->>Factory: buildArmatureDisplay("armatureName")
    Factory->>ArmatureDisplay: Create and initialize
    Factory->>DragonBones: clock.add(armature)
    App->>App: Add to framework scene/stage
    App->>ArmatureDisplay: animation.play("animationName")
    Note over App,DragonBones: Animation runs with framework timing
```

### Time Management Integration

Each framework handles timing differently, requiring specific integration approaches:

| Framework | Timing Mechanism | Implementation |
|-----------|------------------|----------------|
| Egret | `egret.startTick()` | Global tick handler in `EgretFactory._clockHandler()` |
| PixiJS | `PIXI.ticker.shared` | Shared ticker in `PixiFactory._clockHandler()` |
| Phaser | Manual update | Application manages `clock.advanceTime()` calls |
| Hilo | Custom tick function | DragonBones instance gets custom tick method |

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:44-52](), [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:38-40](), [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:42-46]()

## Consistent API Across Frameworks

All framework integrations expose the same core API, making it easy to switch between frameworks with minimal code changes:

### Factory API

```javascript
// Framework-agnostic usage pattern
const factory = dragonBones.EgretFactory.factory;     // Egret
const factory = dragonBones.PixiFactory.factory;      // PixiJS  
const factory = dragonBones.PhaserFactory.factory;    // Phaser
const factory = dragonBones.HiloFactory.factory;      // Hilo

// Common methods across all factories
factory.parseDragonBonesData(dragonBonesData);
factory.parseTextureAtlasData(textureAtlasData, texture);
const armatureDisplay = factory.buildArmatureDisplay("armatureName");
const textureDisplay = factory.getTextureDisplay("textureName");
```

### ArmatureDisplay API

```javascript
// Common armature display interface
armatureDisplay.armature;           // Access to Armature instance
armatureDisplay.animation;          // Access to Animation instance
armatureDisplay.dispose();          // Cleanup when no longer needed

// Event handling (framework-specific implementation)
armatureDisplay.addDBEventListener(dragonBones.EventObject.START, callback);
armatureDisplay.removeDBEventListener(dragonBones.EventObject.COMPLETE, callback);
```

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:63-69](), [Pixi/4.x/src/dragonBones/pixi/PixiFactory.ts:51-57](), [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:62-68]()

## Framework-Specific Capabilities

Different frameworks support different feature sets, affecting what DragonBones capabilities are available:

| Framework | Mesh Support | Blend Modes | Debug Drawing | Event System |
|-----------|--------------|-------------|---------------|--------------|
| Egret | ✓ (WebGL only) | Full support | Complete | Native events |
| PixiJS | ✓ | Full support | Complete | EventEmitter |
| Phaser | ✗ | Limited | Complete | Signals |
| Hilo | ✗ | Limited | Limited | Custom events |

### Mesh Support Detection

Frameworks that support mesh rendering implement mesh capability detection:

```javascript
// Example from EgretFactory
protected _isSupportMesh(): boolean {
    if (egret.Capabilities.renderMode === "webgl" || 
        egret.Capabilities.runtimeType === egret.RuntimeType.NATIVE) {
        return true;
    }
    console.warn("Canvas can not support mesh, please change renderMode to webgl.");
    return false;
}
```

### Framework Limitations

Some frameworks have explicit limitations:
- **Phaser**: "Phaser-ce can not support mesh"
- **Hilo**: "Hilo can not support mesh"  
- **Egret**: Mesh requires WebGL rendering mode

Sources: [Egret/4.x/src/dragonBones/egret/EgretFactory.ts:87-95](), [Phaser/2.x/src/dragonBones/phaser/PhaserFactory.ts:78-82](), [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:78-82]()

## Adding Support for New Frameworks

To create a new framework integration, implement the four core components following the established patterns:

### Implementation Checklist

1. **Factory Class**
   - Extend `BaseFactory`
   - Implement `_buildArmature()`, `_buildSlot()`, `_buildTextureAtlasData()`
   - Add singleton pattern with static `factory` property
   - Integrate with framework timing system
   - Provide `buildArmatureDisplay()` method

2. **ArmatureDisplay Class**  
   - Extend framework's display container class
   - Implement `IArmatureProxy` interface
   - Handle `dbInit()`, `dbClear()`, `dbUpdate()` lifecycle
   - Map DragonBones events to framework event system
   - Implement debug drawing capabilities

3. **Slot Class**
   - Extend base `Slot` class
   - Implement framework-specific display object management
   - Handle transform updates, color changes, texture switching
   - Manage blend modes and z-ordering
   - Support mesh rendering if framework capable

4. **TextureAtlasData Class**
   - Extend `TextureAtlasData`
   - Implement `createTexture()` method
   - Handle framework-specific texture creation and management
   - Manage texture regions and scaling

### Build Configuration

Each framework integration requires a TypeScript configuration that includes:
- Framework type definitions
- Core DragonBones source files (shared across all integrations)
- Framework-specific adapter files
- Output configuration for compiled library

Example structure from existing integrations:
```typescript
{
  "files": [
    "./libs/framework.d.ts",
    "../../DragonBones/src/dragonBones/core/DragonBones.ts",
    "../../DragonBones/src/dragonBones/core/BaseObject.ts",
    // ... shared core files ...
    "./src/dragonBones/framework/FrameworkFactory.ts",
    "./src/dragonBones/framework/FrameworkArmatureDisplay.ts",
    "./src/dragonBones/framework/FrameworkSlot.ts",
    "./src/dragonBones/framework/FrameworkTextureAtlasData.ts"
  ]
}
```

Sources: [Pixi/4.x/tsconfig.json:28-79](), [Phaser/2.x/tsconfig.json:28-81](), [Hilo/1.x/tsconfig.json:27-79]()

## Animation Update Mechanism

The Hilo integration uses a custom timing mechanism by attaching a tick function to the DragonBones instance:

```mermaid
flowchart TB
    subgraph "Animation Timing"
        A["Hilo Ticker"] -->|"Calls"| B["DragonBones tick function"]
        B -->|"Calls with time conversion"| C["DragonBones.advanceTime()"]
        C -->|"Updates"| D["All registered armatures"]
    end
```

This approach ensures that DragonBones animations synchronize with the Hilo game loop.

Sources: [Hilo/1.x/src/dragonBones/hilo/HiloFactory.ts:39-47]()

## Custom Events

The Hilo integration maps the DragonBones event system to Hilo's events, allowing you to listen for animation events like:

- Animation start
- Animation frame event
- Animation complete
- Animation loop complete
- Sound event

Event listeners can be added using the `addDBEventListener` method, although the Hilo implementation doesn't fully support the target parameter that other engine integrations provide.

Sources: [Hilo/1.x/src/dragonBones/hilo/HiloArmatureDisplay.ts:71-99]()

---

# Page: Build System and Tools

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .npmignore
- builds/build_base.js
- builds/build_egret.js
- builds/build_hilo.js
- builds/build_phaser.js
- builds/build_pixi.js
- builds/cli.js
- builds/index.js
- package.json
- package.json.js

</details>



This document covers the DragonBones JavaScript runtime build infrastructure, which compiles TypeScript source code into framework-specific JavaScript libraries. The build system uses the `dbr` CLI tool to generate optimized runtime libraries for different game engines including Egret, PixiJS, Phaser, and Hilo.

For information about using the compiled outputs in your applications, see [Engine Integrations](#3). For details about the CLI tool usage, see [CLI Tools (dbr)](#4.1).

## Build System Architecture

The DragonBones build system follows a modular architecture where a base build class provides common functionality, while framework-specific builders handle the unique requirements of each target engine.

**Build System Flow**

```mermaid
graph TD
    CLI["dbr CLI Tool"] --> Parser["Argument Parser"]
    Parser --> Config["Build Configuration"]
    Config --> Factory["Builder Factory"]
    
    Factory --> EgretBuilder["BuildEgret"]
    Factory --> PixiBuilder["BuildPixi"] 
    Factory --> PhaserBuilder["BuildPhaser"]
    Factory --> HiloBuilder["BuildHilo"]
    
    EgretBuilder --> Base["BuildBase"]
    PixiBuilder --> Base
    PhaserBuilder --> Base
    HiloBuilder --> Base
    
    Base --> Steps["Build Steps"]
    Steps --> ClearCache["clearCache()"]
    Steps --> CopySrc["copy source files"]
    Steps --> Download["download framework libs"]
    Steps --> CopyDecl["copy .d.ts files"]
    Steps --> Compile["TypeScript compilation"]
    
    Compile --> TSC["tsc compiler"]
    TSC --> Output["dragonBones.js"]
```

Sources: [builds/cli.js:1-60](), [builds/index.js:1-16](), [builds/build_base.js:24-43]()

## Core Build Classes

The build system is organized around inheritance-based architecture with `BuildBase` providing shared functionality and framework-specific classes implementing custom logic.

**Build Class Hierarchy**

```mermaid
graph TD
    BuildBase["BuildBase"] --> BuildEgret["BuildEgret"]
    BuildBase --> BuildPixi["BuildPixi"]
    BuildBase --> BuildPhaser["BuildPhaser"]
    BuildBase --> BuildHilo["BuildHilo"]
    
    BuildBase --> Methods["Core Methods"]
    Methods --> clearCache["clearCache()"]
    Methods --> download["download()"]
    Methods --> compile["compile()"]
    Methods --> build["build()"]
    Methods --> rewriteOutFile["rewriteOutFile()"]
    
    BuildEgret --> EgretMethods["Framework-Specific"]
    EgretMethods --> checkVersion["checkVersion"]
    EgretMethods --> copySrcPath["copySrcPath"] 
    EgretMethods --> downloadUrl["downloadUrl"]
    EgretMethods --> copyDeclear["copyDeclear()"]
    
    BuildPixi --> EgretMethods
    BuildPhaser --> EgretMethods
    BuildHilo --> EgretMethods
```

Sources: [builds/build_base.js:24-182](), [builds/build_egret.js:14-62](), [builds/build_pixi.js:14-63]()

### BuildBase Class

The `BuildBase` class provides the foundation for all framework builders, handling common operations like cache management, TypeScript compilation, and build orchestration.

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `constructor(config)` | Initialize build configuration | [builds/build_base.js:33-43]() |
| `clearCache(callback)` | Clean build cache directory | [builds/build_base.js:49-60]() |
| `download(callback)` | Download framework dependencies | [builds/build_base.js:83-90]() |
| `compile(callback)` | Run TypeScript compilation | [builds/build_base.js:96-105]() |
| `rewriteOutFile()` | Update tsconfig.json output path | [builds/build_base.js:67-77]() |
| `build(callback)` | Execute complete build pipeline | [builds/build_base.js:112-144]() |

The build process uses the `async.auto` pattern to manage dependencies between build steps, ensuring proper execution order.

Sources: [builds/build_base.js:112-143]()

### Framework-Specific Builders

Each framework builder extends `BuildBase` and implements framework-specific logic:

| Builder | Supported Versions | Source Path Pattern | Download Source |
|---------|-------------------|---------------------|-----------------|
| `BuildEgret` | 4.0.0 - 4.x | `../Egret/{major}.x/` | GitHub egret-core releases |
| `BuildPixi` | 4.0.0 - 4.x | `../Pixi/{major}.x/` | GitHub pixi-typescript |
| `BuildPhaser` | 2.0.0 - 2.x | `../Phaser/{major}.x/` | npm phaser/phaser-ce |
| `BuildHilo` | 1.0.0 - 1.x | `../Hilo/{major}.x/` | GitHub Hilo releases |

Each builder implements version validation using `semver.satisfies()` to ensure compatibility.

Sources: [builds/build_egret.js:24-26](), [builds/build_pixi.js:24-26](), [builds/build_phaser.js:24-26](), [builds/build_hilo.js:24-26]()

## CLI Tool Interface

The `dbr` command-line tool provides the primary interface for generating framework-specific builds.

### Command Syntax

```bash
dbr <framework>@<version> [options]
```

### Supported Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `<framework>@<version>` | Target framework and version | `egret@4.1.0` |
| `-o <path>` | Output directory | `-o ./dist` |
| `-r <registry>` | npm registry type | `-r taobao` |

### Framework Identifiers

| CLI Name | Builder Class | Target Framework |
|----------|---------------|------------------|
| `egret` | `BuildEgret` | Egret Engine |
| `pixijs` | `BuildPixi` | PixiJS |
| `phaser` | `BuildPhaser` | Phaser 2.x |
| `phaser-ce` | `BuildPhaser` | Phaser Community Edition |
| `hilo` | `BuildHilo` | Hilo Game Engine |

The CLI uses `minimist` for argument parsing and `semver` for version validation.

Sources: [builds/cli.js:8-32](), [builds/cli.js:34-60]()

## Compilation Process

The build system uses TypeScript compilation to generate framework-specific JavaScript bundles.

**Compilation Pipeline**

```mermaid
graph LR
    Sources["Source Files"] --> Cache["Cache Directory"]
    Cache --> Merge["Merge with Framework"]
    Merge --> TSConfig["tsconfig.json"]
    TSConfig --> TSC["TypeScript Compiler"]
    TSC --> Bundle["dragonBones.js"]
    
    subgraph "Cache Operations"
        Copy["Copy DragonBones src"]
        Download["Download framework libs"]
        Extract["Extract .d.ts files"]
    end
    
    Sources --> Copy
    Copy --> Cache
    Download --> Extract
    Extract --> Cache
```

### TypeScript Configuration

The build system dynamically modifies `tsconfig.json` to set the output file path:

```typescript
// BuildBase.rewriteOutFile() modifies:
{
  "compilerOptions": {
    "outFile": "/path/to/output/dragonBones.js"
  }
}
```

The compiler is invoked using the resolved TypeScript binary path from `node_modules`.

Sources: [builds/build_base.js:67-77](), [builds/build_base.js:96-105](), [builds/build_base.js:15]()

## Build Cache Management

The build system maintains a `.cache` directory for temporary files during compilation.

### Cache Structure

```
.cache/
├── source/           # Merged source files
│   ├── libs/        # Framework .d.ts files
│   └── tsconfig.json
└── <framework-files>/ # Downloaded framework sources
```

The cache is cleared before each build to ensure clean compilation state.

Sources: [builds/build_base.js:16](), [builds/build_base.js:39](), [builds/build_base.js:49-60]()

## Package Configuration

The build tools are distributed as an npm package with both programmatic and CLI interfaces.

### Package Structure

| File | Purpose |
|------|---------|
| `package.json` | npm package metadata and dependencies |
| `builds/index.js` | Programmatic API entry point |
| `builds/cli.js` | CLI executable |

### Dependencies

The build system requires several key dependencies:

| Package | Purpose | Version |
|---------|---------|---------|
| `typescript` | TypeScript compiler | ^2.4.2 |
| `uglify-js` | JavaScript minification | ^3.0.26 |
| `async` | Async flow control | ^2.6.0 |
| `semver` | Version validation | ^5.4.1 |
| `copy` | File copying operations | ^0.3.1 |
| `del` | File deletion | ^3.0.0 |
| `download` | HTTP download utility | ^6.2.5 |

Sources: [package.json:26-37](), [package.json:22-25]()

### Distribution Exclusions

The `.npmignore` file excludes demo directories and build artifacts from the published package:

- Framework demo directories (`*/Demos/`)
- Node modules (`*/node_modules/`)
- Build outputs (`*/out/`)

Sources: [.npmignore:1-21]()

---

# Page: CLI Tools (dbr)

# CLI Tools (dbr)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .npmignore
- README-zh_CN.md
- README.md
- builds/cli.js
- package.json
- package.json.js

</details>



The `dbr` command-line tool is the primary interface for generating framework-specific DragonBones runtime builds. It automates the process of downloading target framework dependencies, compiling TypeScript sources, and producing optimized JavaScript output files for integration with different game engines and rendering frameworks.

For information about the internal build scripts and configuration that `dbr` orchestrates, see [Build Scripts and Configuration](#4.2). For details about the compiled outputs produced by this tool, see [Compiled Outputs and Distribution](#4.3).

## Installation and Setup

The `dbr` tool is distributed as a global npm package called `dragonbones-runtime`. Install it globally to make the `dbr` command available system-wide:

```bash
npm install -g dragonbones-runtime
```

The CLI entry point is defined in the package configuration and maps to the main build orchestrator.

Sources: [package.json:22-25](), [package.json.js:36-38]()

## Command Syntax and Options

### Basic Usage

The `dbr` command follows the pattern:

```bash
dbr <framework>@<version> [options]
```

### Available Options

| Option | Short | Description | Default |
|--------|--------|-------------|---------|
| `--output` | `-o` | Output directory for generated files | `dragonbones-out` |
| `--registry` | `-r` | npm registry for downloading dependencies | `npm` |

### Supported Registries

| Registry | URL |
|----------|-----|
| `npm` | https://registry.npmjs.org/ |
| `taobao` | https://registry.npm.taobao.org/ |
| `cnpm` | http://r.cnpmjs.org/ |

Sources: [README-zh_CN.md:24-40](), [builds/cli.js:13-32]()

## Supported Frameworks

### Framework Build Commands

```bash
# Egret Framework
dbr egret@4.1.0

# PixiJS Framework  
dbr pixijs@4.6.2

# Phaser Framework (standard and Community Edition)
dbr phaser@2.6.2
dbr phaser-ce@2.7.0

# Hilo Framework
dbr hilo@1.1.6
```

Each framework command triggers a specific build class that handles the compilation process for that target platform.

Sources: [README-zh_CN.md:24-28](), [builds/cli.js:34-59]()

### CLI Command Flow

```mermaid
graph TD
    CLI_START["dbr command invoked"]
    PARSE_ARGS["Parse command arguments<br/>minimist parser"]
    VALIDATE_VERSION["Validate version with semver"]
    EXTRACT_INFO["Extract library name and version<br/>from libname@version format"]
    
    CHECK_FRAMEWORK{"Framework type"}
    
    BUILD_EGRET["new BuildEgret(config).build()"]
    BUILD_HILO["new BuildHilo(config).build()"]  
    BUILD_PHASER["new BuildPhaser(config).build()"]
    BUILD_PIXI["new BuildPixi(config).build()"]
    
    ERROR_EXIT["Log error and exit"]
    SUCCESS_COMPLETE["Build completed successfully"]
    
    CLI_START --> PARSE_ARGS
    PARSE_ARGS --> EXTRACT_INFO
    EXTRACT_INFO --> VALIDATE_VERSION
    VALIDATE_VERSION --> CHECK_FRAMEWORK
    VALIDATE_VERSION -->|"Invalid version"| ERROR_EXIT
    
    CHECK_FRAMEWORK -->|"egret"| BUILD_EGRET
    CHECK_FRAMEWORK -->|"hilo"| BUILD_HILO
    CHECK_FRAMEWORK -->|"phaser or phaser-ce"| BUILD_PHASER
    CHECK_FRAMEWORK -->|"pixijs"| BUILD_PIXI
    CHECK_FRAMEWORK -->|"unsupported"| ERROR_EXIT
    
    BUILD_EGRET --> SUCCESS_COMPLETE
    BUILD_HILO --> SUCCESS_COMPLETE
    BUILD_PHASER --> SUCCESS_COMPLETE
    BUILD_PIXI --> SUCCESS_COMPLETE
    
    BUILD_EGRET -->|"error callback"| ERROR_EXIT
    BUILD_HILO -->|"error callback"| ERROR_EXIT
    BUILD_PHASER -->|"error callback"| ERROR_EXIT
    BUILD_PIXI -->|"error callback"| ERROR_EXIT
```

Sources: [builds/cli.js:8-60]()

## Build System Architecture

### Core Dependencies and Tools

The CLI tool orchestrates several key dependencies to perform the build process:

| Dependency | Purpose | Usage |
|------------|---------|--------|
| `typescript` | TypeScript compilation | Compiles `.ts` sources to JavaScript |
| `uglify-js` | Code minification | Minifies output for production use |
| `download` | Package downloading | Fetches framework dependencies from npm |
| `semver` | Version validation | Validates semantic version strings |
| `copy` | File operations | Copies source files during build |
| `del` | File cleanup | Removes temporary build artifacts |

### Build Class Architecture

```mermaid
graph TB
    CLI_ENTRY["builds/cli.js<br/>CLI entry point"]
    BUILD_TOOLS["BuildTools module<br/>builds/index.js"]
    
    subgraph "Framework Build Classes"
        BUILD_EGRET["BuildEgret"]
        BUILD_HILO["BuildHilo"] 
        BUILD_PHASER["BuildPhaser"]
        BUILD_PIXI["BuildPixi"]
    end
    
    subgraph "Build Configuration"
        CONFIG_OBJ["config object<br/>{outFolder, version, registry}"]
    end
    
    subgraph "Framework Sources"
        EGRET_SRC["Egret/4.x/src/"]
        HILO_SRC["Hilo/1.x/src/"]
        PHASER_SRC["Phaser/2.x/src/"]
        PIXI_SRC["Pixi/4.x/src/"]
    end
    
    subgraph "Build Outputs"
        EGRET_OUT["Egret/4.x/out/dragonBones.js"]
        HILO_OUT["Hilo/1.x/out/dragonBones.js"]
        PHASER_OUT["Phaser/2.x/out/dragonBones.js"]
        PIXI_OUT["Pixi/4.x/out/dragonBones.js"]
    end
    
    CLI_ENTRY --> BUILD_TOOLS
    BUILD_TOOLS --> BUILD_EGRET
    BUILD_TOOLS --> BUILD_HILO
    BUILD_TOOLS --> BUILD_PHASER
    BUILD_TOOLS --> BUILD_PIXI
    
    CONFIG_OBJ --> BUILD_EGRET
    CONFIG_OBJ --> BUILD_HILO
    CONFIG_OBJ --> BUILD_PHASER
    CONFIG_OBJ --> BUILD_PIXI
    
    BUILD_EGRET --> EGRET_SRC
    BUILD_HILO --> HILO_SRC
    BUILD_PHASER --> PHASER_SRC
    BUILD_PIXI --> PIXI_SRC
    
    EGRET_SRC --> EGRET_OUT
    HILO_SRC --> HILO_OUT
    PHASER_SRC --> PHASER_OUT
    PIXI_SRC --> PIXI_OUT
```

Sources: [builds/cli.js:10](), [builds/cli.js:34-59](), [package.json:26-37]()

## Usage Examples

### Basic Framework Build

```bash
# Generate Egret build in default output directory
dbr egret@4.1.0

# Output will be created in: ./dragonbones-out/
```

### Custom Output Directory

```bash
# Specify custom output directory
dbr pixijs@4.6.2 -o ./my-pixi-build

# Output will be created in: ./my-pixi-build/
```

### Using Alternative Registry

```bash
# Use Taobao registry for faster downloads in China
dbr phaser@2.6.2 -r taobao

# Use cnpm registry
dbr hilo@1.1.6 -r cnpm
```

### Framework-Specific Examples

```bash
# Phaser Community Edition
dbr phaser-ce@2.7.0 -o ./phaser-ce-out

# Combined options
dbr egret@4.1.0 -o ./egret-build -r npm
```

Sources: [README-zh_CN.md:24-34]()

## Error Handling and Debugging

The CLI tool includes comprehensive error handling and debug logging:

- **Version Validation**: Uses `semver.valid()` to ensure proper semantic versioning
- **Framework Support**: Validates against supported framework list before proceeding
- **Debug Logging**: Enables debug output with `debug.enable('dragonbones*')`
- **Build Callbacks**: Each build class reports errors through callback functions

Common error scenarios include invalid version strings, unsupported framework names, and build process failures during TypeScript compilation or file operations.

Sources: [builds/cli.js:21-26](), [builds/cli.js:11](), [builds/cli.js:37-54]()

---

# Page: Build Scripts and Configuration

# Build Scripts and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- DragonBones/package.json
- DragonBones/tsconfig.json
- Egret/4.x/tsconfig.json
- builds/build_base.js
- builds/build_egret.js
- builds/build_hilo.js
- builds/build_phaser.js
- builds/build_pixi.js
- builds/index.js

</details>



This document covers the build system architecture, TypeScript configuration, and framework-specific build scripts that compile the DragonBones core library into framework-specific runtime distributions. The build system creates separate JavaScript bundles for each supported framework (Egret, PixiJS, Phaser, Hilo, Cocos Creator) by combining the core DragonBones source with framework-specific adapter code.

For information about the CLI tools used to invoke these builds, see [CLI Tools (dbr)](#4.1). For details about the compiled outputs and distribution formats, see [Compiled Outputs and Distribution](#4.3).

## Build System Architecture

The build system is organized around a base builder class with framework-specific extensions that handle the unique requirements of each target framework.

```mermaid
graph TB
    subgraph "Build Infrastructure"
        BuildBase["BuildBase Class<br/>builds/build_base.js"]
        BuildEgret["BuildEgret<br/>builds/build_egret.js"]
        BuildPixi["BuildPixi<br/>builds/build_pixi.js"]
        BuildPhaser["BuildPhaser<br/>builds/build_phaser.js"]
        BuildHilo["BuildHilo<br/>builds/build_hilo.js"]
        Index["builds/index.js<br/>Exports all builders"]
    end
    
    subgraph "Core Components"
        Cache[".cache/<br/>Temporary build files"]
        TSC["TypeScript Compiler<br/>tsc binary"]
        NPMScripts["package.json scripts<br/>Build orchestration"]
    end
    
    subgraph "Framework Sources"
        CoreSrc["DragonBones/src/<br/>Core library source"]
        EgretSrc["Egret/4.x/src/<br/>Egret adapter source"]
        PixiSrc["Pixi/4.x/src/<br/>PixiJS adapter source"]
        PhaserSrc["Phaser/2.x/src/<br/>Phaser adapter source"]
        HiloSrc["Hilo/1.x/src/<br/>Hilo adapter source"]
    end
    
    subgraph "Configuration Files"
        TSConfig["tsconfig.json files<br/>TypeScript compilation settings"]
        PackageJSON["package.json files<br/>Build scripts and dependencies"]
    end
    
    BuildBase --> BuildEgret
    BuildBase --> BuildPixi
    BuildBase --> BuildPhaser
    BuildBase --> BuildHilo
    
    BuildEgret --> EgretSrc
    BuildPixi --> PixiSrc
    BuildPhaser --> PhaserSrc
    BuildHilo --> HiloSrc
    
    BuildBase --> TSC
    BuildBase --> Cache
    
    NPMScripts --> BuildEgret
    NPMScripts --> BuildPixi
    NPMScripts --> BuildPhaser
    NPMScripts --> BuildHilo
    
    TSConfig --> TSC
    CoreSrc --> BuildBase
    
    Index --> BuildEgret
    Index --> BuildPixi
    Index --> BuildPhaser
    Index --> BuildHilo
```

Sources: [builds/build_base.js:1-184](), [builds/index.js:1-16](), [builds/build_egret.js:1-64](), [builds/build_pixi.js:1-65](), [builds/build_phaser.js:1-72](), [builds/build_hilo.js:1-65]()

## TypeScript Configuration System

Each framework build uses a dedicated `tsconfig.json` file that specifies the exact source files to include and compilation settings. The configuration system ensures consistent compilation across all frameworks while allowing framework-specific customizations.

### Core TypeScript Configuration

The base DragonBones library has its own TypeScript configuration that defines the core compilation settings:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `target` | `"es5"` | Compatibility with older JavaScript environments |
| `outFile` | `"out/dragonBones.js"` | Single concatenated output file |
| `declaration` | `true` | Generate TypeScript declaration files |
| `strictNullChecks` | `true` | Enhanced type safety |
| `noImplicitAny` | `true` | Require explicit type annotations |

Sources: [DragonBones/tsconfig.json:1-73]()

### Framework-Specific Configuration

Framework builds inherit the core configuration but include additional source files and framework-specific type definitions:

```mermaid
graph LR
    subgraph "TypeScript Configuration Structure"
        CoreConfig["Core tsconfig.json<br/>DragonBones/tsconfig.json"]
        EgretConfig["Egret tsconfig.json<br/>Egret/4.x/tsconfig.json"]
        PixiConfig["Pixi tsconfig.json<br/>Pixi/4.x/tsconfig.json"]
    end
    
    subgraph "Source File Lists"
        CoreFiles["Core library files<br/>28 source files"]
        EgretFiles["+ Egret adapter files<br/>4 additional files"]
        PixiFiles["+ PixiJS adapter files<br/>4 additional files"]
    end
    
    subgraph "Type Definitions"
        EgretTypes["egret.d.ts<br/>Framework types"]
        PixiTypes["pixi.js.d.ts<br/>Framework types"]
    end
    
    CoreConfig --> EgretConfig
    CoreConfig --> PixiConfig
    
    CoreFiles --> EgretFiles
    CoreFiles --> PixiFiles
    
    EgretConfig --> EgretTypes
    PixiConfig --> PixiTypes
    
    EgretFiles --> EgretConfig
    PixiFiles --> PixiConfig
```

The Egret configuration demonstrates the pattern of extending the core file list with framework-specific adapters:

Sources: [Egret/4.x/tsconfig.json:1-80]()

## Framework-Specific Builders

Each framework builder extends the `BuildBase` class to handle framework-specific requirements such as version validation, dependency downloading, and type definition management.

### Builder Class Hierarchy

```mermaid
graph TB
    subgraph "Builder Architecture"
        BuildBase["BuildBase<br/>Abstract base class"]
        
        subgraph "Framework Implementations"
            BuildEgret["BuildEgret<br/>Egret 4.x support"]
            BuildPixi["BuildPixi<br/>PixiJS 4.x support"]
            BuildPhaser["BuildPhaser<br/>Phaser 2.x support"]
            BuildHilo["BuildHilo<br/>Hilo 1.x support"]
        end
    end
    
    subgraph "Core Methods"
        CheckVersion["checkVersion()<br/>Validate framework version"]
        CopySrcPath["copySrcPath<br/>Source file patterns"]
        DownloadUrl["downloadUrl<br/>Framework dependency URL"]
        CopyDeclear["copyDeclear()<br/>Copy type definitions"]
    end
    
    subgraph "Build Process"
        ClearCache["clearCache()<br/>Clean temporary files"]
        Download["download()<br/>Fetch dependencies"]
        Compile["compile()<br/>TypeScript compilation"]
        RewriteOutFile["rewriteOutFile()<br/>Configure output path"]
    end
    
    BuildBase --> BuildEgret
    BuildBase --> BuildPixi
    BuildBase --> BuildPhaser
    BuildBase --> BuildHilo
    
    BuildBase --> CheckVersion
    BuildBase --> CopySrcPath
    BuildBase --> DownloadUrl
    BuildBase --> CopyDeclear
    
    BuildBase --> ClearCache
    BuildBase --> Download
    BuildBase --> Compile
    BuildBase --> RewriteOutFile
```

### Framework Version Support

Each builder validates supported framework versions using semantic versioning:

| Framework | Supported Versions | Version Check |
|-----------|-------------------|---------------|
| Egret | 4.0.0 - 4.x | `semver.satisfies('4.0.0 - 4')` |
| PixiJS | 4.0.0 - 4.x | `semver.satisfies('4.0.0 - 4')` |
| Phaser | 2.0.0 - 2.x | `semver.satisfies('2.0.0 - 2')` |
| Hilo | 1.0.0 - 1.x | `semver.satisfies('1.0.0 - 1')` |

Sources: [builds/build_egret.js:24-26](), [builds/build_pixi.js:24-26](), [builds/build_phaser.js:24-26](), [builds/build_hilo.js:24-26]()

## Build Process Workflow

The build process follows a structured workflow that ensures dependencies are resolved, source files are prepared, and compilation succeeds for each target framework.

```mermaid
graph TD
    subgraph "Build Workflow"
        Start["Start Build Process"]
        CheckVer["Check Framework Version<br/>validateVersion()"]
        ClearCache["Clear Build Cache<br/>.cache/ directory"]
        
        subgraph "Parallel Preparation"
            CopySrc["Copy Source Files<br/>Core + Framework adapters"]
            DownloadDeps["Download Dependencies<br/>Framework type definitions"]
        end
        
        CopyTypes["Copy Type Definitions<br/>To libs/ directory"]
        RewriteConfig["Rewrite tsconfig.json<br/>Set output paths"]
        Compile["TypeScript Compilation<br/>Generate dragonBones.js"]
        Complete["Build Complete"]
    end
    
    Start --> CheckVer
    CheckVer --> ClearCache
    ClearCache --> CopySrc
    ClearCache --> DownloadDeps
    CopySrc --> CopyTypes
    DownloadDeps --> CopyTypes
    CopyTypes --> RewriteConfig
    RewriteConfig --> Compile
    Compile --> Complete
    
    subgraph "Error Handling"
        VersionError["Version Not Supported"]
        CompileError["TypeScript Errors"]
        DownloadError["Dependency Download Failed"]
    end
    
    CheckVer --> VersionError
    Compile --> CompileError
    DownloadDeps --> DownloadError
```

### Build Process Steps

1. **Version Validation**: Each builder checks if the specified framework version is supported
2. **Cache Management**: Clears the `.cache` directory to ensure clean builds
3. **Source Preparation**: Copies core DragonBones source and framework-specific adapter files
4. **Dependency Resolution**: Downloads framework type definitions from npm or GitHub
5. **Type Definition Setup**: Copies `.d.ts` files to the appropriate location
6. **Configuration Rewrite**: Modifies `tsconfig.json` to set the correct output path
7. **Compilation**: Invokes TypeScript compiler to generate the final JavaScript bundle

Sources: [builds/build_base.js:112-144]()

## NPM Scripts and Build Orchestration

The root `package.json` defines npm scripts that orchestrate framework-specific builds and provide convenient build commands.

### Build Script Configuration

```mermaid
graph LR
    subgraph "NPM Scripts"
        BuildAll["build-all<br/>Builds all frameworks"]
        BuildEgret["build-egret<br/>Egret framework only"]
        BuildPixi["build-pixi<br/>PixiJS framework only"]
        BuildPhaser["build-phaser<br/>Phaser framework only"]
        BuildHilo["build-hilo<br/>Hilo framework only"]
        BuildCocos["build-cocos<br/>Cocos Creator only"]
    end
    
    subgraph "Framework Directories"
        EgretDir["Egret/4.x/"]
        PixiDir["Pixi/4.x/"]
        PhaserDir["Phaser/2.x/"]
        HiloDir["Hilo/1.x/"]
        CocosDir["Cocos/1.x/"]
    end
    
    subgraph "Individual Framework Builds"
        EgretBuild["npm run build<br/>in Egret/4.x/"]
        PixiBuild["npm run build<br/>in Pixi/4.x/"]
        PhaserBuild["npm run build<br/>in Phaser/2.x/"]
        HiloBuild["npm run build<br/>in Hilo/1.x/"]
        CocosBuild["npm run build<br/>in Cocos/1.x/"]
    end
    
    BuildAll --> BuildEgret
    BuildAll --> BuildPixi
    BuildAll --> BuildPhaser
    BuildAll --> BuildHilo
    BuildAll --> BuildCocos
    
    BuildEgret --> EgretDir
    BuildPixi --> PixiDir
    BuildPhaser --> PhaserDir
    BuildHilo --> HiloDir
    BuildCocos --> CocosDir
    
    EgretDir --> EgretBuild
    PixiDir --> PixiBuild
    PhaserDir --> PhaserBuild
    HiloDir --> HiloBuild
    CocosDir --> CocosBuild
```

### Build Dependencies

The build system requires the following development dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `typescript` | ^2.4.2 | TypeScript compiler |
| `uglify-js` | ^3.0.26 | JavaScript minification |

Sources: [DragonBones/package.json:5-18]()

### Build Script Commands

The npm scripts use directory navigation commands to execute framework-specific builds:

- **Cross-platform compatibility**: Uses `cd` commands to navigate between directories
- **Sequential execution**: Uses `&` to chain multiple commands
- **Framework isolation**: Each framework build runs in its own directory context

Sources: [DragonBones/package.json:7-12]()

---

# Page: Compiled Outputs and Distribution

# Compiled Outputs and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Egret/4.x/out/dragonBones.d.ts
- Egret/4.x/out/dragonBones.js
- Egret/4.x/out/dragonBones.min.js
- Hilo/1.x/out/dragonBones.js
- Hilo/1.x/out/dragonBones.min.js
- Phaser/2.x/out/dragonBones.js
- Phaser/2.x/out/dragonBones.min.js
- Pixi/4.x/out/dragonBones.d.ts
- Pixi/4.x/out/dragonBones.js
- Pixi/4.x/out/dragonBones.min.js

</details>



This document covers the compiled JavaScript outputs generated by the DragonBones build system and how they are structured for distribution across different game frameworks. For information about the build process itself, see [Build Scripts and Configuration](#4.2). For details about the CLI tools that generate these outputs, see [CLI Tools (dbr)](#4.1).

## Output Directory Structure

The DragonBones build system generates framework-specific compiled outputs in dedicated `out/` directories within each framework integration folder. Each framework maintains its own isolated build artifacts to ensure compatibility and optimal bundling.

```mermaid
graph TD
    subgraph "Framework Directories"
        EGRET["Egret/4.x/"]
        PIXI["Pixi/4.x/"]
        PHASER["Phaser/2.x/"]
        HILO["Hilo/1.x/"]
        COCOS["Cocos/1.x/"]
    end
    
    subgraph "Egret Outputs"
        EGRET_OUT["out/"]
        EGRET_JS["dragonBones.js"]
        EGRET_MIN["dragonBones.min.js"]
        EGRET_DTS["dragonBones.d.ts"]
    end
    
    subgraph "PixiJS Outputs"
        PIXI_OUT["out/"]
        PIXI_JS["dragonBones.js"]
        PIXI_MIN["dragonBones.min.js"]
        PIXI_DTS["dragonBones.d.ts"]
    end
    
    subgraph "Other Framework Outputs"
        OTHER_OUT["out/"]
        OTHER_JS["dragonBones.js"]
        OTHER_MIN["dragonBones.min.js"]
    end
    
    EGRET --> EGRET_OUT
    EGRET_OUT --> EGRET_JS
    EGRET_OUT --> EGRET_MIN
    EGRET_OUT --> EGRET_DTS
    
    PIXI --> PIXI_OUT
    PIXI_OUT --> PIXI_JS
    PIXI_OUT --> PIXI_MIN
    PIXI_OUT --> PIXI_DTS
    
    PHASER --> OTHER_OUT
    HILO --> OTHER_OUT
    COCOS --> OTHER_OUT
    OTHER_OUT --> OTHER_JS
    OTHER_OUT --> OTHER_MIN
```

Sources: [Egret/4.x/out/dragonBones.js:1-50](), [Pixi/4.x/out/dragonBones.js:1-50](), [Phaser/2.x/out/dragonBones.js:1-50](), [Hilo/1.x/out/dragonBones.js:1-50]()

## Generated File Types

Each framework output directory contains three primary file types designed for different deployment scenarios and development needs.

| File Type | Purpose | Minification | Type Definitions |
|-----------|---------|--------------|------------------|
| `dragonBones.js` | Development builds with readable code | No | Inline comments |
| `dragonBones.min.js` | Production builds with size optimization | Yes | None |
| `dragonBones.d.ts` | TypeScript definitions for development | N/A | Complete API |

### Standard JavaScript Output

The standard `dragonBones.js` files contain the complete DragonBones runtime with framework-specific integrations. These files include:

- Readable, unminified JavaScript code
- Complete inline documentation and comments
- Framework-specific factory and display classes
- Module loading compatibility code

### Minified Production Output

The `dragonBones.min.js` files are optimized for production deployment:

- Compressed variable names and whitespace removal
- Dead code elimination
- Optimized for minimal file size
- Same API surface as standard builds

### TypeScript Definitions

Available for Egret and PixiJS integrations, the `dragonBones.d.ts` files provide:

- Complete type definitions for the DragonBones API
- Framework-specific type extensions
- Enum definitions and constant declarations
- Interface definitions for extensibility

Sources: [Egret/4.x/out/dragonBones.min.js:1-50](), [Pixi/4.x/out/dragonBones.d.ts:1-50]()

## Module Loading Patterns

All compiled outputs include universal module loading code to ensure compatibility across different JavaScript environments and module systems.

```mermaid
graph LR
    subgraph "Module Loading Detection"
        COMMONJS["CommonJS<br/>module.exports"]
        AMD["AMD<br/>define()"]
        ES6["ES6 Modules<br/>exports"]
        GLOBAL["Global<br/>window.dragonBones"]
    end
    
    subgraph "Runtime Environment"
        NODE["Node.js"]
        BROWSER["Browser"]
        WEBPACK["Webpack"]
        REQUIRE["RequireJS"]
    end
    
    COMMONJS --> NODE
    AMD --> REQUIRE
    ES6 --> WEBPACK
    GLOBAL --> BROWSER
```

The module loading code follows this detection pattern:

```javascript
// CommonJS (Node.js)
if (typeof exports === "object" && typeof module === "object") {
    module.exports = dragonBones;
}
// AMD (RequireJS)
else if (typeof define === "function" && define["amd"]) {
    define(["dragonBones"], function () { return dragonBones; });
}
// ES6/CommonJS fallback
else if (typeof exports === "object") {
    exports = dragonBones;
}
// Global fallback (Browser)
else if (typeof global !== "undefined") {
    global.dragonBones = dragonBones;
}
```

Sources: [Egret/4.x/out/dragonBones.js:133-144](), [Pixi/4.x/out/dragonBones.js:133-144]()

## Framework-Specific Compilation

Each framework output contains the core DragonBones library bundled with framework-specific integration code, creating self-contained runtime libraries.

### Core Library Integration

```mermaid
graph TD
    subgraph "Core Components"
        CORE["DragonBones Core<br/>BaseObject, WorldClock"]
        GEOM["Geometry Classes<br/>Matrix, Transform"]
        DATA["Data Models<br/>DragonBonesData, ArmatureData"]
        ANIM["Animation System<br/>AnimationState, Timeline"]
    end
    
    subgraph "Framework Adapters"
        FACTORY["Framework Factory<br/>EgretFactory, PixiFactory"]
        DISPLAY["Display Integration<br/>ArmatureDisplay"]
        SLOT["Slot Implementation<br/>Framework-specific rendering"]
        PROXY["Armature Proxy<br/>IArmatureProxy implementation"]
    end
    
    subgraph "Compiled Output"
        BUNDLE["dragonBones.js<br/>Complete runtime bundle"]
    end
    
    CORE --> BUNDLE
    GEOM --> BUNDLE
    DATA --> BUNDLE
    ANIM --> BUNDLE
    FACTORY --> BUNDLE
    DISPLAY --> BUNDLE
    SLOT --> BUNDLE
    PROXY --> BUNDLE
```

### Version and Build Information

All compiled outputs include version information and build metadata:

```javascript
DragonBones.VERSION = "5.7.000";
DragonBones.yDown = true;
DragonBones.debug = false;
DragonBones.debugDraw = false;
```

Sources: [Egret/4.x/out/dragonBones.js:96-99](), [Pixi/4.x/out/dragonBones.js:96-99]()

## Namespace and API Structure

The compiled outputs expose the complete DragonBones API through a global `dragonBones` namespace, containing all core classes and framework-specific extensions.

```mermaid
graph TB
    subgraph "dragonBones Namespace"
        DB_CORE["DragonBones"]
        BASE_OBJ["BaseObject"]
        WORLD_CLOCK["WorldClock"]
        
        subgraph "Data Classes"
            DB_DATA["DragonBonesData"]
            ARM_DATA["ArmatureData"]
            BONE_DATA["BoneData"]
            SLOT_DATA["SlotData"]
        end
        
        subgraph "Runtime Classes"
            ARMATURE["Armature"]
            BONE["Bone"]
            SLOT["Slot"]
            ANIMATION["Animation"]
        end
        
        subgraph "Framework Classes"
            FACTORY["BaseFactory"]
            DISPLAY["ArmatureDisplay"]
            SLOT_IMPL["Framework Slot"]
        end
        
        subgraph "Math Classes"
            MATRIX["Matrix"]
            TRANSFORM["Transform"]
            POINT["Point"]
            RECTANGLE["Rectangle"]
        end
    end
    
    DB_CORE --> BASE_OBJ
    BASE_OBJ --> DB_DATA
    BASE_OBJ --> ARM_DATA
    BASE_OBJ --> BONE_DATA
    BASE_OBJ --> SLOT_DATA
    BASE_OBJ --> ARMATURE
    BASE_OBJ --> BONE
    BASE_OBJ --> SLOT
    BASE_OBJ --> ANIMATION
    
    FACTORY --> DISPLAY
    FACTORY --> SLOT_IMPL
```

### TypeScript Declaration Structure

The TypeScript definitions provide complete type coverage for the API:

```typescript
declare namespace dragonBones {
    class DragonBones {
        static readonly VERSION: string;
        static yDown: boolean;
        static debug: boolean;
        static debugDraw: boolean;
        readonly clock: WorldClock;
        readonly eventManager: IEventDispatcher;
    }
    
    abstract class BaseObject {
        static setMaxCount(objectConstructor: (typeof BaseObject) | null, maxCount: number): void;
        static clearPool(objectConstructor?: (typeof BaseObject) | null): void;
        static borrowObject<T extends BaseObject>(objectConstructor: { new (): T; }): T;
        readonly hashCode: number;
        returnToPool(): void;
    }
}
```

Sources: [Egret/4.x/out/dragonBones.d.ts:277-292](), [Pixi/4.x/out/dragonBones.d.ts:277-292]()

## Cross-Platform Compatibility

The compiled outputs include compatibility shims and polyfills to ensure consistent behavior across different JavaScript environments and older browsers.

### Browser Compatibility Shims

```javascript
// Console API fallbacks
if (!console.warn) {
    console.warn = function () { };
}
if (!console.assert) {
    console.assert = function () { };
}

// Date.now polyfill
if (!Date.now) {
    Date.now = function now() {
        return new Date().getTime();
    };
}
```

### Global Environment Detection

```javascript
// Global object detection
if (typeof global === "undefined" && typeof window !== "undefined") {
    var global = window;
}
```

### TypeScript Extends Helper

All outputs include the TypeScript `__extends` helper for proper inheritance:

```javascript
var __extends = (this && this.__extends) || (function () {
    var extendStatics = Object.setPrototypeOf ||
        ({ __proto__: [] } instanceof Array && function (d, b) { d.__proto__ = b; }) ||
        function (d, b) { for (var p in b) if (b.hasOwnProperty(p)) d[p] = b[p]; };
    return function (d, b) {
        extendStatics(d, b);
        function __() { this.constructor = d; }
        d.prototype = b === null ? Object.create(b) : (__.prototype = b.prototype, new __());
    };
})();
```

Sources: [Egret/4.x/out/dragonBones.js:105-116](), [Egret/4.x/out/dragonBones.js:130-144](), [Egret/4.x/out/dragonBones.js:2-11]()

## Distribution and Usage

The compiled outputs are designed for direct inclusion in web applications and can be distributed through various channels including CDN, npm packages, or direct file downloads. Each framework-specific build contains everything needed to run DragonBones animations within that particular framework ecosystem.

Sources: [Egret/4.x/out/dragonBones.js:1-144](), [Pixi/4.x/out/dragonBones.js:1-144](), [Phaser/2.x/out/dragonBones.js:1-144](), [Hilo/1.x/out/dragonBones.js:1-144]()

---

# Page: Demos and Examples

# Demos and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Egret/Demos/egretProperties.json
- Egret/Demos/src/Main.ts
- Egret/Demos/template/web/index.html
- Phaser/Demos/index.html
- Phaser/Demos/src/AnimationLayer.ts
- Phaser/Demos/src/BoneOffset.ts
- Phaser/Demos/src/BoundingBox.ts
- Phaser/Demos/src/CoreElement.ts
- Phaser/Demos/src/DragonBonesEvent.ts
- Phaser/Demos/src/InverseKinematics.ts
- Phaser/Demos/src/PerformanceTest.ts
- Phaser/Demos/src/ReplaceAnimation.ts
- Phaser/Demos/src/ReplaceSlotDisplay.ts

</details>



This document provides a comprehensive guide to the demonstration applications and example code included with the DragonBones JavaScript runtime. These demos showcase various features and integration patterns across multiple game frameworks, serving as both learning resources and implementation references.

For information about building and compiling these demos, see [Build System and Tools](#4). For details on framework-specific integration patterns, see [Engine Integrations](#3).

## Demo System Architecture

The DragonBones repository includes demonstration applications for each supported framework, organized in framework-specific folders with common architectural patterns.

```mermaid
graph TB
    subgraph "Demo Categories"
        BASIC["Basic Features<br/>HelloDragonBones<br/>AnimationBase<br/>DragonBonesEvent"]
        ADVANCED["Advanced Animation<br/>AnimationLayer<br/>ReplaceAnimation<br/>BoneOffset"]
        INTERACTIVE["Interactive Features<br/>ReplaceSlotDisplay<br/>InverseKinematics<br/>BoundingBox"]
        PERFORMANCE["Performance<br/>PerformanceTest<br/>CoreElement Game"]
    end
    
    subgraph "Framework Implementations"
        EGRET_DEMOS["Egret/Demos/<br/>Main.ts entry point"]
        PHASER_DEMOS["Phaser/Demos/<br/>index.html entry point"]
        COCOS_DEMOS["Cocos/Demos/<br/>Scene-based demos"]
    end
    
    subgraph "Common Demo Structure"
        BASE_DEMO["BaseDemo<br/>Common functionality"]
        RESOURCE_LOADING["Asset Loading<br/>DragonBones data files"]
        INPUT_HANDLING["Input Management<br/>Touch/mouse interaction"]
        DISPLAY_MANAGEMENT["Display Setup<br/>Camera positioning"]
    end
    
    BASIC --> EGRET_DEMOS
    BASIC --> PHASER_DEMOS
    BASIC --> COCOS_DEMOS
    
    ADVANCED --> EGRET_DEMOS
    ADVANCED --> PHASER_DEMOS
    ADVANCED --> COCOS_DEMOS
    
    INTERACTIVE --> EGRET_DEMOS
    INTERACTIVE --> PHASER_DEMOS
    INTERACTIVE --> COCOS_DEMOS
    
    PERFORMANCE --> EGRET_DEMOS
    PERFORMANCE --> PHASER_DEMOS
    
    EGRET_DEMOS --> BASE_DEMO
    PHASER_DEMOS --> BASE_DEMO
    COCOS_DEMOS --> BASE_DEMO
    
    BASE_DEMO --> RESOURCE_LOADING
    BASE_DEMO --> INPUT_HANDLING
    BASE_DEMO --> DISPLAY_MANAGEMENT
```

**Sources:** [Egret/Demos/src/Main.ts:1-20](), [Phaser/Demos/index.html:49-60](), [Phaser/Demos/src/ReplaceSlotDisplay.ts:1-12]()

## Framework-Specific Demo Implementations

### Egret Demo System

The Egret demonstration system uses a single entry point that instantiates different demo classes through selective imports.

```mermaid
graph TB
    subgraph "Egret Demo Structure"
        MAIN["Main.ts<br/>Entry Point"]
        HELLO["HelloDragonBones<br/>Basic animation"]
        ANIM_BASE["AnimationBase<br/>Animation control"]
        EVENTS["DragonBonesEvent<br/>Event handling"]
        LAYERS["AnimationLayer<br/>Animation mixing"]
        OFFSET["BoneOffset<br/>Bone manipulation"]
        IK["InverseKinematics<br/>IK constraints"]
        BBOX["BoundingBox<br/>Collision detection"]
        TEXTURE["MultiTextureAltas<br/>Multiple textures"]
        SLOT["ReplaceSlotDisplay<br/>Dynamic slots"]
        SKIN["ReplaceSkin<br/>Skin swapping"]
        REPLACE_ANIM["ReplaceAnimation<br/>Animation replacement"]
        GAME["coreElement.Game<br/>Complex game example"]
        EYE["EyeTracking<br/>Interactive tracking"]
        PERF["PerformanceTest<br/>Stress testing"]
    end
    
    subgraph "Egret Framework Integration"
        EGRET_FACTORY["egret.DisplayObjectContainer<br/>Scene management"]
        EGRET_PROPS["egretProperties.json<br/>Module configuration"]
        EGRET_BUILD["Build System<br/>TypeScript compilation"]
    end
    
    MAIN --> HELLO
    MAIN --> ANIM_BASE
    MAIN --> EVENTS
    MAIN --> LAYERS
    MAIN --> OFFSET
    MAIN --> IK
    MAIN --> BBOX
    MAIN --> TEXTURE
    MAIN --> SLOT
    MAIN --> SKIN
    MAIN --> REPLACE_ANIM
    MAIN --> GAME
    MAIN --> EYE
    MAIN --> PERF
    
    HELLO --> EGRET_FACTORY
    EGRET_PROPS --> EGRET_BUILD
    EGRET_BUILD --> EGRET_FACTORY
```

**Sources:** [Egret/Demos/src/Main.ts:1-20](), [Egret/Demos/egretProperties.json:11-23]()

### Phaser Demo System

The Phaser demonstrations use individual scene classes with HTML-based configuration and asset loading.

| Demo Class | File | Primary Feature |
|------------|------|-----------------|
| `HelloDragonBones` | `src/HelloDragonBones.ts` | Basic armature display |
| `ReplaceSlotDisplay` | `src/ReplaceSlotDisplay.ts` | Dynamic slot replacement |
| `ReplaceAnimation` | `src/ReplaceAnimation.ts` | Animation data replacement |
| `CoreElement.Game` | `src/CoreElement.ts` | Complex game mechanics |
| `PerformanceTest` | `src/PerformanceTest.ts` | Multi-armature performance |
| `BoundingBox` | `src/BoundingBox.ts` | Collision detection |
| `InverseKinematics` | `src/InverseKinematics.ts` | IK constraint system |

**Sources:** [Phaser/Demos/index.html:13-24](), [Phaser/Demos/src/ReplaceSlotDisplay.ts:1-11]()

## Core Demo Features

### Asset Loading and Management

Each demo framework implements asset loading patterns specific to their target engine:

```mermaid
graph LR
    subgraph "Phaser Asset Loading"
        PHASER_PRELOAD["preload()<br/>Asset registration"]
        PHASER_LOADER["this.load.dragonbone()<br/>Multi-file loading"]
        PHASER_FACTORY["this.dragonbone.factory<br/>Runtime factory"]
    end
    
    subgraph "Asset Types"
        TEXTURE["Texture Atlas<br/>_tex.png"]
        ATLAS_JSON["Atlas Data<br/>_tex.json"]
        SKELETON["Skeleton Data<br/>_ske.json/.dbbin"]
    end
    
    subgraph "DragonBones Integration"
        FACTORY_BUILD["factory.buildArmature()<br/>Armature creation"]
        ARMATURE_DISPLAY["ArmatureDisplay<br/>Renderable object"]
        ANIMATION_PLAY["animation.play()<br/>Animation control"]
    end
    
    PHASER_PRELOAD --> PHASER_LOADER
    PHASER_LOADER --> TEXTURE
    PHASER_LOADER --> ATLAS_JSON
    PHASER_LOADER --> SKELETON
    
    TEXTURE --> PHASER_FACTORY
    ATLAS_JSON --> PHASER_FACTORY
    SKELETON --> PHASER_FACTORY
    
    PHASER_FACTORY --> FACTORY_BUILD
    FACTORY_BUILD --> ARMATURE_DISPLAY
    ARMATURE_DISPLAY --> ANIMATION_PLAY
```

**Sources:** [Phaser/Demos/src/ReplaceSlotDisplay.ts:17-28](), [Phaser/Demos/src/ReplaceAnimation.ts:14-19]()

### Interactive Demo Patterns

The demonstration applications implement common interaction patterns for controlling DragonBones animations:

```mermaid
graph TB
    subgraph "Input Handling Patterns"
        POINTER_DOWN["pointerdown Event<br/>Touch/click detection"]
        KEYBOARD["KeyboardEvent<br/>WASD movement"]
        DRAG["DragHelper<br/>Object dragging"]
    end
    
    subgraph "Animation Control"
        FADE_IN["animation.fadeIn()<br/>Animation transitions"]
        PLAY["animation.play()<br/>Direct playback"]
        GET_STATE["animation.getState()<br/>State queries"]
        TIME_SCALE["animationState.timeScale<br/>Speed control"]
    end
    
    subgraph "Armature Manipulation"
        BONE_OFFSET["bone.offset<br/>Transform modification"]
        SLOT_DISPLAY["slot.display<br/>Display replacement"]
        FLIP_X["armature.flipX<br/>Horizontal flip"]
        INVALID_UPDATE["bone.invalidUpdate()<br/>Force update"]
    end
    
    POINTER_DOWN --> FADE_IN
    KEYBOARD --> PLAY
    DRAG --> BONE_OFFSET
    
    FADE_IN --> GET_STATE
    PLAY --> TIME_SCALE
    
    BONE_OFFSET --> INVALID_UPDATE
    SLOT_DISPLAY --> INVALID_UPDATE
    FLIP_X --> INVALID_UPDATE
```

**Sources:** [Phaser/Demos/src/ReplaceSlotDisplay.ts:44-52](), [Phaser/Demos/src/CoreElement.ts:67-112](), [Phaser/Demos/src/BoneOffset.ts:44-58]()

## Advanced Demo Examples

### Slot Display Replacement Demo

The `ReplaceSlotDisplay` demonstration shows dynamic slot content replacement and custom display object integration:

```mermaid
graph LR
    subgraph "Slot Replacement Workflow"
        INPUT["User Input<br/>Touch detection"]
        WEAPON_LOGIC["Weapon Selection<br/>Array cycling"]
        FACTORY_REPLACE["factory.replaceSlotDisplay()<br/>Asset replacement"]
        DISPLAY_INDEX["slot.displayIndex<br/>Direct index"]
        CUSTOM_DISPLAY["Custom Display<br/>Text object integration"]
    end
    
    subgraph "Implementation Details"
        WEAPON_LIST["WEAPON_RIGHT_LIST<br/>Static weapon array"]
        SLOT_ACCESS["armature.getSlot()<br/>Slot retrieval"]
        SKEW_EXTEND["extendSkew()<br/>Custom object support"]
        RAW_DISPLAY["slot.rawDisplay<br/>Original content"]
    end
    
    INPUT --> WEAPON_LOGIC
    WEAPON_LOGIC --> FACTORY_REPLACE
    WEAPON_LOGIC --> DISPLAY_INDEX
    WEAPON_LOGIC --> CUSTOM_DISPLAY
    
    FACTORY_REPLACE --> WEAPON_LIST
    DISPLAY_INDEX --> SLOT_ACCESS
    CUSTOM_DISPLAY --> SKEW_EXTEND
    CUSTOM_DISPLAY --> RAW_DISPLAY
```

**Sources:** [Phaser/Demos/src/ReplaceSlotDisplay.ts:57-89](), [Phaser/Demos/src/ReplaceSlotDisplay.ts:2-3]()

### Performance Testing Demo

The `PerformanceTest` demonstrates large-scale armature management and optimization techniques:

| Performance Feature | Implementation | Purpose |
|---------------------|----------------|---------|
| Armature Creation | `add.armature()` in batches | Stress testing object creation |
| Cache Frame Rate | `armature.cacheFrameRate = 24` | Animation optimization |
| Object Pooling | `BaseObject.clearPool()` | Memory management |
| Dynamic Scaling | Grid-based positioning | Visual organization |
| FPS Monitoring | `game.loop.actualFps` | Performance measurement |

**Sources:** [Phaser/Demos/src/PerformanceTest.ts:80-87](), [Phaser/Demos/src/PerformanceTest.ts:98-101]()

### Complex Game Example (CoreElement)

The `CoreElement` namespace demonstrates a complete game implementation with multiple advanced features:

```mermaid
graph TB
    subgraph "Game Architecture"
        GAME_CLASS["Game Class<br/>Scene management"]
        MECHA_CLASS["Mecha Class<br/>Player character"]
        BULLET_CLASS["Bullet Class<br/>Projectile system"]
    end
    
    subgraph "Animation Systems"
        NORMAL_GROUP["NORMAL_ANIMATION_GROUP<br/>Base animations"]
        AIM_GROUP["AIM_ANIMATION_GROUP<br/>Aiming system"]
        ATTACK_GROUP["ATTACK_ANIMATION_GROUP<br/>Combat animations"]
    end
    
    subgraph "Weapon Management"
        WEAPON_L_LIST["WEAPON_L_LIST<br/>Left hand weapons"]
        WEAPON_R_LIST["WEAPON_R_LIST<br/>Right hand weapons"]
        CHILD_ARMATURE["slot.childArmature<br/>Weapon attachment"]
    end
    
    subgraph "Physics and Movement"
        GRAVITY["Game.G = 0.6<br/>Gravity constant"]
        SPEED_CONTROL["Speed calculations<br/>Movement system"]
        COLLISION["Ground collision<br/>Game.GROUND"]
    end
    
    GAME_CLASS --> MECHA_CLASS
    GAME_CLASS --> BULLET_CLASS
    
    MECHA_CLASS --> NORMAL_GROUP
    MECHA_CLASS --> AIM_GROUP
    MECHA_CLASS --> ATTACK_GROUP
    
    MECHA_CLASS --> WEAPON_L_LIST
    MECHA_CLASS --> WEAPON_R_LIST
    MECHA_CLASS --> CHILD_ARMATURE
    
    MECHA_CLASS --> GRAVITY
    MECHA_CLASS --> SPEED_CONTROL
    MECHA_CLASS --> COLLISION
```

**Sources:** [Phaser/Demos/src/CoreElement.ts:6-19](), [Phaser/Demos/src/CoreElement.ts:139-144](), [Phaser/Demos/src/CoreElement.ts:234-262]()

### Inverse Kinematics Demo

The `InverseKinematics` example demonstrates advanced bone constraint systems and procedural animation:

```mermaid
graph LR
    subgraph "IK System Components"
        TARGET["_target Vector2<br/>Mouse position"]
        AIM_STATE["_aimState<br/>Animation state"]
        FOOT_BONES["Foot bones<br/>IK targets"]
        FLOOR_BOARD["_floorBoardBone<br/>Platform rotation"]
    end
    
    subgraph "IK Calculations"
        AIM_RADIAN["_aimRadian<br/>Angle calculation"]
        OFFSET_ROTATION["_offsetRotation<br/>Platform angle"]
        FACE_DIR["_faceDir<br/>Direction facing"]
        PROGRESS["Animation progress<br/>Time calculation"]
    end
    
    subgraph "Bone Updates"
        BONE_OFFSET["bone.offset<br/>Transform modification"]
        INVALID_UPDATE["bone.invalidUpdate()<br/>Force recalculation"]
        CURRENT_TIME["animationState.currentTime<br/>Manual timing"]
    end
    
    TARGET --> AIM_RADIAN
    AIM_RADIAN --> FACE_DIR
    AIM_RADIAN --> PROGRESS
    
    FLOOR_BOARD --> OFFSET_ROTATION
    OFFSET_ROTATION --> FOOT_BONES
    
    PROGRESS --> CURRENT_TIME
    FOOT_BONES --> BONE_OFFSET
    BONE_OFFSET --> INVALID_UPDATE
    AIM_STATE --> CURRENT_TIME
```

**Sources:** [Phaser/Demos/src/InverseKinematics.ts:75-97](), [Phaser/Demos/src/InverseKinematics.ts:99-123]()

## Running and Using Demos

### Build Requirements

Each framework demo requires its respective build environment and dependencies:

| Framework | Build Tool | Entry Point | Output |
|-----------|------------|-------------|---------|
| Egret | Egret Wing IDE | `Main.ts` | Compiled project |
| Phaser | Web server | `index.html` | Browser execution |
| Cocos Creator | Cocos Creator Editor | Scene files | Native/web builds |

### Demo Navigation

Most demos implement common navigation patterns:

- **Touch/Click**: Primary interaction method
- **Keyboard**: Movement and feature toggling (where applicable)
- **Drag**: Object manipulation (IK, bounding box demos)

**Sources:** [Phaser/Demos/index.html:28-62](), [Egret/Demos/template/web/index.html:67-85]()

---

# Page: Egret Demos

# Egret Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Egret/Demos/egretProperties.json
- Egret/Demos/src/Main.ts
- Egret/Demos/template/runtime/native_require.js
- Egret/Demos/template/web/index.html

</details>



This document covers the collection of demonstration applications that showcase DragonBones functionality within the Egret game framework. These demos serve as working examples of various DragonBones features including basic animation, advanced constraints, performance optimization, and interactive behaviors.

For information about other framework demos, see [Phaser Demos](#5.2) and [Cocos Creator Demos](#5.3). For details about the Egret integration itself, see [Egret Integration](#3.1).

## Demo Application Structure

The Egret demos are organized as a single Egret project that contains multiple demonstration classes. The main entry point allows switching between different demos by uncommenting the desired demo class instantiation.

### Demo Entry Point Architecture

```mermaid
graph TB
    Main["Main class<br/>(egret.DisplayObjectContainer)"] --> HelloDragonBones["HelloDragonBones<br/>(Active Demo)"]
    Main -.-> AnimationBase["AnimationBase<br/>(Commented)"]
    Main -.-> DragonBonesEvent["DragonBonesEvent<br/>(Commented)"]
    Main -.-> AnimationLayer["AnimationLayer<br/>(Commented)"]
    Main -.-> BoneOffset["BoneOffset<br/>(Commented)"]
    Main -.-> InverseKinematics["InverseKinematics<br/>(Commented)"]
    Main -.-> BoundingBox["BoundingBox<br/>(Commented)"]
    Main -.-> MultiTextureAltas["MultiTextureAltas<br/>(Commented)"]
    Main -.-> ReplaceSlotDisplay["ReplaceSlotDisplay<br/>(Commented)"]
    Main -.-> ReplaceSkin["ReplaceSkin<br/>(Commented)"]
    Main -.-> ReplaceAnimation["ReplaceAnimation<br/>(Commented)"]
    Main -.-> CoreElementGame["coreElement.Game<br/>(Commented)"]
    Main -.-> EyeTracking["EyeTracking<br/>(Commented)"]
    Main -.-> PerformanceTest["PerformanceTest<br/>(Commented)"]
    
    style Main fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HelloDragonBones fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

**Sources:** [Egret/Demos/src/Main.ts:1-20]()

### Project Configuration Structure

```mermaid
graph LR
    subgraph "Egret Project Configuration"
        EgretProps["egretProperties.json"]
        Modules["modules[]"]
        DragonBonesModule["dragonBones module<br/>path: ../4.x/out/"]
        EgretModule["egret module"]
        ResModule["res module"]
    end
    
    subgraph "Runtime Loading"
        NativeRequire["native_require.js"]
        GameFileList["game_file_list[]"]
        DragonBonesLib["dragonBones.js"]
        CompiledDemos["bin-debug/*.js"]
    end
    
    subgraph "Web Template"
        IndexHTML["index.html"]
        EgretPlayer["egret-player div"]
        ManifestLoader["manifest.json loader"]
    end
    
    EgretProps --> Modules
    Modules --> DragonBonesModule
    Modules --> EgretModule  
    Modules --> ResModule
    
    NativeRequire --> GameFileList
    GameFileList --> DragonBonesLib
    GameFileList --> CompiledDemos
    
    IndexHTML --> EgretPlayer
    IndexHTML --> ManifestLoader
```

**Sources:** [Egret/Demos/egretProperties.json:10-22](), [Egret/Demos/template/runtime/native_require.js:2-27](), [Egret/Demos/template/web/index.html:26-36]()

## Available Demo Classes

The demos are organized by functionality, with each class demonstrating specific DragonBones features:

| Demo Class | Purpose | Key Features |
|------------|---------|--------------|
| `HelloDragonBones` | Basic setup and animation | Simple armature creation and playback |
| `AnimationBase` | Core animation features | Animation states, mixing, transitions |
| `DragonBonesEvent` | Event system | Animation events, frame events, custom events |
| `AnimationLayer` | Layer management | Multiple animation layers, blending |
| `BoneOffset` | Bone manipulation | Runtime bone positioning and rotation |
| `InverseKinematics` | IK constraints | Interactive IK chains, target following |
| `BoundingBox` | Collision detection | Bounding box slots, hit testing |
| `MultiTextureAltas` | Multi-texture support | Texture atlas switching, optimization |
| `ReplaceSlotDisplay` | Slot manipulation | Runtime display object replacement |
| `ReplaceSkin` | Skin system | Dynamic skin switching, customization |
| `ReplaceAnimation` | Animation replacement | Runtime animation data swapping |
| `coreElement.Game` | Game integration | Complete game example with DragonBones |
| `EyeTracking` | Interactive features | Mouse/touch-based bone following |
| `PerformanceTest` | Performance benchmarking | Multiple armatures, stress testing |

**Sources:** [Egret/Demos/src/Main.ts:5-18](), [Egret/Demos/template/runtime/native_require.js:10-26]()

## Running the Demos

### Development Setup

The demos use standard Egret development workflow with DragonBones as an external module dependency:

1. **Module Configuration**: The `dragonBones` module references the compiled output from `../4.x/out/`
2. **Demo Selection**: Modify [Egret/Demos/src/Main.ts:5-18]() to uncomment the desired demo class
3. **Compilation**: Use Egret's build system to compile TypeScript sources to JavaScript
4. **Execution**: Run via web server or Egret's native runtime

### Runtime Configuration

| Platform | Configuration File | Key Settings |
|----------|-------------------|--------------|
| Web | `index.html` | `data-entry-class="Main"`, WebGL rendering, 60fps |
| Native | `native_require.js` | File loading order, native player options |
| Both | `egretProperties.json` | Egret version 5.0.7, module dependencies |

**Sources:** [Egret/Demos/template/web/index.html:27-36](), [Egret/Demos/template/runtime/native_require.js:49-71](), [Egret/Demos/egretProperties.json:10-22]()

### Build System Integration

```mermaid
graph TD
    subgraph "Source Files"
        MainTS["Main.ts"]
        DemoClasses["Demo Classes<br/>(*.ts files)"]
        BaseDemo["BaseDemo.js"]
    end
    
    subgraph "Egret Build Process"
        TSCompiler["TypeScript Compiler"]
        BinDebug["bin-debug/ output"]
        Manifest["manifest.json generation"]
    end
    
    subgraph "Runtime Loading"
        RequireJS["native_require.js<br/>game_file_list"]
        WebLoader["index.html<br/>script loader"]
        EgretRuntime["egret.runEgret()"]
    end
    
    subgraph "DragonBones Integration"
        DBModule["dragonBones module<br/>from ../4.x/out/"]
        DBLib["dragonBones.js"]
    end
    
    MainTS --> TSCompiler
    DemoClasses --> TSCompiler
    TSCompiler --> BinDebug
    BinDebug --> Manifest
    
    BinDebug --> RequireJS
    Manifest --> WebLoader
    RequireJS --> EgretRuntime
    WebLoader --> EgretRuntime
    
    DBModule --> DBLib
    DBLib --> EgretRuntime
    
    style EgretRuntime fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style DBLib fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [Egret/Demos/template/runtime/native_require.js:33-47](), [Egret/Demos/template/web/index.html:67-82](), [Egret/Demos/egretProperties.json:16-18]()

## Demo Execution Environment

The demos run within the Egret framework environment with specific configurations:

- **Frame Rate**: 60 FPS for smooth animation playback
- **Render Mode**: WebGL for web deployment, native rendering for mobile
- **Content Dimensions**: 800x600 for web, 1136x640 for native
- **Scale Mode**: `showAll` for web, `noBorder` for native to handle different screen sizes
- **Multi-touch**: Support for up to 2 simultaneous touch points

Each demo extends the base Egret display object system and integrates with the DragonBones factory pattern for armature creation and management.

**Sources:** [Egret/Demos/template/web/index.html:30-36](), [Egret/Demos/template/runtime/native_require.js:50-65]()

---

# Page: Phaser Demos

# Phaser Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Phaser/3.x/types/phaser.d.ts
- Phaser/Demos/index.html
- Phaser/Demos/libs/phaser/phaser.d.ts
- Phaser/Demos/libs/phaser/phaser.js
- Phaser/Demos/package.json
- Phaser/Demos/src/AnimationBase.ts
- Phaser/Demos/src/AnimationLayer.ts
- Phaser/Demos/src/BoneOffset.ts
- Phaser/Demos/src/BoundingBox.ts
- Phaser/Demos/src/CoreElement.ts
- Phaser/Demos/src/DragonBonesEvent.ts
- Phaser/Demos/src/InverseKinematics.ts
- Phaser/Demos/src/PerformanceTest.ts
- Phaser/Demos/src/ReplaceAnimation.ts
- Phaser/Demos/src/ReplaceSlotDisplay.ts

</details>



This section covers the collection of interactive demonstrations that showcase DragonBones integration with the Phaser framework. These demos illustrate practical usage patterns, performance optimization techniques, and advanced features of the DragonBones skeletal animation system within Phaser games.

For information about the underlying Phaser integration architecture, see [3.3](#3.3). For details about the core DragonBones animation system, see [2](#2).

## Overview

The Phaser demos provide hands-on examples of DragonBones functionality, organized as a collection of standalone scenes that can be launched from a single HTML interface. Each demo focuses on specific aspects of skeletal animation, from basic playback to advanced features like inverse kinematics and performance optimization.

### Demo Structure

```mermaid
graph TD
    subgraph "Demo Framework"
        HTML["index.html<br/>Demo Launcher"]
        BASE["BaseDemo<br/>Common Demo Logic"]
        CONFIG["Phaser.Game Config<br/>Plugin Setup"]
    end
    
    subgraph "Core Demos"
        HELLO["HelloDragonBones<br/>Basic Setup"]
        ANIM_BASE["AnimationBase<br/>Animation Control"]
        EVENTS["DragonBonesEvent<br/>Event Handling"]
    end
    
    subgraph "Advanced Features"
        SLOT_REPLACE["ReplaceSlotDisplay<br/>Slot Manipulation"]
        ANIM_REPLACE["ReplaceAnimation<br/>Animation Swapping"]
        LAYERS["AnimationLayer<br/>Bone Masking"]
        BONE_OFFSET["BoneOffset<br/>Transform Manipulation"]
        IK["InverseKinematics<br/>IK Constraints"]
        BBOX["BoundingBox<br/>Collision Detection"]
    end
    
    subgraph "Complex Examples"
        CORE["CoreElement<br/>Full Game Example"]
        PERF["PerformanceTest<br/>Stress Testing"]
    end
    
    HTML --> CONFIG
    CONFIG --> BASE
    BASE --> HELLO
    BASE --> ANIM_BASE
    BASE --> EVENTS
    BASE --> SLOT_REPLACE
    BASE --> ANIM_REPLACE
    BASE --> LAYERS
    BASE --> BONE_OFFSET
    BASE --> IK
    BASE --> BBOX
    BASE --> CORE
    BASE --> PERF
```

Sources: [Phaser/Demos/index.html:1-64](), [Phaser/Demos/src/]()

## Demo Launcher and Configuration

The demo system uses a single HTML page that configures a Phaser game instance with the DragonBones plugin and allows switching between different demo scenes.

### Plugin Registration

The launcher configures the DragonBones scene plugin for Phaser integration:

```mermaid
graph LR
    subgraph "Phaser Configuration"
        CONFIG["Phaser.Game Config"]
        PLUGINS["plugins.scene"]
        DB_PLUGIN["DragonBonesScenePlugin"]
    end
    
    subgraph "Demo Selection"
        SCENES["Available Scenes"]
        HELLO_DEMO["HelloDragonBones"]
        ANIM_DEMO["AnimationBase"]
        REPLACE_DEMO["ReplaceSlotDisplay"]
        OTHER_DEMOS["Other Demo Classes"]
    end
    
    CONFIG --> PLUGINS
    PLUGINS --> DB_PLUGIN
    DB_PLUGIN --> SCENES
    SCENES --> HELLO_DEMO
    SCENES --> ANIM_DEMO
    SCENES --> REPLACE_DEMO
    SCENES --> OTHER_DEMOS
```

Sources: [Phaser/Demos/index.html:43-47](), [Phaser/Demos/index.html:49-59]()

## Basic Animation Demos

### HelloDragonBones - Foundation Demo
The simplest demonstration showing basic armature creation and animation playback.

### AnimationBase - Interactive Control
Demonstrates manual animation progress control and event handling:

| Feature | Implementation | Code Reference |
|---------|---------------|----------------|
| Progress Control | `gotoAndStopByProgress()` | [AnimationBase.ts:47]() |
| Animation State | `getState()` and `currentTime` | [AnimationBase.ts:58-59]() |
| Event Listeners | `addDBEventListener()` | [AnimationBase.ts:25-32]() |
| Input Handling | Touch/mouse interaction | [AnimationBase.ts:44-60]() |

Sources: [Phaser/Demos/src/AnimationBase.ts:1-67]()

### DragonBonesEvent - Event System
Shows comprehensive event handling for animation lifecycle events.

```mermaid
graph TD
    subgraph "Event Types"
        START["EventObject.START"]
        COMPLETE["EventObject.COMPLETE"]
        LOOP["EventObject.LOOP_COMPLETE"]
        FADE_IN["EventObject.FADE_IN"]
        FADE_OUT["EventObject.FADE_OUT"]
        FRAME["EventObject.FRAME_EVENT"]
    end
    
    subgraph "Event Handler"
        HANDLER["_animationEventHandler"]
        CONSOLE["console.log output"]
    end
    
    START --> HANDLER
    COMPLETE --> HANDLER
    LOOP --> HANDLER
    FADE_IN --> HANDLER
    FADE_OUT --> HANDLER
    FRAME --> HANDLER
    HANDLER --> CONSOLE
```

Sources: [Phaser/Demos/src/DragonBonesEvent.ts:1-43]()

## Advanced Feature Demos

### ReplaceSlotDisplay - Dynamic Content Swapping
Demonstrates runtime replacement of slot content with different display objects and custom Phaser objects.

Key capabilities shown:
- **Slot Display Cycling**: Using `displayIndex` to switch between predefined displays
- **Cross-Armature Display**: `replaceSlotDisplay()` to use displays from other armatures  
- **Custom Display Objects**: Integrating Phaser `Text` objects with DragonBones slots
- **Skew Component Mixing**: `extendSkew()` to add transformation support to custom displays

```mermaid
graph LR
    subgraph "Display Replacement Methods"
        INDEX["slot.displayIndex<br/>Built-in Displays"]
        REPLACE["factory.replaceSlotDisplay<br/>Cross-Armature"]
        CUSTOM["slot.display = customObject<br/>Phaser Objects"]
    end
    
    subgraph "Requirements"
        SKEW["dragonBones.phaser.util.extendSkew"]
        PIPELINE["PhaserTextureTintPipeline"]
    end
    
    CUSTOM --> SKEW
    CUSTOM --> PIPELINE
```

Sources: [Phaser/Demos/src/ReplaceSlotDisplay.ts:1-91]()

### ReplaceAnimation - Animation Data Sharing
Shows how to share animation data between different armatures using `replaceAnimation()`.

### AnimationLayer - Bone Masking
Demonstrates layered animations with selective bone inclusion using `addBoneMask()`.

Sources: [Phaser/Demos/src/AnimationLayer.ts:1-40](), [Phaser/Demos/src/ReplaceAnimation.ts:1-74]()

## Transform and Physics Demos

### BoneOffset - Runtime Bone Manipulation
Illustrates direct bone transformation without keyframe animation:

| Transform Property | Usage | Purpose |
|-------------------|-------|---------|
| `bone.offset.scaleX` | Distance scaling | Bullet travel distance |
| `bone.offset.rotation` | Direction setting | Aim angle |
| `bone.offset.skew` | Visual variation | Random skewing |
| `invalidUpdate()` | Force refresh | Apply changes immediately |

### InverseKinematics - IK Constraints
Complex demo showing foot IK on sloped surfaces and aim IK for upper body targeting.

```mermaid
graph TD
    subgraph "IK Systems"
        AIM_IK["Aim IK<br/>_updateAim()"]
        FOOT_IK["Foot IK<br/>_updateFoot()"]
    end
    
    subgraph "IK Targets"
        MOUSE_TARGET["Mouse Position<br/>_target Vector2"]
        FLOOR_TARGET["Floor Board Angle<br/>_circleBone.global"]
    end
    
    subgraph "Affected Bones"
        CHEST["_chestBone<br/>Aim Direction"]
        LEFT_FOOT["_leftFootBone<br/>Slope Adaptation"]
        RIGHT_FOOT["_rightFootBone<br/>Slope Adaptation"]
    end
    
    MOUSE_TARGET --> AIM_IK
    AIM_IK --> CHEST
    FLOOR_TARGET --> FOOT_IK
    FOOT_IK --> LEFT_FOOT
    FOOT_IK --> RIGHT_FOOT
```

Sources: [Phaser/Demos/src/BoneOffset.ts:1-60](), [Phaser/Demos/src/InverseKinematics.ts:1-125]()

### BoundingBox - Collision Detection
Demonstrates armature collision detection methods:
- `containsPoint()` for point-in-armature testing
- `intersectsSegment()` for line-armature intersection
- Debug visualization with `debugDraw = true`

Sources: [Phaser/Demos/src/BoundingBox.ts:1-142]()

## Complex Integration Examples

### CoreElement - Complete Game System
The most comprehensive demo implementing a full side-scrolling shooter with multiple interconnected systems:

```mermaid
graph TD
    subgraph "Game Systems"
        GAME["coreElement.Game<br/>Main Controller"]
        MECHA["Mecha Class<br/>Player Character"]
        BULLET["Bullet Class<br/>Projectile System"]
    end
    
    subgraph "Character Features"
        MOVEMENT["Movement System<br/>move(), jump(), squat()"]
        AIMING["Aim System<br/>aim(), _updateAim()"]
        WEAPONS["Weapon System<br/>switchWeaponL/R()"]
        SKINS["Skin System<br/>switchSkin()"]
        ATTACK["Attack System<br/>attack(), _updateAttack()"]
    end
    
    subgraph "Animation Layers"
        NORMAL["NORMAL_ANIMATION_GROUP"]
        AIM_GROUP["AIM_ANIMATION_GROUP"] 
        ATTACK_GROUP["ATTACK_ANIMATION_GROUP"]
    end
    
    GAME --> MECHA
    GAME --> BULLET
    MECHA --> MOVEMENT
    MECHA --> AIMING
    MECHA --> WEAPONS
    MECHA --> SKINS
    MECHA --> ATTACK
    MOVEMENT --> NORMAL
    AIMING --> AIM_GROUP
    ATTACK --> ATTACK_GROUP
```

Key architectural patterns:
- **Animation Group Mixing**: Separate groups for movement, aiming, and attacking
- **Child Armature Management**: Weapons as child armatures in slots
- **Event-Driven Actions**: Frame events trigger bullet spawning
- **State Management**: Complex state tracking for movement and combat

### PerformanceTest - Optimization Patterns
Stress testing demo for performance optimization:

| Optimization Technique | Implementation | Benefit |
|----------------------|----------------|---------|
| Frame Cache | `armature.cacheFrameRate = 24` | Reduced CPU usage |
| Object Pooling | `BaseObject.clearPool()` | Memory management |
| Batch Operations | Add/remove 10 at a time | Smooth performance |
| Factory Clearing | `factory.clear(true)` | Memory cleanup |

Sources: [Phaser/Demos/src/CoreElement.ts:1-546](), [Phaser/Demos/src/PerformanceTest.ts:1-131]()

## Build and Development Workflow

The demo system includes automated build processes for development:

| Script | Purpose | Command |
|--------|---------|---------|
| `start` | Development server | `tsc & npm run copyVer3 & anywhere` |
| `copyVer3` | Update DragonBones library | `copyfiles -u 3 ../3.x/out/* libs/dragonBones/` |
| `build` | TypeScript compilation | `tsc` |

Sources: [Phaser/Demos/package.json:5-12]()

---

# Page: Cocos Creator Demos

# Cocos Creator Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cocos/1.x/README.md
- Cocos/1.x/src/dragonBones/cocos/CocosArmatureComponent.ts
- Cocos/1.x/src/dragonBones/cocos/CocosAsset.ts
- Cocos/Demos/.gitignore
- Cocos/Demos/README.md
- Cocos/Demos/assets/Scene/01.HelloDragonBones.fire
- Cocos/Demos/assets/Script/DragHelper.ts
- Cocos/Demos/assets/Script/EyeTracking.ts
- Cocos/Demos/assets/Script/InverseKinematics.ts
- Cocos/Demos/assets/Script/MultiTextureAltas.ts
- Cocos/Demos/packages/dragonbones/assets/dragonBones.js
- Cocos/Demos/packages/dragonbones/assets/dragonBones.js.meta
- Cocos/Demos/packages/dragonbones/editor/dragonbones-asset.js
- Cocos/Demos/packages/dragonbones/editor/dragonbones-meta.js
- Cocos/Demos/packages/dragonbones/editor/polyfills.js
- Cocos/Demos/packages/dragonbones/main.js
- Cocos/Demos/packages/dragonbones/package.json
- Cocos/Demos/packages/dragonbones/scene.js

</details>



This document covers the Cocos Creator demonstration project for DragonBones, including the editor plugin integration, demo examples, and usage patterns. The demos showcase various DragonBones features within the Cocos Creator environment, demonstrating both runtime usage and editor workflow integration.

For information about the underlying Cocos Creator integration components, see [Cocos Creator Integration](#3.4). For other framework demos, see [Egret Demos](#5.1) and [Phaser Demos](#5.2).

## Demo Project Structure

The Cocos Creator demos are organized as a complete Cocos Creator project with an integrated DragonBones editor plugin. The project demonstrates both the runtime integration and the asset pipeline workflow.

```mermaid
graph TB
    subgraph "Demo Project Structure"
        PROJECT["Cocos Creator Project"]
        ASSETS["assets/"]
        PACKAGES["packages/"]
        
        subgraph "Asset Organization"
            SCENES["Scene/ - Demo Scenes"]
            SCRIPTS["Script/ - Demo Scripts"]
            RESOURCES["resources/ - DragonBones Assets"]
        end
        
        subgraph "Editor Plugin"
            PLUGIN["dragonbones/ - Editor Plugin"]
            MAIN["main.js - Plugin Entry"]
            SCENE_SCRIPT["scene.js - Scene Integration"]
            EDITOR_FILES["editor/ - Asset Processing"]
        end
        
        subgraph "Demo Scripts"
            MULTI_TEX["MultiTextureAltas.ts"]
            EYE_TRACK["EyeTracking.ts"]
            INVERSE_K["InverseKinematics.ts"]
            DRAG_HELP["DragHelper.ts"]
        end
    end
    
    PROJECT --> ASSETS
    PROJECT --> PACKAGES
    
    ASSETS --> SCENES
    ASSETS --> SCRIPTS
    ASSETS --> RESOURCES
    
    PACKAGES --> PLUGIN
    PLUGIN --> MAIN
    PLUGIN --> SCENE_SCRIPT
    PLUGIN --> EDITOR_FILES
    
    SCRIPTS --> MULTI_TEX
    SCRIPTS --> EYE_TRACK  
    SCRIPTS --> INVERSE_K
    SCRIPTS --> DRAG_HELP
```

Sources: [Cocos/Demos/README.md:1-28](), [Cocos/Demos/packages/dragonbones/package.json:1-11](), [Cocos/Demos/assets/Script/]()

## Editor Plugin Integration

The DragonBones Cocos Creator integration includes a comprehensive editor plugin that handles asset importing, processing, and scene integration. The plugin extends the Cocos Creator editor to recognize and process DragonBones files natively.

### Plugin Architecture

```mermaid
graph TB
    subgraph "Editor Integration Flow"
        JSON_FILE["DragonBones JSON Files"]
        META_PROCESSOR["DragonBonesMeta"]
        ASSET_CLASS["DragonBonesAsset"]
        EDITOR_DB["Editor AssetDB"]
        
        subgraph "Asset Processing Pipeline"
            VALIDATE["validate() - File Validation"]
            POST_IMPORT["postImport() - Asset Creation"]
            TEXTURE_LINK["Texture Linking"]
            ATLAS_SEARCH["searchAtlas() - Find Texture Atlas"]
        end
        
        subgraph "Runtime Integration"
            COMPONENT["CocosArmatureComponent"]
            FACTORY["CocosFactory"]
            SCENE_NODE["cc.Node Integration"]
        end
    end
    
    JSON_FILE --> VALIDATE
    VALIDATE --> POST_IMPORT
    POST_IMPORT --> ATLAS_SEARCH
    ATLAS_SEARCH --> TEXTURE_LINK
    
    POST_IMPORT --> ASSET_CLASS
    ASSET_CLASS --> EDITOR_DB
    
    EDITOR_DB --> COMPONENT
    COMPONENT --> FACTORY
    FACTORY --> SCENE_NODE
```

The plugin system consists of several key components:

| Component | File | Purpose |
|-----------|------|---------|
| `DragonBonesMeta` | [packages/dragonbones/editor/dragonbones-meta.js:32-85]() | Asset validation and import processing |
| `DragonBonesAsset` | [packages/dragonbones/editor/dragonbones-asset.js:42-64]() | Custom asset class for Cocos Creator |
| Plugin Entry | [packages/dragonbones/main.js:13-43]() | Main plugin registration and lifecycle |
| Scene Integration | [packages/dragonbones/scene.js:12-40]() | Scene editor integration |

Sources: [Cocos/Demos/packages/dragonbones/editor/dragonbones-meta.js:32-85](), [Cocos/Demos/packages/dragonbones/main.js:13-43](), [Cocos/Demos/packages/dragonbones/scene.js:12-40]()

### Asset Processing Workflow

The asset processing workflow automatically handles the conversion of DragonBones JSON files into Cocos Creator assets:

1. **File Validation**: The `validate()` method in `DragonBonesMeta` checks if a JSON file contains valid DragonBones armature data [packages/dragonbones/editor/dragonbones-meta.js:40-50]()
2. **Atlas Discovery**: The `searchAtlas()` function automatically locates corresponding texture atlas files [packages/dragonbones/editor/dragonbones-meta.js:12-24]()
3. **Asset Creation**: The `postImport()` method creates `DragonBonesAsset` instances with linked texture dependencies [packages/dragonbones/editor/dragonbones-meta.js:52-82]()
4. **Editor Integration**: Assets are registered with the Cocos Creator asset database for use in scenes

Sources: [Cocos/Demos/packages/dragonbones/editor/dragonbones-meta.js:12-82]()

## Demo Examples

The demonstration project includes several examples showcasing different DragonBones features and integration patterns within Cocos Creator.

### Multi-Texture Atlas Demo

The `MultiTextureAltas` demo demonstrates using different texture atlas scales and combinations for the same armature data.

```mermaid
graph LR
    subgraph "MultiTextureAltas Demo Flow"
        RESOURCES["Resource Loading"]
        FACTORY_PARSE["Factory Data Parsing"] 
        ARMATURE_BUILD["Armature Building"]
        ATLAS_VARIANTS["Atlas Scale Variants"]
        
        subgraph "Armature Instances"
            ARM_A["HD Armature + HD Atlas"]
            ARM_B["HD Armature + SD Atlas"]  
            ARM_C["SD Armature + HD Atlas"]
            ARM_D["SD Armature + SD Atlas"]
        end
        
        subgraph "Visual Effects"
            FLIP_X["Horizontal Flip"]
            FLIP_Y["Vertical Flip"]
            POSITIONING["Node Positioning"]
        end
    end
    
    RESOURCES --> FACTORY_PARSE
    FACTORY_PARSE --> ATLAS_VARIANTS
    ATLAS_VARIANTS --> ARMATURE_BUILD
    
    ARMATURE_BUILD --> ARM_A
    ARMATURE_BUILD --> ARM_B
    ARMATURE_BUILD --> ARM_C
    ARMATURE_BUILD --> ARM_D
    
    ARM_B --> FLIP_X
    ARM_C --> FLIP_Y
    ARM_D --> FLIP_X
    ARM_D --> FLIP_Y
    
    ARM_A --> POSITIONING
    ARM_B --> POSITIONING
    ARM_C --> POSITIONING
    ARM_D --> POSITIONING
```

Key implementation details:
- Uses `CocosFactory.factory` for creating armature components [assets/Script/MultiTextureAltas.ts:17]()
- Demonstrates scale parameter usage in `parseDragonBonesData()` and `parseTextureAtlasData()` [assets/Script/MultiTextureAltas.ts:18-21]()
- Shows armature flipping with `armature.flipX` and `armature.flipY` properties [assets/Script/MultiTextureAltas.ts:28-31]()

Sources: [Cocos/Demos/assets/Script/MultiTextureAltas.ts:1-73]()

### Eye Tracking Demo

The `EyeTracking` demo implements a sophisticated character animation system that responds to mouse movement, simulating eye and body tracking behavior.

```mermaid
graph TB
    subgraph "Eye Tracking System"
        MOUSE_INPUT["Mouse Movement Input"]
        TARGET_CALC["Target Position Calculation"]
        PARAM_MAPPING["Animation Parameter Mapping"]
        
        subgraph "Animation Parameters"
            ANGLE_PARAMS["PARAM_ANGLE_X/Y/Z"]
            EYE_PARAMS["PARAM_EYE_BALL_X/Y"]
            BODY_PARAMS["PARAM_BODY_X/Y/Z"]
            BODY_ANGLE["PARAM_BODY_ANGLE_X/Y/Z"]
            BREATH_PARAM["PARAM_BREATH"]
        end
        
        subgraph "Animation States"
            FADE_IN["animation.fadeIn()"]
            CURRENT_TIME["animationState.currentTime"]
            RESET_POSE["resetToPose = false"]
        end
    end
    
    MOUSE_INPUT --> TARGET_CALC
    TARGET_CALC --> PARAM_MAPPING
    
    PARAM_MAPPING --> ANGLE_PARAMS
    PARAM_MAPPING --> EYE_PARAMS
    PARAM_MAPPING --> BODY_PARAMS
    PARAM_MAPPING --> BODY_ANGLE
    PARAM_MAPPING --> BREATH_PARAM
    
    ANGLE_PARAMS --> FADE_IN
    EYE_PARAMS --> FADE_IN
    BODY_PARAMS --> FADE_IN
    BODY_ANGLE --> FADE_IN
    BREATH_PARAM --> FADE_IN
    
    FADE_IN --> CURRENT_TIME
    FADE_IN --> RESET_POSE
```

The demo uses multiple animation layers to control different aspects of character movement:
- Normalized position calculations based on armature canvas bounds [assets/Script/EyeTracking.ts:65-67]()
- Individual animation state control for each parameter [assets/Script/EyeTracking.ts:73-80]()
- Real-time animation time manipulation using `animationState.currentTime` [assets/Script/EyeTracking.ts:121]()

Sources: [Cocos/Demos/assets/Script/EyeTracking.ts:1-130]()

### Inverse Kinematics Demo

The `InverseKinematics` demo showcases advanced bone manipulation with real-time IK calculations and interactive dragging.

```mermaid
graph TB
    subgraph "IK Demo Components"
        MECHA["Mecha Armature"]
        FLOOR["Floor Board Armature"]
        TARGET_TRACK["Mouse Target Tracking"]
        
        subgraph "Bone References"
            CHEST["chestBone"]
            LEFT_FOOT["leftFootBone"]
            RIGHT_FOOT["rightFootBone"]
            CIRCLE["circleBone"]
            FLOOR_BOARD["floorBoardBone"]
        end
        
        subgraph "IK Calculations"
            AIM_UPDATE["_updateAim()"]
            FOOT_UPDATE["_updateFoot()"]
            OFFSET_CALC["Offset Calculations"]
        end
        
        subgraph "Interactive Features"
            DRAG_HELPER["DragHelper Integration"]
            BONE_DRAGGING["Interactive Bone Dragging"]
            OVERRIDE_MODE["OffsetMode.Override"]
        end
    end
    
    MECHA --> CHEST
    MECHA --> LEFT_FOOT
    MECHA --> RIGHT_FOOT
    
    FLOOR --> CIRCLE
    FLOOR --> FLOOR_BOARD
    
    TARGET_TRACK --> AIM_UPDATE
    CIRCLE --> FOOT_UPDATE
    
    AIM_UPDATE --> OFFSET_CALC
    FOOT_UPDATE --> OFFSET_CALC
    
    DRAG_HELPER --> BONE_DRAGGING
    BONE_DRAGGING --> OVERRIDE_MODE
```

Key IK implementation features:
- Real-time aim calculation based on mouse position [assets/Script/InverseKinematics.ts:72-94]()
- Floor angle compensation using trigonometric calculations [assets/Script/InverseKinematics.ts:96-120]()
- Interactive bone dragging through `DragHelper` utility [assets/Script/InverseKinematics.ts:59]()
- Bone offset manipulation with `OffsetMode.Override` [assets/Script/DragHelper.ts:26-30]()

Sources: [Cocos/Demos/assets/Script/InverseKinematics.ts:1-122](), [Cocos/Demos/assets/Script/DragHelper.ts:1-83]()

## Component Usage Patterns

The demos demonstrate common patterns for using `CocosArmatureComponent` within Cocos Creator projects.

### Factory-Based Creation Pattern

```mermaid
graph LR
    subgraph "Armature Creation Flow"
        FACTORY["CocosFactory.factory"]
        PARSE_DATA["parseDragonBonesData()"]
        PARSE_ATLAS["parseTextureAtlasData()"]
        BUILD_COMP["buildArmatureComponent()"]
        NODE_SETUP["Node Configuration"]
        SCENE_ADD["Add to Scene"]
    end
    
    FACTORY --> PARSE_DATA
    FACTORY --> PARSE_ATLAS
    PARSE_DATA --> BUILD_COMP
    PARSE_ATLAS --> BUILD_COMP
    BUILD_COMP --> NODE_SETUP
    NODE_SETUP --> SCENE_ADD
```

### Resource Loading Integration

All demos follow a consistent pattern for loading DragonBones resources using Cocos Creator's asset system:

1. **Resource URL Definition**: Using `cc.url.raw()` for resource paths
2. **Batch Loading**: Using `cc.loader.load()` with resource arrays
3. **Factory Registration**: Parsing data through `CocosFactory.factory`
4. **Component Creation**: Building armature components with appropriate parameters

Example pattern from multiple demos:
```typescript
const resources = [
    cc.url.raw("resources/skeleton_ske.json"),
    cc.url.raw("resources/texture_tex.json"), 
    cc.url.raw("resources/texture_tex.png")
];
cc.loader.load(resources, (err, assets) => {
    const factory = dragonBones.CocosFactory.factory;
    factory.parseDragonBonesData(cc.loader.getRes(resources[0]));
    factory.parseTextureAtlasData(cc.loader.getRes(resources[1]), cc.loader.getRes(resources[2]));
    this._armatureComponent = factory.buildArmatureComponent("armatureName");
});
```

Sources: [Cocos/Demos/assets/Script/MultiTextureAltas.ts:9-26](), [Cocos/Demos/assets/Script/EyeTracking.ts:22-42](), [Cocos/Demos/assets/Script/InverseKinematics.ts:19-35]()

### Animation Control Patterns

The demos showcase various animation control techniques:

| Pattern | Usage | Demo Example |
|---------|-------|--------------|
| Basic Playback | `animation.play(name)` | [MultiTextureAltas.ts:63]() |
| Loop Control | `playTimes = 0` for infinite | [MultiTextureAltas.ts:60]() |
| Layer Animation | `fadeIn()` with layer parameter | [EyeTracking.ts:75]() |
| Timeline Control | Direct `currentTime` manipulation | [EyeTracking.ts:121]() |
| State Management | `resetToPose = false` | [EyeTracking.ts:77]() |

Sources: [Cocos/Demos/assets/Script/MultiTextureAltas.ts:55-71](), [Cocos/Demos/assets/Script/EyeTracking.ts:73-122](), [Cocos/Demos/assets/Script/InverseKinematics.ts:43-46]()

---

# Page: Advanced Features Examples

# Advanced Features Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Egret/Demos/template/runtime/native_require.js
- Phaser/Demos/index.html
- Phaser/Demos/src/AnimationLayer.ts
- Phaser/Demos/src/BoneOffset.ts
- Phaser/Demos/src/BoundingBox.ts
- Phaser/Demos/src/CoreElement.ts
- Phaser/Demos/src/DragonBonesEvent.ts
- Phaser/Demos/src/InverseKinematics.ts
- Phaser/Demos/src/PerformanceTest.ts
- Phaser/Demos/src/ReplaceAnimation.ts
- Phaser/Demos/src/ReplaceSlotDisplay.ts

</details>



This document demonstrates advanced DragonBones features through practical examples, including slot display manipulation, animation layering, constraint systems, performance optimization, and complex game integration patterns. These examples go beyond basic animation playback to show sophisticated techniques for interactive applications and games.

For basic animation setup and playback, see [Basic Animation Examples](#5.1). For framework-specific integration details, see [Engine Integrations](#3).

## Slot Display Manipulation

DragonBones provides powerful slot display replacement capabilities that allow dynamic swapping of visual elements during runtime. This enables features like equipment changes, character customization, and interactive elements.

### Display Replacement Techniques

The slot system supports multiple approaches to display replacement:

| Technique | Method | Use Case |
|-----------|--------|----------|
| Display Index | `slot.displayIndex` | Cycling through predefined displays |
| Factory Replacement | `factory.replaceSlotDisplay()` | Cross-armature display sharing |
| Custom Display Objects | `slot.display` | Integration with framework-specific objects |

### Dynamic Weapon Switching Example

```mermaid
graph TB
    subgraph "Slot Display Replacement Flow"
        USER_INPUT["User Input<br/>Touch/Click"] --> WEAPON_LOGIC["Weapon Switch Logic"]
        WEAPON_LOGIC --> DISPLAY_INDEX["displayIndex Update<br/>slot.displayIndex = index"]
        WEAPON_LOGIC --> FACTORY_REPLACE["Factory Replacement<br/>factory.replaceSlotDisplay()"]
        WEAPON_LOGIC --> CUSTOM_DISPLAY["Custom Display<br/>slot.display = customObject"]
        
        DISPLAY_INDEX --> SLOT_UPDATE["Slot Visual Update"]
        FACTORY_REPLACE --> SLOT_UPDATE
        CUSTOM_DISPLAY --> SLOT_UPDATE
        
        SLOT_UPDATE --> RENDER["Render Updated Armature"]
    end
    
    subgraph "Code Entities"
        WEAPON_HAND_L["weapon_hand_l slot"]
        WEAPON_HAND_R["weapon_hand_r slot"]
        LOGO_SLOT["logo slot"]
        REPLACE_SLOT_DISPLAY["ReplaceSlotDisplay class"]
    end
    
    WEAPON_LOGIC --> WEAPON_HAND_L
    WEAPON_LOGIC --> WEAPON_HAND_R
    CUSTOM_DISPLAY --> LOGO_SLOT
    USER_INPUT --> REPLACE_SLOT_DISPLAY
```

The `ReplaceSlotDisplay` class demonstrates three distinct replacement techniques:

- **Display Index Cycling**: [Phaser/Demos/src/ReplaceSlotDisplay.ts:64-68]() shows simple index-based switching for predefined displays
- **Factory Cross-Reference**: [Phaser/Demos/src/ReplaceSlotDisplay.ts:62]() demonstrates sharing displays between different armatures
- **Custom Display Integration**: [Phaser/Demos/src/ReplaceSlotDisplay.ts:75-87]() shows integration of framework-specific display objects like Phaser Text

**Sources**: [Phaser/Demos/src/ReplaceSlotDisplay.ts:1-91]()

## Animation System Advanced Features

### Animation Replacement and Layering

DragonBones supports sophisticated animation techniques including complete animation replacement and multi-layer animation mixing.

```mermaid
graph LR
    subgraph "Animation Replacement Flow"
        SOURCE_ARMATURE["Source Armature<br/>mecha_2903d"] --> ANIMATION_DATA["Animation Data<br/>sourceArmatureData"]
        ANIMATION_DATA --> FACTORY_REPLACE["factory.replaceAnimation()"]
        
        TARGET_ARMATURES["Target Armatures<br/>mecha_2903a/b/c"] --> FACTORY_REPLACE
        FACTORY_REPLACE --> SHARED_ANIMATIONS["Shared Animation Set"]
    end
    
    subgraph "Animation Layering"
        BASE_ANIMATION["Base Animation<br/>walk"] --> LAYER_ANIMATION["Layer Animation<br/>attack_01"]
        LAYER_ANIMATION --> BONE_MASK["Bone Mask<br/>chest, effect_l, effect_r"]
        BONE_MASK --> LAYERED_RESULT["Layered Animation Result"]
    end
    
    subgraph "Code Entities"
        REPLACE_ANIMATION["ReplaceAnimation class"]
        ANIMATION_LAYER["AnimationLayer class"]
        FADE_IN["fadeIn method"]
        BONE_MASK_METHOD["addBoneMask method"]
    end
    
    FACTORY_REPLACE --> REPLACE_ANIMATION
    LAYER_ANIMATION --> ANIMATION_LAYER
    LAYER_ANIMATION --> FADE_IN
    BONE_MASK --> BONE_MASK_METHOD
```

### Animation Replacement Pattern

The animation replacement system allows sharing animation data between different armatures:

- **Source Data Extraction**: [Phaser/Demos/src/ReplaceAnimation.ts:31]() gets animation data from a source armature
- **Bulk Replacement**: [Phaser/Demos/src/ReplaceAnimation.ts:32-34]() applies animations to multiple target armatures
- **Synchronized Playback**: [Phaser/Demos/src/ReplaceAnimation.ts:69-71]() ensures consistent animation states

### Animation Layering and Masking

The layering system enables complex animation combinations:

- **Layer Creation**: [Phaser/Demos/src/AnimationLayer.ts:31]() creates animation states with specific layer properties
- **Bone Masking**: [Phaser/Demos/src/AnimationLayer.ts:34-36]() restricts animation effects to specific bones
- **Auto Fade-Out**: [Phaser/Demos/src/AnimationLayer.ts:33]() manages layer lifecycle automatically

**Sources**: [Phaser/Demos/src/ReplaceAnimation.ts:1-74](), [Phaser/Demos/src/AnimationLayer.ts:1-40]()

## Constraint Systems and Inverse Kinematics

DragonBones provides advanced constraint systems for realistic character animation and physics-based interactions.

### IK System Architecture

```mermaid
graph TB
    subgraph "IK Constraint Flow"
        TARGET_POSITION["Target Position<br/>mouse/touch input"] --> AIM_CALCULATION["Aim Calculation<br/>atan2(dy, dx)"]
        AIM_CALCULATION --> PROGRESS_CALC["Progress Calculation<br/>abs((aimRadian + PI/2) / PI)"]
        PROGRESS_CALC --> ANIMATION_STATE["Animation State<br/>aimState.currentTime"]
        
        FLOOR_POSITION["Floor Position<br/>circle bone"] --> OFFSET_CALC["Offset Calculation<br/>tan/sin functions"]
        OFFSET_CALC --> BONE_OFFSETS["Bone Offsets<br/>foot_l, foot_r"]
        BONE_OFFSETS --> BONE_UPDATE["bone.invalidUpdate()"]
    end
    
    subgraph "Code Entities"
        INVERSE_KINEMATICS["InverseKinematics class"]
        AIM_STATE["_aimState AnimationState"]
        CHEST_BONE["_chestBone"]
        FOOT_BONES["_leftFootBone, _rightFootBone"]
        FLOOR_BOARD_BONE["_floorBoardBone"]
    end
    
    AIM_CALCULATION --> INVERSE_KINEMATICS
    ANIMATION_STATE --> AIM_STATE
    AIM_CALCULATION --> CHEST_BONE
    BONE_OFFSETS --> FOOT_BONES
    OFFSET_CALC --> FLOOR_BOARD_BONE
```

### IK Implementation Patterns

The IK system demonstrates several advanced techniques:

- **Aim Constraint**: [Phaser/Demos/src/InverseKinematics.ts:75-96]() implements upper body aiming with mathematical precision
- **Foot IK**: [Phaser/Demos/src/InverseKinematics.ts:99-123]() shows ground adaptation using trigonometric calculations
- **Bone Offset Manipulation**: [Phaser/Demos/src/InverseKinematics.ts:110-122]() demonstrates direct bone transformation

**Sources**: [Phaser/Demos/src/InverseKinematics.ts:1-125]()

## Performance Optimization Techniques

### Object Pooling and Memory Management

```mermaid
graph TB
    subgraph "Performance Optimization Flow"
        ARMATURE_CREATION["Armature Creation<br/>add.armature()"] --> CACHE_FRAME_RATE["Cache Frame Rate<br/>armature.cacheFrameRate = 24"]
        CACHE_FRAME_RATE --> BATCH_OPERATIONS["Batch Operations<br/>10 armatures per frame"]
        
        ARMATURE_REMOVAL["Armature Removal<br/>armature.destroy()"] --> FACTORY_CLEAR["Factory Clear<br/>factory.clear(true)"]
        FACTORY_CLEAR --> POOL_CLEAR["Pool Clear<br/>BaseObject.clearPool()"]
    end
    
    subgraph "Performance Monitoring"
        FPS_TRACKING["FPS Tracking<br/>game.loop.actualFps"] --> PERF_DISPLAY["Performance Display"]
        ARMATURE_COUNT["Armature Count<br/>_armatures.length"] --> PERF_DISPLAY
    end
    
    subgraph "Code Entities"
        PERFORMANCE_TEST["PerformanceTest class"]
        ARMATURES_ARRAY["_armatures Array"]
        CACHE_FRAME_RATE_PROP["cacheFrameRate property"]
        BASE_OBJECT["BaseObject class"]
    end
    
    CACHE_FRAME_RATE --> CACHE_FRAME_RATE_PROP
    BATCH_OPERATIONS --> PERFORMANCE_TEST
    ARMATURE_REMOVAL --> ARMATURES_ARRAY
    POOL_CLEAR --> BASE_OBJECT
```

### Optimization Strategies

The performance test demonstrates critical optimization techniques:

- **Frame Rate Caching**: [Phaser/Demos/src/PerformanceTest.ts:82]() enables animation caching for improved performance
- **Batch Processing**: [Phaser/Demos/src/PerformanceTest.ts:47-50]() processes multiple operations per frame to reduce overhead
- **Memory Cleanup**: [Phaser/Demos/src/PerformanceTest.ts:98-100]() properly cleans up resources when removing armatures

**Sources**: [Phaser/Demos/src/PerformanceTest.ts:1-131]()

## Collision Detection and Bounding Boxes

### Collision Detection System

```mermaid
graph TB
    subgraph "Collision Detection Flow"
        WORLD_TRANSFORM["World Transform<br/>getWorldTransformMatrix()"] --> POINT_TRANSFORM["Point Transform<br/>transformPoint()"]
        POINT_TRANSFORM --> CONTAINS_POINT["Contains Point<br/>armature.containsPoint()"]
        POINT_TRANSFORM --> INTERSECTS_SEGMENT["Intersects Segment<br/>armature.intersectsSegment()"]
        
        CONTAINS_POINT --> VISUAL_FEEDBACK["Visual Feedback<br/>animation state change"]
        INTERSECTS_SEGMENT --> VISUAL_FEEDBACK
    end
    
    subgraph "Debug Visualization"
        DEBUG_DRAW["Debug Draw<br/>armatureDisplay.debugDraw = true"] --> BOUNDING_BOX_VIS["Bounding Box Visualization"]
        INTERSECTION_POINTS["Intersection Points<br/>_helpPointA, _helpPointB"] --> DEBUG_MARKERS["Debug Markers"]
    end
    
    subgraph "Code Entities"
        BOUNDING_BOX["BoundingBox class"]
        CONTAINS_POINT_METHOD["containsPoint method"]
        INTERSECTS_SEGMENT_METHOD["intersectsSegment method"]
        DEBUG_DRAW_PROP["debugDraw property"]
    end
    
    CONTAINS_POINT --> CONTAINS_POINT_METHOD
    INTERSECTS_SEGMENT --> INTERSECTS_SEGMENT_METHOD
    DEBUG_DRAW --> DEBUG_DRAW_PROP
    WORLD_TRANSFORM --> BOUNDING_BOX
```

### Collision Detection Implementation

The bounding box system provides sophisticated collision detection:

- **Point Containment**: [Phaser/Demos/src/BoundingBox.ts:82-83]() tests if points are within armature bounds
- **Segment Intersection**: [Phaser/Demos/src/BoundingBox.ts:84]() detects line segment intersections with armature geometry
- **Debug Visualization**: [Phaser/Demos/src/BoundingBox.ts:49]() enables visual debugging of collision boundaries

**Sources**: [Phaser/Demos/src/BoundingBox.ts:1-142]()

## Complex Game Integration Patterns

### Full Game Implementation

The `CoreElement` example demonstrates a complete game implementation pattern:

```mermaid
graph TB
    subgraph "Game Architecture"
        GAME_SCENE["Game Scene<br/>coreElement.Game"] --> PLAYER_MECHA["Player Mecha<br/>Mecha class"]
        GAME_SCENE --> BULLET_SYSTEM["Bullet System<br/>Bullet class"]
        
        PLAYER_MECHA --> WEAPON_SYSTEM["Weapon System<br/>childArmature"]
        PLAYER_MECHA --> SKIN_SYSTEM["Skin System<br/>replaceSkin()"]
        PLAYER_MECHA --> PHYSICS_SYSTEM["Physics System<br/>gravity, movement"]
        
        BULLET_SYSTEM --> FRAME_EVENTS["Frame Events<br/>fire event"]
        FRAME_EVENTS --> BULLET_SPAWN["Bullet Spawning"]
    end
    
    subgraph "Animation State Management"
        IDLE_STATE["Idle State"] --> WALK_STATE["Walk State"]
        WALK_STATE --> JUMP_STATE["Jump State"]
        JUMP_STATE --> ATTACK_STATE["Attack State"]
        ATTACK_STATE --> AIM_STATE["Aim State"]
    end
    
    subgraph "Code Entities"
        CORE_ELEMENT_GAME["coreElement.Game class"]
        MECHA_CLASS["Mecha class"]
        BULLET_CLASS["Bullet class"]
        ANIMATION_GROUP["Animation Groups"]
        CHILD_ARMATURE["childArmature property"]
    end
    
    PLAYER_MECHA --> MECHA_CLASS
    BULLET_SYSTEM --> BULLET_CLASS
    WEAPON_SYSTEM --> CHILD_ARMATURE
    GAME_SCENE --> CORE_ELEMENT_GAME
```

### Advanced Game Features

The core element implementation showcases several advanced patterns:

- **Child Armature Management**: [Phaser/Demos/src/CoreElement.ts:186-187]() demonstrates weapon systems using child armatures
- **Dynamic Skin Replacement**: [Phaser/Demos/src/CoreElement.ts:268-270]() shows runtime skin swapping with exclusion lists
- **Frame Event Integration**: [Phaser/Demos/src/CoreElement.ts:321-326]() connects animation events to game logic
- **Animation State Machines**: [Phaser/Demos/src/CoreElement.ts:334-383]() implements complex state-based animation logic

### Bone Offset Manipulation

The bone offset system provides dynamic bone transformations:

- **Scale Transformation**: [Phaser/Demos/src/BoneOffset.ts:45]() demonstrates distance-based scaling
- **Rotation Calculation**: [Phaser/Demos/src/BoneOffset.ts:46]() shows directional rotation
- **Random Variations**: [Phaser/Demos/src/BoneOffset.ts:47-49]() adds procedural variation to animations

**Sources**: [Phaser/Demos/src/CoreElement.ts:1-546](), [Phaser/Demos/src/BoneOffset.ts:1-60]()