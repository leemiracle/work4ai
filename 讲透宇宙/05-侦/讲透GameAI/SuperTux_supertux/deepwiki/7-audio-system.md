<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 7 Audio System · fetched 2026-11-12 -->

# 7 Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/editor/sound.png
- src/audio/dummy_sound_source.cpp
- src/audio/dummy_sound_source.hpp
- src/audio/openal_sound_source.cpp
- src/audio/openal_sound_source.hpp
- src/audio/sound_manager.cpp
- src/audio/sound_manager.hpp
- src/audio/sound_source.hpp
- src/audio/stream_sound_source.cpp
- src/audio/stream_sound_source.hpp
- src/object/sound_object.cpp
- src/object/sound_object.hpp

</details>



The **Audio System** in SuperTux provides the foundational framework for playing both sound effects and music during gameplay. It integrates closely with OpenAL to handle audio device management, sound buffering, streaming, and playback with spatial positioning and volume control. 

This page offers a high-level overview of the audio system’s structure, responsibilities, and how it ties into the rest of the game engine. For in-depth implementation and specific details, refer to the associated child pages:

- **7.1 SoundManager & Sources** — Covers OpenAL integration, sound source objects, streaming audio, music objects, and ambient sounds.
- **7.2 Audio Assets & File Formats** — Describes WAV and OGG loading, the `.music` metadata files, and the organization of audio assets in `data/sounds` and `data/music`.

---

## 7.1 Overview of Audio System Components

The audio system primarily revolves around the `SoundManager` singleton class, which manages the audio device, context, sound buffers, audio sources, and music playback. It abstracts interaction with OpenAL to support easy creation, playback, and management of sounds in the game world.

### SoundManager

- Initializes the OpenAL device and context during construction, enabling sound and music playback if successful.
- Maintains a pool of **audio buffers** identified by filename, caching smaller sounds fully in OpenAL buffers.
- Creates and manages **sound source** objects, which represent individual instances of playing sounds.
- Distinguishes between small sounds (fully buffered) and large sounds (streamed to avoid large memory usage).
- Handles listener parameters like position, velocity, and orientation for 3D spatial audio effects.
- Supports enabling/disabling sound and music, adjusting global volumes, and playing music with fade transitions.
- Updates streaming sounds regularly to maintain continuous playback.

### Sound Sources

Instances of sound playback are represented by subclasses of the abstract `SoundSource` interface:

- **OpenALSoundSource**: Represents a basic OpenAL source playing static sounds buffered into memory.
- **StreamSoundSource**: Extends `OpenALSoundSource` to support streaming large sound files in chunks to OpenAL buffers, enabling efficient playback of music and large audio files.
- **DummySoundSource**: A no-operation implementation used when audio is disabled or sound creation fails, preventing crashes and simplifying error handling.

### Music Playback

Music is treated as a special streaming source managed within `SoundManager` via a dedicated `m_music_source`. The system offers methods to play, pause, resume, stop, and fade music smoothly.

### Integration Highlights

- Sounds can be played at specific 2D positions for spatialization or set as relative to the listener for UI or global sounds.
- Volume and gain settings are managed both globally by `SoundManager` and locally per sound source.
- Sound assets are loaded on demand; small files are preloaded into buffers for performance, while large files use streaming streams.
- The system ensures safe cleanup of OpenAL resources on shutdown.

---

## 7.2 Audio System Architecture Diagram

```mermaid
classDiagram
    direction LR

    class SoundManager {
      +ALCdevice* m_device
      +ALCcontext* m_context
      +map~string, ALuint~ m_buffers
      +vector~unique_ptr~OpenALSoundSource~~ m_sources
      +unique_ptr~StreamSoundSource~ m_music_source
      +bool m_sound_enabled
      +bool m_music_enabled
      +int m_sound_volume
      +int m_music_volume
      +create_sound_source(filename: string) unique_ptr~SoundSource~
      +play(filename: string, pos: Vector, gain: float)
      +update()
      +set_listener_position(pos: Vector)
      +set_listener_orientation(at: Vector, up: Vector)
      +enable_sound(bool)
      +enable_music(bool)
      +play_music(filename: string, fade: bool)
      +pause_music(fadetime: float)
      +stop_music(fadetime: float)
    }

    class SoundSource {
      <<interface>>
      +play()
      +stop(unload_buffer: bool)
      +pause()
      +resume()
      +playing() bool
      +set_gain(gain: float)
      +set_looping(looping: bool)
      +set_position(pos: Vector)
      +set_relative(relative: bool)
      +update()
    }

    class OpenALSoundSource {
      -ALuint m_source
      -float m_gain
      -float m_volume
      +play()
      +stop()
      +pause()
      +resume()
      +playing() bool
      +set_gain(float)
      +set_looping(bool)
      +set_position(Vector)
      +set_relative(bool)
      +update()
    }

    class StreamSoundSource {
      -unique_ptr~SoundFile~ m_file
      -ALuint m_buffers[5]
      -FadeState m_fade_state
      -float m_fade_time
      -bool m_looping
      +set_sound_file(unique_ptr~SoundFile~)
      +update()
      +set_looping(bool)
      +set_fading(FadeState, float)
    }

    class DummySoundSource {
      +play()
      +stop()
      +pause()
      +playing() bool
      +set_gain(float)
      +set_looping(bool)
      +set_position(Vector)
      +set_relative(bool)
    }

    SoundManager "1" --> "many" SoundSource : manages >
    SoundSource <|-- OpenALSoundSource : implements
    OpenALSoundSource <|-- StreamSoundSource : extends (streaming)
    SoundSource <|-- DummySoundSource : fallback implementation
```

