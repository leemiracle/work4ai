<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 20 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .build/config.json
- .github/instructions/tree-shaking.instructions.md
- packages/dev/core/src/Behaviors/Meshes/fadeInOutBehavior.ts
- packages/dev/core/src/Cameras/arcRotateCamera.ts
- packages/dev/core/src/Cameras/camera.ts
- packages/dev/core/src/Cameras/flyCamera.ts
- packages/dev/core/src/Cameras/freeCamera.ts
- packages/dev/core/src/Cameras/targetCamera.ts
- packages/dev/core/src/Collisions/gpuPicker.ts
- packages/dev/core/src/DeviceInput/InputDevices/deviceSource.ts
- packages/dev/core/src/DeviceInput/InputDevices/deviceSourceManager.ts
- packages/dev/core/src/DeviceInput/eventFactory.ts
- packages/dev/core/src/DeviceInput/inputInterfaces.ts
- packages/dev/core/src/DeviceInput/internalDeviceSourceManager.ts
- packages/dev/core/src/DeviceInput/nativeDeviceInputSystem.ts
- packages/dev/core/src/DeviceInput/webDeviceInputSystem.ts
- packages/dev/core/src/Engines/WebGPU/webgpuShaderProcessorsWGSL.pure.ts
- packages/dev/core/src/Engines/constants.ts
- packages/dev/core/src/Inputs/scene.inputManager.ts
- packages/dev/core/src/Lights/shadowLight.ts
- packages/dev/core/src/Materials/Background/backgroundMaterial.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/currentScreenBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/depthSourceBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/imageSourceBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/lightBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/sceneDepthBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/smartFilterTextureBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Dual/textureBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Fragment/fragmentOutputBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/Fragment/prePassOutputBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/GaussianSplatting/gaussianSplattingBlock.pure.ts
- packages/dev/core/src/Materials/Node/Blocks/Input/prePassTextureBlock.ts
- packages/dev/core/src/Materials/Node/Blocks/PBR/pbrMetallicRoughnessBlock.ts
- packages/dev/core/src/Materials/Node/nodeMaterial.ts
- packages/dev/core/src/Materials/Node/nodeMaterialBlock.ts
- packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts
- packages/dev/core/src/Materials/Node/nodeMaterialDefault.ts
- packages/dev/core/src/Materials/PBR/pbrBaseMaterial.ts
- packages/dev/core/src/Materials/materialHelper.functions.ts
- packages/dev/core/src/Materials/shaderMaterial.ts
- packages/dev/core/src/Materials/standardMaterial.ts
- packages/dev/core/src/Meshes/GaussianSplatting/gaussianSplatting.functions.ts
- packages/dev/core/src/Meshes/GaussianSplatting/gaussianSplattingMesh.pure.ts
- packages/dev/core/src/Meshes/GaussianSplatting/gaussianSplattingMeshBase.pure.ts
- packages/dev/core/src/Meshes/GaussianSplatting/gaussianSplattingSortWorker.ts
- packages/dev/core/src/Meshes/abstractMesh.ts
- packages/dev/core/src/Meshes/instancedMesh.ts
- packages/dev/core/src/Meshes/mesh.ts
- packages/dev/core/src/Misc/precisionDate.ts
- packages/dev/core/src/Misc/snapshotRenderingHelper.ts
- packages/dev/core/src/Particles/Node/Blocks/particleLocalVariableBlock.ts
- packages/dev/core/src/Rendering/IBLShadows/iblShadowsRenderPipeline.pure.ts
- packages/dev/core/src/Rendering/IBLShadows/iblShadowsVoxelRenderer.pure.ts
- packages/dev/core/src/Rendering/depthRenderer.pure.ts
- packages/dev/core/src/Rendering/geometryBufferRenderer.pure.ts
- packages/dev/core/src/Rendering/prePassRenderer.ts
- packages/dev/core/src/Shaders/default.fragment.fx
- packages/dev/core/src/Shaders/pbr.fragment.fx
- packages/dev/core/src/ShadersWGSL/ShadersInclude/shadowsVertex.fx
- packages/dev/core/src/ShadersWGSL/default.fragment.fx
- packages/dev/core/src/ShadersWGSL/pbr.fragment.fx
- packages/dev/core/src/scene.ts
- packages/dev/core/test/unit/DeviceInput/babylon.deviceInput.test.ts
- packages/dev/core/test/unit/DeviceInput/babylon.inputManager.test.ts
- packages/dev/core/test/unit/DeviceInput/babylon.webDeviceInputSystem.test.ts
- packages/dev/core/test/unit/Engines/WebGPU/webgpuShaderProcessorWGSL.test.ts
- packages/dev/core/test/unit/Materials/materialHelper.functions.test.ts
- packages/dev/core/test/unit/Meshes/babylon.gaussianSplatting.streamingPart.test.ts
- packages/dev/inspector-v2/src/components/properties/nodes/gaussianSplattingProperties.tsx
- packages/dev/loaders/src/SPLAT/gaussianSplattingStream.ts
- packages/dev/loaders/src/SPLAT/gaussianSplattingWorkBuffer.ts
- packages/dev/loaders/src/SPLAT/gaussianSplattingWorkBufferShaders.ts
- packages/dev/loaders/test/unit/SPLAT/gaussianSplattingStreamBudget.test.ts
- packages/tools/smartFiltersEditorControl/package.json
- packages/tools/tests/test/unit/treeShakingSideEffects.test.ts
- packages/tools/tests/test/visualization/ReferenceImages/SpaceDeK.png
- packages/tools/tests/test/visualization/ReferenceImages/gsplat-loading-rh.png
- packages/tools/tests/test/visualization/ReferenceImages/gsplat-lod-compound.png
- packages/tools/tests/test/visualization/ReferenceImages/particles.png
- packages/tools/tests/test/visualization/config.json
- scripts/treeshaking/side-effects-manifest/core/Shaders.json
- scripts/treeshaking/side-effects-manifest/core/ShadersWGSL.json

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Babylon.js engine. It serves as a technical reference for onboarding engineers to navigate the architectural patterns and naming conventions found in the repository.

