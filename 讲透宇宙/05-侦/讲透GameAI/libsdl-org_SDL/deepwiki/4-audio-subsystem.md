<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 4 Audio Subsystem · fetched 2026-11-12 -->

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_audio.h
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- test/loopwave.c

</details>



## Overview

The Audio Subsystem provides SDL3's audio playback and recording capabilities through a three-tier architecture that separates hardware representation from application-level audio contexts. This design allows multiple independent audio streams to coexist on the same physical device while maintaining clean isolation between different parts of an application.

**Key Features:**
- Playback and recording support through a unified API.
- Multiple logical devices per physical device ([include/SDL3/SDL_audio.h:47-69]()).
- Automatic format conversion and resampling via `SDL_AudioStream` ([include/SDL3/SDL_audio.h:27-33]()).
- Hotplug detection and automatic default device migration ([include/SDL3/SDL_audio.h:62-69]()).
- Platform-specific drivers including WASAPI, PulseAudio, PipeWire, CoreAudio, and AAudio ([src/audio/SDL_audio.c:28-105]()).

**Child Pages:**
- **[Audio Device Management](#4.1)**: Physical and logical device lifecycle, enumeration, hotplug handling, and the "zombie" device mechanism.
- **[Audio Streams and Format Conversion](#4.2)**: `SDL_AudioStream` architecture, format conversion pipeline, resampling, and channel mapping.
- **[Audio Thread Architecture](#4.3)**: Threading model, mixing logic, buffer management, and thread synchronization.
- **[Audio Drivers and Platform Support](#4.4)**: Driver implementations, backend selection, and platform-specific behavior for PulseAudio, WASAPI, etc.

**Sources:** [src/audio/SDL_audio.c:1-105](), [include/SDL3/SDL_audio.h:22-126]()

## Audio Format Reference

### SDL_AudioSpec

`SDL_AudioSpec` ([include/SDL3/SDL_audio.h:417-422]()) is the universal audio description struct passed to nearly every audio API:

| Field | Type | Description |
|-------|------|-------------|
| `format` | `SDL_AudioFormat` | Sample encoding, size, and endianness |
| `channels` | `int` | Number of interleaved channels (1–8) |
| `freq` | `int` | Sample rate: sample frames per second |

The macro `SDL_AUDIO_FRAMESIZE(spec)` computes the byte size of one sample frame as `(bits/8) * channels`.

### SDL_AudioFormat

`SDL_AudioFormat` is a `Uint16` bitmask ([include/SDL3/SDL_audio.h:144-251]()). Bit layout:

| Bits | Mask Constant | Meaning |
|------|---------------|---------|
| 0–7 | `SDL_AUDIO_MASK_BITSIZE` | Sample size in bits (e.g. 8, 16, 32) |
| 8 | `SDL_AUDIO_MASK_FLOAT` | 1 = IEEE 754 float, 0 = integer |
| 12 | `SDL_AUDIO_MASK_BIG_ENDIAN` | 1 = big-endian byte order |
| 15 | `SDL_AUDIO_MASK_SIGNED` | 1 = signed, 0 = unsigned |

Defined format constants include `SDL_AUDIO_S16LE`, `SDL_AUDIO_F32LE`, and others ([include/SDL3/SDL_audio.h:185-236]()).

### Default Audio Specs

When no spec is provided, SDL falls back to these defaults (defined in [src/audio/SDL_sysaudio.h:41-47]()):

| Parameter | Playback Default | Recording Default |
|-----------|-----------------|-------------------|
| `format` | `SDL_AUDIO_S16` | `SDL_AUDIO_S16` |
| `channels` | 2 (stereo) | 1 (mono) |
| `freq` | 44100 Hz | 44100 Hz |

### Channel Layouts

PCM data is interleaved. SDL defines standard channel orderings for 1–8 channels ([include/SDL3/SDL_audio.h:91-119]()):

| Channels | In-memory order |
|----------|----------------|
| 1 (mono) | FRONT |
| 2 (stereo) | FL, FR |
| 6 (5.1) | FL, FR, FC, LFE, BL, BR |
| 8 (7.1) | FL, FR, FC, LFE, BL, BR, SL, SR |

Custom orderings can be applied per-stream via channel maps. SDL swizzles channels internally using `SwizzleAudio()` ([src/audio/SDL_audiocvt.c:153-223]()).

**Sources:** [include/SDL3/SDL_audio.h:144-426](), [src/audio/SDL_sysaudio.h:40-49](), [src/audio/SDL_audiocvt.c:102-223]()

## Three-Tier Architecture

SDL3's audio system is built around three core concepts:

**Three-Tier Object Relationships**

```mermaid
graph TB
    subgraph "current_audio [SDL_AudioDriver]"
        PHD["device_hash_physical<br/>[SDL_HashTable]"]
        LHD["device_hash_logical<br/>[SDL_HashTable]"]
    end

    subgraph "SDL_AudioDevice (Physical hardware endpoint)"
        PHYS["instance_id: SDL_AudioDeviceID<br/>name: char*<br/>spec: SDL_AudioSpec<br/>recording: bool<br/>thread: SDL_Thread*<br/>hidden: SDL_PrivateAudioData*"]
    end

    subgraph "SDL_LogicalAudioDevice (App context)"
        LOG1["instance_id: SDL_AudioDeviceID<br/>physical_device: ptr<br/>gain: float<br/>paused: SDL_AtomicInt"]
        LOG2["instance_id: SDL_AudioDeviceID<br/>physical_device: ptr<br/>gain: float"]
    end

    subgraph "SDL_AudioStream (Data interface)"
        STR1["src_spec / dst_spec: SDL_AudioSpec<br/>gain: float<br/>queue: SDL_AudioQueue*<br/>bound_device: SDL_LogicalAudioDevice*"]
        STR2["src_spec / dst_spec: SDL_AudioSpec<br/>queue: SDL_AudioQueue*"]
    end

    PHD -.->|"maps SDL_AudioDeviceID"| PHYS
    LHD -.->|"maps SDL_AudioDeviceID"| LOG1
    PHYS -->|"logical_devices list"| LOG1
    PHYS -->|"logical_devices list"| LOG2
    LOG1 -->|"bound_streams list"| STR1
    LOG2 -->|"bound_streams list"| STR2
```

Sources: [src/audio/SDL_sysaudio.h:181-199](), [src/audio/SDL_sysaudio.h:245-277](), [src/audio/SDL_sysaudio.h:279-356](), [src/audio/SDL_sysaudio.h:203-239]()

### Physical Devices (`SDL_AudioDevice`)

Physical devices represent actual hardware endpoints. They persist until hardware is disconnected. Each physical device maintains a hardware buffer and is managed via `current_audio.device_hash_physical`. Drivers implement the `SDL_AudioDriverImpl` interface to interact with these ([src/audio/SDL_sysaudio.h:149-171]()).

### Logical Devices (`SDL_LogicalAudioDevice`)

Logical devices represent application-level audio contexts. Each call to `SDL_OpenAudioDevice()` creates a new logical device, allowing different application components to manage volume and pause states independently ([include/SDL3/SDL_audio.h:48-60]()).

### Audio Streams (`SDL_AudioStream`)

Audio streams are the application's primary interface for audio data. They handle format conversion, resampling, and buffering via an internal `SDL_AudioQueue`. Streams are bound to logical devices to facilitate playback or recording ([include/SDL3/SDL_audio.h:27-39]()).

**Sources:** [src/audio/SDL_sysaudio.h:279-356](), [src/audio/SDL_sysaudio.h:245-277](), [src/audio/SDL_sysaudio.h:203-239](), [src/audio/SDL_audio.c:188-227]()

## Audio Data Flow

### Playback Data Flow Diagram

```mermaid
graph TB
    App["Application<br/>SDL_PutAudioStreamData()"]
    
    subgraph "Stream Layer"
        Stream1["SDL_AudioStream"]
        Queue1["SDL_AudioQueue<br/>internal buffer"]
    end
    
    subgraph "Logical Device Layer"
        LogDev1["SDL_LogicalAudioDevice<br/>bound_streams<br/>gain"]
    end
    
    subgraph "Physical Device Layer"
        PhysDev["SDL_AudioDevice<br/>logical_devices<br/>work_buffer"]
        ThreadLoop["SDL_PlaybackAudioThreadIterate()"]
    end
    
    subgraph "Backend Driver"
        WaitDevice["WaitDevice()"]
        GetBuf["GetDeviceBuf()"]
        PlayDevice["PlayDevice()"]
    end
    
    App -->|"SDL_PutAudioStreamData"| Stream1
    Stream1 --> Queue1
    Queue1 -.bound to.-> LogDev1
    LogDev1 -.in list.-> PhysDev
    
    ThreadLoop -->|"mix bound streams"| LogDev1
    ThreadLoop -->|"read from"| Queue1
    ThreadLoop -->|"mix into"| PhysDev
    
    PhysDev --> WaitDevice
    WaitDevice --> GetBuf
    GetBuf --> PlayDevice
```

The audio thread (`SDL_PlaybackAudioThreadIterate()`) pulls data from all bound streams, mixes them into a `work_buffer`, and sends the result to the hardware via the backend driver's `PlayDevice()` implementation ([src/audio/SDL_sysaudio.h:106-107]()).

**Sources:** [src/audio/SDL_audio.c:3044-3260](), [src/audio/SDL_sysaudio.h:279-356](), [src/audio/SDL_sysaudio.h:245-277]()

## Global Audio State

The audio subsystem maintains its state in the `SDL_AudioDriver` structure, accessed via the global `current_audio` variable ([src/audio/SDL_audio.c:107]()).

### SDL_AudioDriver Structure

| Field | Description |
|-------|-------------|
| `name` | Name of the active audio driver (e.g., "wasapi", "pulseaudio") |
| `impl` | `SDL_AudioDriverImpl` containing backend function pointers ([src/audio/SDL_sysaudio.h:149-171]()) |
| `device_hash_physical` | Hashtable of all detected hardware devices |
| `device_hash_logical` | Hashtable of all opened logical devices |
| `subsystem_rwlock` | Protects device lists and global state |

**Sources:** [src/audio/SDL_sysaudio.h:181-199](), [src/audio/SDL_audio.c:107]()

## Driver Architecture Overview

SDL's audio subsystem uses a driver-based architecture. Drivers are registered in the `bootstrap[]` array at [src/audio/SDL_audio.c:28-102]() in priority order.

### Driver Initialization

`SDL_InitAudio()` iterates through the bootstrap array and attempts to initialize each driver until one succeeds. Once a driver is selected, its `DetectDevices` implementation is called to find hardware ([src/audio/SDL_audio.c:940-1050]()).

### Platform Driver Support

SDL3 includes drivers for all major platforms:
- **Linux**: PipeWire, PulseAudio, ALSA, JACK, OSS ([src/audio/SDL_audio.c:32-43, 86-91]()).
- **Windows**: WASAPI, DirectSound ([src/audio/SDL_audio.c:50-55]()).
- **Apple**: CoreAudio ([src/audio/SDL_audio.c:59-61]()).
- **Android**: AAudio, OpenSL ES ([src/audio/SDL_audio.c:62-67]()).
- **Web**: Emscripten ([src/audio/SDL_audio.c:83-85]()).

For detailed information about specific driver implementations, see [Audio Drivers and Platform Support](#4.4).

**Sources:** [src/audio/SDL_audio.c:28-105](), [src/audio/SDL_sysaudio.h:358-365]()

---

