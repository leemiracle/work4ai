<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 15 Audio System · fetched 2026-11-12 -->

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Audio/Interfaces/IAudioEngine.ts
- packages/dev/core/src/Audio/audioEngine.ts
- packages/dev/core/src/Audio/sound.ts
- packages/dev/core/src/AudioV2/abstractAudio/components/spatialAudioAttacherComponent.ts
- packages/dev/core/src/AudioV2/abstractAudio/index.ts
- packages/dev/core/src/AudioV2/abstractAudio/pure.ts
- packages/dev/core/src/AudioV2/abstractAudio/subNodes/spatialAudioSubNode.ts
- packages/dev/core/src/AudioV2/abstractAudio/subProperties/abstractSpatialAudio.ts
- packages/dev/core/src/AudioV2/abstractAudio/subProperties/abstractSpatialAudioListener.ts
- packages/dev/core/src/AudioV2/abstractAudio/subProperties/spatialAudio.ts
- packages/dev/core/src/AudioV2/abstractAudio/subProperties/spatialAudioListener.ts
- packages/dev/core/src/AudioV2/webAudio/subNodes/spatialWebAudioSubNode.ts
- packages/dev/core/src/AudioV2/webAudio/subNodes/stereoWebAudioSubNode.ts
- packages/dev/core/src/AudioV2/webAudio/subNodes/volumeWebAudioSubNode.ts
- packages/dev/core/src/AudioV2/webAudio/subNodes/webAudioBaseSubGraph.ts
- packages/dev/core/src/AudioV2/webAudio/subNodes/webAudioBusAndSoundSubGraph.ts
- packages/dev/core/src/AudioV2/webAudio/subProperties/spatialWebAudioListener.ts
- packages/dev/core/src/AudioV2/webAudio/webAudioMainOut.ts
- packages/dev/core/src/AudioV2/webAudio/webAudioUnmuteUI.ts
- packages/dev/core/src/Gizmos/index.ts
- packages/dev/core/test/unit/Audio/audioEngine.test.ts
- packages/dev/core/test/unit/Audio/helpers/audioTestHelper.ts
- packages/dev/core/test/unit/Audio/helpers/audioTestSamples.ts
- packages/dev/core/test/unit/Audio/helpers/mockedAudioObjects.ts
- packages/dev/core/test/unit/Audio/sound.test.ts
- packages/tools/tests/test/audioV2/audioEngineV2.state.test.ts
- packages/tools/tests/test/audioV2/legacy.test.ts

</details>



The Babylon.js Audio System provides a comprehensive framework for playing, synchronizing, and analyzing sound within 3D environments. It currently consists of two parallel architectures: the **Legacy Audio System**, which is the long-standing standard for the engine, and the **AudioV2 Architecture**, a modern, node-based audio graph system designed for greater flexibility and performance.

---

## System Overview

The audio system is integrated into the engine lifecycle via the `AudioEngine` and the `AudioSceneComponent`. It supports popular audio formats like MP3, OGG, and WAV, and provides abstractions for both simple non-spatial playback and complex spatialized 3D sound. The legacy system has been refactored to enable tree-shaking by separating pure implementations and side-effects, with the entry files like `audioEngine.ts` and `sound.ts` applying runtime registrations [packages/dev/core/src/Audio/audioEngine.ts:1-8](), [packages/dev/core/src/Audio/sound.ts:1-8]().

### Natural Language to Code Mapping

The table below maps common audio system concepts to their corresponding code entities:

| Concept              | Code Entity                       | Role                                                                                   |
|----------------------|---------------------------------|----------------------------------------------------------------------------------------|
| **Global Control**    | `AudioEngineV2`                  | Abstract base class for the new node-based audio architecture                          |
| **WebAudio Engine**   | `_WebAudioEngine`                | Concrete Web Audio API implementation of AudioV2 engine                               |
| **Spatial Listener**  | `AbstractSpatialAudioListener`  | Represents the ears in the scene, usually linked to the active camera                  |
| **Sound Asset**       | `StaticSound`                   | Sound fully loaded in memory for low latency playback                                 |
| **Streaming Sound**   | `StreamingSound`                | Sound streamed via an HTML media element to save memory                               |
| **Playback State**    | `SoundState`                    | Enum for audio playback status: Started, Paused, Stopped                              |

> See code references in [packages/dev/core/src/AudioV2/abstractAudio/audioEngineV2.ts:61-68](), [packages/dev/core/src/AudioV2/webAudio/webAudioEngine.ts:75-94](), [packages/dev/core/src/AudioV2/abstractAudio/staticSound.ts:105-105](), [packages/dev/core/src/AudioV2/abstractAudio/streamingSound.ts:6-6](), [packages/dev/core/src/AudioV2/soundState.ts:1-1]().

### Audio Entity Relationships

