<!-- source: DeepWiki mcp.deepwiki.com · repo yxlllc/DDSP-SVC · page 3 Training Pipeline · fetched 2026-12-09 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/combsub.yaml](configs/combsub.yaml)
- [data_loaders.py](data_loaders.py)
- [logger/utils.py](logger/utils.py)
- [solver.py](solver.py)

</details>



This page documents the training pipeline for the DDSP-SVC voice conversion system. It covers the complete process from configuration setup to model training, validation, and checkpointing. For information about model architectures, see [Model Architectures](#2), and for inference, see [Inference Systems](#4).

## Overview

The DDSP-SVC training pipeline is a systematic process that prepares data, trains models, and validates performance. The pipeline is designed to be flexible, supporting different model architectures while maintaining a consistent workflow.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Configuration Loading"] --> B["Data Preparation"]
        B --> C["Data Loading"]
        C --> D["Model Initialization"]
        D --> E["Training Loop"]
        E --> F["Validation"]
        F --> G["Model Checkpointing"]
        F --> E
    end
    
    A1["YAML Config Files"] --> A
    B1["Audio Dataset"] --> B
    C1["Data Loaders"] --> C
    D1["Model Architectures"] --> D
    G --> G1["Saved Model Checkpoints"]
```
**Figure: Overview of the DDSP-SVC Training Pipeline**

Sources: [solver.py](), [data_loaders.py](), [configs/combsub.yaml]()

## Configuration Setup

The training pipeline begins with loading configuration parameters from YAML files. These files contain all necessary settings for data preprocessing, model architecture, and training parameters.

### Key Configuration Parameters

| Category | Parameters | Description |
|----------|------------|-------------|
| Data | `f0_extractor`, `sampling_rate`, `block_size`, `duration` | Audio processing parameters |
| Model | `type`, `win_length`, `n_spk` | Model architecture settings |
| Training | `batch_size`, `cache_all_data`, `epochs`, `lr` | Training hyperparameters |
| Environment | `expdir`, `gpu_id` | Environment settings |

The configuration is loaded using the `load_config` function:

```mermaid
flowchart LR
    A["load_config()"] --> B["YAML File"]
    B --> C["DotDict Object"]
    C --> D["Training Pipeline"]
```
**Figure: Configuration Loading Process**

Sources: [logger/utils.py:68-73](), [configs/combsub.yaml]()

## Data Preparation and Loading

### Dataset Structure

The training pipeline expects a specific folder structure for audio data:

```
data/
├── train/
│   ├── audio/
│   ├── f0/
│   ├── volume/
│   └── units/
└── val/
    ├── audio/
    ├── f0/
    ├── volume/
    └── units/
```

Each folder contains preprocessed audio features used during training.

### Data Loading System

The data loading system consists of two main components:
1. `AudioDataset`: A custom PyTorch dataset class that handles loading and preprocessing audio data
2. `get_data_loaders`: A function that creates data loaders for training and validation

```mermaid
classDiagram
    class AudioDataset {
        +path_root
        +waveform_sec
        +sample_rate
        +hop_size
        +paths
        +whole_audio
        +data_buffer
        +__getitem__(file_idx)
        +get_data(name_ext, data_buffer)
        +__len__()
    }
    
    class get_data_loaders {
        +args
        +whole_audio
        +return loader_train, loader_valid
    }
    
    get_data_loaders --> AudioDataset : creates
```
**Figure: Data Loading System Classes**

Sources: [data_loaders.py:52-89](), [data_loaders.py:92-250]()

### Data Loading Process

The data loading process involves several steps:

1. **Initialization**: The `AudioDataset` is initialized with paths to training or validation data.
2. **Feature Loading**: Features (audio, f0, volume, units) are loaded from disk, either all at once or on demand.
3. **Data Batching**: Samples are grouped into batches for efficient training.
4. **Feature Extraction**: During training, random segments are extracted from the audio files.

```mermaid
flowchart TD
    A["get_data_loaders()"] --> B["Create AudioDataset"]
    B --> C["Load Features"]
    C --> |"cache_all_data=True"| D["Cache All Data"]
    C --> |"cache_all_data=False"| E["Load On Demand"]
    D --> F["Create DataLoader"]
    E --> F
    F --> G["Batched Data"]
    
    subgraph "Each Training Iteration"
        H["__getitem__()"] --> I["Select Random Audio Segment"]
        I --> J["Extract Features"]
        J --> K["Return Data Batch"]
    end
    
    G --> H
```
**Figure: Data Loading and Processing Flow**

Sources: [data_loaders.py:52-89](), [data_loaders.py:177-247]()

## Training Process

The training process is managed by the `train` function in [solver.py:69-148](). This function coordinates the entire training loop, including model updates, logging, validation, and checkpointing.

### Training Loop Structure

```mermaid
flowchart TD
    A["train()"] --> B["Initialize Saver"]
    B --> C["Count Model Parameters"]
    C --> D["Start Training Loop"]
    
    D --> E["For each epoch"]
    E --> F["For each batch"]
    
    F --> G["Load Batch Data"]
    G --> H["Forward Pass"]
    H --> I["Calculate Loss"]
    I --> J["Backpropagation"]
    J --> K["Optimizer Step"]
    
    K --> L{"Log Interval?"}
    L --> |"Yes"| M["Log Training Info"]
    L --> |"No"| N{"Validation Interval?"}
    M --> N
    
    N --> |"Yes"| O["Save Checkpoint"]
    N --> |"No"| F
    O --> P["Run Validation"]
    P --> Q["Log Validation Results"]
    Q --> F
```
**Figure: Training Loop Structure**

Sources: [solver.py:69-148]()

### Training Components

1. **Saver**: Manages logging, model saving, and tracking of training progress.
2. **Optimizer**: Updates model parameters based on calculated gradients.
3. **Loss Function**: Computes the loss between generated audio and ground truth.
4. **Model**: The neural network that generates audio based on input features.

### Forward Pass

During training, the model takes four inputs:
- `units`: Content features extracted from the input audio
- `f0`: Fundamental frequency (pitch) information
- `volume`: Volume information
- `spk_id`: Speaker identity

The model outputs:
- `signal`: Generated audio
- Intermediate representations (`s_h`, `s_n`)

```mermaid
flowchart LR
    subgraph "Model Inputs"
        A["units"]
        B["f0"]
        C["volume"]
        D["spk_id"]
    end
    
    subgraph "DDSP Model"
        E["Forward Pass"]
    end
    
    subgraph "Model Outputs"
        F["signal (audio)"]
        G["s_h, s_n (intermediate)"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
```
**Figure: Model Forward Pass**

Sources: [solver.py:93]()

## Validation and Testing

The validation process is handled by the `test` function in [solver.py:9-66](). This function evaluates the model on a separate validation dataset to monitor training progress.

### Validation Process

```mermaid
flowchart TD
    A["test()"] --> B["Set Model to Eval Mode"]
    B --> C["Initialize Metrics"]
    C --> D["For each batch in validation set"]
    
    D --> E["Load Batch Data"]
    E --> F["Forward Pass"]
    F --> G["Calculate Loss"]
    G --> H["Log Audio Samples"]
    
    H --> I["Calculate Average Loss"]
    I --> J["Calculate Real-Time Factor"]
    J --> K["Return Validation Loss"]
```
**Figure: Validation Process**

Sources: [solver.py:9-66]()

### Key Metrics

During validation, several metrics are tracked:
- **Loss**: The reconstruction loss between generated and ground-truth audio
- **Real-Time Factor (RTF)**: The ratio of processing time to audio duration, indicating inference speed

## Model Checkpointing

Model checkpoints are saved at regular intervals during training, allowing for recovery from interruptions and providing snapshots of model performance over time.

### Checkpointing Process

```mermaid
flowchart TD
    A["Training Loop"] --> B{"Validation Interval?"}
    B --> |"No"| A
    B --> |"Yes"| C["Save Model Checkpoint"]
    C --> D["Run Validation"]
    D --> A
    
    C --> E["Model State Dict"]
    C --> F["Optimizer State Dict (optional)"]
    C --> G["Global Step"]
    
    E --> H["Checkpoint File"]
    F --> H
    G --> H
```
**Figure: Model Checkpointing Process**

Sources: [solver.py:129-130](), [logger/utils.py:97-122]()

### Checkpoint Structure

Each checkpoint includes:
- **Model state dict**: The weights of the model
- **Optimizer state dict** (optional): The state of the optimizer
- **Global step**: The current training step

## Practical Training Guide

### Starting Training

Training is initiated by calling the `train` function with appropriate arguments:
- Configuration parameters
- Model instance
- Optimizer
- Loss function
- Training and validation data loaders

### Training Configuration Examples

For training a CombSub model, the configuration would include:

```yaml
# Model type
model:
  type: 'CombSubSuperFast'
  win_length: 2048
  n_spk: 1

# Training settings
train:
  batch_size: 24
  cache_all_data: true
  cache_device: 'cpu'
  cache_fp16: true
  epochs: 100000
  interval_log: 10
  interval_val: 2000
  lr: 0.0005
```

### Common Training Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `batch_size` | Number of samples per batch | 16-32 |
| `lr` | Learning rate | 0.0001-0.001 |
| `cache_all_data` | Whether to cache all data in memory | true/false |
| `cache_device` | Device for caching data | 'cpu'/'cuda' |
| `epochs` | Maximum number of training epochs | 100-1000+ |
| `interval_val` | Steps between validation | 1000-5000 |

Sources: [configs/combsub.yaml:33-44]()

## Conclusion

The DDSP-SVC training pipeline provides a robust framework for training voice conversion models. Its modular design allows for flexibility in model architecture and training configuration while maintaining a consistent workflow for data loading, training, validation, and checkpointing.

For information about specific model architectures, see [Model Architectures](#2), and for using trained models for inference, see [Inference Systems](#4).

---

