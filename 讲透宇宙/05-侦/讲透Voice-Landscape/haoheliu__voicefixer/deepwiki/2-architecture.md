<!-- source: DeepWiki mcp.deepwiki.com · repo haoheliu/voicefixer · page 2 Architecture · fetched 2026-12-09 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [voicefixer/base.py](voicefixer/base.py)
- [voicefixer/restorer/model.py](voicefixer/restorer/model.py)
- [voicefixer/tools/mel_scale.py](voicefixer/tools/mel_scale.py)
- [voicefixer/vocoder/base.py](voicefixer/vocoder/base.py)

</details>



This document describes the high-level architecture of VoiceFixer, explaining how the different components work together to restore degraded audio. It focuses on the system's core modules, data flow, and processing pipeline. For information about installation and usage, see [Installation & Setup](#1.1).

## System Architecture Overview

VoiceFixer is designed with a modular architecture that separates audio analysis (degradation assessment and restoration) from synthesis (vocoding). This separation allows each component to be optimized independently while maintaining a cohesive workflow.

```mermaid
graph TD
    subgraph "VoiceFixer System"
        input["Input Audio"] --> vf["VoiceFixer Class"]
        
        subgraph "Analysis Module"
            vf --> sp["Spectrogram Conversion"]
            sp --> mel["Mel Spectrogram Transformation"]
            mel --> gen["Generator (Restoration)"]
        end
        
        subgraph "Synthesis Module"
            gen --> voc["Vocoder"]
        end
        
        voc --> output["Restored Audio"]
    end
    
    subgraph "Processing Modes"
        mode0["Mode 0: Original Model"]
        mode1["Mode 1: With Preprocessing"]
        mode2["Mode 2: Train Mode"]
        
        vf --- mode0
        vf --- mode1
        vf --- mode2
    end
```

The architecture consists of two main modules:
1. **Analysis Module**: Converts input audio to spectrogram representations and applies neural network-based restoration.
2. **Synthesis Module**: Transforms the restored representations back to audio waveforms.

Sources: [voicefixer/base.py:10-146](), [voicefixer/restorer/model.py:123-406](), [voicefixer/vocoder/base.py:10-57]()

## Core Components

VoiceFixer's architecture is built around several key components that handle different aspects of the audio restoration process:

```mermaid
classDiagram
    class VoiceFixer {
        +restore(input, output, cuda, mode, your_vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, your_vocoder_func)
        -_pre(model, input, cuda)
        -_load_wav(path, sample_rate, threshold)
        +remove_higher_frequency(wav, ratio)
    }
    
    class FDomainHelper {
        +wav_to_spectrogram_phase(input)
        +complex_spectrogram(input, eps)
        +spectrogram(input, eps)
    }
    
    class MelScale {
        +forward(specgram)
    }
    
    class Generator {
        +forward(sp, mel_orig)
        +denoiser
        +unet
    }
    
    class Vocoder {
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
        -_load_pretrain(pth)
        +sample_rate
    }
    
    VoiceFixer --> FDomainHelper : uses
    VoiceFixer --> MelScale : uses
    VoiceFixer --> Generator : contains
    VoiceFixer --> Vocoder : uses
```

### 1. VoiceFixer Class
The main entry point for audio restoration. It coordinates the flow between components and provides the public API for restoring audio files.

Key methods:
- `restore()`: Restores audio from a file
- `restore_inmem()`: Restores audio from memory
- `remove_higher_frequency()`: Used in preprocessing (mode 1)

### 2. FDomainHelper
Handles conversion between time-domain (waveform) and frequency-domain (spectrogram) representations.

### 3. MelScale
Converts linear-scale spectrograms to mel-scale spectrograms, which better represent human auditory perception.

### 4. Generator
The neural network responsible for the actual restoration process. It has two main components:
- `denoiser`: A sequence of neural network layers that clean the audio representation
- `unet`: A U-Net architecture that enhances the audio details

### 5. Vocoder
Converts mel spectrograms back to time-domain audio waveforms.

Sources: [voicefixer/base.py:10-146](), [voicefixer/restorer/model.py:65-113](), [voicefixer/vocoder/base.py:10-78](), [voicefixer/tools/mel_scale.py:9-79]()

## Audio Processing Pipeline

The VoiceFixer audio processing pipeline transforms degraded audio through several stages to produce high-quality output:

```mermaid
flowchart LR
    A["Input Audio Waveform"] --> B["Split into Segments"]
    B --> C["Mode-specific Preprocessing"]
    
    subgraph "Analysis Module"
        C --> D["STFT\n(Short-Time Fourier Transform)"]
        D --> E["Linear Spectrogram"]
        E --> F["Mel Spectrogram"]
        F --> G["Neural Restoration\n(Generator)"]
    end
    
    subgraph "Synthesis Module"
        G --> H["Enhanced Mel Spectrogram"]
        H --> I["Neural Vocoder"]
    end
    
    I --> J["Restored Audio Segments"]
    J --> K["Merge Segments"]
    K --> L["Output Audio Waveform"]
```

### Detailed Pipeline Steps:

1. **Input Segmentation**:
   - Long audio files are split into 30-second segments for efficient processing.

2. **Mode-specific Preprocessing**:
   - If using mode 1, higher frequencies are removed using the `remove_higher_frequency()` method.

