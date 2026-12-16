<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 13 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .nvmrc
- CHANGELOG.md
- README.md
- package-lock.json
- package.json
- src/cameras/2d/typedefs/CameraPaddingWrapper.js
- src/const.js
- src/core/Game.js
- src/filters/Barrel.js
- src/filters/Blur.js
- src/filters/Bokeh.js
- src/filters/ColorMatrix.js
- src/filters/CombineColorMatrix.js
- src/filters/Displacement.js
- src/filters/Glow.js
- src/filters/GradientMap.js
- src/filters/Mask.js
- src/filters/Shadow.js
- src/filters/Vignette.js
- src/filters/Wipe.js
- src/filters/index.js
- src/gameobjects/bitmaptext/BatchChar.js
- src/gameobjects/bitmaptext/dynamic/DynamicBitmapTextCanvasRenderer.js
- src/gameobjects/bitmaptext/static/BitmapTextCanvasRenderer.js
- src/gameobjects/blitter/BlitterCanvasRenderer.js
- src/gameobjects/components/FilterList.js
- src/gameobjects/graphics/GraphicsCanvasRenderer.js
- src/gameobjects/group/Group.js
- src/gameobjects/image/ImageCanvasRenderer.js
- src/gameobjects/index.js
- src/gameobjects/sprite/SpriteCanvasRenderer.js
- src/gameobjects/spritegpulayer/EasingEncoding.js
- src/gameobjects/spritegpulayer/EasingNaming.js
- src/gameobjects/spritegpulayer/SpriteGPULayer.js
- src/gameobjects/spritegpulayer/SpriteGPULayerCreator.js
- src/gameobjects/spritegpulayer/SpriteGPULayerFactory.js
- src/gameobjects/spritegpulayer/SpriteGPULayerRender.js
- src/gameobjects/spritegpulayer/SpriteGPULayerWebGLRenderer.js
- src/gameobjects/spritegpulayer/typedefs/Member.js
- src/gameobjects/spritegpulayer/typedefs/MemberAnimation.js
- src/gameobjects/spritegpulayer/typedefs/SetAnimation.js
- src/gameobjects/spritegpulayer/typedefs/SpriteGPULayerConfig.js
- src/gameobjects/spritegpulayer/typedefs/index.js
- src/gameobjects/tilesprite/TileSpriteCanvasRenderer.js
- src/loader/filetypes/typedefs/PackFileSection.js
- src/physics/arcade/ArcadePhysics.js
- src/physics/arcade/Body.js
- src/physics/arcade/Collider.js
- src/physics/arcade/Factory.js
- src/physics/arcade/GetCollidesWith.js
- src/physics/arcade/PhysicsGroup.js
- src/physics/arcade/SetCollisionObject.js
- src/physics/arcade/StaticBody.js
- src/physics/arcade/StaticPhysicsGroup.js
- src/physics/arcade/World.js
- src/physics/arcade/components/Collision.js
- src/physics/arcade/const.js
- src/physics/arcade/typedefs/PhysicsGroupConfig.js
- src/physics/arcade/typedefs/PhysicsGroupDefaults.js
- src/renderer/canvas/CanvasRenderer.js
- src/renderer/webgl/WebGLRenderer.js
- src/renderer/webgl/renderNodes/BatchHandlerQuadSingle.js
- src/renderer/webgl/renderNodes/BatchHandlerStrip.js
- src/renderer/webgl/renderNodes/BatchHandlerTileSprite.js
- src/renderer/webgl/renderNodes/RenderNodeManager.js
- src/renderer/webgl/renderNodes/filters/FilterGradientMap.js
- src/renderer/webgl/renderNodes/filters/FilterVignette.js
- src/renderer/webgl/renderNodes/index.js
- src/renderer/webgl/renderNodes/submitter/SubmitterSpriteGPULayer.js
- src/renderer/webgl/renderNodes/submitter/typedefs/SubmitterSpriteGPULayerConfig.js
- src/renderer/webgl/shaders/FilterGradientMap-frag.js
- src/renderer/webgl/shaders/FilterVignette-frag.js
- src/renderer/webgl/shaders/FilterWipe-frag.js
- src/renderer/webgl/shaders/SpriteGPULayer-vert.js
- src/renderer/webgl/shaders/index.js
- src/renderer/webgl/shaders/src/FilterGradientMap.frag
- src/renderer/webgl/shaders/src/FilterVignette.frag
- src/renderer/webgl/shaders/src/FilterWipe.frag
- src/renderer/webgl/shaders/src/SpriteGPULayer.vert
- src/scene/Scene.js
- src/scene/SceneManager.js
- src/scene/ScenePlugin.js
- src/scene/Settings.js
- src/scene/Systems.js
- src/scene/const.js
- src/scene/typedefs/SceneTransitionConfig.js
- src/scene/typedefs/SceneTransitionStartCallback.js
- src/scene/typedefs/SettingsConfig.js
- src/scene/typedefs/SettingsObject.js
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



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Phaser 4 engine. It serves as a technical reference for onboarding engineers to understand the relationships between high-level concepts and their implementation in the source code.

