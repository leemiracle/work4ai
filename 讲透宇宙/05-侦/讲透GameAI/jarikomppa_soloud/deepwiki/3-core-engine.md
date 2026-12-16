<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 3 Core Engine · fetched 2026-11-12 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_internal.h
- src/core/soloud.cpp
- src/core/soloud_audiosource.cpp
- src/core/soloud_bus.cpp
- src/core/soloud_core_3d.cpp
- src/core/soloud_core_basicops.cpp
- src/core/soloud_core_getters.cpp
- src/core/soloud_core_setters.cpp
- src/core/soloud_core_voicegroup.cpp
- src/core/soloud_core_voiceops.cpp

</details>



The Core Engine is the central component of SoLoud that handles audio mixing, voice management, and the fundamental audio processing pipeline. It provides the main `Soloud` class that applications interact with, manages active audio instances (voices), and coordinates between audio sources and platform-specific audio backends.

For information about specific audio sources and their implementations, see [Audio Sources](#4). For details about platform-specific audio backends, see [Platform Support](#6). For audio processing effects and filters, see [Audio Processing](#5).

## Engine Architecture

The Core Engine is built around the main `Soloud` class, which acts as the central coordinator for all audio operations. The engine manages multiple concurrent audio streams (voices), routes them through an optional bus system, and outputs the final mixed audio to the platform-specific backend.

### Core Engine Components

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Core Engine (Soloud Class)"
        ENGINE["Soloud Engine<br/>src/core/soloud.cpp"]
        VOICES["Voice Manager<br/>mVoice[VOICE_COUNT]"]
        MIXER["Audio Mixer<br/>mix_internal()"]
        HANDLES["Handle System<br/>Voice Handles"]
    end
    
    subgraph "Audio Sources"
        SOURCES["AudioSource Classes<br/>createInstance()"]
        INSTANCES["AudioSourceInstance<br/>getAudio()"]
    end
    
    subgraph "Processing Systems"
        AUDIO3D["3D Audio System<br/>update3dVoices_internal()"]
        FILTERS["Filter System<br/>mFilter[]"]
        BUSES["Bus System<br/>mixBus_internal()"]
    end
    
    subgraph "Platform Integration"
        BACKENDS["Audio Backends<br/>Platform-specific"]
        MUTEX["Thread Safety<br/>mAudioThreadMutex"]
    end
    
    APP --> ENGINE
    ENGINE --> VOICES
    ENGINE --> MIXER
    ENGINE --> HANDLES
    
    SOURCES --> INSTANCES
    INSTANCES --> VOICES
    
    MIXER --> AUDIO3D
    MIXER --> FILTERS
    MIXER --> BUSES
    
    ENGINE --> BACKENDS
    ENGINE --> MUTEX
```

Sources: [src/core/soloud.cpp:99-173](), [include/soloud.h:156-593]()

### Main Soloud Class Structure

The `Soloud` class contains the core state and functionality of the audio engine:

| Component | Purpose | Key Members |
|-----------|---------|-------------|
| **Voice Array** | Active audio instances | `mVoice[VOICE_COUNT]`, `mActiveVoice[]` |
| **Mixing System** | Audio processing pipeline | `mix_internal()`, `mScratch`, `mOutputScratch` |
| **3D Audio** | Spatial audio processing | `m3dData[]`, `update3dVoices_internal()` |
| **Global State** | Engine configuration | `mSamplerate`, `mChannels`, `mGlobalVolume` |
| **Thread Safety** | Mutex for audio thread | `mAudioThreadMutex`, `lockAudioMutex_internal()` |

Sources: [include/soloud.h:505-592](), [src/core/soloud.cpp:99-173]()

## Voice Management System

SoLoud uses a "voice" system to manage active audio instances. Each playing sound occupies one voice slot, and the engine can manage up to `VOICE_COUNT` (1024) concurrent voices.

### Voice Lifecycle

```mermaid
graph LR
    START["play() Called"] --> CREATE["Create AudioSourceInstance"]
    CREATE --> FIND["findFreeVoice_internal()"]
    FIND --> ASSIGN["Assign to mVoice[slot]"]
    ASSIGN --> HANDLE["Generate Handle"]
    HANDLE --> ACTIVE["Voice Active"]
    
    ACTIVE --> MIXING["mix_internal() Processing"]
    MIXING --> ACTIVE
    
    ACTIVE --> STOP1["stop() Called"]
    ACTIVE --> STOP2["Sound Ends"]
    ACTIVE --> STOP3["Voice Stolen"]
    
    STOP1 --> CLEANUP["stopVoice_internal()"]
    STOP2 --> CLEANUP
    STOP3 --> CLEANUP
    CLEANUP --> FREE["Voice Slot Free"]
```

Sources: [src/core/soloud_core_basicops.cpp:32-110](), [src/core/soloud_core_getters.cpp:309-338]()

### Handle System

SoLoud uses a handle-based system to provide stable references to voices even as they move or get reused:

```mermaid
graph TB
    subgraph "Handle Encoding"
        HANDLE["Handle (32-bit)"]
        VOICE_ID["Voice Index<br/>bits 0-11<br/>(0-4095)"]
        PLAY_IDX["Play Index<br/>bits 12-31<br/>(Uniqueness)"]
    end
    
    subgraph "Voice Management"
        VOICE_ARRAY["mVoice[VOICE_COUNT]<br/>Active instances"]
        PLAY_INDEX["mPlayIndex<br/>Global counter"]
        VALID_CHECK["isValidVoiceHandle()<br/>Validation"]
    end
    
    HANDLE --> VOICE_ID
    HANDLE --> PLAY_IDX
    
    VOICE_ID --> VOICE_ARRAY
    PLAY_IDX --> PLAY_INDEX
    VOICE_ARRAY --> VALID_CHECK
    PLAY_INDEX --> VALID_CHECK
```

Sources: [src/core/soloud_core_getters.cpp:51-77](), [include/soloud.h:542-543]()

The handle encoding allows for safe voice references:
- **Voice Index**: Direct array index into `mVoice[]`
- **Play Index**: Prevents stale handle reuse after voice recycling
- **Voice Groups**: Special handles with `0xfffff000` prefix for group operations

## Audio Source Architecture

The Core Engine defines the base architecture for all audio sources through the `AudioSource` and `AudioSourceInstance` class hierarchy.

### AudioSource and AudioSourceInstance Relationship

```mermaid
graph TD
    subgraph "Design-Time (AudioSource)"
        AS["AudioSource<br/>Configuration & Factory"]
        AS_METHODS["setVolume()<br/>setLooping()<br/>set3dAttenuation()"]
        AS_DATA["mBaseSamplerate<br/>mChannels<br/>mFlags"]
    end
    
    subgraph "Runtime (AudioSourceInstance)"
        ASI["AudioSourceInstance<br/>Playback State"]
        ASI_METHODS["getAudio()<br/>hasEnded()<br/>seek()"]
        ASI_DATA["mStreamPosition<br/>mSamplerate<br/>mCurrentChannelVolume[]"]
    end
    
    subgraph "3D Audio Data"
        ASI3D["AudioSourceInstance3dData<br/>Spatial Information"]
        ASI3D_DATA["m3dPosition[]<br/>m3dVelocity[]<br/>mChannelVolume[]"]
    end
    
    AS --> AS_METHODS
    AS --> AS_DATA
    AS --> ASI
    
    ASI --> ASI_METHODS
    ASI --> ASI_DATA
    ASI --> ASI3D
    
    ASI3D --> ASI3D_DATA
```

Sources: [include/soloud_audiosource.h:205-318](), [include/soloud_audiosource.h:101-201](), [src/core/soloud_audiosource.cpp:68-151]()

### Key AudioSource Responsibilities

| Method | Purpose |
|--------|---------|
| `createInstance()` | Factory method to create runtime instances |
| `setVolume()`, `setLooping()` | Configure default parameters |
| `set3dMinMaxDistance()` | Configure 3D audio behavior |
| `setFilter()` | Attach audio filters |

### Key AudioSourceInstance Responsibilities

| Method | Purpose |
|--------|---------|
| `getAudio()` | Generate audio samples for mixing |
| `hasEnded()` | Signal when playback is complete |
| `seek()` | Seek to specific time position |
| `init()` | Initialize from parent AudioSource |

Sources: [include/soloud_audiosource.h:191-200](), [src/core/soloud_audiosource.cpp:116-151]()

## Audio Processing Pipeline

The Core Engine implements a sophisticated audio processing pipeline that handles sample rate conversion, 3D audio, filtering, and final mixing.

### Mixing Pipeline Flow

```mermaid
graph TD
    START["Audio Sources"] --> INSTANCES["AudioSourceInstance::getAudio()"]
    
    INSTANCES --> RESAMPLE["Sample Rate Conversion<br/>resample_linear/catmullrom/point"]
    RESAMPLE --> FILTERS["Voice Filters<br/>Per-source effects"]
    
    FILTERS --> SPATIAL3D["3D Audio Processing<br/>update3dVoices_internal()"]
    SPATIAL3D --> PANNING["Stereo Panning<br/>panAndExpand()"]
    
    PANNING --> VOICE_MIX["Voice Mixing<br/>Sum all active voices"]
    VOICE_MIX --> BUS_MIX["Bus Processing<br/>mixBus_internal()"]
    
    BUS_MIX --> GLOBAL_FILTERS["Global Filters<br/>Master effects"]
    GLOBAL_FILTERS --> CLIPPING["Audio Clipping<br/>clip_internal()"]
    
    CLIPPING --> OUTPUT["Platform Backend<br/>Audio output"]
    
    subgraph "Core Processing Loop"
        MAIN_MIX["mix_internal()<br/>Main processing function"]
    end
    
    VOICE_MIX --> MAIN_MIX
    BUS_MIX --> MAIN_MIX
    GLOBAL_FILTERS --> MAIN_MIX
```

Sources: [src/core/soloud.cpp:1653-1900](), [src/core/soloud.cpp:1053-1386](), [src/core/soloud.cpp:770-937]()

### Sample Rate Conversion

The engine supports multiple resampling algorithms for handling different sample rates:

| Resampler | Quality | Performance | Use Case |
|-----------|---------|-------------|----------|
| `RESAMPLER_POINT` | Lowest | Fastest | Retro/pixel-perfect audio |
| `RESAMPLER_LINEAR` | Medium | Good | General purpose (default) |
| `RESAMPLER_CATMULLROM` | Highest | Slowest | High-quality audio |

Sources: [src/core/soloud.cpp:943-1050](), [include/soloud.h:222-227]()

### Channel Expansion and Panning

The `panAndExpand()` function handles conversion between different channel configurations:

```mermaid
graph LR
    subgraph "Input Channels"
        MONO["1 (Mono)"]
        STEREO["2 (Stereo)"]
        QUAD["4 (Quad)"]
        SURROUND["6/8 (Surround)"]
    end
    
    subgraph "Processing"
        PAN_EXPAND["panAndExpand()<br/>Channel mapping & panning"]
        VOLUME_RAMP["Volume ramping<br/>Avoid audio clicks"]
    end
    
    subgraph "Output Channels"
        OUT_MONO["1 (Mono)"]
        OUT_STEREO["2 (Stereo)"]
        OUT_QUAD["4 (Quad)"]
        OUT_SURROUND["6/8 (Surround)"]
    end
    
    MONO --> PAN_EXPAND
    STEREO --> PAN_EXPAND
    QUAD --> PAN_EXPAND
    SURROUND --> PAN_EXPAND
    
    PAN_EXPAND --> VOLUME_RAMP
    VOLUME_RAMP --> OUT_MONO
    VOLUME_RAMP --> OUT_STEREO
    VOLUME_RAMP --> OUT_QUAD
    VOLUME_RAMP --> OUT_SURROUND
```

Sources: [src/core/soloud.cpp:1053-1386]()

## Backend Integration

The Core Engine provides a clean interface for platform-specific audio backends through function pointers and standardized initialization routines.

### Backend Interface

```mermaid
graph TB
    subgraph "Core Engine Interface"
        SOLOUD["Soloud Class"]
        BACKEND_DATA["mBackendData<br/>Platform-specific state"]
        CLEANUP_FUNC["mBackendCleanupFunc<br/>Shutdown callback"]
        PAUSE_RESUME["mBackendPauseFunc<br/>mBackendResumeFunc"]
    end
    
    subgraph "Backend Implementations"
        SDL["SDL1/SDL2<br/>sdl1_init()"]
        WASAPI["WASAPI<br/>wasapi_init()"]
        ALSA["ALSA<br/>alsa_init()"]
        OPENAL["OpenAL<br/>openal_init()"]
        OTHERS["Other Backends<br/>Platform-specific"]
    end
    
    subgraph "Audio Data Flow"
        MIX["mix_internal()<br/>Generate samples"]
        FLOAT_OUT["mix()<br/>Float output"]
        INT16_OUT["mixSigned16()<br/>16-bit output"]
    end
    
    SOLOUD --> BACKEND_DATA
    SOLOUD --> CLEANUP_FUNC
    SOLOUD --> PAUSE_RESUME
    
    SDL --> SOLOUD
    WASAPI --> SOLOUD
    ALSA --> SOLOUD
    OPENAL --> SOLOUD
    OTHERS --> SOLOUD
    
    SOLOUD --> MIX
    MIX --> FLOAT_OUT
    MIX --> INT16_OUT
```

Sources: [src/core/soloud.cpp:207-572](), [include/soloud.h:160-171](), [include/soloud_internal.h:32-84]()

### Backend Initialization Process

The `init()` method tries backends in priority order until one succeeds:

1. **Static backends** (SDL1/SDL2 static linking)
2. **Modern backends** (WASAPI, CoreAudio)
3. **Cross-platform backends** (SDL, PortAudio, OpenAL)
4. **Legacy backends** (WinMM, OSS)
5. **Special backends** (Null, NoSound)

Each backend calls `postinit_internal()` to configure the core engine with the actual audio parameters.

Sources: [src/core/soloud.cpp:591-703]()

## Thread Safety

The Core Engine implements thread safety through a mutex system that protects shared state between the audio thread and application threads.

### Thread Safety Architecture

```mermaid
graph TB
    subgraph "Application Thread"
        APP_CALLS["Application API Calls<br/>play(), stop(), setVolume()"]
        LOCK_ACQUIRE["lockAudioMutex_internal()"]
        OPERATIONS["Modify Voice State"]
        LOCK_RELEASE["unlockAudioMutex_internal()"]
    end
    
    subgraph "Audio Thread"
        AUDIO_CALLBACK["Audio Backend Callback"]
        AUDIO_LOCK["Audio Thread Mutex"]
        MIX_PROCESS["mix_internal()<br/>Audio processing"]
        VOICE_PROCESS["Voice Management"]
    end
    
    subgraph "Shared State"
        VOICE_ARRAY["mVoice[]<br/>Active voices"]
        GLOBAL_STATE["Global parameters<br/>Volume, filters, etc."]
        VOICE_FLAGS["Voice flags<br/>Pause, protection, etc."]
    end
    
    APP_CALLS --> LOCK_ACQUIRE
    LOCK_ACQUIRE --> OPERATIONS
    OPERATIONS --> VOICE_ARRAY
    OPERATIONS --> GLOBAL_STATE
    OPERATIONS --> VOICE_FLAGS
    OPERATIONS --> LOCK_RELEASE
    
    AUDIO_CALLBACK --> AUDIO_LOCK
    AUDIO_LOCK --> MIX_PROCESS
    MIX_PROCESS --> VOICE_PROCESS
    VOICE_PROCESS --> VOICE_ARRAY
    VOICE_PROCESS --> GLOBAL_STATE
    VOICE_PROCESS --> VOICE_FLAGS
```

Sources: [include/soloud.h:162-165](), [src/core/soloud.cpp:194-205]()

The `FOR_ALL_VOICES_PRE` and `FOR_ALL_VOICES_POST` macros provide standardized mutex handling for operations that affect multiple voices or voice groups.

Sources: [include/soloud_internal.h:93-109]()

---