3. **Spectrogram Conversion**:
   - The `FDomainHelper` converts audio to a spectrogram using Short-Time Fourier Transform (STFT).

4. **Mel Transformation**:
   - The linear spectrogram is converted to a mel spectrogram using the `MelScale` class.

5. **Neural Restoration**:
   - The `Generator` model processes the mel spectrogram to remove degradation.
   - First, the denoiser cleans the representation.
   - Then, the UNet enhances the details.

6. **Vocoding**:
   - The enhanced mel spectrogram is converted back to audio using the neural vocoder.

7. **Segment Merging**:
   - The processed segments are combined into the final output.

Sources: [voicefixer/base.py:106-146](), [voicefixer/restorer/model.py:390-405](), [voicefixer/vocoder/base.py:42-57]()

## Processing Modes

VoiceFixer offers three processing modes to handle different types of audio degradation:

| Mode | Description | Implementation |
|------|-------------|----------------|
| Mode 0 | Original Model | Uses the base restoration pipeline without special preprocessing |
| Mode 1 | Add Preprocessing | Applies `remove_higher_frequency()` to filter out high-frequency content before restoration |
| Mode 2 | Train Mode | Puts the model in training mode, which can sometimes work better on severely degraded speech |

```mermaid
flowchart TB
    A["Input Audio"] --> B{"Select Mode"}
    
    B -->|"Mode 0"| C["Standard Processing"]
    B -->|"Mode 1"| D["Remove Higher Frequencies\nThen Process"]
    B -->|"Mode 2"| E["Use Training Mode\nFor Processing"]
    
    C --> F["Neural Restoration"]
    D --> F
    E --> F
    
    F --> G["Vocoder Synthesis"]
    G --> H["Restored Audio"]
```

The processing mode is selected when calling the `restore()` or `restore_inmem()` methods:

- **Mode 0**: Best for general purpose restoration
- **Mode 1**: Useful when high frequencies are particularly noisy
- **Mode 2**: Can provide better results for extremely degraded speech

Sources: [voicefixer/base.py:106-145](), [README.md:43-50]()

## Model Loading and Management

VoiceFixer automatically manages model weights, downloading them when needed and storing them in the user's cache directory:

```mermaid
flowchart LR
    A["VoiceFixer\nInitialization"] --> B{"Check for\nModel Weights"}
    
    B -->|"Not Found"| C["Download from\nRemote Source"]
    B -->|"Found"| D["Load from Cache"]
    
    C --> E["Store in\n~/.cache/voicefixer/"]
    D --> F["Initialize Models"]
    E --> F
    
    subgraph "Cache Locations"
        G["Analysis Module:\n~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt"]
        H["Synthesis Module:\n~/.cache/voicefixer/synthesis_module/44100/model.ckpt-1490000_trimed.pt"]
    end
    
    F --- G
    F --- H
```

The system uses two main model files:
- **Analysis Module**: Located at `~/.cache/voicefixer/analysis_module/checkpoints/vf.ckpt`
- **Synthesis Module**: Located at `~/.cache/voicefixer/synthesis_module/44100/model.ckpt-1490000_trimed.pt`

If the models aren't found locally, the system will attempt to download them automatically.

Sources: [voicefixer/base.py:12-22](), [voicefixer/vocoder/base.py:15-19]()

## Customization and Extension Points

VoiceFixer allows for customization through several extension points:

### 1. Custom Vocoder

Users can provide their own vocoder implementation through the `your_vocoder_func` parameter:

```python
def custom_vocoder(mel):
    """
    Process a mel spectrogram and return audio waveform
    :param mel: [batchsize, 1, t-steps, n_mel]
    :return: [batchsize, 1, samples]
    """
    # Custom vocoder implementation
    return waveform

voicefixer.restore(input="input.wav", 
                  output="output.wav", 
                  mode=0, 
                  your_vocoder_func=custom_vocoder)
```

### 2. CUDA Acceleration

All main processing methods accept a `cuda` parameter to enable GPU acceleration:

```python
voicefixer.restore(input="input.wav", output="output.wav", cuda=True)
```

Sources: [voicefixer/base.py:107-139](), [voicefixer/base.py:141-146](), [README.md:230-255]()

## Integration with Interfaces

The architecture is designed to be accessible through multiple interfaces:

```mermaid
flowchart LR
    subgraph "Interfaces"
        A["Command Line Interface\nvoicefixer --infile input.wav"]
        B["Python API\nVoiceFixer().restore(...)"]
        C["Streamlit Web UI\nstreamlit run test/streamlit.py"]
        D["Docker Container"]
    end
    
    subgraph "Core Architecture"
        E["VoiceFixer Class"]
        F["Restorer Module"]
        G["Vocoder Module"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
```

Each interface ultimately utilizes the same core architecture to process audio, ensuring consistent results regardless of how the system is accessed.

Sources: [README.md:52-228]()

## Technical Specifications

The VoiceFixer system is configured to work with the following audio specifications:

| Parameter | Value |
|-----------|-------|
| Sample Rate | 44.1 kHz |
| Mel Bins | 128 |
| Window Size | 2048 |
| Hop Size | 441 |
| Processing Segments | 30 seconds |

The selection of these parameters enables high-quality restoration while maintaining computational efficiency.

Sources: [voicefixer/restorer/model.py:142-157](), [voicefixer/base.py:117-118]()

---

