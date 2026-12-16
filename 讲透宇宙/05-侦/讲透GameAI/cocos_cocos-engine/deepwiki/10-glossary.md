<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- EngineErrorMap.md
- cc.config.json
- cc.config.schema.json
- cocos/2d/assembler/graphics/webgl/graphics-assembler.ts
- cocos/2d/assembler/graphics/webgl/impl.ts
- cocos/2d/components/graphics.ts
- cocos/2d/components/label.ts
- cocos/2d/components/mask.ts
- cocos/2d/components/sprite.ts
- cocos/2d/components/ui-mesh-renderer.ts
- cocos/2d/framework/ui-renderer-manager.ts
- cocos/2d/framework/ui-renderer.ts
- cocos/2d/framework/ui-transform.ts
- cocos/2d/renderer/batcher-2d.ts
- cocos/2d/renderer/buffer-accessor.ts
- cocos/2d/renderer/deprecated.ts
- cocos/2d/renderer/draw-batch.ts
- cocos/2d/renderer/mesh-buffer.ts
- cocos/2d/renderer/stencil-manager.ts
- cocos/2d/renderer/vertex-format.ts
- cocos/core/data/class-decorator.ts
- cocos/core/data/class-stash.ts
- cocos/core/data/class.ts
- cocos/core/data/decorators/component.ts
- cocos/core/data/decorators/editable.ts
- cocos/core/data/decorators/override.ts
- cocos/core/data/decorators/property.ts
- cocos/core/data/decorators/serializable.ts
- cocos/core/data/decorators/utils.ts
- cocos/core/data/object.ts
- cocos/core/data/utils/attribute-defines.ts
- cocos/core/global-exports.ts
- cocos/core/platform/deprecated.ts
- cocos/core/platform/macro.ts
- cocos/core/utils/js-typed.ts
- cocos/core/utils/js.ts
- cocos/dragon-bones/ArmatureDisplay.ts
- cocos/dragon-bones/assembler/simple.ts
- cocos/gfx/webgl/webgl-buffer.ts
- cocos/gfx/webgl/webgl-command-buffer.ts
- cocos/gfx/webgl/webgl-commands.ts
- cocos/gfx/webgl/webgl-device.ts
- cocos/gfx/webgl/webgl-gpu-objects.ts
- cocos/gfx/webgl/webgl-state-cache.ts
- cocos/gfx/webgl/webgl-texture.ts
- cocos/gfx/webgl2/webgl2-buffer.ts
- cocos/gfx/webgl2/webgl2-command-buffer.ts
- cocos/gfx/webgl2/webgl2-commands.ts
- cocos/gfx/webgl2/webgl2-device.ts
- cocos/gfx/webgl2/webgl2-gpu-objects.ts
- cocos/gfx/webgl2/webgl2-state-cache.ts
- cocos/gfx/webgl2/webgl2-texture.ts
- cocos/rendering/custom/compiler.ts
- cocos/rendering/custom/define.ts
- cocos/rendering/custom/executor.ts
- cocos/rendering/custom/graph.ts
- cocos/rendering/custom/layout-graph-editor.ts
- cocos/rendering/custom/layout-graph-utils.ts
- cocos/rendering/custom/layout-graph.ts
- cocos/rendering/custom/pipeline.ts
- cocos/rendering/custom/render-graph.ts
- cocos/rendering/custom/scene-culling.ts
- cocos/rendering/custom/types.ts
- cocos/rendering/custom/web-pipeline-types.ts
- cocos/rendering/custom/web-pipeline.ts
- cocos/rendering/custom/web-program-library.ts
- cocos/scene-graph/node-event.ts
- cocos/scene-graph/node.jsb.ts
- cocos/scene-graph/node.ts
- cocos/spine/assembler/index.ts
- cocos/spine/assembler/simple.ts
- cocos/spine/attach-util.ts
- cocos/spine/index.jsb.ts
- cocos/spine/index.ts
- cocos/spine/skeleton-cache.ts
- cocos/spine/skeleton-data.ts
- cocos/spine/skeleton.ts
- cocos/spine/track-entry-listeners.ts
- cocos/spine/vertex-effect-delegate.ts
- cocos/tiledmap/assembler/simple.ts
- cocos/tiledmap/tiled-layer.ts
- cocos/tween/tween-progress.ts
- cocos/xr/event/xr-event-handle.ts
- cocos/xr/index.ts
- editor/engine-features/generate-schema.js
- editor/engine-features/render-config.json
- editor/engine-features/schema.json
- editor/engine-features/types.ts
- editor/i18n/en/localization.js
- editor/i18n/zh/localization.js
- native/CMakeLists.txt
- native/cocos/2d/renderer/UIMeshBuffer.cpp
- native/cocos/2d/renderer/UIMeshBuffer.h
- native/cocos/2d/renderer/UIModelProxy.cpp
- native/cocos/2d/renderer/UIModelProxy.h
- native/cocos/bindings/jswrapper/v8/Class.cpp
- native/cocos/bindings/jswrapper/v8/Class.h
- native/cocos/bindings/jswrapper/v8/Object.cpp
- native/cocos/bindings/jswrapper/v8/Object.h
- native/cocos/bindings/jswrapper/v8/ObjectWrap.cpp
- native/cocos/bindings/jswrapper/v8/ObjectWrap.h
- native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp
- native/cocos/bindings/jswrapper/v8/ScriptEngine.h
- native/cocos/bindings/jswrapper/v8/Utils.cpp
- native/cocos/bindings/jswrapper/v8/Utils.h
- native/cocos/bindings/manual/jsb_cocos_manual.cpp
- native/cocos/bindings/manual/jsb_gfx_manual.cpp
- native/cocos/bindings/manual/jsb_global.cpp
- native/cocos/bindings/manual/jsb_scene_manual.cpp
- native/cocos/cocos-version.h
- native/cocos/core/TypedArray.cpp
- native/cocos/core/TypedArray.h
- native/cocos/core/builtin/DebugInfos.cpp
- native/cocos/core/data/Object.h
- native/cocos/core/scene-graph/Node.cpp
- native/cocos/core/scene-graph/Node.h
- native/cocos/platform/Image.cpp
- native/cocos/platform/Image.h
- native/cocos/renderer/pipeline/custom/NativeExecutor.cpp
- native/cocos/renderer/pipeline/custom/NativeExecutorDescriptor2.cpp
- native/cocos/renderer/pipeline/custom/NativeExecutorRenderGraph.h
- native/cocos/renderer/pipeline/custom/NativePipeline.cpp
- native/cocos/renderer/pipeline/custom/NativePipelineFwd.h
- native/cocos/renderer/pipeline/custom/NativePipelineTypes.cpp
- native/cocos/renderer/pipeline/custom/NativePipelineTypes.h
- native/cocos/renderer/pipeline/custom/NativeRenderGraph.cpp
- native/cocos/renderer/pipeline/custom/NativeSceneCulling.cpp
- native/cocos/renderer/pipeline/custom/RenderCommonFwd.h
- native/cocos/renderer/pipeline/custom/RenderCommonNames.h
- native/cocos/renderer/pipeline/custom/RenderCommonTypes.h
- native/cocos/renderer/pipeline/custom/RenderGraphTypes.cpp
- native/cocos/renderer/pipeline/custom/RenderGraphTypes.h
- native/cocos/renderer/pipeline/custom/RenderInterfaceFwd.h
- native/cocos/renderer/pipeline/custom/RenderInterfaceTypes.h
- native/tests/unit-test/src/node_test.cpp
- package-lock.json
- package.json
- platforms/native/engine/jsb-dragonbones.js
- platforms/native/engine/jsb-spine-skeleton.js
- templates/common/CMakeLists.txt
- tests/core/ccclass.test.ts
- tests/core/decorator.test.ts
- tests/core/node.test.ts
- tests/tween/__snapshots__/tween.test.ts.snap
- tests/ui/mesh-buffer.test.ts

