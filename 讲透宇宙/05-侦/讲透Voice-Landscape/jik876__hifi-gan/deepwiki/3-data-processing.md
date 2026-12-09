<!-- source: DeepWiki mcp.deepwiki.com · repo jik876/hifi-gan · page 3 Data Processing · fetched 2026-12-09 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [meldataset.py](meldataset.py)

</details>



This page details how HiFi-GAN handles audio data throughout its pipeline, from loading and preprocessing raw audio files to generating the mel-spectrograms used for training and inference. It covers the key data transformation steps, caching mechanisms, and dataset management strategies that enable efficient model training.

For information about how these processed data are used in the model architecture, see [Model Architecture](#2). For specific details about mel-spectrogram generation algorithms, see [Mel Spectrogram Generation](#3.1).

## Audio Data Flow

The following diagram illustrates the overall data processing flow in HiFi-GAN:

```mermaid
flowchart TD
    A["Raw Audio Files (.wav)"] --> B["load_wav()"]
    B --> C["Audio Normalization"]
    C --> D["Mel-Spectrogram Generation"]
    
    subgraph "Training Path"
        D --> E["MelDataset"]
        E --> F["Audio Segmentation"]
        F --> G["Data Batching"]
        G --> H["Training Loop"]
    end
    
    subgraph "Inference Path"
        D --> I["Full Audio Processing"]
        I --> J["Generator Input"]
        
        K["Pre-generated Mel-Spectrograms"] --> J
        J --> L["Audio Synthesis"]
    end
```

Sources: [meldataset.py:14-16](), [meldataset.py:49-72](), [meldataset.py:86-168]()

## Audio Loading and Normalization

The first step in the data processing pipeline is loading and normalizing the audio files:

```mermaid
flowchart LR
    A["Audio File (.wav)"] --> B["load_wav()"]
    B --> |"data, sampling_rate"| C["Normalization"]
    C --> |"audio / MAX_WAV_VALUE"| D["Base Normalization"]
    D --> |"Optional"| E["Additional Normalization"]
    E --> |"normalize(audio) * 0.95"| F["Normalized Audio"]
    D --> |"Fine-tuning mode"| F
```

Sources: [meldataset.py:14-16](), [meldataset.py:114-121]()

Audio loading and normalization involves:

1. Reading the WAV file using SciPy's `read` function, which returns the data and sampling rate
2. Dividing by `MAX_WAV_VALUE` (32768.0) to normalize to [-1, 1] range
3. During regular training (not fine-tuning), applying additional normalization with a 0.95 scaling factor
4. Converting to a PyTorch tensor for subsequent processing
5. Verifying the sampling rate matches the expected value (typically 22050 Hz)

## Mel-Spectrogram Generation

Mel-spectrograms provide a frequency representation of audio that approximates human auditory perception. The conversion process involves:

```mermaid
flowchart TD
    A["Normalized Audio"] --> B["Pad Audio Signal"]
    B --> C["Apply Hann Window"]
    C --> D["Short-Time Fourier Transform (STFT)"]
    D --> E["Calculate Magnitude Spectrum"]
    E --> F["Apply Mel Filterbank"]
    F --> G["Dynamic Range Compression"]
    G --> H["Normalized Mel-Spectrogram"]
```

Sources: [meldataset.py:49-72]()

The key parameters controlling mel-spectrogram generation are:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| n_fft | FFT size | 1024 |
| num_mels | Number of mel bands | 80 |
| sampling_rate | Audio sampling rate | 22050 Hz |
| hop_size | Hop length between frames | 256 |
| win_size | Window size for STFT | 1024 |
| fmin | Minimum frequency | 0 Hz |
| fmax | Maximum frequency | 8000 Hz |

The dynamic range compression applies a logarithmic scaling to the mel-spectrogram magnitudes, which helps emphasize quieter parts of the audio signal:

```python
def dynamic_range_compression(x, C=1, clip_val=1e-5):
    return np.log(np.clip(x, a_min=clip_val, a_max=None) * C)
```

Sources: [meldataset.py:19-21]()

## Dataset Management

The `MelDataset` class is responsible for loading, processing, and delivering audio samples during training:

```mermaid
classDiagram
    class "MelDataset" {
        +audio_files: list
        +segment_size: int
        +sampling_rate: int
        +n_fft: int
        +num_mels: int
        +hop_size: int
        +win_size: int
        +fmin/fmax: float
        +cached_wav: array
        +n_cache_reuse: int
        +fine_tuning: bool
        +__getitem__(index)
        +__len__()
    }
```

Sources: [meldataset.py:86-168]()

The `MelDataset` integrates several key functionalities:

1. **Audio file management**: Maintains a list of audio files and can optionally shuffle them
2. **Audio caching**: Implements a caching mechanism to reduce disk I/O by reusing loaded audio files
3. **Segmentation**: Handles fixed-size segmentation of audio for consistent batch dimensions
4. **Mel-spectrogram generation**: Creates mel-spectrograms either on-the-fly or loads pre-computed ones
5. **Fine-tuning support**: Special mode for working with pre-generated mel-spectrograms

## Audio Segmentation Strategy

For training, HiFi-GAN segments audio files to create fixed-size inputs, which is crucial for efficient batching:

```mermaid
flowchart TD
    A["Audio File"] --> B{"Is audio length >= segment_size?"}
    B -->|"Yes"| C["Select Random Segment"]
    B -->|"No"| D["Pad to segment_size"]
    C --> E["Fixed-size Audio Segment"]
    D --> E
    E --> F["Generate Mel-Spectrogram"]
```

Sources: [meldataset.py:131-138](), [meldataset.py:153-159]()

The segmentation process works differently depending on audio length:
- For long audio files: A random segment of length `segment_size` is extracted
- For short audio files: The audio is padded with zeros to reach `segment_size`

During fine-tuning, segmentation is applied to both pre-computed mel-spectrograms and corresponding audio to maintain alignment.

## Caching Mechanism

To improve efficiency, HiFi-GAN implements a smart caching strategy:

```mermaid
flowchart TD
    A["Request Sample Index"] --> B{"_cache_ref_count == 0?"}
    B -->|"Yes"| C["Load Audio File"]
    B -->|"No"| D["Use cached_wav"]
    C --> E["Store in cached_wav"]
    E --> F["Reset _cache_ref_count"]
    D --> G["Decrement _cache_ref_count"]
    F --> H["Process Audio"]
    G --> H
    H --> I["Return Sample"]
```

Sources: [meldataset.py:111-125]()

This caching mechanism:
1. Keeps the most recently loaded audio file in memory
2. Tracks usage through a reference counter (`_cache_ref_count`)
3. Reloads only when the counter reaches zero
4. Can be configured via the `n_cache_reuse` parameter to control how many times a file is reused

## Fine-Tuning Mode

HiFi-GAN provides a special data processing mode for fine-tuning with pre-generated mel-spectrograms:

```mermaid
flowchart LR
    A["Audio Files (.wav)"] --> C["MelDataset"]
    B["Pre-computed Mel-Spectrograms (.npy)"] --> C
    C --> D["Training Loop"]
```

Sources: [meldataset.py:142-159]()

In fine-tuning mode:
1. Mel-spectrograms are loaded from `.npy` files instead of being generated on-the-fly
2. Audio files are still loaded for computing the mel-loss during training
3. Segmentation is applied to both mel-spectrograms and audio to maintain alignment
4. This mode is particularly useful for adapting HiFi-GAN to work with different text-to-speech frontends like Tacotron2

## Data Flow in Training and Inference

During training, each data sample consists of four elements:

1. **Mel-spectrogram**: Input to the generator
2. **Audio**: Target for the generator to synthesize
3. **Filename**: For tracking and debugging
4. **Mel-loss**: Used for calculating the mel-spectrogram loss during training

For inference, there are two distinct paths:

1. **Inference from audio**: Audio files are loaded, converted to mel-spectrograms, and then fed to the generator
2. **End-to-end inference**: Pre-generated mel-spectrograms are directly loaded and fed to the generator

Sources: [meldataset.py:161-165](), [README.md:80-99]()

---

