<!-- source: DeepWiki mcp.deepwiki.com · repo DragonBones/DragonBonesJS · page 2 Core Animation System · fetched 2026-11-12 -->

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

