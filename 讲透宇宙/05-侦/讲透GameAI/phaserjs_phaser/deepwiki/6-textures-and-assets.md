<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 6 Textures and Assets · fetched 2026-11-12 -->

# Textures and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/loader/File.js
- src/loader/FileTypesManager.js
- src/loader/LoaderPlugin.js
- src/loader/MultiFile.js
- src/loader/const.js
- src/loader/filetypes/AudioFile.js
- src/loader/filetypes/AudioSpriteFile.js
- src/loader/filetypes/MultiAtlasFile.js
- src/loader/filetypes/PackFile.js
- src/loader/filetypes/PluginFile.js
- src/loader/filetypes/ScriptFile.js
- src/loader/index.js
- src/textures/Frame.js
- src/textures/Texture.js
- src/textures/TextureManager.js
- src/textures/TextureSource.js
- src/textures/const.js
- src/textures/index.js
- src/textures/parsers/Canvas.js
- src/textures/parsers/Image.js
- src/textures/parsers/JSONArray.js
- src/textures/parsers/JSONHash.js
- src/textures/parsers/SpriteSheet.js
- src/textures/parsers/SpriteSheetFromAtlas.js
- src/textures/parsers/UnityYAML.js

</details>



## Overview

The Textures and Assets system in Phaser manages the lifecycle of all external files and visual data used in a game. This system spans from the initial loading of raw files via the `LoaderPlugin` to the management of GPU-ready textures in the `TextureManager`. It also encompasses specialized data structures like Tilemaps for grid-based level design.

This page serves as a high-level entry point for these subsystems. For deep technical details, refer to the specific child pages.

## Asset Loading Pipeline

The `LoaderPlugin` handles the acquisition of external content such as Images, Sounds, JSON data, and Scripts. Each Scene in Phaser has its own instance of the Loader, accessible via the `this.load` property [[src/loader/LoaderPlugin.js:21-52]](). While each Scene manages its own queue, the resulting assets are placed into global, game-level caches like the `CacheManager` or `TextureManager`, making them accessible across all Scenes [[src/loader/LoaderPlugin.js:35-39]]().

The loader uses a variety of specialized `File` types (e.g., `ImageFile`, `AudioFile`) and `MultiFile` types (e.g., `MultiAtlasFile`, `AudioSpriteFile`) to handle complex assets that require multiple network requests or specific post-processing steps [[src/loader/File.js:18-28]](), [[src/loader/MultiFile.js:12-19]]().

### Loading Flow Diagram

```mermaid
graph TD
    subgraph "Scene Lifecycle"
        A["Scene.preload()"] --> B["LoaderPlugin.image() / .atlas() / .audio()"]
        B["LoaderPlugin methods"] --> C["LoaderPlugin.start()"]
    end

    subgraph "Loader Internals"
        C --> D["FileTypesManager.install()"]
        D --> E["File / MultiFile Instances"]
        E --> F["XHRLoader / Tag Loader"]
        F --> G["File.onProcess()"]
    end

    subgraph "Global Storage"
        G --> H["TextureManager (Images/Atlases)"]
        G --> I["CacheManager (JSON/XML/Audio)"]
    end
```
Sources: [[src/loader/LoaderPlugin.js:21-44]](), [[src/loader/File.js:33-64]](), [[src/loader/File.js:87-111]](), [[src/loader/LoaderPlugin.js:112-113]]().

