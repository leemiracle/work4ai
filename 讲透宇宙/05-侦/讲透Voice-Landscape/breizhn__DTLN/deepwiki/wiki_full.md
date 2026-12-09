# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the Dual-signal Transformation LSTM Network (DTLN) repository, a real-time noise suppression system implemented in TensorFlow 2.x. DTLN is designed to remove background noise from speech signals while maintaining speech quality and intelligibility.

## Purpose and Scope

The DTLN repository contains:
1. A neural network architecture for speech enhancement
2. Training and evaluation scripts
3. Pretrained models in various formats (SavedModel, TF-lite, ONNX)
4. Real-time processing implementations
5. Model conversion utilities

For detailed information about the DTLN model architecture, see [DTLN Model Architecture](#2). For deployment options, see [Model Deployment](#3).

Sources: [README.md:1-15](), [README.md:128-152]()

## System Overview

DTLN combines two signal transformation approaches in a stacked network architecture:
1. Short-time Fourier transform (STFT) for processing in the frequency domain
2. A learned analysis and synthesis basis for capturing additional signal characteristics

This dual-signal approach enables robust extraction of information from magnitude spectra while incorporating phase information from the learned feature basis.

```mermaid
flowchart TD
    subgraph "DTLN System"
        A["Audio Input"] --> B["DTLN Model"]
        B --> C["Audio Output"]
        
        subgraph "DTLN_model.py"
            D["First Stage (STFT-based)"] --> E["Second Stage (Learned basis)"]
        end
        
        B --> D
        E --> C
    end
```

Sources: [README.md:9-13](), [README.md:130-131]()

## Key Features

- **Real-time processing**: One frame in, one frame out with low latency
- **Compact model**: Less than one million parameters
- **Cross-platform compatibility**: Deployable on various platforms from servers to Raspberry Pi
- **Multiple model formats**: SavedModel, TF-lite, and ONNX for different deployment scenarios

Sources: [README.md:3-4](), [README.md:12]()

## Performance

DTLN achieves competitive results in noise suppression tasks:

| Model | PESQ [mos] | STOI [%] | SI-SDR [dB] |
|-------|------------|----------|-------------|
| Unprocessed | 2.45 | 91.52 | 9.07 |
| DTLN (500h) | 3.04 | 94.76 | 16.34 |
| DTLN norm (40h) | 3.05 | 94.57 | 16.88 |

The model is capable of real-time processing even on resource-constrained devices:

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, execution time must be below 8 ms (the block shift duration).

Sources: [README.md:72-93](), [README.md:99-108]()

## Repository Structure

```mermaid
flowchart TD
    subgraph "Core Components"
        A["DTLN_model.py"] --> B["Model Definition"]
        A --> C["Training Routines"]
        A --> D["Data Generator"]
    end
    
    subgraph "Processing Scripts"
        E["run_training.py"] --> F["Training Script"]
        G["run_evaluation.py"] --> H["Batch Processing"]
        I["real_time_processing.py"] --> J["SavedModel Inference"]
        K["real_time_processing_tf_lite.py"] --> L["TF-Lite Inference"]
        M["real_time_dtln_audio.py"] --> N["Live Audio Processing"]
        O["real_time_processing_onnx.py"] --> P["ONNX Inference"]
        Q["measure_execution_time.py"] --> R["Performance Benchmarking"]
    end
    
    subgraph "Conversion Tools"
        S["convert_weights_to_saved_model.py"] --> T[".h5 to SavedModel"]
        U["convert_weights_to_tf_lite.py"] --> V[".h5 to TF-Lite"]
        W["convert_weights_to_onnx.py"] --> X[".h5 to ONNX"]
    end
    
    subgraph "Pretrained Models"
        Y["model.h5/DTLN_norm_*.h5"] --> Z["Keras Models"]
        AA["dtln_saved_model"] --> AB["SavedModel Format"]
        AC["model_*.tflite"] --> AD["TF-Lite Models"]
        AE["model_*.onnx"] --> AF["ONNX Models"]
    end
```

Sources: [README.md:128-152]()

## Model Workflow

The DTLN system follows a typical workflow from training to deployment:

```mermaid
flowchart LR
    A["Training Data"] --> B["run_training.py"]
    B --> C["Trained Model (.h5)"]
    
    C --> D["run_evaluation.py"]
    D --> E["Batch Processing"]
    
    C --> F["Model Conversion"]
    
    F --> G["SavedModel Format"]
    F --> H["TF-lite Format"]
    F --> I["ONNX Format"]
    
    G --> J["real_time_processing.py"]
    H --> K["real_time_processing_tf_lite.py"]
    H --> L["real_time_dtln_audio.py"]
    I --> M["real_time_processing_onnx.py"]
```

Sources: [README.md:130-152]()

## Real-Time Processing Pipeline

The real-time processing pipeline operates on audio blocks with the following characteristics:
- Fixed sampling rate: 16 kHz
- Block length: 32 ms
- Block shift: 8 ms
- Input-output delay: 32 ms

```mermaid
flowchart LR
    A["Audio Input Block"] --> B["First Stage (STFT)"]
    B --> C["Second Stage (Learned Basis)"]
    C --> D["Enhanced Audio Block"]
    
    E["LSTM States"] --> B
    B --> F["Updated LSTM States"]
    F --> E
    
    G["LSTM States"] --> C
    C --> H["Updated LSTM States"]
    H --> G
```

Sources: [README.md:249-258]()

## Usage Examples

The repository provides several ways to use the DTLN model:

1. **Batch processing** of audio files:
   ```
   python run_evaluation.py -i /path/to/input -o /path/for/processed -m ./pretrained_model/model.h5
   ```

2. **Real-time processing** with various model formats:
   - SavedModel: `real_time_processing.py`
   - TF-lite: `real_time_processing_tf_lite.py`
   - ONNX: `real_time_processing_onnx.py`

3. **Live audio processing** with sounddevice and TF-lite:
   ```
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx
   ```

Sources: [README.md:134-137](), [README.md:249-258](), [README.md:264-286]()

## License and Citation

The DTLN repository is licensed under the MIT license. If you use DTLN in your research, please cite the original paper:

```
@inproceedings{Westhausen2020,
  author={Nils L. Westhausen and Bernd T. Meyer},
  title={{Dual-Signal Transformation LSTM Network for Real-Time Noise Suppression}},
  year=2020,
  booktitle={Proc. Interspeech 2020},
  pages={2477--2481},
  doi={10.21437/Interspeech.2020-2631},
  url={http://dx.doi.org/10.21437/Interspeech.2020-2631}
}
```

Sources: [README.md:30-50](), [LICENSE:1-22]()

---

# Page: DTLN Model Architecture

# DTLN Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DTLN_model.py](DTLN_model.py)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document explains the core architecture of the Dual-Signal Transformation LSTM Network (DTLN) model, which is designed for real-time noise suppression in audio signals. The DTLN model combines two signal transformation approaches in a stacked network to effectively separate speech from noise.

For information about model deployment options, see [Model Deployment](#3).

## Overview

The DTLN model is a dual-stage neural network that processes audio in frames and employs two different signal transformations:

1. A Short-Time Fourier Transform (STFT) based first stage
2. A learned feature representation based second stage

This dual approach allows the model to leverage both spectral magnitude information and phase information for more effective noise suppression.

```mermaid
flowchart TD
    subgraph "DTLN Model Architecture"
        A["Audio Input"] --> B["First Stage (STFT-based)"]
        B --> C["Second Stage (Learned Transform)"]
        C --> D["Enhanced Audio Output"]
        
        subgraph "First Stage"
            B1["STFT"] --> B2["Magnitude Extraction"]
            B2 --> B3["Optional Normalization"]
            B3 --> B4["LSTM Network"]
            B4 --> B5["Mask Estimation"]
            B5 --> B6["Mask Application"]
            B6 --> B7["ISTFT"]
        end
        
        subgraph "Second Stage"
            C1["Learned Analysis (Conv1D)"] --> C2["Normalization"]
            C2 --> C3["LSTM Network"]
            C3 --> C4["Mask Estimation"]
            C4 --> C5["Mask Application"]
            C5 --> C6["Learned Synthesis (Conv1D)"]
        end
    end
```

Sources: [DTLN_model.py:322-366](), [README.md:12-13]()

## Core Components

The DTLN model consists of several key components that work together to process audio signals:

### Model Class

The `DTLN_model` class in [DTLN_model.py:123-582]() is the main class that defines the model architecture, training procedures, and conversion utilities. It contains methods for building the model, compiling it, training it, and converting it to different formats for deployment.

### Signal Transformation Layers

The model uses several helper layers for signal transformation:

1. **STFT Layer**: Converts time-domain signals to frequency domain using Short-Time Fourier Transform
2. **FFT Layer**: Performs real Fast Fourier Transform on individual frames
3. **IFFT Layer**: Converts frequency domain signals back to time domain
4. **Overlap-Add Layer**: Reconstructs continuous waveform from framed signals

```mermaid
flowchart LR
    A["Time Domain Input"] --> B["stftLayer/fftLayer"]
    B --> C["Magnitude"] & D["Phase"]
    C --> E["Processing"]
    E --> F["Processed Magnitude"]
    F & D --> G["ifftLayer"]
    G --> H["Time Domain Frames"]
    H --> I["overlapAddLayer"]
    I --> J["Time Domain Output"]
```

Sources: [DTLN_model.py:203-260]()

### Separation Kernels

The separation kernels are the core processing units of the DTLN model. They consist of:

1. **LSTM Layers**: Process sequential data and capture temporal dependencies
2. **Dropout Layers**: Provide regularization to prevent overfitting
3. **Dense Layer**: Generates the mask values
4. **Activation Layer**: Applies sigmoid activation to produce mask values between 0 and 1

The model uses two separation kernels, one for each stage of processing.

```mermaid
flowchart TD
    A["Input Features"] --> B["LSTM Layer 1"]
    B --> C["Dropout"]
    C --> D["LSTM Layer 2"]
    D --> E["Dense Layer"]
    E --> F["Activation (sigmoid)"]
    F --> G["Mask Output"]
```

Sources: [DTLN_model.py:264-320]()

### Instant Layer Normalization

The `InstantLayerNormalization` class implements channel-wise layer normalization, which helps stabilize the training process and makes the model more robust to input variations. This normalization is applied to both stages of the model.

```mermaid
flowchart LR
    A["Input Features"] --> B["Calculate Mean"]
    A --> C["Calculate Variance"]
    B & C --> D["Normalize"]
    D --> E["Scale (gamma)"]
    E --> F["Shift (beta)"]
    F --> G["Normalized Output"]
```

Sources: [DTLN_model.py:586-638]()

## Model Architecture Details

### Input and Output

- **Input**: Time-domain audio signal with shape `(batch_size, samples)`
- **Output**: Enhanced time-domain audio signal with the same shape

### First Stage (STFT-based)

1. The input audio is transformed to the frequency domain using STFT
2. Magnitude and phase information are extracted
3. Optionally, log magnitude is normalized using Instant Layer Normalization
4. A separation kernel processes the magnitude to estimate a mask
5. The mask is applied to the original magnitude
6. The modified magnitude and original phase are transformed back to time domain

### Second Stage (Learned Transform)

1. The output from the first stage is transformed using a learned analysis basis (Conv1D)
2. The transformed features are normalized using Instant Layer Normalization
3. A separation kernel processes these features to estimate a mask
4. The mask is applied to the transformed features
5. The masked features are transformed back to time domain using a learned synthesis basis (Conv1D)

```mermaid
flowchart TD
    subgraph "Model Building"
        A["time_dat (Input)"] --> B["stftLayer (Lambda)"]
        B --> C["mag, angle"]
        
        C --> D{"norm_stft?"}
        D -->|"Yes"| E["InstantLayerNormalization"]
        D -->|"No"| F["mag_norm = mag"]
        
        E & F --> G["seperation_kernel"]
        G --> H["mask_1"]
        
        H & C --> I["Multiply"]
        I --> J["estimated_mag"]
        
        J & C --> K["ifftLayer (Lambda)"]
        K --> L["estimated_frames_1"]
        
        L --> M["Conv1D (encoder)"]
        M --> N["encoded_frames"]
        
        N --> O["InstantLayerNormalization"]
        O --> P["seperation_kernel"]
        P --> Q["mask_2"]
        
        Q & N --> R["Multiply"]
        R --> S["estimated"]
        
        S --> T["Conv1D (decoder)"]
        T --> U["decoded_frames"]
        
        U --> V["overlapAddLayer (Lambda)"]
        V --> W["estimated_sig (Output)"]
    end
```

Sources: [DTLN_model.py:322-366]()

## Model Parameters

The DTLN model has several configurable parameters that affect its architecture and performance:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `fs` | 16000 | Sampling rate in Hz |
| `batchsize` | 32 | Batch size for training |
| `len_samples` | 15 | Length of audio snippets in seconds |
| `activation` | 'sigmoid' | Activation function for mask generation |
| `numUnits` | 128 | Number of units in LSTM layers |
| `numLayer` | 2 | Number of LSTM layers in each separation kernel |
| `blockLen` | 512 | Block length for STFT in samples |
| `block_shift` | 128 | Block shift for STFT in samples |
| `dropout` | 0.25 | Dropout rate for regularization |
| `lr` | 1e-3 | Learning rate for Adam optimizer |
| `max_epochs` | 200 | Maximum number of training epochs |
| `encoder_size` | 256 | Size of the learned feature representation |

Sources: [DTLN_model.py:133-150]()

## Stateful Model for Real-Time Processing

For real-time processing, DTLN provides a stateful model variant that can process audio frame by frame while maintaining the LSTM states between frames. This is essential for continuous audio processing without artifacts at frame boundaries.

```mermaid
flowchart TD
    A["Audio Frame Input"] --> B["Process Frame"]
    B --> C["Enhanced Frame Output"]
    D["LSTM States"] --> B
    B --> E["Updated LSTM States"]
    E --> D
```

The stateful model is built using the `build_DTLN_model_stateful` method, which creates a model that takes a single frame of audio as input and produces a single enhanced frame as output.

Sources: [DTLN_model.py:368-404]()

## Model Variants

The DTLN model supports two main variants:

1. **Standard DTLN**: Uses raw magnitude spectrograms as input to the first separation kernel
2. **Normalized DTLN**: Applies log transformation and normalization to the magnitude spectrograms, making the model more robust to level variations

The normalized variant can be enabled by setting the `norm_stft` parameter to `True` when building the model.

Sources: [DTLN_model.py:322-366](), [README.md:92-93]()

## Model Conversion for Deployment

The DTLN model can be converted to different formats for deployment:

1. **SavedModel**: TensorFlow's format for deployment, created using the `create_saved_model` method
2. **TF-Lite**: Optimized for mobile and embedded devices, created using the `create_tf_lite_model` method
3. **ONNX**: Cross-platform format for deployment on various platforms

For TF-Lite and ONNX formats, the model is split into two separate models (one for each stage) due to limitations in handling complex numbers and LSTM states.

For more details on model deployment options, see [Model Deployment](#3).

Sources: [DTLN_model.py:417-517](), [README.md:139-151]()

## Training Process

The DTLN model is trained using the `train_model` method, which sets up data generators, callbacks, and training parameters. The training process uses:

1. **SNR Cost Function**: Optimizes the Signal-to-Noise Ratio
2. **Adam Optimizer**: With gradient clipping to prevent exploding gradients
3. **Callbacks**: For learning rate reduction, early stopping, and model checkpointing

For more information on training data preparation, see [Training Data Preparation](#5).

Sources: [DTLN_model.py:520-582](), [DTLN_model.py:163-195]()

## Performance Characteristics

The DTLN model achieves competitive performance in noise suppression while maintaining real-time capability:

- **PESQ**: 3.04 MOS (Mean Opinion Score)
- **STOI**: 94.76% (Short-Time Objective Intelligibility)
- **SI-SDR**: 16.34 dB (Scale-Invariant Signal-to-Distortion Ratio)

The model is designed to be lightweight, with less than one million parameters, making it suitable for deployment on resource-constrained devices like the Raspberry Pi.

Sources: [README.md:73-93]()

## Execution Time

The execution time of the DTLN model varies depending on the hardware and the model format:

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift).

Sources: [README.md:99-108]()

---

# Page: Audio Generator

# Audio Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DTLN_model.py](DTLN_model.py)

</details>



The `audio_generator` class is a core component of the DTLN (Dual-Signal Transformation LSTM Network) system that creates TensorFlow datasets from audio files for training and validation. It handles the loading, processing, and batching of audio data to feed into the neural network during training.

This document covers the implementation and usage of the audio generator component. For information about the overall DTLN model architecture, see [DTLN Model Architecture](#2).

## Purpose and Functionality

The `audio_generator` class serves several key functions:

1. Scanning directories to find audio files
2. Counting samples in the dataset
3. Creating data generators that yield chunks of audio data
4. Converting these generators into TensorFlow dataset objects
5. Supporting both training (with shuffling) and validation modes

Sources: [DTLN_model.py:30-117]()

## Class Structure and Implementation

```mermaid
classDiagram
    class "audio_generator" {
        +path_to_input: str
        +path_to_s1: str
        +len_of_samples: int
        +fs: int
        +train_flag: bool
        +file_names: list
        +total_samples: int
        +tf_data_set: tf.data.Dataset
        +__init__(path_to_input, path_to_s1, len_of_samples, fs, train_flag)
        +count_samples()
        +create_generator()
        +create_tf_data_obj()
    }
```

The `audio_generator` class is defined in [DTLN_model.py:30-117]() and contains three main methods:

1. `count_samples()`: Lists all WAV files and counts the total number of samples
2. `create_generator()`: Creates an iterator that yields audio chunks
3. `create_tf_data_obj()`: Converts the generator into a TensorFlow dataset

Sources: [DTLN_model.py:30-117]()

## Data Flow

```mermaid
flowchart TD
    A["Input Directory\n(Noisy Audio)"] --> C["audio_generator"]
    B["Target Directory\n(Clean Speech)"] --> C
    C --> D["count_samples()"]
    D --> E["create_generator()"]
    E --> F["create_tf_data_obj()"]
    F --> G["tf.data.Dataset"]
    G --> H["Model Training"]
    
    subgraph "Audio Generator Internals"
        D --> |"Counts total samples"| I["total_samples"]
        E --> |"Yields chunks"| J["(in_dat, tar_dat)"]
        J --> |"Convert to"| F
    end
```

Sources: [DTLN_model.py:30-117](), [DTLN_model.py:520-582]()

## Initialization and Configuration

The `audio_generator` is initialized with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `path_to_input` | string | Path to directory containing noisy audio files |
| `path_to_s1` | string | Path to directory containing clean speech files |
| `len_of_samples` | int | Length of audio chunks in samples |
| `fs` | int | Sampling rate of the audio files |
| `train_flag` | bool | Flag to activate shuffling of files (for training) |

Upon initialization, the class automatically calls `count_samples()` and `create_tf_data_obj()` to prepare the dataset.

Sources: [DTLN_model.py:36-56]()

## Sample Counting Process

The `count_samples()` method:

1. Lists all WAV files in the input directory using `fnmatch.filter()`
2. For each file, reads its metadata using `WavInfoReader`
3. Calculates how many complete chunks of size `len_of_samples` can be extracted
4. Accumulates this count in `total_samples`

This count is later used to determine the number of steps per epoch during training.

Sources: [DTLN_model.py:58-70]()

## Generator Creation

```mermaid
flowchart TD
    A["create_generator()"] --> B{"train_flag?"}
    B -->|"True"| C["Shuffle file_names"]
    B -->|"False"| D["Keep original order"]
    C --> E["For each file"]
    D --> E
    E --> F["Read noisy and speech files"]
    F --> G["Check sampling rates match"]
    G --> H["Check audio is single channel"]
    H --> I["Calculate number of chunks"]
    I --> J["For each chunk"]
    J --> K["Cut audio into chunks"]
    K --> L["Yield (in_dat, tar_dat)"]
    L --> M["Next chunk or file"]
```

The `create_generator()` method creates a Python generator that:

1. Optionally shuffles the file list (if `train_flag=True`)
2. Reads pairs of noisy and clean audio files
3. Validates that sampling rates match and audio is single-channel
4. Divides each file into chunks of length `len_of_samples`
5. Yields pairs of input and target data as NumPy arrays of type `float32`

Sources: [DTLN_model.py:73-102]()

## TensorFlow Dataset Creation

The `create_tf_data_obj()` method converts the Python generator into a TensorFlow dataset by:

1. Using `tf.data.Dataset.from_generator()`
2. Specifying output types as `tf.float32`
3. Defining output shapes based on `len_of_samples`

This creates a dataset that can be efficiently used by TensorFlow during training.

Sources: [DTLN_model.py:105-117]()

## Integration with DTLN Training

```mermaid
flowchart TD
    A["DTLN_model.train_model()"] --> B["Calculate len_in_samples"]
    B --> C["Create training generator"]
    C --> D["Create validation generator"]
    D --> E["Configure batch size and repetition"]
    E --> F["Calculate steps_train and steps_val"]
    F --> G["model.fit() with generators"]
    
    subgraph "Training Generator Setup"
        C --> H["audio_generator(train_mix, train_speech, ...)"]
        H --> I["dataset = generator_input.tf_data_set"]
        I --> J["dataset.batch().repeat()"]
    end
    
    subgraph "Validation Generator Setup"
        D --> K["audio_generator(val_mix, val_speech, ...)"]
        K --> L["dataset_val = generator_val.tf_data_set"]
        L --> M["dataset_val.batch().repeat()"]
    end
```

The `audio_generator` is used in the `train_model()` method of the `DTLN_model` class to:

1. Create separate generators for training and validation data
2. Configure batch sizes and dataset repetition
3. Calculate the number of steps per epoch
4. Feed the datasets into the model's `fit()` method

Sources: [DTLN_model.py:520-582]()

## Usage Example

Here's how the `audio_generator` is used in the training process:

```python
# Calculate length of audio chunks in samples
len_in_samples = int(np.fix(self.fs * self.len_samples / self.block_shift) * self.block_shift)

# Create data generator for training data
generator_input = audio_generator(path_to_train_mix, 
                                  path_to_train_speech, 
                                  len_in_samples, 
                                  self.fs, train_flag=True)
dataset = generator_input.tf_data_set
dataset = dataset.batch(self.batchsize, drop_remainder=True).repeat()

# Calculate number of training steps in one epoch
steps_train = generator_input.total_samples // self.batchsize
```

Sources: [DTLN_model.py:548-559]()

## Limitations and Requirements

The `audio_generator` has several important limitations and requirements:

1. Only supports single-channel audio files (mono)
2. Requires matching sampling rates between noisy and clean files
3. Expects matching filenames in both input and target directories
4. Requires sufficient memory to load audio files during processing

Sources: [DTLN_model.py:89-91]()

## Summary

The `audio_generator` class is a critical component of the DTLN training pipeline that efficiently processes audio data for neural network training. It handles the complexities of loading, chunking, and batching audio data, while providing a clean interface through TensorFlow's dataset API.

---

# Page: Separation Kernel

# Separation Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DTLN_model.py](DTLN_model.py)

</details>



The Separation Kernel is a core component of the DTLN (Dual-Signal Transformation LSTM Network) model architecture. It serves as the primary mechanism for predicting masks that separate speech from noise in both stages of the dual-path model. This document details the implementation, functionality, and usage of the separation kernel within the DTLN framework.

For information about the overall DTLN model architecture, see [DTLN Model Architecture](#2).

## Purpose and Functionality

The separation kernel is a specialized neural network structure designed to:

1. Process input features (either STFT magnitudes or learned representations)
2. Generate masks that isolate speech components from noisy signals
3. Maintain temporal context through recurrent connections

The kernel is used twice in the DTLN architecture - once in the STFT domain (first stage) and once in the learned feature domain (second stage).

Sources: [DTLN_model.py:264-285]()

## Implementation Details

The separation kernel is implemented as a method within the `DTLN_model` class. It consists of:

1. Multiple LSTM layers for temporal modeling
2. Dropout layers between LSTMs for regularization
3. A final Dense layer followed by an activation function to generate the mask

```mermaid
flowchart TD
    subgraph "seperation_kernel"
        A["Input Features"] --> B["LSTM Layer 1"]
        B --> C["Dropout"]
        C --> D["LSTM Layer 2"]
        D --> E["Dense Layer"]
        E --> F["Activation (sigmoid)"]
        F --> G["Output Mask"]
    end
```

Sources: [DTLN_model.py:264-285]()

### Key Parameters

The separation kernel accepts several parameters that control its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_layer` | Number of LSTM layers | 2 |
| `mask_size` | Output size of the mask | Depends on stage (257 for STFT, 256 for learned) |
| `x` | Input tensor | - |
| `stateful` | Whether LSTMs maintain state between calls | `False` |

Sources: [DTLN_model.py:264-285]()

### Code Structure

The separation kernel is defined in the `seperation_kernel` method:

```mermaid
classDiagram
    class DTLN_model {
        +numUnits: int
        +dropout: float
        +activation: str
        +seperation_kernel(num_layer, mask_size, x, stateful)
        +seperation_kernel_with_states(num_layer, mask_size, x, in_states)
    }
```

Sources: [DTLN_model.py:264-285](), [DTLN_model.py:287-320]()

## Usage in DTLN Model

The separation kernel is used in two distinct places within the DTLN model:

1. **First Stage (STFT Domain)**: Processes normalized magnitude spectrograms to generate a spectral mask
2. **Second Stage (Learned Domain)**: Processes normalized encoded frames to generate a feature-domain mask

```mermaid
flowchart LR
    subgraph "DTLN Model"
        A["Noisy Audio"] --> B["STFT"]
        B --> C["Magnitude"]
        C --> D["Normalization"]
        D --> E["Separation Kernel 1"]
        E --> F["Mask 1"]
        F --> G["Apply Mask"]
        G --> H["iSTFT"]
        H --> I["Learned Analysis"]
        I --> J["Normalization"]
        J --> K["Separation Kernel 2"]
        K --> L["Mask 2"]
        L --> M["Apply Mask"]
        M --> N["Learned Synthesis"]
        N --> O["Enhanced Audio"]
    end
```

Sources: [DTLN_model.py:322-366](), [DTLN_model.py:368-404]()

### First Stage Usage

In the first stage, the separation kernel processes STFT magnitudes:

```python
# predicting mask with separation kernel  
mask_1 = self.seperation_kernel(self.numLayer, (self.blockLen//2+1), mag_norm)
# multiply mask with magnitude
estimated_mag = Multiply()([mag, mask_1])
```

Sources: [DTLN_model.py:344-346]()

### Second Stage Usage

In the second stage, the separation kernel processes encoded frames:

```python
# predict mask based on the normalized feature frames
mask_2 = self.seperation_kernel(self.numLayer, self.encoder_size, encoded_frames_norm)
# multiply encoded frames with the mask
estimated = Multiply()([encoded_frames, mask_2])
```

Sources: [DTLN_model.py:354-356]()

## Stateful vs. Non-Stateful Operation

The separation kernel can operate in two modes:

1. **Non-stateful mode** (default): Used during training, where each batch is processed independently
2. **Stateful mode**: Used during inference, where LSTM states are preserved between consecutive frames

```mermaid
flowchart TD
    subgraph "Non-Stateful (Training)"
        A1["Batch Input"] --> B1["Separation Kernel"]
        B1 --> C1["Batch Output"]
    end
    
    subgraph "Stateful (Inference)"
        A2["Frame t"] --> B2["Separation Kernel"]
        B2 --> C2["Frame t Output"]
        D2["LSTM States t-1"] --> B2
        B2 --> E2["LSTM States t"]
        E2 --> F2["Used for Frame t+1"]
    end
```

Sources: [DTLN_model.py:264-285](), [DTLN_model.py:368-404]()

## Separation Kernel with States

For deployment scenarios (particularly in TF Lite and ONNX conversions), a variant of the separation kernel called `seperation_kernel_with_states` is used. This version:

1. Explicitly accepts initial LSTM states as input
2. Returns both the mask and updated LSTM states
3. Enables frame-by-frame processing with state persistence

```mermaid
flowchart LR
    A["Input Features"] --> B["Separation Kernel with States"]
    C["Initial States"] --> B
    B --> D["Output Mask"]
    B --> E["Updated States"]
```

Sources: [DTLN_model.py:287-320]()

### Implementation Details

The `seperation_kernel_with_states` method:

1. Unpacks the input states for each LSTM layer
2. Processes the input through LSTM layers, collecting output states
3. Generates the mask using a Dense layer and activation
4. Formats and returns both the mask and updated states

Sources: [DTLN_model.py:287-320]()

## Integration with Model Conversion

The separation kernel plays a crucial role in model conversion for deployment. When converting to TF Lite or ONNX formats, the model is split into two separate models, each containing one separation kernel:

```mermaid
flowchart TD
    subgraph "Original Model"
        A["DTLN Model"] --> B["Separation Kernel 1"]
        A --> C["Separation Kernel 2"]
    end
    
    subgraph "Converted Models"
        D["Model 1"] --> E["Separation Kernel with States 1"]
        F["Model 2"] --> G["Separation Kernel with States 2"]
    end
    
    B --> E
    C --> G
```

Sources: [DTLN_model.py:434-517]()

## Performance Considerations

The separation kernel's performance is influenced by several factors:

1. **Number of LSTM units**: Controlled by `self.numUnits` (default: 128)
2. **Number of LSTM layers**: Controlled by `self.numLayer` (default: 2)
3. **Dropout rate**: Controlled by `self.dropout` (default: 0.25)
4. **Activation function**: Controlled by `self.activation` (default: 'sigmoid')

These parameters affect both the model's speech enhancement capability and its computational requirements.

Sources: [DTLN_model.py:138-146]()

## Relationship to Other Components

The separation kernel works in conjunction with other key components of the DTLN system:

1. **STFT/iSTFT layers**: Transform between time and frequency domains for the first stage
2. **Instant Layer Normalization**: Normalizes inputs to the separation kernels
3. **Learned Analysis/Synthesis**: Transforms between time and feature domains for the second stage

For more information about Instant Layer Normalization, see [Instant Layer Normalization](#2.3).

Sources: [DTLN_model.py:322-366]()

---

# Page: Instant Layer Normalization

# Instant Layer Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DTLN_model.py](DTLN_model.py)

</details>



This document explains the Instant Layer Normalization technique used in the DTLN (Dual-Signal Transformation LSTM Network) model. Instant Layer Normalization is a critical component that normalizes feature representations in both stages of the DTLN architecture, improving model stability and performance.

For information about the overall DTLN model architecture, see [DTLN Model Architecture](#2).

## Overview

Instant Layer Normalization (ILN), also known as channel-wise layer normalization, is a normalization technique proposed by Luo & Mesgarani in their paper "TasNet: time-domain audio separation network for real-time, single-channel speech separation". In the DTLN model, ILN is used to normalize feature representations independently for each frame, making the model more robust to variations in input levels.

Sources: [DTLN_model.py:586-638]()

## Implementation

The `InstantLayerNormalization` class is implemented as a custom TensorFlow Keras layer in the DTLN codebase.

```mermaid
classDiagram
    class "Layer" {
        +build()
        +call()
    }
    class "InstantLayerNormalization" {
        -epsilon: float
        -gamma: weight
        -beta: weight
        +build(input_shape)
        +call(inputs)
    }
    "Layer" <|-- "InstantLayerNormalization"
```

The class inherits from the TensorFlow Keras `Layer` class and implements two main methods:
- `build()`: Creates trainable parameters gamma (scale) and beta (shift)
- `call()`: Performs the normalization operation

Sources: [DTLN_model.py:586-638]()

### Key Components

The `InstantLayerNormalization` layer has the following key components:

1. **Trainable Parameters**:
   - `gamma`: A scale parameter initialized to ones
   - `beta`: A shift parameter initialized to zeros

2. **Normalization Process**:
   - Calculate mean of each frame
   - Calculate variance of each frame
   - Normalize inputs using mean and standard deviation
   - Scale with gamma and add beta

Sources: [DTLN_model.py:602-636]()

## Normalization Process

The normalization process in the `call()` method follows these steps:

```mermaid
flowchart TD
    A["Input Tensor"] --> B["Calculate Mean"]
    B --> C["Calculate Variance"]
    C --> D["Calculate Standard Deviation"]
    D --> E["Normalize: (input - mean) / std"]
    E --> F["Scale: output * gamma"]
    F --> G["Shift: output + beta"]
    G --> H["Normalized Output"]
```

The mathematical operations performed are:

1. Mean calculation: `mean = reduce_mean(inputs, axis=[-1])`
2. Variance calculation: `variance = reduce_mean(square(inputs - mean), axis=[-1])`
3. Standard deviation: `std = sqrt(variance + epsilon)`
4. Normalization: `outputs = (inputs - mean) / std`
5. Scaling: `outputs = outputs * gamma`
6. Shifting: `outputs = outputs + beta`

The epsilon value (1e-7) is added to the variance to prevent division by zero.

Sources: [DTLN_model.py:619-638]()

## Usage in DTLN Model

The `InstantLayerNormalization` layer is used in two key places within the DTLN model:

1. **First Stage (STFT Domain)**:
   - Normalizes the log magnitude of the STFT when `norm_stft=True`
   - Makes the model more robust against level variations

2. **Second Stage (Learned Feature Domain)**:
   - Normalizes the encoded frames before passing them to the second separation kernel
   - Ensures consistent feature scaling for the LSTM layers

```mermaid
flowchart LR
    subgraph "DTLN Model"
        A["Audio Input"] --> B["STFT"]
        B --> C["Magnitude"]
        C --> D["Log + InstantLayerNormalization"]
        D --> E["LSTM Separation Kernel 1"]
        E --> F["Mask 1"]
        F --> G["Apply Mask"]
        G --> H["iSTFT"]
        H --> I["Conv1D Encoder"]
        I --> J["InstantLayerNormalization"]
        J --> K["LSTM Separation Kernel 2"]
        K --> L["Mask 2"]
        L --> M["Apply Mask"]
        M --> N["Conv1D Decoder"]
        N --> O["Audio Output"]
    end
```

Sources: [DTLN_model.py:339-340](), [DTLN_model.py:352](), [DTLN_model.py:381-382](), [DTLN_model.py:394]()

## Benefits of Instant Layer Normalization

The use of Instant Layer Normalization in the DTLN model provides several benefits:

1. **Robustness to Level Variations**: By normalizing each frame independently, the model becomes more robust to variations in input audio levels.

2. **Improved Training Stability**: Normalization helps stabilize the training process by preventing extreme values from propagating through the network.

3. **Better Generalization**: The normalization helps the model generalize better to unseen data with different level characteristics.

4. **Faster Convergence**: Normalized inputs typically lead to faster convergence during training.

Sources: [DTLN_model.py:338-339](), [DTLN_model.py:380-381]()

## Implementation Details

### Constructor

The constructor initializes the epsilon value used to prevent division by zero and sets the initial values of gamma and beta to None:

```python
def __init__(self, **kwargs):
    super(InstantLayerNormalization, self).__init__(**kwargs)
    self.epsilon = 1e-7 
    self.gamma = None
    self.beta = None
```

Sources: [DTLN_model.py:593-600]()

### Build Method

The `build` method creates the trainable weights gamma and beta:

```python
def build(self, input_shape):
    shape = input_shape[-1:]
    # initialize gamma
    self.gamma = self.add_weight(shape=shape,
                         initializer='ones',
                         trainable=True,
                         name='gamma')
    # initialize beta
    self.beta = self.add_weight(shape=shape,
                         initializer='zeros',
                         trainable=True,
                         name='beta')
```

Sources: [DTLN_model.py:602-616]()

### Call Method

The `call` method performs the actual normalization:

```python
def call(self, inputs):
    # calculate mean of each frame
    mean = tf.math.reduce_mean(inputs, axis=[-1], keepdims=True)
    # calculate variance of each frame
    variance = tf.math.reduce_mean(tf.math.square(inputs - mean), 
                                   axis=[-1], keepdims=True)
    # calculate standard deviation
    std = tf.math.sqrt(variance + self.epsilon)
    # normalize each frame independently 
    outputs = (inputs - mean) / std
    # scale with gamma
    outputs = outputs * self.gamma
    # add the bias beta
    outputs = outputs + self.beta
    # return output
    return outputs
```

Sources: [DTLN_model.py:619-638]()

## Comparison with Other Normalization Techniques

| Normalization Technique | Normalization Axes | Use Case | Advantages in DTLN |
|-------------------------|-------------------|----------|-------------------|
| Batch Normalization | Batch dimension | CNNs, general deep learning | Less suitable for sequential data |
| Layer Normalization | Feature dimension | RNNs, Transformers | Good for sequential data |
| Instant Layer Normalization | Feature dimension per frame | Audio processing | Ideal for frame-by-frame processing |

Instant Layer Normalization is particularly well-suited for the DTLN model because:

1. It normalizes each frame independently, which is ideal for processing audio frames
2. It doesn't require batch statistics, making it suitable for real-time processing
3. It helps maintain consistent feature scaling across different audio inputs

Sources: [DTLN_model.py:586-591]()

## Summary

Instant Layer Normalization is a critical component of the DTLN model that:

1. Normalizes feature representations in both the STFT domain and the learned feature domain
2. Makes the model more robust against level variations in the input audio
3. Improves training stability and model generalization
4. Is implemented as a custom TensorFlow Keras layer that normalizes each frame independently

The technique contributes significantly to the overall performance and robustness of the DTLN noise suppression system.

Sources: [DTLN_model.py:586-638]()

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of the different deployment options available for the DTLN (Dual-signal Transformation LSTM Network) model. The DTLN model can be deployed in various formats to accommodate different hardware platforms and performance requirements, from high-performance servers to resource-constrained devices like the Raspberry Pi.

For information about the core DTLN model architecture, see [DTLN Model Architecture](#2).

## Deployment Options Overview

The DTLN model supports three primary deployment formats:

1. **SavedModel Format** - TensorFlow's standard serialization format
2. **TensorFlow Lite Format** - Optimized for mobile and embedded devices
3. **ONNX Format** - Cross-platform neural network format

Each format has different characteristics in terms of performance, compatibility, and ease of use.

```mermaid
flowchart TD
    A["Trained DTLN Model (.h5)"] --> B["SavedModel Format"]
    A --> C["TensorFlow Lite Format"]
    A --> D["ONNX Format"]
    
    B --> E["High-performance servers"]
    C --> F["Mobile/Embedded devices"]
    C --> G["Raspberry Pi"]
    D --> H["Cross-platform deployment"]
    
    subgraph "Conversion Tools"
        I["convert_weights_to_saved_model.py"]
        J["convert_weights_to_tf_lite.py"]
        K["convert_weights_to_onnx.py"]
    end
    
    A --> I --> B
    A --> J --> C
    A --> K --> D
```

Sources: [README.md:142-151](), [README.md:209-211](), [README.md:264-266](), [README.md:290-292]()

## Performance Comparison

The choice of deployment format significantly impacts execution time, which is critical for real-time audio processing. For real-time capability, the execution time must be below 8 ms (the block shift duration).

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

Sources: [README.md:99-108]()

## Model Quality Comparison

Converting the model to different formats can affect its performance quality:

| Model Format | PESQ [mos] | STOI [%] | SI-SDR [dB] |
|--------------|------------|----------|-------------|
| DTLN (500h) | 3.04 | 94.76 | 16.34 |
| DTLN (500h) TF-lite | 2.98 | 94.75 | 16.20 |
| DTLN (500h) TF-lite quantized | 2.95 | 94.47 | 15.71 |

Sources: [README.md:74-88]()

## Deployment Workflow

The deployment process follows a common pattern regardless of the target format:

```mermaid
flowchart LR
    A["Train Model"] --> B["Save Model (.h5)"]
    B --> C["Convert to Target Format"]
    C --> D["Deploy for Inference"]
    
    subgraph "Conversion Options"
        E["SavedModel Format"]
        F["TF-lite Format"]
        G["ONNX Format"]
    end
    
    C --> E
    C --> F
    C --> G
    
    E --> H["real_time_processing.py"]
    F --> I["real_time_processing_tf_lite.py"]
    F --> J["real_time_dtln_audio.py"]
    G --> K["real_time_processing_onnx.py"]
```

Sources: [README.md:127-151]()

## Real-Time Processing Architecture

Regardless of the deployment format, the real-time processing pipeline follows a similar structure:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Block Processing"]
    B --> C["First Stage (STFT)"]
    C --> D["Second Stage (Learned)"]
    D --> E["Enhanced Block"]
    E --> F["Overlap-Add"]
    F --> G["Audio Output"]
    
    subgraph "First Stage"
        C --> H["FFT"]
        H --> I["Magnitude & Phase"]
        I --> J["LSTM Processing"]
        J --> K["Mask Generation"]
        K --> L["Apply Mask"]
        L --> M["IFFT"]
    end
    
    subgraph "Second Stage"
        D --> N["Learned Analysis"]
        N --> O["LSTM Processing"]
        O --> P["Learned Synthesis"]
    end
    
    M --> N
```

Sources: [README.md:248-258]()

## Model Conversion Process

### SavedModel Format

The SavedModel format preserves the complete TensorFlow program, including trained parameters and computation. It's the recommended format for TensorFlow serving.

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_saved_model.py"]
    B --> C["SavedModel Format"]
    C --> D["real_time_processing.py"]
    
    subgraph "Key Components"
        E["Stateful LSTM Layers"]
        F["Preserved Computation Graph"]
        G["Signature Definitions"]
    end
    
    C --- E
    C --- F
    C --- G
```

Sources: [README.md:209-245]()

### TensorFlow Lite Format

TensorFlow Lite is designed for mobile and embedded devices. For the DTLN model, the conversion process splits the model into two parts due to TF Lite limitations with complex numbers.

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_tf_lite.py"]
    B --> C["model_1.tflite"]
    B --> D["model_2.tflite"]
    
    C --> E["First Stage Processing"]
    D --> F["Second Stage Processing"]
    
    E --> G["real_time_processing_tf_lite.py"]
    F --> G
    
    subgraph "Optional"
        H["Quantization"]
    end
    
    B --> H
    H --> I["model_quant_1.tflite"]
    H --> J["model_quant_2.tflite"]
    
    I --> K["Reduced Size"]
    J --> K
    K --> L["Faster Inference"]
    L --> M["Lower Precision"]
```

Sources: [README.md:264-269](), [README.md:270-286]()

### ONNX Format

ONNX (Open Neural Network Exchange) provides interoperability across different frameworks and platforms.

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_onnx.py"]
    B --> C["model_1.onnx"]
    B --> D["model_2.onnx"]
    
    C --> E["First Stage Processing"]
    D --> F["Second Stage Processing"]
    
    E --> G["real_time_processing_onnx.py"]
    F --> G
    
    subgraph "Requirements"
        H["TensorFlow 2.1"]
        I["keras2onnx"]
        J["onnxruntime"]
    end
    
    H --- B
    I --- B
    J --- G
```

Sources: [README.md:289-302]()

## Implementation Details

### State Management

A key consideration in deploying DTLN for real-time processing is managing the LSTM states between processing blocks. Each deployment format handles this differently:

1. **SavedModel**: States are managed internally within the stateful LSTM layers
2. **TF Lite & ONNX**: States must be managed externally due to format limitations

```mermaid
flowchart LR
    A["Audio Block"] --> B["Process Block"]
    B --> C["Enhanced Block"]
    
    subgraph "SavedModel"
        D["Internal State Management"]
    end
    
    subgraph "TF Lite/ONNX"
        E["External State Management"]
        F["State Variables"]
        G["State Update"]
    end
    
    B --- D
    B --- E
    E --- F
    E --- G
    G --> F
```

Sources: [README.md:214-237](), [README.md:264-266]()

### FFT/IFFT Handling

Another important implementation detail is the handling of Fast Fourier Transform (FFT) and Inverse Fast Fourier Transform (IFFT) operations:

1. **SavedModel**: FFT/IFFT operations are included in the model
2. **TF Lite & ONNX**: FFT/IFFT operations must be performed outside the model due to limitations with complex number support

```mermaid
flowchart LR
    A["Audio Block"] --> B["Pre-processing"]
    B --> C["Model Inference"]
    C --> D["Post-processing"]
    D --> E["Enhanced Block"]
    
    subgraph "SavedModel"
        F["All operations in model"]
    end
    
    subgraph "TF Lite/ONNX"
        G["FFT in pre-processing"]
        H["IFFT in post-processing"]
    end
    
    B --- G
    D --- H
    C --- F
```

Sources: [README.md:264-266](), [README.md:290-292]()

## Deployment Considerations

When choosing a deployment format, consider the following factors:

1. **Hardware Constraints**: For resource-constrained devices like Raspberry Pi, TF Lite with quantization is recommended
2. **Execution Time**: Ensure the execution time is below 8 ms for real-time processing
3. **Audio Quality**: Be aware of potential quality degradation with quantized models
4. **Fixed Parameters**: The model operates with fixed parameters:
   - 16 kHz sampling rate
   - 32 ms block length
   - 8 ms block shift
   - 32 ms input-output delay

Sources: [README.md:248-258](), [README.md:99-108](), [README.md:74-93]()

## Available Pretrained Models

The repository provides several pretrained models in different formats:

1. **Original Models**:
   - `model.h5`: Original DNS-Challenge DTLN model
   - `DTLN_norm_500h.h5`: Model trained on 500h with normalization
   - `DTLN_norm_40h.h5`: Model trained on 40h with normalization

2. **SavedModel Format**:
   - `./dtln_saved_model`: Stateful version of `model.h5`
   - `./DTLN_norm_500h_saved_model`: Stateful version of `DTLN_norm_500h.h5`
   - `./DTLN_norm_40h_saved_model`: Stateful version of `DTLN_norm_40h.h5`

3. **TF Lite Format**:
   - `model_1.tflite` and `model_2.tflite`: TF Lite version of `model.h5`
   - `model_quant_1.tflite` and `model_quant_2.tflite`: Quantized TF Lite version

4. **ONNX Format**:
   - `model_1.onnx` and `model_2.onnx`: ONNX version of `model.h5`

Sources: [README.md:142-151]()

For more detailed information on specific deployment formats, see:
- [SavedModel Format](#3.1)
- [TensorFlow Lite Format](#3.2)
- [ONNX Format](#3.3)

---

# Page: SavedModel Format

# SavedModel Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert_weights_to_saved_model.py](convert_weights_to_saved_model.py)
- [pretrained_model/dtln_saved_model/saved_model.pb](pretrained_model/dtln_saved_model/saved_model.pb)
- [pretrained_model/dtln_saved_model/variables/variables.data-00000-of-00001](pretrained_model/dtln_saved_model/variables/variables.data-00000-of-00001)
- [pretrained_model/dtln_saved_model/variables/variables.index](pretrained_model/dtln_saved_model/variables/variables.index)
- [real_time_processing.py](real_time_processing.py)

</details>



This document explains how to use the DTLN model in TensorFlow's SavedModel format for inference. For information about other deployment options, see [TensorFlow Lite Format](#3.2) and [ONNX Format](#3.3).

## Overview

The SavedModel format is TensorFlow's recommended format for deploying trained models. It preserves the complete TensorFlow program, including weights and computation, allowing for efficient inference across different platforms that support TensorFlow.

In the DTLN system, the SavedModel format serves as an intermediate step between the trained `.h5` model and other deployment formats like TF-Lite and ONNX.

```mermaid
flowchart LR
    A["Trained Model (.h5)"] --> B["convert_weights_to_saved_model.py"]
    B --> C["SavedModel Format"]
    C --> D["real_time_processing.py"]
```

Sources: [convert_weights_to_saved_model.py:1-30](), [real_time_processing.py:1-56]()

## Converting to SavedModel Format

The DTLN repository provides a dedicated script for converting trained model weights to the SavedModel format.

```mermaid
flowchart TD
    A["DTLN_model.py
    create_saved_model()"] --> B["Load .h5 weights"]
    B --> C["Create model architecture"]
    C --> D["Save as SavedModel format"]
    D --> E["dtln_saved_model/"]
```

To convert a trained `.h5` model to SavedModel format, use the `convert_weights_to_saved_model.py` script:

```
python convert_weights_to_saved_model.py -m /path/to/model.h5 -t target_folder
```

This script:
1. Loads the DTLN model architecture from `DTLN_model.py`
2. Creates a converter instance
3. Calls the `create_saved_model()` method to convert the weights file to SavedModel format

Sources: [convert_weights_to_saved_model.py:15-30]()

## SavedModel Structure

The SavedModel format stores the model in a directory structure that includes:

1. A Protocol Buffer file (`saved_model.pb`) containing the actual model
2. Variables stored in the `variables/` directory

```mermaid
flowchart TD
    A["dtln_saved_model/"] --> B["saved_model.pb"]
    A --> C["variables/"]
    C --> D["variables.index"]
    C --> E["variables.data-00000-of-00001"]
```

The SavedModel contains the complete model architecture, including:
- Model weights
- LSTM states
- Layer configurations
- Computation graph

Sources: [pretrained_model/dtln_saved_model/saved_model.pb:1-4377](), [pretrained_model/dtln_saved_model/variables/variables.index:1-17]()

## Using SavedModel for Inference

The `real_time_processing.py` script demonstrates how to use the SavedModel format for real-time audio processing.

```mermaid
flowchart TD
    A["Audio Input"] --> B["Block Processing"]
    B --> C["Load SavedModel"]
    C --> D["Process Blocks"]
    D --> E["Overlap-Add"]
    E --> F["Audio Output"]
    
    subgraph "Key Components"
        G["model = tf.saved_model.load()"] --> H["infer = model.signatures['serving_default']"]
        H --> I["out_block = infer(tf.constant(in_block))"]
    end
```

Sources: [real_time_processing.py:15-49]()

### Loading the Model

To load a SavedModel for inference:

```python
model = tf.saved_model.load('./pretrained_model/dtln_saved_model')
infer = model.signatures["serving_default"]
```

This creates an inference function that can be called with input tensors.

Sources: [real_time_processing.py:21-22]()

### Block Processing

The DTLN model processes audio in blocks with a specific configuration:

- Block length: 512 samples
- Block shift: 128 samples (75% overlap)
- Sampling rate: 16 kHz (fixed)

```mermaid
flowchart LR
    A["Audio Signal"] --> B["Split into Blocks"]
    B --> C["Process Each Block"]
    C --> D["Overlap-Add"]
    D --> E["Enhanced Audio"]
    
    subgraph "Block Processing"
        F["in_buffer"] --> G["Model Inference"]
        G --> H["out_buffer"]
        H --> I["Overlap-Add"]
    end
```

The processing loop:
1. Shifts the input buffer and adds new audio samples
2. Processes the current block through the model
3. Applies overlap-add to reconstruct the output signal

Sources: [real_time_processing.py:28-49]()

### Inference Process

The actual inference call is straightforward:

```python
in_block = np.expand_dims(in_buffer, axis=0).astype('float32')
out_block = infer(tf.constant(in_block))['conv1d_1']
```

The model expects a batch dimension (even for single examples), so the input is expanded before passing to the model. The output is accessed through the `'conv1d_1'` key, which corresponds to the final convolutional layer of the model.

Sources: [real_time_processing.py:41-43]()

## Complete Processing Pipeline

The complete real-time processing pipeline using SavedModel can be summarized as follows:

```mermaid
flowchart TD
    A["Audio Input"] --> B["Create Buffers"]
    B --> C["Load SavedModel"]
    C --> D["Process Blocks"]
    D --> E["Write Output"]
    
    subgraph "Block Processing Loop"
        F["Shift Input Buffer"] --> G["Add New Samples"]
        G --> H["Model Inference"]
        H --> I["Shift Output Buffer"]
        I --> J["Add Model Output"]
        J --> K["Write to Output"]
    end
```

1. Load audio file and check sampling rate (must be 16 kHz)
2. Create input and output buffers
3. Load the SavedModel
4. Process audio block by block:
   - Shift input buffer and add new samples
   - Run inference on the current block
   - Apply overlap-add to the output buffer
   - Write processed audio to the output file

Sources: [real_time_processing.py:15-56]()

## Performance Considerations

The SavedModel format provides good performance for inference on CPU and GPU platforms. However, for deployment on mobile or embedded devices, consider using the TensorFlow Lite format ([TensorFlow Lite Format](#3.2)) which is optimized for resource-constrained environments.

For cross-platform deployment where TensorFlow may not be available, the ONNX format ([ONNX Format](#3.3)) provides an alternative solution.

## Example Usage

Here's a complete example of using the SavedModel format for processing an audio file:

1. Convert a trained model to SavedModel format:
```
python convert_weights_to_saved_model.py -m DTLN_norm_500h.h5 -t dtln_saved_model
```

2. Process an audio file using the SavedModel:
```
python real_time_processing.py
```

Note that you'll need to modify the input file path in `real_time_processing.py` to point to your audio file.

Sources: [real_time_processing.py:24-53]()

---

# Page: TensorFlow Lite Format

# TensorFlow Lite Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert_weights_to_tf_lite.py](convert_weights_to_tf_lite.py)
- [pretrained_model/model_1.tflite](pretrained_model/model_1.tflite)
- [pretrained_model/model_2.tflite](pretrained_model/model_2.tflite)
- [real_time_dtln_audio.py](real_time_dtln_audio.py)
- [real_time_processing_tf_lite.py](real_time_processing_tf_lite.py)

</details>



This page explains how the DTLN (Dual-Signal Transformation LSTM Network) model is converted to TensorFlow Lite format and how to use the TF-Lite models for real-time audio processing. For information about other deployment formats, see [SavedModel Format](#3.1) and [ONNX Format](#3.3).

## Overview

TensorFlow Lite is a lightweight solution for mobile and embedded devices that enables on-device machine learning with low latency. The DTLN repository provides tools to convert trained models to TF-Lite format and scripts to perform real-time audio processing using these converted models.

Sources: [convert_weights_to_tf_lite.py:1-41](), [real_time_processing_tf_lite.py:1-13]()

## Model Conversion Process

The DTLN model is converted to TensorFlow Lite format using the `convert_weights_to_tf_lite.py` script. This script takes a trained `.h5` model file and converts it to TF-Lite format.

```mermaid
flowchart LR
    A["Trained Model (.h5)"] --> B["convert_weights_to_tf_lite.py"]
    B --> C["TF-Lite Model 1\n(model_1.tflite)"]
    B --> D["TF-Lite Model 2\n(model_2.tflite)"]
    B --> E["Quantized Model 1\n(model_quant_1.tflite)"]
    B --> F["Quantized Model 2\n(model_quant_2.tflite)"]
```

**Diagram: TF-Lite Conversion Process**

Sources: [convert_weights_to_tf_lite.py:21-41]()

### Conversion Requirements

The conversion process requires TensorFlow version 2.3.0 or higher due to LSTM support requirements. The script checks for this compatibility before proceeding with the conversion.

```python
if parse_version(tf.__version__) < parse_version('2.3.0-rc0'):
    raise ValueError('Tf version < 2.3. Conversion of LSTMs will not work with older tensorflow versions')
```

Sources: [convert_weights_to_tf_lite.py:33-35]()

### Command Line Usage

The conversion script can be run from the command line with the following parameters:

| Parameter | Flag | Description |
|-----------|------|-------------|
| Weights file | `-m` | Path to the `.h5` weights file |
| Target folder | `-t` | Target folder for the saved TF-Lite models |
| Quantization | `-q` | Whether to use quantization (True/False) |

Example usage:
```
python convert_weights_to_tf_lite.py -m /path/to/model.h5 -t target_folder -q True
```

Sources: [convert_weights_to_tf_lite.py:22-31](), [convert_weights_to_tf_lite.py:38-41]()

## TF-Lite Model Structure

The DTLN model is split into two separate TF-Lite models:

1. **Model 1 (model_1.tflite)**: Handles the STFT processing and first LSTM stage
2. **Model 2 (model_2.tflite)**: Handles the learned analysis/synthesis and second LSTM stage

This separation allows for more efficient processing and better integration with the block-wise audio processing pipeline.

```mermaid
flowchart TD
    subgraph "TF-Lite Model Structure"
        A["Audio Input"] --> B["model_1.tflite"]
        B --> C["Mask"]
        C --> D["Apply Mask to STFT"]
        D --> E["IFFT"]
        E --> F["model_2.tflite"]
        F --> G["Audio Output"]
        
        H["States 1"] --> B
        B --> I["Updated States 1"]
        I --> H
        
        J["States 2"] --> F
        F --> K["Updated States 2"]
        K --> J
    end
```

**Diagram: TF-Lite Model Processing Flow**

Sources: [real_time_processing_tf_lite.py:27-31](), [real_time_processing_tf_lite.py:39-41]()

### Quantized Models

When quantization is enabled during conversion, two additional models are created:

1. **model_quant_1.tflite**: Quantized version of the first model
2. **model_quant_2.tflite**: Quantized version of the second model

Quantization reduces model size and improves inference speed, which is particularly beneficial for mobile and embedded devices.

Sources: [convert_weights_to_tf_lite.py:38-41]()

## Real-Time Processing with TF-Lite

The repository provides two scripts for real-time processing using TF-Lite models:

1. **real_time_processing_tf_lite.py**: Demonstrates real-time processing of a WAV file
2. **real_time_dtln_audio.py**: Implements live audio processing using the device's audio interface

### Processing Parameters

Both scripts use the following fixed parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| block_len | 512 | Length of the processing block |
| block_shift | 128 | Shift between consecutive blocks |
| sampling_rate | 16000 | Fixed sampling rate (16 kHz) |

These values are fixed and cannot be changed without retraining the model.

Sources: [real_time_processing_tf_lite.py:22-26]()

### Processing Pipeline

The real-time processing pipeline follows these steps:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant Buffer as "Input Buffer"
    participant FFT as "FFT Processing"
    participant Model1 as "model_1.tflite"
    participant Mask as "Mask Application"
    participant IFFT as "IFFT"
    participant Model2 as "model_2.tflite"
    participant Output as "Audio Output"
    
    Audio->>Buffer: Fill buffer with audio block
    Buffer->>FFT: Calculate FFT
    FFT->>Model1: Input magnitude and phase
    Model1->>Mask: Generate mask
    Mask->>IFFT: Apply mask and calculate IFFT
    IFFT->>Model2: Process time domain signal
    Model2->>Output: Enhanced audio block
```

**Diagram: Real-Time Processing Sequence**

Sources: [real_time_processing_tf_lite.py:55-96]()

### Detailed Processing Steps

1. **Buffer Management**:
   - Maintain an input buffer of length `block_len`
   - Shift the buffer by `block_shift` samples for each new block
   - Add new audio samples to the buffer

2. **First Model Processing**:
   - Calculate FFT of the input buffer
   - Extract magnitude and phase
   - Pass magnitude to the first TF-Lite model
   - Get mask output and updated states

3. **Mask Application**:
   - Apply the mask to the magnitude
   - Combine with original phase
   - Calculate IFFT to get time-domain signal

4. **Second Model Processing**:
   - Pass the time-domain signal to the second TF-Lite model
   - Get enhanced output and updated states

5. **Output Generation**:
   - Maintain an output buffer
   - Add the enhanced signal to the output buffer
   - Extract `block_shift` samples for output

Sources: [real_time_processing_tf_lite.py:58-95]()

### TF-Lite Interpreter Setup

The TF-Lite models are loaded using the TensorFlow Lite runtime:

```python
interpreter_1 = tflite.Interpreter(model_path='./pretrained_model/model_1.tflite')
interpreter_1.allocate_tensors()
interpreter_2 = tflite.Interpreter(model_path='./pretrained_model/model_2.tflite')
interpreter_2.allocate_tensors()
```

Input and output details are obtained from the interpreters:

```python
input_details_1 = interpreter_1.get_input_details()
output_details_1 = interpreter_1.get_output_details()
input_details_2 = interpreter_2.get_input_details()
output_details_2 = interpreter_2.get_output_details()
```

LSTM states are initialized as zeros:

```python
states_1 = np.zeros(input_details_1[1]['shape']).astype('float32')
states_2 = np.zeros(input_details_2[1]['shape']).astype('float32')
```

Sources: [real_time_processing_tf_lite.py:27-41]()

## Live Audio Processing

The `real_time_dtln_audio.py` script extends the TF-Lite processing to work with live audio input and output using the `sounddevice` library.

```mermaid
flowchart LR
    A["Audio Input Device"] --> B["Audio Callback"]
    B --> C["TF-Lite Processing"]
    C --> D["Audio Output Device"]
    
    subgraph "Audio Callback"
        E["Buffer Management"]
        F["FFT Processing"]
        G["Model 1 Inference"]
        H["Mask Application"]
        I["IFFT"]
        J["Model 2 Inference"]
        K["Output Buffer"]
    end
    
    E --> F --> G --> H --> I --> J --> K
```

**Diagram: Live Audio Processing Flow**

Sources: [real_time_dtln_audio.py:90-130]()

### Audio Device Configuration

The script provides command-line options to select input and output devices and configure latency:

```
python real_time_dtln_audio.py -i input_device_idx -o output_device_idx --latency 0.2
```

To list available audio devices:

```
python real_time_dtln_audio.py --list-devices
```

Sources: [real_time_dtln_audio.py:43-62]()

### Audio Stream Setup

The audio stream is configured with the following parameters:

- Sample rate: 16000 Hz (fixed)
- Block size: `block_shift` (128 samples)
- Channels: 1 (mono)
- Data type: 32-bit float

```python
with sd.Stream(device=(args.input_device, args.output_device),
               samplerate=fs_target, blocksize=block_shift,
               dtype=np.float32, latency=args.latency,
               channels=1, callback=callback):
    print('#' * 80)
    print('press Return to quit')
    print('#' * 80)
    input()
```

Sources: [real_time_dtln_audio.py:134-142]()

### Audio Callback Function

The audio callback function processes each audio block in real-time:

1. Receives input audio block from the sound device
2. Processes the audio using the TF-Lite models
3. Returns the enhanced audio block to the sound device

The processing steps are identical to those in `real_time_processing_tf_lite.py`.

Sources: [real_time_dtln_audio.py:90-130]()

## Performance Considerations

### Processing Time

The real-time processing script measures and reports the average processing time per block:

```python
time_array.append(time.time()-start_time)
print('Processing Time [ms]:')
print(np.mean(np.stack(time_array))*1000)
```

This helps to evaluate whether the processing can be performed in real-time on the target device.

Sources: [real_time_processing_tf_lite.py:96-101]()

### Latency Settings

For live audio processing, the latency parameter can be adjusted to balance between responsiveness and audio dropouts:

```python
parser.add_argument('--latency', type=float, help='latency in seconds', default=0.2)
```

If the command line shows "input underflow", restart the script. If there are still many dropouts, increase the latency.

Sources: [real_time_dtln_audio.py:62](), [real_time_dtln_audio.py:4-7]()

## Summary

The TensorFlow Lite format provides an efficient way to deploy the DTLN model on resource-constrained devices. The conversion process splits the model into two parts, and optionally applies quantization for further optimization. The repository includes scripts for both offline and live audio processing using the TF-Lite models.

---

# Page: ONNX Format

# ONNX Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convert_weights_to_onnx.py](convert_weights_to_onnx.py)
- [pretrained_model/model_1.onnx](pretrained_model/model_1.onnx)
- [pretrained_model/model_2.onnx](pretrained_model/model_2.onnx)
- [real_time_processing_onnx.py](real_time_processing_onnx.py)

</details>



This page documents the ONNX implementation of the DTLN model, explaining how to convert the model to ONNX format and use it for cross-platform deployment. For information about other deployment formats, see [SavedModel Format](#3.1) and [TensorFlow Lite Format](#3.2).

## Overview

ONNX (Open Neural Network Exchange) is an open format designed to represent machine learning models. The DTLN model can be converted to ONNX format to enable deployment across different platforms and frameworks. This conversion splits the dual-stage DTLN model into two separate ONNX models that can be used for real-time audio processing.

Sources: [convert_weights_to_onnx.py:1-15]()

## Model Conversion Process

The conversion process transforms a trained DTLN model (in .h5 format) into two separate ONNX models representing the two stages of the DTLN architecture.

### Conversion Workflow

```mermaid
flowchart TD
    A["Trained DTLN Model (.h5)"] --> B["convert_weights_to_onnx.py"]
    B --> C["model_1.onnx (STFT Stage)"]
    B --> D["model_2.onnx (Learned Analysis Stage)"]
    C --> E["Real-time Processing"]
    D --> E
```

Sources: [convert_weights_to_onnx.py:25-101]()

### Conversion Steps

1. The script loads the trained DTLN model weights from an .h5 file
2. It builds two separate models representing each stage of the DTLN architecture
3. The weights from the original model are distributed to these two models
4. Each model is converted to ONNX format using the keras2onnx converter
5. The resulting ONNX models are saved to disk

The conversion script can be run from the command line:

```
python convert_weights_to_onnx.py -m /path/to/model.h5 -t target_name
```

This will create two files: `target_name_1.onnx` and `target_name_2.onnx`.

Sources: [convert_weights_to_onnx.py:25-101]()

## ONNX Model Architecture

The DTLN model is split into two separate ONNX models that work in sequence:

```mermaid
flowchart LR
    subgraph "model_1.onnx (STFT Stage)"
        A["Input: Magnitude"] --> B["InstantLayerNormalization"]
        C["Input: LSTM States"] --> D["LSTM Layers"]
        B --> D
        D --> E["Output: Mask"]
        D --> F["Output: Updated States"]
    end
    
    subgraph "model_2.onnx (Learned Analysis Stage)"
        G["Input: Time Domain Frame"] --> H["Conv1D Encoder"]
        H --> I["InstantLayerNormalization"]
        J["Input: LSTM States"] --> K["LSTM Layers"]
        I --> K
        K --> L["Output: Mask"]
        K --> M["Output: Updated States"]
        H --> N["Multiply with Mask"]
        L --> N
        N --> O["Conv1D Decoder"]
        O --> P["Output: Enhanced Frame"]
    end
```

### Model 1 (STFT Stage)

- **Inputs**:
  - Magnitude spectrum of the input audio frame
  - LSTM states from previous processing
- **Processing**:
  - Applies normalization to the magnitude spectrum
  - Processes through LSTM layers to generate a mask
- **Outputs**:
  - Mask to be applied to the input spectrum
  - Updated LSTM states

### Model 2 (Learned Analysis Stage)

- **Inputs**:
  - Time domain frame (output from the first stage)
  - LSTM states from previous processing
- **Processing**:
  - Encodes the time domain frame using a learned convolutional encoder
  - Normalizes the encoded features
  - Processes through LSTM layers to generate a mask
  - Applies the mask to the encoded features
  - Decodes back to time domain using a learned convolutional decoder
- **Outputs**:
  - Enhanced time domain frame
  - Updated LSTM states

Sources: [convert_weights_to_onnx.py:47-99]()

## Real-Time Processing with ONNX

The ONNX models can be used for real-time audio processing using the ONNX Runtime. The implementation follows a block-wise processing approach similar to other deployment formats.

### Processing Pipeline

```mermaid
flowchart TD
    A["Audio Input"] --> B["Buffer Management"]
    B --> C["FFT"]
    C --> D["Extract Magnitude & Phase"]
    D --> E["model_1.onnx"]
    F["LSTM States 1"] --> E
    E --> G["Mask"]
    E --> H["Updated LSTM States 1"]
    H --> F
    G --> I["Apply Mask to Spectrum"]
    D --> I
    I --> J["IFFT"]
    J --> K["model_2.onnx"]
    L["LSTM States 2"] --> K
    K --> M["Enhanced Frame"]
    K --> N["Updated LSTM States 2"]
    N --> L
    M --> O["Overlap-Add"]
    O --> P["Audio Output"]
```

Sources: [real_time_processing_onnx.py:23-105]()

### Implementation Details

The real-time processing implementation in Python uses the ONNX Runtime for inference:

1. **Setup**:
   - Load the two ONNX models using `onnxruntime.InferenceSession`
   - Preallocate input tensors and buffers
   - Set up audio input/output buffers

2. **Block Processing**:
   - Process the audio in blocks of 512 samples with 128 sample shift
   - For each block:
     - Update the input buffer with new audio samples
     - Calculate FFT of the input block
     - Extract magnitude and phase
     - Run the first ONNX model to get the mask
     - Apply the mask to the complex spectrum
     - Calculate IFFT to get the enhanced time domain block
     - Run the second ONNX model for further enhancement
     - Apply overlap-add to reconstruct the output signal

3. **State Management**:
   - Both models maintain LSTM states between processing blocks
   - States are updated after each inference and fed back to the next block

Sources: [real_time_processing_onnx.py:28-100]()

## Usage Example

The repository includes an example script `real_time_processing_onnx.py` that demonstrates how to use the ONNX models for processing audio files:

1. Install the ONNX Runtime:
   ```
   pip install onnxruntime
   ```

2. Run the example script:
   ```
   python real_time_processing_onnx.py
   ```

3. The script will:
   - Load an audio file (you need to specify the path in the script)
   - Process it using the ONNX models
   - Save the enhanced audio to 'out.wav'
   - Print the average processing time per block

The script requires the following files to be present in the working directory:
- `model_1.onnx`
- `model_2.onnx`

Sources: [real_time_processing_onnx.py:1-14](), [real_time_processing_onnx.py:47-105]()

## Performance Considerations

The ONNX format offers several advantages for deployment:

1. **Cross-platform compatibility**: ONNX models can be deployed on various platforms and frameworks
2. **Optimization**: The ONNX Runtime includes optimizations for different hardware targets
3. **Performance**: The example script measures and reports processing time, which can be used to evaluate real-time performance

For detailed performance benchmarking across different hardware platforms, see [Performance Benchmarking](#4.3).

Sources: [real_time_processing_onnx.py:59-105]()

## Limitations

There are a few limitations to be aware of when using the ONNX format:

1. The conversion currently works with TensorFlow 2.1 and may not work on macOS
2. The model parameters (block length, block shift, etc.) are fixed and cannot be changed without retraining
3. The model only supports a 16 kHz sampling rate

Sources: [convert_weights_to_onnx.py:3-5](), [real_time_processing_onnx.py:23-26](), [real_time_processing_onnx.py:49-51]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides practical instructions for using the DTLN (Dual-signal Transformation LSTM Network) system for noise suppression. It covers batch processing of audio files, real-time audio processing, and performance benchmarking across different platforms and model formats.

For information about the DTLN model architecture, see [DTLN Model Architecture](#2). For details on model deployment options, see [Model Deployment](#3).

## Overview of Usage Options

The DTLN system offers several ways to process audio:

1. **Batch Processing**: Process a folder of audio files using a trained model
2. **Real-time Processing**: Process audio in real-time using different model formats:
   - TensorFlow SavedModel format
   - TensorFlow Lite format
   - ONNX format
3. **Live Audio Processing**: Process audio from input devices in real-time

```mermaid
flowchart TD
    A["Audio Input"] --> B["DTLN Processing"]
    B --> C["Audio Output"]
    
    B --> D["Batch Processing<br>run_evaluation.py"]
    B --> E["Real-time Processing"]
    
    E --> F["SavedModel Format<br>real_time_processing.py"]
    E --> G["TF-Lite Format<br>real_time_processing_tf_lite.py"]
    E --> H["ONNX Format<br>real_time_processing_onnx.py"]
    E --> I["Live Audio<br>real_time_dtln_audio.py"]
```

Sources: [README.md:134-137](), [README.md:249-259](), [README.md:264-269](), [README.md:272-285](), [README.md:289-302]()

## Batch Processing

The DTLN system can process a folder of audio files using the `run_evaluation.py` script. This is useful for processing a large number of files without real-time constraints.

### Basic Usage

To process a folder of audio files:

```bash
python run_evaluation.py -i /path/to/input -o /path/for/processed -m ./pretrained_model/model.h5
```

Where:
- `-i` specifies the input folder containing .wav files
- `-o` specifies the output folder for processed files
- `-m` specifies the path to the model weights file

The script will create a new folder with the same structure as the input folder, and the processed files will have the same names as the input files.

### Available Pretrained Models

The repository includes several pretrained models:

| Model File | Description | Format |
|------------|-------------|--------|
| `model.h5` | Original DNS-Challenge model | Keras H5 |
| `DTLN_norm_500h.h5` | Model trained on 500h with normalization | Keras H5 |
| `DTLN_norm_40h.h5` | Model trained on 40h with normalization | Keras H5 |

Sources: [README.md:134-137](), [README.md:142-151]()

## Real-time Processing

The DTLN system supports real-time processing using different model formats. The processing pipeline is similar across formats but with implementation differences.

```mermaid
flowchart LR
    A["Audio Block<br>(32ms)"] --> B["Processing Pipeline"]
    B --> C["Enhanced Block"]
    
    subgraph "Processing Pipeline"
        D["Signal<br>Transformation"] --> E["LSTM<br>Processing"] --> F["Signal<br>Reconstruction"]
        G["State Management"] --> E
        E --> G
    end
```

### Key Considerations for Real-time Processing

- Fixed sampling rate: 16 kHz
- Fixed block length: 32 ms
- Fixed block shift: 8 ms
- Input-output delay: 32 ms
- For real-time capability, execution time must be below 8 ms

Sources: [README.md:254-258]()

### Using SavedModel Format

The SavedModel format provides a portable way to deploy the model. The `real_time_processing.py` script demonstrates how to use this format for real-time processing.

Basic workflow:

1. Load the SavedModel
2. Get the inference function
3. Process audio blocks sequentially, maintaining state between blocks

```python
# Load model
model = tf.saved_model.load('pretrained_model/dtln_saved_model')
infer = model.signatures['serving_default']

# Process block by block
y = infer(tf.constant(audio_block))['conv1d_1']
```

Sources: [README.md:249-259](), [README.md:214-237]()

### Using TensorFlow Lite Format

TensorFlow Lite provides optimized models for mobile and embedded devices. The `real_time_processing_tf_lite.py` script demonstrates how to use TF-Lite models for real-time processing.

Due to TF-Lite limitations, the DTLN model is split into two submodels:
1. First model: Processes STFT magnitude
2. Second model: Processes learned features

The FFT and iFFT operations are performed outside the models.

```mermaid
flowchart LR
    A["Audio Block"] --> B["FFT"]
    B --> C["Magnitude & Phase"]
    C --> D["model_1.tflite"]
    D --> E["Apply Mask"]
    E --> F["IFFT"]
    F --> G["model_2.tflite"]
    G --> H["Enhanced Block"]
    
    I["States 1"] --> D
    D --> J["Updated States 1"]
    J --> I
    
    K["States 2"] --> G
    G --> L["Updated States 2"]
    L --> K
```

Sources: [README.md:264-269]()

### Using ONNX Format

ONNX provides a cross-platform format for model deployment. The `real_time_processing_onnx.py` script demonstrates how to use ONNX models for real-time processing.

Similar to TF-Lite, the ONNX implementation splits the model into two parts with external FFT/iFFT processing.

Sources: [README.md:289-302]()

## Live Audio Processing

The `real_time_dtln_audio.py` script demonstrates how to process live audio using the TF-Lite model and the `sounddevice` library.

### Setup and Usage

1. Check available audio devices:
   ```bash
   python real_time_dtln_audio.py --list-devices
   ```

2. Start processing with selected input and output devices:
   ```bash
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx
   ```

3. Optional: Adjust latency if experiencing underflow issues:
   ```bash
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx --latency 0.3
   ```

This script has been tested on various platforms, including Raspberry Pi 3B+ with the quantized model.

Sources: [README.md:272-285]()

## Performance Benchmarking

The DTLN system provides tools to measure execution time across different hardware and model formats.

### Measuring Execution Time

To measure the execution time of the SavedModel format:

```bash
python measure_execution_time.py
```

### Benchmark Results

Execution times for different platforms and model formats:

| System | Processor | #Cores | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|--------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 4 | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 2 | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 4 | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift duration).

Sources: [README.md:99-108](), [README.md:238-244]()

## Model Conversion

The repository provides scripts to convert models between formats:

| Script | Purpose |
|--------|---------|
| `convert_weights_to_saved_model.py` | Convert .h5 weights to SavedModel format |
| `convert_weights_to_tf_lite.py` | Convert .h5 weights to TF-Lite format |
| `convert_weights_to_onnx.py` | Convert .h5 weights to ONNX format |

Example of ONNX conversion:
```bash
python convert_weights_to_onnx.py -m /name/of/the/model.h5 -t onnx_model_name
```

Sources: [README.md:289-297]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [run_evaluation.py](run_evaluation.py)

</details>



## Purpose and Scope

This document explains how to process a folder of audio files using the DTLN (Dual-signal Transformation LSTM Network) model for noise suppression. The batch processing functionality allows users to enhance multiple audio files at once without real-time constraints. For real-time audio processing, see [Real-time Audio Processing](#4.2).

The batch processing is implemented in the `run_evaluation.py` script, which supports:
- Processing entire folders including subfolders
- Preserving the original directory structure
- Automatic resampling of files to 16kHz
- Converting stereo files to mono
- Handling files with the same name as the original

Sources: [run_evaluation.py:1-19]()

## Overview of Batch Processing

The batch processing workflow takes a folder of noisy audio files as input, processes each file through the DTLN model, and outputs the enhanced audio files to a target folder while preserving the original directory structure.

```mermaid
flowchart LR
    A["Input Folder"] --> B["run_evaluation.py"]
    B --> C["DTLN Model"]
    C --> D["Output Folder"]
    
    subgraph "Processing Steps"
        E["Load Audio File"] --> F["Resample to 16kHz"]
        F --> G["Convert to Mono"]
        G --> H["Pad Audio"]
        H --> I["Process with Model"]
        I --> J["Remove Padding"]
        J --> K["Write Enhanced Audio"]
    end
```

Sources: [run_evaluation.py:20-105](), [README.md:134-137]()

## Command Line Usage

The batch processing script can be executed from the command line with the following parameters:

```
python run_evaluation.py -i /path/to/input/folder -o /path/to/output/folder -m /path/to/model.h5
```

Where:
- `-i` or `--in_folder`: Path to the folder containing input audio files
- `-o` or `--out_folder`: Path to the target folder for processed files
- `-m` or `--model`: Path to the trained DTLN model weights in .h5 format

Sources: [run_evaluation.py:109-131](), [README.md:134-137]()

## Processing Flow

```mermaid
flowchart TD
    A["Start"] --> B["Parse Command Line Arguments"]
    B --> C["Determine Model Type (norm_stft)"]
    C --> D["Create DTLN_model Instance"]
    D --> E["Build Model"]
    E --> F["Load Model Weights"]
    F --> G["Process Folder"]
    
    subgraph "process_folder Function"
        H["Find .wav Files"] --> I["Create Output Directories"]
        I --> J["For Each File"]
        J --> K["Process File"]
        K --> L["Print Success Message"]
    end
    
    subgraph "process_file Function"
        M["Load Audio with librosa"] --> N["Pad Audio"]
        N --> O["Predict with Model"]
        O --> P["Remove Padding"]
        P --> Q["Write Enhanced Audio"]
    end
    
    G --> H
    L --> R["End"]
```

Sources: [run_evaluation.py:30-105]()

## Key Components

### Model Loading

The script determines the model type based on the model filename and loads the appropriate weights:

```python
# Determine if the model uses normalization
if args.model.find('_norm_') != -1:
    norm_stft = True
else:
    norm_stft = False

# Create model instance and load weights
modelClass = DTLN_model()
modelClass.build_DTLN_model(norm_stft=norm_stft)
modelClass.model.load_weights(args.model)
```

Sources: [run_evaluation.py:119-129]()

### Folder Processing

The `process_folder` function handles the traversal of the input directory structure and maintains the same structure in the output folder:

```mermaid
flowchart LR
    A["Input Folder"] --> B["Subfolder 1"]
    A --> C["Subfolder 2"]
    B --> D["file1.wav"]
    B --> E["file2.wav"]
    C --> F["file3.wav"]
    
    G["Output Folder"] --> H["Subfolder 1"]
    G --> I["Subfolder 2"]
    H --> J["file1.wav (enhanced)"]
    H --> K["file2.wav (enhanced)"]
    I --> L["file3.wav (enhanced)"]
    
    D -- "process_file" --> J
    E -- "process_file" --> K
    F -- "process_file" --> L
```

Sources: [run_evaluation.py:63-104]()

### File Processing

The `process_file` function handles individual audio file processing:

1. Loads the audio file using librosa (handles resampling to 16kHz and mono conversion)
2. Pads the audio with zeros (384 samples at beginning and end)
3. Processes the audio through the DTLN model
4. Removes the padding
5. Writes the enhanced audio to the output location

Sources: [run_evaluation.py:30-60]()

## Audio Preprocessing

Before processing with the DTLN model, the audio undergoes several preprocessing steps:

| Step | Description | Implementation |
|------|-------------|----------------|
| Loading | Read audio file | `librosa.core.load()` |
| Resampling | Convert to 16kHz | `sr=16000` parameter |
| Channel conversion | Convert to mono | `mono=True` parameter |
| Padding | Add zeros at beginning and end | `np.concatenate((zero_pad, in_data, zero_pad), axis=0)` |

Sources: [run_evaluation.py:46-52]()

## Model Prediction and Output

The model prediction is performed in a single batch operation:

```python
# predict audio with the model
predicted = model.predict_on_batch(
    np.expand_dims(in_data,axis=0).astype(np.float32))
# squeeze the batch dimension away
predicted_speech = np.squeeze(predicted)
predicted_speech = predicted_speech[384:384+len_orig]
# write the file to target destination
sf.write(out_file_name, predicted_speech, fs)
```

Sources: [run_evaluation.py:53-60]()

## Available Pretrained Models

The repository includes several pretrained models that can be used with the batch processing script:

| Model | Description | Training Data |
|-------|-------------|---------------|
| `model.h5` | Original DNS-Challenge model | 500h |
| `DTLN_norm_500h.h5` | Model with STFT log magnitude normalization | 500h |
| `DTLN_norm_40h.h5` | Model with STFT log magnitude normalization | 40h |

Sources: [README.md:142-148]()

## Performance Metrics

The performance of the pretrained models on the DNS-Challenge non-reverberant test set:

| Model | PESQ [mos] | STOI [%] | SI-SDR [dB] |
|-------|------------|----------|-------------|
| Unprocessed | 2.45 | 91.52 | 9.07 |
| DTLN (500h) | 3.04 | 94.76 | 16.34 |
| DTLN norm (500h) | 3.04 | 94.47 | 16.10 |
| DTLN norm (40h) | 3.05 | 94.57 | 16.88 |

Sources: [README.md:72-93]()

## Example Use Case

```mermaid
flowchart TD
    A["Noisy Audio Dataset"] --> B["run_evaluation.py"]
    B --> C["DTLN Model"]
    C --> D["Enhanced Audio Dataset"]
    D --> E["Evaluation Metrics"]
    E --> F["PESQ"]
    E --> G["STOI"]
    E --> H["SI-SDR"]
```

Sources: [README.md:72-93](), [run_evaluation.py:1-19]()

## Limitations and Considerations

- The model expects 16kHz audio files (other sampling rates will be resampled)
- Stereo files will be downmixed to mono
- The script is designed for batch processing, not real-time applications
- Processing time depends on the hardware and the number/length of audio files

Sources: [run_evaluation.py:1-19]()

---

# Page: Real-time Audio Processing

# Real-time Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [real_time_dtln_audio.py](real_time_dtln_audio.py)

</details>



This page explains how to use the DTLN system for real-time audio processing. It covers the different implementation options, their performance characteristics, and practical usage examples. For information about batch processing of audio files, see [Batch Processing](#4.1).

## Overview

The DTLN system supports real-time audio processing through several different deployment formats:

1. TensorFlow SavedModel format
2. TensorFlow Lite format
3. ONNX format

Each format has different performance characteristics and platform compatibility. The system is designed to process audio in blocks with a fixed block length of 32 ms and a block shift of 8 ms at a sampling rate of 16 kHz.

Sources: [README.md:248-259](), [README.md:65-68]()

## Real-time Processing Architecture

The real-time processing pipeline follows a block-by-block approach where each audio block is processed independently while maintaining state between blocks.

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        A["Audio Input Block"] --> B["Buffer Management"]
        B --> C["Signal Transformation"]
        C --> D["Model Inference"]
        D --> E["Signal Reconstruction"]
        E --> F["Output Buffer"]
        F --> G["Audio Output Block"]
    end

    subgraph "State Management"
        H["LSTM States"] --> D
        D --> H
    end
```

Key characteristics of the real-time processing:
- Fixed sampling rate: 16 kHz
- Block length: 32 ms (512 samples)
- Block shift: 8 ms (128 samples)
- Input-output delay: 32 ms

For real-time capability, the execution time must be below the block shift (8 ms).

Sources: [README.md:248-259](). [real_time_dtln_audio.py:65-87]()

## Implementation Options

### TensorFlow SavedModel

The SavedModel format provides a complete TensorFlow model that can be loaded and used for inference.

```mermaid
flowchart TD
    subgraph "SavedModel Processing"
        A["Audio Block"] --> B["Load Model"]
        B --> C["Get Inference Function"]
        C --> D["Process Block"]
        D --> E["Enhanced Audio Block"]
    end

    B --> |"model = tf.saved_model.load('path')"| C
    C --> |"infer = model.signatures['serving_default']"| D
    D --> |"y = infer(tf.constant(x))['conv1d_1']"| E
```

Sources: [README.md:209-245]()

### TensorFlow Lite

The TF-Lite format splits the model into two parts and handles the FFT/IFFT operations outside the model due to TF-Lite limitations with complex numbers.

```mermaid
flowchart TD
    subgraph "TF-Lite Processing"
        A["Audio Block"] --> B["Buffer Management"]
        B --> C["FFT Calculation"]
        C --> D["Magnitude & Phase"]
        D --> E["Model 1 Inference"]
        E --> F["Apply Mask"]
        F --> G["IFFT Calculation"]
        G --> H["Model 2 Inference"]
        H --> I["Enhanced Audio Block"]
    end

    subgraph "State Management"
        J["States 1"] --> E
        E --> J
        K["States 2"] --> H
        H --> K
    end
```

Sources: [README.md:264-269](), [real_time_dtln_audio.py:90-130]()

### ONNX Format

The ONNX format also splits the model into two parts similar to the TF-Lite approach, but uses the ONNX runtime for inference.

```mermaid
flowchart TD
    subgraph "ONNX Processing"
        A["Audio Block"] --> B["Buffer Management"]
        B --> C["FFT Calculation"]
        C --> D["Magnitude & Phase"]
        D --> E["ONNX Model 1 Inference"]
        E --> F["Apply Mask"]
        F --> G["IFFT Calculation"]
        G --> H["ONNX Model 2 Inference"]
        H --> I["Enhanced Audio Block"]
    end

    subgraph "State Management"
        J["States 1"] --> E
        E --> J
        K["States 2"] --> H
        H --> K
    end
```

Sources: [README.md:289-302]()

## Performance Comparison

The execution time for each format varies across different hardware platforms:

| System | Processor | #Cores | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|--------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 4 | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 2 | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 4 | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift duration). The TF-Lite quantized model is the only option that runs in real-time on the Raspberry Pi 3 B+.

Sources: [README.md:99-108]()

## Real-time Audio Processing with sounddevice

The repository includes an example implementation of real-time audio processing using the `sounddevice` Python package and TensorFlow Lite models.

```mermaid
flowchart TD
    subgraph "Real-time Audio Processing"
        A["Audio Input"] --> B["sounddevice Callback"]
        B --> C["Input Buffer Management"]
        C --> D["FFT Calculation"]
        D --> E["TF-Lite Model 1"]
        E --> F["Apply Mask & IFFT"]
        F --> G["TF-Lite Model 2"]
        G --> H["Output Buffer Management"]
        H --> I["Audio Output"]
    end

    subgraph "State Management"
        J["LSTM States 1"] --> E
        E --> J
        K["LSTM States 2"] --> G
        G --> K
    end
```

The implementation follows these steps:
1. Initialize TF-Lite interpreters for both model parts
2. Set up audio buffers and LSTM states
3. Process audio blocks in the callback function
4. Manage input and output buffers with overlap-add

Sources: [real_time_dtln_audio.py:1-147]()

## Usage Guide

### Using the TF-Lite Implementation

To use the real-time audio processing with TF-Lite and sounddevice:

1. First, list available audio devices:
   ```
   $ python real_time_dtln_audio.py --list-devices
   ```

2. Start processing with selected input and output devices:
   ```
   $ python real_time_dtln_audio.py -i input_device_idx -o output_device_idx
   ```

3. Optional: Adjust latency if experiencing underflows:
   ```
   $ python real_time_dtln_audio.py -i input_device_idx -o output_device_idx --latency 0.3
   ```

Sources: [README.md:272-285](), [real_time_dtln_audio.py:9-16]()

### Implementation Details

The core of the real-time processing is in the callback function that processes each audio block:

1. Update the input buffer with new audio data
2. Calculate FFT of the input block
3. Extract magnitude and phase
4. Run the first model to get the mask
5. Apply the mask and calculate IFFT
6. Run the second model for time-domain enhancement
7. Update the output buffer and send to audio output

The callback function is defined in [real_time_dtln_audio.py:90-130]().

Sources: [real_time_dtln_audio.py:90-130]()

## Considerations for Integration

When integrating the DTLN model into your own real-time audio processing system, consider the following:

1. **Fixed Parameters**: The model is designed for 16 kHz audio with 32 ms blocks and 8 ms shifts. Changing these requires retraining the model.

2. **Processing Delay**: The system introduces a 32 ms delay (one block length).

3. **Execution Time**: For real-time capability, ensure the execution time is below 8 ms on your target hardware.

4. **Audio Hardware**: Be aware that audio artifacts can come from hardware issues (soundcards, drivers, etc.).

5. **Buffer Management**: Proper buffer management with overlap-add is crucial for smooth audio processing.

Sources: [README.md:248-259]()

## Troubleshooting

Common issues and solutions:

1. **Input Underflow**: If you see "input underflow" messages, try:
   - Restarting the script
   - Increasing the latency parameter (default is 0.2)
   - Using a different audio device

2. **Poor Performance**: If processing is too slow:
   - Try the quantized TF-Lite model for better performance
   - Ensure no other CPU-intensive processes are running
   - Consider hardware with better specifications

Sources: [README.md:272-285](), [real_time_dtln_audio.py:4-7]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [measure_execution_time.py](measure_execution_time.py)

</details>



This document explains how to measure and evaluate the execution time and performance of the DTLN model across different hardware platforms and deployment formats. For information about real-time audio processing implementation, see [Real-time Audio Processing](#4.2).

## Overview

Performance benchmarking is crucial for real-time audio processing applications, as the model must process audio frames faster than they are generated. The DTLN system has a block shift of 8ms, meaning the processing of each frame must complete within this time window to maintain real-time capability.

Sources: [README.md:97-111](), [measure_execution_time.py:1-14]()

## Benchmarking Methods

There are three primary methods to measure execution time for the DTLN model:

1. **Sequence Processing**: Running a sequence through the Keras model and dividing by the number of blocks
2. **Stateful Block-by-Block**: Building a stateful model in Keras and running block by block
3. **SavedModel Format**: Using TensorFlow's SavedModel format for block-by-block processing (recommended)

The repository provides tools for the third method, which offers the most portable solution and is compatible with TensorFlow Serving.

```mermaid
flowchart TD
    A["Input Block (32ms)"] --> B["Measure Start Time"]
    B --> C["Process Block"]
    C --> D["Measure End Time"]
    D --> E["Calculate Execution Time"]
    E --> F["Average Multiple Runs"]
    
    subgraph "Benchmarking Process"
        B
        C
        D
        E
        F
    end
```

Sources: [README.md:208-211](). [measure_execution_time.py:15-40]()

## Using the Benchmarking Script

The repository includes a dedicated script for measuring execution time with the SavedModel format:

1. Ensure you have the pretrained model in SavedModel format (`./pretrained_model/dtln_saved_model/`)
2. Run the benchmarking script:
   ```
   python measure_execution_time.py
   ```

The script performs the following operations:
- Loads the model in SavedModel format
- Creates random input data (512 samples)
- Processes 1010 blocks, ignoring the first 10 iterations (warm-up)
- Calculates and displays the average execution time in milliseconds

Sources: [measure_execution_time.py:23-40]()

## Performance Across Platforms

The table below shows execution times measured across different hardware platforms and model formats:

| System | Processor | #Cores | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|--------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 4 | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 2 | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 4 | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift duration).

Sources: [README.md:99-108](). [measure_execution_time.py:42-44]()

## Benchmarking Different Model Formats

The DTLN model can be deployed in various formats, each with different performance characteristics:

```mermaid
flowchart LR
    A["Trained Model (.h5)"] --> B["SavedModel Format"]
    A --> C["TF-lite Format"]
    A --> D["TF-lite Quantized"]
    A --> E["ONNX Format"]
    
    subgraph "Performance (Macbook Air 2012)"
        B["SavedModel: 1.4 ms"]
        C["TF-lite: 0.6 ms"]
        D["TF-lite Quantized: 0.4 ms"]
        E["ONNX: 1.13 ms"]
    end
```

Sources: [README.md:99-108](), [README.md:264-270](), [README.md:302]()

### SavedModel Format

The SavedModel format provides a complete TensorFlow model that maintains the full precision of the original model.

To benchmark a custom model in SavedModel format:

1. Convert your trained model to SavedModel format
2. Modify the path in `measure_execution_time.py` to point to your model
3. Run the benchmarking script

Sources: [README.md:208-245]()

### TensorFlow Lite Format

TensorFlow Lite offers improved performance, especially on mobile and embedded devices:

1. The standard TF-lite format maintains good audio quality with faster execution
2. The quantized TF-lite format further reduces execution time at a slight cost to audio quality

For the Raspberry Pi 3 B+, the quantized TF-lite model achieves 2.2 ms execution time, making it real-time capable on this resource-constrained device.

Sources: [README.md:264-270](), [README.md:90-93]()

### ONNX Format

The ONNX format provides cross-platform compatibility:

1. Execution time on a Macbook Air mid 2012 is approximately 1.13 ms per block
2. Performance is between SavedModel and TF-lite formats

Sources: [README.md:289-302]()

## Performance vs. Quality Tradeoffs

When benchmarking, it's important to consider the tradeoff between execution speed and audio quality:

| Model Format | PESQ [mos] | STOI [%] | SI-SDR [dB] | Performance Impact |
|--------------|------------|----------|-------------|-------------------|
| Original (500h) | 3.04 | 94.76 | 16.34 | Baseline |
| TF-lite (500h) | 2.98 | 94.75 | 16.20 | Slight quality reduction |
| TF-lite quantized (500h) | 2.95 | 94.47 | 15.71 | Introduces some quantization noise |

The quantized TF-lite model introduces some quantization noise but maintains high audio quality while significantly improving execution time, especially on resource-constrained devices.

Sources: [README.md:72-93]()

## Real-Time Capability Considerations

For a system to be real-time capable, several factors must be considered:

1. **Execution Time**: Must be below the block shift duration (8 ms)
2. **Fixed Parameters**: 
   - Sampling rate: 16 kHz
   - Block length: 32 ms
   - Block shift: 8 ms
3. **System Latency**: The input-output delay is 32 ms (block length)
4. **Hardware Considerations**: Audio interfaces, drivers, and system load can affect real-time performance

```mermaid
flowchart TD
    A["Audio Input"] --> B["Block Processing (32ms)"]
    B --> C["Model Execution"]
    C --> D["Audio Output"]
    
    E["Real-time Boundary: 8ms"] -.-> C
    
    subgraph "Latency Components"
        F["Block Length: 32ms"]
        G["Processing Time: Variable"]
        H["Total Latency: ≥ 32ms"]
    end
```

Sources: [README.md:252-258]()

## Custom Benchmarking

To benchmark your own model or on different hardware:

1. Convert your model to the desired format (SavedModel, TF-lite, or ONNX)
2. Modify the benchmarking scripts to load your model
3. Run the benchmarking on your target hardware
4. Compare execution times against the 8 ms threshold for real-time capability

For TF-lite and ONNX formats, refer to the conversion scripts and real-time processing examples in the repository.

Sources: [README.md:208-302]()

## Conclusion

Performance benchmarking is essential for ensuring real-time capability of the DTLN model. The repository provides tools and pretrained models in various formats to accommodate different hardware platforms and performance requirements.

For resource-constrained devices like the Raspberry Pi, the quantized TF-lite model offers the best performance while maintaining acceptable audio quality. For desktop systems, all formats provide real-time capability, allowing you to choose based on other factors such as integration requirements or cross-platform compatibility.

Sources: [README.md:97-111](), [README.md:252-258]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [eval_env.yml](eval_env.yml)
- [tflite_env.yml](tflite_env.yml)
- [train_env.yml](train_env.yml)

</details>



This document provides a comprehensive guide for setting up the required environments for training, evaluating, and deploying the DTLN (Dual-signal Transformation LSTM Network) noise suppression system. The guide covers different environment configurations for specific use cases, including training, evaluation, and real-time processing with various model formats.

## Overview of Environment Requirements

The DTLN system requires different Python environments depending on your intended use case:

1. **Training Environment**: For training new DTLN models (requires GPU)
2. **Evaluation Environment**: For evaluating and processing audio with trained models (CPU sufficient)
3. **TF-Lite Environment**: For real-time processing using TensorFlow Lite models (optimized for edge devices)

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Training Environment"]
    A --> C["Evaluation Environment"]
    A --> D["TF-Lite Environment"]
    
    B --> E["GPU Required"]
    B --> F["TensorFlow 2.x with CUDA"]
    
    C --> G["CPU Sufficient"]
    C --> H["TensorFlow 2.x"]
    
    D --> I["Edge Devices"]
    D --> J["TF-Lite Runtime"]
```

Sources: [README.md:156-181]()

## Common Dependencies

All environments share some common Python package dependencies:

| Package | Purpose |
|---------|---------|
| TensorFlow | Core deep learning framework (version varies by environment) |
| librosa | Audio processing library |
| wavinfo | WAV file metadata handling |
| numpy | Numerical computing |
| soundfile | Audio file I/O |

Additional packages are installed automatically when using conda environments.

Sources: [README.md:156-164]()

## Training Environment Setup

The training environment requires a GPU with at least 5 GB of memory. The recommended configuration includes:

- TensorFlow 2.1 or higher
- NVIDIA driver 418 or higher
- CUDA 10.1
- cuDNN 7.6.5

To create the training environment using conda:

```bash
conda env create -f train_env.yml
```

After creating the environment, activate it with:

```bash
conda activate train_env
```

```mermaid
flowchart LR
    A["Hardware Requirements"] --> B["GPU (5GB+ Memory)"]
    A --> C["NVIDIA Driver 418+"]
    
    D["Software Stack"] --> E["CUDA 10.1"]
    D --> F["cuDNN 7.6.5"]
    D --> G["TensorFlow 2.1+ GPU"]
    
    H["Training Process"] --> I["run_training.py"]
    I --> J["DTLN_model.py"]
```

Sources: [README.md:164-170](), [train_env.yml:1-121]()

## Evaluation Environment Setup

For evaluation and inference using trained models, a CPU-only environment is sufficient. This environment is lighter and doesn't require GPU support:

To create the evaluation environment using conda:

```bash
conda env create -f eval_env.yml
```

After creating the environment, activate it with:

```bash
conda activate eval_env
```

The evaluation environment includes TensorFlow 2.2 CPU version and all necessary dependencies for processing audio files with the DTLN model.

```mermaid
flowchart LR
    A["Evaluation Environment"] --> B["TensorFlow 2.2 CPU"]
    A --> C["Audio Processing Libraries"]
    
    D["Processing Scripts"] --> E["run_evaluation.py"]
    D --> F["real_time_processing.py"]
    
    E --> G["Batch Processing"]
    F --> H["Real-time Processing"]
```

Sources: [README.md:171-175](), [eval_env.yml:1-118]()

## TF-Lite Environment Setup

For deploying models on edge devices or for real-time processing with minimal resources, the TF-Lite environment is recommended:

```bash
conda env create -f tflite_env.yml
```

After creating the environment, activate it with:

```bash
conda activate tflite-env
```

The TF-Lite environment requires the TensorFlow Lite runtime, which must be downloaded separately. The runtime can be installed with:

```bash
pip install tflite_runtime
```

Note: The TF-Lite runtime version should match your TensorFlow version. For the provided environment, version 2.1.0.post1 is used.

```mermaid
flowchart TD
    A["TF-Lite Environment"] --> B["TF-Lite Runtime"]
    A --> C["Audio Libraries"]
    A --> D["sounddevice"]
    
    E["Processing Scripts"] --> F["real_time_processing_tf_lite.py"]
    E --> G["real_time_dtln_audio.py"]
    
    F --> H["Block Processing"]
    G --> I["Live Audio Processing"]
```

Sources: [README.md:176-181](), [tflite_env.yml:1-72]()

## Hardware Requirements and Performance Considerations

The hardware requirements vary depending on the deployment scenario:

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Desktop PC | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air 2012 | Intel I7 3667U @ 2.0 GHz | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift time). The quantized TF-Lite model is the only option that runs in real-time on the Raspberry Pi 3 B+.

```mermaid
flowchart LR
    A["Hardware Performance"] --> B["Desktop PC"]
    A --> C["Laptop"]
    A --> D["Raspberry Pi"]
    
    B --> E["All Models Real-time"]
    C --> F["All Models Real-time"]
    D --> G["Only TF-Lite Quantized Real-time"]
    
    H["Real-time Threshold"] --> I["< 8ms Execution Time"]
```

Sources: [README.md:99-108]()

## ONNX Environment Setup

For cross-platform deployment, ONNX format is supported. To set up an environment for ONNX conversion and inference:

1. Install TensorFlow 2.1
2. Install keras2onnx from source (https://github.com/onnx/keras-onnx)
3. Install the ONNX runtime:

```bash
pip install onnxruntime
```

Note: The ONNX conversion does not work on MacOS.

```mermaid
flowchart TD
    A["ONNX Environment"] --> B["TensorFlow 2.1"]
    A --> C["keras2onnx"]
    A --> D["onnxruntime"]
    
    E["Conversion Process"] --> F["convert_weights_to_onnx.py"]
    F --> G["model_1.onnx + model_2.onnx"]
    
    H["Inference"] --> I["real_time_processing_onnx.py"]
```

Sources: [README.md:288-302]()

## Environment Verification

After setting up your environment, you can verify it by running a simple test:

For evaluation environment:
```bash
python run_evaluation.py -i test_audio -o test_output -m ./pretrained_model/model.h5
```

For TF-Lite environment:
```bash
python real_time_processing_tf_lite.py
```

For ONNX environment:
```bash
python real_time_processing_onnx.py
```

## Troubleshooting Common Issues

1. **CUDA/cuDNN compatibility issues**: Ensure your NVIDIA driver, CUDA, and cuDNN versions are compatible with your TensorFlow version.

2. **Audio device issues**: When using `real_time_dtln_audio.py`, check available audio devices with:
   ```bash
   python real_time_dtln_audio.py --list-devices
   ```
   If experiencing input underflow, increase latency:
   ```bash
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx --latency 0.3
   ```

3. **TF-Lite runtime installation**: If pip installation fails, download the appropriate wheel file from the TensorFlow website and install manually.

Sources: [README.md:276-285]()

## Environment Selection Guide

Choose the appropriate environment based on your use case:

1. **Training new models**: Use the training environment with GPU support
2. **Batch processing audio files**: Use the evaluation environment
3. **Real-time processing on desktop/laptop**: Use any environment
4. **Real-time processing on edge devices**: Use the TF-Lite environment with quantized models
5. **Cross-platform deployment**: Use the ONNX environment

For more information about model deployment options, see [Model Deployment](#3).

Sources: [README.md:156-181]()

---

# Page: Pretrained Models

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [pretrained_model/DTLN_norm_500h_saved_model/saved_model.pb](pretrained_model/DTLN_norm_500h_saved_model/saved_model.pb)
- [pretrained_model/model_quant_1.tflite](pretrained_model/model_quant_1.tflite)
- [pretrained_model/model_quant_2.tflite](pretrained_model/model_quant_2.tflite)

</details>



This page provides an overview of the pretrained models available in the DTLN repository, their characteristics, performance metrics, and how to use them for noise suppression tasks. For information about model deployment options, see [Model Deployment](#3).

## Overview of Available Models

The DTLN repository includes several pretrained models in different formats, each optimized for specific deployment scenarios. These models have been trained on noise and speech datasets and are ready to use for real-time noise suppression.

### Model Formats

The repository provides the following model formats:

| Format | Description | Use Case |
|--------|-------------|----------|
| `.h5` | Original Keras model weights | Training and evaluation |
| SavedModel | TensorFlow's deployment format | Server-side deployment |
| TF-Lite | Optimized for mobile/embedded | Resource-constrained devices |
| ONNX | Cross-platform format | Platform-independent deployment |

Sources: [README.md:142-151]()

## Model Variants

### Training Dataset Variants

The repository includes models trained on different amounts of data:

1. **DTLN (500h)** - Trained on 500 hours of noisy speech data
2. **DTLN norm (500h)** - Trained on 500 hours with normalization of STFT log magnitudes
3. **DTLN norm (40h)** - Trained on 40 hours with normalization of STFT log magnitudes

The normalization of log magnitudes makes the model more robust against level variations without decreasing performance.

Sources: [README.md:79-93]()

### Model File Structure

```mermaid
flowchart TD
    subgraph "Pretrained Models"
        A["pretrained_model/"] --> B["model.h5"]
        A --> C["DTLN_norm_500h.h5"]
        A --> D["DTLN_norm_40h.h5"]
        A --> E["dtln_saved_model/"]
        A --> F["DTLN_norm_500h_saved_model/"]
        A --> G["DTLN_norm_40h_saved_model/"]
        A --> H["model_1.tflite"]
        A --> I["model_2.tflite"]
        A --> J["model_quant_1.tflite"]
        A --> K["model_quant_2.tflite"]
        A --> L["model_1.onnx"]
        A --> M["model_2.onnx"]
    end
```

Sources: [README.md:142-151]()

## Performance Metrics

The following table shows the performance of different model variants on the DNS-Challenge non-reverberant test set:

| Model | PESQ [mos] | STOI [%] | SI-SDR [dB] | TF version |
|-------|------------|----------|-------------|------------|
| Unprocessed | 2.45 | 91.52 | 9.07 | - |
| NsNet (Baseline) | 2.70 | 90.56 | 12.57 | - |
| DTLN (500h) | 3.04 | 94.76 | 16.34 | 2.1 |
| DTLN (500h) TF-lite | 2.98 | 94.75 | 16.20 | TF-lite |
| DTLN (500h) TF-lite quantized | 2.95 | 94.47 | 15.71 | TF-lite quantized |
| DTLN norm (500h) | 3.04 | 94.47 | 16.10 | 2.2 |
| DTLN norm (40h) | 3.05 | 94.57 | 16.88 | 2.2 |
| DTLN norm (40h) TF-lite | 2.98 | 94.56 | 16.58 | TF-lite |
| DTLN norm (40h) TF-lite quantized | 2.98 | 94.51 | 16.22 | TF-lite quantized |

Key observations:
- The conversion to TF-lite slightly reduces performance
- Dynamic range quantization introduces some quantization noise but maintains high audio quality
- The normalization of STFT log magnitudes makes the model more robust against level variations
- With data augmentation, the model can be effectively trained on just 40 hours of data

Sources: [README.md:72-93]()

## Execution Times

The execution times for different model formats across various hardware platforms:

| System | Processor | #Cores | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|--------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 4 | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 2 | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 4 | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms. The TF-lite quantized model is real-time capable even on the Raspberry Pi 3 B+.

Sources: [README.md:99-108]()

## Model Architecture and Processing Flow

The DTLN model consists of two stages that process audio frames sequentially. When deployed in formats like TF-lite or ONNX, the model is split into two separate models that need to be executed in sequence.

```mermaid
flowchart LR
    subgraph "DTLN Processing Pipeline"
        A["Audio Input"] --> B["Block Processing"]
        B --> C["FFT"]
        C --> D["Magnitude & Phase"]
        D --> E["model_1.tflite/model_1.onnx"]
        E --> F["Mask"]
        F --> G["Apply Mask"]
        G --> H["IFFT"]
        H --> I["model_2.tflite/model_2.onnx"]
        I --> J["Enhanced Block"]
        J --> K["Overlap-Add"]
        K --> L["Audio Output"]
        
        M["States 1"] --> E
        E --> N["Updated States 1"]
        N --> M
        
        O["States 2"] --> I
        I --> P["Updated States 2"]
        P --> O
    end
```

Sources: [README.md:264-275]()

## Using Pretrained Models

### Batch Processing with Original Model

To process a folder of audio files using the pretrained model:

```bash
python run_evaluation.py -i /path/to/input -o /path/for/processed -m ./pretrained_model/model.h5
```

This will create a new folder with the same structure as the input folder, and the processed files will have the same names as the input files.

Sources: [README.md:134-137]()

### Real-time Processing with Different Model Formats

#### SavedModel Format

The SavedModel format is used for server-side deployment and can be loaded using TensorFlow's saved_model API:

```python
import tensorflow as tf
model = tf.saved_model.load('pretrained_model/dtln_saved_model')
infer = model.signatures['serving_default']
```

For more details on real-time processing with SavedModel, see [SavedModel Format](#3.1).

Sources: [README.md:209-246]()

#### TF-Lite Format

The TF-Lite format is optimized for mobile and embedded devices. The model is split into two parts:

1. `model_1.tflite` - Processes the STFT magnitude
2. `model_2.tflite` - Processes the output of the first model

For more details on real-time processing with TF-Lite, see [TensorFlow Lite Format](#3.2).

Sources: [README.md:264-275]()

#### ONNX Format

The ONNX format provides cross-platform compatibility. Similar to TF-Lite, the model is split into two parts:

1. `model_1.onnx` - Processes the STFT magnitude
2. `model_2.onnx` - Processes the output of the first model

For more details on real-time processing with ONNX, see [ONNX Format](#3.3).

Sources: [README.md:289-302]()

## Model Conversion Workflow

The following diagram illustrates the workflow for converting the original `.h5` model to different deployment formats:

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_saved_model.py"]
    A --> C["convert_weights_to_tf_lite.py"]
    A --> D["convert_weights_to_onnx.py"]
    
    B --> E["SavedModel Format"]
    C --> F["TF-lite Format"]
    D --> G["ONNX Format"]
    
    E --> H["real_time_processing.py"]
    F --> I["real_time_processing_tf_lite.py"]
    F --> J["real_time_dtln_audio.py"]
    G --> K["real_time_processing_onnx.py"]
```

Sources: [README.md:209-302]()

## Considerations for Model Selection

When choosing which pretrained model to use, consider the following factors:

1. **Hardware constraints**: For resource-constrained devices like Raspberry Pi, use the TF-lite quantized model
2. **Performance requirements**: If maximum audio quality is needed, use the original `.h5` model or SavedModel format
3. **Cross-platform compatibility**: For deployment across different platforms, use the ONNX format
4. **Robustness to level variations**: Use the normalized models (`DTLN_norm_*`) for better handling of varying input levels

The DTLN norm (40h) model provides the best balance of performance and efficiency, achieving a PESQ score of 3.05 while being trainable on a smaller dataset.

Sources: [README.md:72-108]()

## Audio Samples

The repository includes audio samples processed with the TF-lite model to demonstrate the noise suppression capabilities:

| Noise Type | Noisy Sample | Enhanced Sample |
|------------|--------------|-----------------|
| Air conditioning | Sample 1 | Sample 1 (enhanced) |
| Music | Sample 2 | Sample 2 (enhanced) |
| Bus | Sample 3 | Sample 3 (enhanced) |

Sources: [README.md:113-123]()

## Technical Specifications

All pretrained models have the following fixed specifications:

- Sampling rate: 16 kHz
- Block length: 32 ms
- Block shift: 8 ms
- Input-output delay: 32 ms

For real-time capability, the execution time must be below the block shift (8 ms).

Sources: [README.md:248-258]()