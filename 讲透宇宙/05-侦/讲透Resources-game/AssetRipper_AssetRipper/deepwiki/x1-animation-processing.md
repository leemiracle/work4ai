<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · extra page Animation Processing · fetched 2026-11-16 -->

# Animation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.CurveData.cs](Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.CurveData.cs)
- [Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs](Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs)
- [Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs](Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs)
- [Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs](Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs)
- [Source/AssetRipper.Processing/AnimationClips/Editor/StreamedFrame.cs](Source/AssetRipper.Processing/AnimationClips/Editor/StreamedFrame.cs)
- [Source/AssetRipper.Processing/AnimationClips/PathChecksumCache.cs](Source/AssetRipper.Processing/AnimationClips/PathChecksumCache.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateContext.cs](Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateContext.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/BidirectionalDictionary.cs](Source/AssetRipper.Processing/AnimatorControllers/BidirectionalDictionary.cs)
- [Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs](Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimationCurveExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimationCurveExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorControllerExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorControllerExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AnimatorStateMachineExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AnimatorStateMachineExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/AudioClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/AudioClipExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/BlendTreeExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/BlendTreeExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/BlendTreeNodeConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/BlendTreeNodeConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/ControllerConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/ControllerConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/BindingCustomType.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/BindingCustomType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/TransformType.cs](Source/AssetRipper.SourceGenerated.Extensions/Enums/AnimationClip/GenericBinding/TransformType.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Float.cs](Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Float.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Quaternionf.cs](Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Quaternionf.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Vector3f.cs](Source/AssetRipper.SourceGenerated.Extensions/KeyframeExtensions.Vector3f.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StateConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StateConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/StreamedClipExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/StreamedClipExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/TransitionConstantExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/TransitionConstantExtensions.cs)
- [Source/AssetRipper.SourceGenerated.Extensions/Vector3CurveExtensions.cs](Source/AssetRipper.SourceGenerated.Extensions/Vector3CurveExtensions.cs)

</details>



## Purpose and Scope

Animation processing in AssetRipper is responsible for reconstructing high-level, editor-compatible animation assets—such as `AnimatorController` hierarchies, `AnimatorStateMachine`, `BlendTree`, and keyframed `AnimationClip` objects—from optimized, flat runtime structures like `ControllerConstant`, `StateMachineConstant`, and `StreamedClip`. 

This processing occurs primarily within the `AssetRipper.Processing.AnimatorControllers` and `AssetRipper.Processing.AnimationClips` namespaces, orchestrated by `AnimatorControllerProcessor` and `AnimationClipConverter`.

Sources: `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs:20-88]()`, `[Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:38-76]()`

---

## AnimatorController Reconstruction Pipeline

The `AnimatorControllerProcessor` implements `IAssetProcessor` to fetch release-mode `IAnimatorController` assets from game bundles and rebuild their editor hierarchies. It delegates state machine generation to `VirtualAnimationFactory` and `AnimatorStateMachineContext`.

**Diagram: Controller Reconstruction Code Entity Flow**
```mermaid
graph TD
    ACP["AnimatorControllerProcessor.Process()"] --> VAF["VirtualAnimationFactory.CreateRootAnimatorStateMachine()"]
    VAF --> ASMC["AnimatorStateMachineContext.Process()"]
    ASMC --> SSC["StateContext.Process()"]
    ACP --> IP["InitializeParameter()"]
    ACP --> IL["InitializeLayer()"]
    IP --> IAC["IAnimatorController"]
    IL --> IAC
    ASMC --> IAC
```
Sources: `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorControllerProcessor.cs:20-117]()`, `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:162-167]()`, `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153]()`

---

## VirtualAnimationFactory Asset Creation

`VirtualAnimationFactory` provides static factory routines to construct virtual animator assets inside a `ProcessedAssetCollection`.

### Key Factory Methods