For details on supported file types and custom loaders, see **[Asset Loading](#6.3)**.

## Texture Management

The `TextureManager` is a global singleton created when Phaser boots, responsible for creating, storing, and manipulating textures [[src/textures/TextureManager.js:34-54]](). It parses raw data from the loader into `Texture` objects, which contain one or more `TextureSource` objects and a collection of `Frame` objects [[src/textures/Texture.js:14-38]]().

### Texture Entity Relationship

```mermaid
classDiagram
    direction LR
    class "TextureManager" {
        +list: Object
        +get(key) Texture
        +addAtlas(key, source, data)
    }
    class "Texture" {
        +key: string
        +source: TextureSource[]
        +frames: Object
        +add(name, sourceIndex, x, y, w, h)
    }
    class "TextureSource" {
        +image: HTMLElement
        +glTexture: WebGLTextureWrapper
        +width: number
        +height: number
    }
    class "Frame" {
        +name: string
        +cutX: number
        +cutY: number
        +u0: number
        +v0: number
    }

    "TextureManager" "1" --o "many" "Texture" : manages
    "Texture" "1" --* "many" "TextureSource" : contains
    "Texture" "1" --* "many" "Frame" : defines
    "Frame" ..> "TextureSource" : references index
```
Sources: [[src/textures/TextureManager.js:100-100]](), [[src/textures/Texture.js:68-95]](), [[src/textures/TextureSource.js:40-79]](), [[src/textures/Frame.js:32-64]]().

### Key Texture Concepts
*   **TextureSource**: Wraps the actual pixel data (Image, Canvas, or Video) and manages the `WebGLTextureWrapper` used by the renderer. In WebGL mode, it creates and owns the wrapper uploaded to the GPU [[src/textures/TextureSource.js:14-25]]().
*   **Frame**: A rectangular sub-region of a `TextureSource`. It defines position, dimensions, and UV coordinates. Game Objects like Sprites reference a specific `Frame` to determine what to render [[src/textures/Frame.js:12-18]]().
*   **Parsers**: Specialized functions like `JSONArray` and `SpriteSheet` that slice a `TextureSource` into multiple `Frame` objects based on external data or grid configurations [[src/textures/parsers/JSONArray.js:10-23]](), [[src/textures/parsers/SpriteSheet.js:10-14]]().
*   **DynamicTexture**: A specialized texture that can be drawn to at runtime, acting as a dynamic render target for stamps and other drawing operations [[src/textures/TextureManager.js:12-12]](), [[src/textures/TextureManager.js:138-140]]().

For details on texture parsers, compressed textures, and dynamic textures, see **[Texture Management](#6.1)**.

## Tilemap System

Tilemaps allow for the creation of large levels using small, reusable "tiles." The system parses data from formats like Tiled JSON or CSV into a `Tilemap` object. This object manages `LayerData` and `Tile` instances, which are then rendered via `TilemapLayer` objects.

### Tilemap Components Overview

| Component | Description |
|-----------|-------------|
| **Tilemap** | The master container for map data, layers, and tilesets. |
| **Tileset** | Maps a range of tile IDs to a specific texture and its frames. |
| **Tile** | Represents a single cell in the map grid, containing ID and collision data. |
| **TilemapLayer** | A Game Object that renders a specific layer of the map. |

For details on tile manipulation, collision, and hexagonal maps, see **[Tilemap System](#6.2)**.

## System Interaction

The following diagram illustrates how the `LoaderPlugin`, `TextureManager`, and Game Objects interact to display an image:

```mermaid
sequenceDiagram
    participant Scene
    participant LP as LoaderPlugin
    participant TM as TextureManager
    participant GO as Sprite/Image
    
    Scene->>LP: load.image("hero", "hero.png")
    LP->>LP: XHRLoader.fetch()
    LP->>TM: addImage("hero", data)
    TM->>TM: new Texture("hero")
    TM->>TM: new Frame("__BASE")
    Scene->>GO: add.image(x, y, "hero")
    GO->>TM: get("hero")
    TM-->>GO: returns Texture
    GO->>GO: setFrame("__BASE")
```
Sources: [[src/loader/LoaderPlugin.js:96-100]](), [[src/textures/TextureManager.js:42-45]](), [[src/textures/Texture.js:143-148]]().

---

## Related Topics
*   **[Texture Management](#6.1)** — Deep dive into `Texture`, `Frame`, and texture parsers.
*   **[Tilemap System](#6.2)** — Detailed guide on tilesets, layers, and Tiled integration.
*   **[Asset Loading](#6.3)** — Comprehensive list of supported file types and `Loader` mechanics.

---

