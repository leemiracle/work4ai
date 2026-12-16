<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/device.cpp
- alc/device.h
- alc/effects/convolution.cpp
- alc/panning.cpp
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/device.h
- core/voice.cpp
- core/voice.h

</details>



This document provides an overview of the core architecture components in OpenAL Soft. It covers the fundamental building blocks of the library, including the context and device management system, audio objects, and how they interact with each other to create the 3D audio environment.

## Architecture Overview

OpenAL Soft implements the OpenAL API specification, providing a cross-platform interface for 3D positional audio. The architecture follows a layered design that separates application-facing API calls from the underlying audio processing and hardware interaction.

```mermaid
flowchart TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "API Layer (AL/ALC)"
        ALInterface["alcOpenDevice / alcCreateContext"]
        ALObjects["al::Source / al::Buffer / al::EffectSlot"]
    end
    
    subgraph "Core Processing Layer (Core)"
        Context["ContextBase / Voice Management"]
        Mixer["DeviceBase::renderSamples"]
        Processor["Voice::mix / Resampling / Panning"]
        EffectProcessor["EffectState / Convolution / Reverb"]
    end
    
    subgraph "Hardware Abstraction Layer (Backends)"
        BackendFactory["BackendFactory"]
        Backends["WasapiBackend / PulseBackend / AlsaBackend"]
    end
    
    App --> ALInterface
    ALInterface --> ALObjects
    ALObjects --> Context
    Context --> Mixer
    Mixer --> Processor
    Processor --> EffectProcessor
    EffectProcessor --> BackendFactory
    BackendFactory --> Backends
```

Sources: [alc/alc.cpp:229-276](), [alc/alu.cpp:30-81](), [core/voice.cpp:129-183](), [core/device.h:225-270]().

## Device and Context Management

The two fundamental components are **Devices** and **Contexts**. A Device represents a physical or virtual audio output, while a Context represents an audio processing environment.

```mermaid
classDiagram
    class DeviceBase {
        +DeviceType Type
        +uint mSampleRate
        +uint mUpdateSize
        +MixParams Dry
        +RealMixParams RealOut
        +NfcFilter mNFCtrlFilter
        +renderSamples()
    }
    
    class Device {
        +std::mutex StateLock
        +unique_ptr~BackendBase~ Backend
        +vector~BufferSubList~ BufferList
        +vector~EffectSubList~ EffectList
    }
    
    class ContextBase {
        +DeviceBase* mDevice
        +atomic~VoiceChange*~ mCurrentVoiceChange
        +FlexArray~Voice*~ mVoices
        +allocVoices()
        +allocVoiceChanges()
    }
    
    class Context {
        +ALlistener mListener
        +vector~SourceSubList~ mSourceList
    }
    
    Device --|> DeviceBase : inherits
    Context --|> ContextBase : inherits
    Context --> Device : references
```

For details, see [Device and Context Management](#2.1).

Sources: [core/device.h:225-270](), [alc/device.h:39-130](), [core/context.h:86-186](), [alc/device.cpp:47-76]().

## Audio Objects

OpenAL Soft represents audio components as C++ entities managed via sub-list allocators for performance and cache locality.

1.  **Sources** (`al::Source`): Emitters in 3D space with position, velocity, and gain properties.
2.  **Buffers** (`al::Buffer`): Containers for raw sample data, supporting various formats and storage types.
3.  **Listener**: Each context has one listener defining the "ears" of the simulation.
4.  **Effect Slots** (`al::EffectSlot`): Auxiliary destinations where source audio is mixed for global processing (e.g., environmental reverb).

For details, see [Sources, Buffers, and Effect Slots](#2.2).

Sources: [alc/device.h:78-88](), [core/voice.h:176-270](), [alc/context.h:137-142]().

## Audio Processing Pipeline

The pipeline transforms source data into final speaker output through several stages:

*   **Input**: `Voice::mix` retrieves samples from `VoiceBufferItem` [core/voice.h:82-97]().
*   **DSP**: Applies resampling (Point, Linear, Spline, or BSinc) and filters (Biquad, NFC) [core/voice.cpp:129-183]().
*   **Spatialization**: Panning or HRTF processing [alc/alu.cpp:117-137]().
*   **Post-Processing**: Final device-wide effects like the mastering limiter, UHJ encoding, or Ambisonic decoding [core/device.h:186-193]().

For details, see [Audio Processing Pipeline](#2.3).

Sources: [alc/alu.cpp:167-238](), [core/voice.cpp:74-125](), [alc/panning.cpp:174-195]().

## Voice Management

A `Voice` is the internal representation of a playing source. The mixer thread iterates over active voices to render audio.

*   **Thread Safety**: Property updates are handled via `VoicePropsItem` and `VoiceChange` objects, allowing the API thread to update parameters without locking the mixer thread [core/context.h:98-112]().
*   **Voice Lifecycle**: Managed through `ContextBase::allocVoices` and recycled using a free-list pattern [core/context.cpp:82-114]().

Sources: [core/voice.h:176-270](), [core/context.h:159-165](), [core/context.cpp:47-60]().

## Memory Management

OpenAL Soft avoids standard heap allocations in the audio hot-path. It uses:

*   **Sub-List Allocators**: For `AL` objects to ensure stable pointers and fast allocation [alc/device.h:78-88]().
*   **Intrusive Pointers**: `intrusive_ptr` for shared resource management [alc/device.h:39-40]().
*   **Lock-Free Structures**: `RingBuffer` and `FlexArray` for inter-thread communication [core/context.h:120-134]().

For details, see [Memory Management](#2.4).

Sources: [core/context.cpp:117-135](), [alc/device.cpp:59-76](), [core/device.h:98-102]().

## Architecture Subsystems

For deep dives into specific subsystems, refer to the following child pages:

*   **[Device and Context Management](#2.1)**: Initialization and the ALC layer.
*   **[Sources, Buffers, and Effect Slots](#2.2)**: Audio object lifecycle and properties.
*   **[Audio Processing Pipeline](#2.3)**: Mixing, resampling, and spatialization logic.
*   **[Memory Management](#2.4)**: High-performance allocation strategies and thread safety.

---

