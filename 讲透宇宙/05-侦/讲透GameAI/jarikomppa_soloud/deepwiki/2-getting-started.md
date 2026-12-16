<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 2 Getting Started · fetched 2026-11-12 -->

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

