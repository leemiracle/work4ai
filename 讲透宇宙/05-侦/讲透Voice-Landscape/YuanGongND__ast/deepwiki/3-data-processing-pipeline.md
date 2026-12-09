<!-- source: DeepWiki mcp.deepwiki.com · repo YuanGongND/ast · page 3 Data Processing Pipeline · fetched 2026-12-09 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/dataloader.py](src/dataloader.py)
- [src/get_norm_stats.py](src/get_norm_stats.py)

</details>



This page describes the data processing pipeline used in the Audio Spectrogram Transformer (AST) system. It covers how audio data is loaded, preprocessed, converted to spectrograms, augmented, and prepared for model training. For information about the model architecture itself, see [AST Model Architecture](#2).

## Pipeline Overview

The AST data processing pipeline transforms raw audio files into spectrograms with appropriate augmentations for effective model training. The pipeline is primarily implemented in the `AudiosetDataset` class in `dataloader.py`.

```mermaid
flowchart LR
    A["Audio Files (.wav)"] --> B["Data Loading"]
    B --> C["Feature Extraction\nMel Spectrogram"]
    C --> D["Data Augmentation"]
    D --> E["Normalization"]
    E --> F["Batching"]
    F --> G["AST Model Input"]
    
    subgraph "Data Augmentation"
        D1["SpecAugment\n(Freq/Time Masking)"]
        D2["Mixup"]
        D3["Noise Addition"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [src/dataloader.py](), [README.md:39-39]()

## Dataset Organization

The AST system uses JSON files to organize dataset information. These files contain metadata about the audio files and their corresponding labels.

```mermaid
classDiagram
    class "JSON Dataset File" {
        data: Array
    }
    
    class "Data Item" {
        wav: String
        labels: String
    }
    
    class "Label CSV File" {
        mid: String
        index: Integer
        display_name: String
    }
    
    "JSON Dataset File" --> "Data Item" : contains many
    "Data Item" --> "Label CSV File" : references labels in
```

The JSON file contains a list of data items, each with a path to a WAV file and a comma-separated list of label identifiers. The label identifiers are mapped to indices using a separate CSV file.

Sources: [src/dataloader.py:58-96]()

## Audio Loading and Feature Extraction

Audio files are loaded using `torchaudio` and converted to mel-frequency filter bank features (spectrograms) using Kaldi's implementation.

```mermaid
flowchart TD
    A["torchaudio.load(filename)"] --> B["Waveform Centering\nwaveform - waveform.mean()"]
    B --> C["Mel Spectrogram Extraction\ntorchaudio.compliance.kaldi.fbank()"]
    C --> D["Padding/Trimming\nto target_length"]
    D --> E["Transpose for Processing"]
```

Key parameters for feature extraction:
- Mel-frequency bins: 128 (configurable)
- Target length: 1024 frames (configurable, ~10.24 seconds with 10ms hop size)
- HTK compatibility: True
- Window type: Hanning
- No energy use
- No dithering

Sources: [src/dataloader.py:98-147]()

## Data Augmentation Techniques

The pipeline incorporates three main data augmentation techniques to improve model generalization:

### 1. SpecAugment

SpecAugment applies frequency masking and time masking to the spectrograms:

```mermaid
flowchart LR
    A["Input Spectrogram"] --> B["FrequencyMasking\ntorchaudio.transforms.FrequencyMasking"]
    B --> C["TimeMasking\ntorchaudio.transforms.TimeMasking"]
    C --> D["Augmented Spectrogram"]
```

- Frequency masking: Masks `freqm` frequency bins (default: 24 out of 128 bins)
- Time masking: Masks `timem` time frames (default: 192 out of 1024 frames, ~20%)

Sources: [src/dataloader.py:186-198]()

### 2. Mixup

Mixup combines two audio samples and their labels using a mixing coefficient sampled from a Beta distribution:

```mermaid
flowchart TD
    A["Sample 1 Waveform"] --> C["Mix Waveforms\nmix_lambda * waveform1 + (1-mix_lambda) * waveform2"]
    B["Sample 2 Waveform"] --> C
    C --> D["Mixed Waveform"]
    D --> E["Extract Spectrogram"]
    
    F["Sample 1 Labels"] --> H["Mix Labels\nmix_lambda * labels1 + (1-mix_lambda) * labels2"]
    G["Sample 2 Labels"] --> H
    H --> I["Mixed Labels"]
```

- Mix coefficient (λ): Sampled from Beta(10, 10) distribution, which concentrates values around 0.5
- Applied with probability controlled by the `mixup` parameter (default: 0.5)
- Handles different length waveforms through padding or cutting

Sources: [src/dataloader.py:104-127](), [src/dataloader.py:156-175]()

### 3. Noise Addition

Random noise can be added to the spectrograms:

```mermaid
flowchart LR
    A["Normalized Spectrogram"] --> B["Add Random Noise\nfbank + torch.rand() * np.random.rand() / 10"]
    B --> C["Random Roll\ntorch.roll(fbank, random_shift, 0)"]
    C --> D["Noise-Augmented Spectrogram"]
```

- Adds random noise scaled by a factor of up to 0.1
- Randomly shifts the spectrogram along the time dimension
- Applied conditionally based on the `noise` parameter

Sources: [src/dataloader.py:207-209]()

## Data Normalization

Spectrogram normalization is crucial for model training stability:

```mermaid
flowchart LR
    A["Raw Spectrogram"] --> B["Normalize\n(fbank - mean) / (std * 2)"]
    B --> C["Normalized Spectrogram"]
```

- Normalization parameters are dataset-specific
- Mean and standard deviation are precomputed using `get_norm_stats.py`
- For AudioSet, typical values are mean ≈ -4.27, std ≈ 4.57
- Can be skipped during normalization statistics computation using `skip_norm=True`

Sources: [src/dataloader.py:200-205](), [src/get_norm_stats.py]()

## AudiosetDataset Class Implementation

The `AudiosetDataset` class in `dataloader.py` implements PyTorch's `Dataset` interface and handles all data processing steps:

```mermaid
classDiagram
    class AudiosetDataset {
        +__init__(dataset_json_file, audio_conf, label_csv)
        +_wav2fbank(filename, filename2=None)
        +__getitem__(index)
        +__len__()
        -data: List
        -audio_conf: Dict
        -melbins: int
        -freqm: int
        -timem: int
        -mixup: float
        -norm_mean: float
        -norm_std: float
        -skip_norm: bool
        -noise: bool
        -index_dict: Dict
        -label_num: int
    }
```

Key functions:
- `__init__`: Initializes the dataset with configuration parameters
- `_wav2fbank`: Converts WAV files to mel-frequency bank features (spectrograms)
- `__getitem__`: Returns a processed sample (spectrogram, labels) with all augmentations applied
- `__len__`: Returns the number of samples in the dataset

Sources: [src/dataloader.py:57-217]()

## Complete Data Processing Flow

The following diagram illustrates the complete data processing flow from raw audio files to model input:

```mermaid
flowchart TD
    A["Audio Files (.wav)"] --> B["JSON Dataset\nFiles"]
    B --> C["AudiosetDataset\nInitialization"]
    C --> D["Dataloader\nBatching"]
    
    D --> |"For each batch"| E["Audio Loading"]
    E --> F["Mixup\n(if enabled)"]
    F --> G["Spectrogram\nExtraction"]
    G --> H["SpecAugment\n(if enabled)"]
    H --> I["Normalization"]
    I --> J["Noise Addition\n(if enabled)"]
    J --> K["Model Input\n[batch_size, time_frames, frequency_bins]"]
    
    L["Label CSV"] --> C
    M["Audio Configuration"] --> C
```

The final output of the pipeline is a batch of spectrograms with shape `[batch_size, time_frames, frequency_bins]` (typically `[batch_size, 1024, 128]`) and corresponding label tensors.

Sources: [src/dataloader.py](), [README.md:39-39]()

## Configuration Parameters

The following table summarizes the key configuration parameters for the data processing pipeline:

| Parameter | Description | Default Value | Location |
|-----------|-------------|---------------|----------|
| `num_mel_bins` | Number of mel-frequency bins | 128 | audio_conf |
| `target_length` | Target spectrogram length (frames) | 1024 | audio_conf |
| `freqm` | Frequency masking range | 24 | audio_conf |
| `timem` | Time masking range | 192 | audio_conf |
| `mixup` | Mixup probability | 0.5 | audio_conf |
| `skip_norm` | Skip normalization | False | audio_conf |
| `mean` | Dataset mean for normalization | Dataset-specific | audio_conf |
| `std` | Dataset standard deviation | Dataset-specific | audio_conf |
| `noise` | Apply noise augmentation | Dataset-specific | audio_conf |

These parameters are typically set in the dataset's run script (e.g., `egs/audioset/run.sh`, `egs/esc50/run_esc.sh`).

Sources: [src/dataloader.py:58-96](), [src/get_norm_stats.py:16-16]()

## Computing Normalization Statistics

The `get_norm_stats.py` script provides a way to compute the mean and standard deviation of the dataset for normalization:

```mermaid
flowchart LR
    A["Set skip_norm=True"] --> B["Load Dataset\nwithout Normalization"]
    B --> C["Compute Mean and Std\nfor Each Batch"]
    C --> D["Average Across Batches"]
    D --> E["Use Values in\nData Pipeline"]
```

To calculate normalization statistics:
1. Set `skip_norm=True` in the audio configuration
2. Load a representative subset of the dataset
3. Compute mean and standard deviation across batches
4. Use these values in the main data processing pipeline

Sources: [src/get_norm_stats.py]()

## Dataset-Specific Processing

While the core pipeline is the same, there are some dataset-specific considerations:

| Dataset | Special Processing | Preparation Script |
|---------|-------------------|-------------------|
| AudioSet | Handles unbalanced data with sampling weights | Manual JSON preparation |
| ESC-50 | 5-fold cross-validation | `egs/esc50/prep_esc50.py` |
| Speech Commands | Command classification | `egs/speechcommands/prep_sc.py` |

For more details on dataset-specific implementations, see [Dataset Recipes](#5).

Sources: [README.md:124-149]()

---

