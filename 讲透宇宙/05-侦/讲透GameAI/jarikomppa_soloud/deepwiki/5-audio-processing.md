<!-- source: DeepWiki mcp.deepwiki.com · repo jarikomppa/soloud · page 5 Audio Processing · fetched 2026-11-12 -->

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