</details>



This glossary defines technical terms, architectural patterns, and domain-specific jargon used within the Cocos Creator engine codebase.

## Core Concepts

### Node
The fundamental building block of the scene graph. It represents an entity in 3D or 2D space, maintaining a hierarchical parent-child relationship and a set of spatial transformations (position, rotation, scale).
*   **Implementation**: `Node` inherits from `CCObject` and manages a list of `Component` instances.
*   **Code Pointers**: 
    *   TypeScript: [cocos/scene-graph/node.ts:112-112]()
    *   Native C++: [native/cocos/core/scene-graph/Node.h:58-58]()
    *   JSB Bridge: [cocos/scene-graph/node.jsb.ts:29-29]()

### Component
A functional unit attached to a `Node`. Components provide specific behaviors such as rendering (`MeshRenderer`), physics (`RigidBody`), or custom logic.
*   **Code Pointers**: [cocos/scene-graph/node.ts:36-36](), [cocos/scene-graph/node.ts:118-120]()

### TransformBit
An enumeration used to track which spatial properties of a `Node` have changed (Position, Rotation, Scale) to optimize matrix updates.
*   **Code Pointers**: [cocos/scene-graph/node.ts:33-33]()

---

## Rendering & Graphics (GFX)

### GFX Device
The hardware abstraction layer that provides a unified API for different graphics backends (WebGL, WebGL2, Vulkan, Metal, GLES).
*   **Code Pointers**: [cocos/gfx/base/device.ts:28-28](), [cocos/gfx/webgl/webgl-device.ts:54-54]()