This diagram shows the core audio system classes and their relationships, emphasizing that `SoundManager` centrally manages `SoundSource` instances of different concrete types for static and streaming audio playback.

Sources: `src/audio/sound_manager.hpp [35-131]`, `src/audio/sound_manager.cpp [1-220]`,  
`src/audio/openal_sound_source.hpp [23-58]`, `src/audio/openal_sound_source.cpp [17-175]`,  
`src/audio/stream_sound_source.hpp [23-62]`, `src/audio/stream_sound_source.cpp [23-179]`,  
`src/audio/dummy_sound_source.cpp [23-91]`  

---

## 7.3 Audio in Game Objects

Some in-game objects utilize the audio system for ambient or positional sound effects. As an example, `SoundObject` represents a playable sound tied to a sector or area in the game. It uses a managed `SoundSource` internally and exposes volume and playback controls, including start/stop scripting interfaces.

```mermaid
classDiagram
    SoundObject --|> LayerObject : inherits
    SoundObject o-- SoundSource : owns (unique_ptr)
    SoundObject : string m_sample
    SoundObject : float m_volume
    SoundObject : play_looping_sounds()
    SoundObject : stop_looping_sounds()
    SoundObject : set_volume(float)
```

The `SoundObject` loads a sound source during initialization via the `SoundManager` and manages playback lifecycle alongside game-specific logic such as editor integration and scripting access.

Sources: `src/object/sound_object.hpp [24-96]`, `src/object/sound_object.cpp [17-145]`,  
`src/audio/sound_manager.hpp [35-131]`

---

## 7.4 Summary of Audio System Functionality

| Aspect                 | Description                                                                                                   | Code Reference                          |
|------------------------|---------------------------------------------------------------------------------------------------------------|---------------------------------------|
| Audio Device Setup     | Initializes OpenAL audio device and context for playback                                                      | `SoundManager::SoundManager()` [`src/audio/sound_manager.cpp:31-69`]              |
| Sound Sources          | Abstract base `SoundSource` with derived `OpenALSoundSource`, `StreamSoundSource`, and `DummySoundSource`      | Various header and source files       |
| Playback Control       | APIs for playing sounds at positions or relative, volume control, looping and spatial properties              | `SoundManager::play`, `SoundSource` classes |
| Buffering vs Streaming | Small audio files loaded fully into buffers, large ones streamed in pieces for memory efficiency               | `SoundManager::intern_create_sound_source()` [`src/audio/sound_manager.cpp:114-149`] |
| Music Playback         | Managed streaming music source with play/pause/stop/fade controls                                             | `SoundManager::play_music()`, `pause_music()`, etc. |
| Sound Management       | Managed lifetime of sources, preloading buffers, update calls for streaming                                    | `SoundManager::update()`, `manage_source()`|
| Integration with Game  | `SoundObject` uses sound system to represent ambient/sector sounds with scripting and editor support           | `SoundObject` class [`src/object/sound_object.hpp`] and usage [`src/object/sound_object.cpp`] |

---

## 7.5 Recommended Child Pages

For those who want to dig deeper into the internals of the audio system and asset handling, please refer to:

- [SoundManager & Sources](#7.1)  
  Explores the OpenAL integration, the design and implementation of sound sources, streaming mechanisms, and how music and ambient sounds are managed by the `SoundManager`.

- [Audio Assets & File Formats](#7.2)  
  Details the sound asset formats supported (WAV, OGG), the loading process for sound files, handling of `.music` files and the organization of audio assets within the game’s data directories.

---

With this overview, you should have a clear understanding of how the audio system fits into SuperTux’s architecture and where to look for more detailed technical information.

---

# End of Audio System (Section 7)

Sources:

- `src/audio/sound_manager.cpp [1-220]`
- `src/audio/sound_manager.hpp [35-131]`
- `src/audio/openal_sound_source.hpp [23-58]`
- `src/audio/openal_sound_source.cpp [17-175]`
- `src/audio/stream_sound_source.hpp [23-62]`
- `src/audio/stream_sound_source.cpp [23-179]`
- `src/audio/dummy_sound_source.cpp [23-91]`
- `src/object/sound_object.hpp [24-96]`
- `src/object/sound_object.cpp [17-145]`

---

