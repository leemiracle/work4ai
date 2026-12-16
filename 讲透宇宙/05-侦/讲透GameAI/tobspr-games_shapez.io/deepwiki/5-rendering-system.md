<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 5 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gulp/docs.js
- gulp/ftp.js
- gulp/gulpfile.js
- gulp/image-resources.js
- gulp/sounds.js
- mod_examples/smooth_zooming.js
- res_raw/atlas.json
- src/js/core/buffer_maintainer.js
- src/js/core/buffer_utils.js
- src/js/core/dpi_manager.js
- src/js/game/hud/parts/wires_overlay.js
- src/js/game/map_chunk_view.js
- src/js/game/map_view.js
- src/js/game/themes/dark.json
- src/js/game/themes/light.json
- src/js/platform/browser/sound.js
- src/js/platform/sound.js
- src/js/translations.js

</details>



The rendering system in shapez.io is responsible for efficiently drawing all game elements to the screen, from the map grid and buildings to items and UI elements. This system manages visual representation of the game world while optimizing performance for large factories.

For more detailed information about specific aspects of the rendering system, see:
- [Map & Chunk Rendering](#5.1) - In-depth explanation of the chunk-based map rendering
- [Themes & Visual Styling](#5.2) - Details about visual themes and styling

## Core Architecture

The rendering pipeline in shapez.io consists of several key components that work together:

```mermaid
graph TD
    GameRoot["GameRoot"] --> MapView["MapView"]
    GameRoot --> HUD["HUD"]
    GameRoot --> DrawParameters["DrawParameters"]
    
    MapView --> MapChunkViews["MapChunkViews"]
    MapView --> MapChunkAggregates["MapChunkAggregates"]
    
    BufferMaintainer["BufferMaintainer"] --> MapView
    BufferMaintainer --> HUD
    
    Theme["THEME"] --> MapView
    Theme --> HUD
    
    DrawParameters --> Context["Canvas Context"]
    DrawParameters --> VisibleRect["Visible Rectangle"]
```

Sources:
- [src/js/game/map_view.js]()
- [src/js/game/map_chunk_view.js]() 
- [src/js/core/buffer_maintainer.js]()

## Rendering Process

The rendering process follows a specific sequence every frame:

```mermaid
sequenceDiagram
    participant GameRoot
    participant MapView
    participant ChunkView as MapChunkView
    participant Systems as GameSystems
    
    GameRoot->>MapView: draw(parameters)
    
    MapView->>MapView: drawBackground(parameters)
    MapView->>ChunkView: drawBackgroundLayer(parameters)
    ChunkView->>Systems: drawChunk(parameters, chunk)
    
    MapView->>MapView: drawForeground(parameters)
    MapView->>ChunkView: drawForegroundDynamicLayer(parameters)
    MapView->>ChunkView: drawForegroundStaticLayer(parameters)
    ChunkView->>Systems: drawChunk(parameters, chunk)
    
    MapView->>MapView: drawWiresForegroundLayer(parameters)
    MapView->>ChunkView: drawWiresForegroundLayer(parameters)
    
    MapView->>MapView: drawOverlay(parameters)
    
    GameRoot->>HUD: draw(parameters)
```

Sources:
- [src/js/game/map_view.js:137-140]()
- [src/js/game/map_view.js:228-263]()

## Map Rendering

### MapView

The `MapView` class extends `BaseMap` and provides rendering capabilities:

- `drawBackground` - Renders the map's background grid pattern
- `drawForeground` - Coordinates rendering of all foreground elements
- `drawWiresForegroundLayer` - Renders the wires layer when active
- `drawVisibleChunks` - Renders only chunks that are currently visible
- `drawVisibleAggregates` - Renders aggregated chunks for zoomed-out view

The MapView maintains cached background canvases for efficient grid rendering:

```javascript
internalInitializeCachedBackgroundCanvases() {
    // Create cached grid pattern for performance
    const dims = globalConfig.tileSize;
    const dpi = this.backgroundCacheDPI;
    const [canvas, context] = makeOffscreenBuffer(dims * dpi, dims * dpi, {
        smooth: false,
        label: "map-cached-bg",
    });
    // Set up grid styles and pattern
}
```

### MapChunkView

The `MapChunkView` handles rendering of individual map chunks through several key methods:

- `drawBackgroundLayer` - Renders resources, belt underlays and other background elements
- `drawForegroundDynamicLayer` - Renders moving items and dynamic elements
- `drawForegroundStaticLayer` - Renders buildings and other static elements
- `drawWiresForegroundLayer` - Renders wire connections when the wires layer is active

Each method delegates rendering to appropriate game systems:

```javascript
drawForegroundStaticLayer(parameters) {
    const systems = this.root.systemMgr.systems;
    
    MOD_CHUNK_DRAW_HOOKS.staticBefore.forEach(systemId => 
        systems[systemId].drawChunk(parameters, this)
    );
    
    systems.staticMapEntities.drawChunk(parameters, this);
    systems.lever.drawChunk(parameters, this);
    systems.display.drawChunk(parameters, this);
    systems.storage.drawChunk(parameters, this);
    // ... and other static systems
}
```

Sources:
- [src/js/game/map_view.js:107-131]()
- [src/js/game/map_chunk_view.js:53-73]()
- [src/js/game/map_chunk_view.js:80-94]()
- [src/js/game/map_chunk_view.js:100-114]()

## Buffer Management

Shapez.io uses a sophisticated buffer management system to optimize rendering performance by reusing canvas elements:

```mermaid
graph TD
    GameRoot -->|initializes| BufferMaintainer["BufferMaintainer"]
    
    BufferMaintainer -->|manages| CanvasCache["Canvas Cache"]
    BufferMaintainer -->|schedules| GC["Garbage Collection"]
    
    Renderer -->|requests| BufferMaintainer
    BufferMaintainer -->|checks| CacheHit{"Cache Hit?"}
    
    CacheHit -->|Yes| ReturnCached["Return Cached Canvas"]
    CacheHit -->|No| CreateNew["Create New Canvas"]
    CreateNew --> StoreInCache["Store in Cache"]
    StoreInCache --> ReturnNew["Return New Canvas"]
    
    GameFrameStart -->|triggers| CheckGC{"Time for GC?"}
    CheckGC -->|Yes| PerformGC["Perform Garbage Collection"]
    PerformGC --> RemoveUnused["Remove Unused Buffers"]
```

### BufferMaintainer

The `BufferMaintainer` class provides a caching layer for canvas buffers:

- `getForKey` - Retrieves a buffer for a specific key, creating a new one if needed
- `garbargeCollect` - Cleans up buffers that haven't been used recently
- `getStats` - Returns statistics about current buffer usage

Buffer maintenance occurs during the game loop to periodically clean up unused buffers:

```javascript
update() {
    const now = this.root.time.realtimeNow();
    if (now - this.lastIteration > bufferGcDurationSeconds) {
        this.lastIteration = now;
        this.garbargeCollect();
    }
}
```

### Buffer Utilities

The `buffer_utils.js` file provides utility functions:

- `makeOffscreenBuffer` - Creates an offscreen canvas with specified dimensions
- `freeCanvas` - Returns a canvas to the pool for reuse
- `clearBufferBacklog` - Cleans up excess unused buffers

Sources:
- [src/js/core/buffer_maintainer.js:60-118]()
- [src/js/core/buffer_maintainer.js:140-173]()
- [src/js/core/buffer_utils.js:105-193]()
- [src/js/core/buffer_utils.js:210-244]()

## Theme System

The game supports different visual themes, defined in JSON files:

| Theme | File |
|-------|------|
| Light | [src/js/game/themes/light.json]() |
| Dark | [src/js/game/themes/dark.json]() |

Themes define colors and styling for various game elements:

```json
{
    "map": {
        "background": "#eceef2",
        "gridRegular": "#e3e7ea",
        "gridPlacing": "#dadff0",
        "gridLineWidth": 0.5,
        "selectionOverlay": "rgba(74, 163, 223, 0.7)"
    },
    "items": {
        "outline": "#55575a",
        "outlineWidth": 0.75,
        "circleBackground": "rgba(40, 50, 65, 0.1)"
    }
}
```

Theme values are accessed through the `THEME` constant throughout the rendering code.

Sources:
- [src/js/game/themes/light.json]()
- [src/js/game/themes/dark.json]()

## DPI Management

The game adjusts rendering for different display pixel densities using functions from `dpi_manager.js`:

- `getDeviceDPI` - Returns the current device pixel ratio
- `prepareHighDPIContext` - Scales a context for the current DPI
- `resizeHighDPICanvas` - Adjusts canvas size for high-DPI displays

```javascript
prepareHighDPIContext(context, smooth = true) {
    const dpi = getDeviceDPI();
    context.scale(dpi, dpi);

    if (smooth) {
        context.imageSmoothingEnabled = true;
        context.webkitImageSmoothingEnabled = true;
        context.imageSmoothingQuality = globalConfig.smoothing.quality;
    } else {
        context.imageSmoothingEnabled = false;
        context.webkitImageSmoothingEnabled = false;
    }
}
```

Sources:
- [src/js/core/dpi_manager.js:8-10]()
- [src/js/core/dpi_manager.js:38-52]()
- [src/js/core/dpi_manager.js:60-77]()

## Special Rendering Features

### Wires Overlay

The game includes a special overlay for the wires layer. When the wires layer is active, a distinctive pattern and color is drawn:

```javascript
draw(parameters) {
    if (this.currentAlpha < 0.02) {
        return;
    }
    
    parameters.context.globalAlpha = this.currentAlpha;
    parameters.context.globalCompositeOperation = "overlay";
    parameters.context.fillStyle = "rgba(50, 200, 150, 1)";
    parameters.context.fillRect(bounds.x, bounds.y, bounds.w, bounds.h);
    
    // Draw pattern background
    parameters.context.scale(scaleFactor, scaleFactor);
    parameters.context.fillStyle = hasTileGrid
        ? this.cachedPatternBackground
        : "rgba(78, 137, 125, 0.75)";
    // ...
}
```

Sources:
- [src/js/game/hud/parts/wires_overlay.js:114-151]()

## Asset Pipeline

Graphics assets in shapez.io are processed through a build pipeline defined in the gulp build system:

```mermaid
graph TD
    RawImages["Raw Images"] --> Atlas["Atlas Generation"]
    Atlas --> Optimization["Image Optimization"]
    Optimization --> Final["Final Assets"]
    
    AtlasConfig["Atlas Configuration"] --> Atlas
    
    RawSounds["Raw Sounds"] --> SoundProcessing["Sound Processing"]
    SoundProcessing --> AudioSprites["Audio Sprites"]
    AudioSprites --> Final
```

### Atlas Generation

The game uses a texture atlas system to combine multiple sprites into larger images for efficient rendering:

1. Atlas configuration is defined in [res_raw/atlas.json]()
2. The build process uses LibGDX's TexturePacker to generate the atlas
3. Multiple resolution variants are generated for different quality settings:
   ```json
   {
       "scale": [0.25, 0.5, 0.75],
       "scaleSuffix": ["_lq", "_mq", "_hq"]
   }
   ```

### Image Optimization

Images are optimized during the build process:
- Lossless optimization for important assets
- Lossy compression for regular assets
- Multiple resolution variants for performance scaling

Sources:
- [gulp/image-resources.js:25-60]()
- [gulp/image-resources.js:132-170]()
- [res_raw/atlas.json]()

## Optimization Techniques

The rendering system employs several techniques to maintain performance:

1. **Chunk-based rendering** - Only visible chunks are rendered
   ```javascript
   drawVisibleChunks(parameters, method) {
       const cullRange = parameters.visibleRect.allScaled(1 / globalConfig.tileSize);
       // Calculate visible chunk range
       for (let chunkX = chunkStartX; chunkX <= chunkEndX; ++chunkX) {
           for (let chunkY = chunkStartY; chunkY <= chunkEndY; ++chunkY) {
               const chunk = this.root.map.getChunk(chunkX, chunkY, true);
               method.call(chunk, parameters);
           }
       }
   }
   ```

2. **Buffer reuse** - Canvas elements are pooled and reused
3. **Dirty marking** - Only chunks that have changed are re-rendered
   ```javascript
   markDirty() {
       ++this.renderIteration;
       this.renderKey = this.x + "/" + this.y + "@" + this.renderIteration;
       this.root.map.getAggregateForChunk(this.x, this.y, true).markDirty(this.x, this.y);
   }
   ```

4. **Layer-based drawing** - Elements are organized into specific layers
5. **Cached backgrounds** - Grid patterns are cached for reuse

Sources:
- [src/js/game/map_view.js:147-173]()
- [src/js/game/map_chunk_view.js:42-47]()

## Conclusion

The shapez.io rendering system is designed for efficient rendering of the game world while maintaining performance even with large factories. It uses chunk-based rendering, buffer pooling, and layer separation to optimize performance. Understanding these components is essential when extending or modifying the game's visual elements.

---

