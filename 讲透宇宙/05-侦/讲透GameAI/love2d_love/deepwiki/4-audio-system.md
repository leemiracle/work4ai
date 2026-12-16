<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 4 Audio System · fetched 2026-11-12 -->

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/audio/Audio.h
- src/modules/audio/Source.cpp
- src/modules/audio/Source.h
- src/modules/audio/null/Audio.cpp
- src/modules/audio/null/Audio.h
- src/modules/audio/null/Source.cpp
- src/modules/audio/null/Source.h
- src/modules/audio/openal/Audio.cpp
- src/modules/audio/openal/Audio.h
- src/modules/audio/openal/Pool.cpp
- src/modules/audio/openal/Pool.h
- src/modules/audio/openal/Source.cpp
- src/modules/audio/openal/Source.h
- src/modules/audio/wrap_Audio.cpp
- src/modules/audio/wrap_Source.cpp
- src/modules/audio/wrap_Source.h

</details>



The Audio System in LÖVE provides functionality for playing sounds, managing audio sources, applying effects, and controlling spatial audio characteristics. This system is built upon OpenAL, a cross-platform 3D audio API, which enables advanced features like positional audio and real-time effects processing.

## Architecture Overview

The Audio System is organized around a few key components that work together to provide audio capabilities.

```mermaid
graph TD
    subgraph "Audio Core Components"
        AM["Audio Module"] --> SRC["Source Management"]
        AM --> GLOB["Global Audio Settings"]
        AM --> EFX["Effects System"]
        AM --> REC["Recording Devices"]
        
        SRC --> STATIC["Static Sources"]
        SRC --> STREAM["Stream Sources"]
        SRC --> QUEUE["Queue Sources"]
        
        POOL["Source Pool"] <--> SRC
    end
    
    subgraph "Backend"
        OPENAL["OpenAL"]
    end
    
    subgraph "Hardware"
        AUDIO_OUT["Audio Output"]
        AUDIO_IN["Audio Input"]
    end
    
    AM <--> OPENAL
    OPENAL --> AUDIO_OUT
    AUDIO_IN --> REC
```

Sources: [src/modules/audio/openal/Audio.h](), [src/modules/audio/Audio.h]()

## Audio Module

The Audio module (`love.audio`) serves as the main interface for audio functionality. It provides methods for creating sound sources, controlling global audio properties, managing playback, and configuring spatial audio.

Key responsibilities:
- Creating audio sources from sound data or decoders
- Playing, pausing, and stopping sources
- Setting global volume
- Configuring the listener's position, orientation, and velocity
- Managing audio effects
- Accessing recording devices

```mermaid
classDiagram
    class Audio {
        +newSource(decoder|soundData) Source
        +newQueueableSource(sampleRate, bitDepth, channels, buffers) Source
        +play(source|sources) bool
        +stop(source|sources)
        +pause(source|sources)
        +setVolume(volume)
        +getVolume() float
        +setPosition(x, y, z)
        +getPosition() (x, y, z)
        +setOrientation(forwardX, forwardY, forwardZ, upX, upY, upZ)
        +getOrientation() (forward, up)
        +setVelocity(x, y, z)
        +getVelocity() (x, y, z)
        +setDistanceModel(model)
        +getDistanceModel() string
        +getRecordingDevices() table
        +setEffect(name, parameters) bool
        +getEffect(name) table
        +getActiveEffects() table
        +getMaxSceneEffects() int
        +getMaxSourceEffects() int
        +isEffectsSupported() bool
    }
```

Sources: [src/modules/audio/openal/Audio.cpp](), [src/modules/audio/wrap_Audio.cpp]()

## Audio Sources

Sources are objects that represent a playable sound. LÖVE provides three types of sources:

1. **Static Sources**: The entire sound is loaded into memory at once. Ideal for short sounds like effects.
2. **Stream Sources**: Sound data is loaded in chunks as needed. Ideal for longer sounds like music.
3. **Queue Sources**: Custom audio data can be dynamically queued. Useful for procedural audio.

### Source Properties and Methods

