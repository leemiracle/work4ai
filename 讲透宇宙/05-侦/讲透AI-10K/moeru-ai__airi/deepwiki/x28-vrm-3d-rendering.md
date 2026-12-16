<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page VRM 3D Rendering · fetched 2026-11-19 -->

# VRM 3D Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.test.ts](apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.test.ts)
- [apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.ts](apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.ts)
- [apps/stage-web/src/pages/devtools/model-driver-mediapipe.vue](apps/stage-web/src/pages/devtools/model-driver-mediapipe.vue)
- [apps/stage-web/src/pages/devtools/vrm-model-position.browser.test.ts](apps/stage-web/src/pages/devtools/vrm-model-position.browser.test.ts)
- [packages/stage-ui-three/package.json](packages/stage-ui-three/package.json)
- [packages/stage-ui-three/src/components/Model/VRMModel.vue](packages/stage-ui-three/src/components/Model/VRMModel.vue)
- [packages/stage-ui-three/src/components/ThreeScene.vue](packages/stage-ui-three/src/components/ThreeScene.vue)
- [packages/stage-ui-three/src/composables/vrm/index.ts](packages/stage-ui-three/src/composables/vrm/index.ts)
- [packages/stage-ui-three/src/composables/vrm/internal-hooks.ts](packages/stage-ui-three/src/composables/vrm/internal-hooks.ts)
- [packages/stage-ui-three/src/composables/vrm/loader.ts](packages/stage-ui-three/src/composables/vrm/loader.ts)
- [packages/stage-ui-three/src/composables/vrm/outline.ts](packages/stage-ui-three/src/composables/vrm/outline.ts)
- [packages/stage-ui-three/src/composables/vrm/utils/index.ts](packages/stage-ui-three/src/composables/vrm/utils/index.ts)
- [packages/stage-ui-three/src/stores/model-store.ts](packages/stage-ui-three/src/stores/model-store.ts)
- [packages/stage-ui-three/src/trace/types.ts](packages/stage-ui-three/src/trace/types.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/model-selector/model-selector.vue](packages/stage-ui/src/components/scenarios/dialogs/model-selector/model-selector.vue)
- [packages/stage-ui/src/stores/display-models.test.ts](packages/stage-ui/src/stores/display-models.test.ts)
- [packages/stage-ui/src/stores/display-models.ts](packages/stage-ui/src/stores/display-models.ts)

</details>



This document describes the VRM 3D character rendering system in AIRI, along with its TresJS/Three.js integration via the `@proj-airi/stage-ui-three` package `[packages/stage-ui-three/package.json:2-5]`, camera controls, and the complementary character renderers (`stage-ui-spine`, `stage-ui-mmd`, `stage-ui-tachie`) orchestrated by the root stage component. VRM (Virtual Reality Model) is an open file format for 3D humanoid avatars based on glTF 2.0. AIRI leverages **TresJS** (a Vue.js wrapper for Three.js) together with **@pixiv/three-vrm** `[packages/stage-ui-three/package.json:28-31]` to render and animate these models with real-time lip sync, expressions, and interactive camera controls.

For 2D Live2D rendering, see [Live2D Rendering (3.6.1)]. For autonomous behavior systems, see [Character Orchestrator and Spark Protocol (3.6.3)].

---

## Purpose and Scope

The VRM 3D Rendering subsystem provides:

- **Model Loading & Caching**: Support for `.vrm` models via `useVRMLoader` featuring customized loaders like `AiriMToonMaterialLoaderPlugin`, as well as Spine, MMD, and Tachie archives `[packages/stage-ui/src/stores/display-models.ts:27-36]`.
- **3D Scene Management**: A complete 3D scene environment constructed with TresJS including cameras, lighting, skyboxes, and post-processing, encapsulated in `ThreeScene.vue` `[packages/stage-ui-three/src/components/ThreeScene.vue:1-8]`.
- **Animation Pipeline**: Supports idle animations, procedural blinking, eye saccades, and blend shape driven expressions and emotions `[packages/stage-ui-three/src/components/Model/VRMModel.vue:70-77]`.
- **Lip Sync**: Real-time lip sync based on audio input linked to VRM blend shapes with smooth vowel morphing via `useVRMLipSync` `[packages/stage-ui-three/src/components/Model/VRMModel.vue:214-215]`.
- **Multi-renderer Orchestration**: Unified integration of VRM, Live2D, Spine, MMD, and Tachie renderers within the root stage to enable runtime renderer switching.

Sources: `[packages/stage-ui-three/package.json:2-5]`, `[packages/stage-ui-three/src/components/ThreeScene.vue:1-8]`, `[packages/stage-ui-three/src/components/Model/VRMModel.vue:70-215]`, `[packages/stage-ui/src/stores/display-models.ts:27-36]`

