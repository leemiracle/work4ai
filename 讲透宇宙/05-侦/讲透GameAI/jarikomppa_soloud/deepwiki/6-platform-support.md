<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 6 Platform Support · fetched 2026-11-12 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AUTHORS
- demos/enumerate/main.cpp
- include/soloud_openmpt.h
- include/soloud_tedsid.h
- scripts/gen_beef.py
- src/audiosource/openmpt/soloud_openmpt.cpp
- src/audiosource/openmpt/soloud_openmpt_dll.c
- src/backend/alsa/soloud_alsa.cpp
- src/backend/jack/soloud_jack.cpp
- src/backend/miniaudio/miniaudio.h
- src/backend/miniaudio/soloud_miniaudio.cpp
- src/backend/null/soloud_null.cpp
- src/backend/openal/soloud_openal.cpp
- src/backend/oss/soloud_oss.cpp
- src/backend/portaudio/soloud_portaudio.cpp
- src/backend/wasapi/soloud_wasapi.cpp
- src/backend/winmm/soloud_winmm.cpp
- src/backend/xaudio2/soloud_xaudio2.cpp

</details>



This document covers SoLoud's comprehensive platform support architecture, including audio backend implementations, dynamic library loading, and platform-specific compilation options. For information about specific audio backend APIs and their characteristics, see [Audio Backends](#6.1). For details on dynamic library loading mechanisms, see [Dynamic Library Loading](#6.2).

## Backend Architecture Overview

SoLoud achieves cross-platform compatibility through a backend abstraction system that supports multiple audio APIs on each platform. The engine automatically detects and initializes the best available backend at runtime, with fallback support for alternative backends when the primary choice fails.

**Backend Selection Process**

```mermaid
flowchart TD
    INIT["Soloud::init()"] --> AUTO{"Backend == AUTO?"}
    AUTO -->|"Yes"| DETECT["Auto-detect Platform"]
    AUTO -->|"No"| SPECIFIC["Use Specified Backend"]
    
    DETECT --> WIN["Windows Platform"]
    DETECT --> LINUX["Linux Platform"]
    DETECT --> MAC["macOS Platform"]
    DETECT --> MOBILE["Mobile Platform"]
    
    WIN --> WIN_PRIO["Priority: WASAPI > WinMM > XAudio2"]
    LINUX --> LINUX_PRIO["Priority: ALSA > OSS > JACK"]
    MAC --> MAC_PRIO["Priority: CoreAudio"]
    MOBILE --> MOB_PRIO["Priority: OpenSL ES / CoreAudio"]
    
    WIN_PRIO --> TRY_INIT["Try Backend Init"]
    LINUX_PRIO --> TRY_INIT
    MAC_PRIO --> TRY_INIT
    MOB_PRIO --> TRY_INIT
    SPECIFIC --> TRY_INIT
    
    TRY_INIT --> SUCCESS{"Init Success?"}
    SUCCESS -->|"Yes"| RUNNING["Backend Running"]
    SUCCESS -->|"No"| FALLBACK["Try Next Backend"]
    FALLBACK --> TRY_INIT
```

Sources: [demos/enumerate/main.cpp:34-55](), [demos/enumerate/main.cpp:80-117]()

## Platform Backend Matrix

SoLoud supports a comprehensive range of audio backends across different platforms:

| Platform | Primary Backend | Secondary Backends | Notes |
|----------|-----------------|-------------------|-------|
| Windows | WASAPI | WinMM, XAudio2, SDL, PortAudio, OpenAL | Modern Windows prefers WASAPI |
| Linux | ALSA | OSS, JACK, SDL, PortAudio, OpenAL | ALSA is standard on most distros |
| macOS/iOS | CoreAudio | SDL, PortAudio, OpenAL | Native Apple audio framework |
| Android | OpenSL ES | AAudio (via MiniAudio) | OpenSL ES for broader compatibility |
| PS Vita | Vita Homebrew | - | Custom homebrew audio implementation |
| Cross-platform | SDL1/SDL2 | PortAudio, OpenAL, MiniAudio | Universal fallback options |
| Testing | Null Driver | No Sound | Silent operation for testing |