## Core System Terms

### Game Instance
The central controller of the Phaser engine. It manages the boot process, global systems (textures, animations, input), and the main game loop [src/core/Game.js:38-45](). It acts as the owner for the renderer and the Scene Manager [src/core/Game.js:82-171]().

### Scene
A discrete state of the game (e.g., Main Menu, Level 1). Each Scene has its own systems, display list, and update list, managed by the `SceneManager` [src/core/Game.js:25-25](). Scenes contain a `Systems` object (`sys`) which manages the lifecycle and plugins for that specific state [src/scene/SceneManager.js:227-231]().

### Game Object
The base class for all entities that can be placed within a Scene [src/physics/arcade/Body.js:35-36](). Examples include `Sprite`, `Image`, and `Container`. Game Objects are typically created via factories like `GameObjectFactory` [src/tweens/tween/Tween.js:11-11]().

### Data Manager
A key-value storage system available globally (`registry`) or per Scene, allowing for data sharing and event emission [src/core/Game.js:185-193]().

**Sources:** [src/core/Game.js:38-193](), [src/scene/SceneManager.js:227-231]()

---

## Rendering Jargon

### Render Node
A fundamental unit in Phaser 4's new rendering architecture. Each node handles a specific rendering task, such as batching quads or managing camera transforms. The `RenderNodeManager` orchestrates these nodes [src/renderer/webgl/WebGLRenderer.js:147-154]().

### Wrapper
A Phaser-specific abstraction around raw WebGL objects (e.g., `WebGLBufferWrapper`, `WebGLTextureWrapper`). Wrappers store metadata and allow Phaser to gracefully handle WebGL context loss and restoration by recreating the WebGL state [src/renderer/webgl/WebGLRenderer.js:54-65]().

### SpriteGPULayer
A high-performance rendering layer introduced in Phaser 4. It handles massive numbers of sprites (up to a million) by storing member data in static GPU buffers, reducing vertex upload costs [README.md:106-110]().

### Unified Filter System
A system that combines v3's FX and Masks into a single pipeline. Filters can be applied to any Game Object or Camera, taking an input image and producing a processed output via shaders [README.md:98-102](). It replaces the restricted v3 mask system with a more flexible `FilterList` component [src/gameobjects/components/FilterList.js:1-10]().

### Drawing Context
An abstraction used by the WebGL renderer to manage the current drawing state, including viewport and scissor tests. These are often pooled via `DrawingContextPool` [src/renderer/webgl/WebGLRenderer.js:17-33]().

**Sources:** [src/renderer/webgl/WebGLRenderer.js:17-154](), [README.md:98-110]()

---

## Physics & Movement

### Arcade Physics
A lightweight, high-performance AABB (Axis-Aligned Bounding Box) physics system. It uses an RTree spatial index for fast broad-phase collision detection [src/physics/arcade/World.js:39-48]().

