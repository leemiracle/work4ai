<!-- source: DeepWiki mcp.deepwiki.com · repo Anjok07/ultimatevocalremovergui · page 4 Audio Processing Pipeline · fetched 2026-12-09 -->

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/filtering.py](demucs/filtering.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [separate.py](separate.py)

</details>



This document provides a technical overview of the audio processing pipeline in the Ultimate Vocal Remover GUI (UVR). It explains how audio data flows through the system from input to output, covering the various processing stages, model architectures, and transformation techniques. For information about specific model architectures, see [Audio Separation Models](#3), and for advanced processing options, see [Advanced Processing Options](#4.3).

## Pipeline Overview

The UVR audio processing pipeline transforms input audio files into separated stems (vocal and instrumental components) through a series of well-defined stages. The system supports multiple separation model architectures, each with its own processing approach.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Audio File Input"] --> B["Format Decoding"]
        B --> C["Data Preparation"]
    end
    
    subgraph "Model Selection & Routing"
        C --> D{"Model Architecture Type"}
        D -->|"VR" Architecture| E["SeperateVR"]
        D -->|"MDX-Net"| F["SeperateMDX"]
        D -->|"MDX-Net C"| G["SeperateMDXC"]
        D -->|"Demucs"| H["SeperateDemucs"]
    end
    
    subgraph "Core Processing"
        E --> I["Spectral Processing"]
        F --> J["TFC-TDF Network Processing"]
        G --> K["MDX-C Model Processing"]
        H --> L["Demucs Processing"]
        
        I & J & K & L --> M["Raw Separation Results"]
    end
    
    subgraph "Post-Processing"
        M --> N["Optional Secondary Model"]
        N --> O["Source Inversion (if needed)"]
        O --> P["Optional Vocal Splitting"]
        P --> Q["Formatting & Normalization"]
    end
    
    subgraph "Output Generation"
        Q --> R["File Export (WAV/FLAC/MP3)"]
    end
```

Sources: [separate.py:68-457]()

## Input Processing

The pipeline begins with loading and preprocessing the input audio file. This stage handles format conversion, resampling if necessary, and preparing the audio data for the selected model architecture.

### Audio Loading

The system loads audio using librosa, supporting various input formats including WAV, MP3, and FLAC. Input audio is converted to a standardized format (typically stereo at 44.1kHz sample rate).

```mermaid
flowchart TD
    A["prepare_mix()"] --> B["librosa.load()"]
    B --> C["Convert to numpy array"]
    C --> D["Format as (channels, samples)"]
    D --> E["Handle pitch changes if needed"]
    E --> F["Normalized audio data ready for processing"]
```

Sources: [separate.py:497-498](), [lib_v5/spec_utils.py:83-92](), [lib_v5/spec_utils.py:94-108]()

## Separation Architecture Routing

The UVR system determines which separation architecture to use based on the selected model. Each architecture follows a different approach but shares common base functionality through the `SeperateAttributes` class.

### Architecture Selection Logic

```mermaid
classDiagram
    class SeperateAttributes {
        +initialize model settings
        +process audio
        +check_label_secondary_stem_runs()
        +running_inference_console_write()
        +write_audio()
        +pitch_fix()
    }
    
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateMDXC
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
    
    class SeperateMDX {
        +seperate()
        +initialize_model_settings()
        +demix()
        +run_model()
    }
    
    class SeperateMDXC {
        +seperate()
        +demix()
    }
    
    class SeperateVR {
        +seperate()
        +inference()
        +process_map()
    }
    
    class SeperateDemucs {
        +seperate()
        +run_demucs()
        +run_model()
    }
```

Sources: [separate.py:68-187](), [separate.py:472-625](), [separate.py:639-733]()

## Core Processing Methods

Each separation architecture employs different techniques for isolating vocals and instruments.

### MDX-Net Processing Pipeline

The MDX-Net approach uses a Convolutional TFC-TDF Network to separate audio components in the spectral domain.

```mermaid
flowchart TD
    A["Input Audio"] --> B["STFT Conversion"]
    B --> C["Initialize TFC-TDF Model"]
    C --> D["Process in Chunks"]
    
    subgraph "MDX Processing Loop"
        D --> E["Split into Batches"]
        E --> F["Apply Model (forward pass)"]
        F --> G["Apply Window if Needed"]
        G --> H["Accumulate Results"]
        H --> I["Process Next Chunk"]
    end
    
    I --> J["Combine Results"]
    J --> K["Apply Compensation"]
    K --> L["Optional Pitch Fixing"]
    L --> M["Optional Denoising"]
```

Sources: [separate.py:472-625](), [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:149-252]()

### STFT Processing

At the core of spectral-based separation is the Short-Time Fourier Transform (STFT), which converts time-domain audio signals to time-frequency representations:

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["STFT"]
    B --> C["Magnitude & Phase"]
    C --> D["Model Processing"]
    D --> E["Modified Spectrogram"]
    E --> F["Inverse STFT"]
    F --> G["Separated Audio"]
    
    subgraph "STFT Implementation"
        B1["window = hann_window"] --> B2["torch.stft()"]
        B2 --> B3["Reshape & Permute"]
    end
    
    subgraph "Inverse STFT Implementation"
        F1["Reshape"] --> F2["torch.istft()"]
        F2 --> F3["Reshape to (channels, samples)"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/spec_utils.py:252-282](), [lib_v5/spec_utils.py:284-307]()

## Model Application Process

The system applies the selected model to process audio data in an optimized way, utilizing GPU acceleration when available.

### Inference Process

```mermaid
flowchart TD
    A["Initialize Model"] --> B["Set Device (CPU/CUDA/MPS)"]
    B --> C["Prepare Audio Data"]
    C --> D["Process in Chunks"]
    
    subgraph "Processing Loop"
        D --> E["Extract Chunk"]
        E --> F["Apply Model"]
        F --> G["Store Results"]
        G --> H{"More Chunks?"}
        H -->|"Yes"| E
        H -->|"No"| I["Finalize Processing"]
    end
    
    I --> J["Apply Post-processing"]
    J --> K["Return Separated Sources"]
```

Sources: [separate.py:542-625](), [separate.py:483-494]()

## TFC-TDF Network Architecture

The TFC-TDF (Time-Frequency Convolutional Time-Delay Flow) architecture is a key component of the MDX-Net models:

```mermaid
flowchart TB
    subgraph "TFC_TDF_net"
        A["Input"] --> B["STFT"]
        B --> C["First Conv"]
        
        subgraph "Encoder Blocks"
            C --> D["TFC_TDF Block 1"]
            D --> E["Downscale"]
            E --> F["TFC_TDF Block 2"]
            F --> G["Downscale"]
            G --> H["..."]
        end
        
        H --> I["Bottleneck TFC_TDF"]
        
        subgraph "Decoder Blocks"
            I --> J["Upscale"]
            J --> K["TFC_TDF Block n"]
            K --> L["Upscale"]
            L --> M["TFC_TDF Block n-1"]
            M --> N["..."]
        end
        
        N --> O["Final Conv"]
        O --> P["Inverse STFT"]
        P --> Q["Output"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:149-252](), [lib_v5/tfc_tdf_v3.py:108-146]()

## Post-Processing Capabilities

After the initial separation, the system offers several post-processing options to enhance results.

### Secondary Model Processing

The system can apply a secondary model to refine the separation results:

```mermaid
flowchart LR
    A["Primary Separation"] --> B{"Secondary Model Enabled?"}
    B -->|"No"| D["Final Result"]
    B -->|"Yes"| C["Apply Secondary Model"]
    C --> E["Scale and Combine Results"]
    E --> D
```

Sources: [separate.py:372-378](), [separate.py:507-508]()

### Vocal Splitting

The system can split vocals into lead and backing components:

```mermaid
flowchart TD
    A["Vocal Stem"] --> B{"Vocal Split Enabled?"}
    B -->|"No"| E["Final Vocal Output"]
    B -->|"Yes"| C["Process with Vocal Split Model"]
    C --> D["Lead Vocals & Backing Vocals"]
    D --> E
```

Sources: [separate.py:345-370](), [separate.py:429-452]()

## Output Generation

The final stage of the pipeline handles formatting and saving the processed audio.

### Audio Output Process

```mermaid
flowchart TD
    A["Separated Sources"] --> B["Normalize Audio"]
    B --> C{"Output Format Selection"}
    C -->|"WAV"| D["Save as WAV"]
    C -->|"FLAC"| E["Save as FLAC"]
    C -->|"MP3"| F["Save as MP3"]
    
    D & E & F --> G["Optional Deverb Processing"]
    G --> H["Final Output Files"]
```

Sources: [separate.py:386-457](), [lib_v5/spec_utils.py:83-92]()

## Data Flow Diagram

The following diagram illustrates the complete data flow through the UVR audio processing pipeline:

```mermaid
flowchart LR
    A["Audio File"] --> B["prepare_mix()"]
    B --> C["Model Selection"]
    
    subgraph "Model-specific Processing"
        C --> D1["SeperateMDX.seperate()"]
        C --> D2["SeperateMDXC.seperate()"]
        C --> D3["SeperateVR.seperate()"]
        C --> D4["SeperateDemucs.seperate()"]
    end
    
    D1 & D2 & D3 & D4 --> E["primary_source/secondary_source"]
    
    E --> F["process_secondary_stem()"]
    F --> G["final_process()"]
    G --> H["write_audio()"]
    
    H --> I1["vocals.wav"]
    H --> I2["instrumental.wav"]
    H --> I3["Optional split stems"]
    
    J["Secondary Model"] -.-> F
    K["Vocal Split Model"] -.-> H
```

Sources: [separate.py:472-532](), [separate.py:639-732](), [separate.py:380-383](), [separate.py:386-457]()

## Key Classes and Functions Reference

The following table summarizes the key components of the audio processing pipeline:

| Component | Purpose | Location |
|-----------|---------|----------|
| `SeperateAttributes` | Base class with shared attributes for all separation methods | [separate.py:68-187]() |
| `SeperateMDX` | Implementation for MDX-Net models | [separate.py:472-625]() |
| `SeperateMDXC` | Implementation for MDX-Net C models | [separate.py:639-733]() |
| `STFT` | Short-Time Fourier Transform implementation | [lib_v5/tfc_tdf_v3.py:5-53]() |
| `TFC_TDF_net` | Neural network architecture for MDX models | [lib_v5/tfc_tdf_v3.py:149-252]() |
| `process_secondary_stem` | Processes audio with secondary model | [separate.py:372-378]() |
| `final_process` | Handles final processing and audio writing | [separate.py:380-383]() |
| `write_audio` | Saves audio to file with various formats | [separate.py:386-457]() |
| `normalize` | Normalizes audio to prevent clipping | [lib_v5/spec_utils.py:83-92]() |

Sources: [separate.py](), [lib_v5/tfc_tdf_v3.py](), [lib_v5/spec_utils.py]()

---

