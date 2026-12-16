<!-- source: DeepWiki mcp.deepwiki.com · repo DragonBones/DragonBonesJS · page 5 Demos and Examples · fetched 2026-11-12 -->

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

