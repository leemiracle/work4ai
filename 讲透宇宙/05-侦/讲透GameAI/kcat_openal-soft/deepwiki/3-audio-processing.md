<!-- source: DeepWiki mcp.deepwiki.com · repo kcat/openal-soft · page 3 Audio Processing · fetched 2026-11-12 -->

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- alc/alc.cpp
- alc/alu.cpp
- alc/alu.h
- alc/effects/convolution.cpp
- alc/panning.cpp
- core/ambidefs.cpp
- core/ambidefs.h
- core/buffer_storage.h
- core/context.cpp
- core/context.h
- core/device.h
- core/voice.cpp
- core/voice.h

</details>



This document provides an overview of the audio processing algorithms and techniques used in OpenAL Soft. It covers the core audio processing capabilities including spatialization, HRTF rendering, ambisonic decoding, and other techniques that enable 3D audio. For information about the complete audio pipeline flow from input to output, see [Audio Processing Pipeline](#2.3).

## Core Audio Processing Architecture

OpenAL Soft implements a comprehensive set of audio processing algorithms to create realistic 3D audio environments. The audio processing system handles various aspects of sound rendering including spatialization, distance modeling, and environmental effects.

```mermaid
flowchart TD
    Source["Audio Source (Voice)"] --> Converter["Format Conversion (SampleVariant)"]
    Converter --> Resampler["Resampler (SelectResampler)"]
    Resampler --> Spatialization["Spatial Processing"]
    
    subgraph "Spatial Processing Methods"
        Spatialization --> HRTF["HRTF Processing (MixDirectHrtf)"]
        Spatialization --> Panning["Panning Algorithms (ChannelCoeffs)"]
        Spatialization --> Ambisonics["Ambisonic Decoder (BFormatDec)"]
    end
    
    HRTF --> Mixer["Audio Mixer (MixSamplesOut)"]
    Panning --> Mixer
    Ambisonics --> Mixer
    
    Mixer --> Effects["Effects Processing (EffectState)"]
    Effects --> DistanceModel["Distance Modeling (DistanceComp)"]
    DistanceModel --> Output["Final Output (DeviceBase::MixBuffer)"]
    
    Environment["Room Configuration"] -.-> Spatialization
    ListenerProps["Listener Properties (ContextParams)"] -.-> Spatialization
    SourceProps["Source Properties (VoiceProps)"] -.-> Spatialization
```

Sources: [alc/panning.cpp:1-200](), [core/context.h:67-84](), [alc/alu.h:1-42](), [core/voice.cpp:129-183](), [core/device.h:83-102]()

## Audio Spatialization Methods

OpenAL Soft supports multiple spatialization methods to create the illusion of 3D sound positioning. The method used depends on the output configuration, device capabilities, and user preferences.

```mermaid
flowchart LR
    Source["Source Data (Voice)"] --> Processor["Spatial Processor"]
    
    Processor --> Method{"Spatialization Method"}
    
    Method -->|"Headphones"| HRTF["HRTF Processing\n(HrtfStore)"]
    Method -->|"Stereo Speakers"| Stereo["Stereo Panning\n(StereoEncoding)"]
    Method -->|"Surround Setup"| Speaker["Speaker Panning\n(DecoderConfig)"]
    Method -->|"B-Format"| Ambisonics["Ambisonic Decoding\n(BFormatDec)"]
    
    HRTF --> Binaural["Binaural Output"]
    Stereo --> Output["Processed Audio"]
    Speaker --> Output
    Ambisonics --> Output
    
    SourcePosition["Source Position"] -.-> Processor
    ListenerPosition["Listener Position"] -.-> Processor
    RoomProperties["Room Properties"] -.-> Processor
```

OpenAL Soft selects the appropriate spatialization method based on device configuration and user settings, with the most realistic 3D audio experience achieved through HRTF processing for headphones. For details, see [Panning and Ambisonics](#3.2).

Sources: [alc/panning.cpp:199-240](), [core/device.h:59-73](), [alc/alu.h:32-38]()

## HRTF Processing

Head-Related Transfer Function (HRTF) processing is a key component for realistic 3D audio on headphones. It simulates how sounds are filtered by the head, pinna (outer ear), and torso before reaching the ear drums.

```mermaid
flowchart TD
    HRTFData["HRTF Data Files (.mhr)"] --> HRTFStore["HrtfStore"]
    
    SourceAudio["Source Audio"] --> DirectHRTF["DirectHrtfState"]
    SourcePosition["Source Position"] --> DirectHRTF
    ListenerOrientation["Listener Orientation"] --> DirectHRTF
    
    HRTFStore --> DirectHRTF
    DirectHRTF --> Convolution["HRTF Mixer (MixDirectHrtf)"]
    Convolution --> Interpolation["HRIR Interpolation"]
    Interpolation --> Output["Binaural Output"]
    
    subgraph "Runtime Components"
        DirectHRTF
        Convolution
        Interpolation
    end
    
    subgraph "Data Components"
        HRTFStore
        HRTFCoeffs["HRIR Coefficients"]
        HRTFDelays["HRIR Delays"]
    end
    
    HRTFStore --> HRTFCoeffs
    HRTFStore --> HRTFDelays
```

HRTF processing involves selecting and interpolating impulse responses (HRIRs) based on the relative position of sound sources to the listener. OpenAL Soft supports multiple HRTF datasets and SIMD-optimized mixers (SSE, NEON). For details, see [HRTF Processing](#3.3).

Sources: [alc/alu.cpp:117-137](), [core/voice.cpp:64-72](), [core/device.h:164-167](), [core/voice.h:56-61]()

## Ambisonic Processing

OpenAL Soft provides robust support for ambisonic audio, which is a full-sphere surround sound technique. It can encode sound field information in various ambisonic formats and decode them to different speaker layouts.

```mermaid
flowchart LR
    Input["Audio Input"] --> AmbiEnc["Ambisonic Encoder"]
    AmbiEnc --> AmbiProc["Ambisonic Processor"]
    
    subgraph "Ambisonic Formats"
        FuMa["FuMa (DevAmbiLayout)"]
        ACN["ACN (DevAmbiLayout)"]
        SN3D["SN3D (DevAmbiScaling)"]
        N3D["N3D (DevAmbiScaling)"]
    end
    
    subgraph "Decoder Components"
        AmbiDec["BFormatDec"]
        NFC["NfcFilter"]
        Splitter["BandSplitter"]
        HFMatrix["HF Scaling (HFScales)"]
    end
    
    AmbiProc --> AmbiDec
    AmbiDec --> Splitter
    Splitter --> HFMatrix
    NFC --> AmbiDec
    
    HFMatrix --> Mix["Channel Mixer"]
    Mix --> Output["Speaker Output"]
    
    Orders["Ambisonic Order\n(MaxAmbiOrder=4)"] -.-> AmbiProc
    Distance["Speaker Distance"] -.-> NFC
```

OpenAL Soft implements both first-order and higher-order ambisonic processing (up to 4th order), with dual-band decoding for improved spatial precision. It supports different ambisonic layouts (FuMa, ACN) and scalings (FuMa, SN3D, N3D). For details, see [Panning and Ambisonics](#3.2).

Sources: [core/ambidefs.h:11-43](), [core/ambidefs.cpp:37-55](), [alc/panning.cpp:135-157](), [core/device.h:237-246]()

## Distance Models and Environmental Effects

OpenAL Soft simulates the behavior of sound over distance using various mathematical models. It also applies filters to simulate air absorption and other environmental effects.

```mermaid
flowchart TD
    Source["Audio Source"] --> Distance["Distance Calculation"]
    Distance --> Model{"DistanceModel"}
    
    Model -->|"Inverse"| Inverse["InverseClamped"]
    Model -->|"Linear"| Linear["LinearClamped"]
    Model -->|"Exponent"| Exponent["ExponentClamped"]
    
    Inverse --> Atten["Attenuation Factor"]
    Linear --> Atten
    Exponent --> Atten
    
    Source --> AirAbsorption["Air Absorption (BiquadFilter)"]
    AirAbsorption --> HFAtten["High Frequency Attenuation"]
    
    Atten --> GainApply["Apply Gain (GainParams)"]
    HFAtten --> GainApply
    
    GainApply --> Output["Attenuated Output"]
    
    RoomProps["Room Properties"] -.-> AirAbsorption
    DistanceParams["Distance Parameters\n- RefDistance\n- MaxDistance\n- RolloffFactor"] -.-> Model
```

Distance modeling in OpenAL Soft includes options for inverse, linear, and exponential attenuation with configurable parameters. Additional processing includes air absorption simulation through high-frequency filtering proportional to distance.

Sources: [core/context.h:32-43](), [core/context.h:77-84](), [core/voice.h:102-120]()

## Audio Effects System

OpenAL Soft includes a flexible effects system that allows for various audio processing effects to be applied to sounds. Effects can be applied both directly to sources and through auxiliary send paths.

```mermaid
flowchart LR
    Source["Voice"] --> Direct["DirectParams"]
    Source --> Send["SendParams"]
    
    Send --> EffectSlot["EffectSlotBase"]
    
    subgraph "Effect Implementations"
        Reverb["EAXReverb"]
        Convolution["ConvolutionState"]
        Chorus["Chorus"]
        Echo["Echo"]
        Equalizer["Equalizer"]
    end
    
    EffectSlot --> EffectState["EffectState"]
    EffectState --> Reverb
    EffectState --> Convolution
    EffectState --> Chorus
    EffectState --> Echo
    EffectState --> Equalizer
    
    Direct --> Mixer["Final Mixer"]
    Reverb --> Wet["Wet Signal"]
    Wet --> Mixer
    
    Mixer --> Output["Processed Output"]
```

Effects in OpenAL Soft are implemented as separate processing units called Effect Slots, which receive audio from one or more sources. Each effect slot has an `EffectState` and associated properties that control the effect parameters. For details, see [Effects System](#3.5).

Sources: [core/voice.h:50-80](), [core/context.h:137-142](), [alc/effects/convolution.cpp:204-215]()

## Memory Management for Audio Processing

OpenAL Soft uses specialized memory management techniques to handle audio data efficiently, particularly for real-time processing needs.

| Structure | Management Strategy | Source |
| :--- | :--- | :--- |
| `Voice` | Pre-allocated in `VoiceCluster` | [core/context.h:159-160]() |
| `ContextProps` | Linked list of free containers | [core/context.h:98-103]() |
| `EffectState` | Reference counted via `intrusive_ptr` | [alc/effects/convolution.cpp:41-45]() |
| `VoiceChange` | Lock-free linked list for async updates | [core/context.cpp:47-60]() |
| `HrtfStore` | Reference counted shared resource | [core/device.h:41-42]() |

OpenAL Soft employs reference counting (through `intrusive_ptr`) for shared resources like HRTF data and effect states. This allows efficient sharing of these resources among multiple audio sources while ensuring proper cleanup when no longer needed.

Sources: [core/context.h:155-178](), [core/context.cpp:62-80](), [core/device.h:186-193]()

## Runtime Performance Optimizations

OpenAL Soft implements various optimizations to ensure efficient real-time audio processing.

| Optimization Technique | Description | Implementation |
|------------------------|-------------|----------------|
| SIMD Dispatch | CPU capability detection for SSE, SSE2, SSE4.1, and NEON | [alc/alu.cpp:167-235]() |
| FPU Control | Manages floating-point behavior (denormals-to-zero) | [alc/alc.cpp:91]() |
| FFT Processing | Uses PFFFT for frequency-domain effects | [alc/effects/convolution.cpp:42-82]() |
| Distance Compensation | Delays audio based on speaker distance | [core/device.h:83-102]() |
| Near-Field Control | Near-field compensation for low-frequency signals | [core/filters/nfc.h]() |
| Frequency Splitting | Dual-band decoding for Ambisonics | [alc/panning.cpp:199-230]() |

These optimizations allow OpenAL Soft to process complex 3D audio scenes with multiple sources in real-time, even on modest hardware.

Sources: [alc/alu.cpp:125-137](), [alc/alu.cpp:167-238](), [alc/effects/convolution.cpp:48-82](), [core/device.h:83-102]()

## Configuration and Customization

Audio processing in OpenAL Soft is highly configurable, allowing users to tailor the processing to their specific needs and hardware capabilities. For details on initialization, see [Initialization and Rendering](#3.1).

- **HRTF Configuration**: Users can select specific HRTF datasets or provide custom `.mhr` or SOFA files.
- **Stereo Encoding**: Supports Basic, UHJ, HRTF, and TSME (Temporal-Spatial Multi-channel Expansion) modes.
- **Ambisonic Settings**: Configurable layout (ACN/FuMa) and scaling (N3D/SN3D/FuMa) for B-Format input/output.
- **Resampling**: Multiple algorithms available, from Point and Linear to high-quality BSinc (12, 24, or 48-point).

Sources: [core/device.h:65-73](), [core/device.h:241-246](), [core/voice.cpp:131-177](), [alc/alu.h:32-37]()

## Conclusion

OpenAL Soft's audio processing system provides a comprehensive set of algorithms and techniques for realistic 3D audio rendering. From HRTF-based binaural rendering to ambisonic decoding and distance simulation, the library offers advanced capabilities for immersive audio experiences. The system is designed to be efficient, configurable, and adaptable to various hardware configurations and use cases.

For more detailed information on specific aspects of the audio processing system, see the related pages:
- [Initialization and Rendering](#3.1)
- [Panning and Ambisonics](#3.2)
- [HRTF Processing](#3.3)
- [UHJ Encoding and Decoding](#3.4)
- [Effects System](#3.5)

---

