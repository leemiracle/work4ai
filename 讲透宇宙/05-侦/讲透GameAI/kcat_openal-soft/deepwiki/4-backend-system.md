<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 4 Backend System · fetched 2026-11-12 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- ChangeLog
- alc/backends/base.cpp
- alc/backends/base.h
- appveyor.yml
- config.h.in

</details>



The Backend System in OpenAL Soft provides the interface between the audio API and platform-specific audio implementations. It manages device enumeration, playback, and capture across different operating systems and audio subsystems. This page explains the architecture of the backend system, how different backends are implemented, and how they interact with the core parts of OpenAL Soft.

For information about the audio processing pipeline that uses these backends, see [Audio Processing Pipeline](#2.3).

## Architecture Overview

The backend system uses an abstraction layer that allows OpenAL Soft to work with different audio APIs across various platforms. The architecture follows a factory pattern that creates appropriate backend instances based on the platform and available audio subsystems.

**Diagram: Backend System Class Structure**
```mermaid
classDiagram
    class BackendBase {
        <<abstract>>
        +DeviceBase* mDevice
        +string mDeviceName
        +open(string_view name)
        +reset()
        +start()
        +stop()
        +captureSamples(span outbuffer)
        +availableSamples()
        +getClockLatency()
        +setDefaultChannelOrder()
        +setDefaultWFXChannelOrder()
    }
    
    class BackendFactory {
        <<abstract>>
        +init()
        +querySupport(BackendType)
        +queryEventSupport(EventType, BackendType)
        +enumerate(BackendType)
        +createBackend(DeviceBase*, BackendType)
    }
    
    class PlatformBackends {
        WASAPI
        CoreAudio
        PulseAudio
        ALSA
        JACK
        OSS
        DirectSound
        WinMM
        OpenSL
        Wave
        SndIO
        PortAudio
        Solaris
        SDL2/3
        Oboe
        PipeWire
    }
    
    BackendFactory ..> BackendBase : creates
    PlatformBackends --|> BackendBase : implements
    
    class DeviceBase {
        +BackendBase* Backend
    }
    
    BackendBase --> DeviceBase : references
    DeviceBase --> BackendBase : owns
```

Sources: [alc/backends/base.h:25-95](), [alc/backends/base.cpp:23-53]()

## Backend Base Interface

The `BackendBase` class defines the interface that all backend implementations must follow. This abstract base class contains methods for device management, playback control, and audio data handling.

**Diagram: BackendBase Interface**
```mermaid
classDiagram
    class BackendBase {
        <<abstract>>
        +DeviceBase* mDevice
        +string mDeviceName
        +open(string_view name)*
        +reset()
        +start()*
        +stop()*
        +captureSamples(span outbuffer)
        +availableSamples()
        +getClockLatency()
    }
    
    class ClockLatency {
        +nanoseconds ClockTime
        +nanoseconds Latency
    }
    
    BackendBase ..> ClockLatency : returns
    
    note for BackendBase "* = pure virtual method"
```

Sources: [alc/backends/base.h:25-54]()

The `BackendBase` interface includes the following key methods:

- **open()**: Opens a device with the specified name [alc/backends/base.h:26-26]().
- **reset()**: Resets and reconfigures the device with new parameters [alc/backends/base.h:28-28]().
- **start()**: Starts playback or capture [alc/backends/base.h:29-29]().
- **stop()**: Stops playback or capture [alc/backends/base.h:30-30]().
- **captureSamples()**: Retrieves captured audio samples [alc/backends/base.h:32-32]().
- **availableSamples()**: Returns the number of available samples for capture [alc/backends/base.h:33-33]().
- **getClockLatency()**: Returns timing information for the device, approximating latency based on buffer and update sizes [alc/backends/base.cpp:32-51]().

Each method is implemented differently depending on the backend's specific audio API. The `BackendBase` class also includes helper methods for setting default channel orders for standard or `WaveFormatEx` layouts [alc/backends/base.cpp:53-198]().

## Backend Factory System

The `BackendFactory` class is responsible for creating appropriate backend instances. It defines an interface for initializing backends, querying device support, and enumerating available devices.

**Diagram: Backend Factory Interface**
```mermaid
classDiagram
    class BackendFactory {
        <<abstract>>
        +init()*
        +querySupport(BackendType)*
        +queryEventSupport(EventType, BackendType)
        +enumerate(BackendType)*
        +createBackend(DeviceBase*, BackendType)*
    }
    
    class BackendType {
        <<enumeration>>
        Playback
        Capture
    }
    
    BackendFactory ..> BackendType : uses
    BackendFactory ..> BackendBase : creates
    
    note for BackendFactory "* = pure virtual method"
```

Sources: [alc/backends/base.h:75-95]()

Each backend implementation typically provides its own factory implementation that knows how to create instances of the specific backend.

## Sub-Topic Overview

The backend system is divided into several platform-specific and architectural groups. For detailed technical information, see the following child pages:

- **[Backend Architecture](#4.1)**: Detailed look at `BackendBase`, `BackendFactory`, the mixer thread lifecycle, and the null/loopback/wave backends.
- **[Windows Backends](#4.2)**: Covers WASAPI (including spatial audio), DirectSound, and WinMM.
- **[Linux/Unix Backends](#4.3)**: Covers PipeWire, PulseAudio, ALSA, JACK, OSS, SndIO, Solaris, and PortAudio.
- **[macOS and Mobile Backends](#4.4)**: Covers CoreAudio (macOS/iOS), OpenSL ES/Oboe (Android), and SDL cross-platform backends.
- **[OpenAL Router](#4.5)**: Explains the Windows router system for switching between different OpenAL implementations.

## Error Handling

The backend system uses a custom exception class `al::backend_exception` for error handling. This class is derived from `al::base_exception` and includes specific error codes for device or memory failures.

**Diagram: Backend Exception Hierarchy**
```mermaid
classDiagram
    class "al::base_exception" {
        +string mMessage
        +char* what()
    }
    
    class "al::backend_exception" {
        +backend_error mErrorCode
        +backend_error errorCode()
    }
    
    "al::base_exception" <|-- "al::backend_exception"
    
    class "backend_error" {
        <<enumeration>>
        NoDevice
        DeviceError
        OutOfMemory
    }
    
    "al::backend_exception" --> "backend_error" : uses
```

Sources: [alc/backends/base.h:96-124](), [alc/backends/base.cpp:16-20]()

## Integration with the Core System

The backend system integrates with the core OpenAL Soft system primarily through the `DeviceBase` class. The backend is responsible for providing the clock time and latency used by the core mixer to synchronize audio updates.

**Diagram: Backend Integration with Core System**
```mermaid
flowchart TD
    Application["Application"] -->|"Uses"| ALContext["AL Context"]
    ALContext -->|"Contains"| Device["DeviceBase"]
    Device -->|"Contains"| Backend["BackendBase"]
    
    Backend -->|"Uses"| PlatformAPI["Platform Audio API"]
    PlatformAPI -->|"Accesses"| Hardware["Audio Hardware"]
    
    Device -->|"renderSamples()"| Backend
    Backend -->|"mDevice->"| Device
```

Sources: [alc/backends/base.h:37-38](), [alc/backends/base.cpp:32-51]()

The key integration points are:
1. **Device Ownership**: The `DeviceBase` owns its `BackendBase` instance.
2. **Audio Rendering**: The backend calls `mDevice->renderSamples()` to get processed audio data from the core mixer.
3. **Clock Synchronization**: `BackendBase::getClockLatency()` uses `mDevice->getClockTime()` and `mDevice->waitForMix()` to provide accurate timing to the API layer [alc/backends/base.cpp:38-41]().

---

