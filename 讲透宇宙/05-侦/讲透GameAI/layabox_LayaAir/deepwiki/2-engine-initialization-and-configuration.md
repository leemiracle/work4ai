<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 2 Engine Initialization and Configuration · fetched 2026-11-12 -->

# Engine Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- bin/rollUp.html
- favicon.ico
- package.json
- scripts/buildApiDoc.mjs
- scripts/buildApiDocTemplate.html
- src/layaAir/Config.ts
- src/layaAir/Config3D.ts
- src/layaAir/ILaya.ts
- src/layaAir/Laya.ts
- src/layaAir/Laya3D.ts
- src/layaAir/LayaEnv.ts
- src/layaAir/UIConfig.ts
- src/layaAir/laya/RenderDriver/WebGLDriver/RenderDevice/WebGLUniformBufferDescriptor.ts
- src/layaAir/laya/d3/graphics/IndexBuffer3D.ts
- src/layaAir/laya/d3/graphics/renderPath/Cluster.ts
- src/layaAir/laya/d3/shader/lighting/ShadowCommon.glsl
- src/layaAir/laya/d3/shader/lighting/ShadowSampler.glsl
- src/layaAir/laya/navigation/2D/Navgiation2DUtils.ts
- src/layaAir/laya/navigation/common/NavMeshGrid.ts
- src/layaAir/laya/renders/Render.ts
- src/layaAir/laya/resource/Mesh2D.ts
- src/layaAir/laya/ui2/UIPackage.ts
- src/layaAir/laya/utils/WasmAdapter.ts
- src/layaAir/platforms/alipay/index.ts

</details>



## Purpose and Scope
This page provides an overview of how to initialize the `Laya` and `Laya3D` engines, configure stage settings via global parameter classes (`Config` and `Config3D`), set up physics backends, and manage runtime states with `LayaEnv`. 

This is a parent page. For details on platform adapters, mini-game runtimes, and platform detection, see [Platform Abstraction and Runtime Environment](#2.1). For details on spatial transformations, math utilities, and the tween animation system, see [Tween and Animation Utilities](#2.2).

Sources: [src/layaAir/Laya.ts:88-107](), [src/layaAir/LayaEnv.ts:4-51]()

---

## Engine Initialization Overview
The engine entry point is managed by the `Laya` class, which provides asynchronous initialization routines (`Laya.init()`). This setup process establishes global systems such as the system and game timers (`Timer`), the asset loading manager (`Loader`), creates the primary HTML canvas via the Platform Abstraction Layer (`PAL`), and initializes the WebGL/WebGPU render device factory. If 3D support is present, `Laya3D.__init__()` is automatically invoked to register 3D shaders, primitives, and default materials.

### Initialization Flow and Code Entities
The following diagram connects the conceptual initialization stages to their respective code entities in the engine.

```mermaid
graph TD
    Init["Laya.init(stageConfig)"] --> PALInit["PAL.__init__()"]
    PALInit --> CanvasInit["Browser.mainCanvas = new HTMLCanvas()"]
    Init --> DeviceInit["LayaGL.renderDeviceFactory.createEngine()"]
    Init --> Laya3DInit["Laya3D.__init__()"]
    Laya3DInit --> ShaderInit3D["ShaderInit3D.__init__()"]
    Laya3DInit --> Scene3DInit["Scene3D.__init__()"]
```
Sources: [src/layaAir/Laya.ts:128-158](), [src/layaAir/Laya3D.ts:93-130]()

---

## Global Configuration and Runtime States
Global configurations are divided between 2D/core parameters in `Config` and 3D-specific parameters in `Config3D`. Developers should modify these properties prior to calling `Laya.init()`. Additionally, `LayaEnv` supplies read-only flags to identify the active execution context (e.g., editor mode via `isPlaying`, native runtime via `isConch`, or modern WebGPU APIs via `isModernAPIs`).

The main loop is driven by the `Render` class, which handles frame timing, visibility changes, throttling modes, and pausing/resuming behavior through `Render.loop()` and `Render.startLoop()`.

### Configuration and Runtime State Flow
```mermaid
graph LR
    Config["Config & Config3D"] --> Init["Laya.init()"]
    LayaEnv["LayaEnv"] --> RuntimeCheck["Environment State Determination"]
    Render["Render.loop()"] --> StageRender["ILaya.stage.render()"]
```
Sources: [src/layaAir/Config.ts:6-12](), [src/layaAir/Config3D.ts:8-13](), [src/layaAir/LayaEnv.ts:4-38](), [src/layaAir/laya/renders/Render.ts:141-184]()

---

## Physics Systems Setup
Physics integration is split between 2D and 3D implementations. For 2D physics, the engine relies on an external Box2D factory assigned to `Laya.physics2D`. For 3D physics, `Laya3D.PhysicsCreateUtil` enables the physics simulation environment and configures memory parameters using `Config3D.defaultPhysicsMemory`.

Sources: [src/layaAir/Laya.ts:81-81](), [src/layaAir/Laya3D.ts:53-70](), [src/layaAir/Config3D.ts:43-43]()

---

## Platform Abstraction and Runtime Environment (#2.1)
The Platform Abstraction Layer (`PAL`) and `Browser` utilities abstract browser differences, mini-game platforms (such as WeChat, ByteDance, and Alipay), and native runtimes. 

For complete details on platform adapters, mini-game runtime bindings, and platform detection logic, see [Platform Abstraction and Runtime Environment](#2.1).

Sources: [src/layaAir/Laya.ts:27-142](), [src/layaAir/LayaEnv.ts:27-38]()

---

## Tween and Animation Utilities (#2.2)
Math structures (such as `Vector2/3/4`, `Matrix3x3/4x4`, `Quaternion`, and `Color`), 3D spatial transformations via `Transform3D`, and animation/tweening utilities are provided to support engine configuration and runtime behavior.

For complete details on math structures, the `Transform3D` component, and the `Tween`/`Tweener`/`TimeLine` system, see [Tween and Animation Utilities](#2.2).

Sources: [src/layaAir/Laya3D.ts:1-43]()

---