### Render Graph
A directed acyclic graph (DAG) representing the rendering pipeline. It defines resources (textures, buffers) and passes (raster, compute) to allow the engine to optimize execution and memory aliasing.
*   **Code Pointers**: [cocos/rendering/custom/render-graph.ts:108-109](), [cocos/rendering/custom/executor.ts:108-109]()

### Layout Graph
Manages the descriptor set layouts and pipeline layouts across different render phases. It bridges the high-level effect definitions to the low-level GFX pipeline states.
*   **Code Pointers**: [cocos/rendering/custom/layout-graph.ts:86-86]()

### Custom Pipeline (Web/Native)
A flexible rendering framework allowing developers to define their own rendering flows using `WebPipeline` or `NativePipeline`.
*   **Code Pointers**: 
    *   Web: [cocos/rendering/custom/web-pipeline.ts:32-32]()
    *   Native: [native/cocos/renderer/pipeline/custom/NativePipeline.cpp:25-25]()

### Data Flow: Custom Pipeline Execution
This diagram illustrates how the `Executor` processes the `RenderGraph` to submit commands to the `GFX Device`.

```mermaid
graph TD
    subgraph "Logic Space"
        A["WebPipeline / NativePipeline"] -- "Builds" --> B["RenderGraph"]
        B -- "Contains" --> C["RasterPass / ComputePass"]
    end

    subgraph "Code Entity Space"
        D["Executor::execute()"] -- "Traverses" --> B
        D -- "Uses" --> E["Compiler::compile()"]
        E -- "Generates" --> F["PipelineStates (GFX)"]
        D -- "Calls" --> G["recordCommand()"]
        G -- "Submits to" --> H["GFXCommandBuffer"]
    end

    H -- "Backend Execution" --> I["WebGL/Vulkan/Metal Device"]
```
**Sources**: [cocos/rendering/custom/executor.ts:37-37](), [cocos/rendering/custom/web-pipeline.ts:37-37](), [cocos/rendering/custom/compiler.ts:43-43]()

---

## Animation & Middleware

### Marionette
The next-generation animation system (Animation Graph) that uses a state machine to control complex animation blending and transitions.
*   **Code Pointers**: [cocos/animation/marionette/animation-controller.ts:97-97]() (referenced in [editor/i18n/en/localization.js:97-97]())