```mermaid
classDiagram
    class Source {
        +clone() Source
        +play() bool
        +stop()
        +pause()
        +isPlaying() bool
        +isFinished() bool
        +setPitch(pitch)
        +getPitch() float
        +setVolume(volume)
        +getVolume() float
        +seek(offset, unit)
        +tell(unit) float
        +getDuration(unit) float
        +setPosition(x, y, z)
        +getPosition() (x, y, z)
        +setVelocity(x, y, z)
        +getVelocity() (x, y, z)
        +setDirection(x, y, z)
        +getDirection() (x, y, z)
        +setCone(innerAngle, outerAngle, outerVolume, outerHighGain)
        +getCone() (innerAngle, outerAngle, outerVolume, outerHighGain)
        +setRelative(enable)
        +isRelative() bool
        +setLooping(enable)
        +isLooping() bool
        +setFilter(parameters) bool
        +getFilter() table
        +setEffect(name, parameters) bool
        +getEffect(name) (bool, table)
        +getActiveEffects() table
        +getFreeBufferCount() int
        +queue(data, length, sampleRate, bitDepth, channels) bool
        +getType() string
    }
```

Sources: [src/modules/audio/Source.h](), [src/modules/audio/openal/Source.h](), [src/modules/audio/wrap_Source.cpp]()

### Source Implementation

Each Source is implemented with the following internal structure:

```mermaid
classDiagram
    class Source {
        -sourceType: Type
        -pool: Pool
        -valid: bool
        -staticBuffer: StaticDataBuffer
        -pitch: float
        -volume: float
        -position: float[3]
        -velocity: float[3]
        -direction: float[3]
        -relative: bool
        -looping: bool
        -sampleRate: int
        -channels: int
        -bitDepth: int
        -decoder: Decoder
        -effectmap: Map
        -slotlist: Stack
        
        +prepareAtomic()
        +teardownAtomic()
        +playAtomic()
        +stopAtomic()
        +pauseAtomic()
        +resumeAtomic()
        +streamAtomic()
    }
    
    class StaticDataBuffer {
        -buffer: ALuint
        -size: ALsizei
    }
    
    Source --> StaticDataBuffer : uses
```

Sources: [src/modules/audio/openal/Source.cpp]()

## Source Pool Management

The Source Pool manages a limited set of OpenAL hardware audio sources. When a LÖVE Source is played, it requests an OpenAL source from the Pool. This system allows more LÖVE Sources to exist than the hardware can simultaneously play.

```mermaid
classDiagram
    class Pool {
        -sources: ALuint[MAX_SOURCES]
        -available: Queue~ALuint~
        -playing: Map~Source*, ALuint~
        -mutex: MutexRef
        -totalSources: int
        
        +isAvailable() bool
        +isPlaying(Source*) bool
        +update()
        +getActiveSourceCount() int
        +getMaxSources() int
        +assignSource(Source*, ALuint&, char&) bool
        +releaseSource(Source*, bool) bool
        +findSource(Source*, ALuint&) bool
        +getPlayingSources() Vector~Source*~
    }
    
    class PoolThread {
        -pool: Pool*
        -finish: bool
        -mutex: MutexRef
        
        +threadFunction()
        +setFinish()
    }
    
    class Audio {
        -pool: Pool*
        -poolThread: PoolThread*
    }
    
    Audio --> Pool : owns
    Audio --> PoolThread : owns
    PoolThread --> Pool : updates
```

Sources: [src/modules/audio/openal/Pool.cpp](), [src/modules/audio/openal/Audio.cpp]()

## Audio Playback Flow

The sequence for playing an audio source involves several components working together:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant AudioModule as "Audio Module"
    participant SourceObj as "Source"
    participant PoolObj as "Pool"
    participant OpenAL as "OpenAL"
    
    Game->>AudioModule: play(source)
    AudioModule->>SourceObj: play()
    SourceObj->>PoolObj: assignSource()
    alt Source Available
        PoolObj-->>SourceObj: AlSource ID
        SourceObj->>SourceObj: prepareAtomic()
        SourceObj->>OpenAL: alSourcePlay()
        OpenAL-->>SourceObj: Success
        SourceObj-->>AudioModule: Success
        AudioModule-->>Game: true
    else No Source Available
        PoolObj-->>SourceObj: Failure
        SourceObj-->>AudioModule: Failure
        AudioModule-->>Game: false
    end
