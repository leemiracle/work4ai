<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- CMakeLists.txt
- ChangeLog
- al/auxeffectslot.cpp
- al/auxeffectslot.h
- al/buffer.cpp
- al/buffer.h
- al/eax/effect.h
- al/source.cpp
- al/source.h
- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/backends/coreaudio.cpp
- alc/backends/dsound.cpp
- alc/backends/opensl.cpp
- alc/backends/pipewire.cpp
- alc/backends/pulseaudio.cpp
- alc/backends/wasapi.cpp
- alc/backends/winmm.cpp
- alc/effects/autowah.cpp
- alc/effects/compressor.cpp
- alc/effects/convolution.cpp
- alc/effects/equalizer.cpp
- alc/effects/modulator.cpp
- alc/effects/reverb.cpp
- alc/effects/vmorpher.cpp
- alc/panning.cpp
- appveyor.yml
- common/alformattypes.cppm
- common/alformattypes.hpp
- common/altypes.hpp
- config.h.in
- core/ambidefs.cpp
- core/ambidefs.h
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/device.h
- core/hrtf_loader.cpp
- core/uhjfilter.cpp
- core/uhjfilter.h
- core/voice.cpp
- core/voice.h
- examples/allafplay.cpp
- utils/uhjdecoder.cpp
- utils/uhjencoder.cpp

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within OpenAL Soft. It serves as a technical reference for engineers to understand the implementation details and data structures associated with audio processing and management.

## Core Domain Concepts

### Device and Context
In OpenAL Soft, the **Device** represents the hardware or software audio output/input target, while the **Context** represents a specific instance of the OpenAL state machine (sources, buffers, effects) associated with a device.

*   **DeviceBase**: The internal representation of an audio device. It manages the mixer state, HRTF data, and the backend interface.
    *   Defined in: `[core/device.h:118-294]()`
    *   Implementation: `[alc/alc.cpp:2534-2782]()` (alcOpenDevice)
*   **ContextBase**: The internal representation of an OpenAL context. It holds the lists of sources, effect slots, and handles the property update pipeline.
    *   Defined in: `[core/context.h:103-214]()`
    *   Implementation: `[alc/alc.cpp:3225-3511]()` (alcCreateContext)

### Objects and Management
*   **Source**: An object that produces sound. In code, `al::Source` holds the API-side state, while `Voice` represents the mixer-side active sound.
    *   `al::Source` defined in: `[al/source.h:120-194]()`
    *   `Voice` defined in: `[core/voice.h:134-219]()`
*   **Buffer**: A container for PCM audio data.
    *   `al::Buffer` defined in: `[al/buffer.h:35-78]()`
*   **Auxiliary Effect Slot**: A destination for source sends where effects (like reverb) are applied.
    *   `al::EffectSlot` defined in: `[al/auxeffectslot.h:54-94]()`

## Codebase Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ALC** | Audio Library Context. The API layer for device and context management. | `[alc/alc.cpp:1-100]()` |
| **EFX** | Effects Extension. The framework for environmental audio and effects. | `[AL/efx.h:1-20]()` |
| **HRTF** | Head-Related Transfer Function. Used for spatializing audio over headphones. | `[core/hrtf.h:43-85]()` |
| **B-Format** | The standard format for Ambisonics (W, X, Y, Z channels). | `[core/ambidefs.h:31-62]()` |
| **NFC** | Near-Field Compensation. Filters used to account for source proximity. | `[core/filters/nfc.h:10-35]()` |
| **UHJ** | A hierarchy of stereo-compatible Ambisonic encoding (2-channel, 3-channel). | `[core/uhjfilter.h:12-45]()` |
| **BSinc** | Band-limited Sinc interpolation. A high-quality resampling method. | `[core/bsinc_defs.h:10-40]()` |

## Data Flow & Architecture Diagrams

### From API Thread to Mixer Thread
OpenAL Soft uses a lock-free property update pipeline to move state changes from the application thread (API) to the real-time mixer thread.

