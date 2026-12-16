<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 7 Video Player · fetched 2026-11-16 -->

# Video Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/system/stream_manager.cc](src/modules/system/stream_manager.cc)
- [src/modules/video/camera_view.cc](src/modules/video/camera_view.cc)
- [src/modules/video/camera_view.h](src/modules/video/camera_view.h)
- [src/modules/video/playback_view.cc](src/modules/video/playback_view.cc)
- [src/modules/video/playback_view.h](src/modules/video/playback_view.h)
- [src/modules/video/thumbnail_cache.cc](src/modules/video/thumbnail_cache.cc)
- [src/modules/video/thumbnail_cache.h](src/modules/video/thumbnail_cache.h)
- [src/modules/video/time_label.cc](src/modules/video/time_label.cc)
- [src/modules/video/time_label.h](src/modules/video/time_label.h)
- [src/modules/video/timeline_slider.cc](src/modules/video/timeline_slider.cc)
- [src/modules/video/timeline_slider.h](src/modules/video/timeline_slider.h)
- [src/modules/video/video_player.cc](src/modules/video/video_player.cc)
- [src/modules/video/video_player.h](src/modules/video/video_player.h)

</details>



The **Video Player** panel provides a synchronized visual context for CAN data analysis. It integrates multi-camera video playback with the global timeline, allowing users to correlate vehicle maneuvers and safety alerts with raw CAN messages and telemetry charts.

### Overview

The `VideoPlayer` class serves as the top-level container for the playback interface, coordinating the camera views, timeline controls, and synchronization with the `StreamManager`.

```mermaid
graph TD
    subgraph "VideoPlayer [video_player.cc]"
        VP["VideoPlayer"] --> CW["Camera Widget Container"]
        VP --> PC["Playback Controller (Toolbar)"]
        
        CW --> CT["TabBar (Camera Switcher)"]
        CW --> PCV["PlaybackCameraView"]
        CW --> TS["TimelineSlider"]
        
        PC --> TL["TimeLabel"]
        PC --> SD["Speed Dropdown"]
    end

    SM["StreamManager"] -- "signals: seeking, snapshotsUpdated" --> VP
    SM -- "provides" --> RS["ReplayStream"]
    RS -- "manages" --> R["Replay"]
    R -- "provides" --> T["Timeline (Alerts/Events)"]
```
**Sources:** [src/modules/video/video_player.cc:24-60](), [src/modules/video/video_player.h:20-53]()

### Core Components

The Video Player is composed of three primary functional areas:

| Component | Class | Responsibility |
|:---|:---|:---|
| **Camera View** | `PlaybackCameraView` | Renders frames from `VisionIpc` and overlays thumbnails/alerts. |
| **Timeline** | `TimelineSlider` | Visualizes the log duration, engagement states, and handles seeking. |
| **Playback Controls** | `VideoPlayer` (Toolbar) | Manages play/pause, playback speed, and time display. |

#### 1. Playback and Stream Integration
The player is tightly coupled with the `StreamManager` [src/modules/video/video_player.cc:62-70](). It monitors the `ReplayStream` to update UI states (such as the play/pause button icon) and responds to `seeking` signals to ensure the video frames match the current CAN message being inspected. 

Playback speed is controlled via a `QActionGroup` in the `createSpeedDropdown` method, supporting speeds from 0.01x to 5.0x [src/modules/video/video_player.cc:127-148]().

#### 2. Synchronized Timeline
The `TimelineSlider` [src/modules/video/timeline_slider.cc:20-24]() provides a high-level view of the entire log. It uses a `QPixmap` cache to draw colored segments representing different vehicle states (e.g., Engaged, User Flag, Alerts) retrieved from the `Replay` object's timeline [src/modules/video/timeline_slider.cc:90-104]().

For more details on interaction and synchronization, see [Timeline Slider and Playback Controls](#7.1).

#### 3. Multi-Camera Rendering
The `PlaybackCameraView` inherits from `CameraView` to handle OpenGL-based rendering of YUV frames from `VisionIpc` [src/modules/video/camera_view.cc:147-194](). It supports switching between different openpilot camera streams (Road, Wide Road, and Driver) via a `TabBar` [src/modules/video/video_player.cc:150-179]().

For details on the rendering pipeline and the async thumbnail system, see [Camera Views and Thumbnail Cache](#7.2).

### System Data Flow

The following diagram illustrates how video data flows from the underlying `Replay` system into the UI components.

```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant VP as VideoPlayer
    participant TS as TimelineSlider
    participant PCV as PlaybackCameraView
    participant TC as ThumbnailCache

    SM->>VP: streamChanged()
    VP->>TS: setRange(min, max)
    VP->>PCV: setStreamType(VISION_STREAM_ROAD)
    
    Note over TS, TC: User hovers over timeline
    TS->>VP: timeHovered(seconds)
    VP->>PCV: setHoverTime(seconds)
    PCV->>TC: requestThumbnail(seconds, height)
    TC-->>PCV: thumbnailReady(pixmap)
    PCV->>PCV: update() / paintGL()
```
**Sources:** [src/modules/video/video_player.cc:167-179](), [src/modules/video/playback_view.cc:34-62](), [src/modules/video/thumbnail_cache.h:38-41]()

### Child Pages
- [Timeline Slider and Playback Controls](#7.1): Details on the `TimelineSlider` scrubber, engagement state visualization, and playback speed management.
- [Camera Views and Thumbnail Cache](#7.2): Deep dive into `PlaybackCameraView` GL rendering, `VisionIpc` integration, and the `ThumbnailCache` async FFmpeg decoding pipeline.

**Sources:**
- [src/modules/video/video_player.cc:1-118]()
- [src/modules/video/video_player.h:1-53]()
- [src/modules/video/timeline_slider.cc:1-104]()
- [src/modules/video/playback_view.cc:1-106]()
- [src/modules/video/camera_view.cc:147-194]()

---

