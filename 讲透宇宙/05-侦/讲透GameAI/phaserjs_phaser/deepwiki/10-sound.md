<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 10 Sound · fetched 2026-11-12 -->

# Sound

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/components/Mask.js
- src/sound/BaseSound.js
- src/sound/BaseSoundManager.js
- src/sound/events/PAN_EVENT.js
- src/sound/html5/HTML5AudioSound.js
- src/sound/html5/HTML5AudioSoundManager.js
- src/sound/noaudio/NoAudioSound.js
- src/sound/noaudio/NoAudioSoundManager.js
- src/sound/typedefs/SpatialSoundConfig.js
- src/sound/webaudio/WebAudioSound.js
- src/sound/webaudio/WebAudioSoundManager.js

</details>



The Sound system in Phaser provides comprehensive audio support for games, allowing developers to add, play, and control sound effects and music. The system offers several different implementations to accommodate browser support variations, with the primary options being Web Audio API and HTML5 Audio.

For information about specific sound property configurations, see [HTML5 Audio](#10.1). For details on spatial audio, see [Web Audio](#10.2).

## Core Architecture

The Sound system in Phaser is organized into a manager-based architecture, where a single Sound Manager instance manages multiple Sound objects. The system provides three different implementations to handle varying browser support and platform capabilities.

```mermaid
classDiagram
    class BaseSoundManager {
        +game: Game
        +sounds: BaseSound[]
        +mute: boolean
        +volume: number
        +pauseOnBlur: boolean
        +locked: boolean
        +add(key, config)
        +addAudioSprite(key, config)
        +play(key, config)
        +remove(sound)
    }
    
    class WebAudioSoundManager {
        +context: AudioContext
        +destination: AudioNode
        +masterMuteNode: GainNode
        +masterVolumeNode: GainNode
        +listenerPosition: Vector2
        +createAudioContext(game)
        +setAudioContext(context)
    }
    
    class HTML5AudioSoundManager {
        +override: boolean
        +audioPlayDelay: number
        +loopEndOffset: number
        +onBlurPausedSounds: HTML5AudioSound[]
        +unlock()
    }
    
    class NoAudioSoundManager {
    }
    
    BaseSoundManager <|-- WebAudioSoundManager
    BaseSoundManager <|-- HTML5AudioSoundManager
    BaseSoundManager <|-- NoAudioSoundManager
    
    class BaseSound {
        +manager: BaseSoundManager
        +key: string
        +isPlaying: boolean
        +isPaused: boolean
        +duration: number
        +totalDuration: number
        +markers: object
        +addMarker(marker)
        +play(markerName, config)
        +pause()
        +resume()
        +stop()
    }
    
    class WebAudioSound {
        +audioBuffer: AudioBuffer
        +source: AudioBufferSourceNode
        +muteNode: GainNode
        +volumeNode: GainNode
        +pannerNode: StereoPannerNode
        +spatialNode: PannerNode
        +spatialSource: Vector2Like
    }
    
    class HTML5AudioSound {
        +tags: HTMLAudioElement[]
        +audio: HTMLAudioElement
        +startTime: number
        +previousTime: number
    }
    
    class NoAudioSound {
    }
    
    BaseSound <|-- WebAudioSound
    BaseSound <|-- HTML5AudioSound
    BaseSound <|-- NoAudioSound
    
    BaseSoundManager "1" --o "*" BaseSound : manages
```

Sources: [src/sound/BaseSoundManager.js:38-186](), [src/sound/webaudio/WebAudioSoundManager.js:41-106](), [src/sound/html5/HTML5AudioSoundManager.js:37-140](), [src/sound/noaudio/NoAudioSoundManager.js:31-49](), [src/sound/BaseSound.js:31-183](), [src/sound/webaudio/WebAudioSound.js:37-220](), [src/sound/html5/HTML5AudioSound.js:40-104]().

## Sound Manager Overview

The Sound Manager is responsible for loading, playing, and controlling all audio in a Phaser game. The game automatically instantiates the appropriate Sound Manager implementation based on browser support and configuration.

```mermaid
flowchart TB
    subgraph "Sound Manager Initialization"
        Game["Phaser.Game"] --> |reads| AudioConfig["GameConfig.audio"]
        AudioConfig --> |determines| Implementation["Implementation Logic"]
        Implementation --> |"Web Audio API"| WebAudio["WebAudioSoundManager"]
        Implementation --> |"Legacy / Mobile Fallback"| HTML5Audio["HTML5AudioSoundManager"]
        Implementation --> |"audio.disable = true"| NoAudio["NoAudioSoundManager"]
    end

    subgraph "Sound Management Flow"
        Manager["BaseSoundManager"] --> |"add(key)"| Sound["BaseSound Instance"]
        Manager --> |"volume / mute"| GlobalSettings["Global Mix Settings"]
        GlobalSettings --> |"affects"| Sound
        Sound --> |"emit()"| Events["Phaser.Sound.Events"]
        Manager --> |"onGameBlur / onGameFocus"| SystemEvents["Visibility Lifecycle"]
    end
```

Sources: [src/sound/BaseSoundManager.js:180-185](), [src/sound/webaudio/WebAudioSoundManager.js:41-91](), [src/sound/html5/HTML5AudioSoundManager.js:37-139]().

### Sound Manager Features

The Sound Manager provides the following core functionalities:

| Feature | Description |
|---------|-------------|
| Sound Addition | Create and add new sound instances via `add(key, config)` [src/sound/BaseSoundManager.js:188-198](). |
| Audio Sprites | Combine multiple sounds into one file using `addAudioSprite(key, config)` [src/sound/BaseSoundManager.js:203-215](). |
| Volume Control | Control global volume via the `volume` property [src/sound/BaseSoundManager.js:90-97](). |
| Mute Control | Toggle global silence via the `mute` property [src/sound/BaseSoundManager.js:80-87](). |
| Rate/Detune | Global playback speed and pitch adjustments [src/sound/BaseSoundManager.js:111-130](). |
| Focus Handling | Automatically pause audio on browser blur via `pauseOnBlur` [src/sound/BaseSoundManager.js:100-108](). |
| Spatial Listener | Position the listener in the world (Web Audio only) via `listenerPosition` [src/sound/BaseSoundManager.js:167-178](). |

## Implementation Types

Phaser provides three different Sound Manager implementations:

### Web Audio API (`WebAudioSoundManager`)

The default implementation for modern browsers. It routes audio through a complex node graph for real-time manipulation.

- **AudioContext Management**: Handles creation and resumption of the `AudioContext` [src/sound/webaudio/WebAudioSoundManager.js:149-168]().
- **Master Node Chain**: Connects all sounds through `masterMuteNode` -> `masterVolumeNode` -> `destination` [src/sound/webaudio/WebAudioSoundManager.js:60-78]().
- **Spatial Support**: Supports 3D spatialization via `PannerNode` and `StereoPannerNode` [src/sound/webaudio/WebAudioSound.js:101-119]().
- **Visibility Handling**: Includes specific logic for iOS 17/18 to resume audio when the game becomes visible [src/sound/webaudio/WebAudioSoundManager.js:109-133]().

For details, see [Web Audio](#10.2).

### HTML5 Audio (`HTML5AudioSoundManager`)

Used when Web Audio is unavailable or disabled. It relies on standard `<audio>` tags.

- **Tag Pooling**: Manages multiple tags for the same asset to allow limited overlapping playback [src/sound/html5/HTML5AudioSound.js:50-59]().
- **Latency Compensation**: Uses `audioPlayDelay` and `loopEndOffset` to mitigate browser playback lag [src/sound/html5/HTML5AudioSoundManager.js:58-87]().
- **Mobile Unlocking**: Specific logic to unlock audio tags on mobile touch events [src/sound/html5/HTML5AudioSoundManager.js:163-202]().

For details, see [HTML5 Audio](#10.1).

### No Audio (`NoAudioSoundManager`)

A graceful degradation fallback that prevents code from breaking when audio is unsupported or disabled. It provides a `NOOP` version of the Sound API.

Sources: [src/sound/noaudio/NoAudioSoundManager.js:14-49](), [src/sound/noaudio/NoAudioSound.js:31-48]().

## Sound Objects

### Basic Sound Properties and Methods

Each sound instance inherits from `BaseSound` and provides:

| Property/Method | Description |
|-----------------|-------------|
| `isPlaying` | Read-only boolean indicating active playback [src/sound/BaseSound.js:61-69](). |
| `isPaused` | Read-only boolean indicating a paused state [src/sound/BaseSound.js:71-80](). |
| `duration` | Current marker or total sound duration in seconds [src/sound/BaseSound.js:95-104](). |
| `play()` | Starts playback, optionally with a marker or config [src/sound/BaseSound.js:297-341](). |
| `pause()` | Pauses the sound and emits `PAUSE` event [src/sound/BaseSound.js:353-376](). |
| `stop()` | Stops playback and resets position [src/sound/BaseSound.js:389-410](). |
| `addMarker()` | Defines a sub-section of the audio for playback [src/sound/BaseSound.js:186-230](). |

### Sound Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Added: Manager.add(key)
    Added --> Playing: play()
    Playing --> Paused: pause()
    Paused --> Playing: resume()
    Playing --> Stopped: stop()
    Playing --> Finished: End of file/marker
    Finished --> Playing: play()
    Stopped --> Playing: play()
    Finished --> [*]: destroy()
```

Sources: [src/sound/BaseSound.js:297-410](), [src/sound/html5/HTML5AudioSound.js:125-182]().

## Spatial Audio

Web Audio sounds support 3D spatialization. This is configured via `SpatialSoundConfig` which includes properties like `panningModel`, `distanceModel`, and `rolloffFactor`. Sounds can also be set to automatically `follow` a Game Object's position.

```mermaid
flowchart LR
    subgraph "Spatial Audio Graph"
        Source["AudioBufferSourceNode"] --> Mute["Mute GainNode"]
        Mute --> Vol["Volume GainNode"]
        Vol --> Spatial["PannerNode (3D)"]
        Spatial --> Stereo["StereoPannerNode"]
        Stereo --> Master["Master Nodes"]
    end
```

Sources: [src/sound/webaudio/WebAudioSound.js:211-229](), [src/sound/typedefs/SpatialSoundConfig.js:1-24]().

## Mobile Audio Handling

Phaser includes internal mechanisms to handle "Locked" audio states common on mobile browsers (where audio cannot play without a user gesture).

- **Lock Detection**: Managers check `context.state` (Web Audio) or `ontouchstart` presence (HTML5) [src/sound/webaudio/WebAudioSoundManager.js:89](), [src/sound/html5/HTML5AudioSoundManager.js:100]().
- **Unlock Logic**: Listens for `touchend` or `click` to resume the `AudioContext` or play a silent buffer [src/sound/webaudio/WebAudioSoundManager.js:339-380](), [src/sound/html5/HTML5AudioSoundManager.js:163-212]().

Sources: [src/sound/BaseSoundManager.js:133-155](), [src/sound/webaudio/WebAudioSoundManager.js:89-106]().

---