---

## TresJS and Three.js Integration (`stage-ui-three`)

The core 3D rendering pipeline is implemented in the `@proj-airi/stage-ui-three` package `[packages/stage-ui-three/package.json:2-5]`. TresJS binds Vue composables and templates to Three.js objects, enabling reactive control of the 3D scene with Vue's fine-grained reactivity and lifecycle hooks.

### Scene Architecture and State Management

All model and scene configuration is centralized in a Pinia store `useModelStore` `[packages/stage-ui-three/src/stores/model-store.ts:90-190]`, which tracks:
- Model transforms (offset, rotation) `[packages/stage-ui-three/src/stores/model-store.ts:83-86]`,
- Camera position and field of view `[packages/stage-ui-three/src/stores/model-store.ts:84]`,
- Lighting parameters and HDR skybox integration `[packages/stage-ui-three/src/stores/model-store.ts:7-10]`,
- Scene lifecycle phases (`pending`, `loading`, `mounted`, etc.) `[packages/stage-ui-three/src/stores/model-store.ts:26]`,
- Tracking modes (e.g., camera tracking, mouse tracking) `[packages/stage-ui-three/src/stores/model-store.ts:25]`,
- Scene mutation locks to coordinate async updates `[packages/stage-ui-three/src/stores/model-store.ts:124]`.

This store broadcasts cross-window model view update events using `@vueuse/core`'s `useBroadcastChannel` `[packages/stage-ui-three/src/stores/model-store.ts:91-113]`.

Title: "VRM Rendering Data Flow"
```mermaid
graph TD
    subgraph StateManagementLayer["StateManagementLayer"]
        useModelStore["useModelStore"]
        useThreeCamera["useThreeCamera"]
        useThreeViewControl["useThreeViewControl"]
    end

    subgraph ComponentLayer["ComponentLayer"]
        ThreeScene["ThreeScene.vue"]
        VRMModel["VRMModel.vue"]
        OrbitControls["OrbitControls"]
        SkyBox["SkyBox"]
    end

    subgraph ExternalLibraries["ExternalLibraries"]
        TresCore["@tresjs/core"]
        ThreeVrm["@pixiv/three-vrm"]
        ThreeJs["three.js"]
    end

    useModelStore -->|"injects state data"| ThreeScene
    useThreeCamera -->|"binds camera params"| useModelStore
    useThreeViewControl -->|"updates model offset"| useModelStore
    ThreeScene -->|"mounts VRMModel subtree"| VRMModel
    ThreeScene -->|"includes orbit controls"| OrbitControls
    ThreeScene -->|"includes environment skybox"| SkyBox
    VRMModel -->|"loads VRM assets using"| ThreeVrm
    VRMModel -->|"runs animation frame via"| TresCore
    OrbitControls -->|"controls camera via"| ThreeJs
```
Sources: `[packages/stage-ui-three/src/stores/model-store.ts:90-190]`, `[packages/stage-ui-three/src/components/ThreeScene.vue:46-60]`, `[packages/stage-ui-three/src/components/Model/VRMModel.vue:178-196]`

---

## VRM Model Support and Animation Pipeline

### VRMModel.vue Core Implementation

The `VRMModel.vue` component manages the full VRM model lifecycle `[packages/stage-ui-three/src/components/Model/VRMModel.vue:2-115]`:

- **Model Loading & Caching**: Asynchronously loads `.vrm` files via `loadVrm` and related loaders, caching loaded VRM instances in cache utils using `stashManagedVrmInstance` and `takeManagedVrmInstance` for reuse `[packages/stage-ui-three/src/components/Model/VRMModel.vue:94-97]`.
- **Scene Graph Management**: Holds references to a Three.js `Group` that contains the VRM model and manages the VRM-specific rig info `[packages/stage-ui-three/src/components/Model/VRMModel.vue:179-182]`.
- **Animation Frame Loop**: Registers a frame hook via TresJS's `useLoop()` that steps animation mixers, spring bone physics, eye-movement saccades, and inverse kinematics on each render frame `[packages/stage-ui-three/src/components/Model/VRMModel.vue:194-200]`.
- **Shader and Material Customization**: Injects Non-Photorealistic Rendering (NPR) shader parameters and Image-Based Lighting (IBL) probes for advanced stylized rendering effects `[packages/stage-ui-three/src/components/Model/VRMModel.vue:62-67]`.
- **Lifecycle Events and Errors**: Emits lifecycle events (`loadingProgress`, `loaded`, `error`) and supports robust error handling during model parsing and animation loading `[packages/stage-ui-three/src/components/Model/VRMModel.vue:147-155]`.

