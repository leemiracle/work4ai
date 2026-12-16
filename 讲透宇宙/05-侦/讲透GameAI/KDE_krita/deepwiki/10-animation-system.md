<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/krita · page 10 Animation System · fetched 2026-11-12 -->

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- KoConfig.h.cmake

</details>



Krita's animation system provides a comprehensive frame-based workflow, allowing artists to create traditional hand-drawn animations using raster layers, transform masks, and scalar properties. The system is built on a specialized data model that manages keyframes across time, a multi-threaded rendering pipeline for real-time playback, and an integration layer with FFmpeg for video production.

The animation architecture is split between the core data representation in `libs/image` and the user interface and playback logic in `libs/ui`.

### System Architecture Overview

The animation system bridges the gap between static image data and temporal sequences. At the core, the `KisImage` maintains a `KisImageAnimationInterface` which acts as the central coordinator for the current time and frame switching logic.

#### High-Level Component Interaction

The following diagram illustrates how the core animation entities interact to produce a rendered frame on the canvas.

**Animation Core Flow**
```mermaid
graph TD
    subgraph "Data Layer (libs/image)"
        A["KisImage"] --> B["KisImageAnimationInterface"]
        B --> C["KisKeyframeChannel"]
        C --> D["KisRasterKeyframeChannel"]
        C --> E["KisScalarKeyframeChannel"]
    end

    subgraph "UI & Playback (libs/ui)"
        F["KisPlaybackEngine"] --> G["KisAnimationFrameCache"]
        G --> H["KisCanvas2"]
        I["KisAnimTimelineDocker"] --> F
    end

    B -- "Notifies" --> F
    D -- "Provides Frames" --> G
```
Sources: [libs/image/kis_image_animation_interface.h:35-50](), [libs/ui/canvas/kis_animation_frame_cache.h:40-60]()

---

### Animation Data Model

The data model defines how keyframes are stored and retrieved. Krita uses a "channel" based approach where different types of data (pixels, opacity, transform parameters) are managed by specific channel implementations.

*   **Keyframe Channels**: `KisKeyframeChannel` is the base class for all temporal data. 
*   **Raster Animation**: `KisRasterKeyframeChannel` manages the mapping of time to specific `PaintDevice` contents, enabling traditional hand-drawn animation.
*   **Scalar Animation**: `KisScalarKeyframeChannel` handles interpolated values, such as layer opacity or filter parameters, over time.
*   **Onion Skinning**: The `KisOnionSkinCompositor` manages the visual overlay of previous and next frames on the canvas.
*   **Storyboarding**: The `StoryboardModel` provides a high-level view for scene planning and sequence management.

For technical details on the data structures and keyframe management, see [Animation Data Model](#10.1).

---

### UI, Playback, and Rendering

The animation UI provides the tools for timing and motion control, while the rendering engine ensures smooth playback through aggressive caching.

*   **Timeline and Curves**: The `KisAnimTimelineDocker` provides the primary interface for frame manipulation, while the `KisAnimCurvesDocker` allows for fine-tuning scalar interpolations.
*   **Playback Engines**: Krita supports multiple playback strategies. `KisPlaybackEngineQT` handles standard internal playback, while `KisPlaybackEngineMLT` provides advanced integration for audio and complex synchronization.
*   **Frame Cache**: To maintain high frame rates, `KisAnimationFrameCache` stores rendered projections in GPU or system memory, managed by `KisFrameCacheStore`.
*   **Video Export**: Exporting to MP4, GIF, or MKV is handled by `KisAnimationRender` and `KisFFMpegWrapper`, which orchestrates the frame-by-frame rendering and encoding via FFmpeg.

For details on the UI implementation, playback optimization, and export pipeline, see [Animation UI and Rendering](#10.2).

---

### Code Map: Animation Entities

This diagram maps the conceptual animation components to their primary C++ implementations within the Krita source tree.

**Entity Mapping**
```mermaid
graph LR
    subgraph "Image Logic"
        "Time Management" -- "implements" --> ID1["KisImageAnimationInterface"]
        "Keyframe Storage" -- "implements" --> ID2["KisKeyframeChannel"]
        "Raster Data" -- "implements" --> ID3["KisRasterKeyframeChannel"]
    end

    subgraph "UI & Rendering"
        "Playback Logic" -- "implements" --> ID4["KisPlaybackEngine"]
        "Visual Timeline" -- "implements" --> ID5["KisAnimTimelineDocker"]
        "Video Encoder" -- "implements" --> ID6["KisFFMpegWrapper"]
        "GPU Cache" -- "implements" --> ID7["KisAnimationFrameCache"]
    end
```
Sources: [libs/image/kis_keyframe_channel.h:38-50](), [libs/ui/kis_playback_engine.h:32-45](), [libs/ui/input/kis_animation_render.h:30-40]()

### Key Classes Summary

| Class | Responsibility | Location |
| :--- | :--- | :--- |
| `KisImageAnimationInterface` | Coordinates the "current time" across the entire document. | `libs/image/` |
| `KisKeyframeChannel` | Base class for managing a sequence of keyframes. | `libs/image/` |
| `KisAnimationFrameCache` | Manages pre-rendered frames for real-time playback. | `libs/ui/` |
| `KisPlaybackEngine` | Interface for controlling playback (Play/Stop/Speed). | `libs/ui/` |
| `KisFFMpegWrapper` | Interface for communication with the FFmpeg binary for export. | `libs/ui/` |

Sources: [libs/image/kis_image_animation_interface.h:35-50](), [libs/ui/canvas/kis_animation_frame_cache.h:40-60](), [libs/ui/kis_playback_engine.h:32-45]()

---

