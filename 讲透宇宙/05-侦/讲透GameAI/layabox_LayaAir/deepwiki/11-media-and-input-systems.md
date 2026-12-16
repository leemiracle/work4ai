<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 11 Media and Input Systems · fetched 2026-11-12 -->

# Media and Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/events/EventDispatcher.ts
- src/layaAir/laya/media/HTMLAudioChannel.ts
- src/layaAir/laya/media/HTMLVideoPlayer.ts
- src/layaAir/laya/media/SoundChannel.ts
- src/layaAir/laya/media/SoundManager.ts
- src/layaAir/laya/media/SoundNode.ts
- src/layaAir/laya/media/SoundPlayer.ts
- src/layaAir/laya/media/VideoNode.ts
- src/layaAir/laya/media/VideoPlayer.ts
- src/layaAir/laya/media/VideoPlayerBackend.ts
- src/layaAir/laya/media/VideoTexture.ts
- src/layaAir/laya/media/WebAudioChannel.ts
- src/layaAir/laya/platform/MediaAdapter.ts
- src/layaAir/laya/ui/UIEvent.ts
- src/layaAir/laya/utils/Delegate.ts
- src/layaAir/platforms/minigame/MgInnerAudioChannel.ts
- src/layaAir/platforms/minigame/MgVideoPlayer.ts

</details>



This document provides a high-level overview of audio playback, video rendering, user input, and event handling systems in the LayaAir engine. These systems provide cross-platform media and interaction capabilities through the Platform Abstraction Layer (PAL).