### JSB (JavaScript Bindings)
The mechanism that allows TypeScript/JavaScript code to communicate with the native C++ engine. It uses V8 (or other engines) to wrap C++ objects into JS objects.
*   **Code Pointers**: 
    *   V8 Engine Wrapper: [native/cocos/bindings/jswrapper/v8/ScriptEngine.cpp:50-50]()
    *   Object Mapping: [native/cocos/bindings/jswrapper/v8/Object.cpp:45-45]()

### Spine / DragonBones
Integration of 2D skeletal animation runtimes.
*   **Spine AnimationCacheMode**: Defines how Spine animations are updated: `REALTIME`, `SHARED_CACHE`, or `PRIVATE_CACHE`.
*   **Code Pointers**: [cocos/spine/skeleton.ts:70-91]()

---

## Build & Configuration

### Engine Constants
Build-time flags used for code stripping and platform-specific logic (e.g., `JSB`, `EDITOR`, `SUPPORT_WMFE`).
*   **Code Pointers**: [cc.config.json:29-31](), [cocos/scene-graph/node.ts:26-26]()

### Feature Configuration
`cc.config.json` defines the engine's module structure, dependencies, and constant overrides for the build system.
*   **Code Pointers**: [cc.config.json:3-10]()

### System Mapping: Node Hierarchy to Native
This diagram shows the relationship between the TypeScript `Node` and its native C++ counterpart via the JSB layer.

```mermaid
classDiagram
    class Node_TS {
        +_id: string
        +_parent: Node
        +_children: Node[]
        +active: boolean
        +setPosition()
    }
    class Node_Native {
        +uint32_t _id
        +Node* _parent
        +vector<Node*> _children
        +void setPosition(float x, float y, float z)
    }
    class JSB_Bridge {
        +NativePtrToObjectMap
        +jsb_cc_Node_setPosition()
    }

    Node_TS --|> JSB_Bridge : "Calls via Proxy"
    JSB_Bridge --|> Node_Native : "Invokes C++ Method"
```
**Sources**: [cocos/scene-graph/node.ts:112-112](), [native/cocos/core/scene-graph/Node.h:58-58](), [cocos/scene-graph/node.jsb.ts:29-29]()

---

## Abbreviations

| Abbreviation | Full Term | Description |
| :--- | :--- | :--- |
| **GFX** | Graphics Abstraction Layer | The unified API for cross-platform rendering [cocos/gfx/base/define.ts:39-39]() |
| **JSB** | JavaScript Bindings | Bridge between JS and C++ [native/cocos/bindings/manual/jsb_global.cpp:1-1]() |
| **PAL** | Platform Abstraction Layer | Handles OS-specific logic like Audio, Input, and Screen [pal/system-info/index.ts:26-26]() |
| **UBO** | Uniform Buffer Object | GPU memory buffer for shader constants [cocos/rendering/define.ts:83-83]() |
| **IA** | Input Assembler | GFX object defining vertex/index buffer layouts [cocos/gfx/base/define.ts:55-56]() |
| **PSO** | Pipeline State Object | Combined state of the graphics pipeline (Shaders, Blending, Depth) [cocos/gfx/base/define.ts:60-60]() |

---

## Error Handling

### EngineErrorMap
A catalog of error codes used by the engine to provide localized and searchable debug information.
*   **Code Pointers**: [EngineErrorMap.md:3-3](), [native/cocos/core/builtin/DebugInfos.cpp:1-1]()

**Sources**:
*   [cocos/scene-graph/node.ts:26-190]()
*   [cocos/rendering/custom/executor.ts:88-147]()
*   [cocos/rendering/custom/web-pipeline.ts:67-93]()
*   [cc.config.json:1-182]()
*   [cocos/spine/skeleton.ts:70-96]()
*   [native/cocos/CMakeLists.txt:13-82]()