| Method | Return Type | Role / Implementation |
| :--- | :--- | :--- |
| `CreateRootAnimatorStateMachine` | `IAnimatorStateMachine` | Instantiates and runs `AnimatorStateMachineContext` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:162-167]()`. |
| `CreateStateMachine` | `IAnimatorStateMachine` | Creates an individual state machine asset with `HideFlags.HideInHierarchy` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:169-172]()`. |
| `CreateBlendTree` | `IBlendTree` | Reconstructs blend trees and child parameters from `IBlendTreeNodeConstant` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:79-116]()`. |
| `CreateMotion` | `IMotion` | Resolves node bindings to either a sub-blend tree or an `AnimationClip` `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:33-77]()`. |

Sources: `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:25-172]()`

---

## Blend Tree Reconstruction

Blend tree structures are unpacked recursively by inspecting `IBlendTreeNodeConstant` node arrays. Leaf nodes link to animation clips via index mappings, while internal nodes define blending types (1D, 2D, Direct) and parameters.

**Diagram: Blend Tree Node Resolution**
```mermaid
graph TD
    CM["VirtualAnimationFactory.CreateMotion()"] --> BT{"node.IsBlendTree()?"}
    BT -->|Yes| CBT["VirtualAnimationFactory.CreateBlendTree()"]
    BT -->|No| IDX["Resolve clipIndex via LeafInfoArray"]
    IDX --> AC["controller.AnimationClipsP[clipIndex]"]
    CBT --> ANC["AddAndInitializeNewChild()"]
    ANC --> CM
```
Sources: `[Source/AssetRipper.Processing/AnimatorControllers/VirtualAnimationFactory.cs:33-157]()`, `[Source/AssetRipper.SourceGenerated.Extensions/BlendTreeNodeConstantExtensions.cs:9-64]()`

---

## AnimationClip Conversion & Path Checksum Recovery

`AnimationClipConverter` unpacks optimized storage formats (`StreamedClip`, `DenseClip`, `ConstantClip`) into standard animation curves. `CustomCurveResolver` resolves attribute names for custom curves such as blend shapes, materials, and sprite renderers.

**Diagram: Animation Processing Code Entity Architecture**
```mermaid
graph TD
    ACC["AnimationClipConverter.ProcessInner()"] --> ISC["GenerateFramesFromStreamedClip()"]
    ACC --> PDC["ProcessDenses()"]
    ACC --> PCC["ProcessConstant()"]
    ISC --> SRK["StreamedCurveKey.CalculateSlopes()"]
    ACC --> CCR["CustomCurveResolver.ToAttributeName()"]
    ACC --> PCCACHE["PathChecksumCache.Add()"]
```
Sources: `[Source/AssetRipper.Processing/AnimationClips/AnimationClipConverter.cs:53-76]()`, `[Source/AssetRipper.Processing/AnimationClips/CustomCurveResolver.cs:37-130]()`, `[Source/AssetRipper.Processing/AnimationClips/PathChecksumCache.cs:118-129]()`

### Slope and Curve Calculations
For `StreamedClip` instances, `StreamedCurveKey.CalculateSlopes` evaluates cubic Bezier coefficients across keyframe intervals to reconstitute tangents, handling special cases like negative infinity slopes on newer Unity versions (`[Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs:52-52]()`).

Sources: `[Source/AssetRipper.Processing/AnimationClips/Editor/StreamedCurveKey.cs:25-52]()`, `[Source/AssetRipper.SourceGenerated.Extensions/AnimationClipExtensions.cs:52-52]()`

---

## AnimatorStateMachineContext and Transitions

`AnimatorStateMachineContext` manages state machine topology resolution, resolving flat constant arrays into nested editor state machines, especially for Unity 5+ layouts using FullPath identifiers. Transition properties are evaluated via extension methods like `TransitionConstantExtensions`.

| Phase | Action | Purpose |
| :--- | :--- | :--- |
| Initialization | `StateContext.Process()` | Unpacks state constants and behaviors. |
| Topology | `AssignStateMachineNames()` | Resolves parent-child relationships and FullPaths. |
| Fallbacks | `LocateUnknownStateMachines...()` | Infers parentage via entry/exit transition links. |
| Finalization | `AssignChildStateMachines()` | Establishes state machine transitions and default states. |

Sources: `[Source/AssetRipper.Processing/AnimatorControllers/AnimatorStateMachineContext.cs:77-153]()`, `[Source/AssetRipper.SourceGenerated.Extensions/TransitionConstantExtensions.cs:9-63]()`

---

