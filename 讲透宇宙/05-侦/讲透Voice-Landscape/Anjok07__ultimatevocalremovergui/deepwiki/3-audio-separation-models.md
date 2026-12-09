<!-- source: DeepWiki mcp.deepwiki.com · repo Anjok07/ultimatevocalremovergui · page 3 Audio Separation Models · fetched 2026-12-09 -->

# Audio Separation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__version__.py](__version__.py)
- [demucs/apply.py](demucs/apply.py)
- [demucs/demucs.py](demucs/demucs.py)
- [demucs/filtering.py](demucs/filtering.py)
- [demucs/hdemucs.py](demucs/hdemucs.py)
- [demucs/htdemucs.py](demucs/htdemucs.py)
- [demucs/repo.py](demucs/repo.py)
- [demucs/spec.py](demucs/spec.py)
- [demucs/states.py](demucs/states.py)
- [lib_v5/mdxnet.py](lib_v5/mdxnet.py)
- [lib_v5/mixer.ckpt](lib_v5/mixer.ckpt)
- [lib_v5/modules.py](lib_v5/modules.py)
- [lib_v5/spec_utils.py](lib_v5/spec_utils.py)
- [lib_v5/tfc_tdf_v3.py](lib_v5/tfc_tdf_v3.py)
- [lib_v5/vr_network/model_param_init.py](lib_v5/vr_network/model_param_init.py)
- [lib_v5/vr_network/modelparams/4band_v3_sn.json](lib_v5/vr_network/modelparams/4band_v3_sn.json)
- [lib_v5/vr_network/nets.py](lib_v5/vr_network/nets.py)
- [lib_v5/vr_network/nets_new.py](lib_v5/vr_network/nets_new.py)
- [separate.py](separate.py)

</details>