### Body
The physical representation of a Game Object in Arcade Physics.
*   **Dynamic Body**: A `Body` that can move, accelerate, and bounce [src/physics/arcade/Body.js:19-23]().
*   **Static Body**: A `StaticBody` that has a fixed position and does not move when collided with, optimized for environment geometry [src/physics/arcade/Body.js:25-25]().

### Tween
A system for interpolating the properties of one or more targets over time based on an easing function [src/tweens/tween/Tween.js:18-21](). Tweens are managed by the `TweenManager` and can manipulate any property that does not begin with an underscore [src/tweens/tween/Tween.js:23-33]().

**Sources:** [src/physics/arcade/World.js:39-48](), [src/physics/arcade/Body.js:19-25](), [src/tweens/tween/Tween.js:18-33]()

---

## Architecture Diagrams

### System Entity Mapping
The following diagram maps high-level game concepts to their primary code entities and files.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TheGameInstance"]
        B["VisualEntity"]
        C["PhysicsSimulation"]
        D["SceneLifecycle"]
    end

    subgraph "CodeEntitySpace"
        A1["Phaser.Game"]
        B1["Phaser.GameObjects.GameObject"]
        C1["Phaser.Physics.Arcade.World"]
        D1["Phaser.Scenes.Systems"]
        
        A2["src/core/Game.js"]
        B2["src/gameobjects/GameObject.js"]
        C2["src/physics/arcade/World.js"]
        D2["src/scene/Systems.js"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --- B2
    C --- C1
    C1 --- C2
    D --- D1
    D1 --- D2
```
**Sources:** [src/core/Game.js:57-61](), [src/physics/arcade/World.js:59-65](), [src/scene/Systems.js:1-15]()

### WebGL Pipeline Architecture
Phaser 4 uses a node-based renderer. The diagram below illustrates the flow from the `WebGLRenderer` through its managers and nodes.

**WebGL Internal Flow**
```mermaid
graph LR
    subgraph "RendererCore"
        WGLR["WebGLRenderer"]
        RNM["RenderNodeManager"]
        SPF["ShaderProgramFactory"]
    end

    subgraph "StateWrappers"
        GW["WebGLGlobalWrapper"]
        TW["WebGLTextureWrapper"]
        BW["WebGLBufferWrapper"]
        VAO["WebGLVAOWrapper"]
    end

    subgraph "RenderNodes"
        CRN["cameraRenderNode"]
    end

    WGLR --> RNM
    WGLR --> GW
    WGLR --> SPF
    RNM --> CRN
    GW --> VAO
    WGLR --> TW
    WGLR --> BW
```
**Sources:** [src/renderer/webgl/WebGLRenderer.js:81-174](), [src/renderer/webgl/WebGLRenderer.js:22-29]()

---

## Abbreviations & Common Terms

| Term | Full Name | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **AABB** | Axis-Aligned Bounding Box | A non-rotated rectangle used for fast collision detection in Arcade Physics. | [src/physics/arcade/World.js:46-48]() |
| **VAO** | Vertex Array Object | A WebGL object that stores vertex attribute state, managed via `WebGLVAOWrapper`. | [src/renderer/webgl/WebGLRenderer.js:29-29]() |
| **JIT** | Just-In-Time | Phaser 4's rendering philosophy where nothing hits the GPU until it absolutely has to. | [README.md:96-97]() |
| **UMD** | Universal Module Definition | A build format used for browser `<script>` tag compatibility. | [package.json:13-13]() |
| **ESM** | ES Modules | Modern JavaScript module format used for `import/export`. | [package.json:14-14]() |
| **FBO** | Frame Buffer Object | An off-screen buffer used for rendering, managed via `WebGLFramebufferWrapper`. | [src/renderer/webgl/WebGLRenderer.js:28-28]() |

**Sources:** [src/renderer/webgl/WebGLRenderer.js:28-29](), [README.md:96-97](), [package.json:13-14]()