```

Sources: [src/modules/audio/openal/Source.cpp:326-353](), [src/modules/audio/wrap_Audio.cpp:153-166]()

## Spatial Audio

The Audio System supports 3D spatial audio through OpenAL. This allows you to position sounds in a virtual 3D space and have them attenuate and shift based on the listener's position.

### Components of Spatial Audio

```mermaid
graph TD
    subgraph "Listener Properties"
        LP["Listener Position"] -- "AL_POSITION" --> OPENAL
        LO["Listener Orientation"] -- "AL_ORIENTATION" --> OPENAL
        LV["Listener Velocity"] -- "AL_VELOCITY" --> OPENAL
    end
    
    subgraph "Source Properties"
        SP["Source Position"] -- "AL_POSITION" --> OPENAL
        SV["Source Velocity"] -- "AL_VELOCITY" --> OPENAL
        SD["Source Direction"] -- "AL_DIRECTION" --> OPENAL
        SC["Source Cone"] -- "AL_CONE_*" --> OPENAL
        SRD["Reference Distance"] -- "AL_REFERENCE_DISTANCE" --> OPENAL
        SRF["Rolloff Factor"] -- "AL_ROLLOFF_FACTOR" --> OPENAL
        SMD["Max Distance"] -- "AL_MAX_DISTANCE" --> OPENAL
    end
    
    subgraph "Distance Models"
        DM["Distance Model"] -- "alDistanceModel()" --> OPENAL
        DM_NONE["None"]
        DM_INV["Inverse"]
        DM_INV_CLAMP["Inverse Clamped"]
        DM_LIN["Linear"]
        DM_LIN_CLAMP["Linear Clamped"]
        DM_EXP["Exponent"]
        DM_EXP_CLAMP["Exponent Clamped"]
        
        DM --> DM_NONE
        DM --> DM_INV
        DM --> DM_INV_CLAMP
        DM --> DM_LIN
        DM --> DM_LIN_CLAMP
        DM --> DM_EXP
        DM --> DM_EXP_CLAMP
    end
    
    OPENAL["OpenAL Spatial Processing"]
```

Sources: [src/modules/audio/openal/Audio.cpp:411-522](), [src/modules/audio/openal/Source.cpp:649-746]()

## Effects System

LÖVE's Audio System supports effects through OpenAL's EFX extension. These effects can transform sounds in various ways (reverb, echo, filters, etc.).

```mermaid
graph TD
    subgraph "Global Effects"
        GE["Audio:setEffect()"] --> EFX
    end
    
    subgraph "Source Effects"
        SE["Source:setEffect()"] --> EFX
    end
    
    subgraph "Filters"
        SF["Source:setFilter()"] --> EFX
    end
    
    EFX["OpenAL EFX Processing"]
    
    subgraph "Effect Types"
        REVERB["Reverb"]
        ECHO["Echo"]
        DISTORT["Distortion"]
        FILTER_LP["Lowpass Filter"]
        FILTER_HP["Highpass Filter"]
        FILTER_BP["Bandpass Filter"]
    end
    
    EFX --> REVERB
    EFX --> ECHO
    EFX --> DISTORT
    EFX --> FILTER_LP
    EFX --> FILTER_HP
    EFX --> FILTER_BP
```

Sources: [src/modules/audio/openal/Audio.cpp:602-646](), [src/modules/audio/openal/Source.cpp:1344-1521]()

## Recording System

The Audio System provides the ability to capture audio from recording devices like microphones.

```mermaid
graph TD
    ARD["Audio:getRecordingDevices()"] --> RD["RecordingDevice[]"]
    
    RD --> RStart["RecordingDevice:start()"]
    RD --> RStop["RecordingDevice:stop()"]
    RD --> RData["RecordingDevice:getData()"]
    
    RData --> SD["SoundData"]
    SD --> NS["Audio:newSource()"]
```

Sources: [src/modules/audio/openal/Audio.cpp:524-601]()

## Implementation Details

### Audio Module Initialization

When the Audio module is initialized, it:
1. Opens an OpenAL device
2. Creates an OpenAL context
3. Initializes EFX if supported
4. Creates a source pool
5. Starts a pool update thread

Sources: [src/modules/audio/openal/Audio.cpp:108-222]()

### Source Creation

Sources can be created in three ways:
1. From a SoundData object (static source)
2. From a Decoder object (stream source)
3. With explicit parameters (queue source)

Sources: [src/modules/audio/openal/Source.cpp:121-217]()

### Source Playback

When a source is played:
1. It requests an OpenAL source from the pool
2. It prepares the source (setting properties, queueing buffers)
3. It calls `alSourcePlay` to start playback
4. For streaming sources, it continuously updates buffers as needed

Sources: [src/modules/audio/openal/Source.cpp:326-353](), [src/modules/audio/openal/Source.cpp:382-465]()

## Platform Support

The Audio System is designed to work across multiple platforms. It includes fallback mechanisms, such as the Null Audio implementation, which is used when OpenAL is not available or audio is disabled.

Sources: [src/modules/audio/null/Audio.cpp](), [src/modules/audio/null/Source.cpp](), [src/modules/audio/wrap_Audio.cpp:640-674]()

---