## Engine Hierarchy

The Babylon.js engine follows a tiered abstraction strategy to support multiple graphics APIs (WebGL 1/2, WebGPU) and platforms (Web, Native).

| Term | Definition | Code Pointers |
| :--- | :--- | :--- |
| **AbstractEngine** | The top-level base class providing platform-agnostic logic such as loading screens, render pass management, and texture loading. | [packages/dev/core/src/Engines/webgpuEngine.ts:7-14]() |
| **ThinEngine** | A minimal version of the engine that handles raw GPU resource management (buffers, effects, textures) without the full overhead of a `Scene`. | [packages/dev/core/src/Engines/thinEngine.ts:1-1]() |
| **Engine** | The primary class used by developers, extending `ThinEngine` with high-level features like `Scene` management and input handling. | [packages/dev/core/src/Engines/engine.ts:1-1]() |
| **WebGPUEngine** | Implementation of the engine interface for the WebGPU API, handling bind groups, compute shaders, and WGSL. | [packages/dev/core/src/Engines/webgpuEngine.ts:1-1]() |
| **NativeEngine** | An engine implementation that interfaces with **BabylonNative**, allowing the same JS code to run on mobile/desktop via C++ bindings. | [packages/dev/core/src/Engines/nativeEngine.ts:5-8]() |
| **NullEngine** | A headless engine implementation used primarily for server-side rendering or testing environments where no GPU is present. | [packages/dev/core/src/Engines/nullEngine.ts:1-1]() |

### Engine Abstraction Data Flow

The following diagram illustrates how high-level calls in `Engine` translate down to platform-specific implementations.