```mermaid
graph TD
    subgraph Legacy_System
        Sound["Sound"]
        AudioEngine["AudioEngine"]
        Sound --> AudioEngine
    end

    subgraph AudioV2_Architecture
        WebAudioEngine["_WebAudioEngine"]
        AbstractSound["AbstractSound"]
        WebAudioStaticSound["_WebAudioStaticSound"]
        WebAudioStreamingSound["_WebAudioStreamingSound"]
        WebAudioStaticSoundBuffer["_WebAudioStaticSoundBuffer"]
        WebAudioBusAndSoundSubGraph["_WebAudioBusAndSoundSubGraph"]
        AbstractSpatialAudioListener["AbstractSpatialAudioListener"]
        AudioBus["AudioBus"]
        MainAudioBus["MainAudioBus"]
        WebAudioMainOut["_WebAudioMainOut"]
        AudioContextDestination["AudioContext.destination"]

        WebAudioEngine --> AbstractSound
        AbstractSound --> WebAudioStaticSound
        AbstractSound --> WebAudioStreamingSound
        WebAudioStaticSound --> WebAudioStaticSoundBuffer
        WebAudioStaticSound --> WebAudioBusAndSoundSubGraph
        WebAudioStreamingSound --> WebAudioBusAndSoundSubGraph
        WebAudioEngine --> AbstractSpatialAudioListener
        WebAudioBusAndSoundSubGraph --> AudioBus
        AudioBus --> MainAudioBus
        MainAudioBus --> WebAudioMainOut
        WebAudioMainOut --> AudioContextDestination
    end
```

Sources:  
[packages/dev/core/src/Audio/audioEngine.ts:1-8](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioEngine.ts:55-59](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioStaticSound.ts:26-56](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioStreamingSound.ts:21-49](),  
[packages/dev/core/src/AudioV2/abstractAudio/audioEngineV2.ts:146-152](),  
[packages/dev/core/src/AudioV2/abstractAudio/abstractSound.ts:53-58](),  
[packages/dev/core/src/AudioV2/abstractAudio/staticSound.ts:105-105](),  
[packages/dev/core/src/AudioV2/abstractAudio/streamingSound.ts:6-6]()

---

## Legacy Audio System

The legacy audio system is the original approach for audio playback in Babylon.js, and is still the primary interface many developers use. It relies on these core classes:

- **AudioEngine**: Manages the global audio context, browser unlocking via user gesture, and master volume control. It also handles creating `Sound` objects and plays a pivotal role in system lifecycle [packages/dev/core/src/Audio/audioEngine.ts:1-8](), [packages/dev/core/src/AudioV2/webAudio/webAudioEngine.ts:145-147]().
  
- **Sound**: Represents an audio asset loaded from a URL or buffer. Supports both simple playback and spatial audio by attaching to meshes or transform nodes [packages/dev/core/test/unit/Audio/sound.test.ts:33-59](), [packages/dev/core/test/unit/Audio/sound.test.ts:137-162]().
  
- **SoundTrack**: Allows grouping sounds for collective volume control or processing effects.

The legacy system implementation has been modularized to separate pure logic and enable tree-shaking, while also internally leveraging some of the new AudioV2 components.

