<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 13 WebXR and Immersive Experiences · fetched 2026-11-12 -->

# WebXR and Immersive Experiences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/LibDeclarations/webxr.d.ts
- packages/dev/core/src/LibDeclarations/webxr.nativeextensions.d.ts
- packages/dev/core/src/LibDeclarations/webxr.webgpu.d.ts
- packages/dev/core/src/XR/features/Layers/WebXRCompositionLayer.ts
- packages/dev/core/src/XR/features/Layers/WebXRFallbackLayer.ts
- packages/dev/core/src/XR/features/Layers/WebXRWebGPUCompositionLayer.ts
- packages/dev/core/src/XR/features/Layers/WebXRWebGPUProjectionLayer.ts
- packages/dev/core/src/XR/features/WebXRLayers.pure.ts
- packages/dev/core/src/XR/features/WebXRLayersFallback.pure.ts
- packages/dev/core/src/XR/features/WebXRLayersFallback.ts
- packages/dev/core/src/XR/features/WebXRMeshDetector.ts
- packages/dev/core/src/XR/webXRExperienceHelper.ts
- packages/dev/core/src/XR/webXRGraphicsBinding.ts
- packages/dev/core/src/XR/webXRLayerRenderTargetTexture.ts
- packages/dev/core/src/XR/webXRLayerWrapper.ts
- packages/dev/core/src/XR/webXRRenderTargetTextureProvider.ts
- packages/dev/core/src/XR/webXRSessionManager.ts
- packages/dev/core/src/XR/webXRWebGLRenderTargetTextureProvider.ts
- packages/dev/core/src/XR/webXRWebGPURenderTargetTextureProvider.ts
- packages/dev/core/test/unit/Engines/WebGPU/webgpuWrapTexture.test.ts
- packages/dev/core/test/unit/XR/webXRExperienceHelper.test.ts
- packages/dev/core/test/unit/XR/webXRLayerControls.test.ts
- packages/dev/core/test/unit/XR/webXRLayers.test.ts
- packages/dev/core/test/unit/XR/webXRRenderTargetTextureProvider.test.ts
- packages/dev/core/test/unit/XR/webXRSessionManager.test.ts
- packages/dev/core/test/unit/XR/webXRWebGPUProjectionLayer.test.ts

</details>



The Babylon.js WebXR system provides a robust framework to create Virtual Reality (VR) and Augmented Reality (AR) experiences on the web by abstracting the native WebXR Device API. It handles session management, input sources, rendering layers, and a rich plugin-based features system for advanced XR interaction.

This system is composed of three principal subsystems:

- **XR Session Management and Experience Helpers** for handling XR session lifecycle, camera setup, and graphics bindings.
- **XR Features Manager** for enabling modular capabilities like teleportation, hand tracking, layers, and more.
- **Motion Controllers and Input Integration** to unify device input and provide 3D controller models.

This page summarizes the high-level architecture and relationships. Detailed technical documentation of each subsystem is provided in the child pages.

---

### System Architecture Overview

The architecture mediates between the native WebXR API provided by browsers and Babylon.js's rendering engine and scene graph. The core entities work together as follows:

```mermaid
graph TD
    subgraph "Browser_Native_Environment"
        XRSystem["XRSystem (Navigator.xr)"]
        XRSession["XRSession"]
    end

    subgraph "Babylon_Core_WebXR"
        SessMgr["WebXRSessionManager"]
        ExpHelper["WebXRExperienceHelper"]
        XRCamera["WebXRCamera"]
    end

    subgraph "Features_and_Input_Plugins"
        FeatMgr["WebXRFeaturesManager"]
        MotionCtrlMgr["WebXRMotionControllerManager"]
        Teleport["WebXRControllerTeleportation"]
        Pointer["WebXRControllerPointerSelection"]
        HandTracking["WebXRHandTracking"]
        NearInteraction["WebXRNearInteraction"]
        ControllerPhysics["WebXRControllerPhysics"]
        DepthSensing["WebXRDepthSensing"]
    end

    XRSystem -->|Requests Session| SessMgr
    SessMgr -->|Manages| XRSession
    ExpHelper --> SessMgr
    ExpHelper --> XRCamera
    ExpHelper --> FeatMgr
    FeatMgr --> MotionCtrlMgr
    FeatMgr --> Teleport
    FeatMgr --> Pointer
    FeatMgr --> HandTracking
    FeatMgr --> NearInteraction
    FeatMgr --> ControllerPhysics
    FeatMgr --> DepthSensing
```

*The diagram depicts how the Babylon.js classes map to native WebXR objects and features, illustrating a layered and extensible architecture.*

Sources:  
- `packages/dev/core/src/XR/webXRSessionManager.ts` [29-174]()  
- `packages/dev/core/src/XR/webXRExperienceHelper.ts` [34-88]()  
- `packages/dev/core/src/XR/webXRFeaturesManager.ts` [90-170]()

---

## XR Session Management and Experience Helper

At the foundation lies **session management**, which is crucial for starting, maintaining, and ending WebXR sessions.

- **WebXRSessionManager** is the low-level wrapper around the native `XRSession`. It handles requesting sessions in different modes (`immersive-vr`, `immersive-ar`, `inline`), initializes reference spaces (such as `local-floor` or `bounded-floor`), manages the XR render loop, and tracks the current XR frame state (`currentFrame`). It exposes observables for session lifecycle events and reference space changes. This class also deals with platform-specific graphics bindings like WebGL (via `XRWebGLBinding`) and WebGPU (via `XRGPUBinding`) for compositing XR layers. It manages the scaling factor to maintain consistent world units for spatial interactions [packages/dev/core/src/XR/webXRSessionManager.ts:29-174]().

