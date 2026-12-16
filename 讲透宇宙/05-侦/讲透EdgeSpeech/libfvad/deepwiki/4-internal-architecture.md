<!-- source: DeepWiki mcp.deepwiki.com · repo dpirch/libfvad · page 4 Internal Architecture · fetched 2026-11-25 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [PATENTS](PATENTS)
- [src/Makefile.am](src/Makefile.am)
- [src/common.h](src/common.h)
- [src/signal_processing/resample_fractional.c](src/signal_processing/resample_fractional.c)
- [src/vad/vad_core.c](src/vad/vad_core.c)
- [src/vad/vad_core.h](src/vad/vad_core.h)
- [tests/data/wavtest.expect](tests/data/wavtest.expect)
- [tests/test_common.h](tests/test_common.h)
- [tests/wavtest.sh](tests/wavtest.sh)

</details>



This document provides a detailed technical overview of libfvad's internal architecture, covering the system design, data flow, and key algorithmic components. It focuses on the implementation details of the Voice Activity Detection (VAD) system and how the various subsystems interact.

For information about the public API interface, see [API Reference](#3). For details about the core VAD algorithm and Gaussian Mixture Models, see [VAD Core Algorithm](#4.1). For signal processing utilities, see [Signal Processing Components](#4.2).

## System Overview

The libfvad library implements a Voice Activity Detection system based on the WebRTC VAD algorithm. The architecture consists of several key subsystems that work together to process audio frames and determine speech activity.

```mermaid
graph TD
    subgraph "Public API Layer"
        A["fvad.c"] --> B["VadInstT Structure"]
    end
    
    subgraph "Core VAD Processing"
        C["WebRtcVad_CalcVad48khz"] --> D["WebRtcVad_CalcVad32khz"]
        D --> E["WebRtcVad_CalcVad16khz"]
        E --> F["WebRtcVad_CalcVad8khz"]
        F --> G["WebRtcVad_CalculateFeatures"]
        G --> H["GmmProbability"]
    end
    
    subgraph "Signal Processing"
        I["WebRtcSpl_Resample48khzTo8khz"] --> J["WebRtcVad_Downsampling"]
        J --> K["WebRtcVad_SplitFilter"]
        K --> L["WebRtcVad_GetLogEnergy"]
    end
    
    subgraph "Feature Extraction"
        M["WebRtcVad_CalculateFeatures"] --> N["filterbank processing"]
        N --> O["energy calculation"]
        O --> P["feature_vector[kNumChannels]"]
    end
    
    A --> C
    C --> I
    G --> M
    H --> Q["VAD Decision"]
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
    style P fill:#f9f9f9
```

Sources: [src/vad/vad_core.c:605-682](), [src/vad/vad_core.h:26-55](), [src/Makefile.am:4-24]()

## Core Data Structures

The system centers around the `VadInstT` structure, which maintains all state information required for VAD processing:

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| GMM Parameters | Speech/noise models | `noise_means`, `speech_means`, `noise_stds`, `speech_stds` |
| Filter States | Downsampling filters | `downsampling_filter_states`, `state_48_to_8` |
| Feature Processing | Current frame analysis | `feature_vector`, `total_power` |
| Decision Logic | Threshold management | `over_hang_max_1`, `over_hang_max_2`, `individual`, `total` |
| History Tracking | Temporal smoothing | `over_hang`, `num_of_speech`, `frame_counter` |

```mermaid
graph LR
    subgraph "VadInstT Structure"
        A["noise_means[kTableSize]"] --> B["GMM Noise Model"]
        C["speech_means[kTableSize]"] --> D["GMM Speech Model"]
        E["downsampling_filter_states[4]"] --> F["Resampling State"]
        G["feature_vector[kNumChannels]"] --> H["Current Features"]
        I["over_hang"] --> J["Temporal Smoothing"]
        K["individual[3]"] --> L["Mode Thresholds"]
    end
    
    subgraph "Constants"
        M["kNumChannels = 6"] --> N["Frequency Bands"]
        O["kNumGaussians = 2"] --> P["GMM Components"]
        Q["kTableSize = 12"] --> R["Total Parameters"]
    end
    
    B --> S["Probability Calculation"]
    D --> S
    H --> S
    J --> T["Final Decision"]
    L --> T
```

Sources: [src/vad/vad_core.h:26-55](), [src/vad/vad_core.h:21-24]()

## Audio Processing Pipeline

The system processes audio through a multi-stage pipeline that normalizes different sample rates to 8 kHz before performing VAD analysis:

```mermaid
flowchart TD
    A["Audio Input"] --> B{"Sample Rate?"}
    B -->|"48kHz"| C["WebRtcVad_CalcVad48khz"]
    B -->|"32kHz"| D["WebRtcVad_CalcVad32khz"]
    B -->|"16kHz"| E["WebRtcVad_CalcVad16khz"]
    B -->|"8kHz"| F["WebRtcVad_CalcVad8khz"]
    
    C --> G["WebRtcSpl_Resample48khzTo8khz"]
    D --> H["WebRtcVad_Downsampling (32->16->8)"]
    E --> I["WebRtcVad_Downsampling (16->8)"]
    
    G --> F
    H --> F
    I --> F
    
    F --> J["WebRtcVad_CalculateFeatures"]
    J --> K["GmmProbability"]
    K --> L["VAD Decision"]
```

Sources: [src/vad/vad_core.c:605-682](), [src/vad/vad_core.c:630-651](), [src/vad/vad_core.c:653-668]()

## Feature Extraction Architecture

The feature extraction process transforms time-domain audio into frequency-domain features suitable for classification:

```mermaid
graph TD
    subgraph "Feature Extraction Pipeline"
        A["speech_frame[frame_length]"] --> B["WebRtcVad_HpOutput"]
        B --> C["WebRtcVad_SplitFilter"]
        C --> D["Upper Band Processing"]
        C --> E["Lower Band Processing"]
        D --> F["WebRtcVad_GetLogEnergy"]
        E --> F
        F --> G["feature_vector[kNumChannels]"]
        G --> H["total_power"]
    end
    
    subgraph "Filter Bank Structure"
        I["Channel 0-5"] --> J["6 Frequency Bands"]
        J --> K["Logarithmic Energy"]
        K --> L["GMM Input Features"]
    end
    
    G --> I
    H --> M["Energy Threshold Check"]
    M --> N["GmmProbability Gating"]
```

Sources: [src/vad/vad_core.c:674-681](), [src/vad/vad_core.h:21]()

## Gaussian Mixture Model Processing

The core classification system uses a dual-GMM approach to distinguish between speech and noise:

```mermaid
graph TD
    subgraph "GMM Classification"
        A["features[kNumChannels]"] --> B["For each channel"]
        B --> C["For each Gaussian"]
        C --> D["WebRtcVad_GaussianProbability"]
        D --> E["noise_probability[k]"]
        D --> F["speech_probability[k]"]
        E --> G["h0_test (noise hypothesis)"]
        F --> H["h1_test (speech hypothesis)"]
        G --> I["WebRtcSpl_NormW32"]
        H --> I
        I --> J["log_likelihood_ratio"]
        J --> K["sum_log_likelihood_ratios"]
        K --> L["Global VAD Decision"]
    end
    
    subgraph "Model Update"
        M["VAD Decision"] --> N{"Speech?"}
        N -->|"Yes"| O["Update speech_means/stds"]
        N -->|"No"| P["Update noise_means/stds"]
        O --> Q["Model Adaptation"]
        P --> Q
    end
    
    L --> M
```

Sources: [src/vad/vad_core.c:131-485](), [src/vad/vad_core.c:195-209](), [src/vad/vad_core.c:225-233]()

## Aggressiveness Mode Configuration

The system supports four aggressiveness modes (0-3) that control sensitivity thresholds:

| Mode | Description | Threshold Arrays |
|------|-------------|------------------|
| 0 | Quality | `kOverHangMax1Q`, `kLocalThresholdQ`, `kGlobalThresholdQ` |
| 1 | Low bitrate | `kOverHangMax1LBR`, `kLocalThresholdLBR`, `kGlobalThresholdLBR` |
| 2 | Aggressive | `kOverHangMax1AGG`, `kLocalThresholdAGG`, `kGlobalThresholdAGG` |
| 3 | Very aggressive | `kOverHangMax1VAG`, `kLocalThresholdVAG`, `kGlobalThresholdVAG` |

```mermaid
graph LR
    subgraph "Mode Configuration"
        A["WebRtcVad_set_mode_core"] --> B{"mode value"}
        B -->|"0"| C["Quality Mode"]
        B -->|"1"| D["Low Bitrate Mode"]
        B -->|"2"| E["Aggressive Mode"]
        B -->|"3"| F["Very Aggressive Mode"]
        
        C --> G["kOverHangMax1Q[3]"]
        D --> H["kOverHangMax1LBR[3]"]
        E --> I["kOverHangMax1AGG[3]"]
        F --> J["kOverHangMax1VAG[3]"]
        
        G --> K["self->over_hang_max_1"]
        H --> K
        I --> K
        J --> K
    end
```

Sources: [src/vad/vad_core.c:546-600](), [src/vad/vad_core.c:71-89]()

## Temporal Smoothing and Hysteresis

The system implements temporal smoothing to reduce false positives and negatives:

```mermaid
graph TD
    subgraph "Temporal Decision Logic"
        A["Raw VAD Decision"] --> B{"vadflag?"}
        B -->|"0 (noise)"| C["over_hang > 0?"]
        B -->|"1 (speech)"| D["Increment num_of_speech"]
        C -->|"Yes"| E["vadflag = 2 + over_hang"]
        C -->|"No"| F["vadflag = 0"]
        D --> G["num_of_speech > kMaxSpeechFrames?"]
        G -->|"Yes"| H["over_hang = overhead2"]
        G -->|"No"| I["over_hang = overhead1"]
        E --> J["Decrement over_hang"]
        F --> K["num_of_speech = 0"]
        H --> L["Final VAD Decision"]
        I --> L
        J --> L
        K --> L
    end
```

Sources: [src/vad/vad_core.c:469-485](), [src/vad/vad_core.c:57]()

## Initialization and State Management

The system initialization process establishes default parameters and clears all state:

```mermaid
graph TD
    subgraph "WebRtcVad_InitCore"
        A["VadInstT* self"] --> B["Initialize General State"]
        B --> C["self->vad = 1"]
        C --> D["self->frame_counter = 0"]
        D --> E["Clear Filter States"]
        E --> F["Initialize PDF Parameters"]
        F --> G["Load kNoiseDataMeans"]
        G --> H["Load kSpeechDataMeans"]
        H --> I["Initialize Vectors"]
        I --> J["WebRtcVad_set_mode_core(kDefaultMode)"]
        J --> K["self->init_flag = kInitCheck"]
    end
    
    subgraph "Default Parameters"
        L["kNoiseDataMeans[kTableSize]"] --> M["Initial Noise Model"]
        N["kSpeechDataMeans[kTableSize]"] --> O["Initial Speech Model"]
        P["kDefaultMode = 0"] --> Q["Quality Mode"]
    end
    
    F --> L
    F --> N
    J --> P
```

Sources: [src/vad/vad_core.c:489-543](), [src/vad/vad_core.c:41-52](), [src/vad/vad_core.c:62-64]()

---

