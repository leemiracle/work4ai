<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 4 Training Pipeline · fetched 2026-11-25 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model_version](model_version)
- [torch/rnnoise/train_rnnoise.py](torch/rnnoise/train_rnnoise.py)
- [training/bin2hdf5.py](training/bin2hdf5.py)
- [training/rnn_train.py](training/rnn_train.py)

</details>



This document provides a technical overview of the RNNoise model training pipeline, detailing the process from data preparation through model deployment. The training pipeline converts speech and noise datasets into a deployable neural network model for real-time noise suppression.

For detailed information about specific components of the training pipeline:
- Feature extraction process: see [Feature Extraction](#4.1)
- PyTorch training implementation: see [Model Training with PyTorch](#4.2) 
- Model conversion to C: see [Model Conversion and Deployment](#4.3)

## Training Pipeline Overview

The RNNoise training pipeline follows a sequence of stages that transform raw audio data into an optimized noise suppression model:

```mermaid
flowchart TD
    A["Clean Speech Data"] --> C["Feature Extraction"]
    B["Noise Samples"] --> C
    C --> D["Feature Files (.f32)"]
    D --> E["PyTorch Training Script"]
    E --> F["Trained Model Checkpoints (.pth)"]
    F --> G["Model Conversion to C"]
    G --> H["model_version Hash Generation"]
    G --> I["RNNoise Library Integration"]
```

The training pipeline begins with the preparation of training data by combining clean speech samples with various noise types. These audio samples undergo feature extraction to create binary feature files. The PyTorch training script (`train_rnnoise.py`) processes these features to train a recurrent neural network model. The resulting model is then converted to C code for integration into the RNNoise library.

Sources: [torch/rnnoise/train_rnnoise.py:28-46](), [model_version:1-2]()

## Data Preparation and Feature Extraction

The training pipeline requires a dataset of processed features extracted from audio samples:

```mermaid
flowchart LR
    A["Audio Samples"] --> B["Signal Processing"]
    B --> C["Feature Extraction"]
    C --> D["Binary Feature Files (.f32)"]
    D --> E["RNNoiseDataset Class"]
    E --> F["Training Pipeline"]
```

The feature files created during extraction contain 98-dimensional vectors for each audio frame, structured as:
- First 65 dimensions: Input features derived from audio analysis
- Next 32 dimensions: Target gain values (ideal noise suppression)
- Final dimension: Voice Activity Detection (VAD) label

The `RNNoiseDataset` class loads these features from binary files and organizes them into sequences for training.

Sources: [torch/rnnoise/train_rnnoise.py:65-84](), [training/bin2hdf5.py:1-14]()

## Model Architecture

The RNNoise neural network model is designed to predict optimal gain values for noise suppression:

```mermaid
classDiagram
    class RNNoise {
        +forward(features, states)
        +predict_gain()
        +predict_vad()
        -cond_size: int
        -gru_size: int
    }
    
    class GRULayers {
        +states: list
        +process(input)
    }
    
    class OutputLayers {
        +gain_output: predict_gain()
        +vad_output: predict_vad()
    }
    
    RNNoise --> GRULayers : uses
    RNNoise --> OutputLayers : produces
```

The PyTorch model architecture is configured with two primary parameters:
- `cond_size`: Controls the conditioning size (default: 128)
- `gru_size`: Controls the GRU layer size (default: 384)

The model processes input features through recurrent layers to predict:
1. Gain values for frequency bands (noise suppression)
2. Voice activity detection probability

Sources: [torch/rnnoise/train_rnnoise.py:97-108]()

## Training Process

The training process uses PyTorch to optimize the RNNoise model parameters:

```mermaid
flowchart TD
    A["RNNoiseDataset.load_data()"] --> B["batch_processing"]
    B --> C["model.forward()"]
    C --> D["compute_loss()"]
    D --> E["loss.backward()"]
    E --> F["optimizer.step()"]
    F --> G["scheduler.step()"]
    G --> H["checkpoint_save()"]
```

Key components of the training implementation:

| Component | Description | Implementation |
|-----------|-------------|---------------|
| Dataset | Loads feature data from binary files | `RNNoiseDataset` class |
| Model | Neural network architecture | `rnnoise.RNNoise` model |
| Optimizer | Optimizes model parameters | `AdamW` with configurable learning rate |
| Loss Functions | Measures prediction errors | Gain loss and VAD loss functions |
| Learning Rate Scheduler | Adjusts learning rate | `LambdaLR` with decay factor |
| Checkpointing | Saves model state | Periodic `.pth` file saving |

The training process computes two types of losses:
1. **Gain Loss**: Measures the error in predicted gain values with perceptual weighting
2. **VAD Loss**: Measures the error in voice activity detection

Sources: [torch/rnnoise/train_rnnoise.py:120-178]()

## Training Configuration

The PyTorch training script provides a command-line interface with numerous parameters for customizing the training process:

```mermaid
classDiagram
    class TrainingArguments {
        +features: str
        +output: str
        +suffix: str
        +cuda_visible_devices: str
        +cond_size: int
        +gru_size: int
        +batch_size: int
        +lr: float
        +epochs: int
        +sequence_length: int
        +lr_decay: float
        +gamma: float
        +sparse: bool
    }
```

Important training parameters include:
- `batch_size`: Number of sequences processed in parallel (default: 128)
- `lr`: Learning rate (default: 1e-3)
- `epochs`: Number of training epochs (default: 200)
- `sequence_length`: Number of consecutive frames in a sequence (default: 2000)
- `gamma`: Perceptual exponent for loss calculation (default: 0.25)

Sources: [torch/rnnoise/train_rnnoise.py:38-61](), [torch/rnnoise/train_rnnoise.py:90-95]()

## Model Deployment

After training, the model is converted from PyTorch format to a C implementation for use in the RNNoise library:

```mermaid
flowchart LR
    A["Trained Model (.pth)"] --> B["Weight Extraction"]
    B --> C["C Weight Arrays"]
    C --> D["model_version SHA-256 Hash"]
    C --> E["Integration Methods"]
    E --> F["Static Embedding"]
    E --> G["Runtime Loading"]
    F --> H["librnnoise.so Library"]
    G --> H
```

The conversion process:
1. Extracts trained weights from PyTorch checkpoints
2. Converts them to C arrays compatible with the RNNoise runtime
3. Generates a SHA-256 hash stored in `model_version` to track model versions
4. Integrates the weights into the C library

The RNNoise library supports two deployment methods:
1. **Static Embedding**: Model weights compiled directly into the library
2. **Runtime Loading**: Model weights loaded from external files at runtime

Sources: [model_version:1-2]()

## Legacy Training System

For historical context, RNNoise also includes an older Keras-based training system that preceded the PyTorch implementation:

```mermaid
flowchart LR
    A["Feature Data"] --> B["bin2hdf5.py"]
    B --> C["HDF5 Dataset"]
    C --> D["Keras Model"]
    D --> E["trained_weights.hdf5"]
```

The Keras implementation uses a similar architecture but with different hyperparameters and training mechanisms. The feature data is first converted to HDF5 format using the `bin2hdf5.py` utility before being fed to the Keras training script.

Sources: [training/rnn_train.py:1-117](), [training/bin2hdf5.py:1-14]()

## Training Pipeline Command Line Interface

The PyTorch training script is invoked via command line:

```
python train_rnnoise.py features output [options]
```

Where:
- `features`: Path to feature file in .f32 format
- `output`: Directory where model checkpoints will be saved

The script creates an output directory structure with:
- `checkpoints/`: Directory containing model checkpoints saved during training
- `rnnoise_{suffix}_{epoch}.pth`: Checkpoint files with model weights and training state

Training progress is displayed with a progress bar showing:
- Current epoch
- Loss values (total loss, gain loss, VAD loss)

Sources: [torch/rnnoise/train_rnnoise.py:38-46](), [torch/rnnoise/train_rnnoise.py:174-178]()

---