**Backend Implementation Architecture**

```mermaid
flowchart TB
    subgraph "SoLoud Core"
        SOLOUD["Soloud Engine"]
        BACKEND_PTR["mBackendCleanupFunc"]
        BACKEND_DATA["mBackendData"]
        BACKEND_STRING["mBackendString"]
    end
    
    subgraph "Backend Interface"
        INIT_FUNC["backend_init()"]
        CLEANUP_FUNC["backend_cleanup()"]
        MIX_FUNC["mix() / mixSigned16()"]
    end
    
    subgraph "Platform Backends"
        WASAPI["wasapi_init()"]
        WINMM["winmm_init()"]
        ALSA["alsa_init()"]
        OPENAL["openal_init()"]
        SDL["sdl_init()"]
        JACK["jack_init()"]
        OSS["oss_init()"]
        PORTAUDIO["portaudio_init()"]
        MINIAUDIO["miniaudio_init()"]
        NULL_BE["null_init()"]
    end
    
    subgraph "Threading Models"
        CALLBACK["Callback-based<br/>(PortAudio, SDL)"]
        THREADED["Thread-based<br/>(Most backends)"]
        EVENT["Event-driven<br/>(WASAPI)"]
    end
    
    SOLOUD --> INIT_FUNC
    INIT_FUNC --> WASAPI
    INIT_FUNC --> WINMM
    INIT_FUNC --> ALSA
    INIT_FUNC --> OPENAL
    INIT_FUNC --> SDL
    INIT_FUNC --> JACK
    INIT_FUNC --> OSS
    INIT_FUNC --> PORTAUDIO
    INIT_FUNC --> MINIAUDIO
    INIT_FUNC --> NULL_BE
    
    WASAPI --> EVENT
    WINMM --> THREADED
    ALSA --> THREADED
    OPENAL --> THREADED
    JACK --> CALLBACK
    PORTAUDIO --> CALLBACK
    
    BACKEND_PTR --> CLEANUP_FUNC
    BACKEND_DATA --> "Platform-specific data"
    MIX_FUNC --> "Audio processing pipeline"
```

Sources: [src/backend/wasapi/soloud_wasapi.cpp:279](), [src/backend/winmm/soloud_winmm.cpp:150](), [src/backend/alsa/soloud_alsa.cpp:108](), [src/backend/jack/soloud_jack.cpp:70]()

## Windows Platform Support

Windows support includes three primary backends optimized for different use cases and Windows versions.

### WASAPI Backend
Modern Windows audio with low latency and automatic device change handling:

- **Features**: Event-driven audio, device change notifications, shared mode
- **Requirements**: Windows Vista and later
- **Threading**: Event-based with automatic buffer management
- **Device Recovery**: Automatic reconnection on device changes

```mermaid
flowchart LR
    subgraph "WASAPI Implementation"
        INIT["wasapi_init()"] --> DEVICE_ENUM["IMMDeviceEnumerator"]
        DEVICE_ENUM --> AUDIO_CLIENT["IAudioClient"]
        AUDIO_CLIENT --> RENDER_CLIENT["IAudioRenderClient"]
        RENDER_CLIENT --> EVENT_THREAD["Event Thread"]
        EVENT_THREAD --> NOTIFICATION["Device Change Notifications"]
        NOTIFICATION --> REINIT["Automatic Reinit"]
    end
    
    subgraph "Data Structures"
        WASAPI_DATA["WASAPIData"]
        MM_NOTIFICATION["MMNotificationClient"]
        BUFFER_EVENT["bufferEndEvent"]
        PROCESSING_EVENT["audioProcessingDoneEvent"]
    end
    
    INIT --> WASAPI_DATA
    DEVICE_ENUM --> MM_NOTIFICATION
    EVENT_THREAD --> BUFFER_EVENT
    EVENT_THREAD --> PROCESSING_EVENT
```

Sources: [src/backend/wasapi/soloud_wasapi.cpp:53-69](), [src/backend/wasapi/soloud_wasapi.cpp:117-127](), [src/backend/wasapi/soloud_wasapi.cpp:146-243]()

