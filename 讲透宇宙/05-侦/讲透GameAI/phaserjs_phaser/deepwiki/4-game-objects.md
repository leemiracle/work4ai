<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 4 Game Objects · fetched 2026-11-12 -->

# Game Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cameras/2d/CameraManager.js
- src/filters/CombineColorMatrix.js
- src/filters/GradientMap.js
- src/filters/Mask.js
- src/filters/Vignette.js
- src/filters/Wipe.js
- src/filters/index.js
- src/gameobjects/DisplayList.js
- src/gameobjects/GameObject.js
- src/gameobjects/GameObjectCreator.js
- src/gameobjects/GameObjectFactory.js
- src/gameobjects/UpdateList.js
- src/gameobjects/blitter/Blitter.js
- src/gameobjects/blitter/Bob.js
- src/gameobjects/components/Alpha.js
- src/gameobjects/components/BlendMode.js
- src/gameobjects/components/ComputedSize.js
- src/gameobjects/components/Depth.js
- src/gameobjects/components/FilterList.js
- src/gameobjects/components/Flip.js
- src/gameobjects/components/GetBounds.js
- src/gameobjects/components/Origin.js
- src/gameobjects/components/ScrollFactor.js
- src/gameobjects/components/Size.js
- src/gameobjects/components/Texture.js
- src/gameobjects/components/Transform.js
- src/gameobjects/components/Visible.js
- src/gameobjects/components/index.js
- src/gameobjects/graphics/Commands.js
- src/gameobjects/graphics/Graphics.js
- src/gameobjects/graphics/GraphicsWebGLRenderer.js
- src/gameobjects/image/Image.js
- src/gameobjects/index.js
- src/gameobjects/sprite/Sprite.js
- src/gameobjects/text/Text.js
- src/gameobjects/tilesprite/TileSprite.js
- src/gameobjects/zone/Zone.js
- src/gameobjects/zone/ZoneCreator.js
- src/gameobjects/zone/ZoneFactory.js
- src/input/typedefs/InputConfiguration.js
- src/renderer/webgl/renderNodes/RenderNodeManager.js
- src/renderer/webgl/renderNodes/filters/FilterGradientMap.js
- src/renderer/webgl/renderNodes/filters/FilterVignette.js
- src/renderer/webgl/renderNodes/index.js
- src/renderer/webgl/shaders/FilterGradientMap-frag.js
- src/renderer/webgl/shaders/FilterVignette-frag.js
- src/renderer/webgl/shaders/FilterWipe-frag.js
- src/renderer/webgl/shaders/index.js
- src/renderer/webgl/shaders/src/FilterGradientMap.frag
- src/renderer/webgl/shaders/src/FilterVignette.frag
- src/renderer/webgl/shaders/src/FilterWipe.frag
- src/time/Clock.js
- src/time/TimerEvent.js
- src/time/typedefs/TimerEventConfig.js
- src/time/typedefs/index.js

</details>



Game Objects are the visual building blocks of any Phaser game. They represent everything displayed on the screen, from simple images to complex interactive elements. All visual entities in Phaser inherit from the base `GameObject` class, providing a consistent interface and shared functionality.

## Overview

The Game Object system is built on a foundation of lifecycle management, data storage, and rendering integration. Every Game Object belongs to exactly one Scene [src/gameobjects/GameObject.js:71]() and is typically managed by two primary lists: the **Display List**, which controls rendering order [src/gameobjects/DisplayList.js:15-20](), and the **Update List**, which handles logic that must run every frame (such as animations) [src/gameobjects/UpdateList.js:18]().

### Code Entity Space: Scene Integration
The following diagram shows how the `GameObject` class interacts with Scene-level management systems.

```mermaid
graph TD
    subgraph "Scene_Systems"
        DL["DisplayList (src/gameobjects/DisplayList.js)"]
        UL["UpdateList (src/gameobjects/UpdateList.js)"]
        GOF["GameObjectFactory (src/gameobjects/GameObjectFactory.js)"]
        GOC["GameObjectCreator (src/gameobjects/GameObjectCreator.js)"]
    end

    subgraph "Base_Entity"
        GO["GameObject (src/gameobjects/GameObject.js)"]
        EE["EventEmitter (eventemitter3)"]
    end

    GOF -- "existing()" --> DL
    GOF -- "existing()" --> UL
    GO -- "Extends" --> EE
    GO -- "parentContainer" --> Container["Container (src/gameobjects/container/Container.js)"]
    GO -- "data" --> DM["DataManager (src/data/DataManager.js)"]
    DL -- "sorts_by" --> Depth["_depth (src/gameobjects/components/Depth.js)"]
```
Sources: [src/gameobjects/GameObject.js:44-57](), [src/gameobjects/GameObjectFactory.js:132-147](), [src/gameobjects/GameObject.js:116-120](), [src/gameobjects/index.js:15-18]()

## Component Mixins

Phaser utilizes a mixin-based architecture rather than deep inheritance. The `GameObject` base class itself is lightweight, and specific features (like position, alpha, or texture handling) are injected via **Components**.

### Common Components
*   **Transform**: Provides `x`, `y`, `z`, `w`, `scale`, and `rotation` [src/gameobjects/components/Transform.js:24-111]().
*   **Alpha**: Handles transparency via `alpha` and `alphaTopLeft/Right/Bottom` [src/gameobjects/components/Alpha.js:13-17]().
*   **Visible**: A simple toggle for the `visible` property [src/gameobjects/components/Visible.js:13-15]().
*   **Texture**: Manages the `texture` and `frame` references [src/gameobjects/components/Texture.js:15-18]().
*   **Depth**: Controls the `_depth` (Z-index) for sorting in the `DisplayList` [src/gameobjects/components/Depth.js:14-17]().
*   **Filters**: New in v4, manages a `FilterList` for WebGL effects like Blur, Glow, and Wipe [src/gameobjects/components/FilterList.js:31-56]().