Title: "VRM Model Pipeline and Execution Flow"
```mermaid
graph TD
    subgraph Composables["ComposablesLayer"]
        loadVrm["loadVrm"]
        useBlink["useBlink"]
        useIdleEyeSaccades["useIdleEyeSaccades"]
        useVRMEmote["useVRMEmote"]
        useVRMLipSync["useVRMLipSync"]
    end

    subgraph Component["VRMModelComponent"]
        VRMModelComp["VRMModel.vue"]
        AnimationMixer["AnimationMixer"]
        UseLoop["useLoop"]
    end

    subgraph ThreeEngine["ThreeJsTresRuntime"]
        TresContext["useTresContext"]
        SpringBones["SpringBonePhysics"]
    end

    loadVrm -->|"instantiates VRM"| VRMModelComp
    useBlink -->|"drives eye blink"| VRMModelComp
    useIdleEyeSaccades -->|"drives saccades"| VRMModelComp
    useVRMEmote -->|"drives blend shapes"| VRMModelComp
    useVRMLipSync -->|"drives vowel morphs"| VRMModelComp
    VRMModelComp -->|"steps mixer"| AnimationMixer
    UseLoop -->|"triggers frame update"| VRMModelComp
    TresContext -->|"supplies renderer/scene"| VRMModelComp
    VRMModelComp -->|"updates physics"| SpringBones
```
Sources: `[packages/stage-ui-three/src/components/Model/VRMModel.vue:2-215]`, `[packages/stage-ui-three/src/composables/vrm/animation.ts:18-185]`, `[packages/stage-ui-three/src/composables/vrm/expression.ts:15-115]`

### Animation, Expressions, and Lip Sync

- **Animations**: Loads VRM animations from assets and sets up an `AnimationMixer` to play idle loops and blend expression animations smoothly `[packages/stage-ui-three/src/composables/vrm/animation.ts:18-48]`. Root position tracks are re-anchored using `reAnchorRootPositionTrack` `[packages/stage-ui-three/src/composables/vrm/animation.ts:54-90]`.
- **Emotional Expression Management (`useVRMEmote`)**: Manages blend shape expression states with timed transitions and easing curves to shape facial emotions like happy/sad/angry `[packages/stage-ui-three/src/composables/vrm/expression.ts:15-115]`. It tracks owned morphs and avoids conflicts with independent blink or lip sync morphs.
- **Lip Sync Support (`useVRMLipSync`)**: Establishes Web Audio API processing nodes to analyze incoming audio from an external `AudioBufferSourceNode`, driving VRM blend shapes mapped to vowels (`aa`, `ee`, `ih`, `oh`, `ou`) `[packages/stage-ui-three/src/components/Model/VRMModel.vue:214-215]`.
- **Procedural Eye and Blink Movements**: Incorporates `useBlink` and `useIdleEyeSaccades` hooks to add natural eye darting and blinking idle movements during animation loops `[packages/stage-ui-three/src/composables/vrm/animation.ts:92-185]`.

Sources: `[packages/stage-ui-three/src/components/Model/VRMModel.vue:2-215]`, `[packages/stage-ui-three/src/composables/vrm/animation.ts:18-185]`, `[packages/stage-ui-three/src/composables/vrm/expression.ts:15-115]`

---

## Camera Controls and Environment

Camera and user interaction are managed in `ThreeScene.vue` `[packages/stage-ui-three/src/components/ThreeScene.vue:50-100]`:

- **OrbitControls Component**: Provides mouse or touch orbit (rotation & zoom) control of the 3D camera dynamically enabled or disabled by the `enableOrbitControls` prop, which defaults to `true` on desktop and Electron Tamagotchi but disables on mobile platforms to prevent conflict with UI gestures `[packages/stage-ui-three/src/components/ThreeScene.vue:90-98]`.
- **Lighting**: Combines directional lights and HDR environment lighting using cube map skyboxes (`SkyBox.vue`) to achieve photorealistic and stylized illumination effects, including spherical harmonics for image-based lighting computations.
- **Post-processing Pipeline**: Uses TresJS-compatible post-processing passes including `HueSaturationPmndrs` and `EffectComposerPmndrs` for color adjustments and tone mapping (ACES Filmic) to enhance final output appearance `[packages/stage-ui-three/src/components/ThreeScene.vue:22-37]`.

Sources: `[packages/stage-ui-three/src/components/ThreeScene.vue:22-98]`, `[packages/stage-ui-three/src/stores/model-store.ts:80-110]`

---

## Alternative Character Renderers (`stage-ui-spine`, `stage-ui-mmd`, `stage-ui-tachie`)

The main stage component abstracts the character renderer behind reactive settings state, enabling dynamic switching between VRM 3D and 2D skeletal or layered renderers:

Title: "Multi-Renderer Stage Orchestration"
```mermaid
graph TD
    subgraph StageOrchestratorLayer["StageOrchestratorLayer"]
        StageVue["Stage.vue"]
        useSettings["useSettings"]
        useDisplayModelsStore["useDisplayModelsStore"]
    end

    subgraph RendererPackages["RendererPackages"]
        ThreeScene["ThreeScene.vue"]
        Live2DScene["Live2DScene.vue"]
        SpineScene["SpineScene.vue"]
        MMDScene["MMDScene.vue"]
        TachieScene["TachieScene.vue"]
    end

    useSettings -->|"provides renderer config"| StageVue
    useDisplayModelsStore -->|"resolves model format"| StageVue
    StageVue -->|"renders VRM when vrm"| ThreeScene
    StageVue -->|"renders Live2D when live2d"| Live2DScene
    StageVue -->|"renders Spine when spine"| SpineScene
    StageVue -->|"renders MMD when mmd"| MMDScene
    StageVue -->|"renders Tachie when tachie"| TachieScene
```
Sources: `[apps/stage-web/src/pages/devtools/model-driver-mediapipe.vue:67-69]`, `[packages/stage-ui/src/stores/display-models.ts:27-36]`

### Spine, MMD, and Tachie Renderer Details

- **`stage-ui-spine`**: Implements rendering of 2D skeletal animation assets using Esoteric Software’s Spine runtime. Supports premultiplied alpha blending, animation crossfade durations, and idle animation toggling.
- **`stage-ui-mmd`**: Supports MikuMikuDance model rendering using Three.js MMD loaders, enabling polygonal bone transformations and choreographed motion playback delineated for `.pmx`, `.pmd`, or PMX directory models.
- **`stage-ui-tachie`**: Provides a 2D layered standee renderer for visual novel-style Tachie images with state-driven expression switching and simple animations.

Sources: `[apps/stage-web/src/pages/devtools/model-driver-mediapipe.vue:67-69]`, `[packages/stage-ui/src/stores/display-models.ts:27-36]`

---

## Runtime Diagnostics and Tracing

The `stage-ui-three` package features a structured tracing and telemetry system to inspect rendering lifecycle and VRM state transitions `[packages/stage-ui-three/src/trace/types.ts:1-162]` through dedicated event emissions managed via diagnostics stores such as `stage-three-runtime-diagnostics.ts` `[apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.ts:1-15]` (with test suites in `stage-three-runtime-diagnostics.test.ts` `[apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.test.ts:1-35]`):

| Trace Event | Description | Reference |
| --- | --- | --- |
| `stageThreeTraceVrmUpdateFrameEvent` | Logs timing of animation updating including IK and spring bone calculations. | `[packages/stage-ui-three/src/trace/types.ts:36-50]` |
| `stageThreeTraceThreeScenePhaseEvent` | Records phase changes in scene lifecycle (`pending`, `loading`, `mounted`, `error`). | `[packages/stage-ui-three/src/trace/types.ts:79-85]` |
| `stageThreeTraceVrmLoadErrorEvent` | Captures errors during VRM loading and model parsing, including raw error message details. | `[packages/stage-ui-three/src/trace/types.ts:144-144]` |
| `stageThreeTraceThreeSceneSubtreeEvent` | Records structural changes in the scene graph, e.g., mounting/unmounting model or lights. | `[packages/stage-ui-three/src/trace/types.ts:87-92]` |

Sources: `[packages/stage-ui-three/src/trace/types.ts:1-162]`, `[apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.ts:1-15]`, `[apps/stage-tamagotchi/src/renderer/stores/stage-three-runtime-diagnostics.test.ts:1-35]`

---

## Summary

| Aspect | Relevant Component / Package | Key Features |
| --- | --- | --- |
| VRM 3D Model Loading & Caching | `packages/stage-ui-three/src/components/Model/VRMModel.vue` | Async load, caching, sequence validation |
| 3D Scene & Camera Management | `packages/stage-ui-three/src/components/ThreeScene.vue` | OrbitControls, HDR skybox, post-processing |
| Animation & Expression Handling | `packages/stage-ui-three/src/composables/vrm/` | AnimationMixer, Idle blinking, expression/emote system |
| Lip Sync | `packages/stage-ui-three/src/composables/vrm/lip-sync.ts` | Audio-driven blend shape morphing |
| Multi-renderer Stage Orchestration | `packages/stage-ui/src/` | Runtime switching between VRM, Live2D, Spine, MMD, Tachie |

Sources: `[packages/stage-ui-three/src/components/Model/VRMModel.vue:1-115]`, `[packages/stage-ui-three/src/components/ThreeScene.vue:1-100]`, `[packages/stage-ui/src/stores/display-models.ts:27-36]`

---

