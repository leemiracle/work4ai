<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 6 Audio System · fetched 2026-11-12 -->

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/audio/AudioBuffer.java
- jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java
- jme3-core/src/main/java/com/jme3/audio/AudioStream.java
- jme3-core/src/main/java/com/jme3/audio/Listener.java
- jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java
- jme3-core/src/main/java/com/jme3/audio/openal/AL.java
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java
- jme3-core/src/main/java/com/jme3/audio/openal/ALC.java
- jme3-core/src/main/java/com/jme3/audio/openal/EFX.java
- jme3-core/src/main/java/com/jme3/ui/Picture.java
- jme3-examples/src/main/java/jme3test/animation/SubtitleTrack.java
- jme3-examples/src/main/java/jme3test/audio/TestAmbient.java
- jme3-examples/src/main/java/jme3test/audio/TestIssue1761.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicStreaming.java
- jme3-examples/src/main/java/jme3test/audio/TestReverb.java
- jme3-examples/src/main/java/jme3test/audio/TestWav.java
- jme3-examples/src/main/java/jme3test/bullet/BombControl.java
- jme3-examples/src/main/java/jme3test/bullet/TestPhysicsCharacter.java

</details>



jMonkeyEngine provides a robust audio system built upon OpenAL, offering features such as 3D positional audio, streaming, and various effects. This page gives a high-level overview of the audio architecture, including `AudioNode`s, the `Listener`, and the `ALAudioRenderer`. Detailed explanations of the OpenAL implementation and supported audio formats are covered in dedicated child pages.

## Core Audio Components

The audio system revolves around a few key components:
- **`AudioNode`**: A `Spatial` node that can play audio assets, supporting both positional and ambient sounds.
- **`Listener`**: Represents the player's ear in the 3D world, determining how sounds are perceived.
- **`ALAudioRenderer`**: The OpenAL backend responsible for managing audio sources, effects, and device interaction.

### AudioNode

The `AudioNode` [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:50-67]() is a `Node` subclass that allows attaching audio data to the scene graph. It can be configured as either positional or ambient. Positional audio nodes are affected by their location and velocity relative to the `Listener`, enabling 3D sound effects. Ambient audio nodes play in "headspace" and are not affected by their position [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:50-67](). `AudioNode`s can play either buffered audio (`AudioData.DataType.Buffer`) or streamed audio (`AudioData.DataType.Stream`) [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:140-146]().

For details on `AudioNode` and its properties, see [OpenAL Audio Renderer](#6.1).

Sources:
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java

### Listener

The `Listener` [jme3-core/src/main/java/com/jme3/audio/Listener.java:42-48]() represents the point of view from which all sounds are heard. Its position, velocity, and rotation in the 3D world directly influence spatial audio effects like panning and Doppler shift [jme3-core/src/main/java/com/jme3/audio/Listener.java:38-41](). The `AudioListenerState` [jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java:47-60]() automatically updates the `Listener`'s properties based on the application's `Camera`.

Sources:
- jme3-core/src/main/java/com/jme3/audio/Listener.java
- jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java

### Audio Renderer

The `ALAudioRenderer` [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:64-66]() is the primary interface for interacting with the OpenAL audio system. It manages audio sources, applies effects, and handles the low-level communication with the audio device. It supports features like EFX (Effects Extension) for advanced audio processing, including reverb and filters [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:99-101](). The renderer also manages a pool of OpenAL channels to play multiple sounds concurrently [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:86-89]().

For a deep dive into the `ALAudioRenderer` and its functionalities, see [OpenAL Audio Renderer](#6.1).

Sources:
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java

## Audio Streaming

jMonkeyEngine supports streaming audio, which is crucial for playing long audio tracks like background music without consuming excessive memory. The `AudioStream` class [jme3-core/src/main/java/com/jme3/audio/AudioStream.java:47-57]() handles reading audio data from an `InputStream` in chunks. This is particularly useful for formats like OGG Vorbis. When `streamCache` is enabled for an `AudioKey`, the stream becomes seekable, allowing features like looping and duration determination [jme3-core/src/main/java/com/jme3/audio/AudioStream.java:209-221]().

Title: Audio Streaming Process
```mermaid
graph TD
    A[AudioNode] --> B{AudioData.DataType.Stream?};
    B -- Yes --> C[AudioKey with stream=true];
    C --> D[AssetManager.loadAsset(AudioKey)];
    D --> E[AudioStream];
    E -- readSamples() --> F[ALAudioRenderer];
    F -- queue buffers --> G[OpenAL Source];
    G -- playback --> H[Speaker];
    E -- isSeekable() --> I{SeekableStream?};
    I -- Yes --> J[setTime() for seeking];
    J --> E;
```
Sources:
- jme3-core/src/main/java/com/jme3/audio/AudioStream.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java

## Audio Effects (EFX)

The audio system leverages OpenAL's EFX extension to provide advanced audio effects. These include:
- **Reverb**: Simulates environmental acoustics, such as a cavern or a closet [jme3-examples/src/main/java/jme3test/audio/TestReverb.java:74-80](). The `Environment` class defines various reverb presets [jme3-examples/src/main/java/jme3test/audio/TestReverb.java:87-88]().
- **Filters**: Such as `LowPassFilter` [jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java:47-58](), `HighPassFilter`, and `BandPassFilter`, which can be applied to individual `AudioNode`s or the global `Listener`.

Title: Audio Effects Integration
```mermaid
graph TD
    A[AudioNode] --> B{setReverbEnabled(true)};
    B --> C[setReverbFilter(Filter)];
    C --> D[ALAudioRenderer];
    D -- applies EFX --> E[OpenAL];
    F[Listener] --> D;
    D -- setEnvironment(Environment) --> E;
    E -- output --> G[Speaker];
```
Sources:
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java
- jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java
- jme3-examples/src/main/java/jme3test/audio/TestReverb.java

## Platform-Specific Audio Backends

jMonkeyEngine's audio system is designed to be cross-platform. The `ALAudioRenderer` [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:64-66]() acts as an abstraction layer over the underlying OpenAL implementation. It interacts with platform-specific OpenAL interfaces (`AL`, `ALC`, `EFX`) [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:109-123](), allowing the engine to run on various operating systems that support OpenAL. If OpenAL initialization fails, the audio system can be disabled gracefully [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:131-137]().

For detailed information on the OpenAL implementation and its interfaces, see [OpenAL Audio Renderer](#6.1).

## Audio Formats and Plugins

jMonkeyEngine supports various audio formats through its asset loading system. Common formats like WAV are supported natively, while others like OGG Vorbis are handled via plugins. The `AudioKey` [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:165-166]() is used to specify loading parameters, including whether to stream or buffer the audio.

For a comprehensive guide on supported audio formats, loading mechanisms, and the audio plugin architecture, see [Audio Formats and Plugins](#6.2).

Sources:
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java

---