### Rendering Flags
Game Objects use a `renderFlags` bitmask to determine if they should be processed by the renderer [src/gameobjects/GameObject.js:178](). For example, setting `scaleX` to 0 will automatically flip the transform bit (`_FLAG = 4`) in the mask to prevent unnecessary draw calls [src/gameobjects/components/Transform.js:15-171]().

Sources: [src/gameobjects/GameObject.js:48-51](), [src/gameobjects/components/index.js](), [src/gameobjects/components/Transform.js:168-171](), [src/gameobjects/components/FilterList.js:92-95]()

## Factory and Creator Patterns

Phaser provides two primary ways to instantiate Game Objects within a Scene, both accessible via Scene plugins.

### GameObjectFactory (`this.add`)
The Factory pattern is the standard way to create and add objects. It uses positional arguments and immediately adds the object to the Scene's Display and Update lists [src/gameobjects/GameObjectFactory.js:13-15](). Custom Game Objects can register their own factory methods using `GameObjectFactory.register` [src/gameobjects/GameObjectFactory.js:197]().

### GameObjectCreator (`this.make`)
The Creator pattern uses configuration objects instead of positional arguments [src/gameobjects/GameObjectCreator.js:13-15](). It is useful for data-driven object creation (e.g., loading a level from JSON). By default, it also adds objects to the Scene unless the `add` property in the config is `false` [src/gameobjects/GameObjectCreator.js:17-18]().

```mermaid
graph LR
    subgraph "Factory_Pattern"
        GOF["GameObjectFactory (src/gameobjects/GameObjectFactory.js)"]
        Reg["register()"]
        Ex["existing()"]
    end

    subgraph "Creator_Pattern"
        GOC["GameObjectCreator (src/gameobjects/GameObjectCreator.js)"]
    end

    GOF -- "adds_to" --> DL["DisplayList"]
    GOF -- "adds_to" --> UL["UpdateList"]
    GOC -- "returns" --> Inst["GameObject_Instance"]
```
Sources: [src/gameobjects/GameObjectFactory.js:132-147](), [src/gameobjects/GameObjectCreator.js:155-165]()

## Core Game Object Types

The following categories of Game Objects provide the visual variety in Phaser. Detailed technical information for each can be found in their respective child pages.

### Basic Visuals
*   **Sprite**: The workhorse for static and animated images. It includes an `AnimationState` component (`anims`) to handle frame-based playback [src/gameobjects/sprite/Sprite.js:94-104]().
*   **Image**: A lightweight version of a Sprite that lacks the animation component, intended for static assets [src/gameobjects/sprite/Sprite.js:22-25]().
*   **TileSprite**: A sprite with a repeating texture that can be scrolled and scaled independently. V4 removes previous power-of-two and rotation restrictions [src/gameobjects/tilesprite/TileSprite.js:23-39]().
*   **Blitter**: A high-speed rendering object that manages `Bob` objects—lightweight entities that only have texture, position, and alpha [src/gameobjects/blitter/Blitter.js:25-30]().

For details, see [Basic Game Objects](#4.1).

### Containers and Groups
*   **Container**: Groups multiple Game Objects together so they can be transformed as a single unit [src/gameobjects/GameObject.js:114-120]().
*   **Layer**: A non-transforming version of a Container used primarily for rendering organization and Z-index management [src/gameobjects/index.js:36]().

For details, see [Container](#4.2).

### Special Effects and UI
*   **Particle Systems**: Manages thousands of small particles using `ParticleEmitter` [src/gameobjects/index.js:37]().
*   **Nine Slice**: A UI-focused object that allows textures to be scaled without distorting corners or edges [src/gameobjects/index.js:142]().
*   **Render Texture**: A dynamic texture that you can draw other Game Objects into in real-time [src/gameobjects/rendertexture/RenderTexture.js:39]().

For details, see [Particle Systems](#4.3), [Nine Slice](#4.4), and [Render Texture](#4.5).

### Text and Shapes
*   **Text**: Renders text using standard system or web fonts via an internal hidden Canvas [src/gameobjects/text/Text.js:24-26]().
*   **BitmapText**: Renders text using a fixed texture atlas (Bitmap Font) [src/gameobjects/index.js:26]().
*   **Graphics**: A command-buffer based object used to draw primitive shapes like lines, circles, and polygons [src/gameobjects/graphics/Graphics.js:20-24]().

For details, see [Text and BitmapText](#4.6) and [Shapes and Graphics](#4.7).

### V4 Innovations
Phaser 4 introduces high-performance rendering objects like the **SpriteGPULayer** for massive batching, **CaptureFrame** for mid-render texture snapshots, and **Noise** objects for procedural texture generation [src/gameobjects/index.js:132-144]().

For details, see [V4 New Game Objects](#4.8).

## Time and Lifecycle

Game Objects often interact with the Scene's **Clock** for timed events. The Clock manages `TimerEvent` instances that respect Scene pausing and time scaling [src/time/Clock.js:15-19]().

When a Game Object is destroyed via `destroy()`, it removes itself from all Scene lists and clears its internal `DataManager` [src/gameobjects/GameObject.js:157-166]().

Sources: [src/time/Clock.js:37-70](), [src/gameobjects/GameObject.js:10-13]()

---

