# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/genie.lua
- demos/common/soloud_demo_framework.cpp
- demos/common/soloud_demo_framework.h
- demos/console/generated.inc
- demos/console/main.cpp
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_internal.h
- scripts/gen_consoledata.py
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



This document provides an introduction to the SoLoud audio engine, covering basic setup, initialization, and fundamental usage patterns. It serves as an entry point for developers new to SoLoud and guides you through your first steps with the engine.

For detailed build instructions and platform-specific configuration, see [Building SoLoud](#2.1). For comprehensive code examples and common usage patterns, see [Basic Usage Examples](#2.2).

## Overview

SoLoud is a portable audio engine designed for games and multimedia applications. It provides real-time audio mixing, 3D positional audio, filtering, and supports multiple audio backends across different platforms. The engine handles complex audio processing internally while exposing a simple API for common operations like playing sounds, adjusting volume, and applying effects.

**Sources:** [include/soloud.h:1-595](), [src/core/soloud.cpp:1-100]()

## Core Architecture

SoLoud's architecture centers around the `Soloud` class, which manages audio sources, mixing, and backend communication. The engine operates on a voice-based system where each playing sound is represented by a voice with a unique handle.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        AUDIOSOURCES["AudioSource Classes<br/>Wav, Speech, Synthesizers"]
    end
    
    subgraph "SoLoud Core Engine"
        SOLOUD["Soloud Class<br/>Main Engine Controller"]
        VOICES["Voice Management<br/>mVoice[VOICE_COUNT]"]
        HANDLES["Voice Handles<br/>Unique Identifiers"]
        MIXER["Audio Mixer<br/>mix_internal()"]
    end
    
    subgraph "Backend Layer"
        BACKENDS["Audio Backends<br/>SDL2, WASAPI, OpenAL, etc."]
        HARDWARE["Audio Hardware"]
    end
    
    APP --> SOLOUD
    APP --> AUDIOSOURCES
    AUDIOSOURCES --> SOLOUD
    SOLOUD --> VOICES
    VOICES --> HANDLES
    SOLOUD --> MIXER
    MIXER --> BACKENDS
    BACKENDS --> HARDWARE
```

**Sources:** [include/soloud.h:156-592](), [src/core/soloud.cpp:99-173]()

## Initialization Process

The SoLoud engine follows a straightforward initialization pattern that automatically selects the best available audio backend for your platform.

```mermaid
flowchart TD
    START["Application Start"] --> CREATE["Create Soloud Instance<br/>Soloud soloud;"]
    CREATE --> INIT["Call init()<br/>soloud.init()"]
    INIT --> BACKEND_SELECT{"Backend Selection<br/>auto-detect or manual"}
    
    BACKEND_SELECT -->|Auto| AUTO_BACKENDS["Try backends in order:<br/>SDL2, WASAPI, OpenAL, etc."]
    BACKEND_SELECT -->|Manual| MANUAL_BACKEND["Specify backend:<br/>Soloud::SDL2, Soloud::WASAPI"]
    
    AUTO_BACKENDS --> SUCCESS_CHECK{Init Success?}
    MANUAL_BACKEND --> SUCCESS_CHECK
    
    SUCCESS_CHECK -->|Yes| POST_INIT["postinit_internal()<br/>Setup buffers & channels"]
    SUCCESS_CHECK -->|No| ERROR["Return error code"]
    
    POST_INIT --> READY["Engine Ready<br/>Can play audio"]
    ERROR --> CLEANUP["Handle error"]
```

The initialization process is handled by the `init()` method which internally tries different backends until one succeeds:

**Sources:** [src/core/soloud.cpp:207-572](), [include/soloud.h:229-236]()

## Quick Start Example

Here's a minimal example showing SoLoud initialization and basic audio playback:

```cpp
#include "soloud.h"
#include "soloud_wav.h"

SoLoud::Soloud soloud;   // Engine core
SoLoud::Wav sample;      // Audio source

// Initialize SoLoud (automatic backend selection)
result = soloud.init();
if (result != SoLoud::SO_NO_ERROR) {
    // Handle initialization error
    return -1;
}

// Load audio file
sample.load("audio/example.wav");

// Play the sound
SoLoud::handle h = soloud.play(sample);

// Clean up
soloud.deinit();
```

The key classes and methods in this example:
- `Soloud` - Main engine class
- `Wav` - Audio source for WAV files  
- `init()` - Initialize the engine
- `play()` - Play an audio source, returns a handle
- `deinit()` - Clean shutdown

**Sources:** [include/soloud.h:229-277](), [src/core/soloud_core_basicops.cpp:32-110]()

## Build System Integration

SoLoud uses Genie (or Premake) for cross-platform building. The build system automatically configures available backends based on platform and options:

| Build Option | Purpose | Platforms |
|--------------|---------|-----------|
| `--with-sdl2` | Enable SDL2 backend | Cross-platform |
| `--with-openal` | Enable OpenAL backend | Cross-platform |
| `--with-wasapi` | Enable WASAPI backend | Windows |
| `--with-alsa` | Enable ALSA backend | Linux |
| `--with-coreaudio` | Enable CoreAudio backend | macOS/iOS |

The build configuration automatically includes appropriate backends for your target platform when using `Soloud::AUTO` for backend selection.

**Sources:** [build/genie.lua:1-100](), [build/genie.lua:399-416]()

## Error Handling

SoLoud uses result codes for error reporting. The main `init()` method returns `SoLoud::SO_NO_ERROR` on success or specific error codes on failure:

```cpp
SoLoud::result res = soloud.init();
if (res != SoLoud::SO_NO_ERROR) {
    const char* errorString = soloud.getErrorString(res);
    printf("SoLoud init failed: %s\n", errorString);
}
```

Common error codes include `INVALID_PARAMETER`, `OUT_OF_MEMORY`, `NOT_IMPLEMENTED`, and `UNKNOWN_ERROR`.

**Sources:** [src/core/soloud.cpp:705-719](), [include/soloud_error.h]()

## Next Steps

Once you have SoLoud initialized, you can:

1. **Load and play different audio formats** - See [Basic Usage Examples](#2.2) for detailed code samples
2. **Configure build options** - See [Building SoLoud](#2.1) for platform-specific setup
3. **Explore audio sources** - Learn about different audio source types in [Audio Sources](#4)
4. **Add effects and filtering** - Discover audio processing capabilities in [Audio Processing](#5)
5. **Implement 3D audio** - Set up spatial audio using the [3D Audio System](#3.3)

The engine is now ready to play audio sources, apply effects, and handle complex audio scenarios through its comprehensive API.

**Sources:** [include/soloud.h:260-408](), [demos/simplest](), [demos/welcome]()

---

# Page: Building SoLoud

# Building SoLoud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/genie.lua
- demos/common/soloud_demo_framework.cpp
- demos/common/soloud_demo_framework.h
- demos/console/generated.inc
- demos/console/main.cpp
- demos/env/main.cpp
- scripts/gen_consoledata.py

</details>



This document provides detailed instructions for building SoLoud from source on different platforms using the provided build system. It covers the Genie-based build configuration, platform-specific settings, audio backend selection, and the complete build process.

For information about basic usage after building, see [Basic Usage Examples](#2.2). For details about the development build system internals, see [Build System](#8.1).

## Build System Overview

SoLoud uses Genie as its primary build system generator. Genie is a Lua-based tool that generates platform-specific project files (Visual Studio solutions, makefiles, etc.) from a single configuration script.

```mermaid
graph TD
    subgraph "Build System Architecture"
        GENIE_LUA["build/genie.lua<br/>Main Build Script"]
        GENIE_TOOL["Genie Tool<br/>Build Generator"]
        PROJECT_FILES["Generated Project Files<br/>VS Solutions, Makefiles"]
        COMPILER["Platform Compiler<br/>MSVC, GCC, Clang"]
        ARTIFACTS["Build Artifacts<br/>Libraries & Executables"]
    end
    
    GENIE_LUA --> GENIE_TOOL
    GENIE_TOOL --> PROJECT_FILES
    PROJECT_FILES --> COMPILER
    COMPILER --> ARTIFACTS
```

The main build configuration is defined in `build/genie.lua`, which:
- Detects the target platform automatically
- Configures audio backend support based on platform and options
- Defines multiple build targets (static library, dynamic library, demos, tools)
- Sets up appropriate compiler flags and linking options

Sources: [build/genie.lua:1-1083]()

## Platform Support and Default Backends

SoLoud automatically selects appropriate default audio backends based on the detected platform:

| Platform | Default Backend | Configuration |
|----------|----------------|---------------|
| Windows | WinMM | `WITH_WINMM = 1` |
| macOS | CoreAudio | `WITH_COREAUDIO = 1` |
| Linux/Unix | ALSA + OSS | `WITH_ALSA = 1`, `WITH_OSS = 1` |
| All Platforms | Null Backend | `WITH_NULL = 1` |

```mermaid
graph TD
    subgraph "Platform Detection Logic"
        PLATFORM_CHECK{"Platform Detection"}
        WINDOWS["Windows<br/>os.is('Windows')"]
        MACOS["macOS<br/>os.is('macosx')"]
        UNIX["Linux/Unix<br/>Default"]
        
        WINMM_SET["WITH_WINMM = 1"]
        COREAUDIO_SET["WITH_COREAUDIO = 1"]
        ALSA_OSS_SET["WITH_ALSA = 1<br/>WITH_OSS = 1"]
    end
    
    PLATFORM_CHECK --> WINDOWS
    PLATFORM_CHECK --> MACOS
    PLATFORM_CHECK --> UNIX
    
    WINDOWS --> WINMM_SET
    MACOS --> COREAUDIO_SET
    UNIX --> ALSA_OSS_SET
```

Sources: [build/genie.lua:20-27]()

## Audio Backend Configuration

SoLoud supports multiple audio backends that can be enabled through build options. Each backend can be controlled independently:

### Available Backends

```mermaid
graph LR
    subgraph "Cross-Platform Backends"
        SDL1["SDL 1.x<br/>--with-sdl"]
        SDL2["SDL 2.x<br/>--with-sdl2"]
        PORTAUDIO["PortAudio<br/>--with-portaudio"]
        OPENAL["OpenAL<br/>--with-openal"]
        MINIAUDIO["MiniAudio<br/>--with-miniaudio"]
        NULL_BACKEND["Null Backend<br/>Always enabled"]
    end
    
    subgraph "Platform-Specific Backends"
        WINMM["WinMM<br/>Windows"]
        WASAPI["WASAPI<br/>Windows"]
        XAUDIO2["XAudio2<br/>Windows"]
        COREAUDIO["CoreAudio<br/>macOS"]
        ALSA["ALSA<br/>Linux"]
        OSS["OSS<br/>Unix"]
        JACK["JACK<br/>--with-jack"]
        VITA["PS Vita<br/>--with-vita-homebrew-only"]
    end
```

### Backend Selection Options

| Option | Description | Usage |
|--------|-------------|-------|
| `--with-common-backends` | Enables SDL, PortAudio, OpenAL | Development builds |
| `--with-native-only` | Only platform-native backends | Minimal builds |
| `--soloud-devel` | Developer configuration | Full feature set |
| Backend-specific flags | Individual backend control | Custom configurations |

Sources: [build/genie.lua:52-156](), [build/genie.lua:179-198]()

## Build Configurations and Targets

### Project Targets

The build system generates multiple targets:

```mermaid
graph TD
    subgraph "Build Targets"
        STATIC_LIB["SoloudStatic<br/>Static Library"]
        DYNAMIC_LIB["SoloudDynamic<br/>Shared Library"]
        DEMO_COMMON["SoloudDemoCommon<br/>Demo Framework"]
        
        subgraph "Demo Applications"
            SIMPLEST["simplest<br/>Basic Demo"]
            WELCOME["welcome<br/>Welcome Demo"]
            MEGADEMO["megademo<br/>Full Feature Demo"]
            PIANO["piano<br/>Piano Demo"]
            ENV["env<br/>Environment Demo"]
        end
        
        subgraph "Tools"
            SANITY["sanity<br/>Test Suite"]
            CODEGEN["codegen<br/>Code Generator"]
            CONSOLE["console<br/>Interactive Console"]
        end
    end
    
    STATIC_LIB --> DEMO_COMMON
    STATIC_LIB --> SIMPLEST
    STATIC_LIB --> WELCOME
    DEMO_COMMON --> MEGADEMO
    DEMO_COMMON --> PIANO
    DEMO_COMMON --> ENV
```

### Configuration Types

| Configuration | Purpose | Output Suffix | Optimization |
|--------------|---------|---------------|--------------|
| Debug x86 | Development 32-bit | `_x86_d` | Debug symbols |
| Release x86 | Production 32-bit | `_x86` | Optimized + SSE2 |
| Debug x64 | Development 64-bit | `_x64_d` | Debug symbols |
| Release x64 | Production 64-bit | `_x64` | Optimized |

Sources: [build/genie.lua:421-447]()

## Library Dependencies and Linking

### Core Library Structure

```mermaid
graph TD
    subgraph "SoLoud Core Components"
        CORE_FILES["src/core/**<br/>Engine Core"]
        AUDIOSOURCE_FILES["src/audiosource/**<br/>Audio Sources"]
        FILTER_FILES["src/filter/**<br/>Audio Filters"]
        BACKEND_FILES["src/backend/**<br/>Platform Backends"]
    end
    
    subgraph "External Dependencies"
        SDL2_LIB["SDL2<br/>Cross-platform"]
        OPENAL_LIB["OpenAL<br/>3D Audio"]
        PORTAUDIO_LIB["PortAudio<br/>Professional Audio"]
        SYSTEM_LIBS["System Libraries<br/>pthread, dl, OpenGL"]
    end
    
    CORE_FILES --> STATIC_TARGET["SoloudStatic Target"]
    AUDIOSOURCE_FILES --> STATIC_TARGET
    FILTER_FILES --> STATIC_TARGET
    BACKEND_FILES --> STATIC_TARGET
    
    STATIC_TARGET --> SDL2_LIB
    STATIC_TARGET --> OPENAL_LIB
    STATIC_TARGET --> PORTAUDIO_LIB
    STATIC_TARGET --> SYSTEM_LIBS
```

### Platform-Specific Linking

| Platform | Required Libraries | Conditional Libraries |
|----------|-------------------|----------------------|
| Windows | None | `opengl32` (for demos) |
| Linux/Unix | `pthread`, `dl`, `GL` | `asound` (ALSA), `jack` (JACK) |
| macOS | `pthread`, `dl`, `GL` | `AudioToolbox.framework` (CoreAudio) |

Sources: [build/genie.lua:606-803](), [build/genie.lua:1010-1018]()

## Building Process

### Prerequisites

1. **Genie Build Tool**: Download from the Genie project
2. **Compiler**: Platform-appropriate C++ compiler
3. **Optional Dependencies**: SDL2, OpenAL, PortAudio libraries

### Basic Build Steps

1. **Generate Project Files**:
   ```bash
   # Generate default configuration
   genie vs2019          # For Visual Studio 2019
   genie gmake           # For makefiles
   genie xcode4          # For Xcode
   ```

2. **Configure Backend Options**:
   ```bash
   # Enable common backends
   genie --with-common-backends vs2019
   
   # Enable specific backend
   genie --with-sdl2 --with-openal vs2019
   
   # Developer configuration
   genie --soloud-devel vs2019
   ```

3. **Build the Library**:
   ```bash
   # Using generated makefiles
   make config=release_x64
   
   # Using Visual Studio
   # Open generated solution and build
   ```

### Advanced Configuration Examples

```bash
# Minimal build with only native backends
genie --with-native-only gmake

# SDL2-only build
genie --with-sdl2-only vs2019

# Full development build with tools
genie --soloud-devel --with-tools gmake
```

Sources: [build/genie.lua:157-177](), [build/genie.lua:232-393]()

## Output Artifacts

### Generated Files Structure

```mermaid
graph TD
    subgraph "Output Structure"
        BIN_DIR["bin/<br/>Executables"]
        LIB_DIR["lib/<br/>Libraries"]
        BUILD_DIR["build/<ACTION>/<br/>Build Files"]
        
        subgraph "Library Outputs"
            STATIC_OUT["soloud_static.lib/.a<br/>Static Library"]
            DYNAMIC_OUT["soloud.dll/.so/.dylib<br/>Dynamic Library"]
            DEMO_COMMON_OUT["solouddemocommon.lib/.a<br/>Demo Framework"]
        end
        
        subgraph "Executable Outputs"
            DEMO_EXES["Demo Applications<br/>simplest, welcome, etc."]
            TOOL_EXES["Tools<br/>sanity, codegen, console"]
        end
    end
    
    LIB_DIR --> STATIC_OUT
    LIB_DIR --> DYNAMIC_OUT
    LIB_DIR --> DEMO_COMMON_OUT
    BIN_DIR --> DEMO_EXES
    BIN_DIR --> TOOL_EXES
```

### Target Directories

| Artifact Type | Directory | Configuration-Specific Naming |
|--------------|-----------|-------------------------------|
| Executables | `../bin` | Yes (with suffix) |
| Libraries | `../lib` | Platform-specific extensions |
| Build Objects | `<buildroot>/debug` or `<buildroot>/release` | Yes |

Sources: [build/genie.lua:422-446](), [build/genie.lua:607-608]()

## Special Build Configurations

### Development Configuration (`--soloud-devel`)

Enables comprehensive backend support for development:
- SDL2 + PortAudio + OpenAL + MiniAudio
- Platform-specific backends (WASAPI on Windows)
- OSS on Unix systems  
- NoSound backend for testing
- All development tools

### Console Application Support

The build system includes a special console application that provides an interactive interface to SoLoud:

```mermaid
graph LR
    subgraph "Console Application Build"
        CONSOLE_MAIN["demos/console/main.cpp"]
        GENERATED_INC["demos/console/generated.inc"]
        C_API["src/c_api/soloud_c.cpp"]
        CODEGEN_TOOL["src/tools/codegen/**"]
    end
    
    CODEGEN_TOOL --> GENERATED_INC
    CONSOLE_MAIN --> GENERATED_INC
    CONSOLE_MAIN --> C_API
```

Sources: [build/genie.lua:910-937](), [demos/console/main.cpp:1-413]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/env/main.cpp
- demos/piano/main.cpp
- demos/piano/soloud_adsr.h
- demos/piano/soloud_basicwave.cpp
- demos/piano/soloud_basicwave.h
- demos/piano/soloud_padsynth.cpp
- demos/piano/soloud_padsynth.h

</details>



This document provides simple, practical examples showing how to initialize SoLoud and perform basic audio operations. These examples demonstrate the most common usage patterns that developers need to get started with the SoLoud audio engine.

For detailed information about building SoLoud, see [Building SoLoud](#2.1). For comprehensive coverage of the core engine architecture, see [Core Engine](#3).

## Basic SoLoud Workflow

The typical SoLoud usage follows a straightforward pattern: initialize the engine, load or create audio sources, play them, control playback parameters, and clean up when done.

```mermaid
flowchart TD
    START["Application Start"] --> INIT["Initialize Soloud Engine"]
    INIT --> LOAD["Load/Create Audio Sources"]
    LOAD --> PLAY["Play Audio Sources"]
    PLAY --> CONTROL["Control Playback Parameters"]
    CONTROL --> CONTROL
    CONTROL --> CLEANUP["Engine Cleanup"]
    CLEANUP --> END["Application End"]
    
    subgraph "Core Operations"
        INIT_OP["gSoloud.init()"]
        LOAD_OP["gWav.load() / new AudioSource()"]
        PLAY_OP["gSoloud.play()"]
        CONTROL_OP["gSoloud.setVolume()<br/>gSoloud.setPan()<br/>gSoloud.fadeVolume()"]
        CLEANUP_OP["gSoloud.deinit()"]
    end
    
    INIT -.-> INIT_OP
    LOAD -.-> LOAD_OP
    PLAY -.-> PLAY_OP
    CONTROL -.-> CONTROL_OP
    CLEANUP -.-> CLEANUP_OP
```

Sources: [demos/env/main.cpp:256-278](), [demos/piano/main.cpp:164-214]()

## Engine Initialization

The `Soloud` class is the main engine controller that must be initialized before any audio operations. The initialization process sets up the audio backend and configures global engine parameters.

```mermaid
classDiagram
    class Soloud {
        +init() result
        +init(flags) result
        +setGlobalVolume(volume) void
        +setPostClipScaler(scaler) void
        +deinit() void
        +play(source) handle
        +play(source, volume) handle
        +setVolume(handle, volume) void
        +setPan(handle, pan) void
        +fadeVolume(handle, target, time) void
    }
    
    class AudioSource {
        <<abstract>>
        +load(filename) result
        +setLooping(loop) void
        +setVolume(volume) void
    }
    
    class Wav {
        +load(filename) result
        +loadMem(data, length) result
        +setLooping(loop) void
    }
    
    AudioSource <|-- Wav
    Soloud --> AudioSource : plays
```

The most basic initialization requires creating a `Soloud` instance and calling `init()`:

Sources: [demos/env/main.cpp:258-260](), [demos/piano/main.cpp:188-191]()

## Loading and Playing Audio Files

The `Wav` class handles loading audio files from disk or memory. SoLoud supports various audio formats through different decoders.

### File-Based Audio Loading

Audio files are loaded using the `Wav` audio source, which can handle multiple formats:

Sources: [demos/env/main.cpp:262-267](), [demos/piano/main.cpp:196-198]()

### Playing Audio Sources

Once an audio source is loaded, it can be played through the `Soloud` engine. The `play()` method returns a handle that can be used to control the playing sound:

Sources: [demos/env/main.cpp:271-273](), [demos/piano/main.cpp:106-114]()

## Synthesized Audio Sources

SoLoud provides several built-in synthesized audio sources for generating sounds programmatically without requiring audio files.

### BasicWave Synthesizer

The `Basicwave` class generates simple waveforms and supports envelope control through ADSR (Attack, Decay, Sustain, Release):

```mermaid
classDiagram
    class Basicwave {
        +setFreq(freq) void
        +setFreq(freq, superwave) void
        +setWaveform(waveform) void
        +setSamplerate(samplerate) void
        +mADSR ADSR
        +mSuperwaveScale float
        +mSuperwaveDetune float
    }
    
    class ADSR {
        +mA float
        +mD float
        +mS float
        +mR float
        +val(time, releaseTime) float
    }
    
    class BasicwaveInstance {
        +getAudio(buffer, samples, bufferSize) unsigned int
        +hasEnded() bool
        -mFreq float
        -mOffset int
        -mT float
    }
    
    Basicwave --> ADSR
    Basicwave --> BasicwaveInstance : creates
    AudioSource <|-- Basicwave
    AudioSourceInstance <|-- BasicwaveInstance
```

Sources: [demos/piano/soloud_basicwave.h:47-62](), [demos/piano/soloud_basicwave.cpp:79-114]()

### Waveform Types

The `Basicwave` synthesizer supports multiple waveform types, defined as constants in the `Soloud` class:

Sources: [demos/piano/main.cpp:223-233](), [demos/piano/soloud_basicwave.cpp:99-108]()

## Real-Time Audio Control

SoLoud provides extensive real-time control over playing audio sources through voice handles returned by the `play()` method.

### Volume and Panning Control

Basic volume and panning operations can be performed immediately or with smooth transitions:

Sources: [demos/env/main.cpp:112-141](), [demos/piano/main.cpp:121-133]()

### Parameter Fading

SoLoud supports smooth parameter transitions over time, allowing for professional-sounding audio effects:

```mermaid
flowchart LR
    PLAY["play() returns handle"] --> IMMEDIATE["Immediate Control<br/>setVolume()<br/>setPan()"]
    PLAY --> FADING["Smooth Transitions<br/>fadeVolume()<br/>fadePan()"]
    
    IMMEDIATE --> AUDIO_OUTPUT["Audio Output"]
    FADING --> AUDIO_OUTPUT
    
    subgraph "Fading Operations"
        FADE_VOL["fadeVolume(handle, target, time)"]
        FADE_PAN["fadePan(handle, target, time)"]
        SCHEDULE["scheduleStop(handle, time)"]
    end
    
    FADING -.-> FADE_VOL
    FADING -.-> FADE_PAN
    FADING -.-> SCHEDULE
```

Sources: [demos/env/main.cpp:183-215](), [demos/env/main.cpp:222-236]()

## Audio Source Management

### Voice Handles and Lifecycle

When audio sources are played, SoLoud returns voice handles that represent the playing instance. These handles allow control over individual sounds even when the same audio source is played multiple times:

Sources: [demos/piano/main.cpp:91-134](), [demos/env/main.cpp:40-41]()

### Looping Audio

Audio sources can be configured to loop automatically, which is useful for background music or ambient sounds:

Sources: [demos/env/main.cpp:263-267](), [demos/piano/main.cpp:197-198]()

## Engine Cleanup

While SoLoud handles automatic cleanup when the engine is destroyed, explicit cleanup can be performed using the `deinit()` method. This ensures proper resource deallocation and backend shutdown.

Sources: Referenced implicitly in engine lifecycle patterns from [demos/env/main.cpp]() and [demos/piano/main.cpp]()

---

# Page: Core Engine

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

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AUTHORS
- demos/enumerate/main.cpp
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_internal.h
- include/soloud_openmpt.h
- include/soloud_tedsid.h
- scripts/gen_beef.py
- src/audiosource/openmpt/soloud_openmpt.cpp
- src/audiosource/openmpt/soloud_openmpt_dll.c
- src/backend/jack/soloud_jack.cpp
- src/backend/miniaudio/miniaudio.h
- src/backend/miniaudio/soloud_miniaudio.cpp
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



This document covers the core architecture of the SoLoud audio engine, focusing on the main `Soloud` class and its key subsystems. It explains how the engine is structured at the code level, including the relationships between major classes and the flow of audio data through the system.

For information about specific audio sources and formats, see [Audio Sources](#4). For details about backend implementations and platform support, see [Audio Backends](#6.1). For 3D audio functionality, see [3D Audio System](#3.3).

## Core Engine Overview

The SoLoud engine is built around a central `Soloud` class that orchestrates all audio operations. The engine follows a modular design where audio sources generate sound data, voices manage playback instances, buses handle routing and mixing, and backends provide platform-specific output.

### Main Engine Class Structure

```mermaid
classDiagram
    class Soloud {
        +AudioSourceInstance* mVoice[VOICE_COUNT]
        +AudioSourceInstance3dData m3dData[VOICE_COUNT]
        +unsigned int mMaxActiveVoices
        +unsigned int mHighestVoice
        +Filter* mFilter[FILTERS_PER_STREAM]
        +FilterInstance* mFilterInstance[FILTERS_PER_STREAM]
        +float mGlobalVolume
        +unsigned int mBackendID
        +void* mBackendData
        +init()
        +play()
        +mix_internal()
        +findFreeVoice_internal()
    }

    class AudioSource {
        +unsigned int mFlags
        +float mBaseSamplerate
        +unsigned int mChannels
        +Filter* mFilter[FILTERS_PER_STREAM]
        +createInstance()
    }

    class AudioSourceInstance {
        +unsigned int mPlayIndex
        +unsigned int mFlags
        +float mSamplerate
        +unsigned int mChannels
        +FilterInstance* mFilter[FILTERS_PER_STREAM]
        +getAudio()
        +hasEnded()
    }

    class Bus {
        +handle mChannelHandle
        +BusInstance* mInstance
        +unsigned int mResampler
        +play()
        +annexSound()
    }

    class BusInstance {
        +Bus* mParent
        +AlignedFloatBuffer mScratch
        +getAudio()
    }

    Soloud --> AudioSourceInstance : manages
    Soloud --> Bus : routes through
    AudioSource --> AudioSourceInstance : creates
    Bus --> BusInstance : contains
    AudioSourceInstance --> AudioSource : references
```

Sources: [include/soloud.h:156-592](), [include/soloud_audiosource.h:206-318](), [include/soloud_bus.h](), [src/core/soloud.cpp:99-173]()

## Audio Processing Pipeline

The engine processes audio through a well-defined pipeline that transforms audio data from sources to final output. Each stage handles specific aspects like resampling, filtering, and mixing.

### Core Processing Flow

```mermaid
flowchart TD
    AS["AudioSource::createInstance()"] --> ASI["AudioSourceInstance"]
    ASI --> GA["getAudio()"]
    GA --> RS["Resampling"]
    RS --> VF["Voice Filters"]
    VF --> PE["3D Processing & Panning"]
    PE --> VM["Voice Mixing"]
    VM --> BM["Bus Mixing"]
    BM --> GF["Global Filters"]
    GF --> CP["Clipping & Post-Scale"]
    CP --> BE["Backend Output"]
    
    subgraph "Voice Management"
        FV["findFreeVoice_internal()"]
        VH["Voice Handles"]
        PI["mPlayIndex"]
    end
    
    subgraph "Mixing Engine"
        MI["mix_internal()"]
        MVB["mixBus_internal()"]
        SC["mScratch buffers"]
    end
    
    FV --> ASI
    VH --> PE
    MI --> VM
    MVB --> BM
    SC --> RS
```

Sources: [src/core/soloud.cpp:1052-1436](), [src/core/soloud.cpp:1953-2471](), [src/core/soloud_core_basicops.cpp:32-110]()

## Voice Management System

Voices represent active audio playback instances. The engine maintains a fixed array of voice slots and uses a handle system for external reference to voices.

### Voice Handle Architecture

```mermaid
graph TD
    subgraph "Voice Array Management"
        VA["mVoice[VOICE_COUNT]"]
        HV["mHighestVoice"]
        AV["mActiveVoice[]"]
        AVC["mActiveVoiceCount"]
    end
    
    subgraph "Handle System"
        PI["mPlayIndex"]
        H["Handle = (voice + 1) | (playIndex << 12)"]
        GVFH["getVoiceFromHandle_internal()"]
        GHFV["getHandleFromVoice_internal()"]
    end
    
    subgraph "Voice Operations"
        SVP["setVoicePan_internal()"]
        SVV["setVoiceVolume_internal()"]
        SV["stopVoice_internal()"]
        FFV["findFreeVoice_internal()"]
    end
    
    subgraph "Voice Groups"
        VG["mVoiceGroup[]"]
        CVG["createVoiceGroup()"]
        AVTG["addVoiceToGroup()"]
    end
    
    VA --> H
    PI --> H
    H --> GVFH
    GHFV --> H
    GVFH --> SVP
    GVFH --> SVV
    GVFH --> SV
    FFV --> VA
    VG --> AVTG
    CVG --> VG
```

Sources: [include/soloud.h:521-523](), [src/core/soloud_core_getters.cpp:51-77](), [src/core/soloud_core_voiceops.cpp:116-138](), [src/core/soloud_core_voicegroup.cpp:31-95]()

## Bus System Architecture

The bus system provides hierarchical audio routing and mixing. Each bus can contain sub-buses and apply filters to all audio passing through it.

### Bus Hierarchy and Routing

```mermaid
graph TD
    subgraph "Root Bus"
        RB["Root Bus (handle 0)"]
        RBM["Root Bus Mixing"]
    end
    
    subgraph "Sub-Buses"
        SB1["Bus Instance 1"]
        SB2["Bus Instance 2"]
        SBN["Bus Instance N"]
    end
    
    subgraph "Voice Routing"
        V1["Voice mBusHandle=0"]
        V2["Voice mBusHandle=bus1"]
        V3["Voice mBusHandle=bus2"]
        VN["Voice mBusHandle=busN"]
    end
    
    subgraph "Bus Operations"
        BP["Bus::play()"]
        BA["Bus::annexSound()"]
        BGA["BusInstance::getAudio()"]
        MBI["mixBus_internal()"]
    end
    
    V1 --> RB
    V2 --> SB1
    V3 --> SB2
    VN --> SBN
    
    SB1 --> RBM
    SB2 --> RBM
    SBN --> RBM
    
    BP --> BA
    BGA --> MBI
    MBI --> RBM
```

Sources: [src/core/soloud_bus.cpp:121-176](), [src/core/soloud_bus.cpp:31-100](), [include/soloud_bus.h]()

## Backend Integration

The engine abstracts platform-specific audio output through a backend system. Backends are selected automatically or manually during initialization.

### Backend Architecture

```mermaid
graph TD
    subgraph "Backend Selection"
        INIT["Soloud::init()"]
        AUTO["AUTO backend detection"]
        BE["Backend enum (SDL2, WASAPI, etc)"]
    end
    
    subgraph "Backend Interface"
        BID["mBackendID"]
        BS["mBackendString"]
        BD["mBackendData"]
        BCF["mBackendCleanupFunc"]
        BPF["mBackendPauseFunc"]
        BRF["mBackendResumeFunc"]
    end
    
    subgraph "Audio Output"
        MIX["mix()"]
        MIXS16["mixSigned16()"]
        MI["mix_internal()"]
        CB["Backend Callback"]
    end
    
    subgraph "Available Backends"
        SDL1["SDL1"]
        SDL2["SDL2"]
        WASAPI["WASAPI"]
        ALSA["ALSA"]
        OPENAL["OpenAL"]
        JACK["JACK"]
        COREAUDIO["CoreAudio"]
        MINIAUDIO["MiniAudio"]
    end
    
    INIT --> AUTO
    AUTO --> BE
    BE --> BID
    BID --> BD
    BCF --> BD
    
    CB --> MIX
    MIX --> MI
    MIXS16 --> MI
    
    BE --> SDL1
    BE --> SDL2
    BE --> WASAPI
    BE --> ALSA
    BE --> OPENAL
    BE --> JACK
    BE --> COREAUDIO
    BE --> MINIAUDIO
```

Sources: [src/core/soloud.cpp:207-572](), [include/soloud.h:178-198](), [include/soloud_internal.h:32-84]()

## Filter and Effects System

Audio filters can be applied globally or per-voice. The engine supports up to `FILTERS_PER_STREAM` filters per audio stream.

### Filter Processing Chain

```mermaid
graph TD
    subgraph "Filter Types"
        GF["Global Filters"]
        VF["Voice Filters"]
        BF["Bus Filters"]
    end
    
    subgraph "Filter Classes"
        F["Filter (base)"]
        FI["FilterInstance (base)"]
        CF["Concrete Filter Types"]
        CFI["Concrete Filter Instances"]
    end
    
    subgraph "Filter Application"
        SGF["setGlobalFilter()"]
        ASF["AudioSource::setFilter()"]
        BSF["Bus::setFilter()"]
        SFP["setFilterParameter()"]
    end
    
    subgraph "Processing Pipeline"
        VA["Voice Audio"]
        VFP["Voice Filter Processing"]
        BA["Bus Audio"]
        BFP["Bus Filter Processing"]
        GA["Global Audio"]
        GFP["Global Filter Processing"]
    end
    
    F --> FI
    CF --> F
    CFI --> FI
    
    SGF --> GF
    ASF --> VF
    BSF --> BF
    
    VA --> VFP
    VFP --> BA
    BA --> BFP
    BFP --> GA
    GA --> GFP
    
    VF --> VFP
    BF --> BFP
    GF --> GFP
```

Sources: [include/soloud.h:552-554](), [include/soloud_filter.h](), [src/core/soloud_core_basicops.cpp:96-102]()

## Memory Management and Threading

The engine manages audio buffers and ensures thread safety between the audio thread and main application thread.

### Threading and Buffer Management

```mermaid
graph TD
    subgraph "Thread Safety"
        LAMI["lockAudioMutex_internal()"]
        UAMI["unlockAudioMutex_internal()"]
        ATM["mAudioThreadMutex"]
        IATM["mInsideAudioThreadMutex"]
    end
    
    subgraph "Audio Buffers"
        AFB["AlignedFloatBuffer"]
        TAFB["TinyAlignedFloatBuffer"]
        SCRATCH["mScratch"]
        OS["mOutputScratch"]
        RDB["mResampleDataBuffer"]
        RD["mResampleData[]"]
    end
    
    subgraph "Buffer Operations"
        INIT["init()"]
        CLEAR["clear()"]
        SS["mScratchSize"]
        ALIGN["16-byte alignment"]
    end
    
    LAMI --> ATM
    UAMI --> ATM
    ATM --> IATM
    
    AFB --> INIT
    AFB --> CLEAR
    TAFB --> ALIGN
    
    SCRATCH --> AFB
    OS --> AFB
    RDB --> AFB
    RD --> RDB
    
    SS --> SCRATCH
    ALIGN --> RD
```

Sources: [include/soloud.h:117-143](), [src/core/soloud.cpp:56-91](), [src/core/soloud.cpp:500-503]()

## Configuration and Constants

The engine uses several compile-time constants that define system limits and behavior.

### System Limits and Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `VOICE_COUNT` | 1024 | Maximum concurrent voices |
| `MAX_CHANNELS` | 8 | Maximum audio channels (7.1) |
| `FILTERS_PER_STREAM` | 8 | Maximum filters per audio stream |
| `SAMPLE_GRANULARITY` | 512 | Samples processed per batch |

The engine supports multiple channel configurations:
- **Mono (1)**: Single channel output
- **Stereo (2)**: Left/right channels
- **Quad (4)**: 4-channel surround
- **5.1 (6)**: 5.1 surround sound
- **7.1 (8)**: 7.1 surround sound

Sources: [include/soloud.h:82-95](), [src/core/soloud.cpp:612-702]()

---

# Page: Voice Management

# Voice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_internal.h
- include/soloud_queue.h
- include/soloud_vic.h
- src/audiosource/vic/soloud_vic.cpp
- src/core/soloud.cpp
- src/core/soloud_audiosource.cpp
- src/core/soloud_bus.cpp
- src/core/soloud_core_3d.cpp
- src/core/soloud_core_basicops.cpp
- src/core/soloud_core_faderops.cpp
- src/core/soloud_core_filterops.cpp
- src/core/soloud_core_getters.cpp
- src/core/soloud_core_setters.cpp
- src/core/soloud_core_voicegroup.cpp
- src/core/soloud_core_voiceops.cpp
- src/core/soloud_fader.cpp

</details>



Voice management is the core system in SoLoud that tracks and controls individual playing audio instances. This system handles the allocation, identification, and lifecycle management of all active sounds in the audio engine. For information about the overall engine architecture, see [Engine Architecture](#3.1). For details about 3D audio processing applied to voices, see [3D Audio System](#3.3).

## Voice Handles and Identification

SoLoud uses a handle-based system to uniquely identify playing audio instances. Each voice is assigned a `handle` when it starts playing, which applications use to control that specific sound.

### Handle Format and Generation

```mermaid
graph TD
    A["Play Index (20 bits)"] --> C["Handle Generation"]
    B["Voice Slot (12 bits)"] --> C
    C --> D["32-bit Handle"]
    D --> E["0xfffff000 = Voice Group"]
    D --> F["Other Values = Voice Handle"]
```

**Handle Format**
- **Bits 0-11**: Voice slot index (0-4095)
- **Bits 12-31**: Play index for uniqueness (0-1048575)
- **Special value 0xfffff000**: Indicates voice group handle

Voice handles are generated by combining the voice array index with a rolling play index to ensure uniqueness even after voice slots are reused.

Sources: [include/soloud.h:110](), [src/core/soloud_core_getters.cpp:51-56](), [src/core/soloud_core_getters.cpp:58-77]()

### Handle-to-Voice Conversion

The system provides internal functions to convert between handles and voice array indices:

- `getVoiceFromHandle_internal()` - Converts handle to voice array index
- `getHandleFromVoice_internal()` - Converts voice index to handle
- Handle validation through play index matching

Sources: [src/core/soloud_core_getters.cpp:51-77]()

## Voice Array and Allocation

### Voice Storage Architecture

```mermaid
graph TB
    subgraph "Soloud Class Voice Management"
        A["mVoice[VOICE_COUNT]"] --> B["AudioSourceInstance* Array"]
        C["mPlayIndex"] --> D["Rolling Counter for Handles"]
        E["mHighestVoice"] --> F["Optimization Tracking"]
        G["mMaxActiveVoices"] --> H["Voice Limit Control"]
    end
    
    subgraph "Voice Allocation"
        I["findFreeVoice_internal()"] --> J["Search for NULL slot"]
        J --> K["Stop oldest unprotected voice"]
        K --> L["Return voice index"]
    end
    
    subgraph "Voice Lifecycle"
        M["play()"] --> N["Create AudioSourceInstance"]
        N --> O["Find free voice slot"]
        O --> P["Assign to mVoice array"]
        P --> Q["Generate handle"]
    end
```

The voice management system uses a fixed-size array `mVoice[VOICE_COUNT]` where `VOICE_COUNT` is typically 1024. Each slot can hold a pointer to an `AudioSourceInstance` representing an active sound.

Sources: [include/soloud.h:521-522](), [include/soloud.h:89](), [src/core/soloud.cpp:147-150]()

### Voice Allocation Strategy

The `findFreeVoice_internal()` function implements the voice allocation strategy:

1. **Search for empty slots**: Scan the voice array for NULL pointers
2. **Track highest used voice**: Optimize searches using `mHighestVoice`
3. **Evict oldest unprotected voice**: If no free slots, stop the voice with the lowest play index that isn't marked as protected

Sources: [src/core/soloud_core_getters.cpp:309-338]()

## Voice Lifecycle Management

### Voice Creation and Initialization

```mermaid
flowchart TD
    A["AudioSource.play()"] --> B["Create AudioSourceInstance"]
    B --> C["Lock Audio Mutex"]
    C --> D["findFreeVoice_internal()"]
    D --> E["Assign AudioSourceID"]
    E --> F["Initialize Voice Instance"]
    F --> G["Setup 3D Data"]
    G --> H["Configure Filters"]
    H --> I["Generate Handle"]
    I --> J["Unlock Mutex"]
    J --> K["Return Handle"]
```

When a sound is played, the system:
1. Creates an `AudioSourceInstance` from the `AudioSource`
2. Finds a free voice slot
3. Assigns a unique `mAudioSourceID` if the source doesn't have one
4. Initializes the voice with play parameters
5. Sets up 3D audio data and filters
6. Generates and returns a unique handle

Sources: [src/core/soloud_core_basicops.cpp:32-110]()

### Voice Termination

Voices can be stopped in several ways:
- **Explicit stop**: `stop(handle)` or `stopVoice_internal()`
- **Automatic cleanup**: When audio source ends and auto-stop is enabled
- **Eviction**: When voice slots are needed for new sounds
- **Inaudible kill**: When 3D audio determines a voice is inaudible

The `stopVoice_internal()` function handles cleanup by deleting the `AudioSourceInstance` and clearing the voice slot.

Sources: [src/core/soloud_core_voiceops.cpp:116-138](), [src/core/soloud_core_basicops.cpp:153-158]()

## Voice Groups

Voice groups allow batch operations on multiple voices. They provide a way to control several sounds simultaneously.

### Voice Group Architecture

```mermaid
graph TB
    subgraph "Voice Group Storage"
        A["mVoiceGroup[]"] --> B["Array of uint* pointers"]
        C["mVoiceGroupCount"] --> D["Total allocated groups"]
    end
    
    subgraph "Group Structure"
        E["Group[0]"] --> F["Allocated size"]
        F --> G["Handle 1"]
        G --> H["Handle 2"]
        H --> I["Handle N"]
        I --> J["NULL terminator"]
    end
    
    subgraph "Group Operations"
        K["createVoiceGroup()"] --> L["0xfffff000 | index"]
        M["addVoiceToGroup()"] --> N["Append to group array"]
        O["trimVoiceGroup_internal()"] --> P["Remove invalid handles"]
    end
```

Each voice group is stored as a dynamic array where:
- First element stores the allocated size
- Subsequent elements store voice handles
- Array is NULL-terminated
- Groups can be resized as needed

Sources: [src/core/soloud_core_voicegroup.cpp:31-95](), [include/soloud.h:582-584]()

### Group Handle Format

Voice group handles use the special pattern `0xfffff000 | group_index` to distinguish them from regular voice handles. This allows the same API functions to work with both individual voices and voice groups.

Sources: [src/core/soloud_core_voicegroup.cpp:94](), [src/core/soloud_core_getters.cpp:113-114]()

## Voice Limits and Active Voice Management

### Active Voice Tracking

```mermaid
graph TB
    A["mActiveVoice[]"] --> B["List of active voice indices"]
    C["mActiveVoiceCount"] --> D["Number of active voices"]
    E["mActiveVoiceDirty"] --> F["Needs recalculation flag"]
    
    G["calcActiveVoices_internal()"] --> H["Scan mVoice array"]
    H --> I["Count non-NULL voices"]
    I --> J["Update active list"]
    
    K["Voice State Changes"] --> L["Set mActiveVoiceDirty = true"]
    L --> M["Trigger recalculation"]
```

The system maintains an optimized list of active voices to avoid scanning the entire voice array during audio mixing. The `mActiveVoiceDirty` flag indicates when this list needs updating.

Sources: [include/soloud.h:586-591](), [src/core/soloud.cpp:127-131]()

### Voice Limits

The `mMaxActiveVoices` setting controls how many voices can be active simultaneously. This limit affects:
- **Memory allocation**: Resampling buffers are allocated based on this limit
- **Performance**: Fewer active voices improve mixing performance
- **Resource management**: Prevents unlimited voice creation

When the limit is reached, the oldest unprotected voices are automatically stopped to make room for new ones.

Sources: [include/soloud.h:505-506](), [src/core/soloud_core_setters.cpp:73-92]()

## Internal Voice Operations

### Voice Parameter Control

The system provides internal functions for direct voice manipulation:

| Function | Purpose |
|----------|---------|
| `setVoiceVolume_internal()` | Set voice volume directly |
| `setVoicePan_internal()` | Set voice panning |
| `setVoicePause_internal()` | Pause/unpause voice |
| `setVoiceRelativePlaySpeed_internal()` | Change playback speed |
| `updateVoiceVolume_internal()` | Recalculate overall volume |
| `updateVoiceRelativePlaySpeed_internal()` | Recalculate overall speed |

These functions operate directly on voice array indices and assume the audio mutex is already locked.

Sources: [src/core/soloud_core_voiceops.cpp:31-162]()

### Voice State Updates

Voice state changes trigger updates to various systems:
- **Active voice list**: Set `mActiveVoiceDirty` flag
- **3D audio processing**: Update spatial calculations
- **Volume ramping**: Smooth parameter transitions to avoid audio clicks

The system uses gradual parameter changes (`mCurrentChannelVolume`) to prevent audio artifacts when voice parameters change.

Sources: [src/core/soloud_core_voiceops.cpp:104-161](), [include/soloud_audiosource.h:170-171]()

---

# Page: 3D Audio System

# 3D Audio System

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



The 3D Audio System provides spatial audio capabilities for SoLoud, enabling realistic positioning of audio sources in 3D space with distance-based attenuation, doppler effects, and multi-channel speaker positioning. This system transforms 3D coordinates into per-channel volume adjustments that create the illusion of spatial audio positioning.

For general audio mixing and processing outside of 3D positioning, see [Audio Processing](#5). For bus-based audio routing that works with 3D audio, see [Bus System](#3.4).

## Core Architecture

The 3D audio system operates through a two-phase process: data collection and audio processing, with separation between audio thread operations and 3D calculations.

```mermaid
graph TB
    subgraph "3D Audio Data Layer"
        A3DD["AudioSourceInstance3dData"]
        AL["3D Listener (m3dPosition, m3dAt, m3dUp, m3dVelocity)"]
        ASP["Speaker Positions (m3dSpeakerPosition)"]
    end
    
    subgraph "Voice Management"
        VOICES["mVoice[VOICE_COUNT]"]
        FLAGS["Voice Flags (PROCESS_3D)"]
    end
    
    subgraph "3D Processing Pipeline"
        UPDATE["update3dAudio()"]
        COLLECT["Collect 3D Voices"]
        CALC["update3dVoices_internal()"]
        APPLY["Apply to Voice Instances"]
    end
    
    subgraph "Mathematical Components"
        VEC3["vec3 (position, velocity calculations)"]
        MAT3["mat3 (listener orientation matrix)"]
        ATTEN["Attenuation Functions"]
        DOPPLER["doppler() function"]
    end
    
    VOICES --> UPDATE
    FLAGS --> COLLECT
    A3DD --> CALC
    AL --> CALC
    ASP --> CALC
    
    UPDATE --> COLLECT
    COLLECT --> CALC
    CALC --> APPLY
    APPLY --> VOICES
    
    CALC --> VEC3
    CALC --> MAT3
    CALC --> ATTEN
    CALC --> DOPPLER
```

Sources: [src/core/soloud_core_3d.cpp:177-302](), [include/soloud.h:565-580](), [include/soloud_audiosource.h:51-99]()

## 3D Listener System

The listener represents the "ears" in the 3D audio space and defines the reference point from which all 3D audio calculations are performed.

### Listener Properties

| Property | Type | Purpose |
|----------|------|---------|
| `m3dPosition[3]` | `float` | World position of listener |
| `m3dAt[3]` | `float` | Look-at direction vector |
| `m3dUp[3]` | `float` | Up orientation vector |
| `m3dVelocity[3]` | `float` | Velocity for doppler calculations |
| `m3dSoundSpeed` | `float` | Speed of sound constant (default: 343.3) |

### Coordinate System

The system supports both left-handed and right-handed coordinate systems through the `LEFT_HANDED_3D` flag. The listener orientation is converted into a transformation matrix using either `lookatLH()` or `lookatRH()` functions.

```mermaid
graph LR
    subgraph "Listener Configuration"
        POS["set3dListenerPosition()"]
        AT["set3dListenerAt()"]
        UP["set3dListenerUp()"]
        VEL["set3dListenerVelocity()"]
        PARAMS["set3dListenerParameters()"]
    end
    
    subgraph "Internal Storage"
        M3DPOS["m3dPosition[3]"]
        M3DAT["m3dAt[3]"]
        M3DUP["m3dUp[3]"]
        M3DVEL["m3dVelocity[3]"]
    end
    
    subgraph "Matrix Generation"
        FLAGS["mFlags & LEFT_HANDED_3D"]
        LH["lookatLH()"]
        RH["lookatRH()"]
        MAT["Transformation Matrix"]
    end
    
    POS --> M3DPOS
    AT --> M3DAT
    UP --> M3DUP
    VEL --> M3DVEL
    PARAMS --> M3DPOS
    PARAMS --> M3DAT
    PARAMS --> M3DUP
    PARAMS --> M3DVEL
    
    FLAGS --> LH
    FLAGS --> RH
    M3DAT --> LH
    M3DAT --> RH
    M3DUP --> LH
    M3DUP --> RH
    LH --> MAT
    RH --> MAT
```

Sources: [src/core/soloud_core_3d.cpp:527-574](), [include/soloud.h:428-437](), [src/core/soloud_core_3d.cpp:209-217]()

## 3D Audio Sources

Audio sources can be positioned in 3D space and configured with various spatial audio properties. Each voice that uses 3D processing has an associated `AudioSourceInstance3dData` structure.

### AudioSourceInstance3dData Structure

The `AudioSourceInstance3dData` class stores all 3D-related parameters for a playing audio instance:

| Field | Type | Purpose |
|-------|------|---------|
| `m3dPosition[3]` | `float` | Source position in world space |
| `m3dVelocity[3]` | `float` | Source velocity for doppler |
| `m3dMinDistance` | `float` | Distance for maximum volume |
| `m3dMaxDistance` | `float` | Distance for minimum volume |
| `m3dAttenuationModel` | `unsigned int` | Attenuation algorithm |
| `m3dAttenuationRolloff` | `float` | Rolloff factor |
| `m3dDopplerFactor` | `float` | Doppler effect multiplier |
| `mChannelVolume[MAX_CHANNELS]` | `float` | Computed per-channel volumes |

### Playing 3D Audio

3D audio is initiated through `play3d()` and `play3dClocked()` functions, which automatically set the `PROCESS_3D` flag on the voice instance:

```mermaid
graph TD
    subgraph "3D Audio Playback"
        PLAY3D["play3d()"]
        PLAY3DC["play3dClocked()"]
        PLAY["play() (with pause)"]
    end
    
    subgraph "Voice Setup"
        VOICE["Find Free Voice"]
        FLAGS["Set PROCESS_3D Flag"]
        INIT3D["Initialize m3dData[voice]"]
        SETPARAMS["set3dSourceParameters()"]
    end
    
    subgraph "Initial Processing"
        UPDATE3D["update3dVoices_internal()"]
        VOLUMES["Set Initial Channel Volumes"]
        DELAY["Calculate Distance Delay"]
    end
    
    PLAY3D --> PLAY
    PLAY3DC --> PLAY
    PLAY --> VOICE
    VOICE --> FLAGS
    FLAGS --> INIT3D
    INIT3D --> SETPARAMS
    SETPARAMS --> UPDATE3D
    UPDATE3D --> VOLUMES
    UPDATE3D --> DELAY
```

Sources: [src/core/soloud_core_3d.cpp:366-434](), [src/core/soloud_core_3d.cpp:436-509](), [src/core/soloud_audiosource.cpp:54-66]()

## Attenuation and Distance Processing

The system provides multiple attenuation models to simulate how audio volume decreases with distance from the listener.

### Attenuation Models

| Model | Enum Value | Formula | Use Case |
|-------|------------|---------|----------|
| No Attenuation | `NO_ATTENUATION` | volume = 1.0 | UI sounds, ambient |
| Inverse Distance | `INVERSE_DISTANCE` | `minDist / (minDist + rolloff * (dist - minDist))` | Realistic falloff |
| Linear Distance | `LINEAR_DISTANCE` | `1 - rolloff * (dist - minDist) / (maxDist - minDist)` | Predictable falloff |
| Exponential Distance | `EXPONENTIAL_DISTANCE` | `pow(dist / minDist, -rolloff)` | Dramatic falloff |

### Implementation

Each attenuation model is implemented as a separate function that takes distance and attenuation parameters:

```mermaid
graph TB
    subgraph "Distance Calculation"
        SRCPOS["Source Position"]
        LISTPOS["Listener Position"]
        RELATIVE["Listener Relative Check"]
        DIST["Distance Calculation"]
    end
    
    subgraph "Attenuation Selection"
        CUSTOM["Custom Attenuator?"]
        MODEL["Attenuation Model"]
        BUILTIN["Built-in Functions"]
    end
    
    subgraph "Built-in Attenuation"
        INV["attenuateInvDistance()"]
        LIN["attenuateLinearDistance()"]
        EXP["attenuateExponentialDistance()"]
    end
    
    SRCPOS --> RELATIVE
    LISTPOS --> RELATIVE
    RELATIVE --> DIST
    
    DIST --> CUSTOM
    CUSTOM -->|No| MODEL
    CUSTOM -->|Yes| ATTN["mAttenuator->attenuate()"]
    MODEL --> BUILTIN
    BUILTIN --> INV
    BUILTIN --> LIN
    BUILTIN --> EXP
```

Sources: [src/core/soloud_core_3d.cpp:156-175](), [src/core/soloud_core_3d.cpp:241-270](), [include/soloud_audiosource.h:230-240]()

## Doppler Effect

The doppler effect simulates the frequency shift that occurs when audio sources or the listener are moving. The system calculates doppler as a sample rate multiplier applied to the audio stream.

### Doppler Calculation

The `doppler()` function computes the frequency shift based on:
- Relative positions and velocities
- Speed of sound (`m3dSoundSpeed`)
- Per-source doppler factor (`m3dDopplerFactor`)

The calculation uses the classic doppler formula:
```
frequency_ratio = (sound_speed - factor * listener_velocity) / (sound_speed - factor * source_velocity)
```

The resulting `mDopplerValue` is applied as a multiplier to the voice's sample rate during audio processing.

Sources: [src/core/soloud_core_3d.cpp:143-154](), [src/core/soloud_core_3d.cpp:277](), [src/core/soloud_core_voiceops.cpp:144]()

## 3D Positioning and Panning Pipeline

The core 3D audio processing pipeline transforms world-space positions into per-channel volume adjustments for multi-channel speaker output.

```mermaid
graph TD
    subgraph "Input Data"
        VOICES["Active 3D Voices"]
        SPEAKER["Speaker Positions"]
        LISTENER["Listener Transform"]
    end
    
    subgraph "Per-Voice Processing"
        COLLISION["Custom Collider"]
        DISTANCE["Distance Attenuation"]
        DOPPLER["Doppler Calculation"]
        TRANSFORM["World to Listener Space"]
        NORMALIZE["Position Normalization"]
    end
    
    subgraph "Channel Mapping"
        SPKLOOP["For Each Speaker"]
        DOTPROD["Dot Product with Position"]
        SPKVOL["Speaker Volume = (dot + 1) / 2"]
        APPLY["Apply Overall Volume"]
    end
    
    subgraph "Output"
        CHANVOL["mChannelVolume[MAX_CHANNELS]"]
        VOICEUPDATE["Update Voice Instance"]
    end
    
    VOICES --> COLLISION
    COLLISION --> DISTANCE
    DISTANCE --> DOPPLER
    DOPPLER --> TRANSFORM
    LISTENER --> TRANSFORM
    TRANSFORM --> NORMALIZE
    NORMALIZE --> SPKLOOP
    SPEAKER --> SPKLOOP
    SPKLOOP --> DOTPROD
    DOTPROD --> SPKVOL
    SPKVOL --> APPLY
    APPLY --> CHANVOL
    CHANVOL --> VOICEUPDATE
```

### Speaker Configuration

The system pre-configures speaker positions during initialization based on channel count. Speaker positions are stored in `m3dSpeakerPosition[3 * MAX_CHANNELS]` and represent unit vectors pointing toward each speaker.

| Channels | Configuration |
|----------|---------------|
| 1 (Mono) | Single forward speaker |
| 2 (Stereo) | Left (-2,0,1), Right (2,0,1) |
| 4 (Quad) | Front L/R, Rear L/R |
| 6 (5.1) | Front L/R, Center, Sub, Rear L/R |
| 8 (7.1) | Front L/R, Center, Sub, Side L/R, Rear L/R |

Sources: [src/core/soloud_core_3d.cpp:177-302](), [src/core/soloud.cpp:612-702](), [src/core/soloud_core_3d.cpp:283-294]()

## Custom Extensions

The 3D audio system supports custom extensions through `AudioCollider` and `AudioAttenuator` interfaces, allowing applications to implement specialized spatial audio behaviors.

### AudioCollider Interface

Colliders provide custom volume modification based on 3D scene geometry:

```cpp
class AudioCollider {
public:
    virtual float collide(Soloud *aSoloud, AudioSourceInstance3dData *aAudioInstance3dData, int aUserData) = 0;
};
```

The collider's `collide()` method is called during 3D processing and should return a volume multiplier between 0 and 1.

### AudioAttenuator Interface

Attenuators replace the built-in distance attenuation with custom algorithms:

```cpp
class AudioAttenuator {
public:
    virtual float attenuate(float aDistance, float aMinDistance, float aMaxDistance, float aRolloffFactor) = 0;
};
```

### Integration Points

Custom extensions are checked during the main 3D processing loop in `update3dVoices_internal()`:

```mermaid
graph LR
    subgraph "3D Processing Loop"
        START["For Each 3D Voice"]
        COLL["Custom Collider?"]
        ATTEN["Custom Attenuator?"]
        BUILTIN["Built-in Attenuation"]
        VOLUME["Apply Volume Multipliers"]
    end
    
    START --> COLL
    COLL -->|Yes| COLLCALL["mCollider->collide()"]
    COLL -->|No| ATTEN
    COLLCALL --> ATTEN
    ATTEN -->|Yes| ATTENCALL["mAttenuator->attenuate()"]
    ATTEN -->|No| BUILTIN
    ATTENCALL --> VOLUME
    BUILTIN --> VOLUME
```

Sources: [include/soloud_audiosource.h:38-49](), [src/core/soloud_core_3d.cpp:225-270](), [src/core/soloud_audiosource.cpp:321-330]()

---

# Page: Bus System

# Bus System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/megademo/main.cpp
- demos/megademo/radiogaga.cpp
- demos/megademo/speakers.cpp
- demos/megademo/thebutton.cpp
- demos/megademo/wavformats.cpp
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_bus.h
- include/soloud_duckfilter.h
- include/soloud_internal.h
- src/audiosource/tedsid/sid.h
- src/core/soloud.cpp
- src/core/soloud_audiosource.cpp
- src/core/soloud_bus.cpp
- src/core/soloud_core_3d.cpp
- src/core/soloud_core_basicops.cpp
- src/core/soloud_core_getters.cpp
- src/core/soloud_core_setters.cpp
- src/core/soloud_core_voicegroup.cpp
- src/core/soloud_core_voiceops.cpp
- src/filter/soloud_duckfilter.cpp

</details>



The bus system provides hierarchical audio routing and mixing capabilities in SoLoud, allowing you to group audio sources together and apply collective processing, effects, and volume control. Buses act as intermediate mixing points between individual audio sources and the final output, enabling complex audio routing scenarios and efficient management of related sounds.

For information about individual voice management, see [Voice Management](#3.2). For details about audio filters that can be applied to buses, see [Audio Filters](#5.1).

## Core Architecture

The bus system implements a hierarchical audio routing structure where the main SoLoud engine contains a root bus (handle 0), and additional buses can be created to organize and process groups of audio sources.

### Bus Class Hierarchy

```mermaid
classDiagram
    AudioSource <|-- Bus
    AudioSourceInstance <|-- BusInstance
    
    class AudioSource {
        +createInstance()
        +setFilter()
        +mFlags
        +mChannels
    }
    
    class Bus {
        +play()
        +playClocked()
        +play3d()
        +annexSound()
        +setFilter()
        +setChannels()
        +setVisualizationEnable()
        +mInstance: BusInstance*
        +mChannelHandle: unsigned int
        +mResampler: unsigned int
    }
    
    class AudioSourceInstance {
        +getAudio()
        +hasEnded()
        +mBusHandle: unsigned int
    }
    
    class BusInstance {
        +getAudio()
        +hasEnded()
        +mParent: Bus*
        +mScratch: AlignedFloatBuffer
        +mVisualizationWaveData[256]
    }
```

Sources: [include/soloud_bus.h:52-101](), [include/soloud_audiosource.h:206-318]()

### Audio Routing Flow

```mermaid
flowchart TD
    AudioSources["Audio Sources<br/>(Wav, Speech, etc.)"] --> VoiceInstances["AudioSourceInstance<br/>mBusHandle"]
    
    VoiceInstances --> RootBus["Root Bus<br/>handle = 0"]
    VoiceInstances --> CustomBus1["Custom Bus 1<br/>mChannelHandle"]
    VoiceInstances --> CustomBus2["Custom Bus 2<br/>mChannelHandle"]
    
    CustomBus1 --> BusInstance1["BusInstance::getAudio()<br/>calls mixBus_internal()"]
    CustomBus2 --> BusInstance2["BusInstance::getAudio()<br/>calls mixBus_internal()"]
    
    BusInstance1 --> RootBus
    BusInstance2 --> RootBus
    
    RootBus --> SoloudMixer["Soloud::mix_internal()<br/>Final Output"]
    
    BusFilters["Bus Filters<br/>setFilter()"] --> BusInstance1
    BusFilters --> BusInstance2
```

Sources: [src/core/soloud_bus.cpp:43-100](), [src/core/soloud.cpp:1467-1470]()

## Key Classes and Components

### Bus Class

The `Bus` class serves as the primary interface for creating and managing audio buses. It inherits from `AudioSource`, allowing buses to be treated as audio sources themselves for hierarchical routing.

| Method | Purpose | Key Implementation |
|--------|---------|-------------------|
| `play()` | Route audio through bus | Calls `mSoloud->play()` with `mChannelHandle` |
| `annexSound()` | Move existing voice to bus | Sets `mVoice[ch]->mBusHandle = mChannelHandle` |
| `setFilter()` | Apply effects to bus | Creates `FilterInstance` for bus processing |
| `findBusHandle()` | Locate bus in voice array | Searches `mSoloud->mVoice[]` for `mInstance` |

Sources: [src/core/soloud_bus.cpp:162-234](), [include/soloud_bus.h:52-101]()

### BusInstance Class

The `BusInstance` class handles the actual audio processing and mixing for a bus during runtime.

| Member | Purpose | Usage |
|--------|---------|-------|
| `mParent` | Reference to Bus | Links instance back to Bus configuration |
| `mScratch` | Audio buffer | Temporary storage for `mixBus_internal()` |
| `mVisualizationWaveData` | FFT/wave data | Populated when visualization enabled |
| `mVisualizationChannelVolume` | Per-channel levels | Volume monitoring per output channel |

Sources: [src/core/soloud_bus.cpp:31-119](), [include/soloud_bus.h:34-50]()

## Audio Mixing Process

### Bus Audio Generation

The core audio mixing for buses occurs in `BusInstance::getAudio()`, which delegates to the engine's `mixBus_internal()` method:

```mermaid
sequenceDiagram
    participant BE as "Backend"
    participant SE as "SoLoud Engine"
    participant BI as "BusInstance"
    participant SM as "mixBus_internal()"
    
    BE->>SE: Request audio samples
    SE->>BI: getAudio(buffer, samples)
    BI->>SM: mixBus_internal(buffer, samples, mChannelHandle)
    SM->>SM: Process voices with matching mBusHandle
    SM->>BI: Return mixed audio
    BI->>BI: Apply visualization if enabled
    BI->>SE: Return processed samples
    SE->>BE: Final mixed output
```

Sources: [src/core/soloud_bus.cpp:43-57](), [src/core/soloud.cpp:1467-1470]()

### Voice-to-Bus Assignment

Audio sources are routed to buses through the `mBusHandle` member in `AudioSourceInstance`:

```mermaid
flowchart LR
    Voice1["Voice[0]<br/>mBusHandle = 0"] --> Root["Root Bus"]
    Voice2["Voice[1]<br/>mBusHandle = 0x1001"] --> Bus1["Custom Bus 1"]
    Voice3["Voice[2]<br/>mBusHandle = 0x1001"] --> Bus1
    Voice4["Voice[3]<br/>mBusHandle = 0x1002"] --> Bus2["Custom Bus 2"]
    
    Bus1 --> Root
    Bus2 --> Root
```

Sources: [src/core/soloud_core_basicops.cpp:58-61](), [include/soloud_audiosource.h:174-175]()

## Bus Operations

### Creating and Managing Buses

Buses are created as `AudioSource` objects and must be played through the main engine to become active:

```cpp
// Bus creation pattern from demos
SoLoud::Bus musicBus;
SoLoud::Bus speechBus;

// Initialize and play buses
handle musicHandle = gSoloud.play(musicBus);
handle speechHandle = gSoloud.play(speechBus);
```

Sources: [demos/megademo/radiogaga.cpp:46-47](), [demos/megademo/radiogaga.cpp:145-146]()

### Routing Audio Through Buses

Audio can be routed through buses in several ways:

| Method | Usage | Implementation |
|--------|-------|----------------|
| Direct play | `bus.play(audioSource)` | Sets voice `mBusHandle` during creation |
| Annexing | `bus.annexSound(voiceHandle)` | Changes existing voice's `mBusHandle` |
| Initial routing | `soloud.play(audio, vol, pan, paused, busHandle)` | Routes during voice creation |

Sources: [src/core/soloud_bus.cpp:162-176](), [src/core/soloud_bus.cpp:228-234](), [src/core/soloud_core_basicops.cpp:32-110]()

### Bus Configuration

Buses support various configuration options:

```cpp
// Channel configuration
bus.setChannels(6);  // 5.1 surround

// Resampling quality
bus.setResampler(Soloud::RESAMPLER_CATMULLROM);

// Visualization data
bus.setVisualizationEnable(true);

// Filter application
bus.setFilter(0, &myFilter);
```

Sources: [src/core/soloud_bus.cpp:257-263](), [src/core/soloud_bus.cpp:351-355](), [src/core/soloud_bus.cpp:265-275](), [src/core/soloud_bus.cpp:236-255]()

## Visualization and Monitoring

### Bus-Specific Visualization

Buses can collect visualization data independently from the main engine:

| Method | Data Type | Purpose |
|--------|-----------|---------|
| `calcFFT()` | 256 float FFT bins | Frequency spectrum analysis |
| `getWave()` | 256 float samples | Waveform visualization |
| `getApproximateVolume()` | Per-channel volume | Level monitoring |
| `getActiveVoiceCount()` | Voice count | Performance monitoring |

Sources: [src/core/soloud_bus.cpp:277-304](), [src/core/soloud_bus.cpp:306-317](), [src/core/soloud_bus.cpp:319-331](), [src/core/soloud_bus.cpp:333-344]()

### Visualization Data Flow

```mermaid
flowchart TD
    Voices["Active Voices<br/>on Bus"] --> Mix["BusInstance::getAudio()"]
    Mix --> Check{"Visualization<br/>Enabled?"}
    Check -->|Yes| Collect["Collect Wave Data<br/>mVisualizationWaveData[256]"]
    Check -->|No| Output["Audio Output Only"]
    Collect --> CalcVol["Calculate Channel Volumes<br/>mVisualizationChannelVolume[]"]
    CalcVol --> Store["Store for User Access"]
    Store --> UserAPI["Bus::getWave()<br/>Bus::calcFFT()"]
```

Sources: [src/core/soloud_bus.cpp:60-98](), [src/core/soloud_bus.cpp:277-331]()

## Integration with SoLoud Engine

### Engine-Level Bus Support

The main `Soloud` engine integrates with the bus system through several key mechanisms:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `mixBus_internal()` | Mix voices for specific bus | Processes voices with matching `mBusHandle` |
| Voice routing | Direct voices to buses | Uses `mBusHandle` in `AudioSourceInstance` |
| Handle management | Track bus instances | Buses use standard voice handle system |

Sources: [src/core/soloud.cpp:1467-1470](), [include/soloud_audiosource.h:174-175](), [src/core/soloud_bus.cpp:146-160]()

### Root Bus Concept

All audio ultimately flows through the root bus (handle 0), creating a tree structure:

```mermaid
graph TD
    Root["Root Bus<br/>handle = 0<br/>Final Mix Output"]
    
    Direct["Direct Voices<br/>mBusHandle = 0"] --> Root
    
    MusicBus["Music Bus<br/>mChannelHandle = 0x1001"] --> Root
    SpeechBus["Speech Bus<br/>mChannelHandle = 0x1002"] --> Root
    EffectsBus["Effects Bus<br/>mChannelHandle = 0x1003"] --> Root
    
    Music1["Music Track 1"] --> MusicBus
    Music2["Music Track 2"] --> MusicBus
    
    Speech1["Speech Sample"] --> SpeechBus
    Speech2["Voice Over"] --> SpeechBus
    
    Effect1["Sound Effect"] --> EffectsBus
    Effect2["Ambient Sound"] --> EffectsBus
```

Sources: [src/core/soloud_core_basicops.cpp:60](), [demos/megademo/radiogaga.cpp:46-47]()

---

# Page: Audio Sources

# Audio Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_error.h
- include/soloud_file.h
- include/soloud_file_hack_off.h
- include/soloud_file_hack_on.h
- include/soloud_internal.h
- include/soloud_speech.h
- include/soloud_wav.h
- include/soloud_wavstream.h
- src/audiosource/speech/soloud_speech.cpp
- src/audiosource/wav/soloud_wav.cpp
- src/audiosource/wav/soloud_wavstream.cpp
- src/core/soloud.cpp
- src/core/soloud_audiosource.cpp
- src/core/soloud_bus.cpp
- src/core/soloud_core_3d.cpp
- src/core/soloud_core_basicops.cpp
- src/core/soloud_core_getters.cpp
- src/core/soloud_core_setters.cpp
- src/core/soloud_core_voicegroup.cpp
- src/core/soloud_core_voiceops.cpp
- src/core/soloud_file.cpp

</details>



Audio Sources are the fundamental building blocks that provide audio content to the SoLoud engine. They represent different types of audio generators, from file-based sounds to real-time synthesis, and handle the creation of playable instances that feed into the audio mixing pipeline.

For information about the core engine that manages these sources, see [Core Engine](#3). For details on audio processing and effects applied to source output, see [Audio Processing](#5).

## System Architecture

The Audio Sources system follows a factory pattern where `AudioSource` classes create `AudioSourceInstance` objects that generate actual audio data during playback.

**Audio Source Class Hierarchy:**

```mermaid
classDiagram
    class AudioSource {
        +createInstance() AudioSourceInstance*
        +mBaseSamplerate : float
        +mChannels : unsigned int
        +mFlags : unsigned int
        +mVolume : float
        +setLooping(bool)
        +setVolume(float)
        +stop()
    }
    
    class AudioSourceInstance {
        +getAudio(float*, unsigned int, unsigned int) : unsigned int
        +hasEnded() : bool
        +seek(time, float*, unsigned int) : result
        +rewind() : result
        +mChannels : unsigned int
        +mSamplerate : float
        +mStreamTime : time
        +mFlags : unsigned int
    }
    
    class Wav {
        +load(const char*) : result
        +loadMem(unsigned char*, unsigned int) : result
        +mData : float*
        +mSampleCount : unsigned int
    }
    
    class WavStream {
        +load(const char*) : result
        +mFilename : char*
        +mMemFile : File*
        +mStreamFile : File*
    }
    
    class Speech {
        +setText(const char*)
        +mText : char*
        +mBaseFrequency : float
        +mBaseSpeed : float
    }
    
    class WavInstance {
        +mParent : Wav*
        +mOffset : unsigned int
    }
    
    class WavStreamInstance {
        +mParent : WavStream*
        +mFile : File*
        +mCodec : union
    }
    
    class SpeechInstance {
        +mParent : Speech*
        +mSynth : darray
    }
    
    AudioSource <|-- Wav
    AudioSource <|-- WavStream  
    AudioSource <|-- Speech
    AudioSourceInstance <|-- WavInstance
    AudioSourceInstance <|-- WavStreamInstance
    AudioSourceInstance <|-- SpeechInstance
    Wav --> WavInstance : creates
    WavStream --> WavStreamInstance : creates
    Speech --> SpeechInstance : creates
```

**Audio Source Instance Lifecycle:**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Soloud as "Soloud"
    participant Source as "AudioSource"
    participant Instance as "AudioSourceInstance"
    participant Mixer as "Audio Mixer"
    
    App->>Soloud: play(audioSource)
    Soloud->>Source: createInstance()
    Source->>Instance: new Instance()
    Instance-->>Source: instance
    Source-->>Soloud: instance
    Soloud->>Soloud: findFreeVoice_internal()
    Soloud->>Instance: init(source, playIndex)
    
    loop Audio Processing
        Mixer->>Instance: getAudio(buffer, samples, bufferSize)
        Instance->>Instance: generate/decode audio
        Instance-->>Mixer: samples written
        Mixer->>Instance: hasEnded()
        Instance-->>Mixer: boolean
    end
    
    Soloud->>Instance: delete instance
```

Sources: [include/soloud_audiosource.h:25-353](), [src/core/soloud_audiosource.cpp:27-352](), [src/core/soloud_core_basicops.cpp:32-110]()

## Base Classes

### AudioSource

The `AudioSource` class serves as the abstract base class for all audio content providers. It defines the interface for creating instances and managing source-level properties.

| Property | Type | Purpose |
|----------|------|---------|
| `mBaseSamplerate` | `float` | Native sample rate of the audio content |
| `mChannels` | `unsigned int` | Number of audio channels (1=mono, 2=stereo, etc.) |
| `mFlags` | `unsigned int` | Behavioral flags (looping, 3D processing, etc.) |
| `mVolume` | `float` | Default volume for created instances |
| `mFilter` | `Filter*[8]` | Per-source audio filters |

Key flags include:
- `SHOULD_LOOP` - Instances loop by default
- `SINGLE_INSTANCE` - Only one instance can play at a time  
- `PROCESS_3D` - Enable 3D spatial processing
- `INAUDIBLE_KILL` - Stop when inaudible
- `DISABLE_AUTOSTOP` - Don't auto-stop when finished

Sources: [include/soloud_audiosource.h:206-353](), [src/core/soloud_audiosource.cpp:184-352]()

### AudioSourceInstance  

The `AudioSourceInstance` class represents a runtime playing instance of an audio source. Each call to `Soloud::play()` creates a new instance.

**Core Interface:**
- `getAudio()` - Generates audio samples for mixing
- `hasEnded()` - Reports when playback is complete
- `seek()` - Seeks to a specific time position
- `rewind()` - Resets to the beginning

**State Management:**
- `mStreamTime` - Total time the instance has played
- `mStreamPosition` - Current position in the audio stream
- `mSamplerate` - Current playback sample rate (affected by speed changes)
- `mChannelVolume[]` - Per-channel volume levels for panning

Sources: [include/soloud_audiosource.h:102-201](), [src/core/soloud_audiosource.cpp:68-181]()

## File-Based Audio Sources

### Wav - Preloaded Audio Files

The `Wav` class loads entire audio files into memory for low-latency playback. It supports multiple formats through integrated decoders.

**Supported Formats:**
- WAV (via dr_wav)
- OGG Vorbis (via stb_vorbis) 
- MP3 (via dr_mp3)
- FLAC (via dr_flac)

**Loading Methods:**
```cpp
// From file path
wav.load("sound.wav");

// From memory buffer  
wav.loadMem(data, length, copy, takeOwnership);

// From raw audio data
wav.loadRawWave(floatData, samples, samplerate, channels);
```

The `WavInstance` class provides playback by copying samples from the preloaded buffer with offset tracking.

Sources: [include/soloud_wav.h:25-60](), [src/audiosource/wav/soloud_wav.cpp:36-397]()

### WavStream - Streaming Audio Files

The `WavStream` class streams audio files from disk without loading them entirely into memory, suitable for music and long audio files.

**Format Detection:**
The system automatically detects formats by examining file headers:
- `MAKEDWORD('R','I','F','F')` for WAV
- `MAKEDWORD('O','g','g','S')` for OGG  
- `MAKEDWORD('f','L','a','C')` for FLAC
- MP3 detected by attempting decode

**Streaming Architecture:**
```mermaid
graph TD
    File["File*"] --> WavStreamInstance["WavStreamInstance"]
    WavStreamInstance --> Codec["Codec Union"]
    Codec --> OGG["stb_vorbis*"]
    Codec --> FLAC["drflac*"] 
    Codec --> MP3["drmp3*"]
    Codec --> WAV["drwav*"]
    
    OGG --> Buffer["Audio Buffer"]
    FLAC --> Buffer
    MP3 --> Buffer
    WAV --> Buffer
    Buffer --> Mixer["Audio Mixer"]
```

Each `WavStreamInstance` maintains its own file handle and decoder state, allowing multiple simultaneous streams of the same file.

Sources: [include/soloud_wavstream.h:25-107](), [src/audiosource/wav/soloud_wavstream.cpp:36-680]()

## Synthesized Audio Sources

### Speech - Text-to-Speech Synthesis

The `Speech` class provides real-time text-to-speech synthesis using the Klatt synthesizer algorithm.

**Configuration Parameters:**
- `mBaseFrequency` - Fundamental frequency (pitch)
- `mBaseSpeed` - Speaking rate 
- `mBaseDeclination` - Pitch declination over time
- `mBaseWaveform` - Vocal tract waveform type

**Text Processing:**
The synthesizer processes text through phoneme conversion and generates audio using formant synthesis. The `SpeechInstance` maintains synthesis state and generates samples on-demand.

Sources: [include/soloud_speech.h:25-68](), [src/audiosource/speech/soloud_speech.cpp:29-161]()

## 3D Audio Integration

Audio sources can be enhanced with 3D spatial processing through the `AudioSourceInstance3dData` class, which maintains spatial state separate from the main audio thread.

**3D Properties:**
- Position and velocity vectors
- Distance attenuation parameters  
- Doppler effect configuration
- Custom colliders and attenuators

**Processing Pipeline:**
```mermaid
graph LR
    Source["AudioSource"] --> Instance["AudioSourceInstance"]
    Instance --> Data3D["AudioSourceInstance3dData"]
    Data3D --> Position["3D Position"]
    Data3D --> Attenuation["Distance Attenuation"]
    Data3D --> Doppler["Doppler Effect"]
    
    Position --> Speaker["Speaker Mapping"]
    Attenuation --> Volume["Volume Calculation"]
    Doppler --> Pitch["Pitch Adjustment"]
    
    Speaker --> Output["Audio Output"]
    Volume --> Output
    Pitch --> Output
```

The 3D processing occurs outside the audio mutex to avoid blocking the audio thread, with results applied during mixing.

Sources: [include/soloud_audiosource.h:51-99](), [src/core/soloud_audiosource.cpp:30-66](), [src/core/soloud_core_3d.cpp:177-509]()

## Instance Management

The SoLoud engine manages audio source instances through a voice allocation system. Each instance occupies a voice slot and is tracked by handle.

**Voice Allocation:**
1. `Soloud::findFreeVoice_internal()` locates available slots
2. Oldest unprotected voices are stopped when needed
3. Handles encode voice index and play index for validation

**Cleanup and Lifecycle:**
- Instances auto-stop when `hasEnded()` returns true
- Manual stopping via `Soloud::stop(handle)`
- Source destruction stops all instances via `AudioSource::stop()`

Sources: [src/core/soloud_core_basicops.cpp:32-187](), [src/core/soloud_core_getters.cpp:309-354]()

---

# Page: File-Based Audio Sources

# File-Based Audio Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/soloud_error.h
- include/soloud_file.h
- include/soloud_file_hack_off.h
- include/soloud_file_hack_on.h
- include/soloud_speech.h
- include/soloud_wav.h
- include/soloud_wavstream.h
- src/audiosource/speech/soloud_speech.cpp
- src/audiosource/wav/dr_flac.h
- src/audiosource/wav/dr_impl.cpp
- src/audiosource/wav/dr_mp3.h
- src/audiosource/wav/dr_wav.h
- src/audiosource/wav/soloud_wav.cpp
- src/audiosource/wav/soloud_wavstream.cpp
- src/audiosource/wav/stb_vorbis.c
- src/core/soloud_file.cpp

</details>



## Purpose and Scope

This document covers SoLoud's file-based audio sources that load and play audio files in various formats. These audio sources provide two main approaches: in-memory loading for smaller files and streaming for larger files or memory-constrained environments.

For information about synthesized audio sources like BasicWave and SFXR, see [Synthesized Audio Sources](#4.2). For speech synthesis capabilities, see [Speech Synthesis](#4.4).

## Overview

SoLoud provides two primary classes for file-based audio playback:

| Class | Purpose | Memory Usage | Performance |
|-------|---------|--------------|-------------|
| `Wav` | In-memory audio loading | High (entire file) | Fast random access |
| `WavStream` | Streaming audio playback | Low (buffer only) | Sequential access |

Both classes support multiple audio formats through integrated third-party decoders and use SoLoud's file abstraction system for flexible data sources.

## Audio Source Class Hierarchy

```mermaid
classDiagram
    class AudioSource {
        +createInstance()
        +getLength()
    }
    
    class Wav {
        +float* mData
        +unsigned int mSampleCount
        +load(filename)
        +loadMem(memory)
        +loadFile(File*)
        +loadRawWave()
    }
    
    class WavStream {
        +char* mFilename
        +File* mMemFile
        +File* mStreamFile
        +int mFiletype
        +load(filename)
        +loadMem(memory)
        +loadFile(File*)
    }
    
    class WavInstance {
        +Wav* mParent
        +unsigned int mOffset
        +getAudio()
        +rewind()
        +hasEnded()
    }
    
    class WavStreamInstance {
        +WavStream* mParent
        +File* mFile
        +codec mCodec
        +getAudio()
        +rewind()
        +hasEnded()
    }
    
    AudioSource <|-- Wav
    AudioSource <|-- WavStream
    AudioSourceInstance <|-- WavInstance
    AudioSourceInstance <|-- WavStreamInstance
    Wav --> WavInstance : creates
    WavStream --> WavStreamInstance : creates
```

Sources: [include/soloud_wav.h:49-71](), [include/soloud_wavstream.h:79-104](), [src/audiosource/wav/soloud_wav.cpp:38-47](), [src/audiosource/wav/soloud_wavstream.cpp:47-69]()

## Wav Class - In-Memory Loading

The `Wav` class loads entire audio files into memory as floating-point PCM data. This approach provides fast random access and is suitable for sound effects, short music clips, and applications where memory usage is not a constraint.

### Memory Layout

```mermaid
graph TD
    subgraph "Wav Object"
        WavData["float* mData<br/>Interleaved PCM samples"]
        SampleCount["unsigned int mSampleCount<br/>Total frames"]
        Channels["unsigned int mChannels<br/>Channel count"]
        SampleRate["float mBaseSamplerate<br/>Original sample rate"]
    end
    
    subgraph "Memory Organization"
        Channel0["Channel 0 samples<br/>[0, frames)"]
        Channel1["Channel 1 samples<br/>[frames, 2*frames)"]
        ChannelN["Channel N samples<br/>[N*frames, (N+1)*frames)"]
    end
    
    WavData --> Channel0
    WavData --> Channel1
    WavData --> ChannelN
```

Sources: [include/soloud_wav.h:57-58](), [src/audiosource/wav/soloud_wav.cpp:111-114]()

### Loading Methods

The `Wav` class provides multiple loading methods:

| Method | Source | Use Case |
|--------|--------|----------|
| `load(filename)` | File path | Standard file loading |
| `loadMem(data, length)` | Memory buffer | Embedded audio data |
| `loadFile(File*)` | File object | Custom file sources |
| `loadRawWave()` | Raw PCM data | Procedural audio |

### Format Detection Flow

```mermaid
flowchart TD
    Start["File/Memory Input"] --> ReadHeader["Read first 4 bytes"]
    ReadHeader --> CheckOgg{"Magic == 'OggS'?"}
    CheckOgg -->|Yes| LoadOgg["loadogg()<br/>stb_vorbis decoder"]
    CheckOgg -->|No| CheckRIFF{"Magic == 'RIFF'?"}
    CheckRIFF -->|Yes| LoadWav["loadwav()<br/>dr_wav decoder"]
    CheckRIFF -->|No| CheckFLAC{"Magic == 'fLaC'?"}
    CheckFLAC -->|Yes| LoadFLAC["loadflac()<br/>dr_flac decoder"]
    CheckFLAC -->|No| TryMP3["Try loadmp3()<br/>dr_mp3 decoder"]
    TryMP3 --> CheckMP3{"MP3 decode success?"}
    CheckMP3 -->|Yes| Success["Return SO_NO_ERROR"]
    CheckMP3 -->|No| Fail["Return FILE_LOAD_FAILED"]
    LoadOgg --> Success
    LoadWav --> Success  
    LoadFLAC --> Success
```

Sources: [src/audiosource/wav/soloud_wav.cpp:266-292](), [src/audiosource/wav/soloud_wav.cpp:94-133]()

## WavStream Class - Streaming Playback

The `WavStream` class streams audio data from files or memory, decoding only what is needed for immediate playback. This approach minimizes memory usage and enables playback of large audio files.

### Streaming Architecture

```mermaid
graph TD
    subgraph "WavStream Setup"
        FileSrc["File Source<br/>(filename/memory/File*)"]
        FileType["int mFiletype<br/>(WAV/OGG/FLAC/MP3)"]
        SampleInfo["Sample count, rate, channels"]
    end
    
    subgraph "WavStreamInstance Runtime"
        FileHandle["File* mFile<br/>Per-instance file handle"]
        Codec["union codec<br/>Format-specific decoder"]
        Buffer["Decode buffer<br/>512-frame chunks"]
    end
    
    subgraph "Codec Union"
        stb_vorbis["stb_vorbis* mOgg"]
        drflac["drflac* mFlac"] 
        drmp3["drmp3* mMp3"]
        drwav["drwav* mWav"]
    end
    
    FileSrc --> FileType
    FileType --> SampleInfo
    WavStream --> WavStreamInstance
    FileHandle --> Codec
    Codec --> stb_vorbis
    Codec --> drflac
    Codec --> drmp3
    Codec --> drwav
```

Sources: [include/soloud_wavstream.h:47-69](), [src/audiosource/wav/soloud_wavstream.cpp:83-178](), [include/soloud_wavstream.h:52-58]()

### Streaming Data Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Engine as SoLoud Engine
    participant Instance as WavStreamInstance
    participant Decoder as Format Decoder
    participant File as File System

    App->>Engine: play(wavstream)
    Engine->>Instance: createInstance()
    Instance->>File: open file handle
    Instance->>Decoder: initialize decoder
    
    loop Audio Processing
        Engine->>Instance: getAudio(buffer, samples)
        Instance->>Decoder: decode 512-frame chunk
        Decoder->>File: read compressed data
        File-->>Decoder: return data
        Decoder-->>Instance: return PCM samples
        Instance->>Instance: channel deinterleaving
        Instance-->>Engine: return processed audio
    end
```

Sources: [src/audiosource/wav/soloud_wavstream.cpp:240-340](), [src/audiosource/wav/soloud_wavstream.cpp:83-178]()

## Supported Audio Formats

SoLoud's file-based audio sources support multiple formats through integrated third-party decoders:

| Format | Decoder | File Extensions | Features |
|--------|---------|----------------|----------|
| WAV | dr_wav | .wav | Uncompressed PCM, various bit depths |
| OGG Vorbis | stb_vorbis | .ogg | Lossy compression, streaming |
| FLAC | dr_flac | .flac | Lossless compression |
| MP3 | dr_mp3 | .mp3 | Lossy compression, ubiquitous |

### Decoder Integration

```mermaid
graph LR
    subgraph "SoLoud Audio Sources"
        Wav["Wav Class"]
        WavStream["WavStream Class"]
    end
    
    subgraph "Third-Party Decoders"
        dr_wav["dr_wav.h<br/>WAV decoder"]
        stb_vorbis["stb_vorbis.c<br/>OGG Vorbis decoder"]
        dr_flac["dr_flac.h<br/>FLAC decoder"]
        dr_mp3["dr_mp3.h<br/>MP3 decoder"]
    end
    
    subgraph "Implementation"
        dr_impl["dr_impl.cpp<br/>Decoder implementations"]
    end
    
    Wav --> dr_wav
    Wav --> stb_vorbis
    Wav --> dr_flac
    Wav --> dr_mp3
    
    WavStream --> dr_wav
    WavStream --> stb_vorbis
    WavStream --> dr_flac
    WavStream --> dr_mp3
    
    dr_impl --> dr_wav
    dr_impl --> stb_vorbis
    dr_impl --> dr_flac
    dr_impl --> dr_mp3
```

Sources: [src/audiosource/wav/dr_impl.cpp:1-14](), [src/audiosource/wav/soloud_wav.cpp:31-34](), [src/audiosource/wav/soloud_wavstream.cpp:29-34]()

## File System Abstraction

Both `Wav` and `WavStream` use SoLoud's file abstraction system, which provides a unified interface for different data sources:

### File Class Hierarchy

```mermaid
classDiagram
    class File {
        <<abstract>>
        +read(buffer, bytes)
        +length()
        +seek(offset)
        +pos()
        +eof()
    }
    
    class DiskFile {
        +FILE* mFileHandle
        +open(filename)
        +getFilePtr()
    }
    
    class MemoryFile {
        +unsigned char* mDataPtr
        +unsigned int mDataLength
        +unsigned int mOffset
        +bool mDataOwned
        +openMem(data, length)
        +openFileToMem(File*)
    }
    
    File <|-- DiskFile
    File <|-- MemoryFile
```

Sources: [include/soloud_file.h:35-49](), [include/soloud_file.h:51-66](), [include/soloud_file.h:68-87]()

### Data Source Options

| Source Type | Implementation | Use Case |
|-------------|----------------|----------|
| File path | `DiskFile` | Standard filesystem access |
| Memory buffer | `MemoryFile` | Embedded resources, network data |
| Custom File | User `File` subclass | Virtual filesystems, compression |

## Usage Patterns

### Wav Class Example Pattern
```cpp
// Load entire file into memory
Wav sound;
result res = sound.load("explosion.wav");
if (res == SO_NO_ERROR) {
    int handle = soloud.play(sound);
}
```

### WavStream Class Example Pattern  
```cpp
// Stream large audio file
WavStream music;
result res = music.load("background_music.ogg");
if (res == SO_NO_ERROR) {
    int handle = soloud.play(music);
}
```

### Memory Loading Pattern
```cpp
// Load from memory buffer
unsigned char* audioData = getEmbeddedAudio();
unsigned int dataLength = getEmbeddedAudioLength();

Wav sound;
result res = sound.loadMem(audioData, dataLength, false, false);
```

Sources: [src/audiosource/wav/soloud_wav.cpp:294-304](), [src/audiosource/wav/soloud_wavstream.cpp:514-541](), [src/audiosource/wav/soloud_wav.cpp:306-315]()

---

# Page: Synthesized Audio Sources

# Synthesized Audio Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/megademo/monotone.cpp
- demos/piano/main.cpp
- demos/piano/soloud_adsr.h
- demos/piano/soloud_basicwave.cpp
- demos/piano/soloud_basicwave.h
- demos/piano/soloud_padsynth.cpp
- demos/piano/soloud_padsynth.h
- include/soloud_c.h
- include/soloud_misc.h
- include/soloud_monotone.h
- include/soloud_sfxr.h
- src/audiosource/monotone/soloud_monotone.cpp
- src/audiosource/sfxr/soloud_sfxr.cpp
- src/c_api/soloud.def
- src/c_api/soloud_c.cpp
- src/core/soloud_misc.cpp
- src/tools/codegen/main.cpp

</details>



This section covers SoLoud's synthesized audio sources that generate audio content algorithmically rather than loading from files. These sources create audio through mathematical synthesis, procedural generation, and algorithmic composition.

For file-based audio playback, see [File-Based Audio Sources](#4.1). For retro computer sound chip emulation, see [Chip Emulation Audio Sources](#4.3).

## Overview

SoLoud provides several types of synthesized audio sources that generate sound programmatically:

| Source Type | Purpose | Key Features |
|-------------|---------|--------------|
| `Monotone` | Tracker-style music playback | Pattern-based sequencing, multiple channels, effects |
| `Sfxr` | Procedural sound effects | Parameter-driven synthesis, presets, real-time generation |
| `BasicWave` | Basic waveform synthesis | Simple oscillators, ADSR envelopes, superwave mode |
| `generatePadsynth()` | Wavetable synthesis | PADsynth algorithm, harmonic control, FFT-based |

## Architecture Overview

```mermaid
graph TD
    subgraph "Synthesized Audio Sources"
        MONOTONE["Monotone<br/>Tracker Music"]
        SFXR["Sfxr<br/>Sound Effects"]
        BASICWAVE["BasicWave<br/>Oscillators"]
        PADSYNTH["generatePadsynth()<br/>Wavetable Generator"]
    end
    
    subgraph "Core Synthesis"
        MISC_GEN["Misc::generateWaveform()"]
        ADSR_ENV["ADSR Envelope"]
        PRG_RAND["Misc::Prg Random"]
        FFT_PROC["FFT::ifft()"]
    end
    
    subgraph "Audio Pipeline"
        AUDIOSOURCE["AudioSource"]
        INSTANCE["AudioSourceInstance"]
        MIXER["Audio Mixer"]
    end
    
    MONOTONE --> AUDIOSOURCE
    SFXR --> AUDIOSOURCE
    BASICWAVE --> AUDIOSOURCE
    PADSYNTH --> WAV["Wav Object"]
    WAV --> AUDIOSOURCE
    
    AUDIOSOURCE --> INSTANCE
    INSTANCE --> MIXER
    
    MONOTONE --> MISC_GEN
    BASICWAVE --> MISC_GEN
    BASICWAVE --> ADSR_ENV
    SFXR --> PRG_RAND
    PADSYNTH --> FFT_PROC
```

Sources: [src/audiosource/monotone/soloud_monotone.cpp:1-435](), [src/audiosource/sfxr/soloud_sfxr.cpp:1-544](), [demos/piano/soloud_basicwave.cpp:1-115](), [demos/piano/soloud_padsynth.cpp:1-217]()

## Core Synthesis Components

### Waveform Generation

The `Misc::generateWaveform()` function provides the foundation for most synthesized sources:

```mermaid
graph LR
    subgraph "Waveform Types"
        SQUARE["WAVE_SQUARE"]
        SAW["WAVE_SAW"] 
        SIN["WAVE_SIN"]
        TRIANGLE["WAVE_TRIANGLE"]
        BOUNCE["WAVE_BOUNCE"]
        JAWS["WAVE_JAWS"]
        HUMPS["WAVE_HUMPS"]
        FSQUARE["WAVE_FSQUARE<br/>(Fourier Square)"]
        FSAW["WAVE_FSAW<br/>(Fourier Saw)"]
    end
    
    subgraph "Output"
        WAVEFORM["generateWaveform(type, phase)"]
        SAMPLE["float sample"]
    end
    
    SQUARE --> WAVEFORM
    SAW --> WAVEFORM
    SIN --> WAVEFORM
    TRIANGLE --> WAVEFORM
    BOUNCE --> WAVEFORM
    JAWS --> WAVEFORM
    HUMPS --> WAVEFORM
    FSQUARE --> WAVEFORM
    FSAW --> WAVEFORM
    
    WAVEFORM --> SAMPLE
```

Sources: [src/core/soloud_misc.cpp:32-73](), [include/soloud_misc.h:34-35]()

## Monotone Tracker System

The `Monotone` class implements a tracker-style music system that plays pattern-based compositions:

### Data Structures

```mermaid
graph TD
    subgraph "Song Structure"
        SONG["MonotoneSong"]
        TITLE["mTitle: char*"]
        COMMENT["mComment: char*"] 
        PATTERNS["mTotalPatterns: uchar"]
        TRACKS["mTotalTracks: uchar"]
        ORDER["mOrder[256]: uchar"]
        PATTERN_DATA["mPatternData: uint*"]
    end
    
    subgraph "Channel State"
        CHANNEL["MonotoneChannel[12]"]
        ENABLED["mEnabled: int"]
        ACTIVE["mActive: int"] 
        FREQ["mFreq[3]: int"]
        PORTAMENTO["mPortamento: int"]
        ARP["mArp: int"]
        VIBRATO["mVibrato: int"]
    end
    
    subgraph "Hardware Output"
        HW_CHANNEL["MonotoneHardwareChannel[12]"]
        SAMPLE_POS["mSamplePos: float"]
        SAMPLE_INC["mSamplePosInc: float"]
    end
    
    SONG --> PATTERN_DATA
    SONG --> ORDER
    CHANNEL --> FREQ
    CHANNEL --> PORTAMENTO
    CHANNEL --> ARP
    CHANNEL --> VIBRATO
    HW_CHANNEL --> SAMPLE_POS
    HW_CHANNEL --> SAMPLE_INC
```

Sources: [include/soloud_monotone.h:36-70](), [src/audiosource/monotone/soloud_monotone.cpp:35-61]()

### Effect Processing

The Monotone system supports various tracker effects:

| Effect Code | Name | Parameters | Function |
|-------------|------|------------|----------|
| 0x0 | Arpeggio | effectdata1, effectdata2 | Cycles between base note and two higher notes |
| 0x1 | Portamento Up | effectdata | Increases frequency each tick |
| 0x2 | Portamento Down | effectdata | Decreases frequency each tick |
| 0x3 | Portamento to Note | effectdata | Slides frequency toward target note |
| 0x4 | Vibrato | speed, depth | Oscillates frequency for vibrato effect |
| 0x5 | Pattern Jump | pattern | Jumps to specified pattern |
| 0x6 | Row Jump | row | Jumps to specified row |
| 0x7 | Set Speed | tempo | Changes playback tempo |

Sources: [src/audiosource/monotone/soloud_monotone.cpp:129-181]()

## SFXR Sound Effect Generator

The `Sfxr` class generates procedural sound effects using a parameter-driven synthesis approach:

### Parameter Structure

```mermaid
graph TD
    subgraph "SfxrParams Structure"
        WAVE["wave_type: int"]
        
        subgraph "Frequency"
            BASE_FREQ["p_base_freq: float"]
            FREQ_LIMIT["p_freq_limit: float"] 
            FREQ_RAMP["p_freq_ramp: float"]
            FREQ_DRAMP["p_freq_dramp: float"]
        end
        
        subgraph "Envelope"
            ENV_ATTACK["p_env_attack: float"]
            ENV_SUSTAIN["p_env_sustain: float"]
            ENV_DECAY["p_env_decay: float"]
            ENV_PUNCH["p_env_punch: float"]
        end
        
        subgraph "Modulation"
            VIB_STRENGTH["p_vib_strength: float"]
            VIB_SPEED["p_vib_speed: float"]
            ARP_SPEED["p_arp_speed: float"]
            ARP_MOD["p_arp_mod: float"]
        end
        
        subgraph "Filters"
            LPF_FREQ["p_lpf_freq: float"]
            LPF_RAMP["p_lpf_ramp: float"]
            HPF_FREQ["p_hpf_freq: float"]
            PHASER["p_pha_offset: float"]
        end
    end
```

Sources: [include/soloud_sfxr.h:36-74]()

### Preset System

SFXR includes predefined presets for common sound types:

| Preset | Enum Value | Characteristics |
|--------|------------|-----------------|
| COIN | 0 | High frequency, short attack, possible arpeggio |
| LASER | 1 | Frequency sweep downward, various waveforms |
| EXPLOSION | 2 | Noise-based, envelope punch, possible phaser |
| POWERUP | 3 | Frequency sweep upward, sustained envelope |
| HURT | 4 | Lower frequencies, quick decay |
| JUMP | 5 | Mid-range frequency with quick envelope |
| BLIP | 6 | Very short, simple waveform |

Sources: [src/audiosource/sfxr/soloud_sfxr.cpp:314-445]()

## BasicWave Synthesizer

The `BasicWave` class provides simple oscillator synthesis with envelope control:

### Class Architecture

```mermaid
graph TD
    subgraph "BasicWave"
        BW_CLASS["Basicwave"]
        BW_FREQ["mFreq: float"]
        BW_WAVEFORM["mWaveform: int"]
        BW_ADSR["mADSR: ADSR"]
        BW_SUPERWAVE["mSuperwave: bool"]
        BW_SCALE["mSuperwaveScale: float"]
        BW_DETUNE["mSuperwaveDetune: float"]
    end
    
    subgraph "BasicwaveInstance"
        BWI_CLASS["BasicwaveInstance"]
        BWI_PARENT["mParent: Basicwave*"]
        BWI_FREQ["mFreq: float"]
        BWI_OFFSET["mOffset: int"]
        BWI_TIME["mT: float"]
    end
    
    subgraph "ADSR Envelope"
        ADSR_CLASS["ADSR"]
        ADSR_A["mA: float (Attack)"]
        ADSR_D["mD: float (Decay)"]
        ADSR_S["mS: float (Sustain)"]
        ADSR_R["mR: float (Release)"]
        ADSR_VAL["val(time, releaseTime)"]
    end
    
    BW_CLASS --> BWI_CLASS
    BW_CLASS --> BW_ADSR
    BWI_CLASS --> BWI_PARENT
    ADSR_CLASS --> ADSR_VAL
```

Sources: [demos/piano/soloud_basicwave.h:25-65](), [demos/piano/soloud_basicwave.cpp:32-113](), [demos/piano/soloud_adsr.h:32-75]()

### Superwave Mode

BasicWave supports a "superwave" mode that layers multiple detuned oscillators:

```cpp
// Base oscillator
sample = generateWaveform(waveform, fmod(mFreq * offset, 1.0f)) * envelope;

// Superwave additional layers  
for (int j = 0; j < 3; j++) {
    f *= 2; // Octave up
    sample += generateWaveform(waveform, fmod(mSuperwaveDetune * f, 1.0f)) 
              * envelope * mSuperwaveScale;
}
```

Sources: [demos/piano/soloud_basicwave.cpp:54-68]()

## PADsynth Wavetable Generation

The `generatePadsynth()` function creates wavetables using the PADsynth algorithm:

### Generation Process

```mermaid
graph TD
    subgraph "Input Parameters"
        HARMONICS["Harmonic Amplitudes"]
        BANDWIDTH["Bandwidth (cents)"]
        BW_SCALE["Bandwidth Scale"]
        FREQ["Principal Frequency"]
        SIZE["Wavetable Size"]
    end
    
    subgraph "PADsynth Algorithm"
        FREQ_DOMAIN["Frequency Domain<br/>Spectrum Calculation"]
        PROFILE["Gaussian Profile<br/>Application"]
        RANDOM_PHASE["Random Phase<br/>Assignment"]
        IFFT["Inverse FFT<br/>Time Domain"]
    end
    
    subgraph "Output"
        WAVETABLE["Wav Object<br/>Wavetable"]
        LOOPING["Set Looping: true"]
    end
    
    HARMONICS --> FREQ_DOMAIN
    BANDWIDTH --> PROFILE
    BW_SCALE --> PROFILE
    FREQ --> FREQ_DOMAIN
    SIZE --> IFFT
    
    FREQ_DOMAIN --> PROFILE
    PROFILE --> RANDOM_PHASE
    RANDOM_PHASE --> IFFT
    IFFT --> WAVETABLE
    WAVETABLE --> LOOPING
```

Sources: [demos/piano/soloud_padsynth.cpp:135-184](), [demos/piano/soloud_padsynth.cpp:194-216]()

## Integration with SoLoud Engine

### C API Exposure

Not all synthesized sources are exposed through the C API:

| Source | C API Available | Functions |
|--------|-----------------|-----------|
| Monotone | ✓ | `Monotone_create()`, `Monotone_load()`, `Monotone_setParams()` |
| Sfxr | ✓ | `Sfxr_create()`, `Sfxr_loadPreset()`, `Sfxr_resetParams()` |
| BasicWave | ✗ | Demo-only implementation |
| generatePadsynth | ✗ | Utility function, not exposed |

Sources: [include/soloud_c.h:230-253](), [include/soloud_c.h:328-351](), [src/c_api/soloud.def:230-253](), [src/c_api/soloud.def:328-351]()

### Usage in Demos

The piano demo showcases multiple synthesis types working together:

```mermaid
graph LR
    subgraph "Piano Demo Synthesis"
        BASICWAVE_DEMO["BasicWave<br/>gWave"]
        PADSYNTH_DEMO["Padsynth<br/>gPadsynth"]
        LOADED_WAVE["Sample<br/>gLoadedWave"]
        BUS["Bus<br/>gBus"]
    end
    
    subgraph "Synthesis Engines"
        ENGINE0["Engine 0: BasicWave"]
        ENGINE1["Engine 1: Padsynth"]
        ENGINE2["Engine 2: Sample"]
        ENGINE3["Engine 3: Superwave"]
    end
    
    BASICWAVE_DEMO --> ENGINE0
    BASICWAVE_DEMO --> ENGINE3
    PADSYNTH_DEMO --> ENGINE1
    LOADED_WAVE --> ENGINE2
    
    ENGINE0 --> BUS
    ENGINE1 --> BUS
    ENGINE2 --> BUS
    ENGINE3 --> BUS
```

Sources: [demos/piano/main.cpp:58-123](), [demos/piano/main.cpp:437-444]()

---

# Page: Chip Emulation Audio Sources

# Chip Emulation Audio Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- include/soloud_queue.h
- include/soloud_vic.h
- src/audiosource/ay/soloud_ay.cpp
- src/audiosource/tedsid/soloud_tedsid.cpp
- src/audiosource/vic/soloud_vic.cpp
- src/core/soloud_core_faderops.cpp
- src/core/soloud_core_filterops.cpp
- src/core/soloud_fader.cpp

</details>



This document covers SoLoud's retro computer sound chip emulation audio sources, which provide authentic recreation of classic 8-bit and 16-bit computer audio hardware. These sources emulate specific sound chips including the Commodore SID, TED, VIC-20, and AY-3-8910 series chips.

For general audio source concepts and the base `AudioSource` class, see [Audio Sources](#4). For synthesized audio generation that doesn't emulate specific hardware, see [Synthesized Audio Sources](#4.2).

## Architecture Overview

The chip emulation system follows SoLoud's standard audio source pattern with specialized implementations for each chip type:

```mermaid
graph TB
    subgraph "Base Classes"
        AS["AudioSource"]
        ASI["AudioSourceInstance"]
    end
    
    subgraph "TED/SID Emulation"
        TS["TedSid"]
        TSI["TedSidInstance"]
        SID_EMU["SIDsound"]
        TED_EMU["TED"]
    end
    
    subgraph "AY Emulation"
        AY["Ay"]
        AYI["AyInstance"]  
        CHIP_PLAYER["ChipPlayer"]
        SND_CHIP["sndchip"]
    end
    
    subgraph "VIC Emulation"
        VIC["Vic"]
        VICI["VicInstance"]
    end
    
    subgraph "File Format Support"
        CHIPTUNE["CHIPTUNE Format"]
        ZX7["ZX7 Compression"]
    end
    
    AS --> TS
    AS --> AY
    AS --> VIC
    ASI --> TSI
    ASI --> AYI
    ASI --> VICI
    
    TSI --> SID_EMU
    TSI --> TED_EMU
    AYI --> CHIP_PLAYER
    CHIP_PLAYER --> SND_CHIP
    
    TS --> CHIPTUNE
    AY --> CHIPTUNE
    CHIPTUNE --> ZX7
```

Sources: [src/audiosource/tedsid/soloud_tedsid.cpp:121-136](), [src/audiosource/ay/soloud_ay.cpp:82-98](), [src/audiosource/vic/soloud_vic.cpp:102-124]()

## TED/SID Chip Emulation

The `TedSid` class provides emulation of Commodore TED (Text Editing Device) and SID (Sound Interface Device) chips, supporting various SID models and combining their audio output.

### TedSid Class Structure

```mermaid
graph LR
    subgraph "TedSid System"
        TEDSID["TedSid"]
        TEDSID_INST["TedSidInstance"]
        
        subgraph "Emulator Cores"
            SID["SIDsound"]
            TED["TED"]
        end
        
        subgraph "Data Processing"
            OPS["mOps[]<br/>Operation Data"]
            REG_VALUES["mRegValues[128]<br/>Register State"]
        end
        
        subgraph "SID Models"
            SID6581["SID6581"]
            SID8580["SID8580"]
            SID8580DB["SID8580DB"]
            SID6581R1["SID6581R1"]
        end
    end
    
    TEDSID --> TEDSID_INST
    TEDSID_INST --> SID
    TEDSID_INST --> TED
    TEDSID --> OPS
    TEDSID_INST --> REG_VALUES
    SID --> SID6581
    SID --> SID8580
    SID --> SID8580DB
    SID --> SID6581R1
```

The `TedSidInstance::getAudio()` method combines SID and TED output:

- Calls `tick()` to process register operations [src/audiosource/tedsid/soloud_tedsid.cpp:62]()
- Generates SID samples via `mSID->calcSamples()` [src/audiosource/tedsid/soloud_tedsid.cpp:64]()
- Generates TED samples via `mTED->renderSound()` [src/audiosource/tedsid/soloud_tedsid.cpp:66]()
- Combines and scales the output [src/audiosource/tedsid/soloud_tedsid.cpp:67]()

Sources: [src/audiosource/tedsid/soloud_tedsid.cpp:38-55](), [src/audiosource/tedsid/soloud_tedsid.cpp:57-71](), [src/audiosource/tedsid/soloud_tedsid.cpp:188-192]()

## AY Chip Emulation

The `Ay` class emulates the AY-3-8910 series sound chips and Yamaha YM variants, commonly used in Amstrad CPC, ZX Spectrum, and Atari ST computers.

### AY Architecture

```mermaid
graph TB
    subgraph "AY System"
        AY_CLASS["Ay"]
        AY_INST["AyInstance"]
        
        subgraph "Emulation Engine"
            CHIP_PLAYER["ChipPlayer"]
            SND_CHIP["sndchip (AY core)"]
            SND_CHIP2["sndchip2 (second AY)"]
        end
        
        subgraph "Configuration"
            YM_FLAG["mYm (YM/AY mode)"]
            CHIP_SPEED["mChipspeed"]
            CPU_SPEED["mCpuspeed"]
        end
    end
    
    AY_CLASS --> AY_INST
    AY_INST --> CHIP_PLAYER
    CHIP_PLAYER --> SND_CHIP
    CHIP_PLAYER --> SND_CHIP2
    AY_CLASS --> YM_FLAG
    AY_CLASS --> CHIP_SPEED
    AY_CLASS --> CPU_SPEED
```

The `AyInstance` uses a `ChipPlayer` wrapper that handles dual-chip configurations and provides register access through `getInfo()` for monitoring chip state [src/audiosource/ay/soloud_ay.cpp:66-75]().

Sources: [src/audiosource/ay/soloud_ay.cpp:41-46](), [src/audiosource/ay/soloud_ay.cpp:48-52](), [src/audiosource/ay/soloud_ay.cpp:82-92]()

## VIC Chip Emulation

The `Vic` class provides a lightweight emulation of the Commodore VIC-20 sound chip with manual register control rather than file-based playback.

### VIC Sound Architecture

```mermaid
graph LR
    subgraph "VIC System"
        VIC_CLASS["Vic"]
        VIC_INST["VicInstance"]
        
        subgraph "Oscillators"
            BASS["BASS (Ch 0)"]
            ALTO["ALTO (Ch 1)"]  
            SOPRANO["SOPRANO (Ch 2)"]
            NOISE["NOISE (Ch 3)"]
        end
        
        subgraph "Models"
            PAL["PAL Model"]
            NTSC["NTSC Model"]
        end
        
        subgraph "Generation"
            CLOCKS["m_clocks[4]<br/>Base Frequencies"]
            PHASES["m_phase[4]<br/>Phase Accumulators"]
            NOISE_BUF["m_noise[8192]<br/>Noise Table"]
        end
    end
    
    VIC_CLASS --> VIC_INST
    VIC_INST --> BASS
    VIC_INST --> ALTO
    VIC_INST --> SOPRANO
    VIC_INST --> NOISE
    VIC_CLASS --> PAL
    VIC_CLASS --> NTSC
    VIC_INST --> CLOCKS
    VIC_INST --> PHASES
    VIC_INST --> NOISE_BUF
```

The VIC generates audio by:
- Calculating phase increments based on register values [src/audiosource/vic/soloud_vic.cpp:54-62]()
- Generating square waves for channels 0-2 [src/audiosource/vic/soloud_vic.cpp:69-76]()  
- Generating noise for channel 3 using a pre-computed table [src/audiosource/vic/soloud_vic.cpp:79-90]()

Sources: [include/soloud_vic.h:70-85](), [src/audiosource/vic/soloud_vic.cpp:102-119](), [src/audiosource/vic/soloud_vic.cpp:51-95]()

## CHIPTUNE File Format

The TED/SID and AY emulators support a unified "CHIPTUNE" file format for playback data:

### File Format Structure

```mermaid
graph TB
    subgraph "CHIPTUNE File"
        HEADER["Header"]
        DATA["Operation Data"]
        
        subgraph "Header Fields"
            MAGIC["'CHIPTUNE' Magic"]
            DATA_OFS["Data Offset"]
            CHIP_TYPE["Chip Type"]
            FLAGS["Compression Flags"]
            LENGTH["Data Length"]
            LOOP["Loop Position"]
            SPEEDS["CPU/Chip Speeds"]
        end
        
        subgraph "Operation Types"
            REG_OP["Register Write<br/>(reg, value)"]
            DELAY_OP["Delay<br/>(sample count)"]
        end
    end
    
    HEADER --> MAGIC
    HEADER --> DATA_OFS
    HEADER --> CHIP_TYPE
    HEADER --> FLAGS
    HEADER --> LENGTH
    HEADER --> LOOP
    HEADER --> SPEEDS
    
    DATA --> REG_OP
    DATA --> DELAY_OP
```

The format supports:
- Multiple chip types (SID=0,4,5,6; AY=1,2,3) [src/audiosource/tedsid/soloud_tedsid.cpp:181](), [src/audiosource/ay/soloud_ay.cpp:142]()
- ZX7 compression for reduced file sizes [src/audiosource/tedsid/soloud_tedsid.cpp:202-212]()
- Loop points for seamless audio repetition [src/audiosource/tedsid/soloud_tedsid.cpp:186]()

Sources: [src/audiosource/tedsid/soloud_tedsid.cpp:166-215](), [src/audiosource/ay/soloud_ay.cpp:129-173]()

## Usage Patterns

### Loading and Playing Files

```cpp
// TED/SID usage
TedSid sid;
sid.load("music.sid");
int handle = soloud.play(sid);

// AY usage  
Ay ay;
ay.load("music.ay");
int handle = soloud.play(ay);
```

### Manual VIC Control

```cpp
// VIC usage
Vic vic;
vic.setModel(Vic::PAL);
vic.setRegister(Vic::BASS, 200);    // Set bass frequency
vic.setRegister(Vic::ALTO, 150);    // Set alto frequency  
int handle = soloud.play(vic);
```

### Accessing Chip State

The `getInfo()` method provides access to internal chip registers for visualization or analysis:
- TED/SID: Returns register values 0-127 [src/audiosource/tedsid/soloud_tedsid.cpp:105-108]()
- AY: Returns chip register values with dual-chip support [src/audiosource/ay/soloud_ay.cpp:66-75]()

Sources: [src/audiosource/tedsid/soloud_tedsid.cpp:105-108](), [src/audiosource/ay/soloud_ay.cpp:66-75](), [include/soloud_vic.h:87-97]()

---

# Page: Speech Synthesis

# Speech Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/megademo/space.cpp
- include/soloud_error.h
- include/soloud_file.h
- include/soloud_file_hack_off.h
- include/soloud_file_hack_on.h
- include/soloud_speech.h
- include/soloud_vizsn.h
- include/soloud_wav.h
- include/soloud_waveshaperfilter.h
- include/soloud_wavstream.h
- scripts/checksanity.py
- src/audiosource/speech/klatt.cpp
- src/audiosource/speech/soloud_speech.cpp
- src/audiosource/speech/tts.cpp
- src/audiosource/speech/tts.h
- src/audiosource/tedsid/sid.cpp
- src/audiosource/tedsid/ted.cpp
- src/audiosource/vizsn/soloud_vizsn.cpp
- src/audiosource/wav/soloud_wav.cpp
- src/audiosource/wav/soloud_wavstream.cpp
- src/core/soloud_file.cpp
- src/filter/soloud_waveshaperfilter.cpp
- src/tools/lutgen/main.cpp
- src/tools/sanity/sanity.cpp

</details>



This document covers SoLoud's text-to-speech (TTS) capabilities, including the Klatt formant synthesizer and alternative speech synthesis engines. For information about loading and playing pre-recorded speech audio files, see [File-Based Audio Sources](#4.1).

## Overview

SoLoud provides two distinct speech synthesis systems for generating human-like speech from text input:

1. **Speech Class** - A sophisticated formant synthesizer based on the Klatt synthesis model
2. **Vizsn Class** - A simpler resonator-based synthesizer optimized for Finnish phonemes

Both systems convert text input into phonemes and then generate audio using different synthesis approaches.

### Speech Synthesis Architecture

```mermaid
graph TD
    subgraph "Text Input Layer"
        TEXT["Input Text String"]
    end
    
    subgraph "SoLoud Speech Systems"
        SPEECH["Speech Class<br/>(Klatt-based)"]
        VIZSN["Vizsn Class<br/>(Resonator-based)"]
    end
    
    subgraph "Text Processing"
        TTS["tts.cpp<br/>xlate_string()"]
        RULES["Pronunciation Rules<br/>Rule Tables"]
        PHONEMES["Phoneme Array<br/>darray phone"]
    end
    
    subgraph "Synthesis Engines"
        KLATT["klatt.cpp<br/>Formant Synthesis"]
        VZBANK["VizsnBank<br/>Resonator Synthesis"]
    end
    
    subgraph "Audio Generation"
        FRAMES["Audio Frames<br/>klatt_frame"]
        SAMPLES["PCM Samples<br/>getAudio()"]
    end
    
    TEXT --> SPEECH
    TEXT --> VIZSN
    
    SPEECH --> TTS
    TTS --> RULES
    RULES --> PHONEMES
    PHONEMES --> KLATT
    
    VIZSN --> VZBANK
    
    KLATT --> FRAMES
    VZBANK --> SAMPLES
    FRAMES --> SAMPLES
```

Sources: [src/audiosource/speech/soloud_speech.cpp](), [src/audiosource/vizsn/soloud_vizsn.cpp](), [src/audiosource/speech/tts.cpp](), [src/audiosource/speech/klatt.cpp]()

## Speech Class (Klatt Synthesizer)

The `Speech` class provides high-quality formant synthesis using the Klatt synthesis model, which simulates the human vocal tract through cascaded resonators and filters.

### Class Hierarchy

```mermaid
graph TD
    AS["AudioSource"] --> SPEECH["Speech"]
    ASI["AudioSourceInstance"] --> SI["SpeechInstance"]
    
    SPEECH --> SI
    
    subgraph "Speech Components"
        SPEECH --> KLATT["klatt mSynth"]
        SPEECH --> DARRAY["darray mElement"]
        SPEECH --> PARAMS["Synthesis Parameters<br/>mBaseFrequency<br/>mBaseSpeed<br/>mBaseDeclination<br/>mBaseWaveform"]
    end
    
    subgraph "SpeechInstance Components"
        SI --> SAMPLES["short* mSample"]
        SI --> OFFSET["int mOffset"]
        SI --> COUNT["int mSampleCount"]
    end
```

Sources: [include/soloud_speech.h:36-77](), [src/audiosource/speech/soloud_speech.cpp:31-39]()

### Key Methods and Parameters

| Method | Purpose | Parameters |
|--------|---------|------------|
| `setText()` | Convert text to synthesis elements | `const char* aText` |
| `setParams()` | Configure synthesis parameters | `aBaseFrequency`, `aBaseSpeed`, `aBaseDeclination`, `aBaseWaveform` |
| `createInstance()` | Create synthesis instance | Returns `SpeechInstance*` |

The `Speech` class supports multiple waveform types defined in `KLATT_WAVEFORM` enum:
- `KW_SAW` - Sawtooth wave
- `KW_TRIANGLE` - Triangle wave  
- `KW_SIN` - Sine wave
- `KW_SQUARE` - Square wave
- `KW_PULSE` - Pulse wave
- `KW_NOISE` - Noise source
- `KW_WARBLE` - Warbled tone

Sources: [include/soloud_speech.h:40-48](), [src/audiosource/speech/soloud_speech.cpp:107-114](), [src/audiosource/speech/soloud_speech.cpp:116-127]()

## Text-to-Speech Processing Pipeline

The conversion from text to audio follows a multi-stage pipeline that transforms linguistic input into synthesized speech.

### Text Processing Flow

```mermaid
graph LR
    subgraph "Text Analysis"
        INPUT["Input Text<br/>const char* aText"]
        XLATE["xlate_string()<br/>tts.cpp"]
        PHONE["Phoneme Array<br/>darray phone"]
    end
    
    subgraph "Element Generation" 
        CONVERT["phone_to_elm()<br/>klatt.cpp"]
        ELEMENTS["Speech Elements<br/>darray mElement"]
        FRAMES["mFrames Count"]
    end
    
    subgraph "Synthesis Preparation"
        INSTANCE["SpeechInstance"]
        INIT["initsynth()<br/>klatt.cpp"]
        SYNTH["klatt mSynth"]
    end
    
    INPUT --> XLATE
    XLATE --> PHONE
    PHONE --> CONVERT
    CONVERT --> ELEMENTS
    CONVERT --> FRAMES
    ELEMENTS --> INSTANCE
    INSTANCE --> INIT
    INIT --> SYNTH
```

Sources: [src/audiosource/speech/soloud_speech.cpp:116-127](), [src/audiosource/speech/tts.cpp:1-6](), [src/audiosource/speech/klatt.cpp:1-100]()

### Pronunciation Rules

The TTS system uses extensive rule tables to convert English text to phonemes. The rules are organized by letter and include context-sensitive patterns.

```mermaid
graph TD
    subgraph "Rule Structure"
        RULE["Rule[4] Array"]
        LEFT["LEFT_PART<br/>Context Before"]
        MATCH["MATCH_PART<br/>Text to Match"]
        RIGHT["RIGHT_PART<br/>Context After"] 
        OUT["OUT_PART<br/>Phoneme Output"]
    end
    
    subgraph "Rule Categories"
        PUNCT["punct_rules<br/>Punctuation"]
        LETTERS["A_rules, B_rules...<br/>Letter-specific"]
        CONTEXT["Context Patterns<br/>'#', '^', '+', etc."]
    end
    
    RULE --> LEFT
    RULE --> MATCH  
    RULE --> RIGHT
    RULE --> OUT
    
    LETTERS --> CONTEXT
    PUNCT --> CONTEXT
```

Sources: [src/audiosource/speech/tts.cpp:76-104](), [src/audiosource/speech/tts.cpp:106-600]()

## Klatt Formant Synthesis

The Klatt synthesizer models human speech production through a cascade of resonators that simulate the vocal tract's formant frequencies.

### Klatt Synthesis Components

```mermaid
graph TD
    subgraph "Voice Source"
        GLOT["Glottal Source<br/>natural_source()"]
        FLUTTER["F0 Flutter<br/>flutter()"]
        PITCH["Pitch Control<br/>mF0FundamentalFreq"]
    end
    
    subgraph "Formant Resonators"
        F1["Formant 1<br/>mFormant1Freq"]
        F2["Formant 2<br/>mFormant2Freq"] 
        F3["Formant 3<br/>mFormant3Freq"]
        F4["Formant 4<br/>mFormant4Freq"]
        F5["Formant 5<br/>mFormant5Freq"]
        F6["Formant 6<br/>mFormant6Freq"]
    end
    
    subgraph "Parallel Branch"
        PAR1["Parallel F1<br/>mParallelFormant1"]
        PAR2["Parallel F2<br/>mParallelFormant2"]
        PARN["Parallel Nasal<br/>mParallelResoNasalPole"]
    end
    
    subgraph "Output Processing"
        MIX["Mixer<br/>Cascade + Parallel"]
        AMP["Amplitude<br/>mOverallGaindb"]
        OUT["Audio Output<br/>synth()"]
    end
    
    GLOT --> F1
    FLUTTER --> PITCH
    PITCH --> GLOT
    
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    F5 --> F6
    
    GLOT --> PAR1
    GLOT --> PAR2
    GLOT --> PARN
    
    F6 --> MIX
    PAR1 --> MIX
    PAR2 --> MIX
    PARN --> MIX
    
    MIX --> AMP
    AMP --> OUT
```

Sources: [src/audiosource/speech/klatt.cpp:250-308](), [src/audiosource/speech/klatt.cpp:318-363](), [src/audiosource/speech/klatt.cpp:466-600]()

### Audio Generation Process

The `klatt::synth()` method generates audio frames by:

1. **Parameter Updates** - Set formant frequencies, bandwidths, and amplitudes
2. **Voice Source Generation** - Create glottal pulses or noise
3. **Formant Filtering** - Process through cascade and parallel resonators  
4. **Frame Output** - Generate PCM samples for each frame

Sources: [src/audiosource/speech/klatt.cpp:700-800](), [src/audiosource/speech/soloud_speech.cpp:55-87]()

## Vizsn Alternative Synthesizer

The `Vizsn` class provides a simpler speech synthesis system optimized for Finnish phonemes, using resonator banks instead of formant synthesis.

### Vizsn Architecture

```mermaid
graph TD
    subgraph "Vizsn Components"
        VIZSN["Vizsn Class"]
        TEXT["char* mText"]
        INST["VizsnInstance"]
    end
    
    subgraph "Resonator System"
        BANK0["VizsnBank mBank0"]
        BANK1["VizsnBank mBank1"]
        BLEND["VizsnBank mBank0to1"]
        RESOS["VizsnResonator[10]"]
    end
    
    subgraph "Voice Generation"
        VOICE["Voice Source<br/>vcsrc()"]
        NOISE["Noise Source<br/>noisrc()"]
        WAVE["Wave Generation<br/>genwave()"]
    end
    
    subgraph "Output Buffer"
        BUF["mBuf[2048]"]
        READ["mBufread"]
        WRITE["mBufwrite"]
    end
    
    VIZSN --> TEXT
    VIZSN --> INST
    INST --> BANK0
    INST --> BANK1
    INST --> BLEND
    
    BANK0 --> RESOS
    BANK1 --> RESOS
    
    INST --> VOICE
    INST --> NOISE
    VOICE --> WAVE
    NOISE --> WAVE
    
    WAVE --> BUF
    BUF --> READ
    BUF --> WRITE
```

Sources: [include/soloud_vizsn.h:72-82](), [src/audiosource/vizsn/soloud_vizsn.cpp:40-71]()

### Vizsn Phoneme Processing

The Vizsn system uses a simplified phoneme-to-sound mapping with predefined resonator configurations for different phoneme types.

| Phoneme Type | Processing | Resonator Config |
|--------------|------------|------------------|
| Vowels (0-7) | `vowtab[]` lookup | 4 resonators from table |
| Consonants (8+) | `voo[]` lookup | 10 resonators configured |
| Silence | Clear all | All resonators reset |

Sources: [src/audiosource/vizsn/soloud_vizsn.cpp:111-123](), [src/audiosource/vizsn/soloud_vizsn.cpp:126-181](), [src/audiosource/vizsn/soloud_vizsn.cpp:398-460]()

## Usage Examples

### Basic Speech Synthesis

```cpp
// Initialize speech synthesizer
SoLoud::Speech speech;
speech.setText("Hello world");

// Configure synthesis parameters  
speech.setParams(1330,    // Base frequency (Hz)
                 10.0f,   // Speed
                 0.5f,    // Declination  
                 Speech::KW_TRIANGLE); // Waveform

// Play the speech
int handle = soloud.play(speech);
```

### Alternative Vizsn Synthesizer

```cpp
// Finnish-oriented synthesizer
SoLoud::Vizsn vizsn;
vizsn.setText("hei maailma"); // Finnish text

// Play with default settings
int handle = soloud.play(vizsn);
```

Sources: [src/tools/sanity/sanity.cpp:52](), [include/soloud_speech.h:57-58](), [include/soloud_vizsn.h:78]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/megademo/filterfolio.cpp
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_bassboostfilter.h
- include/soloud_eqfilter.h
- include/soloud_fftfilter.h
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
- src/filter/soloud_bassboostfilter.cpp
- src/filter/soloud_eqfilter.cpp
- src/filter/soloud_fftfilter.cpp

</details>



This page covers SoLoud's comprehensive audio processing capabilities, including the audio mixing pipeline, filters and effects, resampling, real-time parameter control, and 3D audio processing. Audio processing in SoLoud transforms raw audio data from sources into the final mixed output through multiple stages of signal processing.

For information about specific audio filters and their implementations, see [Audio Filters](#5.1). For details about audio format decoding, see [Audio Decoders](#5.2). For real-time parameter manipulation including faders and oscillators, see [Real-time Parameter Control](#5.3).

## Audio Processing Pipeline Overview

SoLoud processes audio through a multi-stage pipeline that handles mixing, effects, resampling, spatialization, and output formatting. The pipeline operates on buffer-sized chunks of audio data, typically processing 512-4096 samples at a time.

### Main Processing Pipeline

```mermaid
flowchart TD
    AudioSources["Audio Sources"] --> GetAudio["getAudio()"]
    GetAudio --> Resampling["Sample Rate Conversion"]
    Resampling --> VoiceFilters["Voice Filters"]
    VoiceFilters --> Spatial3D["3D Audio Processing"]
    Spatial3D --> PanExpand["panAndExpand()"]
    PanExpand --> VoiceMixing["Voice Mixing"]
    VoiceMixing --> BusMixing["Bus Mixing"]
    BusMixing --> GlobalFilters["Global Filters"]
    GlobalFilters --> Clipping["clip_internal()"]
    Clipping --> Visualization["Visualization Data"]
    Visualization --> Output["Audio Backend"]
    
    subgraph "Resampling Algorithms"
        ResamplerPoint["RESAMPLER_POINT"]
        ResamplerLinear["RESAMPLER_LINEAR"] 
        ResamplerCatmull["RESAMPLER_CATMULLROM"]
    end
    
    subgraph "Processing Controls"
        Faders["Faders & LFOs"]
        Parameters["Real-time Parameters"]
    end
    
    Faders -.-> VoiceFilters
    Faders -.-> Spatial3D
    Parameters -.-> GlobalFilters
```

Sources: [src/core/soloud.cpp:943-1051](), [src/core/soloud.cpp:1440-1800](), [src/core/soloud.cpp:770-937]()

### Core Processing Functions

The main audio processing is orchestrated by several key functions in the `Soloud` class:

| Function | Purpose | Location |
|----------|---------|----------|
| `mix_internal()` | Core mixing loop for all active voices | [src/core/soloud.cpp:1440-1800]() |
| `mixBus_internal()` | Hierarchical bus mixing | [src/core/soloud_bus.cpp:43-100]() |
| `clip_internal()` | Audio clipping and post-processing | [src/core/soloud.cpp:770-937]() |
| `panAndExpand()` | Channel expansion and panning | [src/core/soloud.cpp:1053-1439]() |

Sources: [src/core/soloud.cpp:1440-1800](), [src/core/soloud_bus.cpp:43-100]()

## Resampling and Sample Rate Conversion

SoLoud supports multiple resampling algorithms to convert between different sample rates, essential for mixing audio sources with different native sample rates.

### Resampling Algorithms

```mermaid
graph LR
    Source["Audio Source"] --> Detector["Sample Rate Detector"]
    Detector --> Decision{"Resampling Needed?"}
    Decision -->|Yes| Algorithm["Resampling Algorithm"]
    Decision -->|No| Direct["Direct Pass"]
    
    Algorithm --> Point["resample_point()"]
    Algorithm --> Linear["resample_linear()"]
    Algorithm --> Catmull["resample_catmullrom()"]
    
    Point --> Output["Resampled Audio"]
    Linear --> Output
    Catmull --> Output
    Direct --> Output
```

Sources: [src/core/soloud.cpp:943-1051](), [include/soloud.h:222-227]()

The resampling system uses fixed-point arithmetic for efficiency and supports three quality levels:

- **Point Sampling** (`RESAMPLER_POINT`): Fastest, lowest quality
- **Linear Interpolation** (`RESAMPLER_LINEAR`): Balanced performance/quality (default)
- **Catmull-Rom Spline** (`RESAMPLER_CATMULLROM`): Highest quality, most CPU intensive

Sources: [src/core/soloud.cpp:1034-1049](), [src/core/soloud.cpp:1003-1032](), [src/core/soloud.cpp:953-1001]()

## Filter System Architecture

SoLoud's filter system provides a flexible framework for applying audio effects both globally and per-voice. Filters can be applied in real-time with parameter automation.

### Filter Processing Chain

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> VoiceFilters["Voice Filters (Per-Sound)"]
    VoiceFilters --> FilterChain1["Filter Instance 0"]
    FilterChain1 --> FilterChain2["Filter Instance 1"]
    FilterChain2 --> FilterChainN["...up to FILTERS_PER_STREAM"]
    FilterChainN --> Mixing["Voice Mixing"]
    Mixing --> GlobalFilters["Global Filters"]
    GlobalFilters --> GlobalChain1["Global Filter 0"]
    GlobalChain1 --> GlobalChain2["Global Filter 1"]
    GlobalChain2 --> GlobalChainN["...up to FILTERS_PER_STREAM"]
    GlobalChainN --> Output["Final Output"]
    
    subgraph "Filter Types"
        TimeFilters["Time Domain Filters"]
        FFTFilters["FFT-based Filters"]
    end
    
    subgraph "Filter Categories"
        Bassboost["BassboostFilter"]
        Biquad["BiquadResonantFilter"]
        Echo["EchoFilter"]
        EQ["EqFilter"]
        Freeverb["FreeverbFilter"]
        FFTBase["FFTFilter"]
    end
```

Sources: [include/soloud.h:82-83](), [src/filter/soloud_fftfilter.cpp:69-156](), [include/soloud_audiosource.h:262-263]()

### FFT-Based Filter Framework

Many filters in SoLoud use FFT (Fast Fourier Transform) for frequency-domain processing through the `FFTFilter` base class:

```mermaid
classDiagram
    Filter <|-- FFTFilter
    FFTFilter <|-- BassboostFilter
    FFTFilter <|-- EqFilter
    FilterInstance <|-- FFTFilterInstance
    FFTFilterInstance <|-- BassboostFilterInstance
    FFTFilterInstance <|-- EqFilterInstance
    
    class FFTFilter {
        +createInstance()
    }
    
    class FFTFilterInstance {
        +filterChannel()
        +fftFilterChannel()
        +comp2MagPhase()
        +magPhase2Comp()
        -mInputBuffer: float*
        -mMixBuffer: float*
        -mTemp: float*
    }
    
    class BassboostFilterInstance {
        +fftFilterChannel()
        -mParent: BassboostFilter*
    }
```

Sources: [include/soloud_fftfilter.h:34-64](), [src/filter/soloud_fftfilter.cpp:51-156](), [include/soloud_bassboostfilter.h:34-46]()

## 3D Audio Processing

SoLoud provides comprehensive 3D audio capabilities including distance attenuation, doppler effects, and speaker positioning for multichannel output.

### 3D Audio Pipeline

```mermaid
flowchart TD
    Voice3D["3D Voice"] --> Position["3D Position Calculation"]
    Position --> Attenuation["Distance Attenuation"]
    Attenuation --> Doppler["Doppler Effect Calculation"]
    Doppler --> SpeakerPos["Speaker Positioning"]
    SpeakerPos --> ChannelVol["Channel Volume Calculation"]
    ChannelVol --> Output["Spatialized Audio"]
    
    subgraph "Attenuation Models"
        NoAtten["NO_ATTENUATION"]
        InvDist["INVERSE_DISTANCE"]
        LinDist["LINEAR_DISTANCE"]
        ExpDist["EXPONENTIAL_DISTANCE"]
    end
    
    subgraph "3D Processing Functions"
        UpdateVoices["update3dVoices_internal()"]
        AttenuateInv["attenuateInvDistance()"]
        AttenuateLin["attenuateLinearDistance()"]
        AttenuateExp["attenuateExponentialDistance()"]
        DopplerCalc["doppler()"]
    end
```

Sources: [src/core/soloud_core_3d.cpp:177-302](), [src/core/soloud_core_3d.cpp:156-175](), [src/core/soloud_core_3d.cpp:143-154]()

The 3D audio system processes spatial information separately from the main audio thread for performance, using the `AudioSourceInstance3dData` structure to store 3D-specific parameters.

Sources: [include/soloud_audiosource.h:51-99](), [src/core/soloud_core_3d.cpp:304-363]()

## Real-time Parameter Control

SoLoud supports real-time manipulation of audio parameters through faders, oscillators, and schedulers. These systems allow smooth parameter changes without audio artifacts.

### Parameter Control Architecture

```mermaid
graph TD
    Parameters["Audio Parameters"] --> Faders["Fader System"]
    Parameters --> Oscillators["Oscillator System"]
    Parameters --> Schedulers["Scheduler System"]
    
    Faders --> VolumeFader["Volume Fading"]
    Faders --> PanFader["Pan Fading"]
    Faders --> SpeedFader["Play Speed Fading"]
    
    Oscillators --> VolumeOsc["Volume Oscillation"]
    Oscillators --> PanOsc["Pan Oscillation"]
    Oscillators --> FilterOsc["Filter Parameter Oscillation"]
    
    Schedulers --> PauseScheduler["Schedule Pause"]
    Schedulers --> StopScheduler["Schedule Stop"]
    
    subgraph "Control Targets"
        VoiceParams["Voice Parameters"]
        FilterParams["Filter Parameters"]
        GlobalParams["Global Parameters"]
    end
```

Sources: [include/soloud_fader.h](), [include/soloud_audiosource.h:158-167](), [src/core/soloud_core_faderops.cpp]()

## Clipping and Post-Processing

The final stage of audio processing includes clipping protection, scaling, and preparation for output to the audio backend.

### Clipping Algorithms

SoLoud provides two clipping modes controlled by the `CLIP_ROUNDOFF` flag:

- **Hard Clipping**: Simple limiting to ±1.0 range
- **Soft Clipping**: Rounded clipping using polynomial curve for more natural sound

The `clip_internal()` function includes both SSE-optimized and fallback implementations for maximum performance across platforms.

Sources: [src/core/soloud.cpp:770-937](), [include/soloud.h:201-207]()

## Visualization and Analysis

SoLoud provides real-time audio analysis capabilities for visualization and monitoring:

| Function | Purpose | Data Type |
|----------|---------|-----------|
| `getWave()` | Time-domain waveform data | 256 float samples |
| `calcFFT()` | Frequency spectrum analysis | 256 frequency bins |
| `getApproximateVolume()` | Per-channel volume levels | Peak volume per channel |

These functions require the `ENABLE_VISUALIZATION` flag to be set during initialization.

Sources: [src/core/soloud.cpp:722-768](), [include/soloud.h:392-403]()

The audio processing system in SoLoud is designed for real-time performance while maintaining high audio quality through optimized algorithms, SIMD instructions where available, and efficient memory management. The modular design allows for easy extension with custom filters and effects while maintaining consistent behavior across all processing stages.

---

# Page: Audio Filters

# Audio Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/megademo/filterfolio.cpp
- demos/megademo/main.cpp
- demos/megademo/radiogaga.cpp
- demos/megademo/speakers.cpp
- demos/megademo/thebutton.cpp
- demos/megademo/wavformats.cpp
- include/soloud_bassboostfilter.h
- include/soloud_biquadresonantfilter.h
- include/soloud_bus.h
- include/soloud_duckfilter.h
- include/soloud_echofilter.h
- include/soloud_eqfilter.h
- include/soloud_fftfilter.h
- include/soloud_filter.h
- include/soloud_flangerfilter.h
- include/soloud_lofifilter.h
- include/soloud_robotizefilter.h
- src/audiosource/tedsid/sid.h
- src/core/soloud_filter.cpp
- src/filter/soloud_bassboostfilter.cpp
- src/filter/soloud_biquadresonantfilter.cpp
- src/filter/soloud_duckfilter.cpp
- src/filter/soloud_echofilter.cpp
- src/filter/soloud_eqfilter.cpp
- src/filter/soloud_fftfilter.cpp
- src/filter/soloud_flangerfilter.cpp
- src/filter/soloud_lofifilter.cpp
- src/filter/soloud_robotizefilter.cpp

</details>



Audio filters in SoLoud provide real-time audio effects processing that can be applied to individual audio sources, buses, or globally to all audio output. The filter system supports both time-domain and frequency-domain processing, with parameters that can be animated and controlled in real-time.

For information about applying filters to buses, see [Bus System](#3.4). For real-time parameter control and automation, see [Real-time Parameter Control](#5.3).

## Filter System Architecture

The SoLoud filter system is built on a two-level class hierarchy: `Filter` classes that define filter types and parameters, and `FilterInstance` classes that perform the actual audio processing.

### Base Filter Architecture

```mermaid
classDiagram
    class Filter {
        +getParamCount() int
        +getParamName(index) string
        +getParamType(index) PARAMTYPE
        +getParamMax(index) float
        +getParamMin(index) float
        +createInstance() FilterInstance
    }
    
    class FilterInstance {
        +mNumParams unsigned int
        +mParam float[]
        +mParamFader Fader[]
        +initParams(count) result
        +updateParams(time) void
        +filter(buffer, samples, bufferSize, channels, samplerate, time) void
        +filterChannel(buffer, samples, samplerate, time, channel, channels) void
        +setFilterParameter(id, value) void
        +fadeFilterParameter(id, to, time, startTime) void
        +oscillateFilterParameter(id, from, to, time, startTime) void
    }
    
    class FFTFilter {
        +createInstance() FilterInstance
    }
    
    class FFTFilterInstance {
        +fftFilterChannel(buffer, samples, samplerate, time, channel, channels) void
        +comp2MagPhase(buffer, samples) void
        +magPhase2MagFreq(buffer, samples, samplerate, channel) void
        +magFreq2MagPhase(buffer, samples, samplerate, channel) void
        +magPhase2Comp(buffer, samples) void
    }
    
    Filter <|-- FFTFilter
    FilterInstance <|-- FFTFilterInstance
    Filter --> FilterInstance : creates
    FFTFilter --> FFTFilterInstance : creates
```

**Filter Lifecycle and Processing Pipeline**

```mermaid
flowchart TD
    Filter["Filter Class"] --> CreateInstance["createInstance()"]
    CreateInstance --> FilterInstance["FilterInstance"]
    FilterInstance --> InitParams["initParams(paramCount)"]
    InitParams --> SetParams["Set Parameter Values"]
    
    SetParams --> AudioProcess["Audio Processing Loop"]
    AudioProcess --> UpdateParams["updateParams(time)"]
    UpdateParams --> ProcessAudio{"`FFT or Time Domain?`"}
    
    ProcessAudio -->|Time Domain| FilterChannel["filterChannel()"]
    ProcessAudio -->|FFT Domain| FFTProcess["FFT Processing"]
    
    FFTProcess --> Comp2MagPhase["comp2MagPhase()"]
    Comp2MagPhase --> MagPhase2Freq["magPhase2MagFreq()"]
    MagPhase2Freq --> FFTFilterChannel["fftFilterChannel()"]
    FFTFilterChannel --> Freq2MagPhase["magFreq2MagPhase()"]
    Freq2MagPhase --> MagPhase2Comp["magPhase2Comp()"]
    
    FilterChannel --> AudioProcess
    MagPhase2Comp --> AudioProcess
```

Sources: [src/core/soloud_filter.cpp:25-167](), [include/soloud_filter.h:25-77](), [src/filter/soloud_fftfilter.cpp:25-284](), [include/soloud_fftfilter.h:25-66]()

## Available Filters

SoLoud provides a comprehensive set of built-in audio filters, each designed for specific audio processing tasks.

### Time-Domain Filters

| Filter Class | Purpose | Key Parameters | Use Cases |
|--------------|---------|----------------|-----------|
| `BiquadResonantFilter` | Frequency filtering | Type (lowpass/highpass/bandpass), Frequency, Resonance | EQ, tone shaping, frequency isolation |
| `EchoFilter` | Delay-based echo | Delay, Decay, Filter | Echo effects, ambient processing |
| `FlangerFilter` | Modulated delay | Delay, Frequency | Sweep effects, chorus-like sounds |
| `LofiFilter` | Bit-crushing and downsampling | Sample Rate, Bit Depth | Retro sound effects, degradation |
| `RobotizeFilter` | Amplitude modulation | Frequency, Waveform | Robot voice, tremolo effects |
| `DuckFilter` | Dynamic volume reduction | Listen To Handle, On/Off Ramp, Level | Music ducking for speech |

### FFT-Based Filters

| Filter Class | Purpose | Key Parameters | Use Cases |
|--------------|---------|----------------|-----------|
| `BassboostFilter` | Low-frequency enhancement | Boost | Bass enhancement |
| `EqFilter` | 8-band equalizer | Band 1-8 levels | Frequency shaping, mastering |
| `FFTFilter` | Base FFT processing | Wet (mix level) | Custom frequency domain effects |

Sources: [demos/megademo/filterfolio.cpp:84-94](), [src/filter/soloud_biquadresonantfilter.cpp:151-226](), [src/filter/soloud_echofilter.cpp:87-147]()

## Filter Parameter System

All filters inherit a standardized parameter system that supports real-time control and automation.

### Parameter Types and Controls

```mermaid
graph TB
    subgraph "Parameter Types"
        FLOAT["FLOAT_PARAM<br/>Continuous values"]
        INT["INT_PARAM<br/>Discrete integers"]
        BOOL["BOOL_PARAM<br/>Boolean flags"]
    end
    
    subgraph "Control Methods"
        Static["setFilterParameter()<br/>Immediate change"]
        Fade["fadeFilterParameter()<br/>Smooth transition"]
        Oscillate["oscillateFilterParameter()<br/>LFO modulation"]
    end
    
    subgraph "Parameter Management"
        UpdateParams["updateParams(time)<br/>Called each frame"]
        ParamFader["Fader system<br/>Handles automation"]
        ParamChanged["mParamChanged bitmask<br/>Tracks updates"]
    end
    
    FLOAT --> Static
    INT --> Static
    BOOL --> Static
    
    Static --> UpdateParams
    Fade --> ParamFader
    Oscillate --> ParamFader
    ParamFader --> UpdateParams
    UpdateParams --> ParamChanged
```

**Common Filter Parameters**

Every filter includes a `WET` parameter (index 0) that controls the mix between processed and unprocessed audio. Filter-specific parameters start at index 1.

```cpp
// Example parameter access from BiquadResonantFilter
enum FILTERATTRIBUTE
{
    WET = 0,        // Mix level (0.0 = dry, 1.0 = wet)
    TYPE,           // Filter type (lowpass/highpass/bandpass)
    FREQUENCY,      // Cutoff frequency in Hz
    RESONANCE       // Resonance/Q factor
};
```

Sources: [src/core/soloud_filter.cpp:100-151](), [include/soloud_biquadresonantfilter.h:41-47](), [src/filter/soloud_biquadresonantfilter.cpp:168-226]()

## Filter Application Methods

Filters can be applied at three different levels in the SoLoud audio pipeline, each with specific use cases and performance characteristics.

### Global Filters

```mermaid
flowchart LR
    AudioSources["All Audio Sources"] --> VoiceProcessing["Voice Processing"]
    VoiceProcessing --> BusProcessing["Bus Processing"]
    BusProcessing --> GlobalFilters["Global Filters<br/>0-3 slots"]
    GlobalFilters --> AudioBackend["Audio Backend"]
    
    subgraph "Global Filter Chain"
        GF0["Global Filter 0"]
        GF1["Global Filter 1"] 
        GF2["Global Filter 2"]
        GF3["Global Filter 3"]
    end
    
    GlobalFilters --> GF0
    GF0 --> GF1
    GF1 --> GF2
    GF2 --> GF3
```

Global filters are applied to the final mixed audio output and affect all sounds. They are set using `Soloud::setGlobalFilter()` and support up to 4 simultaneous filter slots.

### Bus Filters

Bus filters are applied to specific audio buses, affecting only the sounds routed through that bus. Each bus supports multiple filter slots.

### Voice Filters  

Voice filters are applied to individual audio sources, providing per-sound effects processing.

Sources: [demos/megademo/filterfolio.cpp:223-225](), [include/soloud_bus.h:57-58]()

## FFT Filter Implementation

The `FFTFilter` system provides a framework for frequency-domain audio processing using Short-Time Fourier Transform (STFT) with overlapping windows.

### FFT Processing Pipeline

```mermaid
flowchart TD
    AudioInput["Audio Input Buffer"] --> WindowBuffer["Windowed Input Buffer<br/>256 samples"]
    WindowBuffer --> FFTForward["FFT Forward Transform<br/>Time → Frequency"]
    FFTForward --> Comp2MagPhase["Convert to Magnitude/Phase<br/>comp2MagPhase()"]
    
    Comp2MagPhase --> MagPhase2Freq["Phase Unwrapping<br/>magPhase2MagFreq()"]
    MagPhase2Freq --> FreqProcessing["Frequency Domain Processing<br/>fftFilterChannel()"]
    FreqProcessing --> Freq2MagPhase["Phase Reconstruction<br/>magFreq2MagPhase()"]
    
    Freq2MagPhase --> MagPhase2Comp["Convert to Complex<br/>magPhase2Comp()"]
    MagPhase2Comp --> IFFTReverse["IFFT Inverse Transform<br/>Frequency → Time"]
    IFFTReverse --> WindowOverlap["Windowing & Overlap-Add"]
    WindowOverlap --> AudioOutput["Processed Audio Output"]
    
    subgraph "STFT Parameters"
        WindowSize["Window Size: 256 samples"]
        WindowHalf["Hop Size: 128 samples"] 
        OverlapAdd["50% overlap for continuity"]
    end
```

**FFT Filter Memory Management**

The FFT filter system uses dynamic buffer allocation to handle unknown channel counts:

```cpp
// Buffers allocated on first use (chicken-egg problem)
if (mInputBuffer == 0) {
    mInputBuffer = new float[STFT_WINDOW_TWICE * aChannels];
    mMixBuffer = new float[STFT_WINDOW_TWICE * aChannels];
    mTemp = new float[STFT_WINDOW_SIZE];
    mLastPhase = new float[STFT_WINDOW_SIZE * aChannels];
    mSumPhase = new float[STFT_WINDOW_SIZE * aChannels];
}
```

Sources: [src/filter/soloud_fftfilter.cpp:51-155](), [src/filter/soloud_fftfilter.cpp:157-264]()

## Specific Filter Implementations

### BiquadResonantFilter

The `BiquadResonantFilter` implements standard biquad IIR filters for frequency shaping with three filter types:

```mermaid
graph LR
    subgraph "Filter Types"
        LP["LOWPASS<br/>Low frequencies pass"]
        HP["HIGHPASS<br/>High frequencies pass"]  
        BP["BANDPASS<br/>Mid frequencies pass"]
    end
    
    subgraph "Biquad Coefficients"
        A0["mA0, mA1, mA2<br/>Feedforward coeffs"]
        B1["mB1, mB2<br/>Feedback coeffs"]
    end
    
    subgraph "Filter Equation"
        Equation["y[n] = a0*x[n] + a1*x[n-1] + a2*x[n-2]<br/>- b1*y[n-1] - b2*y[n-2]"]
    end
    
    LP --> A0
    HP --> A0
    BP --> A0
    A0 --> Equation
    B1 --> Equation
```

**State Management per Channel**
```cpp
struct BQRStateData {
    float mY1, mY2;  // Previous outputs  
    float mX1, mX2;  // Previous inputs
};
BQRStateData mState[8];  // Up to 8 channels
```

Sources: [src/filter/soloud_biquadresonantfilter.cpp:37-144](), [include/soloud_biquadresonantfilter.h:34-37]()

### EchoFilter

The `EchoFilter` implements delay-based echo effects with configurable decay and filtering:

```mermaid
flowchart TD
    Input["Audio Input"] --> DelayCalc["Calculate Delay Length<br/>delay * samplerate"]
    DelayCalc --> Buffer["Circular Delay Buffer<br/>Per channel"]
    Buffer --> Filter["Low-pass Filtering<br/>mParam[FILTER]"]
    Filter --> Decay["Apply Decay<br/>mParam[DECAY]"]
    Decay --> Mix["Mix with Input<br/>mParam[WET]"]
    Mix --> Output["Audio Output"]
    
    subgraph "Buffer Management"
        BufferSize["mBufferMaxLength<br/>Maximum delay samples"]
        Offset["mOffset<br/>Current write position"]
        Channels["Per-channel storage"]
    end
    
    Buffer --> BufferSize
    Buffer --> Offset
    Buffer --> Channels
```

Sources: [src/filter/soloud_echofilter.cpp:30-86](), [include/soloud_echofilter.h:34-45]()

### RobotizeFilter

The `RobotizeFilter` applies amplitude modulation using waveform generators:

**Modulation Process**
1. Calculate modulation period based on frequency parameter
2. Generate waveform value using `SoLoud::Misc::generateWaveform()`
3. Apply modulation to audio signal amplitude
4. Mix with original signal based on wet parameter

Sources: [src/filter/soloud_robotizefilter.cpp:32-110](), [include/soloud_robotizefilter.h:38-48]()

## Filter Usage Examples

### Applying Global Filters

```cpp
// Create and configure filter
SoLoud::BiquadResonantFilter lowpass;
lowpass.setParams(SoLoud::BiquadResonantFilter::LOWPASS, 1000.0f, 2.0f);

// Apply to global filter slot 0
gSoloud.setGlobalFilter(0, &lowpass);

// Adjust parameters in real-time
gSoloud.setFilterParameter(0, 0, 2, 1500.0f);  // Change frequency
gSoloud.fadeFilterParameter(0, 0, 0, 0.5f, 1.0f, 0.0f);  // Fade wet level
```

### Filter Parameter Animation

```cpp
// Set up oscillating frequency sweep
gSoloud.oscillateFilterParameter(
    0,          // Voice handle (0 = global)
    0,          // Filter slot
    2,          // Parameter index (frequency)
    500.0f,     // From value
    2000.0f,    // To value  
    2.0f,       // Time period
    0.0f        // Start time
);
```

Sources: [demos/megademo/filterfolio.cpp:240-271]()

---

# Page: Audio Decoders

# Audio Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/soloud_error.h
- include/soloud_file.h
- include/soloud_file_hack_off.h
- include/soloud_file_hack_on.h
- include/soloud_speech.h
- include/soloud_wav.h
- include/soloud_wavstream.h
- src/audiosource/speech/soloud_speech.cpp
- src/audiosource/wav/dr_flac.h
- src/audiosource/wav/dr_impl.cpp
- src/audiosource/wav/dr_mp3.h
- src/audiosource/wav/dr_wav.h
- src/audiosource/wav/soloud_wav.cpp
- src/audiosource/wav/soloud_wavstream.cpp
- src/audiosource/wav/stb_vorbis.c
- src/core/soloud_file.cpp

</details>



Audio decoders in SoLoud handle the conversion of compressed and uncompressed audio file formats into raw PCM data that can be processed by the audio engine. This system provides transparent support for multiple audio formats through integrated third-party decoder libraries.

For information about using audio files as sources in your application, see [File-Based Audio Sources](#4.1). For audio processing effects applied after decoding, see [Audio Filters](#5.1).

## Supported Audio Formats

SoLoud integrates several high-quality, single-header decoder libraries to provide comprehensive format support:

| Format | Library | File Extensions | Streaming Support |
|--------|---------|----------------|-------------------|
| WAV | dr_wav | .wav | Yes |
| Ogg Vorbis | stb_vorbis | .ogg | Yes |  
| MP3 | dr_mp3 | .mp3 | Yes |
| FLAC | dr_flac | .flac | Yes |

Sources: [src/audiosource/wav/soloud_wav.cpp:31-34](), [src/audiosource/wav/soloud_wavstream.cpp:29-34]()

## Decoder Architecture

The audio decoder system follows a layered architecture that separates format-specific decoding from SoLoud's audio source integration:

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "SoLoud Audio Sources"
        Wav["Wav Class<br/>(In-Memory)"]
        WavStream["WavStream Class<br/>(Streaming)"]
    end
    
    subgraph "Format Detection"
        Detect["testAndLoadFile()<br/>parse()"]
    end
    
    subgraph "Decoder Integration"
        LoadWav["loadwav()"]
        LoadOgg["loadogg()"] 
        LoadMp3["loadmp3()"]
        LoadFlac["loadflac()"]
    end
    
    subgraph "Third-Party Decoders"
        DrWav["dr_wav<br/>WAV Decoder"]
        StbVorbis["stb_vorbis<br/>OGG Decoder"]
        DrMp3["dr_mp3<br/>MP3 Decoder"] 
        DrFlac["dr_flac<br/>FLAC Decoder"]
    end
    
    subgraph "File System"
        Files["Audio Files<br/>.wav .ogg .mp3 .flac"]
    end
    
    App --> Wav
    App --> WavStream
    Wav --> Detect
    WavStream --> Detect
    Detect --> LoadWav
    Detect --> LoadOgg
    Detect --> LoadMp3
    Detect --> LoadFlac
    LoadWav --> DrWav
    LoadOgg --> StbVorbis
    LoadMp3 --> DrMp3
    LoadFlac --> DrFlac
    DrWav --> Files
    StbVorbis --> Files
    DrMp3 --> Files
    DrFlac --> Files
```

Sources: [src/audiosource/wav/soloud_wav.cpp:266-292](), [src/audiosource/wav/soloud_wavstream.cpp:639-667]()

## Format Detection

SoLoud automatically detects audio file formats by examining file headers rather than relying on file extensions. The detection process uses magic bytes to identify formats:

```mermaid
graph TD
    Start["File Input"] --> Read["Read First 4 Bytes"]
    Read --> CheckOgg{"Magic = 'OggS'?"}
    CheckOgg -->|Yes| OggLoader["loadogg()"]
    CheckOgg -->|No| CheckRiff{"Magic = 'RIFF'?"}
    CheckRiff -->|Yes| WavLoader["loadwav()"]
    CheckRiff -->|No| CheckFlac{"Magic = 'fLaC'?"}
    CheckFlac -->|Yes| FlacLoader["loadflac()"]
    CheckFlac -->|No| TryMp3["Try loadmp3()"]
    TryMp3 --> Mp3Success{"MP3 Success?"}
    Mp3Success -->|Yes| Mp3Loader["MP3 Decoded"]
    Mp3Success -->|No| Error["FILE_LOAD_FAILED"]
    
    OggLoader --> Success["Format Detected"]
    WavLoader --> Success
    FlacLoader --> Success
    Mp3Loader --> Success
```

**Magic Byte Detection:**
- **OGG**: `MAKEDWORD('O','g','g','S')` - 0x5367674F
- **WAV**: `MAKEDWORD('R','I','F','F')` - 0x46464952  
- **FLAC**: `MAKEDWORD('f','L','a','C')` - 0x43614c66
- **MP3**: No magic bytes - attempted last via parsing

Sources: [src/audiosource/wav/soloud_wav.cpp:272-291](), [src/audiosource/wav/soloud_wavstream.cpp:641-666]()

## Memory vs Streaming Decoding

SoLoud provides two distinct approaches for audio decoding based on memory and performance requirements:

### In-Memory Decoding (`Wav` Class)

The `Wav` class loads and decodes entire audio files into memory as floating-point PCM data:

```mermaid
graph LR
    subgraph "Wav Class Process"
        File["Audio File"] --> Memory["MemoryFile"]
        Memory --> Decoder["Format Decoder"]
        Decoder --> PCM["float* mData<br/>(Complete PCM)"]
        PCM --> Instance["WavInstance"]
        Instance --> Output["Audio Output"]
    end
```

**Characteristics:**
- **Memory Usage**: Stores complete decoded audio in `mData` array
- **Performance**: Fast playback with no I/O during audio generation
- **Use Case**: Sound effects, music tracks, frequently played audio
- **Data Layout**: Interleaved floating-point samples, channel-separated storage

Sources: [src/audiosource/wav/soloud_wav.cpp:44-62](), [include/soloud_wav.h:57-58]()

### Streaming Decoding (`WavStream` Class)

The `WavStream` class decodes audio data on-demand in small chunks:

```mermaid
graph LR
    subgraph "WavStream Class Process"
        File["Audio File"] --> FileHandle["File Handle"]
        FileHandle --> Decoder["Format Decoder<br/>(Per-Request)"]
        Decoder --> Buffer["Temporary Buffer<br/>(512 samples)"]
        Buffer --> Instance["WavStreamInstance"]
        Instance --> Output["Audio Output"]
    end
```

**Characteristics:**
- **Memory Usage**: Minimal - only decoder state and small buffers
- **Performance**: Real-time decoding with I/O per audio request
- **Use Case**: Long music tracks, background audio, memory-constrained environments
- **Chunk Size**: 512-sample blocks processed per request

Sources: [src/audiosource/wav/soloud_wavstream.cpp:240-340](), [include/soloud_wavstream.h:86-90]()

## Decoder Implementation Details

### WAV Decoder Integration

```mermaid
graph TD
    subgraph "WAV Decoding Process"
        Init["drwav_init()"] --> Read["drwav_read_pcm_frames_f32()"]
        Read --> Convert["Channel Conversion<br/>(Interleaved → Separated)"]
        Convert --> Store["Store in mData[]"]
        Store --> Cleanup["drwav_uninit()"]
    end
```

**Key Functions:**
- **Memory**: [soloud_wav.cpp:94-133]() - `loadwav(MemoryFile*)`
- **Streaming**: [soloud_wavstream.cpp:422-442]() - `loadwav(File*)`
- **Processing**: 512-sample blocks with channel separation

Sources: [src/audiosource/wav/soloud_wav.cpp:116-129](), [src/audiosource/wav/soloud_wavstream.cpp:317-337]()

### OGG Vorbis Decoder Integration

```mermaid
graph TD
    subgraph "OGG Decoding Process"
        Open["stb_vorbis_open_memory()<br/>stb_vorbis_open_file()"] --> Frame["stb_vorbis_get_frame_float()"]
        Frame --> Buffer["Frame Buffering<br/>(Variable Size)"]
        Buffer --> Copy["Channel Copy<br/>(Planar Format)"]
        Copy --> Close["stb_vorbis_close()"]
    end
```

**Special Handling:**
- **Frame-based**: OGG provides variable-size frames requiring buffering
- **Seeking**: Native support via `stb_vorbis_seek()`
- **Memory Layout**: Planar format converted to SoLoud's channel-separated format

Sources: [src/audiosource/wav/soloud_wav.cpp:135-180](), [src/audiosource/wav/soloud_wavstream.cpp:290-316]()

### MP3 Decoder Integration

```mermaid
graph TD
    subgraph "MP3 Decoding Process"
        Init["drmp3_init()"] --> Read["drmp3_read_pcm_frames_f32()"]
        Read --> Convert["Sample Format<br/>(Float32)"]
        Convert --> Deinterleave["Channel Separation"]
        Deinterleave --> Cleanup["drmp3_uninit()"]
    end
```

**Characteristics:**
- **Variable Bitrate**: Automatic handling of VBR/CBR streams
- **Frame Count**: Pre-calculated via `drmp3_get_pcm_frame_count()`
- **Seeking**: Block-aligned seeking to frame boundaries

Sources: [src/audiosource/wav/soloud_wav.cpp:182-222](), [src/audiosource/wav/soloud_wavstream.cpp:269-289]()

### FLAC Decoder Integration

```mermaid
graph TD
    subgraph "FLAC Decoding Process"
        Open["drflac_open()"] --> Read["drflac_read_pcm_frames_f32()"]
        Read --> Precision["High Precision<br/>(Lossless)"]
        Precision --> Separate["Channel Separation"]
        Separate --> Close["drflac_close()"]
    end
```

**Features:**
- **Lossless**: Maintains original audio precision
- **Metadata**: Access to FLAC metadata blocks (not currently exposed)
- **Seeking**: Sample-accurate seeking support

Sources: [src/audiosource/wav/soloud_wav.cpp:224-264](), [src/audiosource/wav/soloud_wavstream.cpp:248-268]()

## File I/O Abstraction

All decoders use SoLoud's `File` abstraction layer to support multiple input sources:

```mermaid
graph TD
    subgraph "File Abstraction"
        DiskFile["DiskFile<br/>(Filesystem)"]
        MemoryFile["MemoryFile<br/>(RAM Buffer)"]
        StreamFile["Custom File<br/>(User Callback)"]
    end
    
    subgraph "Decoder Callbacks"
        ReadFunc["drwav_read_func()<br/>drmp3_read_func()<br/>drflac_read_func()"]
        SeekFunc["drwav_seek_func()<br/>drmp3_seek_func()<br/>drflac_seek_func()"]
    end
    
    DiskFile --> ReadFunc
    MemoryFile --> ReadFunc
    StreamFile --> ReadFunc
    DiskFile --> SeekFunc
    MemoryFile --> SeekFunc
    StreamFile --> SeekFunc
```

**Callback Functions:**
- **Read**: [soloud_wavstream.cpp:38-54]() - Routes to `File::read()`
- **Seek**: [soloud_wavstream.cpp:56-81]() - Routes to `File::seek()`

Sources: [src/audiosource/wav/soloud_wavstream.cpp:38-81](), [include/soloud_file.h:35-49]()

## Error Handling

The decoder system provides consistent error handling across all formats:

**Common Error Codes:**
- `FILE_LOAD_FAILED` - Decoder initialization failed
- `INVALID_PARAMETER` - Invalid input parameters
- `OUT_OF_MEMORY` - Memory allocation failed

**Error Propagation:**
1. Third-party decoder failure → `FILE_LOAD_FAILED`
2. File I/O error → Propagated from `File` layer  
3. Memory allocation → `OUT_OF_MEMORY` or null pointer

Sources: [src/audiosource/wav/soloud_wav.cpp:100-101](), [include/soloud_error.h:30-39]()

---

# Page: Real-time Parameter Control

# Real-time Parameter Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- include/soloud.h
- include/soloud_audiosource.h
- include/soloud_internal.h
- include/soloud_queue.h
- include/soloud_vic.h
- src/audiosource/vic/soloud_vic.cpp
- src/core/soloud.cpp
- src/core/soloud_audiosource.cpp
- src/core/soloud_bus.cpp
- src/core/soloud_core_3d.cpp
- src/core/soloud_core_basicops.cpp
- src/core/soloud_core_faderops.cpp
- src/core/soloud_core_filterops.cpp
- src/core/soloud_core_getters.cpp
- src/core/soloud_core_setters.cpp
- src/core/soloud_core_voicegroup.cpp
- src/core/soloud_core_voiceops.cpp
- src/core/soloud_fader.cpp

</details>



This document covers SoLoud's real-time parameter manipulation system, including faders, oscillators (LFOs), and schedulers for smoothly animating audio parameters during playback. For information about audio filters themselves, see [Audio Filters](#5.1). For 3D audio parameter control, see [3D Audio System](#3.3).

## Overview

SoLoud provides a comprehensive real-time parameter control system that allows smooth transitions and animations of audio parameters without audio artifacts like clicks or pops. The system operates on three main parameter categories:

- **Voice Parameters**: Volume, pan, relative play speed for individual audio instances
- **Filter Parameters**: Real-time control of filter attributes across all filter types  
- **Global Parameters**: Master volume and other engine-wide settings

## Fader System Architecture

The core of SoLoud's parameter control is the `Fader` class, which handles smooth parameter transitions and oscillations:

```mermaid
graph TD
    Soloud["Soloud Engine"]
    VoiceInstance["AudioSourceInstance"]
    FilterInstance["FilterInstance"]
    GlobalFader["mGlobalVolumeFader"]
    
    VoiceInstance --> VolumeFader["mVolumeFader"]
    VoiceInstance --> PanFader["mPanFader"]
    VoiceInstance --> SpeedFader["mRelativePlaySpeedFader"]
    VoiceInstance --> PauseScheduler["mPauseScheduler"]
    VoiceInstance --> StopScheduler["mStopScheduler"]
    
    FilterInstance --> FilterFader["Filter Parameter Faders"]
    
    Soloud --> GlobalFader
    
    VolumeFader --> FaderClass["Fader Class"]
    PanFader --> FaderClass
    SpeedFader --> FaderClass
    FilterFader --> FaderClass
    GlobalFader --> FaderClass
    PauseScheduler --> FaderClass
    StopScheduler --> FaderClass
    
    FaderClass --> SetMethod["set(from, to, time)"]
    FaderClass --> SetLFOMethod["setLFO(from, to, time)"]
    FaderClass --> GetMethod["get(currentTime)"]
```

**Fader Operation Modes**
```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> Linear: "set(from, to, time)"
    Inactive --> LFO: "setLFO(from, to, time)"
    Linear --> Inactive: "Time elapsed"
    LFO --> LFO: "Continuous oscillation"
    LFO --> Inactive: "Manual stop"
    Linear --> Linear: "New fade before completion"
```

Sources: [src/core/soloud_fader.cpp:29-94](), [include/soloud_audiosource.h:158-167](), [include/soloud.h:545-547]()

## Parameter Control API

SoLoud provides a unified API for controlling parameters across voice handles, filter instances, and global settings:

```mermaid
graph LR
    UserCode["User Code"]
    
    subgraph "Voice Parameters"
        fadeVolume["fadeVolume()"]
        fadePan["fadePan()"]
        fadeSpeed["fadeRelativePlaySpeed()"]
        oscillateVolume["oscillateVolume()"]
        oscillatePan["oscillatePan()"]
        oscillateSpeed["oscillateRelativePlaySpeed()"]
    end
    
    subgraph "Filter Parameters"
        setFilterParam["setFilterParameter()"]
        fadeFilterParam["fadeFilterParameter()"]
        oscillateFilterParam["oscillateFilterParameter()"]
    end
    
    subgraph "Global Parameters"
        fadeGlobalVol["fadeGlobalVolume()"]
        oscillateGlobalVol["oscillateGlobalVolume()"]
    end
    
    subgraph "Scheduling"
        schedulePause["schedulePause()"]
        scheduleStop["scheduleStop()"]
    end
    
    UserCode --> fadeVolume
    UserCode --> fadePan
    UserCode --> fadeSpeed
    UserCode --> oscillateVolume
    UserCode --> setFilterParam
    UserCode --> fadeFilterParam
    UserCode --> fadeGlobalVol
    UserCode --> schedulePause
```

Sources: [include/soloud.h:367-387](), [include/soloud.h:282-289](), [include/soloud.h:375-378]()

## Fading Operations

Fading creates smooth linear transitions between parameter values over a specified time duration. All fade operations follow the same pattern:

| Function | Parameters | Description |
|----------|------------|-------------|
| `fadeVolume(handle, to, time)` | Voice handle, target volume, duration | Fade voice volume |
| `fadePan(handle, to, time)` | Voice handle, target pan, duration | Fade voice panning |
| `fadeRelativePlaySpeed(handle, to, time)` | Voice handle, target speed, duration | Fade playback speed |
| `fadeGlobalVolume(to, time)` | Target volume, duration | Fade master volume |
| `fadeFilterParameter(handle, filterId, attrId, to, time)` | Voice/filter, parameter ID, target value, duration | Fade filter parameter |

**Fade Implementation Flow**
```mermaid
graph TD
    FadeCall["fadeVolume(handle, to, time)"]
    GetCurrent["Get current value"]
    CheckTime{"time <= 0?"}
    SetImmediate["Set value immediately"]
    ForEachVoice["FOR_ALL_VOICES_PRE"]
    SetFader["mVoice[ch]->mVolumeFader.set(from, to, time, streamTime)"]
    
    FadeCall --> GetCurrent
    GetCurrent --> CheckTime
    CheckTime -->|Yes| SetImmediate
    CheckTime -->|No| ForEachVoice
    ForEachVoice --> SetFader
```

Sources: [src/core/soloud_core_faderops.cpp:55-67](), [src/core/soloud_core_faderops.cpp:69-81](), [src/core/soloud_core_faderops.cpp:83-94]()

## Oscillation and LFO Operations

Oscillation creates continuous sinusoidal parameter changes, useful for vibrato, tremolo, and other periodic effects:

```mermaid
graph LR
    OscillateCall["oscillateVolume(handle, from, to, time)"]
    SetLFO["mVoice[ch]->mVolumeFader.setLFO(from, to, time, streamTime)"]
    SinWave["sin(t * frequency) * amplitude + offset"]
    
    OscillateCall --> SetLFO
    SetLFO --> SinWave
    
    subgraph "LFO Parameters"
        FromValue["from: minimum value"]
        ToValue["to: maximum value"] 
        Period["time: oscillation period"]
        Amplitude["amplitude = |to - from| / 2"]
        Offset["offset = (from + to) / 2"]
    end
```

**LFO Calculation**
The oscillation uses the formula: `sin(t * 2π/period) * amplitude + offset`

Where:
- `amplitude = |to - from| / 2`
- `offset = (from + amplitude)`
- `frequency = 2π / time`

Sources: [src/core/soloud_fader.cpp:48-59](), [src/core/soloud_fader.cpp:62-73](), [src/core/soloud_core_faderops.cpp:108-119]()

## Scheduling Operations

Schedulers allow delayed execution of operations using the fader system:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `schedulePause(handle, time)` | Pause voice after delay | Uses `mPauseScheduler` fader |
| `scheduleStop(handle, time)` | Stop voice after delay | Uses `mStopScheduler` fader |

```mermaid
graph TD
    ScheduleCall["schedulePause(handle, time)"]
    CheckTime{"time <= 0?"}
    ExecuteNow["setPause(handle, true)"]
    SetScheduler["mVoice[ch]->mPauseScheduler.set(1, 0, time, streamTime)"]
    AudioThread["Audio thread processing"]
    CheckScheduler["Check scheduler in mix_internal()"]
    ExecuteAction["Execute pause/stop"]
    
    ScheduleCall --> CheckTime
    CheckTime -->|Yes| ExecuteNow
    CheckTime -->|No| SetScheduler
    SetScheduler --> AudioThread
    AudioThread --> CheckScheduler
    CheckScheduler --> ExecuteAction
```

Sources: [src/core/soloud_core_faderops.cpp:31-41](), [src/core/soloud_core_faderops.cpp:43-53]()

## Filter Parameter Control

SoLoud provides real-time control over filter parameters for both global filters and per-voice filters:

```mermaid
graph TD
    FilterControl["Filter Parameter Control"]
    
    subgraph "Global Filters"
        GlobalSet["setFilterParameter(0, filterId, attrId, value)"]
        GlobalGet["getFilterParameter(0, filterId, attrId)"]
        GlobalFade["fadeFilterParameter(0, filterId, attrId, to, time)"]
    end
    
    subgraph "Voice Filters"
        VoiceSet["setFilterParameter(handle, filterId, attrId, value)"]
        VoiceGet["getFilterParameter(handle, filterId, attrId)"]
        VoiceFade["fadeFilterParameter(handle, filterId, attrId, to, time)"]
    end
    
    FilterControl --> GlobalSet
    FilterControl --> VoiceSet
    
    GlobalSet --> FilterInstance["mFilterInstance[filterId]->setFilterParameter()"]
    VoiceSet --> VoiceFilterInstance["mVoice[ch]->mFilter[filterId]->setFilterParameter()"]
```

**Filter Parameter Access Pattern**
- Handle `0` = Global filters (`mFilterInstance[filterId]`)
- Valid handle = Voice-specific filters (`mVoice[ch]->mFilter[filterId]`)
- `FOR_ALL_VOICES_PRE` macro handles voice groups automatically

Sources: [src/core/soloud_core_filterops.cpp:81-104](), [src/core/soloud_core_filterops.cpp:48-79](), [src/core/soloud_core_filterops.cpp:106-129]()

## Implementation Details

**Thread Safety**
All parameter control operations use the audio thread mutex to ensure safe concurrent access:

```mermaid
graph LR
    UserThread["User Thread"]
    AudioThread["Audio Thread"]
    Mutex["mAudioThreadMutex"]
    
    UserThread --> LockMutex["lockAudioMutex_internal()"]
    LockMutex --> SetParameter["Set fader/parameter"]
    SetParameter --> UnlockMutex["unlockAudioMutex_internal()"]
    
    AudioThread --> ProcessFaders["Process faders in mix_internal()"]
    ProcessFaders --> UpdateParameters["Update actual parameter values"]
```

**Voice Handle Resolution**
The `FOR_ALL_VOICES_PRE` and `FOR_ALL_VOICES_POST` macros handle both individual voices and voice groups automatically, resolving handles to actual voice indices.

**Fader Processing**
Faders are processed during each audio buffer generation cycle in the audio thread, ensuring sample-accurate parameter changes without audible artifacts.

Sources: [include/soloud_internal.h:93-109](), [src/core/soloud_fader.cpp:75-93](), [src/core/soloud_core_voiceops.cpp:140-161]()

---

# Page: Platform Support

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

# Page: Audio Backends

# Audio Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AUTHORS
- demos/android/default.properties
- demos/android/jni/Android.mk
- demos/android/jni/Application.mk
- demos/android/jni/main.cpp
- demos/enumerate/main.cpp
- include/soloud_openmpt.h
- include/soloud_tedsid.h
- scripts/gen_beef.py
- src/audiosource/openmpt/soloud_openmpt.cpp
- src/audiosource/openmpt/soloud_openmpt_dll.c
- src/backend/alsa/soloud_alsa.cpp
- src/backend/coreaudio/soloud_coreaudio.cpp
- src/backend/jack/soloud_jack.cpp
- src/backend/miniaudio/miniaudio.h
- src/backend/miniaudio/soloud_miniaudio.cpp
- src/backend/null/soloud_null.cpp
- src/backend/openal/soloud_openal.cpp
- src/backend/opensles/soloud_opensles.cpp
- src/backend/oss/soloud_oss.cpp
- src/backend/portaudio/soloud_portaudio.cpp
- src/backend/wasapi/soloud_wasapi.cpp
- src/backend/winmm/soloud_winmm.cpp
- src/backend/xaudio2/soloud_xaudio2.cpp

</details>



This document covers SoLoud's audio backend system, which provides platform-specific audio output implementations. Audio backends handle the final stage of the audio pipeline, delivering mixed audio data to the operating system's audio subsystem. For information about the core engine architecture that feeds data to these backends, see [Engine Architecture](#3.1). For details about dynamic library loading used by some backends, see [Dynamic Library Loading](#6.2).

## Architecture Overview

SoLoud's backend system follows a plugin-like architecture where each backend implements a common interface for audio output. The core engine selects an appropriate backend during initialization and delegates audio output responsibilities to it.

### Backend Interface Pattern

```mermaid
graph TD
    Engine["Soloud Engine Core"]
    BackendInit["Backend Init Functions"]
    BackendData["Platform-Specific Backend Data"]
    AudioOutput["System Audio Output"]
    
    Engine --> BackendInit
    BackendInit --> BackendData
    BackendData --> AudioOutput
    
    subgraph "Init Functions"
        wasapi_init["wasapi_init()"]
        alsa_init["alsa_init()"]
        openal_init["openal_init()"]
        winmm_init["winmm_init()"]
        others["...other backends"]
    end
    
    subgraph "Backend Data Structures"
        WASAPIData["WASAPIData"]
        ALSAData["ALSAData"] 
        OpenALData["Static Variables"]
        WinMMData["SoLoudWinMMData"]
    end
    
    BackendInit --> wasapi_init
    BackendInit --> alsa_init
    BackendInit --> openal_init
    BackendInit --> winmm_init
    BackendInit --> others
    
    wasapi_init --> WASAPIData
    alsa_init --> ALSAData
    openal_init --> OpenALData
    winmm_init --> WinMMData
```

Sources: [src/backend/wasapi/soloud_wasapi.cpp:279-373](), [src/backend/alsa/soloud_alsa.cpp:108-166](), [src/backend/openal/soloud_openal.cpp:156-193](), [src/backend/winmm/soloud_winmm.cpp:150-206]()

### Backend Lifecycle

```mermaid
graph LR
    Init["Backend Initialization"]
    PostInit["postinit_internal()"]
    SetCleanup["Set Cleanup Function"]
    AudioLoop["Audio Processing Loop"]
    Cleanup["Backend Cleanup"]
    
    Init --> PostInit
    PostInit --> SetCleanup
    SetCleanup --> AudioLoop
    AudioLoop --> Cleanup
    
    subgraph "Initialization Steps"
        CheckCompile["Check Compile-Time Support"]
        AllocData["Allocate Backend Data"]
        ConfigureAudio["Configure Audio Parameters"]
        StartAudio["Start Audio Processing"]
    end
    
    Init --> CheckCompile
    CheckCompile --> AllocData
    AllocData --> ConfigureAudio
    ConfigureAudio --> StartAudio
```

Sources: [src/backend/wasapi/soloud_wasapi.cpp:279-373](), [src/backend/alsa/soloud_alsa.cpp:108-166]()

## Available Backends

SoLoud supports multiple audio backends across different platforms:

| Backend | Platform | Compile Flag | Threading Model | Description |
|---------|----------|--------------|-----------------|-------------|
| WASAPI | Windows | `WITH_WASAPI` | Event-driven | Modern Windows Audio Session API |
| WinMM | Windows | `WITH_WINMM` | Thread-based | Legacy Windows Multimedia API |
| XAudio2 | Windows | `WITH_XAUDIO2` | Event-driven | DirectX audio API for gaming |
| ALSA | Linux | `WITH_ALSA` | Thread-based | Advanced Linux Sound Architecture |
| OSS | Unix/Linux | `WITH_OSS` | Thread-based | Open Sound System |
| JACK | Linux | `WITH_JACK` | Callback-based | Professional audio server |
| CoreAudio | macOS/iOS | `WITH_COREAUDIO` | Callback-based | Apple's audio framework |
| OpenAL | Cross-platform | `WITH_OPENAL` | Thread-based | Cross-platform 3D audio API |
| PortAudio | Cross-platform | `WITH_PORTAUDIO` | Callback-based | Portable audio I/O library |
| OpenSL ES | Android | `WITH_OPENSLES` | Thread-based | Android native audio API |
| MiniAudio | Cross-platform | `WITH_MINIAUDIO` | Callback-based | Single-header audio library |
| SDL1/SDL2 | Cross-platform | `WITH_SDL`/`WITH_SDL2` | Callback-based | Simple DirectMedia Layer |
| Null | All | `WITH_NULL` | None | Silent backend for testing |

Sources: [demos/enumerate/main.cpp:31-55](), [src/backend/wasapi/soloud_wasapi.cpp:28-38](), [src/backend/alsa/soloud_alsa.cpp:28-38]()

## Backend Selection and Initialization

### Automatic Backend Detection

```mermaid
graph TD
    SoloudInit["Soloud::init()"]
    AutoDetect["AUTO Backend Selected"]
    TryBackends["Try Backends in Priority Order"]
    Success["Backend Successfully Initialized"]
    Fallback["Try Next Backend"]
    Fail["Initialization Failed"]
    
    SoloudInit --> AutoDetect
    AutoDetect --> TryBackends
    TryBackends --> Success
    TryBackends --> Fallback
    Fallback --> TryBackends
    TryBackends --> Fail
    
    subgraph "Backend Priority"
        Platform["Platform-Specific Backends"]
        CrossPlatform["Cross-Platform Backends"] 
        Testing["Testing Backends"]
    end
    
    TryBackends --> Platform
    Platform --> CrossPlatform
    CrossPlatform --> Testing
```

Sources: [demos/enumerate/main.cpp:75-119]()

### Backend Enumeration Constants

The `Soloud` class defines backend enumeration constants:

```cpp
enum BACKENDS {
    AUTO = 0,
    SDL1 = 1,
    SDL2 = 2,
    PORTAUDIO = 3,
    WINMM = 4,
    XAUDIO2 = 5,
    WASAPI = 6,
    ALSA = 7,
    JACK = 8,
    OSS = 9,
    OPENAL = 10,
    COREAUDIO = 11,
    OPENSLES = 12,
    VITA_HOMEBREW = 13,
    NULLDRIVER = 14,
    NOSOUND = 15,
    MINIAUDIO = 16,
    BACKEND_MAX = 17
};
```

Sources: [demos/enumerate/main.cpp:33-53]()

## Threading Models

### Thread-Based Backends

Most backends use a dedicated audio thread that continuously fills audio buffers:

```mermaid
graph LR
    MainThread["Main Thread"]
    AudioThread["Audio Thread"]
    BackendData["Backend Data"]
    AudioBuffer["Audio Buffer"]
    SystemAudio["System Audio Output"]
    
    MainThread --> BackendData
    AudioThread --> BackendData
    AudioThread --> AudioBuffer
    AudioBuffer --> SystemAudio
    
    subgraph "Thread Communication"
        Events["Events/Signals"]
        SharedData["Shared Data Structures"]
        Mutexes["Thread Synchronization"]
    end
    
    AudioThread --> Events
    BackendData --> SharedData
    SharedData --> Mutexes
```

Example thread-based backends include ALSA, OSS, WinMM, and OpenAL.

Sources: [src/backend/alsa/soloud_alsa.cpp:62-79](), [src/backend/oss/soloud_oss.cpp:68-82](), [src/backend/winmm/soloud_winmm.cpp:79-102]()

### Callback-Based Backends

Some backends use system-provided callbacks for audio processing:

```mermaid
graph LR
    SystemCallback["System Audio Callback"]
    SoloudMix["Soloud::mix()"]
    AudioBuffer["Output Buffer"]
    
    SystemCallback --> SoloudMix
    SoloudMix --> AudioBuffer
    
    subgraph "Callback Examples"
        PortAudio["portaudio_callback()"]
        CoreAudio["coreaudio_fill_buffer()"]
        JACK["jack_callback()"]
        MiniAudio["soloud_miniaudio_audiomixer()"]
    end
    
    SystemCallback --> PortAudio
    SystemCallback --> CoreAudio  
    SystemCallback --> JACK
    SystemCallback --> MiniAudio
```

Sources: [src/backend/portaudio/soloud_portaudio.cpp:67-80](), [src/backend/coreaudio/soloud_coreaudio.cpp:89-94](), [src/backend/jack/soloud_jack.cpp:49-68](), [src/backend/miniaudio/soloud_miniaudio.cpp:53-57]()

### Event-Driven Backends

Advanced backends like WASAPI and XAudio2 use event-driven models:

```mermaid
graph TD
    AudioThread["Audio Thread"]
    WaitEvent["WaitForSingleObject()"]
    BufferAvailable["Buffer Available Event"]
    FillBuffer["Fill Audio Buffer"]
    SubmitBuffer["Submit to System"]
    
    AudioThread --> WaitEvent
    WaitEvent --> BufferAvailable
    BufferAvailable --> FillBuffer
    FillBuffer --> SubmitBuffer
    SubmitBuffer --> WaitEvent
    
    subgraph "Event Sources"
        SystemEvents["System Audio Events"]
        BufferEvents["Buffer Completion Events"]
        DeviceEvents["Device Change Events"]
    end
    
    BufferAvailable --> SystemEvents
    BufferAvailable --> BufferEvents
    BufferAvailable --> DeviceEvents
```

Sources: [src/backend/wasapi/soloud_wasapi.cpp:146-243](), [src/backend/xaudio2/soloud_xaudio2.cpp:109-133]()

## Platform-Specific Considerations

### Windows Backends

Windows offers multiple audio APIs with different characteristics:

- **WASAPI**: Modern, low-latency, supports device change notifications
- **XAudio2**: Gaming-focused, part of DirectX, hardware acceleration
- **WinMM**: Legacy compatibility, simple but higher latency

```mermaid
graph TD
    WindowsApp["Windows Application"]
    
    subgraph "Audio APIs"
        WASAPI["WASAPI<br/>IAudioClient"]
        XAudio2["XAudio2<br/>IXAudio2"]
        WinMM["WinMM<br/>waveOut*"]
    end
    
    subgraph "System Layer"
        AudioEngine["Windows Audio Engine"]
        Drivers["Audio Drivers"]
        Hardware["Audio Hardware"]
    end
    
    WindowsApp --> WASAPI
    WindowsApp --> XAudio2
    WindowsApp --> WinMM
    
    WASAPI --> AudioEngine
    XAudio2 --> AudioEngine
    WinMM --> AudioEngine
    
    AudioEngine --> Drivers
    Drivers --> Hardware
```

Sources: [src/backend/wasapi/soloud_wasapi.cpp:279-373](), [src/backend/xaudio2/soloud_xaudio2.cpp:185-244](), [src/backend/winmm/soloud_winmm.cpp:150-206]()

### Linux Audio Stack

Linux provides several audio systems:

- **ALSA**: Low-level kernel interface, direct hardware access
- **JACK**: Professional audio server with low latency
- **OSS**: Older Unix standard, still supported

### Mobile Platforms

Mobile platforms require special handling:

- **OpenSL ES** (Android): Native audio API for Android applications
- **CoreAudio** (iOS): Apple's framework for iOS and macOS

Sources: [src/backend/opensles/soloud_opensles.cpp:181-292](), [src/backend/coreaudio/soloud_coreaudio.cpp:96-147]()

## Backend Compilation and Conditional Support

Each backend is conditionally compiled based on preprocessor definitions:

```cpp
#if !defined(WITH_WASAPI)
namespace SoLoud {
    result wasapi_init(Soloud *aSoloud, unsigned int aFlags, 
                      unsigned int aSamplerate, unsigned int aBuffer) {
        return NOT_IMPLEMENTED;
    }
}
#else
// Actual implementation
#endif
```

This pattern allows SoLoud to be compiled with only the backends needed for a specific platform, reducing binary size and dependencies.

Sources: [src/backend/wasapi/soloud_wasapi.cpp:28-38](), [src/backend/alsa/soloud_alsa.cpp:28-36](), [src/backend/openal/soloud_openal.cpp:30-38]()

---

# Page: Dynamic Library Loading

# Dynamic Library Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/backend/openal/soloud_openal_dll.c
- src/backend/portaudio/soloud_portaudio_dll.c
- src/backend/sdl/soloud_sdl1.cpp
- src/backend/sdl/soloud_sdl1_dll.c
- src/backend/sdl/soloud_sdl2.cpp
- src/backend/sdl/soloud_sdl2_dll.c

</details>



This document covers SoLoud's dynamic library loading system for audio backends. The system allows SoLoud to optionally use platform-specific audio libraries at runtime without requiring them to be statically linked, providing better portability and deployment flexibility.

For information about the audio backends themselves, see [Audio Backends](#6.1). For build-time configuration of backend support, see [Build System](#8.1).

## Overview

SoLoud implements a dynamic loading system that attempts to load platform-specific audio libraries at runtime rather than linking them statically at compile time. This approach provides several benefits:

- **Optional Dependencies**: Applications can run even if certain audio libraries are not installed
- **Smaller Distributions**: Avoid bundling large audio libraries when alternatives exist
- **Runtime Selection**: Choose the best available backend based on what's installed
- **Deployment Flexibility**: Deploy the same binary to systems with different audio library configurations

The dynamic loading system follows a consistent pattern across all supported backends, using platform-specific APIs (`LoadLibrary`/`GetProcAddress` on Windows, `dlopen`/`dlsym` on Unix-like systems) to load libraries and resolve function addresses.

## System Architecture

The dynamic loading system consists of several key components working together:

```mermaid
graph TD
    subgraph "SoLoud Backend"
        BACKEND["Backend Implementation<br/>(e.g., soloud_sdl2.cpp)"]
        INIT["Backend Init Function<br/>(e.g., sdl2_init)"]
    end
    
    subgraph "Dynamic Loading Layer"
        DLL_FILE["DLL Wrapper<br/>(e.g., soloud_sdl2_dll.c)"]
        LOAD_FUNC["dll_load_function<br/>(e.g., sdl2_load_dll)"]
        WRAPPER_FUNCS["Wrapper Functions<br/>(e.g., dll_SDL2_*)"]
        DETECT_FUNC["Detection Function<br/>(e.g., dll_SDL2_found)"]
    end
    
    subgraph "Platform Layer"
        WIN_API["Windows APIs<br/>LoadLibrary<br/>GetProcAddress"]
        UNIX_API["Unix APIs<br/>dlopen<br/>dlsym"]
    end
    
    subgraph "External Libraries"
        LIB_WIN["Library Files (Windows)<br/>SDL2.dll<br/>OpenAL32.dll<br/>portaudio_x86.dll"]
        LIB_UNIX["Library Files (Unix)<br/>libSDL2.so<br/>libopenal.so<br/>libportaudio_x86.so"]
    end
    
    BACKEND --> DETECT_FUNC
    INIT --> WRAPPER_FUNCS
    WRAPPER_FUNCS --> LOAD_FUNC
    DETECT_FUNC --> LOAD_FUNC
    
    LOAD_FUNC --> WIN_API
    LOAD_FUNC --> UNIX_API
    
    WIN_API --> LIB_WIN
    UNIX_API --> LIB_UNIX
```

Sources: [src/backend/sdl/soloud_sdl2.cpp:86-89](), [src/backend/sdl/soloud_sdl2_dll.c:84-118](), [src/backend/openal/soloud_openal_dll.c:133-187](), [src/backend/portaudio/soloud_portaudio_dll.c:93-128]()

## Dynamic Loading Pattern

Each backend that supports dynamic loading follows a consistent implementation pattern:

```mermaid
flowchart TD
    START["Backend Initialization"] --> CHECK["Call dll_*_found()"]
    CHECK --> LOADED{"Library Already<br/>Loaded?"}
    
    LOADED -->|Yes| SUCCESS["Return Success"]
    LOADED -->|No| OPEN["Open Library<br/>(platform-specific)"]
    
    OPEN --> FOUND{"Library<br/>Found?"}
    FOUND -->|No| FAIL["Return Failure"]
    FOUND -->|Yes| RESOLVE["Resolve Function<br/>Addresses"]
    
    RESOLVE --> VALIDATE["Validate All<br/>Functions Found"]
    VALIDATE --> ALL_OK{"All Functions<br/>Available?"}
    
    ALL_OK -->|No| CLEANUP["Clean Up<br/>Return Failure"]
    ALL_OK -->|Yes| STORE["Store Function<br/>Pointers"]
    
    STORE --> SUCCESS
    CLEANUP --> FAIL
    SUCCESS --> USE["Use Wrapper<br/>Functions"]
    FAIL --> FALLBACK["Try Next Backend<br/>or Fail"]
```

Sources: [src/backend/sdl/soloud_sdl2_dll.c:84-118](), [src/backend/openal/soloud_openal_dll.c:133-187](), [src/backend/portaudio/soloud_portaudio_dll.c:93-128]()

### Function Pointer Declarations

Each DLL wrapper file declares function pointer types and static variables:

```c
// Example from SDL2
typedef SDL_AudioDeviceID (*SDL2_OpenAudioDevice_t)(const char* device, ...);
static SDL2_OpenAudioDevice_t SDL2_OpenAudioDevice = NULL;
```

Sources: [src/backend/sdl/soloud_sdl2_dll.c:34-49](), [src/backend/openal/soloud_openal_dll.c:69-99](), [src/backend/portaudio/soloud_portaudio_dll.c:35-52]()

### Platform-Specific Loading

The system abstracts platform differences through helper functions:

| Platform | Library Opening | Symbol Resolution |
|----------|----------------|-------------------|
| Windows | `LoadLibraryA()` | `GetProcAddress()` |
| Unix/Linux | `dlopen()` | `dlsym()` |
| macOS | Framework paths + `dlopen()` | `dlsym()` |

Sources: [src/backend/sdl/soloud_sdl2_dll.c:51-82](), [src/backend/openal/soloud_openal_dll.c:101-131](), [src/backend/portaudio/soloud_portaudio_dll.c:56-89]()

## Backend-Specific Implementations

### SDL2 Dynamic Loading

The SDL2 backend loads the SDL2 library dynamically and provides wrapper functions for core audio operations:

**Library Search Order:**
- Windows: `SDL2.dll`
- macOS: `/Library/Frameworks/SDL2.framework/SDL2`
- Linux: `SDL2.so`, `libSDL2.so`

**Key Functions:**
- `dll_SDL2_found()` - Detection function
- `dll_SDL2_OpenAudioDevice()` - Audio device creation
- `dll_SDL2_CloseAudioDevice()` - Cleanup
- `dll_SDL2_PauseAudioDevice()` - Playback control

Sources: [src/backend/sdl/soloud_sdl2_dll.c:68-75](), [src/backend/sdl/soloud_sdl2_dll.c:120-161](), [src/backend/sdl/soloud_sdl2.cpp:86-89]()

### OpenAL Dynamic Loading

The OpenAL implementation includes special handling for static linking and multiple library names:

**Library Search Order:**
- Windows: `soft_oal.dll`, `OpenAL32.dll`
- Unix: `libopenal.so`

**Special Features:**
- `SOLOUD_STATIC_OPENAL` compilation option for static linking
- Comprehensive function coverage including context management
- Both AL and ALC function families

**Key Functions:**
- `dll_al_found()` - Detection function
- `dll_alc_OpenDevice()` - Device management
- `dll_al_SourcePlay()` - Audio source control
- `dll_al_BufferData()` - Audio buffer management

Sources: [src/backend/openal/soloud_openal_dll.c:42-66](), [src/backend/openal/soloud_openal_dll.c:104-108](), [src/backend/openal/soloud_openal_dll.c:189-285]()

### PortAudio Dynamic Loading

PortAudio support focuses on essential streaming functions:

**Library Names:**
- Windows: `portaudio_x86.dll`
- Unix: `libportaudio_x86.so`

**Core Functions:**
- `dll_Pa_found()` - Detection function
- `dll_Pa_Initialize()` - Library initialization
- `dll_Pa_OpenDefaultStream()` - Stream creation
- `dll_Pa_StartStream()` - Playback control

Sources: [src/backend/portaudio/soloud_portaudio_dll.c:59-62](), [src/backend/portaudio/soloud_portaudio_dll.c:130-175]()

### SDL1 Dynamic Loading

Legacy SDL 1.x support with simplified audio interface:

**Library Search Order:**
- Windows: `SDL.dll`
- macOS: `/Library/Frameworks/SDL.framework/SDL`
- Unix: `SDL.so`, `libSDL.so`

**Functions:**
- `dll_SDL1_found()` - Detection function
- `dll_SDL1_OpenAudio()` - Audio initialization
- `dll_SDL1_PauseAudio()` - Playback control

Sources: [src/backend/sdl/soloud_sdl1_dll.c:44-47](), [src/backend/sdl/soloud_sdl1_dll.c:107-129](), [src/backend/sdl/soloud_sdl1.cpp:46-50]()

## Error Handling and Fallbacks

The dynamic loading system implements robust error handling:

```mermaid
graph TD
    TRY_LOAD["Attempt Library Load"] --> SUCCESS{"Load<br/>Successful?"}
    
    SUCCESS -->|Yes| VALIDATE["Validate Functions"]
    SUCCESS -->|No| MARK_UNAVAILABLE["Mark Backend<br/>Unavailable"]
    
    VALIDATE --> ALL_FOUND{"All Functions<br/>Resolved?"}
    ALL_FOUND -->|Yes| READY["Backend Ready"]
    ALL_FOUND -->|No| PARTIAL_FAIL["Mark as Failed"]
    
    PARTIAL_FAIL --> MARK_UNAVAILABLE
    MARK_UNAVAILABLE --> NEXT_BACKEND["Try Next Backend"]
    
    READY --> RUNTIME_CALL["Runtime Function Call"]
    RUNTIME_CALL --> CHECK_LOADED{"Library<br/>Loaded?"}
    
    CHECK_LOADED -->|Yes| CALL_FUNCTION["Call Through<br/>Function Pointer"]
    CHECK_LOADED -->|No| RETURN_ERROR["Return Error Code"]
    
    CALL_FUNCTION --> RESULT["Return Result"]
    RETURN_ERROR --> FALLBACK_BACKEND["Backend Falls Back"]
```

**Error Response Patterns:**
- **Library Not Found**: Return `DLL_NOT_FOUND` or similar error code
- **Function Missing**: Set function pointers to NULL, fail validation
- **Runtime Calls**: Check if loaded before calling, return error codes if not available

Sources: [src/backend/sdl/soloud_sdl2.cpp:88-89](), [src/backend/openal/soloud_openal_dll.c:185-186](), [src/backend/portaudio/soloud_portaudio_dll.c:122-124]()

## Integration with Backend Selection

The dynamic loading system integrates with SoLoud's backend auto-detection mechanism. Each backend's initialization function calls the corresponding `dll_*_found()` function to determine availability before attempting to use the backend.

**Backend Priority and Fallback:**
1. Backends check library availability using detection functions
2. SoLoud attempts backends in priority order
3. First successfully loaded backend is used
4. Failed backends are skipped automatically

This system ensures that SoLoud can gracefully handle missing libraries and automatically select the best available audio backend for the current system configuration.

Sources: [src/backend/sdl/soloud_sdl2.cpp:88-89](), [src/backend/openal/soloud_openal_dll.c:189-192](), [src/backend/portaudio/soloud_portaudio_dll.c:130-133]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/glue/python/test_python.py
- include/soloud_c.h
- include/soloud_sfxr.h
- scripts/checkapidoc.py
- scripts/compile_gamemaker_dll.bat
- scripts/gen_autoit.py
- scripts/gen_blitzmax.py
- scripts/gen_cs.py
- scripts/gen_d.py
- scripts/gen_gamemaker.py
- scripts/gen_python.py
- scripts/gen_rpgmaker.py
- scripts/gen_ruby.py
- scripts/make_gmez.bat
- scripts/makeglue.py
- src/audiosource/sfxr/soloud_sfxr.cpp
- src/c_api/soloud.def
- src/c_api/soloud_c.cpp
- src/tools/codegen/main.cpp

</details>



This document covers SoLoud's language binding system, which provides access to the audio engine from multiple programming languages beyond C++. The binding system uses automatic code generation to create consistent APIs across languages like Python, C#, D, Ruby, and others.

For information about the core C++ API, see [Core Engine](#3). For platform-specific implementations, see [Platform Support](#6).

## Architecture Overview

SoLoud's language binding system is built on a layered architecture that starts with the C++ core and generates language-specific wrappers through an automated process.

### Binding System Architecture

```mermaid
graph TB
    subgraph "C++ Core Engine"
        HEADERS["C++ Header Files<br/>include/*.h"]
        CORE["C++ Implementation<br/>src/core/"]
    end
    
    subgraph "Code Generation Layer"
        CODEGEN["Code Generator<br/>src/tools/codegen/main.cpp"]
        PARSER["Header Parser<br/>AST Analysis"]
    end
    
    subgraph "C API Foundation"
        CAPI_H["Generated C Header<br/>include/soloud_c.h"]
        CAPI_CPP["Generated C Wrapper<br/>src/c_api/soloud_c.cpp"]
        CAPI_DEF["Export Definitions<br/>src/c_api/soloud.def"]
    end
    
    subgraph "Generated Data"
        CODEGEN_PY["API Metadata<br/>scripts/soloud_codegen.py"]
    end
    
    subgraph "Language Generators"
        GEN_PY["Python Generator<br/>scripts/gen_python.py"]
        GEN_CS["C# Generator<br/>scripts/gen_cs.py"]
        GEN_D["D Generator<br/>scripts/gen_d.py"]
        GEN_RUBY["Ruby Generator<br/>scripts/gen_ruby.py"]
        GEN_OTHER["Other Generators<br/>GameMaker, BlitzMax, etc."]
    end
    
    subgraph "Target Language Bindings"
        BIND_PY["Python Module<br/>glue/soloud.py"]
        BIND_CS["C# Assembly<br/>glue/soloud.cs"]
        BIND_D["D Module<br/>glue/soloud.d"]
        BIND_RUBY["Ruby Module<br/>glue/soloud.rb"]
        BIND_OTHER["Other Language<br/>Bindings"]
    end
    
    HEADERS --> CODEGEN
    CODEGEN --> PARSER
    PARSER --> CAPI_H
    PARSER --> CAPI_CPP
    PARSER --> CAPI_DEF
    PARSER --> CODEGEN_PY
    
    CODEGEN_PY --> GEN_PY
    CODEGEN_PY --> GEN_CS
    CODEGEN_PY --> GEN_D
    CODEGEN_PY --> GEN_RUBY
    CODEGEN_PY --> GEN_OTHER
    
    GEN_PY --> BIND_PY
    GEN_CS --> BIND_CS
    GEN_D --> BIND_D
    GEN_RUBY --> BIND_RUBY
    GEN_OTHER --> BIND_OTHER
    
    CAPI_CPP --> BIND_PY
    CAPI_CPP --> BIND_CS
    CAPI_CPP --> BIND_D
    CAPI_CPP --> BIND_RUBY
    CAPI_CPP --> BIND_OTHER
```

Sources: [src/tools/codegen/main.cpp:1-1143](), [scripts/gen_python.py:1-254](), [scripts/gen_cs.py:1-248](), [include/soloud_c.h:1-579](), [src/c_api/soloud_c.cpp:1-3939]()

## Code Generation System

The binding generation process uses a custom C++ parser that extracts API information from header files and generates both the C API wrapper and language-specific bindings.

### Code Generation Flow

```mermaid
flowchart TD
    START["Build Process Starts"]
    
    subgraph "Header Analysis"
        LOAD["Load C++ Headers<br/>gIncludeFile array"]
        PARSE["Parse C++ Syntax<br/>token() function"]
        AST["Build Class/Method<br/>Data Structures"]
    end
    
    subgraph "C API Generation"
        EMIT_H["Generate C Header<br/>emit functions"]
        EMIT_CPP["Generate C Wrapper<br/>emit_func()"]
        EMIT_DEF["Generate Export Def<br/>Windows DLL"]
    end
    
    subgraph "Metadata Generation"
        EMIT_PY["Generate Python Data<br/>soloud_codegen.py"]
        ENUMS["Extract Enumerations<br/>soloud_enum"]
        TYPES["Extract Type Info<br/>soloud_type"]
        FUNCS["Extract Functions<br/>soloud_func"]
    end
    
    subgraph "Language Binding Generation"
        LANG_GEN["Run Language Generators<br/>gen_*.py scripts"]
        TYPE_MAP["Map C Types to<br/>Target Language Types"]
        WRAP_GEN["Generate Wrapper<br/>Classes/Functions"]
    end
    
    START --> LOAD
    LOAD --> PARSE
    PARSE --> AST
    
    AST --> EMIT_H
    AST --> EMIT_CPP
    AST --> EMIT_DEF
    
    AST --> EMIT_PY
    EMIT_PY --> ENUMS
    EMIT_PY --> TYPES
    EMIT_PY --> FUNCS
    
    ENUMS --> LANG_GEN
    TYPES --> LANG_GEN
    FUNCS --> LANG_GEN
    
    LANG_GEN --> TYPE_MAP
    TYPE_MAP --> WRAP_GEN
```

Sources: [src/tools/codegen/main.cpp:300-656](), [src/tools/codegen/main.cpp:838-1063](), [scripts/gen_python.py:17-38]()

### Header Parsing Process

The code generator includes a custom C++ parser that processes specific header files to extract class and method information:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `token()` | Lexical analysis of C++ source | [src/tools/codegen/main.cpp:175-219]() |
| `parse()` | Syntax analysis and AST building | [src/tools/codegen/main.cpp:300-656]() |
| `parse_params()` | Function parameter extraction | [src/tools/codegen/main.cpp:232-298]() |
| `is_banned()` | Filter internal/unsuitable classes | [src/tools/codegen/main.cpp:125-136]() |

The parser processes these key header files to extract the public API:
- `soloud.h` - Main engine class
- `soloud_*.h` - Audio sources and filters
- Excludes internal headers like `soloud_internal.h`

Sources: [src/tools/codegen/main.cpp:40-78](), [src/tools/codegen/main.cpp:125-136]()

## C API Foundation

The C API serves as the foundation layer for all language bindings, providing a C-compatible interface to the C++ engine. This layer handles object lifetime management and type conversions.

### C API Structure

```mermaid
classDiagram
    class SoloudEngine {
        +void* Soloud_create()
        +void Soloud_destroy(void* ptr)
        +int Soloud_init(void* ptr)
        +unsigned int Soloud_play(void* ptr, AudioSource* sound)
        +void Soloud_setGlobalVolume(void* ptr, float volume)
    }
    
    class AudioSourceWrapper {
        +void* Wav_create()
        +void Wav_destroy(void* ptr)
        +int Wav_load(void* ptr, const char* filename)
        +void Wav_setVolume(void* ptr, float volume)
    }
    
    class FilterWrapper {
        +void* BassboostFilter_create()
        +void BassboostFilter_destroy(void* ptr)
        +int BassboostFilter_setParams(void* ptr, float boost)
    }
    
    SoloudEngine --> AudioSourceWrapper : manages
    SoloudEngine --> FilterWrapper : applies
```

### Type System and Conventions

The C API uses consistent naming and type mapping conventions:

| C++ Type | C API Type | Purpose |
|----------|------------|---------|
| `Soloud*` | `void*` | Opaque engine handle |
| `AudioSource*` | `void*` | Opaque audio source handle |
| `Filter*` | `void*` | Opaque filter handle |
| `bool` | `int` | Boolean values (0/1) |
| `handle` | `unsigned int` | Voice handles |
| `time` | `double` | Time values in seconds |

Function naming follows the pattern: `ClassName_methodName(void* aClassPtr, ...parameters)`

Sources: [include/soloud_c.h:131-163](), [src/c_api/soloud_c.cpp:66-74](), [src/tools/codegen/main.cpp:116-123]()

### Memory Management

The C API provides constructor/destructor pairs for each class:

```c
// Creation functions
Soloud* Soloud_create();
Wav* Wav_create();
BassboostFilter* BassboostFilter_create();

// Destruction functions  
void Soloud_destroy(Soloud* aSoloud);
void Wav_destroy(Wav* aWav);
void BassboostFilter_destroy(BassboostFilter* aBassboostFilter);
```

Language bindings handle object lifetime using their native patterns (RAII, garbage collection, etc.).

Sources: [src/tools/codegen/main.cpp:710-727](), [include/soloud_c.h:168-169]()

## Language-Specific Bindings

Each supported language has its own generator that creates idiomatic wrappers around the C API.

### Python Bindings

The Python bindings provide object-oriented wrappers with automatic memory management using context managers:

```mermaid
graph LR
    subgraph "Python Layer"
        PY_CLASS["Python Classes<br/>Soloud(), Wav(), etc."]
        PY_CTYPES["ctypes Declarations<br/>Function Prototypes"]
    end
    
    subgraph "Generated Components"
        RAW_FUNCS["Raw DLL Functions<br/>Function Mapping"]
        TYPE_MAP["C to Python Types<br/>ctypes Type Mapping"]
        OOP_WRAP["OOP Wrappers<br/>Class Definitions"]
    end
    
    PY_CLASS --> RAW_FUNCS
    RAW_FUNCS --> TYPE_MAP
    TYPE_MAP --> OOP_WRAP
```

Key features of Python bindings:
- Automatic DLL loading with fallback paths
- Context manager support (`with` statements)
- Pythonic naming (`camelCase` → `underscore_style`)
- Automatic string encoding for Unicode support

Sources: [scripts/gen_python.py:65-104](), [scripts/gen_python.py:152-249](), [scripts/gen_python.py:40-52]()

### C# Bindings

The C# bindings use P/Invoke for native interop with automatic marshalling:

| Feature | Implementation |
|---------|----------------|
| Object Model | Classes inherit from `SoloudObject` |
| Memory Management | `IDisposable` pattern with finalizers |
| Marshalling | Automatic string conversion via `MarshalAs` |
| Constants | Static readonly fields in classes |

Example C# class structure:
```csharp
public class Soloud : SoloudObject, IDisposable
{
    public const int CLIP_ROUNDOFF = 1;
    
    [DllImport("soloud_x86.dll", CallingConvention = CallingConvention.Cdecl)]
    internal static extern IntPtr Soloud_create();
    
    public void Dispose() { /* cleanup */ }
}
```

Sources: [scripts/gen_cs.py:129-242](), [scripts/gen_cs.py:40-55](), [scripts/gen_cs.py:122-127]()

### D Language Bindings

The D bindings provide a struct-based interface with compile-time safety annotations:

```d
public struct Soloud
{
    pure @safe nothrow @nogc:
    public enum CLIP_ROUNDOFF = 1;
    
    public SoloudObject soloudObject;
    alias soloudObject this;
    
    public static create() { return Soloud(SoloudObject(Soloud_create())); }
}
```

Sources: [scripts/gen_d.py:120-202](), [scripts/gen_d.py:39-51]()

### Specialized Bindings

SoLoud also provides bindings for game development environments:

| Platform | Generator | Target Use Case |
|----------|-----------|-----------------|
| GameMaker | `gen_gamemaker.py` | GameMaker Studio games |
| BlitzMax | `gen_blitzmax.py` | BlitzMax applications |
| RPGMaker | `gen_rpgmaker.py` | RPGMaker games |
| AutoIt | `gen_autoit.py` | AutoIt scripting |

Sources: [scripts/gen_gamemaker.py:1-376](), [scripts/gen_blitzmax.py:1-66](), [scripts/gen_rpgmaker.py:1-706]()

## Usage Examples

### Python Example

```python
from soloud import *

# Context manager automatically handles cleanup
with Soloud() as audiolib:
    audiolib.init()
    audiolib.set_global_volume(10)
    
    # Create and configure audio source
    speech = Speech()
    speech.set_text("Hello Python World!")
    
    # Apply effects
    flanger = FlangerFilter()
    speech.set_filter(0, flanger)
    
    # Play audio
    audiolib.play(speech)
```

### Error Handling and Validation

The binding system includes several validation mechanisms:

| Tool | Purpose | Location |
|------|---------|----------|
| `checkapidoc.py` | Verify API documentation coverage | [scripts/checkapidoc.py:1-46]() |
| Parameter validation | Check unsupported types in GameMaker | [scripts/gen_gamemaker.py:31-49]() |
| Type safety | Compile-time checking in D bindings | [scripts/gen_d.py:45]() |

The validation tools help ensure binding quality and completeness across all supported languages.

Sources: [demos/glue/python/test_python.py:1-28](), [scripts/checkapidoc.py:24-44](), [scripts/gen_gamemaker.py:36-49]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/soloud_c.h
- include/soloud_sfxr.h
- src/audiosource/sfxr/soloud_sfxr.cpp
- src/c_api/soloud.def
- src/c_api/soloud_c.cpp
- src/tools/codegen/main.cpp

</details>



The C API is an automatically generated C wrapper that provides a Foreign Function Interface (FFI) for the C++ SoLoud audio engine. This allows languages that can call C functions to use SoLoud without requiring C++ bindings.

For information about automatically generated language bindings that build on top of this C API, see [Generated Language Bindings](#7.2).

## Overview

The C API system consists of a code generator that parses SoLoud's C++ header files and automatically produces a complete C wrapper. This includes:

- Opaque pointer types for all C++ classes
- C functions that wrap every public C++ method
- A unified enumeration containing all C++ enum values
- Proper memory management functions for object creation and destruction

**C API Code Generation Architecture**

```mermaid
graph TD
    subgraph "Input Sources"
        CPP_HEADERS["C++ Header Files<br/>soloud.h, soloud_*.h"]
        PARSER_CONFIG["Parser Configuration<br/>gIncludeFile[]"]
    end
    
    subgraph "Code Generator"
        TOKENIZER["Tokenizer<br/>token()"]
        PARSER["C++ Parser<br/>parse()"]
        AST["AST Structures<br/>Class, Method, Enum"]
        GENERATOR["Code Generator<br/>generate()"]
    end
    
    subgraph "Generated Outputs"
        C_HEADER["soloud_c.h<br/>C Function Declarations"]
        C_IMPL["soloud_c.cpp<br/>C++ to C Wrappers"]
        DEF_FILE["soloud.def<br/>Windows DLL Exports"]
        PY_DATA["soloud_codegen.py<br/>Python Binding Data"]
    end
    
    CPP_HEADERS --> TOKENIZER
    PARSER_CONFIG --> PARSER
    TOKENIZER --> PARSER
    PARSER --> AST
    AST --> GENERATOR
    GENERATOR --> C_HEADER
    GENERATOR --> C_IMPL
    GENERATOR --> DEF_FILE
    GENERATOR --> PY_DATA
```

Sources: [src/tools/codegen/main.cpp:1-1143]()

## Code Generator Architecture

The code generator is implemented as a single-pass parser that processes C++ header files and builds an Abstract Syntax Tree (AST) representation of classes, methods, and enumerations.

**Parser Components and Data Flow**

```mermaid
graph TD
    subgraph "Parsing Phase"
        INPUT["Header Files"]
        TOKENIZER["token()<br/>Line 175-219"]
        SYNTAX_PARSER["parse()<br/>Line 300-656"]
        INHERITANCE["inherit_stuff()<br/>Line 1074-1111"]
    end
    
    subgraph "AST Structures"
        METHOD_STRUCT["Method Struct<br/>Line 82-91"]
        ENUM_STRUCT["Enum Struct<br/>Line 93-97"]
        CLASS_STRUCT["Class Struct<br/>Line 99-105"]
        GLOBAL_CLASSES["gClass Vector<br/>Line 107"]
    end
    
    subgraph "Generation Phase"
        FILE_HEADER["fileheader()<br/>Line 658-693"]
        EMIT_CPP["emit_cppstart()<br/>Line 695-708"]
        EMIT_FUNCTIONS["emit_func()<br/>Line 737-835"]
        EMIT_CTORS["emit_ctor/dtor()<br/>Line 710-728"]
    end
    
    INPUT --> TOKENIZER
    TOKENIZER --> SYNTAX_PARSER
    SYNTAX_PARSER --> METHOD_STRUCT
    SYNTAX_PARSER --> ENUM_STRUCT
    SYNTAX_PARSER --> CLASS_STRUCT
    CLASS_STRUCT --> GLOBAL_CLASSES
    GLOBAL_CLASSES --> INHERITANCE
    INHERITANCE --> FILE_HEADER
    FILE_HEADER --> EMIT_CPP
    EMIT_CPP --> EMIT_FUNCTIONS
    EMIT_FUNCTIONS --> EMIT_CTORS
```

Sources: [src/tools/codegen/main.cpp:82-105](), [src/tools/codegen/main.cpp:175-219](), [src/tools/codegen/main.cpp:300-656]()

### Parser Data Structures

The code generator uses three primary data structures to represent the parsed C++ code:

| Structure | Fields | Purpose |
|-----------|--------|---------|
| `Method` | `mRetType`, `mFuncName`, `mParmType[]`, `mParmName[]`, `mParmValue[]` | Represents C++ class methods with parameter information |
| `Enum` | `mName`, `mValue` | Represents enumeration constants |
| `Class` | `mName`, `mParent`, `mMethod[]`, `mEnum[]` | Represents C++ classes with inheritance |

Sources: [src/tools/codegen/main.cpp:82-105]()

## Generated C API Structure

The generated C API follows a consistent pattern for wrapping C++ functionality:

### Type Mapping

C++ types are mapped to C-compatible equivalents:

- `bool` → `int` (with `!!` cast for safety)
- `time` → `double` 
- `handle` → `unsigned int`
- All C++ class types → `void*` opaque pointers

Sources: [src/tools/codegen/main.cpp:116-123]()

### Function Naming Convention

C++ methods are transformed into C functions using this pattern:

```
C++: Class::method(params)
C:   ClassName_method(void* aClassPtr, params)
```

Methods with default parameters generate two versions:
- `ClassName_method()` - Basic version with required parameters only
- `ClassName_methodEx()` - Extended version with all parameters

Sources: [src/tools/codegen/main.cpp:737-835]()

### Object Lifecycle Management

Each C++ class gets corresponding C functions for memory management:

```c
// Constructor
ClassName* ClassName_create();

// Destructor  
void ClassName_destroy(ClassName* aClassPtr);
```

**Object Lifecycle Pattern**

```mermaid
graph LR
    CREATE["ClassName_create()"] --> INSTANCE["void* instance"]
    INSTANCE --> METHODS["ClassName_method(instance, ...)"]
    INSTANCE --> DESTROY["ClassName_destroy(instance)"]
    
    CREATE -.-> CPP_NEW["new ClassName()"]
    DESTROY -.-> CPP_DELETE["delete (ClassName*)ptr"]
```

Sources: [src/tools/codegen/main.cpp:710-728](), [src/c_api/soloud_c.cpp:66-74]()

## Generated Files

### Header File Structure

The generated `soloud_c.h` contains:

1. **Unified Enumerations** - All C++ enums combined into `SOLOUD_ENUMS`
2. **Opaque Type Definitions** - `typedef void* ClassName` for each class
3. **Function Declarations** - C function prototypes for all methods

```c
// Example generated content
enum SOLOUD_ENUMS {
    SOLOUD_AUTO = 0,
    SOLOUD_SDL1 = 1,
    // ... all enums from all classes
};

typedef void * Soloud;
typedef void * Wav;

Soloud * Soloud_create();
void Soloud_destroy(Soloud * aSoloud);
unsigned int Soloud_play(Soloud * aSoloud, AudioSource * aSound);
```

Sources: [include/soloud_c.h:38-129](), [include/soloud_c.h:131-163](), [include/soloud_c.h:165-277]()

### Implementation File Structure

The generated `soloud_c.cpp` contains C++ wrapper functions that:

1. Cast the `void*` parameter back to the appropriate C++ class
2. Call the original C++ method
3. Return the result (converting types as needed)

```cpp
// Example generated wrapper
unsigned int Soloud_play(void * aClassPtr, AudioSource * aSound)
{
    Soloud * cl = (Soloud *)aClassPtr;
    return cl->play(*aSound);
}
```

Sources: [src/c_api/soloud_c.cpp:148-152]()

## Build Integration

The code generator is executed as part of the build process:

1. **Input Processing** - Parses header files listed in `gIncludeFile[]` array
2. **Code Generation** - Runs with `go` parameter to generate output files
3. **Output Placement** - Generates files in `../include/` and `../src/c_api/` directories

The generator includes safety checks and refuses to run without explicit confirmation to prevent accidental overwrites of generated code.

Sources: [src/tools/codegen/main.cpp:40-80](), [src/tools/codegen/main.cpp:1117-1142]()

---

# Page: Generated Language Bindings

# Generated Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/glue/python/test_python.py
- scripts/checkapidoc.py
- scripts/compile_gamemaker_dll.bat
- scripts/gen_autoit.py
- scripts/gen_blitzmax.py
- scripts/gen_cs.py
- scripts/gen_d.py
- scripts/gen_gamemaker.py
- scripts/gen_python.py
- scripts/gen_rpgmaker.py
- scripts/gen_ruby.py
- scripts/make_gmez.bat
- scripts/makeglue.py

</details>



This document covers SoLoud's automatic language binding generation system, which creates wrapper interfaces for multiple programming languages from the core C++ engine. These generated bindings provide convenient, idiomatic access to SoLoud's audio functionality in languages including Python, C#, D, Ruby, BlitzMax, AutoIt, and GameMaker.

For information about the underlying C API that these bindings wrap, see [C API](#7.1). For general build system information, see [Build System](#8.1).

## Architecture Overview

The language binding generation system uses a centralized approach where a common code analysis module (`soloud_codegen`) extracts API information from the SoLoud C interface, which is then consumed by language-specific generator scripts to produce wrapper code.

### Code Generation Pipeline

```mermaid
flowchart TD
    CPP["C++ Core Engine<br/>soloud.h, filters, sources"] --> CAPI["C API Layer<br/>Generated C Interface"]
    CAPI --> CODEGEN["soloud_codegen Module<br/>API Parser & Data Extractor"]
    
    CODEGEN --> PYTHON["gen_python.py<br/>Python Bindings"]
    CODEGEN --> CS["gen_cs.py<br/>C# Bindings"] 
    CODEGEN --> D["gen_d.py<br/>D Language Bindings"]
    CODEGEN --> RUBY["gen_ruby.py<br/>Ruby Bindings"]
    CODEGEN --> GAMEMAKER["gen_gamemaker.py<br/>GameMaker Extension"]
    CODEGEN --> BLITZMAX["gen_blitzmax.py<br/>BlitzMax Bindings"]
    CODEGEN --> AUTOIT["gen_autoit.py<br/>AutoIt Bindings"]
    CODEGEN --> RPGMAKER["gen_rpgmaker.py<br/>RPGMaker Ruby Wrapper"]
    
    PYTHON --> PYOUT["../glue/soloud.py"]
    CS --> CSOUT["../glue/soloud.cs"]
    D --> DOUT["../glue/soloud.d"]
    RUBY --> RBOUT["../glue/soloud.rb"]
    GAMEMAKER --> GMOUT["soloud.extension.gmx<br/>+ DLL wrapper"]
    BLITZMAX --> BMXOUT["../glue/soloud.bmx"]
    AUTOIT --> AU3OUT["soloud.au3"]
    RPGMAKER --> RPGOUT["../glue/rpgmaker_soloud.rb"]
```

Sources: [scripts/gen_python.py:1-255](), [scripts/gen_cs.py:1-249](), [scripts/gen_d.py:1-211](), [scripts/makeglue.py:1-8]()

## Central Code Analysis System

All language generators depend on the `soloud_codegen` module, which provides three main data structures:

| Data Structure | Purpose | Content |
|---|---|---|
| `soloud_codegen.soloud_type` | Object types | List of SoLoud class names like `Soloud`, `Wav`, `Speech` |
| `soloud_codegen.soloud_func` | Function signatures | Tuples of `(return_type, function_name, parameters)` |
| `soloud_codegen.soloud_enum` | Constants | Dictionary mapping constant names to integer values |

### API Data Extraction Pattern

```mermaid
flowchart LR
    CODEGEN["soloud_codegen Module"] --> TYPES["soloud_type[]<br/>Class Names"]
    CODEGEN --> FUNCS["soloud_func[]<br/>(return, name, params)"]
    CODEGEN --> ENUMS["soloud_enum{}<br/>name: value pairs"]
    
    TYPES --> GEN["Language Generators"]
    FUNCS --> GEN
    ENUMS --> GEN
    
    GEN --> WRAPPER["Generated Wrapper Code"]
```

Sources: [scripts/gen_python.py:33-35](), [scripts/gen_cs.py:26-27](), [scripts/gen_d.py:26-27]()

## Language-Specific Generators

### Python Generator (`gen_python.py`)

The Python generator creates both low-level function bindings and high-level object-oriented wrappers using `ctypes`.

**Type Mapping Strategy:**
```python
C_TO_PY_TYPES = {
    "int": "ctypes.c_int",
    "float": "ctypes.c_float", 
    "const char *": "ctypes.c_char_p",
    "unsigned int": "ctypes.c_uint"
}
```

**Key Features:**
- Dynamic library loading with platform detection
- Automatic function signature generation
- Object-oriented wrapper classes with context manager support
- Conversion from camelCase to Python snake_case naming

Sources: [scripts/gen_python.py:17-31](), [scripts/gen_python.py:40-52](), [scripts/gen_python.py:168-250]()

### C# Generator (`gen_cs.py`)

Generates C# bindings using P/Invoke declarations and IDisposable pattern for resource management.

**Key Features:**
- `[DllImport]` declarations for native function calls
- `SoloudObject` base class for handle management
- Automatic marshaling of string parameters
- Proper disposal pattern implementation

Sources: [scripts/gen_cs.py:9-28](), [scripts/gen_cs.py:129-242]()

### GameMaker Generator (`gen_gamemaker.py`)

Creates GameMaker Studio extensions with both XML metadata and a C DLL wrapper for type conversion.

**Architecture:**
```mermaid
flowchart TD
    GM["GameMaker Studio"] --> EXT["Extension XML<br/>soloud.extension.gmx"]
    EXT --> GMZDLL["GameMaker DLL Wrapper<br/>soloud_gamemaker_dll.c"]
    GMZDLL --> SOLOUDLL["SoLoud C API DLL<br/>soloud_x86.dll"]
    
    GMZDLL --> PTR["Pointer-to-Double<br/>Conversion System"]
    PTR --> STORE["PtrStore Array<br/>Handle Mapping"]
```

**Type Conversion System:**
GameMaker only supports basic types, so the generator creates a custom pointer storage system:

Sources: [scripts/gen_gamemaker.py:181-220](), [scripts/gen_gamemaker.py:298-364]()

### D Language Generator (`gen_d.py`)

Generates D language bindings with struct-based wrappers and extern(C) function declarations.

**Key Features:**
- `extern(C)` function declarations
- Struct-based object wrappers with alias this
- Static factory methods for object creation
- Pure, @safe, nothrow, @nogc annotations

Sources: [scripts/gen_d.py:39-52](), [scripts/gen_d.py:122-204]()

## Type System Mappings

Different languages handle SoLoud types in various ways:

### Handle Type Mapping

```mermaid
flowchart TD
    CHANDLE["C API<br/>void* handles"] --> PYTHON["Python<br/>ctypes.c_void_p"]
    CHANDLE --> CS["C#<br/>IntPtr + SoloudObject"]
    CHANDLE --> D["D<br/>int* + SoloudObject"]
    CHANDLE --> RUBY["Ruby<br/>@objhandle"]
    CHANDLE --> GM["GameMaker<br/>double (via PtrStore)"]
    CHANDLE --> BMX["BlitzMax<br/>Byte Ptr"]
```

### String Type Mapping

| Language | C Type `const char*` | Target Type | Special Handling |
|---|---|---|---|
| Python | `ctypes.c_char_p` | UTF-8 encoding | `string.encode('utf-8')` |
| C# | `[MarshalAs] string` | Automatic marshaling | `PtrToStringAnsi()` for returns |
| D | `const(char)*` | Direct mapping | No conversion needed |
| Ruby | String | Direct mapping | No conversion needed |
| GameMaker | `char*` | Pointer type | Manual string handling |

Sources: [scripts/gen_python.py:243](), [scripts/gen_cs.py:224-225](), [scripts/gen_d.py:13-14]()

## Object-Oriented Wrapper Generation

All generators create high-level OOP interfaces that hide the underlying C function calls:

### Common OOP Pattern

```mermaid
flowchart TD
    CLASS["Generated Class<br/>(Soloud, Wav, etc.)"] --> CTOR["Constructor<br/>calls X_create()"]
    CLASS --> DTOR["Destructor/Dispose<br/>calls X_destroy()"]
    CLASS --> METHODS["Method Wrappers<br/>call X_methodName()"]
    
    CTOR --> HANDLE["Store Object Handle<br/>@objhandle, objhandle, etc."]
    METHODS --> HANDLE
    DTOR --> HANDLE
    
    HANDLE --> CAPI["C API Function Calls<br/>Pass handle as first param"]
```

### Ex Variant Handling

Many generators implement special logic to prefer "Ex" (extended) variants of functions when available:

```python
def has_ex_variant(funcname):
    if funcname[-2::] == "Ex":
        return False
    for func in soloud_codegen.soloud_func:
        if func[1] == (funcname + "Ex"):
            return True
    return False
```

Sources: [scripts/gen_python.py:54-62](), [scripts/gen_cs.py:30-38](), [scripts/gen_d.py:29-37]()

## Build Integration

### Automated Generation

The `makeglue.py` script coordinates generation of all language bindings:

```python
for file in glob.glob("gen_*.py"):
    subprocess.call(["python", file])
```

### API Documentation Validation

The `checkapidoc.py` script ensures all generated APIs are properly documented by scanning documentation files for function references.

Sources: [scripts/makeglue.py:5-6](), [scripts/checkapidoc.py:30-45]()

## Testing and Validation

The generated bindings include test examples, such as the Python test that demonstrates the OOP interface:

```python
with Soloud() as audiolib:
    audiolib.init()
    speech = Speech()
    audiolib.play(speech)
```

This validates that the generated bindings provide both correct functionality and intuitive APIs for each target language.

Sources: [demos/glue/python/test_python.py:4-17]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/genie.lua
- demos/common/soloud_demo_framework.cpp
- demos/common/soloud_demo_framework.h
- demos/console/generated.inc
- demos/console/main.cpp
- demos/megademo/space.cpp
- include/soloud_vizsn.h
- scripts/checksanity.py
- scripts/gen_consoledata.py
- src/audiosource/tedsid/sid.cpp
- src/audiosource/vizsn/soloud_vizsn.cpp
- src/tools/sanity/sanity.cpp

</details>



This document provides information for developers working on or extending SoLoud, including build system configuration, testing frameworks, and code generation tools. For information about using SoLoud in applications, see [Getting Started](#2). For details about the core engine architecture, see [Core Engine](#3).

## Build System Architecture

SoLoud uses a flexible build system based on Genie (a Premake variant) that supports multiple platforms and audio backends. The build configuration is centralized in `build/genie.lua` and provides extensive customization options.

### Build Configuration Overview

```mermaid
graph TD
    genie_lua["build/genie.lua<br/>Main Build Script"]
    platform_detect["Platform Detection<br/>Windows/macOS/Linux"]
    backend_config["Backend Configuration<br/>Audio Driver Selection"]
    project_gen["Project Generation<br/>SoloudStatic/SoloudDynamic"]
    demo_projects["Demo Projects<br/>simplest/welcome/megademo"]
    tools_projects["Tools Projects<br/>sanity/codegen"]
    
    genie_lua --> platform_detect
    genie_lua --> backend_config
    genie_lua --> project_gen
    genie_lua --> demo_projects
    genie_lua --> tools_projects
    
    backend_config --> winmm["WITH_WINMM"]
    backend_config --> wasapi["WITH_WASAPI"]
    backend_config --> alsa["WITH_ALSA"]
    backend_config --> sdl2["WITH_SDL2"]
    backend_config --> openal["WITH_OPENAL"]
    backend_config --> coreaudio["WITH_COREAUDIO"]
    
    project_gen --> static_lib["SoloudStatic<br/>Static Library"]
    project_gen --> dynamic_lib["SoloudDynamic<br/>Shared Library"]
```

Sources: [build/genie.lua:1-1083]()

### Platform and Backend Selection

The build system automatically detects the target platform and selects appropriate default backends, but can be overridden with command-line options:

| Platform | Default Backend | Alternative Options |
|----------|----------------|-------------------|
| Windows | `WITH_WINMM` | `WITH_WASAPI`, `WITH_XAUDIO2`, `WITH_SDL2` |
| macOS | `WITH_COREAUDIO` | `WITH_SDL2`, `WITH_OPENAL` |
| Linux | `WITH_ALSA`, `WITH_OSS` | `WITH_SDL2`, `WITH_JACK`, `WITH_MINIAUDIO` |

The backend selection logic is implemented in [build/genie.lua:20-27]() with extensive configuration options available through [build/genie.lua:52-397]().

## Testing and Validation Framework

SoLoud includes a comprehensive testing framework centered around the `sanity` tool, which validates engine functionality across all major components.

### Sanity Test Architecture

```mermaid
graph TD
    sanity_cpp["src/tools/sanity/sanity.cpp<br/>Main Test Runner"]
    test_macros["Test Macros<br/>CHECK_RES, CHECK_BUF_*"]
    test_categories["Test Categories"]
    
    sanity_cpp --> test_macros
    sanity_cpp --> test_categories
    
    test_categories --> test_misc["testMisc()<br/>Basic engine functions"]
    test_categories --> test_getters["testGetters()<br/>Parameter validation"]
    test_categories --> test_vis["testVis()<br/>Visualization API"]
    test_categories --> test_play["testPlay()<br/>Playback control"]
    test_categories --> test_3d["test3d()<br/>3D audio system"]
    test_categories --> test_filters["testFilters()<br/>Audio filters"]
    
    test_macros --> check_res["CHECK_RES(x)<br/>Error code validation"]
    test_macros --> check_buf["CHECK_BUF_NONZERO<br/>Audio output validation"]
    test_macros --> check_known["CHECKLASTKNOWN<br/>Regression testing"]
```

Sources: [src/tools/sanity/sanity.cpp:25-35](), [src/tools/sanity/sanity.cpp:70-78]()

### Test Validation Mechanisms

The sanity test framework uses several validation approaches:

1. **Error Code Validation**: [src/tools/sanity/sanity.cpp:70]() - `CHECK_RES` macro validates SoLoud function return codes
2. **Audio Buffer Analysis**: [src/tools/sanity/sanity.cpp:72-75]() - Buffer analysis macros verify audio output characteristics  
3. **Regression Testing**: [src/tools/sanity/sanity.cpp:76]() - `CHECKLASTKNOWN` compares output against known good reference data
4. **Cross-Platform Timing**: [src/tools/sanity/sanity.cpp:83-104]() - Platform-specific timing functions for consistent test execution

## Code Generation Tools

SoLoud employs several Python-based code generation tools for maintaining consistency across language bindings and API coverage.

### Code Generation Pipeline

```mermaid
graph LR
    soloud_codegen["soloud_codegen.py<br/>API Definition Parser"]
    checksanity["scripts/checksanity.py<br/>Test Coverage Validator"]
    gen_console["scripts/gen_consoledata.py<br/>Console Interface Generator"]
    generated_inc["demos/console/generated.inc<br/>Generated Console Commands"]
    
    soloud_codegen --> checksanity
    soloud_codegen --> gen_console
    gen_console --> generated_inc
    
    checksanity --> coverage_report["API Coverage Report"]
    generated_inc --> console_app["demos/console/main.cpp<br/>Interactive Console"]
```

Sources: [scripts/checksanity.py:1-50](), [scripts/gen_consoledata.py:1-138](), [demos/console/generated.inc:1-10]()

### API Coverage Validation

The `checksanity.py` script ensures comprehensive test coverage by checking that all public API functions are tested in the sanity suite:

```mermaid
graph TD
    api_funcs["soloud_codegen.soloud_func<br/>All API Functions"]
    test_files["Sanity Test Files<br/>src/tools/sanity/*.cpp"]
    coverage_check["Coverage Analysis"]
    report["Coverage Report"]
    
    api_funcs --> coverage_check
    test_files --> coverage_check
    coverage_check --> report
    
    report --> tested["Tested APIs<br/>Found in test files"]
    report --> untested["Untested APIs<br/>Missing from tests"]
```

The validation process excludes constructor/destructor variants and "Ex" function overloads, focusing on core API coverage as implemented in [scripts/checksanity.py:33-42]().

Sources: [scripts/checksanity.py:27-49]()

## Demo and Development Framework

SoLoud provides a comprehensive demo framework for development and testing purposes, built on SDL2 and ImGui.

### Demo Framework Architecture

```mermaid
graph TD
    demo_framework["demos/common/soloud_demo_framework.cpp<br/>Core Demo Framework"]
    sdl_integration["SDL2 Integration<br/>Window/Input Management"]
    imgui_integration["ImGui Integration<br/>UI Rendering"]
    opengl_rendering["OpenGL Rendering<br/>Graphics Pipeline"]
    
    demo_framework --> sdl_integration
    demo_framework --> imgui_integration
    demo_framework --> opengl_rendering
    
    sdl_integration --> window_mgmt["DemoInit()<br/>SDL Window Creation"]
    sdl_integration --> input_handling["Event Processing<br/>Keyboard/Mouse"]
    
    imgui_integration --> ui_rendering["ImImpl_RenderDrawLists<br/>UI Draw Commands"]
    imgui_integration --> font_management["ImImpl_CreateFontsTexture<br/>Font Atlas"]
    
    opengl_rendering --> shader_mgmt["Shader Programs<br/>Vertex/Fragment"]
    opengl_rendering --> texture_loading["DemoLoadTexture<br/>Image Loading"]
```

Sources: [demos/common/soloud_demo_framework.cpp:587-639](), [demos/common/soloud_demo_framework.cpp:164-247]()

### Interactive Console Tool

The console application provides an interactive command-line interface for testing SoLoud functionality:

```mermaid
graph TD
    console_main["demos/console/main.cpp<br/>Console Application"]
    command_parser["Command Parser<br/>split() function"]
    variable_system["Variable System<br/>gVar map"]
    macro_system["Macro System<br/>gMacros map"]
    generated_commands["generated.inc<br/>Auto-generated Commands"]
    
    console_main --> command_parser
    console_main --> variable_system
    console_main --> macro_system
    console_main --> generated_commands
    
    command_parser --> global_cmds["Global Commands<br/>help/quit/set/run"]
    command_parser --> soloud_cmds["SoLoud Commands<br/>Object.Function syntax"]
    
    variable_system --> var_storage["rettype union<br/>int/float/pointer storage"]
    macro_system --> macro_expansion["Command Expansion<br/>Text substitution"]
```

The console supports dynamic command generation where each SoLoud API function becomes available as a console command, with automatic parameter validation and type conversion implemented in [demos/console/generated.inc:1-4000]().

Sources: [demos/console/main.cpp:381-413](), [demos/console/main.cpp:71-94]()

## Tools Integration

### Build Tool Chain

```mermaid
graph LR
    genie_script["build/genie.lua<br/>Build Configuration"]
    platform_projects["Platform Projects<br/>VS/Xcode/Makefiles"]
    static_lib["lib/soloud_static<br/>Static Library Output"]
    dynamic_lib["lib/soloud<br/>Dynamic Library Output"]
    demo_binaries["bin/<br/>Demo Executables"]
    
    genie_script --> platform_projects
    platform_projects --> static_lib
    platform_projects --> dynamic_lib
    platform_projects --> demo_binaries
    
    static_lib --> integration["Application Integration"]
    dynamic_lib --> integration
    demo_binaries --> testing["Development Testing"]
```

The build system generates appropriate project files for each platform while maintaining consistent output structure and naming conventions across all targets.

Sources: [build/genie.lua:421-448](), [build/genie.lua:606-835]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/genie.lua
- demos/common/soloud_demo_framework.cpp
- demos/common/soloud_demo_framework.h
- demos/console/generated.inc
- demos/console/main.cpp
- demos/env/main.cpp
- scripts/gen_consoledata.py

</details>



This document covers SoLoud's build configuration system, including backend selection, platform support, project structure, and build options. The build system uses Genie (a Lua-based build tool) to generate platform-specific project files and manage compilation options across different audio backends and target platforms.

For information about the generated C API and language bindings, see [Code Generation Tools](#8.3). For details about testing and validation tools, see [Testing and Validation](#8.2).

## Overview

SoLoud's build system is centered around a single Genie configuration file that manages backend selection, platform detection, and project generation. The system supports multiple audio backends, cross-platform compilation, and both static and dynamic library builds.

```mermaid
graph TB
    subgraph "Build Configuration"
        GENIE["genie.lua"]
        OPTIONS["Command Line Options"]
        PLATFORM["Platform Detection"]
    end
    
    subgraph "Backend Selection"
        SDL["SDL/SDL2 Backends"]
        NATIVE["Native Platform Backends"]
        CROSS["Cross-Platform Backends"]
        SPECIAL["Special Purpose Backends"]
    end
    
    subgraph "Generated Projects"
        STATIC["SoloudStatic Library"]
        DYNAMIC["SoloudDynamic Library"]
        DEMOS["Demo Applications"]
        TOOLS["Development Tools"]
    end
    
    subgraph "Output"
        PROJECTS["Platform Project Files"]
        LIBS["Compiled Libraries"]
        EXES["Demo Executables"]
    end
    
    GENIE --> OPTIONS
    GENIE --> PLATFORM
    OPTIONS --> SDL
    OPTIONS --> NATIVE
    OPTIONS --> CROSS
    OPTIONS --> SPECIAL
    
    SDL --> STATIC
    NATIVE --> STATIC
    CROSS --> STATIC
    SPECIAL --> STATIC
    
    STATIC --> DYNAMIC
    STATIC --> DEMOS
    STATIC --> TOOLS
    
    STATIC --> PROJECTS
    DYNAMIC --> PROJECTS
    DEMOS --> PROJECTS
    TOOLS --> PROJECTS
    
    PROJECTS --> LIBS
    PROJECTS --> EXES
```

Sources: [build/genie.lua:1-83]()

## Backend Configuration System

The build system uses a comprehensive backend selection mechanism with boolean flags for each supported audio backend. Default backends are automatically selected based on the target platform.

### Backend Selection Variables

The system defines backend selection variables at the top of the configuration:

```mermaid
graph LR
    subgraph "Platform Detection"
        WINDOWS["os.is('Windows')"]
        MACOS["os.is('macosx')"]
        OTHERS["Other Platforms"]
    end
    
    subgraph "Default Backend Assignment"
        WINDOWS --> WINMM["WITH_WINMM = 1"]
        MACOS --> CORE["WITH_COREAUDIO = 1"]
        OTHERS --> ALSA["WITH_ALSA = 1"]
        OTHERS --> OSS["WITH_OSS = 1"]
    end
    
    subgraph "Backend Variables"
        SDL1["WITH_SDL"]
        SDL2["WITH_SDL2"]
        PA["WITH_PORTAUDIO"]
        OAL["WITH_OPENAL"]
        XA["WITH_XAUDIO2"]
        WASAPI["WITH_WASAPI"]
        VITA["WITH_VITA_HOMEBREW"]
        MINI["WITH_MINIAUDIO"]
        NULL["WITH_NULL"]
    end
    
    WINMM --> NULL
    CORE --> NULL
    ALSA --> NULL
    OSS --> NULL
```

Sources: [build/genie.lua:1-27](), [build/genie.lua:20-27]()

### Command Line Options

The build system provides extensive command line options for backend selection:

| Option | Description |
|--------|-------------|
| `--with-common-backends` | Includes common cross-platform backends |
| `--with-native-only` | Only native platform backends (default) |
| `--with-sdl-only` | Only SDL backend |
| `--with-sdl2-only` | Only SDL2 backend |
| `--with-openal` | Include OpenAL backend |
| `--with-portaudio` | Include PortAudio backend |
| `--with-wasapi` | Include WASAPI backend |
| `--with-xaudio2` | Include XAudio2 backend |
| `--with-jack-only` | Only JACK backend |
| `--with-miniaudio-only` | Only MiniAudio backend |
| `--with-vita-homebrew-only` | Only PS Vita homebrew backend |
| `--soloud-devel` | Development configuration with multiple backends |

Sources: [build/genie.lua:52-156]()

### Backend Processing Logic

```mermaid
flowchart TD
    START["Parse Command Line"] --> CHECK{"Check Options"}
    
    CHECK -->|"--soloud-devel"| DEVEL["Enable Development Backends"]
    CHECK -->|"--with-common-backends"| COMMON["Enable Common Backends"]
    CHECK -->|"--with-*-only"| EXCLUSIVE["Disable All, Enable Selected"]
    CHECK -->|Individual flags| INDIVIDUAL["Enable Specific Backend"]
    
    DEVEL --> PLATFORM_CHECK{"Platform Check"}
    COMMON --> PLATFORM_CHECK
    EXCLUSIVE --> PLATFORM_CHECK
    INDIVIDUAL --> PLATFORM_CHECK
    
    PLATFORM_CHECK -->|Windows| WIN_CONFIG["Configure Windows-specific"]
    PLATFORM_CHECK -->|macOS| MAC_CONFIG["Configure macOS-specific"]
    PLATFORM_CHECK -->|Linux| LINUX_CONFIG["Configure Linux-specific"]
    
    WIN_CONFIG --> GENERATE["Generate Projects"]
    MAC_CONFIG --> GENERATE
    LINUX_CONFIG --> GENERATE
```

Sources: [build/genie.lua:157-398]()

## Project Structure

The build system generates multiple project types with specific purposes and dependencies.

### Core Library Projects

```mermaid
graph TB
    subgraph "Source Structure"
        CORE_SRC["src/core/**"]
        FILTER_SRC["src/filter/**"]
        AUDIO_SRC["src/audiosource/**"]
        BACKEND_SRC["src/backend/**"]
        C_API["src/c_api/**"]
    end
    
    subgraph "Library Projects"
        STATIC["SoloudStatic"]
        DYNAMIC["SoloudDynamic"]
    end
    
    subgraph "Dependencies"
        STATIC --> CORE_SRC
        STATIC --> FILTER_SRC
        STATIC --> AUDIO_SRC
        STATIC --> BACKEND_SRC
        
        DYNAMIC --> C_API
        DYNAMIC --> STATIC
    end
    
    subgraph "Output"
        STATIC --> STATIC_LIB["soloud_static.lib/a"]
        DYNAMIC --> DYNAMIC_LIB["soloud.dll/so/dylib"]
    end
```

Sources: [build/genie.lua:606-803](), [build/genie.lua:941-965]()

### Demo Applications

The build system includes various demo applications that depend on SDL2 and demonstrate different SoLoud features:

```mermaid
graph LR
    subgraph "Demo Infrastructure"
        DEMO_COMMON["SoloudDemoCommon"]
        FRAMEWORK["soloud_demo_framework"]
        IMGUI["ImGui Integration"]
        GLEW["GLEW Graphics"]
    end
    
    subgraph "Demo Applications"
        SIMPLEST["simplest"]
        WELCOME["welcome"]
        NULL_DEMO["null"]
        ENUMERATE["enumerate"]
        MEGADEMO["megademo"]
        PIANO["piano"]
        ENV["env"]
        C_TEST["c_test"]
        CONSOLE["console"]
    end
    
    DEMO_COMMON --> IMGUI
    DEMO_COMMON --> GLEW
    
    MEGADEMO --> DEMO_COMMON
    ENV --> DEMO_COMMON
    PIANO --> FRAMEWORK
    
    SIMPLEST --> STATIC
    WELCOME --> STATIC
    NULL_DEMO --> STATIC
    ENUMERATE --> STATIC
    C_TEST --> STATIC
    CONSOLE --> STATIC
```

Sources: [build/genie.lua:583-603](), [build/genie.lua:982-1021](), [build/genie.lua:464-578]()

## Build Configurations and Compiler Settings

The build system provides Debug and Release configurations with platform-specific optimizations and compiler flags.

### Configuration Matrix

```mermaid
graph TB
    subgraph "Configurations"
        DEBUG["Debug Configuration"]
        RELEASE["Release Configuration"]
    end
    
    subgraph "Architectures"
        X86["x86 (32-bit)"]
        X64["x64 (64-bit)"]
    end
    
    subgraph "Platforms"
        WINDOWS["Windows"]
        MACOS["macOS"]
        LINUX["Linux"]
        VITA["PS Vita"]
    end
    
    DEBUG --> X86
    DEBUG --> X64
    RELEASE --> X86
    RELEASE --> X64
    
    X86 --> WINDOWS
    X86 --> MACOS
    X86 --> LINUX
    X64 --> WINDOWS
    X64 --> MACOS
    X64 --> LINUX
    
    VITA --> DEBUG
    VITA --> RELEASE
```

### Compiler Flag Configuration

| Configuration | Target Suffix | Compiler Flags | Preprocessor Defines |
|---------------|---------------|----------------|---------------------|
| Debug x86 | `_x86_d` | `Symbols` | `DEBUG` |
| Release x86 | `_x86` | `Optimize`, `OptimizeSpeed`, `EnableSSE2` | `NDEBUG` |
| Debug x64 | `_x64_d` | `Symbols` | `DEBUG` |
| Release x64 | `_x64` | `Optimize`, `OptimizeSpeed` | `NDEBUG` |

Sources: [build/genie.lua:423-446]()

### Platform-Specific Settings

```mermaid
flowchart TD
    PLATFORM_CHECK{"Platform Detection"}
    
    PLATFORM_CHECK -->|Windows| WIN_FLAGS["StaticRuntime, _CRT_SECURE_NO_WARNINGS"]
    PLATFORM_CHECK -->|Unix/Linux| UNIX_FLAGS["pthread, dl linking"]
    PLATFORM_CHECK -->|macOS| MAC_FLAGS["AudioToolbox.framework"]
    PLATFORM_CHECK -->|PS Vita| VITA_FLAGS["arm-vita-eabi toolchain"]
    
    WIN_FLAGS --> COMPILER_SPECIFIC{"Compiler Check"}
    UNIX_FLAGS --> COMPILER_SPECIFIC
    MAC_FLAGS --> COMPILER_SPECIFIC
    VITA_FLAGS --> COMPILER_SPECIFIC
    
    COMPILER_SPECIFIC -->|gmake + gcc| GCC_FLAGS["-msse4.1, -fPIC"]
    COMPILER_SPECIFIC -->|Visual Studio| VS_FLAGS["Windows-specific linking"]
    COMPILER_SPECIFIC -->|Clang| CLANG_FLAGS["macOS-specific linking"]
```

Sources: [build/genie.lua:428-429](), [build/genie.lua:452-458](), [build/genie.lua:322-325]()

## Backend Integration

The build system conditionally includes backend-specific source files and sets preprocessor definitions based on the selected backends.

### Backend Source Integration

```mermaid
graph LR
    subgraph "Backend Selection"
        BACKEND_FLAGS["WITH_* Variables"]
    end
    
    subgraph "Conditional Compilation"
        SDL_FILES["src/backend/sdl/**"]
        OPENAL_FILES["src/backend/openal/**"]
        WASAPI_FILES["src/backend/wasapi/**"]
        ALSA_FILES["src/backend/alsa/**"]
        COREAUDIO_FILES["src/backend/coreaudio/**"]
        MINIAUDIO_FILES["src/backend/miniaudio/**"]
        NULL_FILES["src/backend/null/**"]
    end
    
    subgraph "Preprocessor Defines"
        WITH_SDL2["WITH_SDL2"]
        WITH_OPENAL["WITH_OPENAL"]
        WITH_WASAPI["WITH_WASAPI"]
        WITH_ALSA["WITH_ALSA"]
        WITH_COREAUDIO["WITH_COREAUDIO"]
        WITH_MINIAUDIO["WITH_MINIAUDIO"]
        WITH_NULL["WITH_NULL"]
    end
    
    BACKEND_FLAGS --> SDL_FILES
    BACKEND_FLAGS --> OPENAL_FILES
    BACKEND_FLAGS --> WASAPI_FILES
    BACKEND_FLAGS --> ALSA_FILES
    BACKEND_FLAGS --> COREAUDIO_FILES
    BACKEND_FLAGS --> MINIAUDIO_FILES
    BACKEND_FLAGS --> NULL_FILES
    
    SDL_FILES --> WITH_SDL2
    OPENAL_FILES --> WITH_OPENAL
    WASAPI_FILES --> WITH_WASAPI
    ALSA_FILES --> WITH_ALSA
    COREAUDIO_FILES --> WITH_COREAUDIO
    MINIAUDIO_FILES --> WITH_MINIAUDIO
    NULL_FILES --> WITH_NULL
```

Sources: [build/genie.lua:623-801]()

## Development Tools Integration

The build system includes optional development tools when the `--with-tools` flag is specified.

### Tool Projects

| Tool | Purpose | Dependencies |
|------|---------|--------------|
| `sanity` | Test suite and validation | SoloudStatic |
| `codegen` | C API generation | Standalone |
| `resamplerlab` | Resampling research tool | Standalone |
| `lutgen` | Lookup table generation | Standalone |

```mermaid
graph TD
    TOOLS_FLAG["--with-tools"] --> TOOLS_CHECK{"WITH_TOOLS == 1"}
    
    TOOLS_CHECK --> SANITY["sanity project"]
    TOOLS_CHECK --> CODEGEN["codegen project"]
    TOOLS_CHECK --> RESAMPLER["resamplerlab project"]
    TOOLS_CHECK --> LUTGEN["lutgen project"]
    
    SANITY --> STATIC_LIB["Links SoloudStatic"]
    SANITY --> PLATFORM_LIBS["Platform-specific libs"]
    
    CODEGEN --> STANDALONE1["Standalone executable"]
    RESAMPLER --> STANDALONE2["Standalone executable"]
    LUTGEN --> STANDALONE3["Standalone executable"]
```

Sources: [build/genie.lua:806-875]()

This build system provides a flexible, cross-platform solution for compiling SoLoud with various backend configurations while maintaining consistent project structure and build options across different development environments.

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/megademo/space.cpp
- include/soloud_vizsn.h
- scripts/checksanity.py
- src/audiosource/tedsid/sid.cpp
- src/audiosource/vizsn/soloud_vizsn.cpp
- src/tools/sanity/sanity.cpp

</details>



This document covers SoLoud's comprehensive testing and validation framework, including the sanity test suite, API coverage validation, and regression testing mechanisms. The testing system ensures audio engine stability, correctness, and backward compatibility across all supported platforms and audio backends.

For information about building the test suite, see [Building SoLoud](#2.1). For details about the development build system, see [Build System](#8.1).

## Test Framework Architecture

SoLoud's testing framework is built around a comprehensive sanity test suite that validates core functionality, audio processing, and API correctness. The framework uses deterministic testing with known-good reference data to detect regressions.

```mermaid
graph TB
    subgraph "Test Entry Points"
        MAIN["main() function"]
        VERBOSE["verbose flag"]
        LASTKNOWN["lastknown file handling"]
    end
    
    subgraph "Test Categories"
        MISC["testMisc()"]
        GETTERS["testGetters()"]
        VIS["testVis()"]
        PLAY["testPlay()"]
        3D["test3d()"]
        FILTERS["testFilters()"]
        CORE["testCore()"]
    end
    
    subgraph "Validation Macros"
        CHECK_RES["CHECK_RES(x)"]
        CHECK["CHECK(x)"]
        CHECK_BUF_NONZERO["CHECK_BUF_NONZERO(x,n)"]
        CHECK_BUF_ZERO["CHECK_BUF_ZERO(x,n)"]
        CHECK_BUF_DIFF["CHECK_BUF_DIFF(x,y,n)"]
        CHECK_BUF_SAME["CHECK_BUF_SAME(x,y,n)"]
        CHECK_BUF_SAME_LASTKNOWN["CHECK_BUF_SAME_LASTKNOWN(x,n)"]
        CHECKLASTKNOWN["CHECKLASTKNOWN(x,n)"]
    end
    
    subgraph "Test Infrastructure"
        ERROR_COUNT["errorcount global"]
        TEST_COUNT["tests global"]
        SCRATCH_BUF["scratch buffers"]
        REF_BUF["reference buffers"]
    end
    
    MAIN --> MISC
    MAIN --> GETTERS
    MAIN --> VIS
    MAIN --> PLAY
    MAIN --> 3D
    MAIN --> FILTERS
    MAIN --> CORE
    
    MISC --> CHECK_RES
    GETTERS --> CHECK
    VIS --> CHECK_BUF_NONZERO
    PLAY --> CHECKLASTKNOWN
    3D --> CHECK_BUF_DIFF
    FILTERS --> CHECK_BUF_SAME
    CORE --> CHECK_BUF_SAME_LASTKNOWN
    
    CHECK_RES --> ERROR_COUNT
    CHECK --> TEST_COUNT
    CHECK_BUF_NONZERO --> SCRATCH_BUF
    CHECKLASTKNOWN --> REF_BUF
```

Sources: [src/tools/sanity/sanity.cpp:62-79]()

## Core Testing Components

### Validation Macros

The testing framework provides a comprehensive set of validation macros for different types of checks:

| Macro | Purpose | Usage |
|-------|---------|-------|
| `CHECK_RES(x)` | Validates SoLoud result codes | Error handling validation |
| `CHECK(x)` | General boolean assertions | Functional correctness |
| `CHECK_BUF_NONZERO(x,n)` | Ensures audio buffer has signal | Audio output validation |
| `CHECK_BUF_ZERO(x,n)` | Ensures audio buffer is silent | Silence validation |
| `CHECK_BUF_DIFF(x,y,n)` | Compares two buffers for differences | Parameter effect validation |
| `CHECK_BUF_SAME(x,y,n)` | Compares two buffers for equality | Deterministic output validation |
| `CHECK_BUF_SAME_LASTKNOWN(x,n)` | Regression testing against known-good data | Version compatibility |

The framework tracks test execution statistics through global counters `errorcount` and `tests`, providing comprehensive test coverage metrics.

Sources: [src/tools/sanity/sanity.cpp:70-78]()

### Test Audio Generation

The framework includes utilities for generating deterministic test audio:

```mermaid
graph LR
    subgraph "Test Audio Generation"
        GEN_WAVE["generateTestWave()"]
        WAV_HEADER["writeHeader()"]
        TEST_DATA["16000 sample synthetic audio"]
    end
    
    subgraph "WAV File Structure"
        RIFF["RIFF header"]
        FMT["fmt chunk"]
        DATA["data chunk"]
        SAMPLES["sin(i*i * 0.000001) * 0x7f"]
    end
    
    GEN_WAVE --> WAV_HEADER
    GEN_WAVE --> TEST_DATA
    TEST_DATA --> RIFF
    TEST_DATA --> FMT
    TEST_DATA --> DATA
    DATA --> SAMPLES
```

The `generateTestWave()` function creates a deterministic 8kHz mono test signal using a mathematical formula that produces predictable audio content for consistent testing.

Sources: [src/tools/sanity/sanity.cpp:138-163]()

## Test Categories

### Basic Engine Tests (`testMisc`)

Tests fundamental engine functionality and backend initialization:

- `Soloud.init()` with null driver
- Version information retrieval
- Backend capability queries  
- Audio mixing with `mix()` and `mixSigned16()`
- Random number generator determinism
- Basic audio playback validation

```mermaid
graph TD
    subgraph "testMisc Coverage"
        INIT["Soloud.init(NULLDRIVER)"]
        VERSION["getVersion()"]
        BACKEND["Backend queries"]
        MIX["mix() / mixSigned16()"]
        RNG["Prg.rand() / srand()"]
        BASIC_PLAY["Basic playback"]
    end
    
    subgraph "Engine Components Tested"
        SOLOUD_CORE["SoLoud::Soloud"]
        WAV_SOURCE["SoLoud::Wav"]
        PRG_CLASS["SoLoud::Misc::Prg"]
    end
    
    INIT --> SOLOUD_CORE
    VERSION --> SOLOUD_CORE  
    BACKEND --> SOLOUD_CORE
    MIX --> SOLOUD_CORE
    RNG --> PRG_CLASS
    BASIC_PLAY --> WAV_SOURCE
```

Sources: [src/tools/sanity/sanity.cpp:191-246]()

### Parameter Getter Tests (`testGetters`)

Validates all voice parameter getters and setters work correctly:

- Filter parameters (`getFilterParameter`, `setFilterParameter`)
- Voice properties (volume, pan, sample rate, pause state)
- Stream information (`getStreamTime`, `getActiveVoiceCount`)
- Voice handle validation (`isValidVoiceHandle`)
- Protection and looping states

Sources: [src/tools/sanity/sanity.cpp:268-342]()

### Visualization Tests (`testVis`)

Tests audio analysis and visualization capabilities:

- Waveform data extraction (`getWave()`)
- FFT calculation (`calcFFT()`)
- Volume level analysis (`getApproximateVolume()`)
- Bus-level visualization (`Bus.setVisualizationEnable()`)

The tests validate that both the main engine and audio buses provide non-zero visualization data when playing audio.

Sources: [src/tools/sanity/sanity.cpp:354-427]()

### Playback Control Tests (`testPlay`)

Comprehensive testing of audio playback mechanisms:

- Standard playback (`play()`)
- Clocked playback (`playClocked()`) 
- Background playback (`playBackground()`)
- Bus-based playback routing
- Voice protection and stopping
- Delay and seeking operations

```mermaid
graph TB
    subgraph "Playback Methods Tested"
        PLAY["play()"]
        PLAY_CLOCKED["playClocked()"]
        PLAY_BG["playBackground()"]
        BUS_PLAY["Bus.play()"]
    end
    
    subgraph "Control Operations"
        STOP["stop()"]
        STOP_ALL["stopAll()"]
        STOP_SOURCE["stopAudioSource()"]
        SEEK["seek()"]
        DELAY["setDelaySamples()"]
    end
    
    subgraph "Voice Management"
        PROTECT["setProtectVoice()"]
        HANDLES["Voice handles"]
        GROUPS["Voice groups"]
    end
    
    PLAY --> STOP
    PLAY_CLOCKED --> DELAY
    PLAY_BG --> PROTECT
    BUS_PLAY --> HANDLES
    STOP_ALL --> GROUPS
```

Sources: [src/tools/sanity/sanity.cpp:443-569]()

### 3D Audio Tests (`test3d`)

Extensive testing of 3D audio positioning and effects:

- 3D playback (`play3d()`, `play3dClocked()`)
- Listener positioning and orientation
- Source positioning and movement
- Distance attenuation models
- Doppler effects and sound speed
- Custom attenuators and colliders

The tests validate that 3D parameter changes produce different audio output, ensuring proper spatial audio processing.

Sources: [src/tools/sanity/sanity.cpp:615-917]()

### Filter Tests (`testFilters`)

Validates all audio filters and their parameter controls:

- Individual filter types (biquad, lofi, echo, bassboost, flanger, etc.)
- Parameter setting and real-time modification
- Filter automation (fading, oscillation)
- Global vs. voice-specific filtering

Sources: [src/tools/sanity/sanity.cpp:932-1104]()

### Core Feature Tests (`testCore`)

Tests fundamental audio engine capabilities:

- Volume and pan controls
- Playback speed manipulation
- Looping and scheduling
- Voice grouping operations
- Global engine parameters

Sources: [src/tools/sanity/sanity.cpp:1137-1398]()

## API Coverage Validation

SoLoud includes automated API coverage validation through the `checksanity.py` script:

```mermaid
flowchart TD
    subgraph "API Coverage Validation"
        CODEGEN["soloud_codegen.soloud_func"]
        EXTRACT["Extract API function names"]
        SEARCH["Search in sanity test files"]
        REPORT["Generate coverage report"]
    end
    
    subgraph "Coverage Rules"
        SKIP_EX["Skip 'Ex' variants"]
        SKIP_DTOR["Skip destructors"]
        TRANSFORM["Transform names (underscore to dot)"]
    end
    
    subgraph "File Scanning"
        CPP_FILES["*.cpp in sanity/"]
        H_FILES["*.h in sanity/"]
        GLOB_SEARCH["glob.glob() search"]
    end
    
    CODEGEN --> EXTRACT
    EXTRACT --> SKIP_EX
    SKIP_EX --> SKIP_DTOR
    SKIP_DTOR --> TRANSFORM
    TRANSFORM --> SEARCH
    SEARCH --> CPP_FILES
    SEARCH --> H_FILES
    CPP_FILES --> GLOB_SEARCH
    H_FILES --> GLOB_SEARCH
    GLOB_SEARCH --> REPORT
```

The script ensures comprehensive API test coverage by:
1. Extracting all public API functions from the code generator
2. Transforming function names from C style to C++ style
3. Searching for each function in sanity test source files
4. Reporting any untested APIs

Sources: [scripts/checksanity.py:1-50]()

## Regression Testing

### Last Known Good Data

The framework supports regression testing through a "last known good" data system:

- Test output can be written to reference files
- Subsequent runs compare against stored reference data
- Bit-exact audio output validation prevents regressions
- WAV file headers are generated for audio debugging

The `CHECKLASTKNOWN` macro handles both writing reference data and validating against it, controlled by the `lastknownwrite` flag.

Sources: [src/tools/sanity/sanity.cpp:66-68](), [src/tools/sanity/sanity.cpp:78](), [src/tools/sanity/sanity.cpp:108-136]()

### Deterministic Testing

Tests are designed for deterministic execution:

- Null audio driver eliminates platform audio variations
- Fixed random seeds ensure consistent pseudo-random data
- Mathematical audio generation produces identical output
- Buffer-based validation avoids timing dependencies

This approach enables reliable regression detection across different platforms and builds.

Sources: [src/tools/sanity/sanity.cpp:197](), [src/tools/sanity/sanity.cpp:229-233]()

## Running Tests

The sanity test suite is built as a standalone executable that:

1. Initializes the audio engine with null driver
2. Executes all test categories sequentially
3. Reports pass/fail status for each test
4. Provides summary statistics

Test execution is controlled through:
- Verbose output flag for detailed logging
- Last known data file handling for regression testing
- Platform-specific timing functions for performance measurement

The framework provides comprehensive validation of SoLoud's audio processing pipeline, ensuring correctness and preventing regressions across all supported features.

Sources: [src/tools/sanity/sanity.cpp:62-105]()

---

# Page: Code Generation Tools

# Code Generation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demos/glue/python/test_python.py
- include/soloud_c.h
- include/soloud_sfxr.h
- scripts/checkapidoc.py
- scripts/compile_gamemaker_dll.bat
- scripts/gen_autoit.py
- scripts/gen_blitzmax.py
- scripts/gen_cs.py
- scripts/gen_d.py
- scripts/gen_gamemaker.py
- scripts/gen_python.py
- scripts/gen_rpgmaker.py
- scripts/gen_ruby.py
- scripts/make_gmez.bat
- scripts/makeglue.py
- src/audiosource/sfxr/soloud_sfxr.cpp
- src/c_api/soloud.def
- src/c_api/soloud_c.cpp
- src/tools/codegen/main.cpp

</details>



This document describes the automated code generation tools used to create SoLoud's C API and language bindings. These tools parse the C++ headers to extract API information and generate wrapper code for multiple programming languages.

For information about the C API itself, see [C API](#7.1). For language-specific binding usage, see [Generated Language Bindings](#7.2).

## Overview

SoLoud uses a multi-stage code generation system to automatically create API wrappers from the C++ source code. The primary generator parses C++ header files and produces both a C API and metadata that drives secondary generators for various programming languages.

```mermaid
graph TB
    subgraph "C++ Headers"
        H1["soloud.h"]
        H2["soloud_wav.h"]
        H3["soloud_speech.h"]
        H4["...other headers"]
    end
    
    subgraph "Primary Generator"
        CG["main.cpp<br/>(C++ Parser)"]
    end
    
    subgraph "Generated C API"
        CH["soloud_c.h"]
        CC["soloud_c.cpp"]
        CD["soloud.def"]
    end
    
    subgraph "Metadata"
        PY["soloud_codegen.py"]
    end
    
    subgraph "Language Generators"
        GP["gen_python.py"]
        GC["gen_cs.py"]
        GD["gen_d.py"]
        GG["gen_gamemaker.py"]
        GB["gen_blitzmax.py"]
        GR["gen_ruby.py"]
        GA["gen_autoit.py"]
    end
    
    subgraph "Language Bindings"
        LP["soloud.py"]
        LC["soloud.cs"]
        LD["soloud.d"]
        LG["soloud.extension.gmx"]
        LB["soloud.bmx"]
        LR["soloud.rb"]
        LA["soloud.au3"]
    end
    
    H1 --> CG
    H2 --> CG
    H3 --> CG
    H4 --> CG
    
    CG --> CH
    CG --> CC
    CG --> CD
    CG --> PY
    
    PY --> GP
    PY --> GC
    PY --> GD
    PY --> GG
    PY --> GB
    PY --> GR
    PY --> GA
    
    GP --> LP
    GC --> LC
    GD --> LD
    GG --> LG
    GB --> LB
    GR --> LR
    GA --> LA
```

Sources: [src/tools/codegen/main.cpp:1-1146](), [scripts/gen_python.py:1-255](), [scripts/gen_cs.py:1-249]()

## Primary Code Generator

The main code generator is implemented in C++ and performs lexical analysis on SoLoud's header files to extract API definitions.

### Parser Architecture

The generator uses a hand-written recursive descent parser that tokenizes C++ source and builds an internal representation:

```mermaid
graph LR
    subgraph "Data Structures"
        M["Method<br/>mRetType<br/>mFuncName<br/>mParmType[]<br/>mParmName[]<br/>mParmValue[]"]
        E["Enum<br/>mName<br/>mValue"]
        C["Class<br/>mName<br/>mParent<br/>mMethod[]<br/>mEnum[]"]
    end
    
    subgraph "Parser Functions"
        T["token()"]
        PP["parse_params()"]
        P["parse()"]
    end
    
    subgraph "Generation"
        EC["emit_ctor()"]
        ED["emit_dtor()"]
        EF["emit_func()"]
        G["generate()"]
    end
    
    T --> PP
    PP --> P
    P --> C
    P --> M
    P --> E
    
    C --> EC
    C --> ED
    M --> EF
    EC --> G
    ED --> G
    EF --> G
```

Sources: [src/tools/codegen/main.cpp:82-106](), [src/tools/codegen/main.cpp:175-219](), [src/tools/codegen/main.cpp:232-298]()

### Header File Processing

The generator processes a predefined list of header files, extracting public API elements:

| Header File | Purpose |
|-------------|---------|
| `soloud.h` | Core engine classes |
| `soloud_wav.h` | WAV audio source |
| `soloud_speech.h` | Text-to-speech synthesis |
| `soloud_sfxr.h` | Sound effect generation |
| `soloud_*filter.h` | Audio filters |

The parser skips internal implementation details by filtering out:
- Private class members
- Instance classes (e.g., `WavInstance`)
- Internal helper classes (`AudioCollider`, `AudioAttenuator`)

Sources: [src/tools/codegen/main.cpp:40-78](), [src/tools/codegen/main.cpp:125-136]()

### C API Generation

The generator produces three C API files:

**soloud_c.h** - Header with function declarations and type definitions:
```c
typedef void * Soloud;
void Soloud_destroy(Soloud * aSoloud);
Soloud * Soloud_create();
int Soloud_init(Soloud * aSoloud);
```

**soloud_c.cpp** - Implementation that wraps C++ objects:
```cpp
void * Soloud_create() {
    return (void *)new Soloud;
}
void Soloud_destroy(void * aClassPtr) {
    delete (Soloud *)aClassPtr;
}
```

**soloud.def** - Windows DLL export definitions for dynamic linking.

Sources: [src/tools/codegen/main.cpp:838-1063](), [src/c_api/soloud_c.cpp:1-100](), [include/soloud_c.h:1-50]()

### Metadata Generation

The generator creates `soloud_codegen.py` containing structured data for language generators:

```python
soloud_enum = {
    'SOLOUD_AUTO': 0,
    'SOLOUD_SDL1': 1,
    # ...
}

soloud_type = [
    'Soloud',
    'Wav', 
    'Speech',
    # ...
]

soloud_func = [
    ['void', 'Soloud_destroy', [['Soloud *', 'aSoloud']]],
    ['Soloud *', 'Soloud_create', [[]]],
    # ...
]
```

Sources: [src/tools/codegen/main.cpp:870-1055](), [scripts/gen_python.py:32-35]()

## Language Binding Generators

Secondary generators consume the metadata to produce language-specific bindings. Each generator follows a similar pattern but adapts to language-specific conventions.

### Python Generator

The Python generator creates object-oriented wrappers using `ctypes` for native library calls:

```mermaid
graph TD
    subgraph "Python Generation Process"
        MD["soloud_codegen.py<br/>metadata"]
        TM["C_TO_PY_TYPES<br/>type mapping"]
        CC["Camelcase Conversion<br/>pythonize_camelcase()"]
        DP["Default Parameter<br/>Processing"]
        OW["OOP Wrapper<br/>Generation"]
    end
    
    subgraph "Generated Python Classes"
        SC["class Soloud:<br/>__init__()<br/>__enter__()<br/>__exit__()"]
        WC["class Wav:<br/>load()<br/>set_volume()"]
        FC["class FlangerFilter:<br/>set_params()"]
    end
    
    MD --> TM
    TM --> CC
    CC --> DP
    DP --> OW
    OW --> SC
    OW --> WC
    OW --> FC
```

Key features:
- Context manager support (`with` statements)
- Automatic memory management
- Python naming conventions (snake_case)
- Default parameter handling

Sources: [scripts/gen_python.py:17-50](), [scripts/gen_python.py:152-249]()

### C# Generator

The C# generator produces classes with P/Invoke declarations and proper resource disposal:

```csharp
public class Soloud : SoloudObject, IDisposable {
    [DllImport("soloud_x86.dll", CallingConvention = CallingConvention.Cdecl)]
    internal static extern IntPtr Soloud_create();
    
    public void Dispose() {
        if (objhandle != IntPtr.Zero) {
            Soloud_destroy(objhandle);
            objhandle = IntPtr.Zero;
            GC.SuppressFinalize(this);
        }
    }
}
```

Sources: [scripts/gen_cs.py:129-242]()

### GameMaker Generator

The GameMaker generator creates both an extension definition and a proxy DLL for pointer management:

```mermaid
graph LR
    subgraph "GameMaker Output"
        EXT["soloud.extension.gmx<br/>Extension Definition"]
        DLL["soloud_gamemaker_dll.c<br/>Proxy DLL Source"]
        DEF["soloud_gamemaker_dll.def<br/>Export Definitions"]
    end
    
    subgraph "Pointer Management"
        PS["PtrStore[]<br/>Double→Pointer mapping"]
        DTP["doubleToPointer()"]
        PTD["pointerToDouble()"]
    end
    
    EXT --> PS
    DLL --> DTP
    DLL --> PTD
    PS --> DTP
    PS --> PTD
```

GameMaker requires special handling because it only supports primitive types, necessitating a pointer-to-double mapping system.

Sources: [scripts/gen_gamemaker.py:51-376](), [scripts/gen_gamemaker.py:188-245]()

## Build Integration

The code generation system integrates with the build process through batch scripts and Python utilities:

| Tool | Purpose |
|------|---------|
| `makeglue.py` | Runs all language generators |
| `checkapidoc.py` | Validates API documentation coverage |
| `compile_gamemaker_dll.bat` | Compiles GameMaker proxy DLL |

The typical workflow involves:
1. Running the C++ generator: `codegen.exe go`
2. Executing language generators: `python makeglue.py`
3. Building platform-specific libraries

Sources: [scripts/makeglue.py:1-8](), [scripts/checkapidoc.py:1-46](), [scripts/compile_gamemaker_dll.bat:1-4]()

## Type System Mapping

Each language generator maintains type mapping tables to convert C API types to language-appropriate equivalents:

| C Type | Python | C# | D | GameMaker |
|--------|--------|----|----|-----------|
| `int` | `ctypes.c_int` | `int` | `int` | `2` (double) |
| `float` | `ctypes.c_float` | `float` | `float` | `2` (double) |
| `const char *` | `ctypes.c_char_p` | `string` | `const(char)*` | `2` (double) |
| `void *` | `ctypes.c_void_p` | `SoloudObject` | `SoloudObject` | `2` (double) |

The mapping ensures consistent behavior across all language bindings while respecting each language's conventions.

Sources: [scripts/gen_python.py:17-31](), [scripts/gen_cs.py:9-24](), [scripts/gen_d.py:9-24](), [scripts/gen_gamemaker.py:57-72]()