**System Entity Mapping: Property Updates**
```mermaid
graph TD
    subgraph "API Thread (Natural Language Space)"
        A["alSourcef(AL_GAIN)"] --> B["al::Source"]
        B --> C["UpdateSourceProps"]
    end

    subgraph "Code Entity Space"
        C --> D["ContextBase::mFreeVoiceProps"]
        D -- "Atomic Exchange" --> E["VoicePropsItem"]
        E --> F["Voice::mUpdate"]
    end

    subgraph "Mixer Thread (Real-Time)"
        F --> G["Voice::mix"]
        G --> H["Apply Gain/Panning"]
    end
```
*Sources: `[al/source.cpp:206-255]()`, `[core/voice.cpp:179-183]()`*

### Audio Rendering Pipeline
The following diagram illustrates how audio samples move through the system, from source buffers to the hardware backend.

**System Entity Mapping: Rendering Pipeline**
```mermaid
graph LR
    subgraph "Voice Processing"
        V["Voice::mix"] --> R["Resampler (SelectResampler)"]
        R --> F["Filters (NFC/Biquad)"]
        F --> P["Panning (MixDirectHrtf / MixSamplesOut)"]
    end

    subgraph "Global Mixing"
        P --> DB["DeviceBase::MixBuffer"]
        DB --> E["EffectSlot::Process"]
        E --> M["Mastering (Limiter/Dither)"]
    end

    subgraph "Backend Output"
        M --> B["BackendBase::renderSamples"]
        B --> HW["WASAPI / PipeWire / Pulse"]
    end
```
*Sources: `[core/voice.cpp:129-183]()`, `[alc/alu.cpp:167-238]()`, `[alc/alc.cpp:112-166]()`*

## Technical Terms Detail

### Sub-List Allocation
To maintain performance and cache locality, OpenAL Soft uses a "sub-list" allocator for objects like Sources and Buffers. Instead of allocating one at a time, it allocates blocks (typically 64 objects).

*   **Implementation**: `SubListAllocator` is a typedef for `al::allocator<std::array<T, 64>>`.
*   **Usage**: Seen in `al/source.cpp` for managing `al::Source` objects.
*   **Citations**: `[al/source.cpp:93-95]()`, `[al/buffer.cpp:78-80]()`

### SIMD Dispatch
OpenAL Soft detects CPU capabilities at runtime and dispatches performance-critical functions (mixing, resampling, HRTF) to SIMD-optimized versions (SSE, NEON).

*   **Function Selection**: `SelectResampler`, `SelectHrtfMixer`, and `SelectMixer`.
*   **Implementation**: `[alc/alu.cpp:125-138]()` (Hrtf Mixer selection), `[alc/alu.cpp:167-238]()` (Resampler selection).

### Ambisonics Scaling and Layout
OpenAL Soft supports multiple Ambisonic standards for input and output.
*   **Layouts**: `FuMa` (Traditional) and `ACN` (Ambisonic Channel Numbering).
*   **Scaling**: `FuMa`, `SN3D`, and `N3D` (MaxN).
*   **Citations**: `[alc/panning.cpp:135-156]()`, `[core/ambidefs.h:31-62]()`

### EAX Compatibility
OpenAL Soft includes a compatibility layer for EAX (Environmental Audio Extensions).
*   **EaxCall**: Encapsulates an EAX property request.
*   **EaxCommitter**: Manages the batching and application of EAX state changes.
*   **Citations**: `[al/source.cpp:73-78]()`, `[al/auxeffectslot.cpp:58-63]()`

## Math and Numeric Types
OpenAL Soft uses strict numeric types to prevent accidental narrowing and sign errors.
*   **al::number_base**: A CRTP base for strict types like `i32`, `u32`, `f32`.
*   **narrowing_error**: Exception thrown when a conversion would lose data.
*   **Citations**: `[common/altypes.hpp:18-46]()`, `[common/altypes.hpp:170-190]()`

Sources: `[core/device.h:118-294]()`, `[alc/alc.cpp:2534-2782]()`, `[al/source.h:120-194]()`, `[core/voice.h:134-219]()`, `[al/source.cpp:206-255]()`, `[alc/alu.cpp:167-238]()`, `[common/altypes.hpp:18-190]()`.