For full details, see [Legacy Audio System](#15.1).

Sources:  
[packages/dev/core/src/Audio/audioEngine.ts:1-8](),  
[packages/dev/core/src/Audio/sound.ts:1-8](),  
[packages/dev/core/test/unit/Audio/sound.test.ts:33-59](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioEngine.ts:145-147]()

---

## AudioV2 Architecture

The AudioV2 system is a next-generation audio architecture in Babylon.js that models audio playback as a directed graph of nodes with modular components. It separates concepts such as sounds, buses, and playback instances into abstract representations for improved flexibility, concurrency, and routing.

### Highlights of AudioV2

- **AbstractAudioNode and SubNodes**: Every audio entity is modeled as an `AbstractAudioNode` with specialized sub-nodes for spatialization, stereo panning, and volume control. These sub-nodes form a graph structure that dictates audio routing [packages/dev/core/src/AudioV2/abstractAudio/abstractAudioNode.ts:4-4](), [packages/dev/core/src/AudioV2/webAudio/subNodes/webAudioBusAndSoundSubGraph.ts:20-155]().

- **Sounds as Graph Nodes**: `StaticSound` nodes hold pre-decoded PCM data for low-latency playback, while `StreamingSound` utilize `HTMLMediaElement` for streaming large files [packages/dev/core/src/AudioV2/abstractAudio/staticSound.ts:20-60](), [packages/dev/core/src/AudioV2/abstractAudio/streamingSound.ts:20-55]().

- **AudioBus**: Hierarchical mixing buses to route audio signals. Sounds connect to buses, which can route into other buses or the main output [packages/dev/core/src/AudioV2/abstractAudio/audioBus.ts:8-50]().

- **Spatial Audio SubNodes**: Support 3D audio spatialization through Web Audio API's `PannerNode`, with attachment to scene nodes for positional updates [packages/dev/core/src/AudioV2/abstractAudio/subNodes/spatialAudioSubNode.ts:13-119](), [packages/dev/core/src/AudioV2/webAudio/subNodes/spatialWebAudioSubNode.ts:26-197]().

- **Listener Abstraction**: The listener corresponds to the 3D "ears" in the scene and updates receive transforms from the active camera or user-specified node [packages/dev/core/src/AudioV2/abstractAudio/subProperties/spatialAudioListener.ts:32-80](), [packages/dev/core/src/AudioV2/webAudio/subProperties/spatialWebAudioListener.ts:13-170]().

- **Concurrent Playback**: AudioV2 allows multiple concurrent playback instances of a sound with minimal overhead, controlled by properties like `maxInstances` [packages/dev/core/src/AudioV2/abstractAudio/abstractSound.ts:115-135]().

### AudioV2 Node Graph Structure

```mermaid
graph LR
    subgraph "Sources"
        WebAudioStaticSound["_WebAudioStaticSound"]
        WebAudioStreamingSound["_WebAudioStreamingSound"]
    end

    subgraph "Sub-Graph Components"
        WebAudioBusAndSoundSubGraph["_WebAudioBusAndSoundSubGraph"]
        SpatialWebAudioSubNode["_SpatialWebAudioSubNode"]
        StereoWebAudioSubNode["_StereoWebAudioSubNode"]
        VolumeWebAudioSubNode["_VolumeWebAudioSubNode"]
    end

    subgraph "Routing"
        AudioBus["AudioBus"]
        MainAudioBus["MainAudioBus"]
    end

    subgraph "Output"
        WebAudioMainOut["_WebAudioMainOut"]
    end

    WebAudioStaticSound --> WebAudioBusAndSoundSubGraph
    WebAudioStreamingSound --> WebAudioBusAndSoundSubGraph

    WebAudioBusAndSoundSubGraph -- "contains" --> SpatialWebAudioSubNode
    WebAudioBusAndSoundSubGraph -- "contains" --> StereoWebAudioSubNode
    WebAudioBusAndSoundSubGraph -- "contains" --> VolumeWebAudioSubNode

    WebAudioBusAndSoundSubGraph --> AudioBus
    AudioBus --> MainAudioBus
    MainAudioBus --> WebAudioMainOut

    SpatialWebAudioSubNode -- "connects to" --> VolumeWebAudioSubNode
    StereoWebAudioSubNode -- "connects to" --> VolumeWebAudioSubNode
```

For a full technical overview, see [AudioV2 Architecture](#15.2).

Sources:  
[packages/dev/core/src/AudioV2/webAudio/webAudioStaticSound.ts:68-74](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioStreamingSound.ts:62-68](),  
[packages/dev/core/src/AudioV2/abstractAudio/audioEngineV2.ts:89-98](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioStaticSound.ts:174-184](),  
[packages/dev/core/src/AudioV2/abstractAudio/abstractSound.ts:115-135](),  
[packages/dev/core/src/AudioV2/abstractAudio/audioBus.ts:8-50](),  
[packages/dev/core/src/AudioV2/webAudio/subNodes/webAudioBusAndSoundSubGraph.ts:20-155](),  
[packages/dev/core/src/AudioV2/abstractAudio/subNodes/spatialAudioSubNode.ts:13-119](),  
[packages/dev/core/src/AudioV2/webAudio/subNodes/spatialWebAudioSubNode.ts:26-197](),  
[packages/dev/core/src/AudioV2/abstractAudio/subProperties/spatialAudioListener.ts:32-80](),  
[packages/dev/core/src/AudioV2/webAudio/subProperties/spatialWebAudioListener.ts:13-170]()

---

## Key Components Comparison

| Feature                        | Legacy System (`Sound`)                             | AudioV2 System (`AbstractSound`)                             |
|-------------------------------|----------------------------------------------------|-------------------------------------------------------------|
| Engine class                  | `AudioEngine`                                      | `AudioEngineV2` / `_WebAudioEngine`                          |
| Sound representation           | Single instance with internal buffer               | Multi-instance with shared buffer, controlled via `maxInstances` |
| Audio output routing           | `SoundTrack`                                       | `AudioBus` for flexible hierarchical mixing                 |
| Spatial audio support          | Built into `Sound` with custom attenuation         | Handled by `_SpatialAudioSubNode` and `AbstractSpatialAudio`|
| Volume and parameters control  | Direct properties on `Sound`                        | Managed via `_WebAudioParameterComponent`                   |
| Streaming support              | Limited                                           | Using `StreamingSound` based on `HTMLMediaElement`          |

Sources:  
[packages/dev/core/src/AudioV2/abstractAudio/abstractSound.ts:53-68](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioEngine.ts:114-137](),  
[packages/dev/core/src/AudioV2/webAudio/webAudioStaticSound.ts:40-56](),  
[packages/dev/core/src/AudioV2/abstractAudio/audioBus.ts:8-10](),  
[packages/dev/core/src/AudioV2/webAudio/components/webAudioParameterComponent.ts:1-29]()

---

For details, please follow links to the dedicated child pages:

- [Legacy Audio System](#15.1) — covers `Sound`, `AudioEngine`, and `SoundTrack` classes, their usage, and interactions.
- [AudioV2 Architecture](#15.2) — focuses on the modern abstract audio node graph, `WebAudioEngine`, `StaticSound`, `StreamingSound`, `AudioBus`, and spatial audio components.

Sources:  
See all citations above.

---

