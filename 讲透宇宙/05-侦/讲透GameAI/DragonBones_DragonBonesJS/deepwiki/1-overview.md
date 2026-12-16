<!-- source: DeepWiki mcp.deepwiki.com · repo DragonBones/DragonBonesJS · page 1 Overview · fetched 2026-11-12 -->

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

