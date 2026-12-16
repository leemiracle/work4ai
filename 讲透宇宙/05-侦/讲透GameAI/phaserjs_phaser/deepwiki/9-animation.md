<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 9 Animation · fetched 2026-11-12 -->

# Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/animations/Animation.js
- src/animations/AnimationFrame.js
- src/animations/AnimationManager.js
- src/animations/AnimationState.js
- src/animations/events/ANIMATION_COMPLETE_KEY_EVENT.js
- src/animations/typedefs/Animation.js
- src/animations/typedefs/AnimationFrame.js
- src/animations/typedefs/GenerateFrameNames.js
- src/animations/typedefs/GenerateFrameNumbers.js
- src/animations/typedefs/JSONAnimation.js
- src/animations/typedefs/JSONAnimationFrame.js
- src/animations/typedefs/JSONAnimations.js
- src/animations/typedefs/PlayAnimationConfig.js
- src/animations/typedefs/index.js
- src/textures/parsers/PVRParser.js
- src/tweens/TweenManager.js
- src/tweens/builders/NumberTweenBuilder.js
- src/tweens/builders/StaggerBuilder.js
- src/tweens/builders/TweenBuilder.js
- src/tweens/builders/TweenChainBuilder.js
- src/tweens/index.js
- src/tweens/tween/BaseTween.js
- src/tweens/tween/BaseTweenData.js
- src/tweens/tween/ReservedProps.js
- src/tweens/tween/Tween.js
- src/tweens/tween/TweenChain.js
- src/tweens/tween/TweenData.js
- src/tweens/tween/TweenFrameData.js
- src/tweens/tween/const.js
- src/tweens/typedefs/StaggerConfig.js
- src/tweens/typedefs/TweenCallbackTypes.js
- src/tweens/typedefs/TweenDataConfig.js
- src/tweens/typedefs/TweenDataGenConfig.js
- src/tweens/typedefs/TweenFrameDataConfig.js
- src/tweens/typedefs/TweenOnPauseCallback.js
- src/tweens/typedefs/TweenOnResumeCallback.js
- src/tweens/typedefs/index.js

</details>



This page covers Phaser's Animation system, which allows you to create smooth transitions for game object properties and frame-based animations. The primary implementation is through the Tween system and the Frame Animation system.

## Core Animation Concepts

The Animation system in Phaser is built around two main types of animation: **Tweens** and **Frame Animations**.

**Tweens** are a way to alter one or more properties of a target object over a defined period of time, using various easing functions [src/tweens/TweenManager.js:23-24](). They are managed by the `TweenManager` [src/tweens/TweenManager.js:21-25]() and can be chained together using `TweenChain`s [src/tweens/tween/TweenChain.js:17-23](). Individual property animations within a `Tween` are handled by `TweenData` instances [src/tweens/tween/TweenData.js:13-18](), and frame-based property changes (swapping textures) are handled by `TweenFrameData` [src/tweens/tween/TweenFrameData.js:13-21]().

**Frame Animations** involve displaying a sequence of `AnimationFrame`s over time to create the illusion of motion. These are defined globally by the `AnimationManager` [src/animations/AnimationManager.js:21-27]() and then played back on individual Game Objects using an `AnimationState` component [src/animations/AnimationState.js:18-24]().

### Animation System Architecture

The following diagram bridges the natural language concept of "Animation" to the specific classes used in the codebase.

```mermaid
graph TD
    subgraph "Animation System Core Components"
        AM["AnimationManager (src/animations/AnimationManager.js)"] --> |"defines global"| A["Animation (src/animations/Animation.js)"]
        AM --> |"manages"| AS["AnimationState (src/animations/AnimationState.js)"]
        A --> |"composed of"| AF["AnimationFrame (src/animations/AnimationFrame.js)"]

        TM["TweenManager (src/tweens/TweenManager.js)"] --> |"manages"| T["Tween (src/tweens/tween/Tween.js)"]
        TM --> |"manages"| TC["TweenChain (src/tweens/tween/TweenChain.js)"]
        T --> |"contains"| TD["TweenData (src/tweens/tween/TweenData.js)"]
        T --> |"contains"| TFD["TweenFrameData (src/tweens/tween/TweenFrameData.js)"]
        TC --> |"sequences"| T1["Tween"]
        TC --> |"sequences"| T2["Tween"]
    end

    subgraph "Game Objects Space"
        GO["GameObject"] --> |"has component"| AS
        GO --> |"is target of"| TD
        GO_SPRITE["Sprite"] --> |"is target of"| TFD
    end
```

