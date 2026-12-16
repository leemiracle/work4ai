<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 6 Audio System · fetched 2026-11-16 -->

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/audio/aac_decoder.hpp](include/audio/aac_decoder.hpp)
- [include/audio/dsp_shared_mem.hpp](include/audio/dsp_shared_mem.hpp)
- [include/audio/dsp_simd.hpp](include/audio/dsp_simd.hpp)
- [include/audio/hle_core.hpp](include/audio/hle_core.hpp)
- [include/services/dsp.hpp](include/services/dsp.hpp)
- [include/services/dsp_firmware_db.hpp](include/services/dsp_firmware_db.hpp)
- [include/services/gsp_gpu.hpp](include/services/gsp_gpu.hpp)
- [src/core/audio/aac_decoder.cpp](src/core/audio/aac_decoder.cpp)
- [src/core/audio/hle_core.cpp](src/core/audio/hle_core.cpp)
- [src/core/services/dsp.cpp](src/core/services/dsp.cpp)
- [src/core/services/gsp_gpu.cpp](src/core/services/gsp_gpu.cpp)

</details>



This document describes the audio emulation system in Panda3DS. It covers the high-level Digital Signal Processor (DSP) emulation, audio processing pipeline, and service interfaces used to produce sound output. For information about the AAC decoding subsystem specifically, see [AAC Decoding](#6.2).

## Overview

The Nintendo 3DS uses a dedicated DSP (Digital Signal Processor) for audio processing. Panda3DS implements a high-level emulation (HLE) of this DSP to generate and process audio. The audio system consists of:

1. A DSP core emulation layer that processes and mixes audio
2. A shared memory interface between the ARM11 CPU and DSP
3. Service interfaces for applications to communicate with the DSP
4. Audio decoding and mixing components for different audio formats
5. SIMD-optimized processing for performance

```mermaid
graph TD
    subgraph "Application Layer"
        App["3DS Application"]
    end

    subgraph "Service Layer"
        DSPService["DSP::DSP Service"]
        GPUService["GSP::GPU Service"]
    end

    subgraph "DSP Emulation"
        HLE_DSP["Audio::HLE_DSP"]
        SharedMem["Audio::HLE::SharedMemory"]
        AAC["Audio::AAC::Decoder"]
        SampleBuffer["Audio Sample Buffer"]
    end

    subgraph "Host Audio"
        AudioDevice["Audio Device Interface"]
    end

    App --> |"SVC SendSyncRequest"| DSPService
    App --> |"SVC SendSyncRequest"| GPUService
    DSPService --> |"Commands"| HLE_DSP
    GPUService --> |"VSync Events"| HLE_DSP
    HLE_DSP <--> |"Read/Write"| SharedMem
    HLE_DSP --> |"Push Samples"| SampleBuffer
    HLE_DSP --> |"Decode AAC"| AAC
    SampleBuffer --> AudioDevice
```

Sources: [include/audio/hle_core.hpp](), [src/core/services/dsp.cpp](), [src/core/audio/hle_core.cpp]()

## DSP Emulation Architecture

The DSP emulation in Panda3DS is based on a HLE approach, with the `Audio::HLE_DSP` class as the central component. Instead of emulating the DSP at the instruction level, it implements the high-level functionality of the DSP, including audio decoding, mixing, and processing.

```mermaid
classDiagram
    class DSPCore {
        <<abstract>>
        +reset()
        +runAudioFrame()
        +recvData()
        +writeProcessPipe()
        +readPipe()
        +loadComponent()
        +unloadComponent()
    }
    
    class HLE_DSP {
        -DSPState dspState
        -std::array~Source, 24~ sources
        -std::array~std::vector~u8~, 8~ pipeData
        -DSPMixer mixer
        -std::unique_ptr~AAC::Decoder~ aacDecoder
        -DspMemory dspRam
        +reset()
        +runAudioFrame()
        +generateFrame()
        +outputFrame()
        -decodeBuffer()
        -decodePCM8()
        -decodePCM16()
        -decodeADPCM()
        -handleAACRequest()
    }
    
    class DSPService {
        -DSPCore* dsp
        -std::vector~u8~ loadedComponent
        -std::optional~Handle~ semaphoreEvent
        -std::optional~Handle~ interrupt0
        -std::optional~Handle~ interrupt1
        -std::array~DSPEvent, 8~ pipeEvents
        +handleSyncRequest()
        +recvData()
        +writeProcessPipe()
        +loadComponent()
        +readPipeIfPossible()
        +triggerPipeEvent()
    }
    
    class Source {
        +SampleBuffer currentSamples
        +BufferQueue buffers
        +StereoFrame~s16~ currentFrame
        +SampleFormat sampleFormat
        +SourceType sourceType
        +InterpolationMode interpolationMode
        +bool enabled
        +u32 samplePosition
        +float rateMultiplier
        +reset()
        +pushBuffer()
        +popBuffer()
    }

    DSPCore <|-- HLE_DSP
    DSPService --> DSPCore : uses
    HLE_DSP *-- Source : contains
```

Sources: [include/audio/hle_core.hpp:112-226](), [include/audio/dsp_core.hpp](), [include/services/dsp.hpp:16-94]()

## Shared Memory Structure

Communication between the ARM11 CPU and DSP is facilitated through shared memory regions. This memory is divided into two regions that are alternately used for reading and writing (double-buffering technique).

The shared memory contains various data structures used for audio configuration and processing:

```mermaid
graph TD
    subgraph "DSP Shared Memory"
        SharedMemory["Audio::HLE::SharedMemory"]
        
        subgraph "Source Configuration"
            SourceConfigs["sourceConfigurations [24]"]
            ADPCMCoeffs["adpcmCoefficients [24]"]
        end
        
        subgraph "Status Tracking"
            SourceStatus["sourceStatuses [24]"]
            DSPStatus["dspStatus"]
        end
        
        subgraph "Mixing Data"
            FinalSamples["finalSamples"]
            IntermediateMix["intermediateMixSamples"]
        end
        
        DSPConfig["dspConfiguration"]
        FrameCounter["frameCounter"]
    end
    
    SourceConfigs --> DSPConfig
    SourceConfigs --> ADPCMCoeffs
    SourceConfigs --> SourceStatus
    DSPConfig --> IntermediateMix
    IntermediateMix --> FinalSamples
    FinalSamples --> DSPStatus
```

Each region is 0x8000 bytes in size. The DSP alternates between reading one region while the application writes to the other. The frame counter at the end of each region is used to determine which region is currently active.

Key structures in shared memory:

| Structure | Purpose |
|-----------|---------|
| sourceConfigurations | Configuration for up to 24 audio sources |
| sourceStatuses | Status info for each audio source |
| adpcmCoefficients | ADPCM coefficients for audio decoding |
| dspConfiguration | Overall DSP configuration (volume, mixing, etc.) |
| finalSamples | Final mixed audio output samples |
| intermediateMixSamples | Intermediate mixing buffers |
| frameCounter | Counter used for region synchronization |

Sources: [include/audio/dsp_shared_mem.hpp:16-532](), [src/core/audio/hle_core.cpp:157-173]()

## Audio Processing Pipeline

The audio processing pipeline in Panda3DS handles multiple audio sources, decodes them into PCM samples, applies interpolation, and mixes them to produce the final audio output.

```mermaid
flowchart TD
    Start["runAudioFrame()" ] --> AudioPipe["Signal Audio Pipe Event"]
    AudioPipe --> OutputFrame["outputFrame()"]
    OutputFrame --> GenerateFrame["generateFrame()"]
    
    subgraph "For each source"
        GenerateFrame --> CheckSourceEnabled{"Source Enabled?"}
        CheckSourceEnabled -->|"Yes"| GenerateSourceFrame["generateFrame(source)"]
        GenerateSourceFrame --> CheckBuffer{"Has Samples?"}
        CheckBuffer -->|"No"| DecodeBuffer["decodeBuffer()"]
        CheckBuffer -->|"Yes"| Interpolate["Apply Interpolation"]
        DecodeBuffer --> Interpolate
        Interpolate --> Mix["Mix Into Intermediate"]
    end
    
    Mix --> PerformMix["performMix()"]
    PerformMix --> Push["Push to Audio Device"]
```

The audio frame generation process:

1. The `runAudioFrame` method is called periodically by the scheduler
2. The DSP signals audio pipe events to notify applications
3. For each audio source:
   - Check if the source is enabled
   - Decode buffer data if no samples are available
   - Apply interpolation based on the source's configuration
   - Mix the source output into intermediate mix buffers
4. Perform final mixing to produce stereo output
5. Push the samples to the audio device output buffer

Sources: [src/core/audio/hle_core.cpp:105-223](), [src/core/audio/hle_core.cpp:488-541]()

## Audio Formats and Decoding

Panda3DS supports multiple audio formats used by 3DS games:

| Format | Description | Decoding Method |
|--------|-------------|----------------|
| PCM8   | 8-bit PCM   | `decodePCM8()` |
| PCM16  | 16-bit PCM  | `decodePCM16()` |
| ADPCM  | Adaptive Differential PCM | `decodeADPCM()` |
| AAC    | Advanced Audio Coding | Via `AAC::Decoder` |

The decoding process converts these formats into raw PCM samples for processing. ADPCM decoding is particularly complex, as it uses a prediction mechanism with coefficients to reconstruct the audio signal.

```mermaid
flowchart TD
    Buffer["Source::Buffer"] --> CheckFormat{"Format?"}
    CheckFormat -->|"PCM8"| DecodePCM8["decodePCM8()"]
    CheckFormat -->|"PCM16"| DecodePCM16["decodePCM16()"]
    CheckFormat -->|"ADPCM"| DecodeADPCM["decodeADPCM()"]
    
    DecodePCM8 --> StereoCheck{"Is Stereo?"}
    DecodePCM16 --> StereoCheck
    DecodeADPCM --> OutputSamples["Decoded PCM Samples"]
    
    StereoCheck -->|"Yes"| DecodeStereo["Decode as Stereo"]
    StereoCheck -->|"No"| DecodeMono["Decode as Mono"]
    
    DecodeStereo --> OutputSamples
    DecodeMono --> OutputSamples
```

ADPCM decoding process:
1. Read scale and predictor values from the block header
2. Fetch the appropriate ADPCM coefficients
3. Process samples in batches of 2 (4-bit differentials)
4. Apply the formula: `y[n] = x[n] + 0.5 + coeff1 * y[n-1] + coeff2 * y[n-2]`
5. Update history samples for the next iteration

Sources: [src/core/audio/hle_core.cpp:587-701]()

## Audio Mixing

Audio mixing combines multiple audio sources into the final output. Panda3DS implements this with both standard and SIMD-optimized mixing functions.

The mixing process:

1. **Source-level mixing**:
   - Each source can contribute to up to 3 intermediate mixes
   - Gain values control the contribution level to each mix
   - SIMD optimizations accelerate this process

2. **Final mixing**:
   - Combines intermediate mixes into the final stereo output
   - Applies master volume and other effects

```mermaid
flowchart TD
    subgraph "Source Mixing"
        Source1["Source 1"] --> |"gains[0]"| Mix1["Intermediate Mix 1"]
        Source1 --> |"gains[1]"| Mix2["Intermediate Mix 2"]
        Source1 --> |"gains[2]"| Mix3["Intermediate Mix 3"]
        
        Source2["Source 2"] --> |"gains[0]"| Mix1
        Source2 --> |"gains[1]"| Mix2
        Source2 --> |"gains[2]"| Mix3
        
        SourceN["Source N"] --> |"gains[0]"| Mix1
        SourceN --> |"gains[1]"| Mix2
        SourceN --> |"gains[2]"| Mix3
    end
    
    subgraph "Final Mixing"
        Mix1 --> |"masterVolume"| FinalMix["Final Stereo Output"]
        Mix2 --> |"auxVolumes[0]"| FinalMix
        Mix3 --> |"auxVolumes[1]"| FinalMix
    end
```

SIMD optimizations are implemented for:
- x86-64 platforms using SSE4.1 instructions
- ARM64 platforms using NEON instructions
- A portable fallback implementation for other platforms

Sources: [include/audio/dsp_simd.hpp:16-78](), [src/core/audio/hle_core.cpp:543-585]()

## DSP Service Interface

The DSP Service acts as an interface between 3DS applications and the DSP emulation. Applications communicate with the DSP through this service using IPC (Inter-Process Communication).

```mermaid
sequenceDiagram
    participant App as 3DS Application
    participant SVC as SVC Handler
    participant DSP as DSP Service
    participant Core as HLE_DSP Core
    
    App->>SVC: SendSyncRequest
    SVC->>DSP: handleSyncRequest()
    
    alt RecvData
        DSP->>Core: recvData()
        Core-->>DSP: Return data
        DSP-->>App: Response
    else WriteProcessPipe
        DSP->>Core: writeProcessPipe()
        Core-->>DSP: Success
        DSP-->>App: Response
    else LoadComponent
        DSP->>Core: loadComponent()
        Core-->>DSP: Success
        DSP-->>App: Response
    else ReadPipeIfPossible
        DSP->>Core: readPipe()
        Core-->>DSP: Pipe data
        DSP-->>App: Response
    end
```

Key DSP Service functions:

| Function | Command ID | Purpose |
|----------|------------|---------|
| `recvData` | 0x00010040 | Receive data from DSP registers |
| `recvDataIsReady` | 0x00020040 | Check if data is ready to be received |
| `setSemaphore` | 0x00070040 | Set DSP semaphore value |
| `writeProcessPipe` | 0x000D0082 | Write data to DSP communication pipe |
| `readPipeIfPossible` | 0x001000C0 | Read data from DSP communication pipe |
| `loadComponent` | 0x001100C2 | Load DSP firmware component |
| `unloadComponent` | 0x00120000 | Unload DSP firmware component |
| `registerInterruptEvents` | 0x00150082 | Register events for DSP interrupts |

Sources: [src/core/services/dsp.cpp:34-78](), [src/core/services/dsp.cpp:124-221]()

## DSP Firmware

The 3DS DSP requires firmware to function. Panda3DS stores a database of known DSP firmware hashes and their capabilities, particularly noting which ones support AAC decoding.

When a firmware component is loaded, Panda3DS:
1. Receives the firmware binary through the `loadComponent` service call
2. Passes it to the DSP emulation core
3. Optionally identifies the firmware by calculating its SHA-256 hash
4. Determines its capabilities (e.g., AAC decoding support)

The firmware determines what audio features are available. Most standard firmwares are around 48KB in size, while those with AAC decoding support are typically around 210KB.

```mermaid
flowchart TD
    LoadComponent["loadComponent()"] --> ReadFirmware["Read firmware from memory"]
    ReadFirmware --> PassToDSP["Pass to DSP emulation core"]
    PassToDSP --> CalcHash["Calculate SHA-256 hash"]
    CalcHash --> CheckDB["Check firmware database"]
    CheckDB --> |"Match found"| IdentifyCapabilities["Identify capabilities"]
    CheckDB --> |"No match"| EstimateCapabilities["Estimate capabilities by size"]
    IdentifyCapabilities --> StoreInfo["Store firmware information"]
    EstimateCapabilities --> StoreInfo
```

Sources: [src/core/services/dsp.cpp:91-115](), [src/core/services/dsp.cpp:332-370](), [include/services/dsp_firmware_db.hpp:1-76]()

## Audio Sample Output

The final stage of audio processing is outputting the samples to the host audio system. Panda3DS maintains a buffer of audio samples that are pushed to the audio device when ready.

```mermaid
flowchart TD
    GenerateFrame["generateFrame()"] --> OutputFrame["outputFrame()"]
    OutputFrame --> CheckAudioEnabled{"audioEnabled?"}
    CheckAudioEnabled -->|"Yes"| WaitForBuffer["Wait for buffer space"]
    WaitForBuffer --> PushSamples["Push samples to buffer"]
    CheckAudioEnabled -->|"No"| Skip["Skip output"]
    PushSamples --> AudioDevice["Host Audio Device"]
```

The output process:
1. Generate a frame of stereo audio samples
2. If audio is enabled, wait until there's space in the sample buffer
3. Push the samples to the buffer
4. The host audio system consumes samples from the buffer

Sources: [src/core/audio/hle_core.cpp:211-223]()

## Performance Considerations

Audio processing can be computationally expensive, especially with many active sources. Panda3DS implements several optimizations:

1. **SIMD Instructions**: Uses platform-specific SIMD instructions (SSE4.1 for x86-64, NEON for ARM64) to accelerate audio mixing operations.

2. **Efficient Buffering**: Minimizes buffer copies and uses efficient data structures for audio sample storage.

3. **Skipping Disabled Sources**: Only processes enabled audio sources, skipping any that are disabled.

4. **Mix Stage Optimization**: Tracks which mix stages are enabled (have non-zero gain) and skips processing for disabled stages.

```mermaid
flowchart TD
    CheckSource{"Source enabled?"} -->|"No"| Skip["Skip processing"]
    CheckSource -->|"Yes"| CheckMixStage{"Mix stage enabled?"}
    CheckMixStage -->|"No"| SkipMix["Skip mix stage"]
    CheckMixStage -->|"Yes"| Process["Process and mix"]
    Process --> CheckSIMD{"SIMD available?"}
    CheckSIMD -->|"Yes"| SIMD["Use SIMD mixing"]
    CheckSIMD -->|"No"| Portable["Use portable mixing"]
```

Sources: [include/audio/dsp_simd.hpp:16-78](), [src/core/audio/hle_core.cpp:261-283]()

## Audio Synchronization

Audio processing is synchronized with the emulation using the scheduler. The DSP processes audio frames at a fixed rate, determined by the 3DS hardware specifications.

```mermaid
sequenceDiagram
    participant Scheduler
    participant DSPCore as HLE_DSP Core
    participant Service as DSP Service
    
    Scheduler->>DSPCore: runAudioFrame(timestamp)
    DSPCore->>Service: triggerPipeEvent(Audio)
    DSPCore->>DSPCore: outputFrame()
    DSPCore->>Scheduler: addEvent(RunDSP, nextTimestamp)
```

The synchronization process:
1. The scheduler triggers the `runAudioFrame` method at regular intervals
2. The DSP core processes an audio frame and outputs samples
3. The DSP signals relevant events to notify applications
4. The DSP schedules the next audio frame processing

Sources: [src/core/audio/hle_core.cpp:105-117](), [src/core/services/dsp.cpp:308-370]()

---

