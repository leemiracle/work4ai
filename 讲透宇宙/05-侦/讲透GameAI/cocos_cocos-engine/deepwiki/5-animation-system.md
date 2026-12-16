<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 5 Animation System · fetched 2026-11-12 -->

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/3d/assets/skeleton.ts
- cocos/animation/animation-clip.ts
- cocos/animation/animation-component.ts
- cocos/animation/animation-curve.ts
- cocos/animation/animation-manager.ts
- cocos/animation/animation-state.ts
- cocos/animation/cross-fade.ts
- cocos/animation/index.ts
- cocos/animation/marionette/animation-controller.ts
- cocos/animation/marionette/animation-graph-context.ts
- cocos/animation/marionette/animation-graph.ts
- cocos/animation/marionette/graph-eval.ts
- cocos/animation/marionette/motion/animation-blend-1d.ts
- cocos/animation/marionette/motion/animation-blend-2d.ts
- cocos/animation/marionette/motion/animation-blend-direct.ts
- cocos/animation/marionette/motion/animation-blend.ts
- cocos/animation/marionette/motion/clip-motion.ts
- cocos/animation/marionette/motion/motion.ts
- cocos/animation/marionette/pose-graph/default-top-level-pose-node.ts
- cocos/animation/marionette/pose-graph/pose-nodes/play-motion.ts
- cocos/animation/marionette/pose-graph/pose-nodes/sample-motion.ts
- cocos/animation/marionette/runtime-exports.ts
- cocos/animation/marionette/state-machine/motion-state.ts
- cocos/animation/marionette/state-machine/state-machine-eval.ts
- cocos/animation/types.ts
- cocos/core/utils/array.ts
- editor/src/marionette/preview.ts
- tests/animation/animation-component.test.ts
- tests/animation/cross-fade.test.ts
- tests/animation/new-gen-anim/transition-sequence.test.ts
- tests/animation/new-gen-anim/utils/eval-mock.ts
- tests/animation/new-gen-anim/utils/factory.ts
- tests/animation/newgenanim.test.ts

</details>



## Purpose and Scope

The Cocos Creator animation system provides a comprehensive suite of tools for driving node transformations and mesh deformations across 2D and 3D contexts. This includes traditional clip-based animation, a sophisticated state machine graph (Marionette), skeletal skinning, and deep integrations with industry-standard formats like Spine and DragonBones.

