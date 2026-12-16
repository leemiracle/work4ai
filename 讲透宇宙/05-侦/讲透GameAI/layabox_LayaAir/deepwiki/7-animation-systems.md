<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 7 Animation Systems · fetched 2026-11-12 -->

# Animation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/components/Animation2DParm.ts
- src/layaAir/laya/components/Animator2D.ts
- src/layaAir/laya/components/AnimatorController2D.ts
- src/layaAir/laya/components/AnimatorControllerLayer2D.ts
- src/layaAir/laya/components/AnimatorControllerParse.ts
- src/layaAir/laya/components/AnimatorPlayState2D.ts
- src/layaAir/laya/components/AnimatorState2D.ts
- src/layaAir/laya/components/AnimatorState2DScript.ts
- src/layaAir/laya/components/AnimatorTransition2D.ts
- src/layaAir/laya/d3/animation/AnimatorStateScript.ts
- src/layaAir/laya/d3/component/Animator/Animator.ts
- src/layaAir/laya/d3/component/Animator/AnimatorController.ts
- src/layaAir/laya/d3/component/Animator/AnimatorState.ts
- src/layaAir/laya/d3/component/Animator/AnimatorTransition.ts
- src/layaAir/laya/d3/loaders/AnimationClipLoader.ts
- src/layaAir/laya/d3/loaders/AnimationControllerLoader.ts
- src/layaAir/laya/d3/loaders/AvatarMaskLoader.ts
- src/layaAir/laya/loaders/AnimationClip2DLoader.ts
- src/layaAir/laya/loaders/AnimationController2DLoader.ts
- tests/animator2d/cross-fade.test.cjs

</details>



## Purpose and Scope

The LayaAir animation system provides a comprehensive framework for skeletal, property, and state-machine-driven animations across 2D and 3D scenes. This parent page outlines the architectural components governing animation states, controllers, Spine skeletal runtimes, legacy bone systems, and inverse kinematics (IK). 

