<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 10 Animation System · fetched 2026-11-12 -->

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Animations/animatable.core.ts
- packages/dev/core/src/Animations/animatable.ts
- packages/dev/core/src/Animations/animation.optimizations.ts
- packages/dev/core/src/Animations/animation.ts
- packages/dev/core/src/Animations/animationGroup.ts
- packages/dev/core/src/Animations/animationGroupMask.ts
- packages/dev/core/src/Animations/animationKey.ts
- packages/dev/core/src/Animations/index.ts
- packages/dev/core/src/Animations/pure.ts
- packages/dev/core/src/Animations/rootMotion.ts
- packages/dev/core/src/Animations/runtimeAnimation.ts
- packages/dev/core/src/DeviceInput/InputDevices/deviceEnums.ts
- packages/dev/core/test/unit/Animations/babylon.rootMotion.test.ts
- packages/dev/core/test/unit/Animations/babylon.runtimeAnimation.test.ts
- packages/tools/devHost/readme.md
- packages/tools/devHost/src/index.ts
- packages/tools/devHost/src/rootMotion/main.ts

</details>



The Babylon.js animation system provides a comprehensive framework for animating properties on any object in a scene. It supports keyframe-based animations with interpolation and easing, coordinated playback using animation groups, runtime management of active animations, skeletal animation for character rigging, and morph targets for mesh deformation.

This page gives a high-level overview of the animation framework and its major components. For detailed technical explanations and usage, refer to the linked child pages.

---

## Overview of Animation Framework

The animation framework separates the static definition of an animation from its runtime application. Key concepts include:

- **Animation**  
  Defines the core animation data: target property path, keyframes, interpolation mode, and easing functions. It represents an abstract animation clip without runtime state.  
  *Code:* `Animation` class from `animation.pure.ts` [packages/dev/core/src/Animations/animation.pure.ts:1-150]()

- **RuntimeAnimation**  
  Represents a single animation being applied at runtime to a specific property of a target object. It tracks the current frame, interpolation state, blending weights, and manages applying animated values each frame.  
  *Code:* `RuntimeAnimation` class manages state and frame updates [packages/dev/core/src/Animations/runtimeAnimation.ts:20-213]()

- **Animatable**  
  A container returned by the scene when an animation starts. It manages one or more runtime animations on a target and provides playback controls such as pause, speed ratio, looping, and events.  
  *Code:* `Animatable` class encapsulates animation playback [packages/dev/core/src/Animations/animatable.core.ts:11-176]()

- **AnimationGroup**  
  A higher-level grouping to synchronize multiple animations (possibly with different targets and properties) for coordinated playback as a single unit. Useful for managing complex animations involving multiple meshes or bones.  
  *Code:* `AnimationGroup` class groups targeted animations [packages/dev/core/src/Animations/animationGroup.ts:1-6]()

Sources:  
[packages/dev/core/src/Animations/animation.pure.ts:1-150](),  
[packages/dev/core/src/Animations/runtimeAnimation.ts:20-213](),  
[packages/dev/core/src/Animations/animatable.core.ts:11-176](),  
[packages/dev/core/src/Animations/animationGroup.ts:1-6]()

---

## Key Concepts and How They Interrelate

The animation system operates within the context of a `Scene`. When an animation is started, the scene creates an `Animatable` which manages one or more `RuntimeAnimation` instances, each wrapping an `Animation` and applying its values to a target object property.

An `AnimationGroup` groups one or more targeted animations, coordinating playback across multiple targets.

```mermaid
graph TD
    subgraph AnimationDefinitionSpace
        Animation["Animation (animation.pure.ts)"]
        Keyframes["IAnimationKey"]
        Easing["EasingFunction"]
        Animation --> Keyframes
        Animation --> Easing
    end
    
    subgraph AnimationExecutionSpace
        Scene["Scene"]
        AnimationGroup["AnimationGroup (animationGroup.ts)"]
        Animatable["Animatable (animatable.core.ts)"]
        RuntimeAnimation["RuntimeAnimation (runtimeAnimation.ts)"]
        TargetObject["Target Object Property"]
        
        Scene -- "startAnimation()" --> Animatable
        Animatable -- "manages" --> RuntimeAnimation
        RuntimeAnimation -- "wraps" --> Animation
        RuntimeAnimation -- "updates" --> TargetObject
        AnimationGroup -- "creates" --> Animatable
    end
```

Sources:  
[packages/dev/core/src/Animations/animation.pure.ts:1-150](),  
[packages/dev/core/src/Animations/runtimeAnimation.ts:20-213](),  
[packages/dev/core/src/Animations/animatable.core.ts:11-176](),  
[packages/dev/core/src/Animations/animationGroup.ts:1-6]()

---

## Animation Clips and Groups

Animations are defined as clips targeting particular properties with keyframe data. The system supports:

- **Keyframe Interpolation:** Linear, step, and spline interpolation modes on keyframes to smoothly animate values over time.
- **Easing Functions:** Non-linear easing for customizable animation velocity and acceleration.
- **Blending and Additive Animations:** Smooth blending between animations, plus additive mode that applies animation changes on top of existing values.
- **Playback Controls:** Looping, speed ratio adjustment, offset frames, and playback ranges.
- **AnimationGroup:** Manage multiple targeted animations as a synchronized group that can be started, stopped, and blended together.

To understand how to create, play, and blend animation clips and groups, including root motion and custom easing, see the dedicated child page:  
**[Animation Clips and Groups](#10.1)**

Sources:  
[packages/dev/core/src/Animations/animation.pure.ts:1-150](),  
[packages/dev/core/src/Animations/runtimeAnimation.ts:204-239](),  
[packages/dev/core/src/Animations/animationGroup.ts:1-6]()

---

## Skeletal Animation and Morph Targets

Babylon.js supports advanced character animation using a skeletal system and morph targets:

- **Skeleton and Bones:** Bones form a parent-child hierarchy within a `Skeleton`. They deform a mesh by manipulating vertex positions and normals with bone transformation matrices that are sent to the GPU shaders.  
- **BoneLookController:** Utility class to automatically orient bones towards targets.  
- **SkeletonViewer:** A debug tool visualizing bones and weights in the scene.  
- **Morph Targets:** Define shape keys (vertex deltas) that can be blended for facial expressions or other mesh deformations. The `MorphTargetManager` manages multiple morph targets efficiently.

For comprehensive details on skeletal animation, bone control, morph targets, and related debug tools, see the dedicated child page:  
**[Skeletal Animation and Morph Targets](#10.2)**

```mermaid
graph TD
    Mesh["AbstractMesh"]
    Mesh -- "has a" --> Skeleton["Skeleton"]
    Skeleton -- "contains bones[]" --> Bone["Bone"]
    Bone -- "linked to" --> TransformNode["TransformNode"]
    Skeleton -- "supplies" --> BoneMatrices["Bone Transform Matrices"]
    BoneMatrices -- "used by" --> VertexShader["Skinning in Vertex Shader"]
    MorphTarget["MorphTarget"]
    MorphTargetManager["MorphTargetManager"]
    MorphTargetManager -- "manages multiple" --> MorphTarget
    Mesh -- "can have" --> MorphTargetManager
```

Sources:  
[packages/dev/core/src/Animations/index.ts:1-15]()

---

## Advanced Animation Concepts

### Animation Masking (AnimationGroupMask)

`AnimationGroupMask` provides a mechanism to include or exclude specific animation targets within an `AnimationGroup`. Masks can be used to selectively play only certain parts of a complex group, such as animating only the upper body or excluding specific nodes.

The mask operates by matching target names and can be in "include" or "exclude" mode [packages/dev/core/src/Animations/animationGroupMask.ts:20-99]().

### Retargeting with AnimatorAvatar

The `AnimatorAvatar` class supports retargeting animations between skeletons of different characters, handling differences in proportions and coordinate spaces. It scans a root node for meshes and skeletons and applies configured retarget options [packages/dev/core/src/Animations/index.ts:1-15]().

### Runtime Blending and Original Value Inheritance

When multiple animations overlap on the same target and property, runtime animations can blend their values smoothly. Additionally, new animations can inherit the original (unanimated) value from active animations rather than snapshotting the current mid-animation value [packages/dev/core/src/Animations/runtimeAnimation.ts:60-82](), [packages/dev/core/test/unit/Animations/babylon.runtimeAnimation.test.ts:20-100]().

Sources:  
[packages/dev/core/src/Animations/animationGroupMask.ts:20-99](),  
[packages/dev/core/src/Animations/runtimeAnimation.ts:60-82](),  
[packages/dev/core/test/unit/Animations/babylon.runtimeAnimation.test.ts:20-100]()

---

## Summary and Further Reading

The Babylon.js animation system is modular, extensible, and supports complex scenarios ranging from simple property animations to advanced character rigging and morph target blending. It integrates tightly with the scene graph and rendering loop to deliver performant and flexible animation playback.

For deep dives into specific features, see the child pages:

- **[Animation Clips and Groups](#10.1)** — detailed usage of `Animation`, `AnimationGroup`, `Animatable`, `RuntimeAnimation`, root motion, and easing functions.
- **[Skeletal Animation and Morph Targets](#10.2)** — comprehensive documentation of `Bone`, `Skeleton`, `BoneLookController`, `MorphTarget`, `SkeletonViewer`, and retargeting with `AnimatorAvatar`.

---

**Sources:**  
[packages/dev/core/src/Animations/animation.pure.ts:1-150](),  
[packages/dev/core/src/Animations/runtimeAnimation.ts:20-213](),  
[packages/dev/core/src/Animations/animatable.core.ts:11-176](),  
[packages/dev/core/src/Animations/animationGroup.ts:1-6](),  
[packages/dev/core/src/Animations/animationGroupMask.ts:20-99](),  
[packages/dev/core/test/unit/Animations/babylon.runtimeAnimation.test.ts:20-100]()

---