**Engine Architecture Relationship**
```mermaid
graph TD
    subgraph "Abstraction_Layer"
        "AbstractEngine" --> "ThinEngine"
    end
    
    subgraph "High_Level"
        "ThinEngine" --> "Engine"
    end
    
    subgraph "Implementations"
        "Engine" --> "WebGPUEngine"
        "Engine" --> "NativeEngine"
        "ThinEngine" --> "NullEngine"
    end
```
Sources: [packages/dev/core/src/Engines/thinEngine.ts:1-1](), [packages/dev/core/src/Engines/webgpuEngine.ts:1-1](), [packages/dev/core/src/Engines/nativeEngine.ts:5-8](), [packages/dev/core/src/Engines/nullEngine.ts:1-1]()

---

## Rendering & Material Concepts

### Shader & Effect System
*   **Effect**: A wrapper around a compiled GPU program (vertex and fragment shaders). It manages the compilation lifecycle and attribute/uniform binding. [packages/dev/core/src/Materials/effect.ts:1-1]()
*   **UniformBuffer (UBO)**: An abstraction for managing blocks of uniform data sent to the GPU, significantly improving performance in WebGL2 and WebGPU. [packages/public/umd/babylonjs/package.json:41]()
*   **PrePassRenderer**: A system that enables writing to multiple render targets (MRT) in a single pass (e.g., for depth, normals, and velocity used in post-processing). [packages/dev/core/src/Rendering/prePassRenderer.ts:1]()
*   **GPUPicker**: A class used to perform picking operations using the GPU, capable of picking meshes, instances, and thin instances. [packages/dev/core/src/Collisions/gpuPicker.ts:130-130]()
*   **GaussianSplatting**: A technique for rendering radiance fields. Implementation includes `GaussianSplattingMesh` and `GaussianSplattingMaterial`. [packages/dev/core/src/Meshes/GaussianSplatting/gaussianSplattingMeshBase.pure.ts:1-1]()

### Node Material (NME)
*   **NodeMaterial**: A graph-based material system where visual blocks represent shader logic. [packages/dev/core/src/Materials/Node/nodeMaterial.ts:1-9]()
*   **NodeMaterialBlock**: The base class for every node in the NME graph (e.g., `TextureBlock`, `PBRMetallicRoughnessBlock`). [packages/dev/core/src/Materials/Node/Blocks/PBR/pbrMetallicRoughnessBlock.ts:1-1]()
*   **BuildState**: A transient object used during the compilation of a Node Material to store generated GLSL/WGSL code and attribute requirements. [packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:1-1]()

**Node Material Build Flow**
```mermaid
graph LR
    NM["NodeMaterial"] -- "build()" --> NMBS["NodeMaterialBuildState"]
    NMBS -- "Iterate_Blocks" --> NMB["NodeMaterialBlock"]
    NMB -- "write_code_to" --> NMBS_CS["compilationString"]
    NMBS_CS -- "Compile" --> E["Effect"]
```
Sources: [packages/dev/core/src/Materials/Node/nodeMaterial.ts:1-9](), [packages/dev/core/src/Materials/Node/nodeMaterialBuildState.ts:1-1]()

---

## Physics Engine (V2)

Babylon.js V2 physics architecture relies on a plugin-based system, primarily integrating with the **Havok** physics engine.

*   **IPhysicsEnginePluginV2**: The interface defining the capabilities a physics plugin must implement. [packages/dev/core/src/Physics/v2/IPhysicsEnginePlugin.ts:1-1]()
*   **PhysicsBody**: Represents a rigid body in the physics world, managing motion types (Static, Dynamic, Animated). [packages/dev/core/src/Physics/v2/physicsBody.ts:1-1]()
*   **PhysicsShape**: Defines the collision geometry (Box, Sphere, Capsule, Mesh, etc.) for a `PhysicsBody`. [packages/dev/core/src/Physics/v2/physicsShape.ts:1-1]()
*   **HavokPlugin**: The concrete implementation of the V2 plugin interface using the Havok WASM library. [packages/dev/core/src/Physics/v2/Plugins/havokPlugin.ts:1-1]()
*   **PhysicsAggregate**: A high-level helper that combines a TransformNode, a PhysicsBody, and a PhysicsShape into a single object. [packages/dev/core/src/Physics/v2/physicsAggregate.ts:1-1]()