- **WebXRExperienceHelper** builds on top to provide a high-level session lifecycle and state manager that coordinates the session, a specialized XR camera, and the features manager. It encapsulates the complexity of switching active cameras between standard and XR rigs, controls XR state transitions (`NOT_IN_XR`, `ENTERING_XR`, `IN_XR`), and manages spectator mode cameras when XR output is shown on an output canvas [packages/dev/core/src/XR/webXRExperienceHelper.ts:34-157]().

- **WebXRCamera** is a specialized camera derived from the Babylon camera system that automatically updates from XR tracking poses each frame. It manages multiple "rig cameras" for stereoscopic rendering, updates its position and rotation based on tracked user input, and provides observables for pose changes [packages/dev/core/src/XR/webXRCamera.ts]().

- **WebXRManagedOutputCanvas** manages the lifecycle and compatibility of the underlying HTML canvas used for XR rendering, making sure the canvas context is compatible with the XR layer rendering requirements [packages/dev/core/src/XR/webXRManagedOutputCanvas.ts]().

For deep technical details on session lifecycle, camera management, and canvas output, see the child page [XR Session Management and Experience Helper](#13.1).

---

## XR Features and Motion Controllers

Babylon.js implements an extensible **plugin system** called the `WebXRFeaturesManager` which allows modular addition of capabilities to XR experiences:

- The features manager centrally registers, enables, and disables XR features such as hand tracking, teleportation, near interaction, and depth sensing dynamically, based on the needs of the application and session capabilities [packages/dev/core/src/XR/webXRFeaturesManager.ts:90-170]().

- **Motion Controllers** are automatically discovered and managed via `WebXRMotionControllerManager`, which loads 3D controller models and maps input component data from the device into Babylon abstractions for seamless input handling.

- **Teleportation** (`WebXRControllerTeleportation`) enables locomotion by projecting rays and handling user input to move within the XR environment safely and naturally.

- **Pointer Selection** (`WebXRControllerPointerSelection`) integrates controller ray-based selection for UI and in-scene object interaction.

- **Hand Tracking** (`WebXRHandTracking`) tracks hand joints and provides visual meshes for hands.

- **Near Interaction** (`WebXRNearInteraction`) allows users to interact with objects using direct touch or grab gestures.

- **Controller Physics** (`WebXRControllerPhysics`) ties XR input devices into Babylon.js physics simulations.

- **Depth Sensing** (`WebXRDepthSensing`) provides access to environment depth information to help with occlusion and realistic rendering in AR.

This modular design encourages scalability and extensibility with clear mapping between feature classes and user-interaction concepts:

```mermaid
graph LR
    FM["WebXRFeaturesManager"] --> WHT["WebXRHandTracking"]
    FM --> WBT["WebXRBodyTracking"]
    FM --> WCT["WebXRControllerTeleportation"]
    FM --> WNI["WebXRNearInteraction"]
    FM --> WCP["WebXRControllerPhysics"]
    FM --> WDS["WebXRDepthSensing"]
    FM --> WCPS["WebXRControllerPointerSelection"]

    WHT --> "Hand Joints & Mesh"
    WBT --> "Full Body Tracking"
    WCT --> "Locomotion via Teleport"
    WNI --> "Direct Object Interaction"
    WCP --> "Physics Integration"
    WDS --> "Environment Depth"
    WCPS --> "UI Pointer Selection"
```

For comprehensive information about features, motion controller support, and input component integration, see the child page [XR Features and Motion Controllers](#13.2).

Sources:  
- `packages/dev/core/src/XR/webXRFeaturesManager.ts` [90-170]()

---

## Summary of Core Classes and Their Roles

| Class                      | Responsibility                                            | File Path                                  |
|----------------------------|-----------------------------------------------------------|--------------------------------------------|
| `WebXRSessionManager`      | Manages native XRSession, session lifecycle, reference spaces, graphics bindings, and render loop. | `packages/dev/core/src/XR/webXRSessionManager.ts`    |
| `WebXRExperienceHelper`    | High-level orchestrator combining session, camera, and features with state management. | `packages/dev/core/src/XR/webXRExperienceHelper.ts`  |
| `WebXRCamera`              | Specialized camera that syncs with XR device poses for stereo rendering. | `packages/dev/core/src/XR/webXRCamera.ts`             |
| `WebXRFeaturesManager`     | Plugin-based system managing XR feature lifecycles and enabling modular capabilities. | `packages/dev/core/src/XR/webXRFeaturesManager.ts`    |
| `WebXRMotionControllerManager` | Manages XR controller models and input abstractions.  | `packages/dev/core/src/XR/motionController/webXRMotionControllerManager.ts` |
| `WebXRManagedOutputCanvas` | Manages the canvas and WebGL/WebGPU context for XR rendering. | `packages/dev/core/src/XR/webXRManagedOutputCanvas.ts` |

These core classes work together to provide a complete WebXR framework allowing developers to build sophisticated, immersive WebXR applications with ease and extensibility.

---

This page serves as a high-level introduction. For implementation details and API references, please consult the child pages:

- [XR Session Management and Experience Helper](#13.1)  
- [XR Features and Motion Controllers](#13.2)

---

**Sources:**  
- `packages/dev/core/src/XR/webXRSessionManager.ts` [1-174]()  
- `packages/dev/core/src/XR/webXRExperienceHelper.ts` [1-157]()  
- `packages/dev/core/src/XR/webXRCamera.ts` [15-54]()  
- `packages/dev/core/src/XR/webXRFeaturesManager.ts` [90-170]()  
- `packages/dev/core/src/XR/webXRManagedOutputCanvas.ts` [1-109]()

---