For detailed technical implementations, refer to the child pages:
- [3D Animator and Animation Clips](#7.1)
- [Spine 2D Skeletal Animation](#7.2)
- [Legacy Bone Animation and Inverse Kinematics](#7.3)

---

## Animation System Architecture

The animation architecture separates control logic from underlying clip data and target scene nodes. The runtime relies on controllers (`AnimatorController`, `AnimatorController2D`) to manage finite state machines containing states (`AnimatorState`, `AnimatorState2D`) and transitions.

### Core Animation Entities

Title: "Animation System Core Components"
```mermaid
graph TB
    subgraph "Logic & Control Layer"
        Animator["Animator [src/layaAir/laya/d3/component/Animator/Animator.ts]"]
        Animator2D["Animator2D [src/layaAir/laya/components/Animator2D.ts]"]
        Controller["AnimatorController [src/layaAir/laya/d3/component/Animator/AnimatorController.ts]"]
        Controller2D["AnimatorController2D [src/layaAir/laya/components/AnimatorController2D.ts]"]
        Layer["AnimatorControllerLayer [src/layaAir/laya/d3/component/Animator/AnimatorControllerLayer.ts]"]
        State["AnimatorState [src/layaAir/laya/d3/component/Animator/AnimatorState.ts]"]
        State2D["AnimatorState2D [src/layaAir/laya/components/AnimatorState2D.ts]"]
    end

    subgraph "Data & Resource Layer"
        Clip["AnimationClip [src/layaAir/laya/d3/animation/AnimationClip.ts]"]
        Parser["AnimatorControllerParse [src/layaAir/laya/components/AnimatorControllerParse.ts]"]
    end

    subgraph "Target Scene Nodes"
        Sprite3D["Sprite3D [src/layaAir/laya/d3/core/Sprite3D.ts]"]
        Sprite["Sprite [src/layaAir/laya/display/Sprite.ts]"]
    end

    Animator --> Controller
    Animator2D --> Controller2D
    Controller --> Layer
    Layer --> State
    State --> Clip
    Animator --> Sprite3D
    Animator2D --> Sprite
    Parser --> Controller
```
Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:28-87](), [src/layaAir/laya/components/Animator2D.ts:18-54](), [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15-37](), [src/layaAir/laya/components/AnimatorController2D.ts:15-39]()

---

## 3D Animator and Animation Clips

The 3D animation subsystem drives property evaluation and skeletal transformations on `Sprite3D` nodes. It handles state evaluation, blending, and parameter-driven transitions.

For comprehensive details on `AnimatorController`, `AnimatorState`, `AnimationClip`, keyframe node evaluation, and avatar masks, see [3D Animator and Animation Clips](#7.1).

Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:28-113](), [src/layaAir/laya/d3/component/Animator/AnimatorController.ts:15-37](), [src/layaAir/laya/d3/component/Animator/AnimatorState.ts:18-131]()

---

## Spine 2D Skeletal Animation

LayaAir integrates the Spine runtime to handle high-performance skeletal animations for 2D and 3D pipelines via `Spine2DRenderNode` and `Spine3DRenderer`. It supports various render modes (normal, optimized, baked, and rigid-body) managed through `SpineTemplet`.

For details on vertex buffer optimizations, shaders, and resource loading pipelines, see [Spine 2D Skeletal Animation](#7.2).

### Spine Runtime Mapping

Title: "Spine Runtime Architecture"
```mermaid
graph LR
    subgraph "Spine Render Nodes"
        SNode["Spine2DRenderNode [src/layaAir/laya/spine/Spine2DRenderNode.ts]"]
        S3D["Spine3DRenderer [src/layaAir/laya/spine/Spine3DRenderer.ts]"]
    end

    subgraph "Templates & Resources"
        STemplet["SpineTemplet [src/layaAir/laya/spine/SpineTemplet.ts]"]
        SLoader["SpineTempletLoader [src/layaAir/laya/spine/SpineTempletLoader.ts]"]
    end

    subgraph "Optimization Layer"
        BOP["BaseOptimizeRender [src/layaAir/laya/spine/web/base/optimize/BaseOptimizeRender.ts]"]
        SConst["SpineConst [src/layaAir/laya/spine/SpineConst.ts]"]
    end

    SNode --> STemplet
    S3D --> STemplet
    SLoader --> STemplet
    STemplet --> BOP
    BOP --> SConst
```
Sources: [src/layaAir/laya/spine/Spine2DRenderNode.ts:39-59](), [src/layaAir/laya/spine/Spine3DRenderer.ts:30-45](), [src/layaAir/laya/spine/SpineTemplet.ts:18-111]()

---

## Legacy Bone Animation and Inverse Kinematics

LayaAir retains backward compatibility for older skeletal formats via the `laya/ani` module (`Skeleton`, `Templet`, `MovieClip`, and `AnimationPlayer`). Additionally, the `laya/ik` module provides Inverse Kinematics solvers (CCD and FABRIK), bone constraints, and look-at targets for procedural animation adjustments.

For details on legacy parsers and IK solver implementations, see [Legacy Bone Animation and Inverse Kinematics](#7.3).

Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:1-28]()

---

## Animation Pipeline Flow

The execution lifecycle of animation evaluation flows from the component updater down to property writebacks on target nodes.

Title: "Animation Evaluation Sequence"
```mermaid
sequenceDiagram
    participant A as Animator / Animator2D
    participant C as AnimatorController
    participant S as AnimatorState
    participant T as AnimatorTransition
    participant N as Target Node

    A->>C: updateTo(animator)
    C->>S: getState()
    S->>T: check(normalizeTime, params)
    T-->>S: transition result
    S->>A: _realtimeDatas[]
    A->>N: update property
```
Sources: [src/layaAir/laya/d3/component/Animator/Animator.ts:79-87](), [src/layaAir/laya/components/Animator2D.ts:78-81](), [src/layaAir/laya/components/AnimatorState2D.ts:211-226]()

---