This page serves as a high-level overview. For implementation details, refer to the following child pages:
- **[Skeletal Animation and Skinning](#5.1)**: 3D skinning, `SkinnedMeshRenderer`, and GPU joint texture pooling.
- **[Marionette Animation Graph](#5.2)**: The state machine system, blend trees, and graph evaluation logic.
- **[Spine and DragonBones Integration](#5.3)**: 2D skeletal animation runtimes and native C++ middleware.

---

## Core Concepts

The system is built around `AnimationClip` assets which contain tracks of keyframe data. These clips are evaluated at runtime to produce a `Pose`, which is then applied to the scene graph.

### Animation Data Hierarchy
1.  **AnimationClip**: The root asset representing a sequence of animation [cocos/animation/animation-clip.ts:103]().
2.  **Track**: Represents a single animated property (e.g., `VectorTrack` for position, `RealTrack` for scale) [cocos/animation/animation-clip.ts:38]().
3.  **Curve**: Defines how values change over time within a track, supporting linear, constant, and bezier interpolation [cocos/animation/animation-curve.ts:69]().
4.  **AnimationState**: A runtime object that manages the playback status (time, speed, wrap mode) of a specific clip [cocos/animation/animation-state.ts:85]().

### Playback Components
The engine provides two primary entry points for animation playback:
- **Animation Component**: A legacy-compatible component for simple clip playback [cocos/animation/animation-component.ts:35]().
- **AnimationController**: The modern entry point that uses an `AnimationGraph` to drive complex logic via state machines [cocos/animation/marionette/animation-controller.ts:11]().

---

## 3D Skeletal Animation and Skinning

The 3D skeletal system is designed to handle high-performance character animation. It supports both CPU and GPU skinning modes.

- **SkeletalAnimation**: Extends the base animation component to handle `Skeleton` assets and joint hierarchies [cocos/3d/assets/skeleton.ts:35]().
- **SkinnedMeshRenderer**: Responsible for deforming a mesh based on the current skeleton pose. It utilizes a `JointTexturePool` to upload bone matrices to the GPU, minimizing draw call overhead for instanced characters.
- **Sockets**: Allows external nodes to be attached to specific joints in the hierarchy, useful for equipment or particle effects.

For details, see [Skeletal Animation and Skinning](#5.1).

**Skeletal System Entity Map**
```mermaid
graph TD
    subgraph "Logic Space"
        SA["SkeletalAnimation\n(Component)"]
        SAS["SkeletalAnimationState\n(Playback Control)"]
    end

    subgraph "Data Space"
        SKEL["cc.Skeleton\n(Joint & Bindpose)"]
        CLIP["cc.AnimationClip\n(Track Data)"]
    end

    subgraph "Rendering Space"
        SMR["SkinnedMeshRenderer\n(Component)"]
        JTP["JointTexturePool\n(GPU Data)"]
        MODEL["BakedSkinningModel\n(native/ts)"]
    end

    SA --> SAS
    SAS --> CLIP
    SMR --> SKEL
    SMR --> MODEL
    MODEL --> JTP
```
Sources: `cocos/3d/assets/skeleton.ts`, `cocos/animation/animation-state.ts`, `cocos/animation/animation-clip.ts`

---

## Marionette Animation Graph

Marionette is Cocos Creator's next-generation animation system. It moves away from simple clip switching to a graph-based evaluation model.

- **AnimationGraph**: An asset containing layers, state machines, and variables [cocos/animation/marionette/animation-graph.ts:17]().
- **State Machine**: Manages transitions between different motion states (e.g., Idle to Run) based on `Condition` logic [cocos/animation/marionette/animation-graph.ts:46]().
- **Blend Trees**: Allows mixing multiple clips (1D or 2D) based on parameters like `speed` or `direction` [cocos/animation/marionette/motion/blend-1d.ts:8]().
- **Graph Evaluator**: The `AnimationGraphEval` class performs the runtime traversal of the graph, calculating the final blended pose every frame [cocos/animation/marionette/graph-eval.ts:49]().

For details, see [Marionette Animation Graph](#5.2).

**Marionette Runtime Evaluation Flow**
```mermaid
flowchart TD
    CTRL["AnimationController.update()"] --> EVAL["AnimationGraphEval.update(dt)"]
    EVAL --> VARS["Update Variables\n(Trigger/Float/Bool)"]
    VARS --> SM["StateMachine.update()"]
    SM --> TRANS["Evaluate Transitions\n(ConditionEval)"]
    TRANS --> POSE["PoseGraph.evaluate()"]
    POSE --> BLEND["Blend Nodes\n(AnimationBlendEval)"]
    BLEND --> FINAL["Final Pose Output"]
    FINAL --> NODE["Apply to Scene Nodes"]
```
Sources: `cocos/animation/marionette/graph-eval.ts`, `cocos/animation/marionette/animation-controller.ts`, `cocos/animation/marionette/state-machine/state-machine-eval.ts`

---

## Third-Party Integrations (Spine & DragonBones)

Cocos Creator provides deep, high-performance integrations for 2D skeletal animation.

- **Spine**: Supports `sp.Skeleton` with multiple `AnimationCacheMode` settings (REALTIME, SHARED_CACHE, PRIVATE_CACHE) to balance flexibility and performance [cocos/spine/skeleton.ts:70](). It uses a WASM runtime for web and a native C++ `SkeletonRenderer` for mobile/desktop.
- **DragonBones**: Provides `ArmatureDisplay` and `CCFactory` for managing complex 2D armatures, utilizing a similar caching architecture to Spine.

For details, see [Spine and DragonBones Integration](#5.3).

**Middleware Integration Architecture**
```mermaid
graph LR
    subgraph "TypeScript Layer"
        SP["sp.Skeleton"]
        DB["ArmatureDisplay"]
    end

    subgraph "JSB Bridge"
        JSB["jsb_spine_manual.cpp\njsb_dragonbones_manual.cpp"]
    end

    subgraph "Native C++ Middleware"
        SR["SkeletonRenderer.cpp"]
        CAD["CCArmatureDisplay.cpp"]
        MW["MiddlewareManager"]
    end

    SP --> JSB
    DB --> JSB
    JSB --> SR
    JSB --> CAD
    SR --> MW
    CAD --> MW
```
Sources: `cocos/spine/skeleton.ts`, `cocos/dragon-bones/ArmatureDisplay.ts`

---

## Animation Caching and Performance

To handle large numbers of animated entities (e.g., crowds), the engine provides caching mechanisms:
- **Baked Skinning**: Pre-calculates joint matrices and stores them in textures, allowing the GPU to handle skinning with minimal CPU intervention.
- **2D Middleware Cache**: Both Spine and DragonBones support `SHARED_CACHE`, where vertex data for a specific frame is calculated once and reused by all instances of that character [cocos/spine/skeleton.ts:78]().

Sources: `cocos/animation/marionette/state-machine/state-machine-eval.ts`, `cocos/3d/assets/skeleton.ts`, `cocos/animation/animation-state.ts`

---