### WinMM Backend
Legacy Windows multimedia API for broader compatibility:

- **Features**: Multi-buffer system, Windows 95+ compatibility
- **Threading**: Dedicated thread with buffer rotation
- **Buffer Management**: Double buffering with WAVEHDR structures

### XAudio2 Backend
DirectX-based audio for gaming applications:

- **Features**: Low-latency gaming audio, voice callbacks
- **Requirements**: DirectX SDK or Windows 8+ SDK
- **Architecture**: Source voice with mastering voice pipeline

Sources: [src/backend/winmm/soloud_winmm.cpp:51-77](), [src/backend/xaudio2/soloud_xaudio2.cpp:53-66]()

## Unix/Linux Platform Support

### ALSA Backend
Advanced Linux Sound Architecture - the standard Linux audio system:

```cpp
// Key ALSA configuration
snd_pcm_hw_params_set_access(handle, params, SND_PCM_ACCESS_RW_INTERLEAVED);
snd_pcm_hw_params_set_format(handle, params, SND_PCM_FORMAT_S16_LE);
snd_pcm_hw_params_set_channels(handle, params, 2);
```

- **Device Path**: `/dev/snd/` or ALSA device names
- **Format Support**: 16-bit signed little-endian
- **Buffer Management**: Direct PCM write with underrun recovery

### OSS Backend
Open Sound System for Unix variants:

- **Device Paths**: `/dev/dsp`, `/dev/dsp0.0`, `/dev/dsp1.0`, `/dev/dsp2.0`
- **Format**: 16-bit native endian (`AFMT_S16_NE`)
- **Compatibility**: FreeBSD, NetBSD, legacy Linux systems

### JACK Backend
Professional audio with real-time capabilities:

- **Features**: Low-latency professional audio, automatic port connection
- **Architecture**: Callback-based with port registration
- **Use Case**: Professional audio applications, music production

Sources: [src/backend/alsa/soloud_alsa.cpp:108-166](), [src/backend/oss/soloud_oss.cpp:47-54](), [src/backend/jack/soloud_jack.cpp:70-107]()

## Cross-Platform Backends

### OpenAL Backend
3D audio API with broad platform support:

**Dynamic Loading Implementation**
```mermaid
flowchart TD
    CHECK["dll_al_found()"] --> LOAD_SUCCESS{"DLL Available?"}
    LOAD_SUCCESS -->|"No"| NOT_FOUND["Return DLL_NOT_FOUND"]
    LOAD_SUCCESS -->|"Yes"| INIT_DEVICE["dll_alc_OpenDevice()"]
    
    INIT_DEVICE --> CREATE_CONTEXT["dll_alc_CreateContext()"]
    CREATE_CONTEXT --> SETUP_BUFFERS["Setup AL Buffers"]
    SETUP_BUFFERS --> THREAD["Audio Thread"]
    
    THREAD --> ITERATE["openal_iterate()"]
    ITERATE --> QUEUE_BUFFERS["Queue Audio Buffers"]
    QUEUE_BUFFERS --> CHECK_STATE["Check AL_SOURCE_STATE"]
```

- **Platforms**: Windows, Linux, macOS, mobile
- **3D Features**: Spatial audio positioning, doppler effects
- **Dynamic Loading**: Runtime library detection and loading

### PortAudio Backend
Cross-platform audio I/O library:

- **Architecture**: Callback-based audio processing
- **Callback Function**: `portaudio_callback()` for real-time audio
- **Platform Coverage**: Windows, macOS, Linux with native driver access

### MiniAudio Backend
Single-header audio library:

- **Benefits**: No external dependencies, small footprint
- **Implementation**: Direct device access with `ma_device` API
- **Configuration**: Automatic device configuration with format negotiation

Sources: [src/backend/openal/soloud_openal.cpp:156-193](), [src/backend/portaudio/soloud_portaudio.cpp:67-80](), [src/backend/miniaudio/soloud_miniaudio.cpp:53-86]()

## Dynamic Library Loading

SoLoud implements runtime library loading to avoid hard dependencies on platform-specific audio libraries.