For detailed technical documentation on specific subsystems, see the following child pages:
- [Audio and Video](#11.1) — Document `SoundManager`, `SoundChannel`, `WebAudioChannel`, `HTMLAudioChannel`, `VideoTexture`, `VideoNode`, native video players, `MediaAdapter`, and how audio/video integrate with the engine's resource and rendering systems.
- [Input and Event System](#11.2) — Document the `Input` class, `InputManager` hit-testing pipeline, `EventDispatcher`, Event bubbling, touch/mouse/keyboard handling, text input adapters, and device sensors.

## Audio System Overview

The audio system manages background music and sound effects using two primary schemes: **WebAudio** (low latency, high memory) and **H5Audio** (streaming, low memory). Typically, WebAudio is prioritized for short sound effects, while H5Audio is used for long background music to avoid large memory allocations and loading delays [src/layaAir/laya/media/SoundManager.ts:9-18]().

### Core Audio Entities

| Class | Role | Source |
| :--- | :--- | :--- |
| `SoundManager` | Static manager for global volume, muting, and playback control. | [src/layaAir/laya/media/SoundManager.ts:21-21]() |
| `SoundChannel` | Controls an individual sound instance (pause, resume, stop, volume). | [src/layaAir/laya/media/SoundChannel.ts:13-13]() |
| `SoundNode` | A `Sprite` component that wraps audio logic for scene-graph integration. | [src/layaAir/laya/media/SoundNode.ts:12-12]() |
| `SoundPlayer` | Component-based audio player for simplified playback in the IDE. | [src/layaAir/laya/media/SoundPlayer.ts:12-12]() |

The system differentiates between "Music" (one instance at a time) and "Sound" (multiple overlapping instances). Volume is managed globally via `musicVolume` and `soundVolume` properties [src/layaAir/laya/media/SoundManager.ts:59-90](). The `SoundManager` also handles focus loss by automatically pausing music [src/layaAir/laya/media/SoundManager.ts:39-45]().

For detailed implementations of channel backends like `WebAudioChannel` and `HTMLAudioChannel`, see [Audio and Video](#11.1).

**Sources:** [src/layaAir/laya/media/SoundManager.ts:9-18](), [src/layaAir/laya/media/SoundManager.ts:21-21](), [src/layaAir/laya/media/SoundManager.ts:39-45](), [src/layaAir/laya/media/SoundManager.ts:59-90](), [src/layaAir/laya/media/SoundChannel.ts:13-13](), [src/layaAir/laya/media/SoundNode.ts:12-12](), [src/layaAir/laya/media/SoundPlayer.ts:12-12]()

## Video System Overview

LayaAir supports video rendering through two distinct modes: **Player Mode** and **Decoder Mode**.

1.  **Player Mode (`"player"`)**: Uses a native platform player (like an HTML `<video>` element) floating over or under the canvas. It cannot be nested within the 2D UI hierarchy or transformed by the engine's rendering pipeline [src/layaAir/laya/media/VideoNode.ts:37-41]().
2.  **Decoder Mode (`"decoder"`)**: Captures video frames into a `VideoTexture`. This allows the video to be treated as a standard texture, enabling nesting in UI, 3D mesh mapping, and shader effects [src/layaAir/laya/media/VideoNode.ts:41-42]().

### Video System Bridge

The following diagram maps the natural language concepts of video playback to the specific code entities in LayaAir.

Video System Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        VS["Video_Source"]
        VM["Playback_Mode"]
        VT["Video_Texture"]
    end

    subgraph "Code_Entity_Space"
        VN["VideoNode_Sprite"]
        VP["VideoPlayer_Component"]
        VTex["VideoTexture_BaseTexture"]
        PAL_M["MediaAdapter"]
    end

    VS -->|"source_property"| VN
    VM -->|"mode_player_or_decoder"| VN
    VN -->|"addComponent"| VP
    VP -->|"uses"| VTex
    VTex -->|"createInstance_via"| PAL_M
    
    VN["src/layaAir/laya/media/VideoNode.ts"]
    VP["src/layaAir/laya/media/VideoPlayer.ts"]
    VTex["src/layaAir/laya/media/VideoTexture.ts"]
    PAL_M["src/layaAir/laya/platform/MediaAdapter.ts"]
```

For more details on `VideoTexture`, `VideoNode`, and platform video adapters, see [Audio and Video](#11.1).

**Sources:** [src/layaAir/laya/media/VideoNode.ts:36-42](), [src/layaAir/laya/media/VideoTexture.ts:20-20](), [src/layaAir/laya/media/VideoTexture.ts:45-47](), [src/layaAir/laya/media/VideoPlayer.ts:12-12]()

## Input and Event Handling

LayaAir uses a centralized input management system to capture raw platform events (mouse, touch, keyboard) and dispatch them through the `EventDispatcher` system.

### Input and Events Bridge

This diagram illustrates how user interactions flow from raw platform events into the engine's event system and specific input components.

Input Flow Architecture
```mermaid
graph TD
    subgraph "Platform_Layer"
        NativeEv["Browser_Native_Events"]
        Browser["Browser_Utility"]
    end

    subgraph "Engine_Management"
        ED["EventDispatcher"]
        DLG["Delegate"]
    end

    subgraph "UI_Interaction"
        Inp["Input_Component"]
    end

    NativeEv -->|"handle_events"| ED
    ED -->|"manages_callbacks_via"| DLG
    ED -->|"textInput_trigger"| Inp
    Browser -->|"platform_flags"| ED
    
    ED["src/layaAir/laya/events/EventDispatcher.ts"]
    Inp["src/layaAir/laya/display/Input.ts"]
    DLG["src/layaAir/laya/utils/Delegate.ts"]
    Browser["src/layaAir/laya/utils/Browser.ts"]
```

### Key Interaction Components

*   **`EventDispatcher`**: The base class for almost all engine objects, providing `on()`, `once()`, and `off()` for event subscription [src/layaAir/laya/events/EventDispatcher.ts:11-11](). It uses the `Delegate` class to manage callback lists, supporting one-time and persistent listeners [src/layaAir/laya/utils/Delegate.ts:29-61]().
*   **`Input`**: A specialized text entry component that interfaces with platform text input adapters to trigger native soft keyboards on mobile or focus HTML input elements on web.

For deeper technical details on the `InputManager` hit-testing pipeline, event bubbling, touch/mouse/keyboard handling, and device sensors, see [Input and Event System](#11.2).

**Sources:** [src/layaAir/laya/events/EventDispatcher.ts:11-11](), [src/layaAir/laya/utils/Delegate.ts:29-61]()

## Platform Adaptation

Media and Input systems rely heavily on the **Platform Abstraction Layer (PAL)** and `MediaAdapter` [src/layaAir/laya/platform/MediaAdapter.ts:17-38](). This allows the engine to adapt dynamically across web browsers, mini-game platforms (WeChat, ByteDance, etc.), and native runtimes.

For specifics on platform-specific audio channels and mini-game adapters, see [Audio and Video](#11.1) and [Input and Event System](#11.2).

**Sources:** [src/layaAir/laya/platform/MediaAdapter.ts:17-38]()

---