Sources:
- [src/tweens/TweenManager.js:21-65]()
- [src/tweens/tween/Tween.js:19-53]()
- [src/tweens/tween/TweenChain.js:17-37]()
- [src/tweens/tween/TweenData.js:13-50]()
- [src/animations/AnimationManager.js:21-43]()
- [src/animations/Animation.js:16-39]()
- [src/animations/AnimationState.js:18-41]()

## Tween System Overview

The Tween system is a powerful and flexible way to animate properties of game objects. It is managed by the `TweenManager`, which is a Scene Plugin [src/tweens/TweenManager.js:21-21](). Tweens are designed to be "fire-and-forget", automatically destroying themselves upon completion unless the `persist` flag is set [src/tweens/TweenManager.js:44-48]().

For detailed information on the Tween system, see [Tween System](#9.1).

### Tween Manager and Builders

The `TweenManager` provides methods like `add` and `chain` to create animations. It uses internal builders like `TweenBuilder` [src/tweens/builders/TweenBuilder.js:41-50](), `NumberTweenBuilder` [src/tweens/builders/NumberTweenBuilder.js:29-38](), and `StaggerBuilder` [src/tweens/builders/StaggerBuilder.js:52-53]() to parse configuration objects.

```mermaid
graph TD
    subgraph "Scene Context"
        S["Scene"] --> |"this.tweens"| TM["TweenManager (src/tweens/TweenManager.js)"]
    end

    TM --> |"calls"| TB["TweenBuilder (src/tweens/builders/TweenBuilder.js)"]
    TM --> |"calls"| NTB["NumberTweenBuilder (src/tweens/builders/NumberTweenBuilder.js)"]
    TM --> |"calls"| SB["StaggerBuilder (src/tweens/builders/StaggerBuilder.js)"]

    TB --> |"creates"| TW["Tween (src/tweens/tween/Tween.js)"]
    NTB --> |"creates"| TW_N["Tween (isNumberTween: true)"]
    SB --> |"returns"| ST["Stagger Function"]

    TW --> |"uses"| TD["TweenData (src/tweens/tween/TweenData.js)"]
```

Sources:
- [src/tweens/TweenManager.js:10-17]()
- [src/tweens/builders/TweenBuilder.js:23-49]()
- [src/tweens/builders/NumberTweenBuilder.js:20-37]()
- [src/tweens/builders/StaggerBuilder.js:12-51]()

### Tween States and Lifecycle

A `Tween` goes through various states defined in `TWEEN_CONST` [src/tweens/tween/const.js:23-217](). The `BaseTween` class manages common properties like `loop`, `loopDelay`, and `timeScale` [src/tweens/tween/BaseTween.js:109-137]().

| State | Description |
|---|---|
| `PENDING` | Initial state before being added to the manager [src/tweens/tween/const.js:114-119](). |
| `ACTIVE` | Currently being processed (playing or paused) [src/tweens/tween/const.js:126-131](). |
| `PLAYING_FORWARD` | Actively interpolating towards the end value [src/tweens/tween/const.js:62-67](). |
| `PLAYING_BACKWARD`| Interpolating back to start (during a yoyo) [src/tweens/tween/const.js:71-77](). |
| `FINISHED` | Playback finished but held in memory via `persist` [src/tweens/tween/const.js:187-192](). |

Sources:
- [src/tweens/tween/const.js:23-217]()
- [src/tweens/tween/BaseTween.js:178-180]()

## Frame Animation Overview

Frame animations involve playing a sequence of images from a texture atlas or sprite sheet. This system is managed by the global `AnimationManager` [src/animations/AnimationManager.js:21-27]().

For detailed information on frame animations, see [Frame Animation](#9.2).

### Animation Manager

The `AnimationManager` is a global system responsible for defining and storing animations. It persists across all Scenes [src/animations/AnimationManager.js:21-23](). It handles global configurations like `globalTimeScale` [src/animations/AnimationManager.js:78-83]() and maintains a map of all registered `Animation` instances [src/animations/AnimationManager.js:91-95]().

### AnimationState Component

The `AnimationState` component is the bridge between the global animation definitions and a specific Game Object (like a Sprite). It maintains the playback state, including the `currentAnim`, `currentFrame`, and `accumulator` for timing [src/animations/AnimationState.js:118-135](). It also supports mixing, which specifies a unique delay when transitioning between two specific animations [src/animations/AnimationManager.js:145-151]().

Sources:
- [src/animations/AnimationManager.js:21-33]()
- [src/animations/AnimationState.js:16-41]()
- [src/animations/Animation.js:19-29]()

## Summary

Phaser's Animation system provides two distinct yet complementary approaches:
1.  **Tween System**: Flexible property-based and numeric animations using easing and interpolation [src/tweens/tween/Tween.js:19-21]().
2.  **Frame Animation**: Traditional sprite sheet animations managed via global keys and local state components [src/animations/AnimationManager.js:29-31]().

---