---

## Mesh & Scene Graph

*   **AbstractMesh**: The base class for all renderable objects in a scene, handling culling, bounding info, and visibility. [packages/dev/core/src/Meshes/abstractMesh.ts:1-8]()
*   **Mesh**: A concrete implementation of `AbstractMesh` that contains geometry data (vertices, indices) via a `Geometry` object. [packages/dev/core/src/Meshes/mesh.ts:1-8]()
*   **InstancedMesh**: A mesh that shares geometry with a "source" mesh but has its own world matrix, used for efficient rendering of many identical objects. [packages/dev/core/src/Meshes/instancedMesh.ts:1-1]()
*   **InputManager**: Class used to manage all pointer, keyboard, and gesture inputs for the scene. [packages/dev/core/src/Inputs/scene.inputManager.ts:64-70]()

---

## Asset Loading & Math

### Scene Loading
*   **SceneLoader**: The entry point for loading 3D assets. It delegates to specific format loaders based on file extensions. [packages/dev/core/src/Loading/sceneLoader.ts:1-1]()
*   **SPLATFileLoader**: A specialized loader for Gaussian Splatting `.splat`, `.ply`, and `.spz` files. [packages/dev/loaders/src/SPLAT/splatFileLoader.ts:1-1]()
*   **GLTFFileLoader**: The loader for glTF assets, supporting versions 1.0 and 2.0 through extensions. [packages/dev/loaders/src/glTF/glTFFileLoader.ts:1-1]()

### Mathematics Foundation
*   **Vector3**: A 3D vector representing coordinates or directions. [packages/dev/core/src/Maths/math.vector.ts:5-8]()
*   **Matrix**: A 4x4 matrix used for spatial transformations (translation, rotation, scaling). [packages/dev/core/src/Maths/math.vector.ts:5-8]()
*   **Quaternion**: Used for representing rotations to avoid gimbal lock. [packages/dev/core/src/Maths/math.vector.ts:5-8]()

**Asset Loading Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Load_my_model"
    end

    subgraph "Code_Entity_Space"
        "Load_my_model" -- "calls" --> SL["SceneLoader.ImportMesh"]
        SL -- "identifies_extension" --> GFL["GLTFFileLoader"]
        GFL -- "instantiates" --> GL["glTFLoader"]
        GL -- "creates" --> M["Mesh"]
        GL -- "creates" --> MAT["Material"]
    end
```
Sources: [packages/dev/loaders/src/glTF/2.0/glTFLoader.ts:1-1](), [packages/dev/loaders/src/SPLAT/splatFileLoader.ts:1-1](), [packages/dev/core/src/Loading/sceneLoader.ts:1-1]()

---

## Build System Jargon

*   **Monorepo**: The structure of the Babylon.js repository where multiple packages (core, loaders, gui) reside in the `packages/` directory. [package.json:55-57]()
*   **Version Definition**: Configured in `.build/config.json`, defining how the engine version increments (e.g., "patch"). [.build/config.json:1-5]()
*   **Pure Modules**: Files suffixed with `.pure.ts` (e.g., `scene.pure.ts`) that contain logic without side effects, enabling better tree-shaking. [packages/dev/core/src/scene.ts:1-5]()
*   **Side Effects**: Files that register components globally or extend prototypes, often importing their `.pure` counterparts and calling registration functions. [packages/dev/core/src/scene.ts:7-8]()
*   **Build Tools**: Custom internal tools used for package compilation and distribution. [package.json:13-13]()

Sources: [.build/config.json:1-5](), [packages/dev/core/src/scene.ts:1-8]()