**Library Loading Pattern**
```mermaid
flowchart TB
    subgraph "DLL Loading System"
        LOAD_DLL["load_dll()"] --> CHECK_LOADED{"Already Loaded?"}
        CHECK_LOADED -->|"Yes"| RETURN_SUCCESS["Return 1"]
        CHECK_LOADED -->|"No"| OPEN_DLL["openDll()"]
        
        OPEN_DLL --> PLATFORM{"Platform?"}
        PLATFORM -->|"Windows"| LOAD_LIBRARY["LoadLibraryA()"]
        PLATFORM -->|"Unix"| DLOPEN["dlopen()"]
        PLATFORM -->|"Vita"| NULL_HANDLE["Return NULL"]
        
        LOAD_LIBRARY --> GET_PROCS["GetProcAddress()"]
        DLOPEN --> GET_PROCS_UNIX["dlsym()"]
        GET_PROCS --> VALIDATE["Validate All Functions"]
        GET_PROCS_UNIX --> VALIDATE
        
        VALIDATE --> ALL_FOUND{"All Functions Found?"}
        ALL_FOUND -->|"Yes"| RETURN_SUCCESS
        ALL_FOUND -->|"No"| RETURN_FAIL["Return 0"]
    end
    
    subgraph "OpenMPT Example"
        MPT_CREATE["openmpt_module_create_from_memory"]
        MPT_DESTROY["openmpt_module_destroy"]
        MPT_READ["openmpt_module_read_float_stereo"]
        MPT_REPEAT["openmpt_module_set_repeat_count"]
    end
    
    VALIDATE --> MPT_CREATE
    VALIDATE --> MPT_DESTROY
    VALIDATE --> MPT_READ
    VALIDATE --> MPT_REPEAT
```

**Platform-Specific Library Names**:
- **Windows**: `libopenmpt.dll`, `openal32.dll`
- **Linux**: `libopenmpt.so`, `libopenal.so`
- **macOS**: Framework loading or `.dylib` files

### Implementation Details

The dynamic loading system uses function pointers and runtime resolution:

```cpp
// Function pointer declarations
typedef void * (*dll_openmpt_module_create_from_memory)(/* params */);
static dll_openmpt_module_create_from_memory d_openmpt_module_create_from_memory = NULL;

// Runtime loading
dll = openDll();
d_openmpt_module_create_from_memory = (dll_openmpt_module_create_from_memory)
    getDllProc(dll, "openmpt_module_create_from_memory");
```

This pattern allows SoLoud to:
- Gracefully degrade when libraries are unavailable
- Avoid static linking dependencies
- Support optional audio formats and backends

Sources: [src/audiosource/openmpt/soloud_openmpt_dll.c:83-117](), [src/audiosource/openmpt/soloud_openmpt_dll.c:40-80]()

## Compilation Configuration

SoLoud uses preprocessor macros to enable/disable platform-specific backends:

**Backend Control Macros**:
- `WITH_WASAPI` - Enable WASAPI backend
- `WITH_WINMM` - Enable WinMM backend  
- `WITH_ALSA` - Enable ALSA backend
- `WITH_JACK` - Enable JACK backend
- `WITH_OPENAL` - Enable OpenAL backend
- `WITH_PORTAUDIO` - Enable PortAudio backend
- `WITH_OSS` - Enable OSS backend
- `WITH_MINIAUDIO` - Enable MiniAudio backend
- `WITH_NULL` - Enable null backend

Each backend implementation follows this pattern:
```cpp
#if !defined(WITH_BACKEND_NAME)
namespace SoLoud {
    result backend_init(Soloud *aSoloud, unsigned int aFlags, /*...*/) {
        return NOT_IMPLEMENTED;
    }
}
#else
// Full backend implementation
#endif
```

This design allows for:
- Selective compilation of backends
- Reduced binary size when backends aren't needed
- Platform-specific optimization through conditional compilation

Sources: [src/backend/wasapi/soloud_wasapi.cpp:28-38](), [src/backend/alsa/soloud_alsa.cpp:28-38](), [src/backend/null/soloud_null.cpp:27-37]()

---

