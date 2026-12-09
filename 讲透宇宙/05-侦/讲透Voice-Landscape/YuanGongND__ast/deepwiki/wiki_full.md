# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the Audio Spectrogram Transformer (AST) repository. AST is a convolution-free, purely attention-based model for audio classification that supports variable length input and can be applied to various audio classification tasks. This overview covers the repository's purpose, key components, general architecture, and workflows. For detailed information about specific components, please refer to the related wiki pages.

- For detailed model architecture information, see [AST Model Architecture](#2)
- For data processing details, see [Data Processing Pipeline](#3)
- For training and evaluation procedures, see [Training and Evaluation](#4)
- For dataset-specific implementations, see [Dataset Recipes](#5)

Sources: [README.md:29-39]()

## What is AST?

The Audio Spectrogram Transformer (AST) is the first convolution-free, purely attention-based model for audio classification. It adapts the Vision Transformer (ViT) architecture to the audio domain by treating spectrograms as images and applying a transformer-based architecture to process them.

The model achieves state-of-the-art results on various audio classification benchmarks:
- 0.485 mAP on AudioSet
- 95.6% accuracy on ESC-50
- 98.1% accuracy on Speech Commands V2

Sources: [README.md:29-39]()

## Repository Structure

The AST repository is organized into several main components that work together to provide a complete audio classification system:

### System Components Diagram

```mermaid
flowchart TD
    A["AST Repository"]
    B["Core Model Implementation<br>(src/models/ast_models.py)"]
    C["Data Processing<br>(src/dataloader.py)"]
    D["Training & Evaluation<br>(src/run.py, src/traintest.py)"]
    E["Dataset Recipes<br>(egs/)"]

    A --> B
    A --> C
    A --> D
    A --> E

    E --> E1["AudioSet<br>(egs/audioset/)"]
    E --> E2["ESC-50<br>(egs/esc50/)"]
    E --> E3["Speech Commands<br>(egs/speechcommands/)"]

    B --> B1["ASTModel"]
    B --> B2["PatchEmbed"]

    C --> C1["AudiosetDataset"]
    C --> C2["Normalization"]
    C --> C3["Augmentation"]

    D --> D1["Training Loop"]
    D --> D2["Evaluation"]
    D --> D3["Weight Averaging"]
```

Sources: [README.md:39-41]()

### File Organization

The repository is organized as follows:

- `src/models/ast_models.py`: Core AST model implementation
- `src/dataloader.py`: Data loading and processing utilities
- `src/run.py`: Main entry point for training and evaluation
- `src/traintest.py`: Training and testing functions
- `egs/`: Dataset-specific recipes and configurations
  - `egs/audioset/`: AudioSet recipe
  - `egs/esc50/`: ESC-50 recipe
  - `egs/speechcommands/`: Speech Commands recipe

Sources: [README.md:39-41]()

## Data Flow Architecture

The following diagram illustrates the data flow from raw audio files to model predictions:

```mermaid
flowchart LR
    A["Audio Files"] --> B["JSON Dataset Files"]
    B --> C["AudiosetDataset<br>(dataloader.py)"]
    C --> D["Audio Loading"]
    D --> E["Spectrogram Extraction<br>(torchaudio.compliance.kaldi.fbank)"]
    E --> F["Data Augmentation"]
    
    subgraph "Data Augmentation"
        F1["SpecAugment<br>Frequency/Time Masking"] 
        F2["Mixup"]
        F3["Noise Addition"]
    end
    
    F --> G["Normalization"]
    G --> H["DataLoader"]
    H --> I["ASTModel<br>(ast_models.py)"]
    
    I --> J["Patch Embedding"]
    J --> K["Transformer Encoder"]
    K --> L["Classification Head"]
    L --> M["Output<br>Class Predictions"]
```

Sources: [README.md:65-97](), [README.md:197-201]()

## Model Architecture Overview

The AST model transforms audio spectrograms into patch embeddings and processes them through a transformer encoder architecture:

```mermaid
flowchart TD
    A["Input Spectrogram<br>[batch_size × time_frames × frequency_bins]"] --> B["Reshape & Transpose<br>[batch_size × 1 × frequency_bins × time_frames]"]
    B --> C["PatchEmbed<br>Patch size: 16×16<br>Strides: fstride×tstride"]
    C --> D["Flatten Patches"]
    D --> E["Add Classification Token"]
    E --> F["Add Positional Embeddings"]
    F --> G["Transformer Encoder"]
    G --> H["Layer Normalization"]
    H --> I["Classification Token Output"]
    I --> J["MLP Head"]
    J --> K["Output Predictions<br>[batch_size × num_classes]"]
```

### Key Model Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `label_dim` | Number of target classes | 527 |
| `fstride` | Frequency stride for patch splitting | 10 |
| `tstride` | Time stride for patch splitting | 10 |
| `input_fdim` | Frequency dimension of input spectrogram | 128 |
| `input_tdim` | Time dimension of input spectrogram | 1024 |
| `imagenet_pretrain` | Use ImageNet pretrained weights | True |
| `audioset_pretrain` | Use AudioSet pretrained weights | False |
| `model_size` | Size variant of the model | 'base384' |

Sources: [README.md:78-97]()

## Training and Evaluation Workflow

The AST repository provides a complete pipeline for training and evaluating models on different audio datasets:

```mermaid
flowchart TD
    A["run.py<br>Entry Point"] --> B["Parse Command-line Arguments"]
    B --> C["Initialize ASTModel<br>(ast_models.py)"]
    B --> D["Load Dataset<br>(dataloader.py)"]
    
    C --> E["Model with ImageNet/AudioSet<br>Pre-trained Weights"]
    D --> F["AudiosetDataset<br>with Data Augmentation"]
    
    E --> G["Training Loop<br>(traintest.py)"]
    F --> G
    
    G --> H["Optimizer<br>Adam/SGD"]
    G --> I["Loss Function<br>BCE/CE"]
    G --> J["LR Scheduler"]
    
    G --> K["Validation"]
    K --> L["Calculate Metrics<br>Accuracy/mAP"]
    
    G --> M["Model Checkpointing"]
    M --> N["Best Model"]
    
    G --> O["Weight Averaging<br>validate_wa"]
    G --> P["Ensemble Validation<br>validate_ensemble"]
    
    L --> Q["Evaluation Results"]
    N --> Q
    O --> Q
    P --> Q
```

Sources: [README.md:140-171]()

## Dataset-Specific Workflows

The repository includes recipes for three main datasets: AudioSet, ESC-50, and Speech Commands V2. Each dataset has its own workflow:

```mermaid
flowchart LR
    subgraph "AudioSet Workflow"
        A1["run.sh"] --> B1["Configure Hyperparameters"]
        B1 --> C1["Generate Sampling Weights<br>(gen_weight_file.py)"]
        C1 --> D1["Execute run.py"]
        D1 --> E1["Train AST Model"]
        E1 --> F1["Evaluate on Test Set"]
    end
    
    subgraph "ESC-50 Workflow"
        A2["run_esc.sh"] --> B2["prep_esc50.py<br>Download & Process Data"]
        B2 --> C2["5-Fold Cross-Validation"]
        C2 --> D2["Train AST Model for Each Fold"]
        D2 --> E2["Aggregate Results"]
    end
    
    subgraph "Speech Commands Workflow"
        A3["run_sc.sh"] --> B3["prep_sc.py<br>Download & Process Data"]
        B3 --> C3["Configure Hyperparameters"]
        C3 --> D3["Execute run.py"]
        D3 --> E3["Train AST Model"]
        E3 --> F3["Evaluate on Test Set"]
    end
```

Sources: [README.md:125-171]()

## Key Features and Capabilities

### Pre-training Support

AST supports both ImageNet pre-training and AudioSet pre-training, which can significantly improve performance on downstream tasks.

| Pre-training Method | Parameter | Use Case |
|---------------------|-----------|----------|
| ImageNet pre-training | `imagenet_pretrain=True` | Recommended for all tasks |
| AudioSet pre-training | `audioset_pretrain=True` | Recommended for all tasks except AudioSet itself |

Sources: [README.md:86-94](), [README.md:174-193]()

### Advanced Training Techniques

AST implements several advanced training techniques to improve model performance:

1. **Data Augmentation**:
   - SpecAugment (frequency and time masking)
   - Mixup
   - Random noise addition

2. **Model Optimization**:
   - Weight averaging (improves single model performance)
   - Model ensembling (combines multiple models for better results)
   - Learning rate scheduling

3. **Evaluation Methods**:
   - Standard evaluation
   - Weight-averaged evaluation
   - Ensemble evaluation

Sources: [README.md:148-171]()

## Using the AST Model

The AST model can be initialized and used with just a few lines of code:

```python
# Example usage
import torch
from models import ASTModel 

# Create an AST model
ast_mdl = ASTModel(
    label_dim=527,             # Number of target classes
    input_tdim=100,            # Time dimension of input
    fstride=10,                # Frequency stride
    tstride=10,                # Time stride
    imagenet_pretrain=True,    # Use ImageNet pre-training
    audioset_pretrain=False    # Use AudioSet pre-training
)

# Process a batch of spectrograms
input_spectrograms = torch.rand([10, 100, 128])  # [batch_size, time_frames, frequency_bins]
predictions = ast_mdl(input_spectrograms)        # Output: [batch_size, label_dim]
```

Sources: [README.md:104-121]()

## Conclusion

The AST repository provides a complete framework for audio classification using the Audio Spectrogram Transformer. It includes the core model implementation, data processing utilities, training and evaluation pipelines, and recipes for various audio datasets. The system achieves state-of-the-art performance on multiple audio classification benchmarks and supports various advanced training techniques.

For more detailed information about specific components, please refer to the related wiki pages:
- [AST Model Architecture](#2)
- [Data Processing Pipeline](#3)
- [Training and Evaluation](#4)
- [Dataset Recipes](#5)

Sources: [README.md:29-39]()

---

# Page: AST Model Architecture

# AST Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/demo.py](src/demo.py)
- [src/models/__pycache__/ast_models.cpython-37.pyc](src/models/__pycache__/ast_models.cpython-37.pyc)
- [src/models/ast_models.py](src/models/ast_models.py)

</details>



## Purpose

This document provides a detailed explanation of the Audio Spectrogram Transformer (AST) model architecture. It covers the internal structure of the model, including the patch embedding mechanism, transformer components, and the forward pass. For information about the data processing pipeline that feeds into this model, see [Data Processing Pipeline](#3), and for details on training and evaluation, see [Training and Evaluation](#4).

## Overview

The Audio Spectrogram Transformer (AST) is a convolution-free, purely attention-based model for audio classification. It adapts the Vision Transformer (ViT) architecture to process audio spectrograms, treating them as image-like inputs. AST divides spectrograms into patches, processes them through a transformer encoder, and makes predictions using a classification head.

Sources: [src/models/ast_models.py:35-46](), [README.md:29-35]()

## Model Architecture Diagram

```mermaid
flowchart TD
    subgraph "AST Model Architecture"
        Input["Input Spectrogram
        (batch_size × time_frames × frequency_bins)"] --> Reshape["Reshape & Transpose
        (batch_size × 1 × frequency_bins × time_frames)"]
        
        Reshape --> PatchEmbed["PatchEmbed
        Patch size: 16×16
        Stride: fstride×tstride"]
        
        PatchEmbed --> Flatten["Flatten Patches"]
        
        Flatten --> TokensCat["Add CLS & Distillation Tokens"]
        
        TokensCat --> AddPosEmbed["Add Positional Embeddings"]
        
        AddPosEmbed --> Transformer["Transformer Encoder
        (Multiple Self-Attention Blocks)"]
        
        Transformer --> LayerNorm["Layer Normalization"]
        
        LayerNorm --> AverageCLSandDist["Average CLS & 
        Distillation Tokens"]
        
        AverageCLSandDist --> MLPHead["MLP Head
        (LayerNorm + Linear Layer)"]
        
        MLPHead --> Output["Output Predictions
        (batch_size × num_classes)"]
    end
```

Sources: [src/models/ast_models.py:35-187](), [README.md:85-94]()

## Key Components

### PatchEmbed Class

The `PatchEmbed` class is a customized implementation that divides the input spectrogram into patches and projects them into an embedding space:

```mermaid
classDiagram
    class PatchEmbed {
        +img_size: tuple
        +patch_size: tuple
        +num_patches: int
        +proj: nn.Conv2d
        +__init__(img_size, patch_size, in_chans, embed_dim)
        +forward(x)
    }
```

Key features:
- Overrides the timm package's implementation to handle audio spectrograms
- Uses a convolutional layer (`nn.Conv2d`) to divide input into patches and project them
- Configurable patch size and stride to control overlap

Sources: [src/models/ast_models.py:18-33]()

### ASTModel Class

The `ASTModel` is the main class that implements the AST architecture:

```mermaid
classDiagram
    class ASTModel {
        +v: Vision Transformer Model
        +original_embedding_dim: int
        +mlp_head: nn.Sequential
        +__init__(label_dim, fstride, tstride, input_fdim, input_tdim, imagenet_pretrain, audioset_pretrain, model_size)
        +get_shape(fstride, tstride, input_fdim, input_tdim)
        +forward(x)
    }
```

Key parameters:
- `label_dim`: Number of output classes (527 for AudioSet, 50 for ESC-50, 35 for Speech Commands)
- `fstride`, `tstride`: Stride sizes for patch splitting (10 means 6 pixel overlap for 16×16 patches)
- `input_fdim`, `input_tdim`: Dimensions of input spectrogram (frequency bins and time frames)
- `imagenet_pretrain`: Whether to use ImageNet pretrained weights
- `audioset_pretrain`: Whether to use AudioSet pretrained weights
- `model_size`: Model variant ('tiny224', 'small224', 'base224', 'base384')

Sources: [src/models/ast_models.py:35-133](), [README.md:86-94]()

## Initialization Process

The AST model can be initialized in three ways:

```mermaid
flowchart TD
    Start["Model Initialization"] --> PretrainCheck{"Pretraining Type?"}
    
    PretrainCheck -->|"ImageNet Only"| ImageNetPath["Load ImageNet Weights
    From timm Models"]
    PretrainCheck -->|"ImageNet + AudioSet"| AudioSetPath["Load Full AudioSet 
    Pretrained Weights"]
    PretrainCheck -->|"None"| RandomPath["Random Initialization"]
    
    ImageNetPath --> ModifyModel["Modify for Audio:
    - Create new patch embedding
    - Adapt positional embeddings"]
    AudioSetPath --> ModifyModel
    RandomPath --> ModifyModel
    
    ModifyModel --> ReadyModel["AST Model Ready"]
```

The initialization involves:
1. Loading base model (ViT) from timm library with specified size
2. Modifying patch embedding layer for audio input
3. Adapting positional embeddings to match audio spectrogram dimensions
4. Setting up classification head

Sources: [src/models/ast_models.py:47-154]()

## Patch Embedding Process

```mermaid
flowchart LR
    subgraph "Patch Embedding Process"
        Input["Spectrogram Input
        (B × T × F)"] --> Reshape["Reshape to
        (B × 1 × F × T)"]
        
        Reshape --> Conv2D["Convolutional Projection
        kernel_size=(16,16)
        stride=(fstride,tstride)"]
        
        Conv2D --> PatchesOut["Embedded Patches
        (B × embed_dim × f_dim × t_dim)"]
        
        PatchesOut --> Flatten["Flatten to
        (B × embed_dim × num_patches)"]
        
        Flatten --> Transpose["Transpose to
        (B × num_patches × embed_dim)"]
    end
```

Where:
- B = batch size
- T = time frames
- F = frequency bins
- f_dim, t_dim = output dimensions after patch embedding

Sources: [src/models/ast_models.py:76-88](), [src/models/ast_models.py:164-176]()

## Positional Embedding Adaptation

When using pretrained models, positional embeddings must be adapted to the new audio spectrogram dimensions:

```mermaid
flowchart TD
    Start["Original Positional Embeddings
    From ImageNet/AudioSet Pretraining"] --> Reshape["Reshape to 2D Form
    (1 × embed_dim × orig_size × orig_size)"]
    
    Reshape --> SizeCheck{"Target Size vs Original Size"}
    
    SizeCheck -->|"Target < Original"| Cut["Cut Middle Portion"]
    SizeCheck -->|"Target > Original"| Interpolate["Bilinear Interpolation"]
    
    Cut --> Combine["Combine with CLS and 
    Distillation Token Embeddings"]
    Interpolate --> Combine
    
    Combine --> FinalPosEmbed["Final Positional Embeddings"]
```

This process ensures that regardless of input dimensions, the positional embeddings align properly with the patched spectrogram.

Sources: [src/models/ast_models.py:90-113](), [src/models/ast_models.py:141-154]()

## Forward Pass

The forward pass processes an input spectrogram through the entire model:

```mermaid
sequenceDiagram
    participant Input as "Input Spectrogram (B×T×F)"
    participant Reshape as "Reshape & Transpose"
    participant PatchEmbed as "Patch Embedding"
    participant Tokens as "Token Processing"
    participant Transformer as "Transformer Encoder"
    participant ClassHead as "Classification Head"
    participant Output as "Output Predictions"
    
    Input->>Reshape: Unsqueeze & Transpose
    Reshape->>PatchEmbed: Project to patches
    PatchEmbed->>Tokens: Add CLS & distillation tokens
    Tokens->>Tokens: Add positional embeddings
    Tokens->>Transformer: Process through transformer blocks
    Transformer->>ClassHead: Apply layer normalization
    ClassHead->>ClassHead: Average CLS & distillation tokens
    ClassHead->>Output: Apply MLP head
```

Key steps:
1. Input spectrogram is reshaped to (batch_size, 1, frequency_bins, time_frames)
2. Patch embedding converts it to (batch_size, num_patches, embed_dim)
3. Classification and distillation tokens are concatenated
4. Positional embeddings are added
5. Transformer encoder processes the sequence
6. Layer normalization is applied
7. Classification and distillation tokens are averaged
8. MLP head produces final predictions

Sources: [src/models/ast_models.py:164-187]()

## Model Size Variants

AST comes in multiple size variants, each with different parameter counts and computational requirements:

| Model Size | Description | Base Model | Parameter Count |
|------------|-------------|------------|-----------------|
| tiny224    | Smallest variant | ViT-DeiT-Tiny | ~6 million |
| small224   | Medium-sized variant | ViT-DeiT-Small | ~22 million |
| base224    | Full-sized variant (224px) | ViT-DeiT-Base | ~86 million |
| base384    | Full-sized variant (384px) | ViT-DeiT-Base | ~86 million |

The number in the model name refers to the input resolution used during pretraining on ImageNet.

Sources: [src/models/ast_models.py:59-69](), [README.md:94]()

## Pretraining Options

AST leverages transfer learning through two pretraining approaches:

1. **ImageNet Pretraining**:
   - Initializes with weights from a ViT model pretrained on ImageNet
   - Adapts the first convolutional layer to handle single-channel audio spectrograms
   - Modifies positional embeddings to match audio dimensions

2. **AudioSet Pretraining**:
   - Uses weights from a model pretrained on both ImageNet and AudioSet
   - Available only for the base384 model with fstride=tstride=10
   - Provides better starting point for audio classification tasks

Sources: [src/models/ast_models.py:58-154](), [README.md:187-193]()

## Usage Example

The following is a simple example of how to instantiate and use the AST model:

```python
# Create an AST model
ast_model = ASTModel(
    label_dim=527,          # Number of output classes
    fstride=10,             # Frequency stride
    tstride=10,             # Time stride
    input_fdim=128,         # Input frequency dimension
    input_tdim=1024,        # Input time dimension
    imagenet_pretrain=True, # Use ImageNet pretrained weights
    audioset_pretrain=False,# Don't use AudioSet pretrained weights
    model_size='base384'    # Model size variant
)

# Process a batch of spectrograms
# Shape: [batch_size, time_frames, frequency_bins]
input_spec = torch.rand([10, 1024, 128])
output = ast_model(input_spec)
# Output shape: [10, 527] (10 samples, 527 classes)
```

Sources: [src/models/ast_models.py:189-204](), [README.md:99-121]()

## Technical Constraints

- AST requires timm version 0.4.5 for compatibility
- Input spectrograms should be normalized with dataset mean and std
- For pretrained models, 16kHz audio is recommended
- When using AudioSet pretraining, only base384 model with fstride=tstride=10 is supported

Sources: [src/models/ast_models.py:50](), [README.md:96-97](), [README.md:191-193]()

---

# Page: Data Processing Pipeline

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

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/run.py](src/run.py)
- [src/traintest.py](src/traintest.py)

</details>



This page documents the training and evaluation pipeline for the Audio Spectrogram Transformer (AST) model. It covers the core training process, evaluation methodologies, optimization techniques, and dataset-specific considerations. For information about the AST model architecture, see [AST Model Architecture](#2), and for details about data preprocessing, see [Data Processing Pipeline](#3).

## Training Pipeline Overview

The AST training pipeline follows a standard deep learning training paradigm with several enhancements for audio classification tasks. The process begins with the entry point in `run.py`, which sets up the model and dataset, followed by the main training loop managed by `traintest.py`.

```mermaid
flowchart TD
    A["Entry Point<br>run.py"] --> B["Parse Command-line<br>Arguments"]
    B --> C["Initialize AST Model"]
    B --> D["Set up DataLoaders"]
    C --> E["Training Loop<br>traintest.py"]
    D --> E
    
    E --> F["Epoch Iteration"]
    F --> G["Batch Processing"]
    G --> H["Forward Pass"]
    H --> I["Loss Calculation"]
    I --> J["Backward Pass"]
    J --> K["Optimizer Step"]
    K --> L["Learning Rate<br>Updates"]
    
    F --> M["Validation"]
    M --> N["Checkpoint Management"]
    N --> O["Weight Averaging<br>(Optional)"]
    N --> P["Ensemble Validation<br>(Optional)"]
    
    M --> Q["Calculate Metrics<br>(mAP, Accuracy, AUC)"]
    Q --> R["Track Best Model"]
```

Sources: [src/run.py:138-143](), [src/traintest.py:20-246]()

## Initialization Phase

The initialization phase prepares all necessary components for training:

1. **Model Initialization**: The AST model is created with the specified parameters and moved to the available device (GPU or CPU)
2. **Optimizer Setup**: Adam optimizer is used with configurable learning rate
3. **Loss Function**: Either Binary Cross-Entropy (BCE) or Cross-Entropy (CE) loss, depending on the task
4. **Learning Rate Scheduler**: Multi-step scheduler with configurable decay parameters
5. **Mixed Precision Training**: Gradient scaler is set up for mixed precision training

```python
# Model initialization
audio_model = models.ASTModel(label_dim=args.n_class, 
                              fstride=args.fstride, 
                              tstride=args.tstride, 
                              input_fdim=128,
                              input_tdim=args.audio_length, 
                              imagenet_pretrain=args.imagenet_pretrain,
                              audioset_pretrain=args.audioset_pretrain, 
                              model_size='base384')

# Optimizer setup
optimizer = torch.optim.Adam(trainables, args.lr, weight_decay=5e-7, betas=(0.95, 0.999))

# Loss function
if args.loss == 'BCE':
    loss_fn = nn.BCEWithLogitsLoss()
elif args.loss == 'CE':
    loss_fn = nn.CrossEntropyLoss()

# Learning rate scheduler
scheduler = torch.optim.lr_scheduler.MultiStepLR(
    optimizer, 
    list(range(args.lrscheduler_start, 1000, args.lrscheduler_step)),
    gamma=args.lrscheduler_decay
)

# For mixed precision training
scaler = GradScaler()
```

Sources: [src/run.py:133-135](), [src/traintest.py:47-65](), [src/traintest.py:95]()

## Training Loop

The training loop processes data in batches and updates the model parameters. The implementation includes:

1. **Batch Processing**: Load audio spectrograms and corresponding labels
2. **Learning Rate Warmup**: Optional warmup phase where learning rate increases linearly
3. **Mixed Precision Forward Pass**: Using PyTorch's automatic mixed precision for efficiency
4. **Loss Calculation**: Compute loss depending on the task (classification or tagging)
5. **Gradient Scaling**: Scale gradients to prevent underflow in mixed precision training
6. **Optimization Step**: Update model parameters using the optimizer
7. **Metrics Tracking**: Monitor loss, timing information, and other statistics

```mermaid
flowchart LR
    A["Audio Batch<br>Input"] --> B["Move to GPU"]
    B --> C["Forward Pass<br>with autocast"]
    C --> D["Loss<br>Calculation"]
    D --> E["Gradient Scaling<br>& Backprop"]
    E --> F["Optimizer<br>Step"]
    F --> G["Scaler<br>Update"]
    
    H["Learning Rate<br>Scheduler"] --> I["Warmup<br>(Steps ≤ 1000)"]
    I --> |"Yes"| J["Linear LR<br>Increase"]
    I --> |"No"| K["Standard LR<br>Schedule"]
    J --> F
    K --> F
```

Sources: [src/traintest.py:101-168]()

## Evaluation Methods

The AST framework implements several evaluation approaches to assess model performance:

### Standard Validation

After each training epoch, the model is evaluated on the validation set:

1. Model is switched to evaluation mode
2. Forward passes are performed without gradient calculation
3. Predictions are collected and compared to ground truth
4. Performance metrics are calculated (mAP, accuracy, AUC, etc.)
5. Results are saved for monitoring and model selection

Sources: [src/traintest.py:272-320]()

### Weight Averaging (WA)

Weight averaging combines model weights from multiple checkpoints to create a more robust model:

1. Loads model checkpoints from a range of epochs
2. Computes the average of model weights across these checkpoints
3. Creates a new model with the averaged weights
4. Evaluates the weight-averaged model on the validation set

This technique helps reduce model variance and often leads to better generalization.

Sources: [src/traintest.py:340-366]()

### Ensemble Validation

Ensemble validation combines predictions from models at different epochs:

1. During training, predictions from each epoch are saved
2. A cumulative average of predictions is maintained
3. Performance metrics are calculated using the averaged predictions
4. This provides a smoothed performance estimate as training progresses

Sources: [src/traintest.py:322-338]()

## Checkpoint Management

The AST training pipeline includes comprehensive checkpoint management:

1. **Regular Checkpoints**: Save model state after each epoch
2. **Best Model Tracking**: Keep track of the model with the best performance
3. **Optimizer State**: Save optimizer state for training resumption
4. **Weight-Averaged Model**: Save the weight-averaged model when applicable
5. **Prediction Storage**: Save model predictions for later analysis or ensemble creation

```mermaid
flowchart TD
    A["Training<br>Loop"] --> B{"Validation<br>Completed"}
    B --> C["Save Current<br>Model Checkpoint"]
    C --> D{"Is Best<br>Performance?"}
    D --> |"Yes"| E["Save as<br>Best Model"]
    D --> |"No"| F["Continue<br>Training"]
    
    G["Weight<br>Averaging"] --> H["Load Models<br>from Epochs"]
    H --> I["Average<br>Weights"]
    I --> J["Save Weight-<br>Averaged Model"]
    J --> K["Evaluate<br>WA Model"]
```

Sources: [src/traintest.py:219-226](), [src/traintest.py:340-366]()

## Performance Metrics

AST uses different metrics depending on the task and dataset:

| Metric | Description | Use Case |
|--------|-------------|----------|
| mAP (mean Average Precision) | Main metric for multi-label classification | AudioSet |
| Accuracy | Percentage of correctly classified samples | ESC-50, Speech Commands |
| AUC (Area Under ROC Curve) | Measures discrimination ability | All datasets |
| d-prime | Sensitivity index derived from AUC | All datasets |
| Precision/Recall | At various operating points | All datasets |

The training pipeline computes and logs these metrics after each validation phase, and maintains records of the best-performing models according to the main metric.

Sources: [src/traintest.py:177-196](), [src/traintest.py:309-312]()

## Training Optimization Techniques

Several techniques are implemented to improve training efficiency and model performance:

### Learning Rate Scheduling

The AST training pipeline implements multi-step learning rate scheduling, where the learning rate decreases according to a predefined schedule. This helps the model converge to better minima.

```mermaid
flowchart LR
    A["Initial Learning<br>Rate"] --> B["Optional<br>Warmup Phase"]
    B --> C["Multi-Step<br>Decay"]
    C --> D["Final Learning<br>Rate"]
    
    subgraph "Learning Rate Schedule"
        E["Epoch"] --> F["LR Scheduler<br>Check"]
        F --> |"At scheduled epoch"| G["Reduce LR<br>by decay factor"]
        F --> |"Not scheduled"| H["Maintain<br>current LR"]
    end
```

Sources: [src/traintest.py:62](), [src/traintest.py:227]()

### Mixed Precision Training

AST uses mixed precision training via PyTorch's autocast and GradScaler:

1. Forward and backward passes use lower precision (FP16) where appropriate
2. Loss values are scaled to prevent underflow in gradients
3. This approach provides faster training while maintaining numerical stability

Sources: [src/traintest.py:126-142]()

### Data Augmentation

Although not directly part of the training loop, AST leverages several data augmentation techniques that enhance training:

1. **SpecAugment**: Frequency and time masking of spectrograms
2. **Mixup**: Linear interpolation between samples and labels
3. **Noise Addition**: Adding noise for robustness (mainly for speech)

The augmentation parameters are configurable via command-line arguments and vary by dataset.

Sources: [src/run.py:111-112]()

## Dataset-Specific Training Configurations

Different datasets require different training configurations for optimal performance:

### AudioSet Training

For the AudioSet dataset, training typically involves:
- Binary Cross-Entropy loss for multi-label classification
- Mean Average Precision (mAP) as the primary metric
- Balanced sampling option to handle class imbalance
- Specialized learning rate scheduler

### ESC-50 Training

For the ESC-50 dataset, training uses:
- Cross-Entropy loss for single-label classification
- Accuracy as the primary metric
- 5-fold cross-validation approach

### Speech Commands Training

For the Speech Commands dataset, training uses:
- Binary Cross-Entropy loss 
- Accuracy as the primary metric
- Additional noise augmentation
- Final evaluation on a separate test set

```mermaid
flowchart TD
    A["AST Training<br>Pipeline"] --> B["Dataset<br>Selection"]
    
    B --> C["AudioSet"]
    B --> D["ESC-50"]
    B --> E["Speech Commands"]
    
    C --> F["BCE Loss<br>mAP Metric<br>Balanced Sampling"]
    D --> G["CE Loss<br>Accuracy Metric<br>5-Fold CV"]
    E --> H["BCE Loss<br>Accuracy Metric<br>Noise Augmentation"]
    
    F --> I["Training<br>Loop"]
    G --> I
    H --> I
    
    I --> J["Model<br>Evaluation"]
```

Sources: [src/run.py:144-171](), [src/traintest.py:56-62]()

## Command-Line Arguments

The AST training pipeline is highly configurable through command-line arguments, which can be broadly categorized as:

1. **Data Configuration**: Specify training/validation data, dataset type, label information
2. **Model Configuration**: Model type, pre-training options, stride parameters
3. **Training Parameters**: Batch size, learning rate, optimizer, epochs, etc.
4. **Augmentation Settings**: SpecAugment parameters, mixup ratio, noise augmentation
5. **Evaluation Options**: Metrics, weight averaging parameters

Key parameters include:

| Argument | Description | Default |
|----------|-------------|---------|
| `--data-train` | Path to training data JSON | '' |
| `--data-val` | Path to validation data JSON | '' |
| `--lr` | Initial learning rate | 0.001 |
| `--batch-size` | Batch size | 12 |
| `--n-epochs` | Number of training epochs | 1 |
| `--fstride` | Frequency stride for patch splitting | 10 |
| `--tstride` | Time stride for patch splitting | 10 |
| `--imagenet_pretrain` | Use ImageNet pretrained weights | True |
| `--audioset_pretrain` | Use AudioSet pretrained weights | False |
| `--freqm` | Frequency mask length for SpecAugment | 0 |
| `--timem` | Time mask length for SpecAugment | 0 |
| `--mixup` | Mixup probability | 0 |
| `--wa` | Enable weight averaging | False |

Sources: [src/run.py:25-70]()

## Typical Training Execution Flow

A typical AST training execution follows this flow:

1. Script execution begins in `run.py`, which parses command-line arguments
2. A data loader is created for training and validation data
3. The AST model is initialized with the specified parameters
4. The `train()` function in `traintest.py` is called with the model, data loaders, and arguments
5. The training loop processes batches and epochs, with periodic validation
6. The best model checkpoint is saved based on validation performance
7. Optionally, weight-averaged models are created and evaluated
8. For some datasets (e.g., Speech Commands), a final evaluation on the test set is performed

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py"
    participant Model as "ASTModel"
    participant TrainTest as "traintest.py"
    participant DataLoader as "AudiosetDataset"
    
    User->>RunScript: Execute with parameters
    RunScript->>DataLoader: Create training and validation loaders
    RunScript->>Model: Initialize AST model
    RunScript->>TrainTest: Call train() function
    
    loop Each Epoch
        TrainTest->>DataLoader: Get batches
        loop Each Batch
            TrainTest->>Model: Forward pass
            Model-->>TrainTest: Predictions
            TrainTest->>TrainTest: Calculate loss
            TrainTest->>Model: Update weights
        end
        TrainTest->>Model: Validate
        TrainTest->>TrainTest: Save checkpoint
    end
    
    TrainTest->>Model: Optional weight averaging
    TrainTest-->>RunScript: Return best model
    RunScript->>RunScript: Final evaluation (dataset-specific)
    RunScript-->>User: Results and saved models
```

Sources: [src/run.py:142-171](), [src/traintest.py:20-246]()

## Best Practices and Tips

Based on the implementation details and notes in the codebase, here are some best practices for training AST models:

1. **Learning Rate**: AST requires smaller learning rates compared to CNN models (typically 10 times smaller)
2. **Pre-training**: Using ImageNet pre-trained weights is recommended for most tasks
3. **AudioSet Pre-training**: For tasks other than AudioSet, using AudioSet pre-trained weights can further improve performance
4. **Input Normalization**: Normalize input spectrograms to match the training data distribution
5. **Data Augmentation**: Use SpecAugment with task-appropriate masking parameters
6. **Weight Averaging**: Enable weight averaging for improved model stability
7. **Ensemble Predictions**: Consider using ensemble predictions from multiple checkpoints for the best performance

Sources: [README.md:196-201]()

## Training Resources

The AST model was originally trained on 4 GTX TITAN GPUs with 12GB memory. Resource requirements depend on the dataset and batch size:

- **AudioSet**: Requires more memory due to larger dataset size and longer audio clips
- **ESC-50**: Can be trained on more modest GPU resources
- **Speech Commands**: Requires less memory due to shorter audio clips

For the full AudioSet training, distributed training across multiple GPUs is recommended.

Sources: [README.md:128-129](), [README.md:140-141]()

---

# Page: Dataset Recipes

# Dataset Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the dataset recipes available in the Audio Spectrogram Transformer (AST) repository. Dataset recipes are organized scripts that automate the process of downloading datasets, preparing data, and training/evaluating AST models with optimized hyperparameters for specific audio classification tasks.

The repository currently includes recipes for three popular audio classification benchmarks:
- AudioSet (for general audio event classification)
- ESC-50 (Environmental Sound Classification)
- Speech Commands V2 (keyword spotting)

For detailed usage of AST models themselves, see [AST Model Architecture](#2). For information about the training and evaluation pipeline, see [Training and Evaluation](#4).

## Recipe Structure Overview

Dataset recipes in the AST repository follow a common structure but with dataset-specific implementations. The recipes are located in the `egs/` directory, with each dataset having its own subdirectory.

```mermaid
flowchart TD
    A["egs/ Directory"]
    A --> B["egs/audioset/"]
    A --> C["egs/esc50/"]
    A --> D["egs/speechcommands/"]
    
    B --> B1["run.sh (Primary script)"]
    B --> B2["gen_weight_file.py"]
    B --> B3["data/ (JSON files)"]
    
    C --> C1["run_esc.sh (Primary script)"]
    C --> C2["prep_esc50.py (Data preparation)"]
    C --> C3["exp/ (Results directory)"]
    
    D --> D1["run_sc.sh (Primary script)"]
    D --> D2["prep_sc.py (Data preparation)"]
    D --> D3["exp/ (Results directory)"]
    
    E["src/ Directory"]
    E --> E1["run.py (Main entry point)"]
    E --> E2["traintest.py (Training loop)"]
    E --> E3["dataloader.py (Data loading)"]
    E --> E4["models/ast_models.py (AST model)"]
    
    B1 --> E1
    C1 --> E1
    D1 --> E1
```

**Title: Dataset Recipe Structure and Relationships**

Sources: [README.md:39-39]()

Each dataset recipe typically consists of:

1. **Shell Script**: Entry point that sets hyperparameters and executes the workflow
2. **Data Preparation Scripts**: Python scripts for downloading and preprocessing data
3. **Results Directory**: Where training results, logs, and model checkpoints are stored

The shell scripts call the common implementation code in the `src/` directory, which includes the model definition, data loading, and training logic.

## Common Recipe Workflow

All dataset recipes follow a similar workflow, though with dataset-specific adaptations:

```mermaid
flowchart LR
    A["run.sh (Dataset Recipe)"] --> B["Data Preparation"]
    B --> C["Hyperparameter Setting"]
    C --> D["src/run.py (Entry Point)"]
    D --> E["Model Initialization"]
    E --> F["Data Loading"]
    F --> G["Training Loop"]
    G --> H["Evaluation"]
    H --> I["Results Storage"]
    
    subgraph "Dataset-Specific"
        B
        C
    end
    
    subgraph "Common Implementation"
        D
        E
        F
        G
        H
        I
    end
```

**Title: Dataset Recipe Workflow**

Sources: [README.md:39-39](), [README.md:125-137](), [README.md:138-149](), [README.md:151-169]()

## Available Dataset Recipes

### ESC-50 Recipe

The Environmental Sound Classification (ESC-50) recipe prepares and trains an AST model on the ESC-50 dataset, which contains 2,000 environmental sound recordings across 50 classes.

```mermaid
flowchart TD
    A["run_esc.sh"] --> B["prep_esc50.py"]
    B --> B1["Download ESC-50 dataset"]
    B1 --> B2["Resample audio to 16kHz"]
    B2 --> B3["Create JSON metadata files"]
    
    A --> C["Configure hyperparameters"]
    C --> D["Execute run.py"]
    
    D --> E["5-fold Cross-validation"]
    E --> F["Train model on each fold"]
    F --> G["Evaluate model"]
    G --> H["Aggregate results with<br>get_esc_result.py"]
    
    H --> I["Final metrics:<br>fold1-5 accuracies and average"]
```

**Title: ESC-50 Recipe Workflow**

Sources: [README.md:125-137]()

**Key Features:**
- Automatically downloads and resamples ESC-50 dataset to 16kHz
- Implements 5-fold cross-validation (standard evaluation protocol for ESC-50)
- Results stored in `egs/esc50/exp/[experiment_name]/acc_fold.csv`
- Achieves 95.75% accuracy with default configuration

### Speech Commands V2 Recipe

The Speech Commands recipe trains AST for keyword spotting on the Google Speech Commands V2 dataset, which contains 105,000 one-second audio clips of 35 words.

```mermaid
flowchart TD
    A["run_sc.sh"] --> B["prep_sc.py"]
    B --> B1["Download Speech Commands V2"]
    B1 --> B2["Process into JSON format"]
    
    A --> C["Configure hyperparameters"]
    C --> D["Execute run.py"]
    
    D --> E["Train model on training set"]
    E --> F["Validate on validation set"]
    F --> G["Test on evaluation set"]
    
    G --> H["Final metrics:<br>accuracy, AUC"]
```

**Title: Speech Commands Recipe Workflow**

Sources: [README.md:138-149]()

**Key Features:**
- Automatically downloads Speech Commands V2 dataset
- Prepares train/validation/test splits following the official protocol
- Results stored in `egs/speechcommands/exp/[experiment_name]/eval_result.csv`
- Achieves 98.12% accuracy with default configuration

### AudioSet Recipe

The AudioSet recipe is the most complex, training AST on AudioSet, a large-scale dataset of manually annotated audio events with 527 classes from YouTube videos.

```mermaid
flowchart TD
    A["run.sh"] --> B["Manual data preparation<br>(user responsibility)"]
    B --> B1["Create train_data.json"]
    B1 --> B2["Create eval_data.json"]
    
    B2 --> C["gen_weight_file.py<br>(Generate sampling weights)"]
    
    A --> D["Configure hyperparameters"]
    D --> E["Execute run.py"]
    
    E --> F["Train model"]
    F --> G["Evaluate on test set"]
    G --> H["Apply weight averaging<br>(optional)"]
    
    H --> I["Final metrics:<br>mAP, AUC, precision, recall"]
    
    J["ensemble.py<br>(Optional)"] --> K["Ensemble multiple models<br>for improved performance"]
```

**Title: AudioSet Recipe Workflow**

Sources: [README.md:151-169](), [README.md:170-172]()

**Key Features:**
- Requires manual preparation of JSON files due to YouTube video download requirements
- Includes sampling weight generation for balanced training
- Supports model weight averaging for improved performance
- Supports model ensembling through a separate script
- Results stored in `egs/audioset/exp/[experiment_name]/result.csv`
- Achieves 0.459 mAP with weight averaging (single model) and 0.485 mAP with model ensembling

## Recipe Hyperparameters

The dataset recipes expose key hyperparameters that can be adjusted in the shell scripts to experiment with different configurations:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `fstride` | Stride of patch splitting on frequency dimension | 10-16 |
| `tstride` | Stride of patch splitting on time dimension | 10-16 |
| `batch_size` | Training batch size | 12-128 |
| `learning_rate` | Initial learning rate | 1e-5 to 2.5e-4 |
| `n_epochs` | Maximum number of training epochs | 25-100 |
| `dataset_mean` | Dataset normalization mean | -4.27 (AudioSet) |
| `dataset_std` | Dataset normalization standard deviation | 4.57 (AudioSet) |
| `freqm` | Number of frequency bins to mask | 48 (out of 128) |
| `timem` | Percentage of time frames to mask | 20% |
| `mixup` | Mixup augmentation probability | 0.5 |
| `ema_factor` | Weight averaging coefficient | 0.999 |

Sources: [README.md:203-205]()

## Data Preparation Details

Each dataset recipe includes a specific approach to data preparation, corresponding to the dataset's structure and requirements:

```mermaid
flowchart LR
    A["Dataset Raw Data"] --> B["Dataset-specific<br>Preparation Script"]
    B --> C["JSON Metadata Files"]
    C --> D["AudiosetDataset<br>Class"]
    D --> E["PyTorch DataLoader"]
    
    subgraph "JSON File Format"
        F["[
  {
    'wav': '/path/to/audio.wav',
    'labels': [class_idx1, class_idx2, ...],
    'video_id': 'unique_id',  
    'audio_id': 'audio_id'  
  },
  ...
]"]
    end
    
    C --> F
```

**Title: Data Preparation Process**

Sources: [README.md:151-153](), [README.md:203-204]()

### ESC-50 Preparation
- Uses `prep_esc50.py` to download, extract, and resample the dataset
- Creates train/test splits for 5-fold cross-validation
- Generates JSON files with file paths and labels

### Speech Commands Preparation
- Uses `prep_sc.py` to download and organize the dataset
- Follows the official train/valid/test split
- Generates JSON files with file paths and labels

### AudioSet Preparation
- Requires manual preparation by the user
- Expects JSON files in a specific format
- Requires sampling weight file generation via `gen_weight_file.py`

## Creating Your Own Dataset Recipe

To adapt the AST system for a new dataset, you would need to:

1. Create a new directory in `egs/` for your dataset
2. Prepare a data preparation script that generates JSON files
3. Create a shell script that sets appropriate hyperparameters
4. Follow the pattern of existing recipes for training and evaluation

The minimum required files for a new dataset recipe are:

```mermaid
flowchart TD
    A["egs/your_dataset/"] --> B["run.sh"]
    A --> C["prep_data.py"]
    A --> D["data/"]
    D --> D1["train_data.json"]
    D --> D2["val_data.json"]
    D --> D3["test_data.json"]
```

**Title: Minimum Required Files for a New Dataset Recipe**

Sources: [README.md:195-211]()

Key considerations when creating a new dataset recipe:

1. Create JSON files with the format expected by `AudiosetDataset`
2. Adjust the hyperparameters in your shell script:
   - `dataset_mean` and `dataset_std` for input normalization
   - `audio_length` based on your audio file duration
   - `metrics` and `loss` type based on your task
   - Learning rate and scheduler parameters
   - SpecAug parameters for data augmentation

3. Ensure audio files are resampled to 16kHz to be compatible with pretrained models

Sources: [README.md:195-211]()

## Conclusion

The dataset recipes in the AST repository provide streamlined workflows for training and evaluating AST models on three popular audio classification benchmarks. They demonstrate how to achieve state-of-the-art performance through careful data preparation, hyperparameter setting, and advanced techniques like weight averaging and model ensembling.

For specific details on individual dataset recipes, see:
- [AudioSet Recipe](#5.1)
- [ESC-50 Recipe](#5.2)
- [Speech Commands Recipe](#5.3)

---

# Page: AudioSet Recipe

# AudioSet Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/audioset/data/sanity_check/check_eval.py](egs/audioset/data/sanity_check/check_eval.py)
- [egs/audioset/data/sanity_check/official_eval_segments.csv](egs/audioset/data/sanity_check/official_eval_segments.csv)
- [egs/audioset/data/sanity_check/our_as_eval_id.csv](egs/audioset/data/sanity_check/our_as_eval_id.csv)
- [egs/audioset/download_models.sh](egs/audioset/download_models.sh)
- [egs/audioset/ensemble.py](egs/audioset/ensemble.py)
- [egs/audioset/run.sh](egs/audioset/run.sh)

</details>



This document describes the process of training and evaluating Audio Spectrogram Transformer (AST) models on the AudioSet dataset. It covers data preparation, model configuration, training, and evaluation. For information about using pre-trained AudioSet models, see [Using Pre-trained Models](#8).

## Overview of AudioSet Dataset

AudioSet is a large-scale dataset of manually annotated audio events consisting of over 2 million 10-second YouTube clips and 527 audio event classes. The AST framework provides recipes to train models on two variants of AudioSet:

- **Full AudioSet**: ~2 million samples
- **Balanced AudioSet**: ~20K samples with relatively balanced class distribution

### Dataset Structure

```mermaid
flowchart TD
    A["AudioSet Dataset"] --> B["Full Set (~2M clips)"]
    A --> C["Balanced Set (~20K clips)"]
    B --> D["JSON Data Files"]
    C --> D
    D --> E["clip_id, labels, audio_path"]
    E --> F["527 audio event classes"]
```

Sources:
- [egs/audioset/run.sh:21-45]()
- [egs/audioset/data/sanity_check/check_eval.py:8-32]()

## Training Configuration

The `run.sh` script in the AudioSet recipe directory contains the configuration parameters for training AST models on AudioSet. The key parameters include:

| Parameter | Full Set | Balanced Set | Description |
|-----------|----------|--------------|-------------|
| Learning Rate | 1e-5 | 5e-5 | Initial learning rate |
| Epochs | 5 | 25 | Number of training epochs |
| Batch Size | 12 | 12 | Batch size for training |
| Frequency Mask | 48 | 48 | Number of frequency bins for SpecAugment |
| Time Mask | 192 | 192 | Number of time frames for SpecAugment |
| Mixup | 0.5 | 0.5 | Mixup ratio for data augmentation |
| Frequency Stride | 10 | 10 | Stride in frequency dimension |
| Time Stride | 10 | 10 | Stride in time dimension |
| Audio Length | 1024 | 1024 | Target length of audio samples |
| LR Scheduler Start | 2 | 10 | Epoch to start learning rate scheduling |
| LR Scheduler Step | 1 | 5 | Step size for learning rate scheduling |
| Weight Average | True | True | Whether to use weight averaging |
| WA Start Epoch | 1 | 6 | Epoch to start weight averaging |
| WA End Epoch | 5 | 25 | Epoch to end weight averaging |

Sources:
- [egs/audioset/run.sh:19-64]()

### Training Workflow

```mermaid
flowchart TD
    A["run.sh"] --> B["Configure Dataset Path"]
    B --> C["Set Model Parameters"]
    C --> D["Set Training Parameters"]
    D --> E["Run Training"]
    E --> F["Validate Model"]
    F --> G["Weight Averaging"]
    
    subgraph "Data Configuration"
    B1["Full/Balanced Set"]
    B2["JSON Data Files"]
    end
    
    subgraph "Model Parameters"
    C1["fstride/tstride"]
    C2["ImageNet Pretrain"]
    end
    
    subgraph "Training Parameters"
    D1["Learning Rate"]
    D2["Batch Size"]
    D3["SpecAugment"]
    D4["Mixup"]
    end
    
    B --> B1
    B1 --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

Sources:
- [egs/audioset/run.sh:19-80]()

## Data Processing Pipeline

AST processes AudioSet data through a specialized pipeline that transforms raw audio into model inputs.

```mermaid
flowchart LR
    A["JSON Audio Files"] --> B["AudiosetDataset"]
    B --> C["Audio Loading"]
    C --> D["Feature Extraction"]
    D --> E["SpecAugment"]
    D --> F["Mixup"]
    E --> G["Normalization"]
    F --> G
    G --> H["AST Model Input"]
    
    subgraph "Feature Parameters"
    DP1["128 Mel Bins"]
    DP2["1024 Target Length"]
    DP3["norm_stats = -4.2677393, 4.5689974"]
    end
    
    D --> DP1
    D --> DP2
    G --> DP3
```

Sources:
- [egs/audioset/run.sh:53-58]()
- [egs/audioset/ensemble.py:87-95]()

## Training Command

The AST model is trained on AudioSet using the following command structure, which is executed by the `run.sh` script:

```
python ../../src/run.py \
  --model ast \
  --dataset audioset \
  --data-train /path/to/train_data.json \
  --data-val /path/to/eval_data.json \
  --exp-dir ./exp/... \
  --label-csv ./data/class_labels_indices.csv \
  --n_class 527 \
  --lr [learning_rate] \
  --n-epochs [epochs] \
  --batch-size [batch_size] \
  --save_model True \
  --freqm [frequency_mask] \
  --timem [time_mask] \
  --mixup [mixup_ratio] \
  --tstride [time_stride] \
  --fstride [frequency_stride] \
  --imagenet_pretrain [True/False] \
  --metrics mAP \
  --loss BCE \
  --warmup [True/False] \
  --wa [True/False] \
  --wa_start [wa_start_epoch] \
  --wa_end [wa_end_epoch]
```

Sources:
- [egs/audioset/run.sh:72-80]()

## Model Ensembling

For improved performance, AST supports model ensembling. The `ensemble.py` script allows combining predictions from multiple trained models.

```mermaid
flowchart TD
    A["ensemble.py"] --> B["Load Multiple AST Models"]
    B --> C["Run Evaluation on Each Model"]
    C --> D["Store Individual Predictions"]
    D --> E["Average Predictions"]
    E --> F["Calculate Ensemble Metrics"]
    
    subgraph "Model Configurations"
    B1["Model 1 (fstride=10, tstride=10)"]
    B2["Model 2 (fstride=10, tstride=10)"]
    B3["Model 3 (fstride=12, tstride=12)"]
    B4["Model 4 (fstride=14, tstride=14)"]
    B5["Model 5 (fstride=16, tstride=16)"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
```

### Ensemble Types

AST provides multiple ensemble configurations for AudioSet:

1. **Ensemble-S**: Small ensemble with 3 models with identical architecture but different initializations
2. **Ensemble-M**: Medium ensemble with 5 models with different frequency and time strides
3. **Ensemble-L**: Large ensemble with all 6 provided pre-trained models

Sources:
- [egs/audioset/ensemble.py:24-74]()
- [egs/audioset/ensemble.py:98-114]()

## Evaluation Metrics

AST models on AudioSet are evaluated using the following metrics:

- **mAP (mean Average Precision)**: Primary metric for AudioSet performance
- **AUC (Area Under the Curve)**: ROC curve metric
- **d-prime**: Sensitivity index derived from AUC

### Expected Performance

| Model Configuration | mAP | AUC | d-prime |
|---------------------|-----|-----|---------|
| Single Model | ~0.459 | ~0.973 | ~2.79 |
| Ensemble-S (3 models) | ~0.465 | ~0.974 | ~2.83 |
| Ensemble-M (5 models) | ~0.471 | ~0.975 | ~2.87 |
| Ensemble-L (6 models) | ~0.475 | ~0.975 | ~2.89 |

Sources:
- [egs/audioset/ensemble.py:45-73]()
- [egs/audioset/download_models.sh:10-18]()

## Model Download

Pre-trained AudioSet models can be downloaded using the provided script:

```bash
./download_models.sh
```

This will download:
- The best single model with weight averaging
- Multiple models with different configurations for ensembling

Sources:
- [egs/audioset/download_models.sh:10-18]()

## Complete Training Process

```mermaid
flowchart TD
    A["Start"] --> B["Configure run.sh Parameters"]
    B --> C["Execute run.sh"]
    C --> D["Data Loading"]
    D --> E["Model Training"]
    E --> F["Weight Averaging"]
    F --> G["Model Evaluation"]
    G --> H["Save Best Model"]
    
    I["Model Ensembling (Optional)"] --> J["Load Multiple Models"]
    J --> K["Generate Ensemble Predictions"]
    K --> L["Calculate Ensemble Metrics"]
    
    G --> I
    H --> I
    
    subgraph "Training Configuration"
    BC1["Dataset Selection (full/balanced)"]
    BC2["Learning Rate & Scheduler"]
    BC3["SpecAugment Parameters"]
    BC4["Model Architecture Parameters"]
    end
    
    B --> BC1
    B --> BC2
    B --> BC3
    B --> BC4
```

Sources:
- [egs/audioset/run.sh:19-80]()
- [egs/audioset/ensemble.py:24-74]()

## Best Practices for AudioSet Training

1. **Dataset Choice**:
   - Use balanced set for initial experiments and model testing
   - Use full set for final model training when resources permit

2. **Data Augmentation**:
   - SpecAugment with frequency masking of 48 and time masking of 192 is recommended
   - Mixup ratio of 0.5 improves performance

3. **Model Architecture**:
   - Default setting of fstride=10, tstride=10 works well
   - ImageNet pre-training significantly improves performance

4. **Training Strategies**:
   - Learning rate scheduling improves convergence
   - Weight averaging increases model robustness
   - Model ensembling can significantly boost performance

Sources:
- [egs/audioset/run.sh:19-64]()
- [egs/audioset/ensemble.py:98-114]()

---

# Page: ESC-50 Recipe

# ESC-50 Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/esc50/prep_esc50.py](egs/esc50/prep_esc50.py)
- [egs/esc50/run_esc.sh](egs/esc50/run_esc.sh)
- [src/models/__init__.py](src/models/__init__.py)

</details>



## Purpose and Scope

This document details the process of training and evaluating an Audio Spectrogram Transformer (AST) model on the ESC-50 (Environmental Sound Classification) dataset. It covers the dataset preparation, model configuration, training procedure, and the 5-fold cross-validation evaluation methodology. For general information about the AST model architecture, see [AST Model Architecture](#2), and for training details applicable to all datasets, see [Training and Evaluation](#4).

## Dataset Overview

ESC-50 is a labeled collection of 2,000 environmental audio recordings suitable for benchmarking methods of environmental sound classification. The dataset consists of 5-second-long recordings organized into 50 semantic classes (with 40 examples per class) and pre-sorted into 5 folds for cross-validation.

```mermaid
flowchart LR
    subgraph "ESC-50 Dataset"
        A["2,000 Audio Clips<br>5 seconds each"] --> B["50 Classes<br>40 examples per class"]
        B --> C["5 Folds<br>For cross-validation"]
        
        D["Example Classes:"] --> E["Dog bark<br>Rain<br>Sea waves<br>Baby cry<br>Clock tick<br>..."]
    end
```

Sources: [egs/esc50/prep_esc50.py:39-45]()

## Dataset Preparation

The ESC-50 recipe includes a dedicated preparation script that handles downloading, preprocessing, and organizing the dataset for training.

```mermaid
flowchart TD
    A["prep_esc50.py"] --> B["Download ESC-50<br>from GitHub"]
    B --> C["Convert audio to 16kHz<br>using Sox"]
    C --> D["Map class labels<br>to numeric indices"]
    D --> E["Create 5-fold<br>JSON data files"]
    
    E --> F["esc_train_data_1.json<br>esc_eval_data_1.json"]
    E --> G["esc_train_data_2.json<br>esc_eval_data_2.json"]
    E --> H["..."]
    E --> I["esc_train_data_5.json<br>esc_eval_data_5.json"]
    
    J["Data format:"] --> K["{'data': [<br>  {'wav': 'path/to/file.wav',<br>   'labels': '/m/07rwjXX'}<br>]}"]
```

The preparation script performs the following steps:

1. **Dataset Download**: If not already present, downloads ESC-50 from GitHub
2. **Audio Conversion**: Converts all audio files to 16kHz sampling rate
3. **Label Mapping**: Maps textual class labels to numeric indices
4. **Data Splitting**: Creates JSON files for each fold containing:
   - Training data (samples from 4 folds)
   - Evaluation data (samples from the current fold)

Each JSON file contains a list of dictionaries with audio file paths and their corresponding labels.

Sources: [egs/esc50/prep_esc50.py:38-89]()

## Training Workflow

The ESC-50 recipe employs a 5-fold cross-validation approach to ensure robust evaluation. A separate model is trained for each fold, and results are aggregated to produce the final performance metrics.

```mermaid
flowchart TD
    A["run_esc.sh"] --> B["Set hyperparameters"]
    B --> C["Run prep_esc50.py<br>to prepare data"]
    C --> D["Create experiment directory"]
    
    D --> E["Loop through 5 folds"]
    
    E --> F["For fold=1...5"]
    F --> G["Set up fold-specific paths<br>and data files"]
    G --> H["Train AST model<br>using run.py"]
    H --> I["Model evaluated<br>on fold test set"]
    
    I --> J["Repeat for next fold"]
    J --> |"After all folds"| K["Run get_esc_result.py<br>to aggregate results"]
    K --> L["Final accuracy<br>averaged across folds"]
```

Sources: [egs/esc50/run_esc.sh:11-77]()

## Cross-validation Methodology

The ESC-50 dataset is pre-divided into 5 folds. For each fold, the AST model is trained on data from the other 4 folds and evaluated on the current fold. This process is repeated for all 5 folds, and the results are averaged.

```mermaid
flowchart LR
    subgraph "5-fold Cross-validation"
        A["ESC-50<br>2000 samples"] --> B["Fold 1<br>400 samples"]
        A --> C["Fold 2<br>400 samples"]
        A --> D["Fold 3<br>400 samples"]
        A --> E["Fold 4<br>400 samples"]
        A --> F["Fold 5<br>400 samples"]
        
        subgraph "Example: Fold 1 as test set"
            G["Training Set<br>Folds 2,3,4,5<br>1600 samples"] --> H["AST Model"]
            H --- I["Test Set<br>Fold 1<br>400 samples"]
            H --> J["Evaluation<br>Metrics"]
            I --> J
        end
        
        K["Repeat for all folds<br>and average results"]
    end
```

For each fold, the training and evaluation data are defined as follows:
- **Training data**: All samples from the 4 folds not being used for testing
- **Evaluation data**: All samples from the current fold

Sources: [egs/esc50/prep_esc50.py:65-87](), [egs/esc50/run_esc.sh:58-75]()

## Model Configuration and Hyperparameters

The AST model for ESC-50 is configured with specific hyperparameters optimized for environmental sound classification. The default configuration uses both ImageNet and AudioSet pre-training for optimal performance.

```mermaid
flowchart TD
    A["AST Model Configuration"] --> B["Pre-training Options"]
    A --> C["Training Parameters"]
    A --> D["Data Augmentation"]
    A --> E["Optimization Parameters"]
    
    B --> B1["ImageNet pre-training = True"]
    B --> B2["AudioSet pre-training = True"]
    
    C --> C1["Batch size = 48"]
    C --> C2["Epochs = 25"]
    C --> C3["Audio length = 512"]
    C --> C4["Frequency stride = 10"]
    C --> C5["Time stride = 10"]
    
    D --> D1["Frequency masking = 24"]
    D --> D2["Time masking = 96"]
    D --> D3["Mixup = 0"]
    D --> D4["Noise = False"]
    
    E --> E1["Learning rate = 1e-5 (with AudioSet)<br>or 1e-4 (without AudioSet)"]
    E --> E2["Loss function = CE (Cross Entropy)"]
    E --> E3["LR scheduler start = 5"]
    E --> E4["LR scheduler step = 1"]
    E --> E5["LR scheduler decay = 0.85"]
```

Key hyperparameters include:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning rate | 1e-5 or 1e-4 | Depends on whether AudioSet pre-training is used |
| Frequency masking | 24 | Number of frequency bands to mask for SpecAugment |
| Time masking | 96 | Number of time steps to mask for SpecAugment |
| Batch size | 48 | Number of samples per training batch |
| Epochs | 25 | Number of complete passes through the dataset |
| Audio length | 512 | Number of audio frames to use |
| Frequency stride | 10 | Stride for frequency dimension in patch embedding |
| Time stride | 10 | Stride for time dimension in patch embedding |

Sources: [egs/esc50/run_esc.sh:17-46]()

## Command Line Arguments

The ESC-50 recipe executes the main AST training script (`run.py`) with specific command line arguments for each fold:

```
python -W ignore ../../src/run.py \
  --model ast \
  --dataset esc50 \
  --data-train ./data/datafiles/esc_train_data_${fold}.json \
  --data-val ./data/datafiles/esc_eval_data_${fold}.json \
  --exp-dir $exp_dir \
  --label-csv ./data/esc_class_labels_indices.csv \
  --n_class 50 \
  --lr $lr \
  --n-epochs ${epoch} \
  --batch-size $batch_size \
  --save_model False \
  --freqm $freqm \
  --timem $timem \
  ...
```

Sources: [egs/esc50/run_esc.sh:67-74]()

## Running the ESC-50 Recipe

The recipe is designed to be executed with a single command:

```bash
./run_esc.sh
```

This script will:
1. Prepare the ESC-50 dataset (download if needed)
2. Train and evaluate models for all 5 folds
3. Aggregate results across folds

The training progress and results will be saved in the experiment directory: `./exp/test-esc50-f10-t10-impTrue-aspTrue-b48-lr1e-5/`

Sources: [egs/esc50/run_esc.sh:11-77]()

## Result Aggregation

After training and evaluating models for all 5 folds, the script `get_esc_result.py` is executed to aggregate the results:

```mermaid
flowchart LR
    A["get_esc_result.py"] --> B["Load results from<br>all 5 folds"]
    B --> C["Calculate average<br>accuracy across folds"]
    C --> D["Report final<br>performance metrics"]
```

The final result is the average accuracy across all 5 folds, which represents the model's overall performance on the ESC-50 dataset.

Sources: [egs/esc50/run_esc.sh:77]()

## Expected Performance

When trained with the default configuration (including both ImageNet and AudioSet pre-training), the AST model typically achieves state-of-the-art performance on the ESC-50 dataset, with an accuracy exceeding 95% when averaged across all 5 folds.

Note that the performance may vary slightly between runs due to the random initialization of certain model components and the stochastic nature of the optimization process.

---

# Page: Speech Commands Recipe

# Speech Commands Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/audioset/exp/ensemble_m.log](egs/audioset/exp/ensemble_m.log)
- [egs/audioset/exp/ensemble_s.log](egs/audioset/exp/ensemble_s.log)
- [egs/audioset/gen_weight_file.py](egs/audioset/gen_weight_file.py)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv)
- [egs/speechcommands/prep_sc.py](egs/speechcommands/prep_sc.py)
- [egs/speechcommands/run_sc.sh](egs/speechcommands/run_sc.sh)

</details>



This document explains how to use the Audio Spectrogram Transformer (AST) for speech command recognition using the Google Speech Commands dataset. This recipe provides a complete pipeline for downloading, preparing, training, and evaluating AST models on this dataset.

## Overview

The Google Speech Commands dataset contains short (one-second) utterances of 35 common speech commands, such as "yes," "no," "up," "down," and digits. The AST model is applied to this dataset as a multi-class classification task where the goal is to correctly identify which command was spoken.

Sources: [egs/speechcommands/run_sc.sh](), [egs/speechcommands/prep_sc.py]()

## Dataset Preparation

### Dataset Description

The Speech Commands dataset (v0.02) consists of:
- 35 command classes, including digits 0-9, directional commands, and common words
- One-second audio clips from thousands of different speakers
- Pre-defined validation and test splits for fair comparison

### Automated Download and Processing

The recipe includes a script that automatically downloads and prepares the dataset:

```mermaid
flowchart TD
    A["prep_sc.py Script"] --> B["Download Dataset"]
    B --> C["Extract Files"]
    C --> D["Generate Splits"]
    D --> E["Create JSON Files"]
    
    subgraph "Splits"
        F["train_list.txt"]
        G["validation_list.txt"]
        H["testing_list.txt"]
    end
    
    D --> F
    D --> G
    D --> H
    
    E --> I["speechcommand_train_data.json"]
    E --> J["speechcommand_valid_data.json"]
    E --> K["speechcommand_eval_data.json"]
```

The data preparation process:
1. Downloads the Speech Commands v0.02 dataset (if not already present)
2. Extracts the archive into `./data/speech_commands_v0.02/`
3. Uses the official validation and test lists to generate a training list
4. Creates JSON files with absolute paths to audio files and their corresponding labels
5. Ignores background noise samples during processing

Sources: [egs/speechcommands/prep_sc.py:14-119]()

## Training Configuration

The default configuration is defined in the run script with the following key parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `model` | ast | Model architecture |
| `imagenetpretrain` | True | Use ImageNet pretrained weights |
| `audiosetpretrain` | False | No AudioSet pretraining |
| `lr` | 2.5e-4 | Initial learning rate |
| `epoch` | 30 | Number of training epochs |
| `freqm` | 48 | Frequency mask size |
| `timem` | 48 | Time mask size |
| `mixup` | 0.6 | Mixup augmentation alpha |
| `batch_size` | 128 | Training batch size |
| `fstride` | 10 | Frequency stride |
| `tstride` | 10 | Time stride |
| `audio_length` | 128 | Input audio length (frames) |
| `noise` | True | Use noise augmentation |
| `metrics` | acc | Main evaluation metric |
| `loss` | BCE | Loss function |

Sources: [egs/speechcommands/run_sc.sh:18-42]()

## Training Pipeline

The training process follows this sequence:

```mermaid
flowchart TD
    A["run_sc.sh"] --> B["Set Parameters"]
    B --> C["prep_sc.py"]
    C --> D["Create JSON Data Files"]
    D --> E["run.py"]
    
    E --> F["Initialize AST Model"]
    E --> G["Load Speech Commands Data"]
    F --> H["Load ImageNet Pretrained Weights"]
    
    G --> I["Training Loop"]
    H --> I
    
    I --> J["Data Augmentation"]
    J --> K["Forward Pass"]
    K --> L["Compute Loss"]
    L --> M["Backward Pass"]
    M --> N["Update Model"]
    
    I --> O["Periodic Validation"]
    O --> P["Compute Accuracy"]
    P --> Q["Save Checkpoint"]
    
    I --> R["Final Evaluation"]
    R --> S["Test Set Metrics"]
```

Key aspects of the training pipeline:
1. Data augmentation techniques:
   - SpecAugment (frequency/time masking)
   - Mixup augmentation
   - Noise addition
2. Learning rate scheduling:
   - Starts decreasing after epoch 5
   - Decays by a factor of 0.85 every epoch
3. Model checkpointing:
   - Saves the model with the best validation accuracy

Sources: [egs/speechcommands/run_sc.sh:49-64](), [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt:1-102]()

## Model Architecture

The AST model applied to the Speech Commands dataset uses the following configuration:

```mermaid
flowchart LR
    A["Audio Input<br>(1-second clip)"] --> B["Mel Spectrogram<br>(128 frames)"]
    B --> C["Patch Embedding<br>(fstride=10, tstride=10)"]
    C --> D["Transformer Encoder"]
    D --> E["Classification Head<br>(35 classes)"]
    
    subgraph "Data Augmentation"
        F["SpecAugment<br>(freqm=48, timem=48)"]
        G["Mixup<br>(alpha=0.6)"]
        H["Noise Addition"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> C
```

In this configuration:
1. Audio inputs are transformed into mel spectrograms
2. Frequency stride of 10 and time stride of 10 create patches
3. The transformer encoder processes the patched spectrograms
4. The model outputs probabilities for 35 speech command classes

Sources: [egs/speechcommands/run_sc.sh:18-42](), [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt:17-21]()

## Code Integration and File Organization

```mermaid
flowchart TD
    A["egs/speechcommands/run_sc.sh"] --> B["Main Recipe Script"]
    C["egs/speechcommands/prep_sc.py"] --> D["Data Preparation"]
    
    E["src/run.py"] --> F["Main Training Logic"]
    G["src/models/ast_models.py"] --> H["AST Model Definition"]
    I["src/dataloader.py"] --> J["Data Loading Pipeline"]
    
    A --> C
    A --> E
    E --> G
    E --> I
    
    K["data/datafiles/"] --> L["JSON Data Files"]
    M["data/speech_commands_v0.02/"] --> N["Raw Audio Files"]
    
    C --> K
    C --> M
    I --> K
```

The recipe uses these files and directories:
- `run_sc.sh`: Entry point that sets parameters and launches training
- `prep_sc.py`: Downloads and processes the dataset
- `data/speech_commands_v0.02/`: Contains the raw dataset
- `data/datafiles/`: Contains JSON files mapping audio files to labels
- `exp/[experiment_name]/`: Stores experiment outputs including logs and checkpoints

Sources: [egs/speechcommands/run_sc.sh:1-64](), [egs/speechcommands/prep_sc.py:1-120]()

## Training Process and Results

### Training Progression

The model typically trains for 30 epochs, with validation after each epoch. The training progression shows:
1. Rapid improvement in the first few epochs
2. Gradual refinement as training continues
3. Learning rate reduction starting at epoch 5

A typical training progression looks like:

| Epoch | Training Loss | Validation Accuracy | Validation AUC |
|-------|---------------|---------------------|----------------|
| 1     | 0.086         | 0.943               | 0.998          |
| 5     | 0.049         | 0.964               | 0.999          |
| 10    | 0.041         | 0.975               | 0.999          |
| 20    | 0.036         | 0.979               | 0.999          |
| 30    | 0.035         | 0.980               | 0.999          |

Sources: [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv:1-31](), [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt:40-630]()

### Final Performance

With the default configuration, the AST model achieves:
- Test accuracy: ~98.0%
- Test AUC: ~99.9%

This performance is competitive with state-of-the-art results on the Speech Commands dataset.

Sources: [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv:1-5]()

## Running the Recipe

To run the Speech Commands recipe, follow these steps:

1. Clone the repository and set up the environment
2. Navigate to the Speech Commands directory
3. Run the recipe script:
   ```bash
   cd egs/speechcommands
   bash run_sc.sh
   ```

The script automatically:
- Downloads the dataset
- Prepares the data files
- Trains the AST model
- Evaluates performance
- Saves results and model checkpoints

You can modify parameters in the `run_sc.sh` script to experiment with different configurations.

Sources: [egs/speechcommands/run_sc.sh:1-64]()

## Advanced Features

### Model Customization

The recipe allows for customization of various aspects:

1. Patch embedding sizes:
   - Adjust `fstride` and `tstride` to change patch sizes
   - Lower values create more patches (more computation, potentially higher accuracy)
   - Higher values create fewer patches (less computation, potentially lower accuracy)

2. Data augmentation:
   - Modify `freqm` and `timem` to adjust SpecAugment masking
   - Change `mixup` to control the strength of mixup augmentation
   - Toggle `noise` to enable/disable noise augmentation

3. Training dynamics:
   - Adjust learning rate scheduling with `lrscheduler_start`, `lrscheduler_step`, and `lrscheduler_decay`
   - Change batch size to fit your GPU memory or improve training dynamics

Sources: [egs/speechcommands/run_sc.sh:18-42]()

### Using Pre-trained Models

For faster training or better performance, you can use models pre-trained on larger datasets:

1. ImageNet pre-training (default):
   - Set `imagenetpretrain=True` to use weights from visual models

2. AudioSet pre-training:
   - Set `audiosetpretrain=True` to use weights from audio models
   - Requires AudioSet pre-trained model weights

For more information on using pre-trained models, see [Using Pre-trained Models](#8).

Sources: [egs/speechcommands/run_sc.sh:19-21]()

## Troubleshooting

Common issues and solutions:

1. Out of memory errors:
   - Reduce batch size
   - Increase patch stride (fstride/tstride)

2. Poor convergence:
   - Adjust learning rate
   - Increase number of epochs
   - Modify data augmentation parameters

3. Dataset download issues:
   - Manually download the dataset and place it in `./data/speech_commands_v0.02/`
   - Ensure proper permissions for directory creation

Sources: [egs/speechcommands/run_sc.sh:18-42](), [egs/speechcommands/prep_sc.py:14-23]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/audioset/download_models.sh](egs/audioset/download_models.sh)
- [egs/audioset/ensemble.py](egs/audioset/ensemble.py)
- [src/traintest.py](src/traintest.py)

</details>



This document provides a detailed explanation of the advanced features available in the Audio Spectrogram Transformer (AST) repository. It covers techniques that enhance model performance beyond standard training, including weight averaging, model ensembling, and leveraging pre-trained models. For information about the basic AST model architecture, see [AST Model Architecture](#2). For training and evaluation basics, see [Training and Evaluation](#4).

## Weight Averaging (WA)

Weight Averaging is a technique that improves model robustness by averaging model weights from multiple training epochs. AST implements this feature to enhance performance on audio classification tasks.

### Weight Averaging Process

```mermaid
flowchart TD
    A["Model Checkpoints<br>from Multiple Epochs"] --> B["Load Starting<br>Epoch Model"]
    B --> C["Sequentially Add Weights<br>from Subsequent Epochs"]
    C --> D["Divide by Total<br>Number of Models"]
    D --> E["Create Weight-Averaged<br>Model"]
    E --> F["Validate Performance"]
    F --> G["Save Final WA Model<br>audio_model_wa.pth"]
```

AST's implementation of weight averaging:

1. Loads model weights from a sequence of saved checkpoints (from `wa_start` to `wa_end` epochs)
2. Arithmetically averages the weights across these checkpoints
3. Creates a new model with the averaged weights
4. Validates the performance of the weight-averaged model

Weight averaging is controlled through three parameters in the run script:
- `wa`: Boolean flag to enable/disable weight averaging
- `wa_start`: The starting epoch for weight averaging
- `wa_end`: The ending epoch for weight averaging

```bash
# Example configuration in run.sh
wa=true                # Enable weight averaging
wa_start=1             # Start from epoch 1
wa_end=5               # End at epoch 5
```

For AudioSet, weight averaging improves the mAP from 0.450 (single best model) to 0.459 (weight-averaged model).

Sources: [src/traintest.py:340-366](), [README.md:247-270]()

## Model Ensembling

Model ensembling combines multiple trained models to make more accurate predictions. AST supports two ensemble strategies with significant performance improvements over single models.

### Ensemble Strategies and Process

```mermaid
flowchart TD
    A["Multiple Pre-trained<br>AST Models"] --> B["Load Models<br>into Memory"]
    B --> C["Generate Predictions<br>from Each Model"]
    C --> D["Average<br>Prediction Scores"]
    D --> E["Calculate Ensemble<br>Performance Metrics"]
    
    subgraph "AST Ensemble Strategies"
        F["Ensemble-S:<br>3 Models with Same<br>Configuration (fstride=tstride=10)<br>Different Random Seeds"]
        G["Ensemble-M:<br>6 Models with Different<br>Configurations<br>(Varying fstride and tstride values)"]
    end
    
    F -.- A
    G -.- A
```

AST provides two ensemble approaches:

1. **Ensemble-S**: Combines 3 models with identical configuration (fstride=10, tstride=10) but trained with different random seeds
   - Performance: 0.475 mAP on AudioSet (vs. 0.450 mAP for single model)

2. **Ensemble-M**: Combines 6 models with varying configurations:
   - 3 models with fstride=tstride=10 (same as Ensemble-S)
   - 1 model with fstride=tstride=12
   - 1 model with fstride=tstride=14
   - 1 model with fstride=tstride=16
   - Performance: 0.485 mAP on AudioSet

The ensembling process is implemented in `ensemble.py`, which:
1. Loads multiple pre-trained models
2. Generates predictions from each model for the evaluation dataset
3. Averages the prediction scores across all models
4. Calculates and reports performance metrics

Pre-trained models for ensemble experiments can be downloaded using:

```bash
cd ast/egs/audioset
./download_models.sh
```

Sources: [egs/audioset/ensemble.py:24-74](), [README.md:171-191](), [egs/audioset/download_models.sh:1-19]()

## Pre-trained Models

AST provides several pre-trained models to enable transfer learning and quick deployment. These models vary in configuration and performance.

### Available Pre-trained Models

| Model | Configuration | Performance | Use Case |
|-------|--------------|-------------|----------|
| AudioSet WA | fstride=10, tstride=10, with Weight Averaging | 0.459 mAP | General audio classification, transfer learning |
| AudioSet Model 1-3 | fstride=10, tstride=10, without WA | ~0.448-0.450 mAP | Ensemble creation |
| AudioSet Stride-12 | fstride=12, tstride=12 | 0.447 mAP | Ensemble diversity |
| AudioSet Stride-14 | fstride=14, tstride=14 | 0.443 mAP | Ensemble diversity |
| AudioSet Stride-16 | fstride=16, tstride=16 | 0.442 mAP | Ensemble diversity |
| SpeechCommands | fstride=10, tstride=10 | 98.12% accuracy | Speech command recognition |

### Pre-training and Transfer Learning Flow

```mermaid
flowchart TD
    A["Initialization Options"] --> B{"ImageNet Pre-trained?"}
    B -->|"Yes"| C["Load ImageNet<br>Pre-trained Weights"]
    B -->|"No"| D{"AudioSet Pre-trained?"}
    D -->|"Yes"| E["Load AudioSet<br>Pre-trained Weights"]
    D -->|"No"| F["Random Initialization"]
    
    C --> G["AST Model Adjustment<br>for Audio Task"]
    E --> G
    F --> G
    
    G --> H["Fine-tune on<br>Target Dataset"]
    H --> I["AudioSet"]
    H --> J["ESC-50"]
    H --> K["Speech Commands"]
    H --> L["Custom Dataset"]
```

To use a pre-trained AST model:

1. **Direct loading**: Set `audioset_pretrain=True` when creating the model
   ```python
   # Automatically downloads and uses AudioSet pre-trained model
   ast_model = ASTModel(label_dim=num_classes, audioset_pretrain=True)
   ```

2. **Manual loading**: Download a specific model and load it
   ```python
   # Load a specific pre-trained model
   audio_model = ASTModel(label_dim=num_classes)
   audio_model.load_state_dict(torch.load('path/to/pretrained/model.pth'))
   ```

Pre-trained models can be used for:
- Direct inference on audio classification tasks
- Fine-tuning on new datasets (as demonstrated in ESC-50 recipe)
- Creating ensemble models for improved performance

Sources: [README.md:175-193](), [README.md:195-214]()

## Model Checkpoint Ensembling

In addition to model ensembling, AST implements checkpoint ensembling, which combines predictions from model checkpoints at different epochs during training.

### Checkpoint Ensemble Process

```mermaid
flowchart TD
    A["Model Training<br>Epoch by Epoch"] --> B["Save Checkpoint<br>After Each Epoch"]
    B --> C["Generate Predictions<br>from Each Checkpoint"]
    C --> D["Maintain Running Average<br>of Predictions"]
    D --> E["Calculate Performance<br>of Ensemble Prediction"]
    E --> F["Track Best<br>Ensemble Performance"]
```

The checkpoint ensemble process:

1. After each training epoch, predictions are generated for the validation set
2. These predictions are stored in the `predictions_{epoch}.csv` file
3. A cumulative average of predictions is maintained in `cum_predictions.csv`
4. Performance metrics are calculated on the cumulative predictions

The implementation can be found in the `validate_ensemble` function, which:
- Maintains a running average of predictions from each epoch
- Calculates performance metrics on the averaged predictions
- Tracks the best cumulative performance (stored as `best_cum_mAP` or `best_cum_acc`)

This technique provides a form of ensembling without requiring additional training or storage of multiple full models.

Sources: [src/traintest.py:322-338](), [src/traintest.py:169-217]()

## Learning Rate Optimization

AST implements several learning rate optimization techniques to improve training convergence and model performance.

### Learning Rate Strategies

```mermaid
flowchart TD
    A["Learning Rate<br>Optimization"] --> B["Initial Warm-up<br>(First 1000 Steps)"]
    A --> C["Multi-step<br>Decay Schedule"]
    
    B --> D["Gradually Increase LR<br>from 0 to Target LR"]
    C --> E["Reduce LR by Factor<br>at Specific Epochs"]
    
    D --> F["Smooth Transition to<br>Full Learning Rate"]
    E --> G["Prevent Overfitting in<br>Later Training Stages"]
    
    F --> H["Stable Training<br>Optimization"]
    G --> H
```

AST implements the following learning rate strategies:

1. **Warm-up Phase**:
   - Gradually increases learning rate from near-zero to the target value
   - Occurs during the first 1000 training steps
   - Helps stabilize early training when using pre-trained weights

2. **Multi-step Decay Schedule**:
   - Reduces learning rate at specified epochs by a decay factor
   - Controlled by parameters:
     - `lrscheduler_start`: Epoch to start decay
     - `lrscheduler_step`: Interval between decay steps
     - `lrscheduler_decay`: Decay factor (e.g., 0.5 = halving the learning rate)

3. **Dataset-specific Settings**:
   - Different learning rate schedules for each dataset (AudioSet, ESC-50, SpeechCommands)
   - Typically lower learning rates for AST compared to CNN models (10× smaller)

These techniques help AST converge faster and achieve better performance across different audio classification tasks.

Sources: [src/traintest.py:119-124](), [src/traintest.py:61-65](), [README.md:199-200]()

## Using Advanced Features with Custom Datasets

To leverage AST's advanced features with your own datasets, follow these guidelines:

### Implementation Steps

1. **Data Preparation**:
   - Create JSON files with audio paths and labels
   - Calculate normalization statistics for your dataset

2. **Enable Weight Averaging**:
   - Set `wa=true` in your run script
   - Define appropriate `wa_start` and `wa_end` values based on convergence pattern

3. **Model Ensembling**:
   - Train multiple models with different configurations or random seeds
   - Use `ensemble.py` as a template to implement ensembling for your dataset

4. **Transfer Learning with Pre-trained Models**:
   - Initialize with `audioset_pretrain=True` for best results
   - Fine-tune with appropriate learning rate (typically 10× smaller than CNN models)

5. **Learning Rate Optimization**:
   - Enable warm-up if using pre-trained weights
   - Define appropriate learning rate schedule for your dataset size and complexity

### Recommended Settings Table

| Dataset Size | Learning Rate | Batch Size | Weight Averaging | Warm-up |
|--------------|--------------|------------|------------------|---------|
| Small (<10k samples) | 1e-5 to 5e-5 | 16-32 | Start: 5, End: 20 | False |
| Medium (10k-100k) | 5e-5 to 1e-4 | 32-64 | Start: 5, End: 15 | True |
| Large (>100k) | 1e-4 to 2.5e-4 | 48-128 | Start: 1, End: 5 | True |

By combining these advanced features, you can achieve significantly improved performance on your audio classification tasks compared to standard training approaches.

Sources: [README.md:194-214]()

---

# Page: Experiment Results

# Experiment Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/audioset/exp/ensemble_m.log](egs/audioset/exp/ensemble_m.log)
- [egs/audioset/exp/ensemble_s.log](egs/audioset/exp/ensemble_s.log)
- [egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/args.pkl](egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/args.pkl)
- [egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/progress.pkl](egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/progress.pkl)
- [egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv](egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt)
- [egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv](egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv)

</details>



This document presents a comprehensive analysis of experimental results achieved with the Audio Spectrogram Transformer (AST) model across different datasets. It covers performance metrics, training progression, and model comparisons for AudioSet and Speech Commands datasets. For information on the model architecture, see [AST Model Architecture](#2), and for details on the training process, see [Training and Evaluation](#4).

## AudioSet Performance

The AST model was evaluated on the AudioSet dataset using various configurations. Below is the training progression of the best performing model with frequency stride=10 and time stride=10.

```mermaid
flowchart LR
    subgraph "Training Progression (AudioSet)"
        EP1["Epoch 1"] --> EP5["Epoch 5"] --> EP10["Epoch 10"] --> EP15["Epoch 15"] --> EP20["Epoch 20"] --> EP25["Epoch 25"]
        
        EP1 -.- M1["mAP: 0.017"]
        EP5 -.- M5["mAP: 0.236"]
        EP10 -.- M10["mAP: 0.313"]
        EP15 -.- M15["mAP: 0.333"]
        EP20 -.- M20["mAP: 0.335"]
        EP25 -.- M25["mAP: 0.336"]
    end
```

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/progress.pkl`, `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`

### AudioSet Training Configuration

The best performing individual model on AudioSet was trained with the following parameters:

| Parameter | Value |
|-----------|-------|
| Frequency stride | 10 |
| Time stride | 10 |
| Batch size | 12 |
| Learning rate | 5e-5 |
| Optimizer | Adam |
| Loss function | BCE |
| Primary metric | mAP |
| ImageNet pretrained | True |
| AudioSet pretrained | False |
| Mix-up ratio | 0.5 |

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/args.pkl`

### AudioSet Metrics Over Epochs

The training showed consistent improvement over epochs, with diminishing returns after approximately 15 epochs. The best individual model achieved:

- mAP: 0.3357
- AUC: 0.9496
- d-prime: 2.321

```mermaid
graph LR
    subgraph "AudioSet Performance Metrics"
        E["Epochs"] --> M["Metrics"]
        M --> MAP["mAP"]
        M --> AUC["AUC"]
        M --> DP["d-prime"]
        
        E --> LR["Learning Rate"]
        LR --> LR1["Initial: 5e-5"]
        LR --> LR2["Final: 6.25e-6"]
    end
```

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`

### AudioSet Ensemble Results

A significant performance boost was achieved by ensembling multiple models with different configurations. Two ensemble configurations were tested:

#### Small Ensemble (3 Models)
All models used stride=10, but were trained with different random initializations.

| Metric | Value |
|--------|-------|
| mAP | 0.4751 |
| AUC | 0.9794 |
| d-prime | 2.8883 |

#### Large Ensemble (6 Models)
Includes the 3 models from the small ensemble plus additional models with different stride configurations (12, 14, and 16).

| Metric | Value |
|--------|-------|
| mAP | 0.4849 |
| AUC | 0.9810 |
| d-prime | 2.9338 |

```mermaid
flowchart TD
    subgraph "AST Ensemble Architecture"
        M1["Model 1<br>stride=10"] --- ENS["Ensemble<br>Output"]
        M2["Model 2<br>stride=10"] --- ENS
        M3["Model 3<br>stride=10"] --- ENS
        M4["Model 4<br>stride=12"] --- ENS
        M5["Model 5<br>stride=14"] --- ENS
        M6["Model 6<br>stride=16"] --- ENS
    end
    
    ENS --> RES["mAP: 0.4849<br>AUC: 0.9810"]
```

Sources: `egs/audioset/exp/ensemble_s.log`, `egs/audioset/exp/ensemble_m.log`

## Speech Commands Performance

The AST model was also evaluated on the Speech Commands dataset, which is a classification task with 35 classes.

```mermaid
flowchart LR
    subgraph "Training Progression (Speech Commands)"
        EP1["Epoch 1"] --> EP5["Epoch 5"] --> EP10["Epoch 10"] --> EP15["Epoch 15"] --> EP20["Epoch 20"] --> EP25["Epoch 25"] --> EP30["Epoch 30"]
        
        EP1 -.- A1["Acc: 0.943"]
        EP5 -.- A5["Acc: 0.964"]
        EP10 -.- A10["Acc: 0.975"]
        EP15 -.- A15["Acc: 0.978"]
        EP20 -.- A20["Acc: 0.979"]
        EP25 -.- A25["Acc: 0.980"]
        EP30 -.- A30["Acc: 0.980"]
    end
```

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv`, `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt`

### Speech Commands Training Configuration

The Speech Commands model was trained with the following parameters:

| Parameter | Value |
|-----------|-------|
| Frequency stride | 10 |
| Time stride | 10 |
| Batch size | 128 |
| Learning rate | 2.5e-4 |
| Optimizer | Adam with scheduler |
| Loss function | BCEWithLogitsLoss |
| Classes | 35 |
| ImageNet pretrained | True |
| Mix-up ratio | 0.5 |
| Data augmentation | Frequency/time masking, noise addition |

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt`

### Speech Commands Learning Rate Schedule

The training employed a learning rate scheduler that gradually reduced the learning rate:

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        LR1["Initial: 2.5e-4"] --> LR5["Epoch 5: 2.125e-4"]
        LR5 --> LR6["Epoch 6: 1.806e-4"]
        LR6 --> LR7["Epoch 7: 1.535e-4"]
        LR7 --> LR8["Epoch 8: 1.305e-4"]
        LR8 --> LR30["..."]
        LR30 --> LRF["Final: 8.24e-6"]
    end
```

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/log.txt`

### Speech Commands Final Performance

The final model achieved excellent performance on both validation and test sets:

| Dataset | Accuracy | AUC |
|---------|----------|-----|
| Validation | 0.9802 | 0.9997 |
| Test | 0.9813 | 0.9998 |

```mermaid
flowchart TD
    subgraph "Speech Commands Model Evaluation"
        TRN["Training<br>30 epochs"] --> VAL["Validation<br>Acc: 98.02%"]
        TRN --> TST["Test<br>Acc: 98.13%"]
    end
```

Sources: `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/eval_result.csv`

## Performance Comparison and Insights

### Impact of Training Duration

Both datasets show significant improvements in early epochs with diminishing returns later. For AudioSet, most gains occur within the first 15 epochs, while Speech Commands shows rapid improvement in the first 10 epochs.

```mermaid
flowchart TB
    subgraph "Performance vs Training Duration"
        direction LR
        subgraph "AudioSet"
            AS1["Early<br>epochs"] -- "Rapid gain" --> AS2["Mid<br>epochs"] -- "Moderate gain" --> AS3["Late<br>epochs"] -- "Minimal gain" --> ASF["Final<br>mAP: 0.336"]
        end
        
        subgraph "Speech Commands"
            SC1["Early<br>epochs"] -- "Rapid gain" --> SC2["Mid<br>epochs"] -- "Small gain" --> SC3["Late<br>epochs"] -- "Minimal gain" --> SCF["Final<br>Acc: 0.981"]
        end
    end
```

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`, `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv`

### Effect of Model Ensembling

The most significant performance boost for AudioSet came from model ensembling. The large ensemble (6 models) achieved an mAP of 0.4849, which is a 44.4% relative improvement over the best single model (mAP of 0.336).

```mermaid
flowchart LR
    subgraph "Ensemble vs Single Model Performance (AudioSet)"
        S1["Single Model"] --> S1P["mAP: 0.336"]
        S3["Small Ensemble<br>(3 models)"] --> S3P["mAP: 0.475<br>+41.4%"]
        S6["Large Ensemble<br>(6 models)"] --> S6P["mAP: 0.485<br>+44.4%"]
    end
```

Sources: `egs/audioset/exp/ensemble_s.log`, `egs/audioset/exp/ensemble_m.log`

### Impact of Model Architecture Variations

For the large ensemble, different stride configurations were used to capture different aspects of the audio data. Models with smaller strides (10) had slightly better individual performance than models with larger strides (12-16), but combining them provided complementary information.

| Model Configuration | mAP | AUC | d-prime |
|---------------------|-----|-----|---------|
| Stride 10 (Model 1) | 0.4495 | 0.9748 | 2.7662 |
| Stride 10 (Model 2) | 0.4483 | 0.9743 | 2.7553 |
| Stride 10 (Model 3) | 0.4475 | 0.9739 | 2.7451 |
| Stride 12 | 0.4467 | 0.9733 | 2.7322 |
| Stride 14 | 0.4431 | 0.9728 | 2.7196 |
| Stride 16 | 0.4422 | 0.9732 | 2.7306 |
| **6-Model Ensemble** | **0.4849** | **0.9810** | **2.9338** |

Sources: `egs/audioset/exp/ensemble_m.log`

## Key Takeaways

1. **Model Architecture**: The AST model achieves strong performance on both AudioSet (multi-label audio classification) and Speech Commands (single-label audio classification) datasets.

2. **Training Progression**: Performance improvements follow a logarithmic curve, with most gains achieved in early epochs.

3. **Ensembling**: Model ensembling provides substantial performance improvements, especially for the more challenging AudioSet task.

4. **Stride Configurations**: Models with different stride settings capture complementary information, making them effective ensemble components.

5. **Transfer Learning**: All models benefit from ImageNet pretraining, demonstrating effective transfer learning from vision to audio domains.

6. **Learning Rate**: A carefully scheduled learning rate decay helps achieve optimal performance, especially for the Speech Commands dataset.

Sources: `egs/audioset/exp/test-balanced-f10-t10-pTrue-b12-lr5e-5/result.csv`, `egs/speechcommands/exp/test-speechcommands-f10-t10-pTrue-b128-lr2.5e-4/result.csv`, `egs/audioset/exp/ensemble_m.log`

---

# Page: Using Pre-trained Models

# Using Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [egs/audioset/download_models.sh](egs/audioset/download_models.sh)
- [egs/audioset/ensemble.py](egs/audioset/ensemble.py)
- [src/demo.py](src/demo.py)
- [src/models/ast_models.py](src/models/ast_models.py)

</details>



This document provides a comprehensive guide on utilizing pre-trained Audio Spectrogram Transformer (AST) models for both inference and fine-tuning on custom datasets. AST models trained on large datasets like AudioSet and ImageNet can be leveraged to achieve strong performance on downstream audio classification tasks, especially when working with limited data.

For information about training AST models from scratch, see [Training and Evaluation](#4).

## Table of Contents
- [Available Pre-trained Models](#available-pre-trained-models)
- [Loading Pre-trained Models](#loading-pre-trained-models)
- [Using Pre-trained Models for Inference](#using-pre-trained-models-for-inference)
- [Fine-tuning on Custom Datasets](#fine-tuning-on-custom-datasets)
- [Model Ensembling](#model-ensembling)
- [Attention Visualization](#attention-visualization)

## Available Pre-trained Models

The AST repository provides several pre-trained models with different configurations and performance metrics:

| Model | Stride Configuration | Weight Averaging | Performance | Download Link |
|-------|---------------------|------------------|-------------|---------------|
| AudioSet | fstride=10, tstride=10 | Yes | 0.459 mAP | audioset_10_10_0.4593.pth |
| AudioSet | fstride=10, tstride=10 | No (Model 1) | 0.450 mAP | audioset_10_10_0.4495.pth |
| AudioSet | fstride=10, tstride=10 | No (Model 2) | 0.448 mAP | audioset_10_10_0.4483.pth |
| AudioSet | fstride=10, tstride=10 | No (Model 3) | 0.448 mAP | audioset_10_10_0.4475.pth |
| AudioSet | fstride=12, tstride=12 | No | 0.447 mAP | audioset_12_12_0.4467.pth |
| AudioSet | fstride=14, tstride=14 | No | 0.443 mAP | audioset_14_14_0.4431.pth |
| AudioSet | fstride=16, tstride=16 | No | 0.442 mAP | audioset_16_16_0.4422.pth |
| SpeechCommands V2 | fstride=10, tstride=10 | No | 98.12% accuracy | speechcommands_10_10_0.9812.pth |

These models can be downloaded automatically when initializing the AST model with appropriate parameters, or manually using the provided download script.

### Diagram: Pre-trained Model Architecture

```mermaid
flowchart TD
    subgraph "Pre-trained AST Model"
        A["Input Audio Spectrogram"] --> B["Patch Embedding Layer"]
        B --> C["Transformer Encoder"]
        C --> D["Classification Head"]
        D --> E["Output Predictions"]
    end
    
    subgraph "Pre-training Sources"
        F["ImageNet Pretrained Weights"] -.-> |"imagenet_pretrain=True"| B
        G["AudioSet Pretrained Weights"] -.-> |"audioset_pretrain=True"| B
    end
    
    subgraph "Initialization Parameters"
        H["model_size: tiny224/small224/base224/base384"] -.-> B
        I["fstride: Frequency stride for patches"] -.-> B
        J["tstride: Time stride for patches"] -.-> B
    end
```

Sources: [README.md:174-186](), [src/models/ast_models.py:35-46]()

## Loading Pre-trained Models

The AST model is designed to easily load pre-trained weights. You can initialize an AST model with pre-trained weights using the `imagenet_pretrain` and `audioset_pretrain` parameters:

```python
import torch
from models import ASTModel

# Set environment variable to specify where to download/store pre-trained models
import os
os.environ['TORCH_HOME'] = '../pretrained_models'

# Initialize AST model with ImageNet pre-trained weights
ast_model = ASTModel(
    label_dim=527,               # Number of output classes
    input_tdim=100,              # Time dimension of input spectrograms
    input_fdim=128,              # Frequency dimension of input spectrograms
    imagenet_pretrain=True,      # Use ImageNet pre-trained weights
    audioset_pretrain=False,     # Don't use AudioSet pre-trained weights
    model_size='base384'         # Model size (tiny224/small224/base224/base384)
)

# Initialize AST model with both ImageNet and AudioSet pre-trained weights
ast_model_audioset = ASTModel(
    label_dim=527,
    input_tdim=100,
    input_fdim=128,
    imagenet_pretrain=True,      # ImageNet pre-training is required for AudioSet pre-training
    audioset_pretrain=True,      # Use AudioSet pre-trained weights (automatically downloads)
    model_size='base384'         # Only 'base384' supported with audioset_pretrain=True
)
```

### Diagram: AST Model Initialization Process

```mermaid
flowchart TD
    A["ASTModel Constructor"] --> B{"audioset_pretrain?"}
    
    B -->|"No"| C{"imagenet_pretrain?"}
    C -->|"Yes"| D["Load ImageNet Pretrained Weights"]
    C -->|"No"| E["Random Initialization"]
    
    D --> F["Adjust Patch Embedding for Audio"]
    E --> F
    
    B -->|"Yes"| G{"imagenet_pretrain?"}
    G -->|"Yes"| H["Load AudioSet & ImageNet Pretrained Weights"]
    G -->|"No"| I["Error: AudioSet pretraining requires ImageNet pretraining"]
    
    H --> J["Adjust Patch Embedding for Audio"]
    
    F --> K["Return Initialized Model"]
    J --> K
```

Sources: [src/models/ast_models.py:47-154]()

## Using Pre-trained Models for Inference

Once you have loaded a pre-trained model, you can use it for inference on audio spectrograms. Here's how to perform inference with a pre-trained AST model:

```python
import torch
from models import ASTModel
import os

# Set environment variable for pre-trained models
os.environ['TORCH_HOME'] = '../pretrained_models'

# Parameters
input_tdim = 100  # Number of time frames in input spectrogram
label_dim = 527   # Number of classes (527 for AudioSet)

# Create a test input: a batch of 10 spectrograms, each with 100 time frames and 128 frequency bins
# Note: In practice, this would be the spectrograms extracted from your audio files
test_input = torch.rand([10, input_tdim, 128])

# Create an AST model with AudioSet pre-trained weights
ast_model = ASTModel(
    label_dim=label_dim,
    input_tdim=input_tdim,
    imagenet_pretrain=True,
    audioset_pretrain=True
)

# Run inference
with torch.no_grad():
    test_output = ast_model(test_input)

# test_output contains raw logits, apply sigmoid for multi-label classification
predictions = torch.sigmoid(test_output)
```

**Important**: The input spectrogram should be normalized with dataset mean and standard deviation. For AudioSet, you can use:
```python
input_spec = (input_spec + 4.26) / (4.57 * 2)
```

### Diagram: Inference Pipeline

```mermaid
flowchart LR
    A["Audio File"] --> B["Extract Spectrogram\nfreq_bins=128"]
    B --> C["Normalize Spectrogram\nmean=-4.26, std=4.57"]
    C --> D["AST Model\nwith Pre-trained Weights"]
    D --> E["Raw Logits"]
    E --> F["Apply Sigmoid for\nMulti-label Classification"]
    F --> G["Final Predictions"]
```

Sources: [README.md:77-123](), [src/demo.py:1-23]()

## Fine-tuning on Custom Datasets

To fine-tune a pre-trained AST model on your custom dataset, you need to follow these steps:

1. **Prepare your dataset**: Create a JSON file with your dataset structure
2. **Configure the fine-tuning parameters**: Modify run.sh script with appropriate parameters
3. **Run the fine-tuning process**: Execute the training script

### 1. Dataset Preparation

Create a JSON file for your dataset following the format used in ESC-50 and SpeechCommands examples. You can refer to `ast/egs/esc50/prep_esc50.py` and `ast/egs/speechcommands/prep_sc.py` for examples.

### 2. Fine-tuning Configuration

Modify the `run.sh` script with appropriate parameters for your dataset:

```bash
# Dataset-specific parameters
dataset=your_dataset
dataset_mean=-4.27   # Use dataset mean or AudioSet default if unknown
dataset_std=4.57     # Use dataset std or AudioSet default if unknown
target_length=1024   # Number of frames in audio spectrogram
num_mel_bins=128     # Number of mel frequency bins
classes=50           # Number of classes in your dataset

# Model parameters
model_size=base384
fstride=10
tstride=10
imagenet_pretrain=True
audioset_pretrain=True  # Use AudioSet pre-trained model for better performance

# Training parameters
batch_size=12
lr=1e-5              # Use smaller learning rate than CNN models
epochs=25            # May need fewer epochs than training from scratch
mixup=0.5            # Mixup augmentation rate
```

### 3. Run Fine-tuning

Execute the modified run.sh script to start fine-tuning:

```bash
cd ast/egs/your_dataset
./run.sh
```

### Diagram: Fine-tuning Process Flow

```mermaid
flowchart TD
    A["Pre-trained AST Model"] --> B["Initialize with\nImageNet + AudioSet Weights"]
    B --> C["Freeze/Modify Base Layers\n(Optional)"]
    C --> D["Replace Classification Head\nwith New Head for Target Classes"]
    
    E["Custom Dataset"] --> F["Create JSON Dataset Files"]
    F --> G["Dataset with\nSpectrogram Transformation"]
    
    D --> H["Fine-tuning Process"]
    G --> H
    
    H --> I["Learning Rate Scheduler\n(Smaller LR than CNN)"]
    H --> J["Data Augmentation\n(SpecAugment, Mixup)"]
    
    I --> K["Fine-tuned Model\nfor Target Task"]
    J --> K
```

Sources: [README.md:195-211]()

## Model Ensembling

The AST repository provides functionality to ensemble multiple pre-trained models for improved performance. The ensemble approach can achieve up to 0.485 mAP on AudioSet (compared to 0.459 mAP for a single model).

### Types of Ensembles

1. **Ensemble-S**: Ensemble of 3 models trained with the same configuration (fstride=10, tstride=10) but different random seeds, achieving 0.475 mAP.
2. **Ensemble-M**: Ensemble of 6 models with different stride configurations (3 with stride 10, plus models with stride 12, 14, and 16), achieving 0.485 mAP.

### Implementing Ensembling

To use model ensembling:

1. Download the pre-trained models using the provided script:
```bash
cd ast/egs/audioset
./download_models.sh
```

2. Modify the `ensemble.py` script to point to your evaluation data and model paths:
```python
eval_data_path = '/path/to/your/eval_data.json'
mdl_list = [
    '/path/to/audioset_10_10_0.4495.pth',
    '/path/to/audioset_10_10_0.4483.pth',
    '/path/to/audioset_10_10_0.4475.pth'
]
```

3. Run the ensemble script:
```bash
python ensemble.py
```

### Diagram: Model Ensembling Architecture

```mermaid
flowchart TD
    A["Input Audio\nSpectrogram"] --> B["Model 1\nfstride=10, tstride=10"]
    A --> C["Model 2\nfstride=10, tstride=10"]
    A --> D["Model 3\nfstride=10, tstride=10"]
    A --> E["Model 4\nfstride=12, tstride=12"]
    A --> F["Model 5\nfstride=14, tstride=14"]
    A --> G["Model 6\nfstride=16, tstride=16"]
    
    B --> H["Prediction 1"]
    C --> I["Prediction 2"]
    D --> J["Prediction 3"]
    E --> K["Prediction 4"]
    F --> L["Prediction 5"]
    G --> M["Prediction 6"]
    
    H --> N["Average Predictions"]
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Final Ensemble\nPrediction"]
```

Sources: [README.md:171-172](), [egs/audioset/ensemble.py:1-114](), [egs/audioset/download_models.sh:1-19]()

## Attention Visualization

The AST repository provides a Google Colab script for visualizing the attention patterns of pre-trained AST models. This can help in understanding what audio patterns the model is focusing on when making predictions.

To use the attention visualization:

1. Access the Google Colab notebook at: [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YuanGongND/ast/blob/master/colab/AST_Inference_Demo.ipynb)

2. Upload your audio file

3. The notebook will:
   - Convert the audio to a spectrogram
   - Run inference with the pre-trained AST model
   - Visualize the attention weights overlaid on the spectrogram
   - Show the top predicted classes

### Diagram: Attention Visualization Process

```mermaid
flowchart LR
    A["Input Audio File"] --> B["Convert to 16kHz\nMono Channel"]
    B --> C["Extract Mel Spectrogram"]
    C --> D["Pre-trained AST Model"]
    
    D --> E["Class Predictions"]
    D --> F["Attention Weights\nFrom Transformer Layers"]
    
    C --> G["Overlay Attention\non Spectrogram"]
    F --> G
    
    G --> H["Attention Heatmap\nVisualization"]
    E --> I["Top Class\nPredictions"]
```

Sources: [README.md:19-40]()

## Practical Considerations

When using pre-trained AST models, keep these important points in mind:

1. **Audio Sampling Rate**: All pre-trained models use 16kHz audio. Convert your audio to 16kHz before using pre-trained models.

2. **Input Normalization**: Normalize your input spectrograms to match the training distribution:
   - AudioSet: mean=-4.27, std=4.57
   - ESC-50: mean=-6.63, std=5.36
   - SpeechCommands: mean=-6.85, std=5.57

3. **Learning Rate**: When fine-tuning, use a smaller learning rate (10x smaller) than what you would use for CNN models.

4. **Model Size**: Only the 'base384' model size supports AudioSet pre-training.

5. **Input Dimensions**: Ensure your input spectrogram has the correct dimensions:
   - Frequency bins: 128 (standard)
   - Time frames: variable (specify with input_tdim parameter)

Sources: [README.md:192-193](), [src/models/ast_models.py:47-54]()