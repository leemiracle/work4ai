<!-- source: DeepWiki mcp.deepwiki.com · repo DragonBones/DragonBonesJS · page 3 Engine Integrations · fetched 2026-11-12 -->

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

