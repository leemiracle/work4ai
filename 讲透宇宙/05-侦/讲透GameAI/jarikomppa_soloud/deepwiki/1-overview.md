<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_internal.h
- soloud.png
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



This document provides a comprehensive overview of the SoLoud audio engine architecture, its core components, and how they work together to provide audio functionality. SoLoud is a portable C/C++ audio engine designed for games and applications, offering easy-to-use APIs for playing sounds, applying effects, and managing complex audio scenarios.

For detailed information about building and integrating SoLoud, see [Getting Started](#2). For specific audio processing techniques and filters, see [Audio Processing](#5). For platform-specific implementation details, see [Platform Support](#6).

## Engine Purpose and Design Philosophy

SoLoud is designed as a comprehensive audio solution that abstracts platform complexities while providing powerful features for game and application audio. The engine follows a modular architecture where audio sources, processing effects, and output backends can be mixed and matched according to application needs.

**Sources:** [README.md:1-12](), [include/soloud.h:1-25]()

## Core Architecture Components

The SoLoud engine is built around several key subsystems that work together to process and output audio:

```mermaid
graph TD
    subgraph "Application Layer"
        APP["Application Code"]
        BINDINGS["Language Bindings<br/>(Python, C#, D, etc.)"]
    end
    
    subgraph "SoLoud Engine Core"
        SOLOUD["Soloud Class<br/>Main Engine Controller"]
        VOICES["Voice Management<br/>mVoice[] Array"]
        MIXER["Audio Mixer<br/>mix_internal()"]
        HANDLES["Handle System<br/>mPlayIndex"]
    end
    
    subgraph "Audio Sources"
        AUDIOSRC["AudioSource<br/>Base Class"]
        AUDIOINSTANCE["AudioSourceInstance<br/>Runtime Instances"]
        SOURCES["Concrete Sources<br/>(Wav, Speech, Synth)"]
    end
    
    subgraph "Processing Pipeline"
        FILTERS["Filter System<br/>mFilter[]"]
        THREED["3D Audio<br/>m3dData[]"]
        BUS["Bus System<br/>Audio Routing"]
        RESAMPLE["Resampling<br/>mResampleData"]
    end
    
    subgraph "Output Backends"
        BACKENDS["Audio Backends<br/>(SDL, OpenAL, WASAPI)"]
        MUTEX["Thread Safety<br/>mAudioThreadMutex"]
    end
    
    APP --> SOLOUD
    BINDINGS --> SOLOUD
    SOLOUD --> VOICES
    SOLOUD --> MIXER
    SOLOUD --> HANDLES
    
    AUDIOSRC --> AUDIOINSTANCE
    SOURCES --> AUDIOSRC
    AUDIOINSTANCE --> MIXER
    
    MIXER --> FILTERS
    MIXER --> THREED
    MIXER --> BUS
    MIXER --> RESAMPLE
    
    MIXER --> BACKENDS
    BACKENDS --> MUTEX
```

**Sources:** [include/soloud.h:156-593](), [src/core/soloud.cpp:99-173]()

## Main Engine Class: Soloud

The `Soloud` class serves as the primary interface and controller for the entire audio engine. It manages voice allocation, audio processing, and backend communication.

### Key Responsibilities

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| Voice Management | Track active audio instances | `mVoice[VOICE_COUNT]` |
| Handle System | Unique identifiers for audio instances | `mPlayIndex`, `getHandleFromVoice_internal()` |
| Audio Threading | Thread-safe operations | `mAudioThreadMutex` |
| Global State | Volume, sample rate, channel configuration | `mGlobalVolume`, `mSamplerate`, `mChannels` |

**Sources:** [include/soloud.h:505-592](), [src/core/soloud.cpp:99-190]()

## Audio Source System

The audio source system uses a factory pattern where `AudioSource` classes create `AudioSourceInstance` objects for actual playback:

```mermaid
graph LR
    subgraph "Source Definition"
        AS["AudioSource<br/>mBaseSamplerate<br/>mChannels<br/>mFlags"]
        FILTERS["mFilter[]<br/>Per-source effects"]
        CONFIG["Configuration<br/>mLoopPoint<br/>mVolume"]
    end
    
    subgraph "Runtime Instance"
        ASI["AudioSourceInstance<br/>mPlayIndex<br/>mStreamTime<br/>mCurrentChannelVolume[]"]
        FADERS["Fader Objects<br/>mVolumeFader<br/>mPanFader"]
        STATE["Runtime State<br/>mFlags<br/>mOverallVolume"]
    end
    
    subgraph "Processing"
        GETAUDIO["getAudio()<br/>Generate samples"]
        SEEK["seek()<br/>Stream positioning"]
        HASENDED["hasEnded()<br/>Completion check"]
    end
    
    AS --> ASI
    FILTERS --> ASI
    CONFIG --> ASI
    
    ASI --> FADERS
    ASI --> STATE
    ASI --> GETAUDIO
    ASI --> SEEK
    ASI --> HASENDED
```

**Sources:** [include/soloud_audiosource.h:205-318](), [src/core/soloud_audiosource.cpp:68-151]()

## Voice Management and Handle System

SoLoud manages concurrent audio playback through a voice system where each playing sound occupies a voice slot:

### Voice Allocation Process

```mermaid
flowchart TD
    PLAY["play() called"]
    CREATE["AudioSource::createInstance()"]
    FINDVOICE["findFreeVoice_internal()"]
    
    CHECKFREE{"Free voice<br/>available?"}
    ALLOCNEW["Use free slot"]
    FINDOLDEST["Find oldest<br/>unprotected voice"]
    STOP["stopVoice_internal()"]
    
    ASSIGN["Assign to mVoice[ch]"]
    HANDLE["Generate handle<br/>(voice + playIndex)"]
    RETURN["Return handle to user"]
    
    PLAY --> CREATE
    CREATE --> FINDVOICE
    FINDVOICE --> CHECKFREE
    
    CHECKFREE -->|Yes| ALLOCNEW
    CHECKFREE -->|No| FINDOLDEST
    FINDOLDEST --> STOP
    STOP --> ALLOCNEW
    
    ALLOCNEW --> ASSIGN
    ASSIGN --> HANDLE
    HANDLE --> RETURN
```

**Sources:** [src/core/soloud_core_getters.cpp:309-338](), [src/core/soloud_core_basicops.cpp:32-110]()

## Audio Processing Pipeline

The engine processes audio through a multi-stage pipeline that handles resampling, effects, 3D positioning, and mixing:

```mermaid
flowchart LR
    subgraph "Source Stage"
        SRC["AudioSourceInstance<br/>getAudio()"]
        SRCDATA["Raw audio samples"]
    end
    
    subgraph "Resampling Stage"
        RESAMPLE["Sample Rate Conversion<br/>mResampler<br/>RESAMPLER_LINEAR"]
        SCRATCH["mScratch buffer<br/>Temporary storage"]
    end
    
    subgraph "Effects Stage"
        VOICEFILTERS["Voice Filters<br/>mFilter[]"]
        THREEDPROC["3D Processing<br/>update3dVoices_internal()"]
        PANEXPAND["Pan & Expand<br/>panAndExpand()"]
    end
    
    subgraph "Mixing Stage"
        BUSMIX["Bus Mixing<br/>mixBus_internal()"]
        GLOBALMIX["Global Mix<br/>mix_internal()"]
        GLOBALFILTERS["Global Filters<br/>mFilterInstance[]"]
    end
    
    subgraph "Output Stage"
        CLIP["Clipping<br/>clip_internal()"]
        BACKEND["Audio Backend<br/>Platform output"]
    end
    
    SRC --> SRCDATA
    SRCDATA --> RESAMPLE
    RESAMPLE --> SCRATCH
    SCRATCH --> VOICEFILTERS
    VOICEFILTERS --> THREEDPROC
    THREEDPROC --> PANEXPAND
    PANEXPAND --> BUSMIX
    BUSMIX --> GLOBALMIX
    GLOBALMIX --> GLOBALFILTERS
    GLOBALFILTERS --> CLIP
    CLIP --> BACKEND
```

**Sources:** [src/core/soloud.cpp:1053-1401](), [src/core/soloud.cpp:770-937]()

## 3D Audio System

SoLoud provides comprehensive 3D audio processing with position-based attenuation, doppler effects, and speaker positioning:

### 3D Audio Data Flow

```mermaid
graph TD
    subgraph "Listener State"
        LISTENERPOS["m3dPosition[]<br/>m3dAt[]<br/>m3dUp[]"]
        LISTENEVEL["m3dVelocity[]"]
        SOUNDSPEED["m3dSoundSpeed"]
    end
    
    subgraph "Source State"
        SOURCEPOS["m3dPosition[]<br/>per voice"]
        SOURCEVEL["m3dVelocity[]<br/>per voice"]
        ATTENUATION["m3dAttenuationModel<br/>m3dMinDistance<br/>m3dMaxDistance"]
    end
    
    subgraph "Processing"
        DISTANCE["Distance Calculation"]
        ATTEN["Attenuation Calculation<br/>attenuateInvDistance()"]
        DOPPLER["Doppler Calculation<br/>doppler()"]
        PANNING["3D Panning<br/>Speaker positioning"]
    end
    
    subgraph "Output"
        CHANNELVOL["mChannelVolume[]<br/>Per-speaker volumes"]
        DOPPLERVAL["mDopplerValue<br/>Pitch scaling"]
    end
    
    LISTENERPOS --> DISTANCE
    LISTENEVEL --> DOPPLER
    SOUNDSPEED --> DOPPLER
    
    SOURCEPOS --> DISTANCE
    SOURCEVEL --> DOPPLER
    ATTENUATION --> ATTEN
    
    DISTANCE --> ATTEN
    DISTANCE --> DOPPLER
    DISTANCE --> PANNING
    
    ATTEN --> CHANNELVOL
    DOPPLER --> DOPPLERVAL
    PANNING --> CHANNELVOL
```

**Sources:** [src/core/soloud_core_3d.cpp:177-302](), [include/soloud_audiosource.h:51-99]()

## Backend System

SoLoud supports multiple audio backends through a unified interface, allowing the engine to work across different platforms:

### Supported Backend Types

| Backend Category | Implementations | Use Case |
|------------------|-----------------|----------|
| Cross-Platform | `SDL1`, `SDL2`, `OpenAL`, `PortAudio` | General purpose |
| Windows | `WASAPI`, `XAudio2`, `WinMM` | Windows-specific optimization |
| Unix/Linux | `ALSA`, `OSS`, `JACK` | Linux audio systems |
| Mobile | `OpenSL ES` (Android), `CoreAudio` (iOS) | Mobile platforms |
| Special | `NULLDRIVER`, `NOSOUND` | Testing and headless |

The backend initialization follows a fallback pattern defined in `Soloud::init()`:

**Sources:** [src/core/soloud.cpp:207-572](), [include/soloud_internal.h:32-84]()

## Thread Safety and Synchronization

SoLoud employs a mutex-based approach to ensure thread safety between the audio thread and application threads:

```mermaid
graph LR
    subgraph "Application Thread"
        APPTHREAD["User API Calls<br/>play(), stop(), setVolume()"]
        LOCK["lockAudioMutex_internal()"]
        MODIFY["Modify engine state"]
        UNLOCK["unlockAudioMutex_internal()"]
    end
    
    subgraph "Audio Thread"
        AUDIOTHREAD["mix_internal()<br/>Backend callback"]
        AUDIOLOCK["Check mInsideAudioThreadMutex"]
        PROCESS["Process audio samples"]
    end
    
    subgraph "Synchronization"
        MUTEX["mAudioThreadMutex<br/>Thread::createMutex()"]
        FLAG["mInsideAudioThreadMutex<br/>Debug flag"]
    end
    
    APPTHREAD --> LOCK
    LOCK --> MUTEX
    MUTEX --> MODIFY
    MODIFY --> UNLOCK
    UNLOCK --> MUTEX
    
    AUDIOTHREAD --> AUDIOLOCK
    AUDIOLOCK --> FLAG
    FLAG --> PROCESS
```

**Sources:** [include/soloud.h:162-165](), [src/core/soloud.cpp:194-205]()

## Configuration and Limits

SoLoud uses compile-time constants and runtime configuration to define system limits:

| Configuration | Default Value | Purpose |
|---------------|---------------|---------|
| `VOICE_COUNT` | 1024 | Maximum concurrent voices |
| `MAX_CHANNELS` | 8 | Maximum output channels (7.1) |
| `FILTERS_PER_STREAM` | 8 | Maximum filters per audio stream |
| `SAMPLE_GRANULARITY` | 512 | Processing block size |

**Sources:** [include/soloud.h:82-99](), [src/core/soloud.cpp:591-703]()

---