This page provides a comprehensive overview of the audio separation model architectures used in Ultimate Vocal Remover GUI (UVR). It focuses on the technical implementation details, internal structure, and characteristics of each model type that powers the source separation capabilities of UVR. For information about how to use these models through the UI, see [Configuration Options](#2.2).

## Model Architecture Overview

UVR incorporates three main families of audio source separation models, each with distinctive approaches to the separation problem:

```mermaid
graph TD
    A["Audio Separation Models"] --> B["VR Architecture"]
    A --> C["MDX-Net"]
    A --> D["Demucs"]
    
    C --> C1["Standard MDX-Net"]
    C --> C2["MDX-Net C"]
    
    D --> D1["Standard Demucs"]
    D --> D2["HDemucs (Hybrid)"]
    D --> D3["HTDemucs (Hybrid Transformer)"]
    
    B --> B1["CascadedASPPNet"]
    
    subgraph "Time-Frequency Domain"
        B1
        C1
        C2
    end
    
    subgraph "Waveform Domain / Hybrid"
        D1
        D2
        D3
    end
```

Sources: [separate.py:68-182](), [lib_v5/vr_network/nets.py:7-47](), [demucs/hdemucs.py:334-584](), [demucs/htdemucs.py:27-419](), [lib_v5/mdxnet.py:8-32]()

## Core Implementation Structure

The separation process in UVR is handled by specialized classes for each model type, derived from a common base class:

```mermaid
classDiagram
    class SeperateAttributes {
        +process_data: dict
        +model_path: str
        +process_method: str
        +is_gpu_conversion: bool
        +audio_file: str
        +export_path: str
        +start_inference_console_write()
        +running_inference_console_write()
        +pitch_fix()
        +check_label_secondary_stem_runs()
        +write_audio()
        +final_process()
    }
    
    SeperateAttributes <|-- SeperateMDX
    SeperateAttributes <|-- SeperateMDXC
    SeperateAttributes <|-- SeperateVR
    SeperateAttributes <|-- SeperateDemucs
    
    class SeperateMDX {
        +seperate()
        +demix()
        +run_model()
        +initialize_model_settings()
    }
    
    class SeperateMDXC {
        +seperate()
        +demix()
    }
    
    class SeperateVR {
        +seperate()
        +demix()
    }
    
    class SeperateDemucs {
        +seperate()
        +demix()
    }
```

Sources: [separate.py:68-182](), [separate.py:472-637](), [separate.py:639-732]()

## VR Architecture

The VR Architecture (Vocal Remover Architecture) is a spectrogram-based approach that processes audio in the time-frequency domain.

### Structure and Components

The VR Architecture uses a cascaded structure with multiple sub-networks:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Split["Split into Bands"]
    Split --> LowBand["Low Band Network"]
    Split --> HighBand["High Band Network"]
    
    LowBand --> Aux1["Auxiliary Output 1"]
    HighBand --> Aux1
    
    Input --> Bridge1["Bridge Connection"]
    Aux1 --> Bridge1
    Bridge1 --> FullBand1["Full Band Network"]
    
    FullBand1 --> Aux2["Auxiliary Output 2"]
    
    Input --> Bridge2["Bridge Connection"]
    Aux1 --> Bridge2
    Aux2 --> Bridge2
    Bridge2 --> FullBand2["Final Full Band Network"]
    
    FullBand2 --> Sigmoid["Sigmoid Activation"]
    Sigmoid --> Mask["Separation Mask"]
    
    Mask --> Output["Separated Audio"]
    
    subgraph "BaseNet Components"
        BaseNet["BaseNet Structure"] --> Enc["Encoders (5 layers)"]
        BaseNet --> ASPP["ASPP Module"]
        BaseNet --> Dec["Decoders (4 layers)"]
        BaseNet --> LSTM["LSTM Module"]
    end
```

Sources: [lib_v5/vr_network/nets.py:7-47](), [lib_v5/vr_network/nets.py:99-158](), [lib_v5/vr_network/nets_new.py:7-39](), [lib_v5/vr_network/nets_new.py:41-126]()

### Key Features

- Uses Atrous Spatial Pyramid Pooling (ASPP) for multi-scale context gathering
- Cascaded structure with low-band and high-band specific processing paths
- Multiple auxiliary outputs for improved optimization during training
- Designed specifically for spectrogram-based vocal separation
- Parameters loaded from JSON configuration files

### Implementation Details

The VR architecture is implemented in the `lib_v5/vr_network` directory and includes several key components:

1. **Model Parameters**: Loaded from JSON configuration files that define processing bands
   ```json
   {
      "n_bins": 672,
      "unstable_bins": 8,
      "stable_bins": 530,
      "band": {
         "1": {
            "sr": 7350,
            "hl": 80,
            "n_fft": 640,
            "crop_start": 0,
            "crop_stop": 85,
            "lpf_start": 25,
            "lpf_stop": 53
         },
         // Additional bands...
      }
   }
   ```

2. **CascadedASPPNet**: The main model architecture that splits processing into bands
3. **BaseASPPNet**: The fundamental building block used in different stages of processing

The architecture uses a multi-band approach where the audio spectrum is divided into bands that are processed separately and then recombined.

Sources: [lib_v5/vr_network/model_param_init.py:1-31](), [lib_v5/vr_network/modelparams/4band_v3_sn.json:1-54](), [lib_v5/vr_network/nets.py:7-158]()

## MDX-Net Models

MDX-Net is a family of models based on the TFC-TDF (Time-Frequency Channel - Time-Domain Frequency) architecture.

### Structure and Components

```mermaid
flowchart TD
    Input["Input Audio STFT"] --> FirstConv["First Conv (1x1)"]
    FirstConv --> EncoderBlocks["Encoder Blocks"]
    
    subgraph "Encoder Path"
        EncoderBlocks --> TFC_TDF1["TFC-TDF Block"]
        TFC_TDF1 --> Downscale1["Downscale"]
        Downscale1 --> TFC_TDF2["TFC-TDF Block"]
        TFC_TDF2 --> Downscale2["Downscale"]
    end
    
    Downscale2 --> Bottleneck["Bottleneck TFC-TDF Block"]
    
    subgraph "Decoder Path"
        Bottleneck --> Upscale1["Upscale"]
        Upscale1 --> Concat1["Concat with Skip Connection"]
        Concat1 --> TFC_TDF3["TFC-TDF Block"]
        TFC_TDF3 --> Upscale2["Upscale"]
        Upscale2 --> Concat2["Concat with Skip Connection"]
        Concat2 --> TFC_TDF4["TFC-TDF Block"]
    end
    
    TFC_TDF4 --> FinalConv["Final Conv (1x1)"]
    FinalConv --> Output["Separated Audio STFT"]
    
    subgraph "TFC-TDF Block Structure"
        TFC["Time-Frequency Convolution"] --> TDF["Time-Domain Frequency"]
        TDF --> Res["Residual Connection"]
    end
```

Sources: [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:108-146](), [lib_v5/tfc_tdf_v3.py:149-251](), [lib_v5/mdxnet.py:30-96]()

### Key Features

- **TFC (Time-Frequency Convolution)**: Applies 2D convolutions to capture both time and frequency patterns
- **TDF (Time-Domain Frequency)**: Processes each frequency band individually through a dense bottleneck
- **Skip Connections**: Uses skip connections between encoder and decoder stages
- **Two Variants**:
  - **Standard MDX-Net**: Works on fixed size spectrograms
  - **MDX-Net C**: A newer variant with configurable parameters for multiple source separation

### Implementation Details

MDX-Net is implemented through several key components:

1. **STFT Class**: Handles conversion between time and time-frequency domains
   ```python
   class STFT:
       def __init__(self, n_fft, hop_length, dim_f, device):
           self.n_fft = n_fft
           self.hop_length = hop_length
           self.window = torch.hann_window(window_length=self.n_fft, periodic=True)
           self.dim_f = dim_f
           self.device = device
   ```

2. **TFC_TDF Block**: The core processing unit combining time-frequency convolutions and time-domain frequency processing
   ```python
   class TFC_TDF(nn.Module):
       def __init__(self, in_c, c, l, f, bn, norm, act):
           # Initialize layers
           # ...
       
       def forward(self, x):
           # Process through TFC and TDF components
           # ...
   ```

3. **TFC_TDF_net**: The complete network architecture
   ```python
   class TFC_TDF_net(nn.Module):
       def __init__(self, config, device):
           # Initialize encoder, bottleneck and decoder blocks
           # ...
       
       def forward(self, x):
           # Process audio through the network
           # ...
   ```

The MDX-Net process in UVR includes:
1. Converting the input audio to the time-frequency domain using STFT
2. Processing through the TFC-TDF network
3. Converting back to the time domain using inverse STFT

Sources: [lib_v5/tfc_tdf_v3.py:5-53](), [lib_v5/tfc_tdf_v3.py:108-146](), [lib_v5/tfc_tdf_v3.py:149-251](), [separate.py:472-637](), [separate.py:639-732]()

## Demucs Models

Demucs is a family of models that primarily operate in the waveform domain, with hybrid variants that combine waveform and spectrogram processing.

### Structure and Components

```mermaid
flowchart TD
    Input["Input Audio"] --> Branch{"Model Type"}
    
    Branch -->|"Standard Demucs"| Encoder1["Waveform Encoder"]
    Branch -->|"HDemucs/HTDemucs"| Split["Split Processing"]
    
    Split --> FreqEncoder["Frequency Encoder"]
    Split --> TimeEncoder["Time Encoder"]
    
    FreqEncoder --> FreqBottleneck["Frequency Bottleneck"]
    TimeEncoder --> TimeBottleneck["Time Bottleneck"]
    
    FreqBottleneck --> Merge["Merge Features"]
    TimeBottleneck --> Merge
    
    Merge -->|"HTDemucs Only"| Transformer["Cross Transformer"]
    
    Merge -->|"HDemucs"| Split2["Split Decoding"]
    Transformer -->|"HTDemucs"| Split2
    
    Split2 --> FreqDecoder["Frequency Decoder"]
    Split2 --> TimeDecoder["Time Decoder"]
    
    FreqDecoder --> Combine["Combine Outputs"]
    TimeDecoder --> Combine
    
    Encoder1 --> Bottleneck1["Bottleneck"]
    Bottleneck1 --> Decoder1["Waveform Decoder"]
    
    Decoder1 --> Output1["Separated Audio"]
    Combine --> Output2["Separated Audio"]
    
    subgraph "Encoder/Decoder Structure"
        EncBlock["Conv + Activation + Pooling/Upsample"]
        EncBlock --> DConv["DConv Residual Branch"]
    end
```

Sources: [demucs/demucs.py:231-533](), [demucs/hdemucs.py:334-584](), [demucs/htdemucs.py:27-419](), [demucs/apply.py:73-272]()

### Key Features

Demucs comes in several variants:

1. **Standard Demucs**:
   - Operates directly in the waveform domain
   - Uses convolutional encoders and decoders with skip connections
   - Includes residual DConv (Dilated Convolution) branches

2. **HDemucs (Hybrid Demucs)**:
   - Processes audio in both frequency and time domains
   - Includes frequency-domain processing for better harmonic separation
   - Combines time-domain processing for transient handling

3. **HTDemucs (Hybrid Transformer Demucs)**:
   - Extends HDemucs with a transformer architecture
   - Adds cross-attention between frequency and time branches
   - Improves separation quality through attention mechanisms

### Implementation Details

The Demucs family implementation includes several key components:

1. **Encoder/Decoder Layers**: Process audio with increasing/decreasing number of channels
   ```python
   class HEncLayer(nn.Module):
       def __init__(self, chin, chout, kernel_size=8, stride=4, norm_groups=1, 
                    empty=False, freq=True, dconv=True, norm=True, context=0, 
                    dconv_kw={}, pad=True, rewrite=True):
           # Initialize convolution, normalization, and optional DConv branch
           # ...
   
   class HDecLayer(nn.Module):
       def __init__(self, chin, chout, last=False, kernel_size=8, stride=4, 
                    norm_groups=1, empty=False, freq=True, dconv=True, 
                    norm=True, context=1, dconv_kw={}, pad=True, 
                    context_freq=True, rewrite=True):
           # Initialize transpose convolution and related components
           # ...
   ```

2. **DConv Residual Branch**: Enhances model capacity through dilated convolutions
   ```python
   class DConv(nn.Module):
       def __init__(self, channels: int, compress: float = 4, depth: int = 2, 
                    init: float = 1e-4, norm=True, attn=False, heads=4, 
                    ndecay=4, lstm=False, gelu=True, kernel=3, dilate=True):
           # Initialize dilated convolution layers with optional attention and LSTM
           # ...
   ```

3. **Transformer Components** (in HTDemucs):
   ```python
   class CrossTransformerEncoder:
       # Transformer implementation for cross-attention between branches
       # ...
   ```

4. **Apply Module**: Handles model inference with chunking and overlap
   ```python
   def apply_model(model, mix, shifts=1, split=True, overlap=0.25, 
                  transition_power=1., static_shifts=1, set_progress_bar=None, 
                  device=None, progress=False, num_workers=0, pool=None):
       # Apply model with overlap-add and optional time shifts
       # ...
   ```

The Demucs separation process includes:
1. Optional resampling of the input audio
2. Encoding through time and/or frequency branches
3. Processing through bottleneck or transformer components
4. Decoding back to the time domain
5. Optional Wiener filtering for multichannel audio

Sources: [demucs/demucs.py:98-166](), [demucs/hdemucs.py:65-331](), [demucs/apply.py:73-272](), [demucs/filtering.py:336-502]()

## Model Selection and Pipeline

The UVR application handles model selection and configuration through a unified interface:

```mermaid
flowchart TD
    Audio["Input Audio File"] --> ModelSelect["Model Selection"]
    ModelSelect --> ArchitectureType{"Architecture Type"}
    
    ArchitectureType -->|"VR Architecture"| VRPath["SeperateVR"]
    ArchitectureType -->|"MDX-Net"| MDXPath["SeperateMDX"]
    ArchitectureType -->|"MDX-Net C"| MDXCPath["SeperateMDXC"]
    ArchitectureType -->|"Demucs"| DemucsPath["SeperateDemucs"]
    
    VRPath --> ProcessPipeline["Processing Pipeline"]
    MDXPath --> ProcessPipeline
    MDXCPath --> ProcessPipeline
    DemucsPath --> ProcessPipeline
    
    ProcessPipeline --> Primary["Primary Stem Extraction"]
    ProcessPipeline --> Secondary["Secondary Stem Extraction"]
    
    Primary --> PostProcess["Optional Post-Processing"]
    Secondary --> PostProcess
    
    PostProcess --> Output["Output Audio Files"]
    
    subgraph "Processing Pipeline Steps"
        Load["Load Model"]
        Preprocess["Preprocess Audio"]
        Apply["Apply Separation Model"]
        InvertStem["Generate Secondary Stem"]
        WriteAudio["Write Output Files"]
    end
```

Sources: [separate.py:68-182](), [separate.py:278-382](), [separate.py:383-457]()

### Common Processing Pipeline

Despite the different architectures, UVR implements a unified processing pipeline:

1. **Model Loading**: Each architecture loads model weights with architecture-specific code
2. **Audio Preprocessing**: Converting input audio to the format required by the model
3. **Model Inference**: Running the audio through the separation model
4. **Post-processing**: Optional steps like pitch shifting, secondary model application
5. **Output Generation**: Creating audio files for primary and secondary stems

### Model Parameters and Configuration

Each model architecture has specific parameters:

1. **VR Architecture**:
   - Window size (FFT parameters)
   - Band configurations from JSON files
   - High-end processing options
   - Aggressiveness setting

2. **MDX-Net**:
   - Segment size
   - Overlap amount
   - Dimension settings (F and T)
   - Batch size

3. **Demucs**:
   - Segment size for chunked processing
   - Shifts for time-invariance
   - Stem selection for multi-stem models
   - Overlap amount

### Model Ensemble

UVR supports model ensembling, allowing multiple models to be combined for improved separation quality:

```python
# Simplified ensemble process
estimates = 0
for sub_model, weight in zip(model.models, model.weights):
    out = apply_model(sub_model, mix, **kwargs)
    for k, inst_weight in enumerate(weight):
        out[:, k, :, :] *= inst_weight
        totals[k] += inst_weight
    estimates += out
```

Sources: [demucs/apply.py:29-72](), [demucs/apply.py:176-206](), [separate.py:68-182]()

## Comparison of Model Characteristics

| Feature | VR Architecture | MDX-Net | Demucs |
|---------|----------------|---------|--------|
| **Domain** | Time-Frequency | Time-Frequency | Waveform (Standard)<br>Hybrid (HDemucs/HTDemucs) |
| **Input Format** | Spectrogram | Spectrogram | Waveform or Spectrogram |
| **Architecture** | Cascaded ASPP Network | TFC-TDF Blocks | Convolutional Encoder-Decoder<br>with optional Transformer |
| **Skip Connections** | Yes | Yes | Yes |
| **Multi-band Processing** | Yes | No | Optional in Hybrid variants |
| **GPU Acceleration** | Yes | Yes | Yes |
| **Typical Use Cases** | Vocal Separation | General Source Separation | General Source Separation |
| **Stems Supported** | 2 (Primary/Secondary) | 2+ (Config dependent) | 2-4+ (Model dependent) |

Sources: [separate.py:68-182](), [lib_v5/vr_network/nets.py:7-158](), [lib_v5/tfc_tdf_v3.py:149-251](), [demucs/demucs.py:231-533](), [demucs/hdemucs.py:334-584]()

## Inference Process

The inference process in UVR follows these general steps:

1. **Load Model**: Based on user selection, the appropriate model architecture is loaded
2. **Prepare Input**: Audio is converted to the format required by the specific model
3. **Process in Chunks**: For long audio files, processing is done in overlapping chunks
4. **Combine Results**: Overlapping chunks are combined using fade-in/fade-out windows
5. **Generate Secondary Stem**: If needed, generate the second stem by subtracting from the mix
6. **Post-process**: Apply optional processing like pitch shifting, vocal deverbing, etc.
7. **Save Output**: Write the separated audio to files in the requested format

This workflow is implemented in the `seperate()` method of each model-specific class.

Sources: [separate.py:472-503](), [separate.py:639-669](), [demucs/apply.py:123-272]()

---

