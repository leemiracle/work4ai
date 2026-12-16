# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to FILM (Frame Interpolation for Large Motion), a high-quality frame interpolation system implemented in TensorFlow 2. FILM transforms near-duplicate photos into smooth slow-motion footage by generating intermediate frames between existing frames, without requiring pre-trained networks for optical flow or depth estimation.

For installation instructions, see [Installation](#1.1). For detailed explanations of the system architecture, see [System Architecture](#2).

## Purpose and Scope

FILM aims to solve the challenging problem of interpolating frames between images that contain large motion. Unlike many existing approaches, FILM uses a unified single-network approach that doesn't rely on additional pre-trained networks. The system provides:

1. A complete pipeline from data preparation to inference
2. Command-line tools for various interpolation tasks
3. Support for both single and multiple frame interpolation
4. High-resolution image processing capabilities
5. Training pipelines with different loss functions

Sources: [README.md:5-7](), [README.md:90-126]()

## System Architecture

```mermaid
flowchart TD
    subgraph "FILM System"
        A["FILM Neural Network"] --> B["Frame Interpolation"]
        A --> C["Model Training"]
        A --> D["Evaluation"]
        
        B --> E["interpolator_cli"]
        B --> F["interpolator_test"]
        C --> G["training.train"]
        C --> H["build_saved_model_cli"]
        D --> I["eval_cli"]
        
        J["Pre-trained Models"] --> B
    end
    
    subgraph "Input/Output"
        K["Input Frames"] --> B
        B --> L["Interpolated Frames"]
        L --> M["Output Video"]
    end
    
    subgraph "Model Components"
        N["Multi-scale Feature Extractor"]
        O["Shared Convolution Weights"]
    end
    
    A --> N
    A --> O
```

The FILM system consists of a neural network model at its core that performs frame interpolation. The system provides interfaces for running inference, training models, and evaluating performance. The architecture uses a multi-scale feature extractor with shared convolution weights across scales.

Sources: [README.md:5-7](), [README.md:85-126]()

## Key Components

### Neural Network Model

FILM employs a neural network that:
- Takes two input frames and generates intermediate frames
- Uses a multi-scale feature extractor 
- Shares the same convolution weights across scales
- Can be trained using only frame triplets

The model can be trained with different loss functions:
- L1 loss
- VGG-based perceptual loss
- Style loss

Sources: [README.md:5-7](), [README.md:164-172]()

### Command-Line Interfaces

```mermaid
graph TD
    A["FILM System"] --> B["Frame Interpolation"]
    A --> C["Model Training"]
    A --> D["Evaluation"]
    A --> E["Dataset Creation"]
    
    B --> F["eval.interpolator_test"]
    B --> G["eval.interpolator_cli"]
    
    C --> H["training.train"]
    C --> I["training.build_saved_model_cli"]
    
    D --> J["eval.eval_cli"]
    
    E --> K["datasets.create_*_tfrecord"]
    
    F --> L["Single frame interpolation"]
    G --> M["Multiple frame interpolation"]
    G --> N["Video generation"]
```

The system provides multiple command-line interfaces:
- `eval.interpolator_test`: For single frame interpolation between two input frames
- `eval.interpolator_cli`: For multiple frame interpolation and video generation
- `training.train`: For training new models with different loss functions
- `training.build_saved_model_cli`: For creating saved models from checkpoints
- `eval.eval_cli`: For evaluating model performance on benchmark datasets
- `datasets.create_*_tfrecord`: For creating TFRecord files from various datasets

Sources: [README.md:85-126](), [README.md:147-160](), [README.md:180-185](), [README.md:197-236]()

## Interpolation Capabilities

### Single Frame Interpolation

The system can generate a single intermediate frame between two input frames using the `interpolator_test` tool. This is useful for generating frames at specific time points (e.g., t=0.5 for the middle frame).

### Multiple Frame Interpolation

For generating multiple in-between frames, the system uses the `interpolator_cli` tool with the `--times_to_interpolate` parameter. This controls how many times the frame interpolator is invoked, with each invocation doubling the number of frames.

### High-Resolution Support

FILM supports high-resolution frame interpolation using a patch-based approach. By setting `--block_height` and `--block_width` parameters, input images can be subdivided into patches that are processed independently and then reconstructed into the final interpolated frame.

Sources: [README.md:90-126](), [README.md:27-29]()

## Data Flow

```mermaid
flowchart LR
    A["Input Frames"] --> B["FILM Neural Network"]
    B --> C["Feature Extraction"]
    C --> D["Frame Synthesis"]
    D --> E["Interpolated Frame(s)"]
    
    subgraph "Multiple Frame Generation"
        F["Input Frame Pair"] --> G["Recursive Midpoint Interpolation"]
        G --> H["Multiple Output Frames"]
    end
    
    subgraph "High-Resolution Processing"
        I["Input Images"] --> J["Image Subdivision"]
        J --> K["Patch Processing"]
        K --> L["Reconstruction"]
        L --> M["High-Res Output"]
    end
```

The data flow in FILM consists of:
1. Input frames are fed into the neural network
2. The network extracts features at multiple scales
3. The features are processed to synthesize intermediate frames
4. For multiple frame generation, recursive midpoint interpolation is used
5. For high-resolution images, a patch-based approach divides the image, processes each patch, and reconstructs the final output

Sources: [README.md:90-126](), [README.md:27-29]()

## Pre-trained Models

FILM provides pre-trained models with three different training objectives:
- L1: Uses L1 loss for training
- VGG: Uses VGG-based perceptual loss
- Style: Uses style loss

These models can be downloaded from Google Drive and used directly for inference without retraining.

Sources: [README.md:60-83]()

## Datasets

The system supports several benchmark datasets for training and evaluation:
- Vimeo-90K: Primary training dataset
- Middlebury-Other: For evaluation
- UCF101: For evaluation
- Xiph: For evaluation

Each dataset can be processed into TFRecord format using the provided dataset creation scripts.

Sources: [README.md:128-160]()

## Training and Evaluation

FILM provides a complete training pipeline with different loss functions. The training process outputs checkpoints and a SavedModel for inference. The system also includes evaluation tools for benchmark datasets, measuring performance using metrics like PSNR and SSIM.

Sources: [README.md:162-236]()

## Typical Usage

The most common usage scenarios include:
1. Generating a single intermediate frame between two images
2. Creating a slow-motion video sequence from a set of input frames
3. Training a custom model with different loss functions
4. Evaluating model performance on benchmark datasets

Sources: [README.md:85-126](), [README.md:162-236]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [WINDOWS_INSTALLATION.md](WINDOWS_INSTALLATION.md)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing and setting up the FILM (Frame Interpolation for Large Motion) system on different platforms. It covers system requirements, installation options, dependencies setup, and pre-trained model preparation to get you ready to run frame interpolation tasks.

For information about running the system after installation, see [Command-line Interfaces](#3) and its subpages.

## System Requirements

### Hardware Requirements

- **GPU**: NVIDIA GPU with CUDA support (recommended for optimal performance)
- **RAM**: 8GB minimum, 16GB or more recommended for high-resolution interpolation
- **Disk Space**: ~2GB for source code and dependencies, plus ~500MB for each pre-trained model

### Software Prerequisites

- Python 3.9
- Git
- ffmpeg

Sources: [README.md:31-56]()

## Installation Overview

The FILM system can be installed using either Docker or a native installation approach.

```mermaid
flowchart TD
    subgraph "Installation Options"
        A["Get Source Code"] --> B["Choose Installation Method"]
        B --> C["Docker Installation"]
        B --> D["Native Installation"]
        
        C --> E["Pull Docker Image"]
        E --> F["Install Dependencies"]
        
        D --> G["Set up Python Environment"]
        G --> H["Install CUDA/cuDNN"]
        H --> I["Install Dependencies"]
        
        F --> J["Download Pre-trained Models"]
        I --> J
        
        J --> K["Ready to Use"]
    end
```

Sources: [README.md:31-56]()

## Getting the Source Code

First, clone the repository and navigate to the project directory:

```bash
git clone https://github.com/google-research/frame-interpolation
cd frame-interpolation
```

Sources: [README.md:31-38]()

## Installation Methods

### Option 1: Docker Installation

Using Docker is the recommended approach as it ensures a consistent environment with all dependencies pre-configured.

1. Pull the recommended Docker base image:

```bash
docker pull gcr.io/deeplearning-platform-release/tf2-gpu.2-6:latest
```

2. After pulling the Docker image, you can create and run a container with the source code mounted.

Sources: [README.md:40-44]()

### Option 2: Native Installation

If you prefer not to use Docker, you can set up your environment directly on your machine.

#### Setting up the Python Environment

1. Install [Anaconda Python 3.9](https://www.anaconda.com/products/individual)
2. Create and activate a new Conda environment:

```bash
conda create -n frame_interpolation pip python=3.9
conda activate frame_interpolation
```

Sources: [README.md:46-49](), [WINDOWS_INSTALLATION.md:3-27]()

#### Setting up NVIDIA GPU Support

1. Install [CUDA Toolkit 11.2.1](https://developer.nvidia.com/cuda-11.2.1-download-archive)
2. Install [cuDNN 8.1.0](https://developer.nvidia.com/rdp/cudnn-download)

```mermaid
flowchart LR
    A["Python Environment"] --> B["TensorFlow 2.6.2"]
    C["CUDA Toolkit 11.2.1"] --> B
    D["cuDNN 8.1.0"] --> B
    B --> E["FILM Neural Network"]
    F["Pre-trained Models"] --> E
    G["Dependencies"] --> E
    
    subgraph "GPU Support Components"
        C
        D
    end
    
    subgraph "Python Dependencies"
        B
        G
    end
```

Sources: [README.md:46-49](), [WINDOWS_INSTALLATION.md:29-58](), [requirements.txt:1-14]()

## Installing Dependencies

Install the required Python packages and ffmpeg:

```bash
pip install -r requirements.txt
```

For Linux/macOS:
```bash
sudo apt-get install -y ffmpeg
```

For Windows:
```bash
conda install -c conda-forge ffmpeg
```

The key dependencies include:
- TensorFlow 2.6.2
- TensorFlow Datasets 4.4.0
- TensorFlow Addons 0.15.0
- Gin Config 0.5.0
- Media processing libraries

Sources: [README.md:51-56](), [requirements.txt:1-14](), [WINDOWS_INSTALLATION.md:66-69]()

## Downloading Pre-trained Models

1. Create a directory to store the pre-trained models (ideally outside the project directory):

```bash
mkdir -p <pretrained_models>
```

2. Download pre-trained TF2 Saved Models from [Google Drive](https://drive.google.com/drive/folders/1q8110-qp225asX3DQvZnfLfJPkCHmDpy?usp=sharing) and place them in the `<pretrained_models>` directory.

The downloaded folder should have the following structure:

```
<pretrained_models>/
├── film_net/
│   ├── L1/
│   ├── Style/
│   ├── VGG/
├── vgg/
│   ├── imagenet-vgg-verydeep-19.mat
```

```mermaid
flowchart TD
    subgraph "Pre-trained Models Structure"
        A["<pretrained_models>"] --> B["film_net"]
        A --> C["vgg"]
        
        B --> D["L1"]
        B --> E["Style"]
        B --> F["VGG"]
        
        C --> G["imagenet-vgg-verydeep-19.mat"]
        
        D --> D1["saved_model"]
        E --> E1["saved_model"]
        F --> F1["saved_model"]
        
        subgraph "Model Components"
            D1 --> H["Variables"]
            D1 --> I["Assets"]
            D1 --> J["SavedModel.pb"]
        end
    end
```

Sources: [README.md:60-83]()

## Platform-Specific Instructions

### Linux and macOS

The instructions provided in the previous sections should work directly for Linux and macOS environments.

### Windows

Windows installation requires some additional steps and configurations:

1. Environment variable setup for CUDA:
   - Add the following paths to your system's Environment Variables:
     - `<INSTALL_PATH>\NVIDIA GPU Computing Toolkit\CUDA\v11.2\bin`
     - `<INSTALL_PATH>\NVIDIA GPU Computing Toolkit\CUDA\v11.2\libnvvp`
     - `<INSTALL_PATH>\NVIDIA GPU Computing Toolkit\CUDA\v11.2\include`
     - `<INSTALL_PATH>\NVIDIA GPU Computing Toolkit\CUDA\v11.2\extras\CUPTI\lib64`
     - `<INSTALL_PATH>\NVIDIA GPU Computing Toolkit\CUDA\v11.2\cuda\bin`

2. Install ffmpeg via Conda instead of apt-get:
   ```bash
   conda install -c conda-forge ffmpeg
   ```

3. When running Python commands, use `python` instead of `python3`.

Sources: [WINDOWS_INSTALLATION.md:1-90]()

## Verification

After installation, you can verify that the system is working correctly by running a simple interpolation test:

For Linux/macOS:
```bash
python3 -m eval.interpolator_test \
   --frame1 photos/one.png \
   --frame2 photos/two.png \
   --model_path <pretrained_models>/film_net/Style/saved_model \
   --output_frame photos/output_middle.png
```

For Windows:
```bash
python -m eval.interpolator_test --frame1 photos\one.png --frame2 photos\two.png --model_path <pretrained_models>\film_net\Style\saved_model --output_frame photos\output_middle.png
```

This command should generate an interpolated frame and save it as `photos/output_middle.png`.

```mermaid
flowchart LR
    subgraph "Verification Process"
        A["Input Frame 1"] --> B["eval.interpolator_test"]
        C["Input Frame 2"] --> B
        D["Pre-trained Model"] --> B
        B --> E["Interpolated Frame"]
    end
    
    subgraph "Code Mapping"
        B --- F["python -m eval.interpolator_test"]
        D --- G["--model_path <path>/film_net/Style/saved_model"]
        E --- H["--output_frame <path>/output_middle.png"]
    end
```

Sources: [README.md:85-102](), [WINDOWS_INSTALLATION.md:72-76]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| CUDA/cuDNN not found | Verify environment variables are correctly set |
| TensorFlow GPU not detected | Run `python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"` to check GPU detection |
| Import errors for dependencies | Ensure all packages in requirements.txt are installed |
| Pre-trained model loading error | Check that the model directory structure matches the expected format |

### Verifying GPU Support

To verify that TensorFlow can access your GPU:

```bash
python -c "import tensorflow as tf; print(tf.reduce_sum(tf.random.normal([1000, 1000])))"
```

You should see a message indicating that a GPU device was created.

Sources: [WINDOWS_INSTALLATION.md:50-58]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator.py](eval/interpolator.py)
- [eval/util.py](eval/util.py)

</details>



This document provides a comprehensive overview of the system architecture of the FILM (Frame Interpolation for Large Motion) framework. It describes the overall design, key components, and their interactions in the system. For information about using specific command-line interfaces, see [Command-line Interfaces](#3). For details on the interpolation algorithms themselves, see [Interpolation Engine](#4).

## High-Level Architecture Overview

The FILM system architecture is designed around a neural network model that performs frame interpolation without requiring pre-trained networks for optical flow or depth estimation.

### System Component Diagram

```mermaid
graph TD
    A["FILM Neural Network"] --> B["Interpolator Class"]
    B --> C["Frame Processing Pipeline"]
    
    subgraph "Core Components"
        A
        B
        D["Recursive Interpolation"]
        E["Patch-based Processing"]
    end
    
    B --> D
    B --> E
    
    subgraph "Command-line Interfaces"
        F["interpolator_test"]
        G["interpolator_cli"]
    end
    
    B --> F
    B --> G
    
    H["Input Frames"] --> B
    B --> I["Output Frames/Video"]
    
    J["SavedModel"] --> A
```

Sources: [README.md:5-8](), [eval/interpolator.py:15-24]()

## Core Components

The FILM system consists of several core components that work together to provide frame interpolation functionality.

### Interpolator Class

The `Interpolator` class serves as the main interface for the frame interpolation functionality. It loads a TensorFlow SavedModel and provides methods for interpolating frames.

```mermaid
classDiagram
    class "Interpolator" {
        -_model: tf.saved_model
        -_align: int
        -_block_shape: List[int]
        +__init__(model_path, align, block_shape)
        +interpolate(x0, x1, dt): np.ndarray
        +__call__(x0, x1, dt): np.ndarray
    }
```

Key features of the Interpolator:
- Loads and wraps a TensorFlow SavedModel
- Provides direct frame interpolation via `interpolate()` method
- Supports patch-based high-resolution processing
- Handles alignment padding for model requirements

Sources: [eval/interpolator.py:129-210]()

### Neural Network Model

The FILM neural network is the core algorithm that performs the actual frame interpolation.

```mermaid
flowchart LR
    A["Input Frames (x0, x1)"] --> B["FILM Neural Network"]
    C["Interpolation Time (dt)"] --> B
    B --> D["Interpolated Frame"]
    
    subgraph "Neural Network"
        E["Multi-scale Feature Extractor"]
        F["Shared Convolution Weights"]
        G["Frame Synthesis"]
    end
    
    B --> E
    E --> F
    F --> G
    G --> D
```

The model accepts two input frames and a time parameter (between 0 and 1) and produces an interpolated frame at the specified time. It uses a multi-scale feature extractor with shared convolution weights across scales.

Sources: [README.md:5-8]()

### Frame Processing Pipeline

The system includes utilities for processing frames at various stages:

```mermaid
graph TD
    A["Input Frame Files"] --> B["read_image()"]
    B --> C["Frame Data (numpy arrays)"]
    C --> D["Interpolator"]
    D --> E["Interpolated Frame Data"]
    E --> F["write_image()"]
    F --> G["Output Frame Files"]
    
    H["interpolate_recursively_from_files()"] --> I["_recursive_generator()"]
    I --> D
```

These utilities handle:
- Reading image files and converting to numpy arrays
- Processing frames through the interpolator
- Writing output frames to files
- Creating videos from interpolated frames

Sources: [eval/util.py:29-59](), [eval/util.py:62-154]()

## Data Flow

The following diagram illustrates how data flows through the FILM system:

```mermaid
flowchart LR
    A["Input Frames"] --> B["Image Loading"]
    B --> C["Numpy Arrays"]
    C --> D["Interpolator.__call__()"]
    
    subgraph "Processing Options"
        E["Direct Interpolation"]
        F["Recursive Interpolation"]
        G["Patch-based High-Resolution"]
    end
    
    D --> E
    D --> F
    D --> G
    
    E --> H["Output Frames"]
    F --> H
    G --> H
    
    H --> I["Image Writing / Video Creation"]
    
    J["TensorFlow SavedModel"] --> D
```

### Processing Modes

The system supports multiple processing modes:

1. **Direct Interpolation**: For single frame interpolation at a specific time point
2. **Recursive Interpolation**: For generating multiple frames by repeatedly interpolating at midpoints
3. **Patch-based Processing**: For handling high-resolution images by subdividing them into patches

Sources: [eval/interpolator.py:153-209](), [eval/util.py:94-154]()

## Patch-based High-Resolution Processing

For high-resolution images, the system uses a patch-based approach:

```mermaid
graph TD
    A["High-resolution Input Frames"] --> B["image_to_patches()"]
    B --> C["Image Patches"]
    C --> D["Process Each Patch"]
    D --> E["Interpolator.interpolate()"]
    E --> F["Interpolated Patches"]
    F --> G["patches_to_image()"]
    G --> H["Reconstructed High-resolution Output"]
```

This process:
1. Subdivides input images into non-overlapping patches
2. Processes each patch pair independently
3. Reconstructs the final interpolated image from the processed patches

Sources: [eval/interpolator.py:66-126](), [eval/interpolator.py:192-207](), [README.md:27-29]()

## Recursive Interpolation

To generate multiple intermediate frames, the system uses recursive midpoint interpolation:

```mermaid
graph TD
    A["Frame1"] --> B["Midpoint Interpolation (t=0.5)"]
    C["Frame2"] --> B
    B --> D["Middle Frame"]
    
    A --> E["Recursive Call (Frame1, Middle)"]
    D --> E
    
    D --> F["Recursive Call (Middle, Frame2)"]
    C --> F
    
    E --> G["Quarter Frame"]
    F --> H["Three-Quarter Frame"]
```

This recursive approach:
1. First interpolates the frame at the midpoint (t=0.5)
2. Then recursively interpolates between original frames and the midpoint
3. Continues the process to the desired depth

Sources: [eval/util.py:62-93](), [README.md:104-126]()

## System Integration

The following table shows how the core components are integrated with command-line interfaces:

| Interface | Primary Function | Core Components Used |
|-----------|------------------|----------------------|
| `interpolator_test` | Single frame interpolation | Interpolator, direct interpolation |
| `interpolator_cli` | Multiple frame interpolation | Interpolator, recursive interpolation |
| `train` | Model training | Neural network model |
| `eval_cli` | Model evaluation | Interpolator, evaluation metrics |

Sources: [README.md:90-126]()

## Deployment Options

The FILM system can be deployed in various ways:

```mermaid
graph LR
    A["User"] --> B["Command-line Interfaces"]
    B --> C["Python Environment"]
    C --> D["TensorFlow"]
    D --> E["FILM Neural Network"]
    
    F["Docker Container"] --> C
    
    G["Pre-trained Models"] --> E
    
    G --> H["L1 Model"]
    G --> I["Style Model"]
    G --> J["VGG Model"]
```

Deployment options include:
- Direct Python command-line usage
- Docker containerization
- Integration with web services (via Hugging Face Spaces, Replicate)

The system supports multiple pre-trained models optimized for different quality metrics (L1, VGG, Style).

Sources: [README.md:31-58](), [README.md:60-83](), [README.md:15-24]()

This architecture allows the FILM system to provide high-quality frame interpolation capabilities with a flexible interface that supports different usage scenarios, from single frame interpolation to creating slow-motion videos from images.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator.py](eval/interpolator.py)

</details>



This page provides a detailed explanation of the core components that make up the FILM (Frame Interpolation for Large Motion) system. We'll cover the neural network architecture, the interpolation engine, and the supporting utilities that enable high-quality frame interpolation. For information about how data flows through these components, see [Data Flow](#2.2).

## Neural Network Architecture

The FILM system is built around a neural network architecture that can handle large motion between frames without relying on pre-trained optical flow or depth estimation networks.

### FILM Neural Network Structure

```mermaid
graph TD
    subgraph "FILM Neural Network Architecture"
        Input["Input"] --> FE["Multi-scale Feature Extractor"]
        FE --> FM["Feature Maps"]
        FM --> FS["Frame Synthesis Network"]
        FS --> Output["Interpolated Frame"]
        
        subgraph "Inputs"
            x0["Frame 1 (x0)"]:::input --> Input
            x1["Frame 2 (x1)"]:::input --> Input
            t["Timestamp (t)"]:::input --> Input
        end
        
        subgraph "Feature Extractor Details"
            FE --> S1["Scale 1 Features"]
            FE --> S2["Scale 2 Features"]
            FE --> S3["Scale 3 Features"]
            SW["Shared Convolution Weights"] --> S1
            SW --> S2
            SW --> S3
        end
    end
    
    classDef input fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:5-5]()

The core neural network consists of:

1. **Multi-scale Feature Extractor**: Processes input frames at multiple scales to extract relevant features. A key innovation is that the same convolution weights are shared across different scales, making the model more efficient.

2. **Frame Synthesis Network**: Uses the extracted features to generate the interpolated frame at the requested time step between the input frames.

3. **Inputs**: The network takes two frames (x0, x1) and a timestamp parameter (t) that indicates where in the time interval [0,1] between the frames the interpolated frame should be positioned.

## Interpolation Engine

The interpolation engine is implemented through the `Interpolator` class, which provides a convenient interface to the neural network model for frame interpolation.

### Interpolator Class Structure

```mermaid
classDiagram
    class Interpolator {
        -_model: TF SavedModel
        -_align: int
        -_block_shape: List[int]
        +__init__(model_path, align, block_shape)
        +interpolate(x0, x1, dt) np.ndarray
        +__call__(x0, x1, dt) np.ndarray
    }
    
    class Helper_Functions {
        <<function>>
        _pad_to_align(x, align)
        image_to_patches(image, block_shape)
        patches_to_image(patches, block_shape)
    }
    
    Interpolator ..> Helper_Functions: uses
```

Sources: [eval/interpolator.py:129-209]()

The `Interpolator` class is the primary interface for frame interpolation:

1. **Initialization** [eval/interpolator.py:135-151](): Loads a TensorFlow SavedModel from the specified path and configures optional parameters:
   - `align`: If specified, ensures input dimensions are divisible by this value
   - `block_shape`: If specified, divides high-resolution images into patches

2. **Core Interpolation Method** [eval/interpolator.py:152-176](): The `interpolate()` method takes two image batches and a timestamp array and produces interpolated frames.

3. **High-resolution Support** [eval/interpolator.py:178-209](): The `__call__()` method adds support for high-resolution images by dividing them into patches, processing each patch independently, and then reassembling the results.

## Image Processing Utilities

Several utility functions support the interpolation process, particularly for handling different image resolutions and formats.

### Image Processing Pipeline

```mermaid
flowchart TD
    Input["Input Frames (x0, x1)"] --> Padding["_pad_to_align()"]
    Padding --> HighRes{"High Resolution?"}
    HighRes -->|"Yes (block_shape specified)"| Split["image_to_patches()"]
    Split --> Process["Process Each Patch"]
    Process --> Stitch["patches_to_image()"]
    Stitch --> Output["Output Frame"]
    HighRes -->|"No"| Direct["Direct Model Inference"]
    Direct --> Output
```

Sources: [eval/interpolator.py:30-126](), [eval/interpolator.py:178-209]()

The image processing utilities include:

1. **Padding Alignment** [eval/interpolator.py:30-63](): The `_pad_to_align()` function ensures that image dimensions are divisible by a specified value, which can be important for certain neural network operations.

2. **Patch-based Processing** [eval/interpolator.py:66-126]():
   - `image_to_patches()`: Divides an image into non-overlapping patches
   - `patches_to_image()`: Reconstructs an image from its patches

   These functions enable processing high-resolution images that would otherwise be too large for GPU memory by dividing them into manageable chunks.

## Model Implementation Details

The FILM model provides three pre-trained variants with different loss functions:

| Model | Loss Function | Characteristics |
|-------|---------------|-----------------|
| L1    | L1 Loss       | Basic pixel-wise loss |
| VGG   | VGG Loss      | Perceptual loss using VGG features |
| Style | Style Loss    | Perceptual and style-based loss |

Sources: [README.md:76-83]()

These models are implemented as TensorFlow SavedModels and can be loaded by the `Interpolator` class.

### Model Input/Output Interface

```mermaid
graph LR
    subgraph "Model Interface"
        Inputs --> Model["FILM Model"]
        Model --> Outputs
        
        subgraph "Inputs"
            x0["x0: First frame batch"]
            x1["x1: Second frame batch"]
            t["time: Timestamp (0-1)"]
        end
        
        subgraph "Outputs"
            img["image: Interpolated frame"]
        end
    end
```

Sources: [eval/interpolator.py:170-172]()

The model takes a dictionary of inputs with keys `'x0'`, `'x1'`, and `'time'`, and returns a dictionary containing the interpolated `'image'`.

## High-Resolution Processing Algorithm

For high-resolution images, the system uses a specialized algorithm that breaks the problem into manageable pieces:

```mermaid
flowchart TB
    Start["High-res Input Frames"] --> Split["Divide into Patches"]
    Split --> Loop["For each patch pair"]
    Loop --> Interp["Interpolate Patch"]
    Interp --> Check{"All Patches\nProcessed?"}
    Check -->|"No"| Loop
    Check -->|"Yes"| Combine["Combine Patches"]
    Combine --> End["Final Interpolated Frame"]
```

Sources: [eval/interpolator.py:192-206]()

The high-resolution processing algorithm:

1. Divides input frames into a grid of non-overlapping patches
2. Processes each patch pair independently using the interpolation model
3. Reassembles the interpolated patches to form the final output frame

This approach allows the system to handle images of arbitrary size, limited only by CPU memory (not GPU memory).

## Frame Interpolation Chain

When processing multiple frames, the system can recursively apply the interpolation process to generate intermediate frames:

```mermaid
graph TD
    F0["Frame 0"] --> I1["Interpolate t=0.5"]
    F1["Frame 1"] --> I1
    I1 --> F05["Frame 0.5"]
    
    F0 --> I2["Interpolate t=0.25"]
    F05 --> I2
    I2 --> F025["Frame 0.25"]
    
    F05 --> I3["Interpolate t=0.75"]
    F1 --> I3
    I3 --> F075["Frame 0.75"]
```

Sources: [README.md:120-126]()

The recursive interpolation process can be applied multiple times to generate any number of intermediate frames, with the total number of frames after `n` iterations being `(2^n+1)*(num_input_frames-1)`.

This approach allows the system to generate smooth slow-motion videos from a sparse set of input frames.

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator_cli.py](eval/interpolator_cli.py)
- [eval/util.py](eval/util.py)

</details>



This document explains how data flows through the FILM frame interpolation system, from input frames to the final interpolated output. It focuses on the paths that data takes during the frame interpolation process, including how frames are loaded, processed by the neural network, and output.

For information about the core components of the system architecture, see [Core Components](#2.1).

## Overall Data Flow

The FILM system processes data in a pipeline that starts with input frames and produces interpolated frames or videos. The following diagram shows the high-level data flow:

```mermaid
flowchart TD
    A["Input Frames"]
    B["Frame Reading"]
    C["FILM Interpolator"]
    D["Interpolated Frames"]
    E["Video Generation"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Input Processing"
        A
        B
    end
    
    subgraph "Core Processing"
        C
    end
    
    subgraph "Output Processing"
        D
        E
    end
```

Sources: [README.md:86-127](), [eval/interpolator_cli.py:15-63]()

## Input Data Flow

### Frame Loading

Input frames are loaded from disk and converted to a standardized format for processing:

```mermaid
flowchart LR
    A["Input Image Files"] --> B["read_image()"]
    B --> C["TF IO read_file"]
    C --> D["TF decode_image"]
    D --> E["Convert to float32"]
    E --> F["Normalize to [0,1]"]
    F --> G["Frame as NumPy Array"]
    
    style G stroke-width:2px
```

Sources: [eval/util.py:29-41]()

When loading frames, the system:
1. Reads the image file using TensorFlow IO
2. Decodes the image into a 3-channel RGB format
3. Converts the data to float32 type
4. Normalizes pixel values to the range [0,1]

This standardized representation is used throughout the processing pipeline to ensure consistent handling of image data.

## Core Processing Pipeline

### Frame Interpolation Process

The core of the system is the frame interpolation process, which generates intermediate frames between input frames:

```mermaid
flowchart TD
    A["Input Frame Pair"] --> B["Interpolator"]
    B --> C["Single Frame Mode"]
    B --> D["Recursive Interpolation Mode"]
    
    C --> E["Direct Interpolation at t=0.5"]
    
    D --> F["_recursive_generator()"]
    F --> G["Split Frame Pair"]
    G --> H["Generate Midpoint Frame"]
    H --> I["Recursively Process Left Half"]
    H --> J["Recursively Process Right Half"]
    
    E --> K["Output Frame"]
    I --> K
    J --> K
    
    subgraph "TensorFlow Model"
        L["FILM Neural Network"]
    end
    
    B -.-> L
    L -.-> B
```

Sources: [eval/interpolator_cli.py:152-177](), [eval/util.py:62-92]()

The frame interpolation process can operate in two modes:
1. **Single Frame Mode**: Directly generates a frame at time t=0.5 (midpoint)
2. **Recursive Interpolation Mode**: Recursively splits the timeline, generating intermediate frames at each split

### Recursive Interpolation Algorithm

For generating multiple frames between two input frames, the system uses a recursive interpolation approach:

```mermaid
flowchart TD
    A["interpolate_recursively_from_files()"] --> B["Load Frame 1"]
    A --> C["Load Frame 2"]
    B --> D["_recursive_generator()"]
    C --> D
    D --> E["Generate Midpoint Frame"]
    E --> F["Recursively Process Left Half"]
    E --> G["Recursively Process Right Half"]
    F --> H["Yield Frames in Order"]
    G --> H
    
    subgraph "Recursive Process"
        D
        E
        F
        G
    end
```

Sources: [eval/util.py:94-123](), [eval/util.py:62-92]()

The recursive interpolation works as follows:
1. For each consecutive pair of input frames:
   - Generate a frame at the midpoint (t=0.5)
   - Recursively apply the same process to the left half (original first frame and midpoint)
   - Recursively apply the same process to the right half (midpoint and original second frame)
2. Continue this process for the specified number of recursions (`times_to_interpolate`)

For `n` input frames and `r` times to interpolate, this produces `(n-1)*(2^r-1)+n` total frames, including the original frames.

## Output Data Flow

### Frame Output

Interpolated frames are saved to disk and optionally assembled into a video:

```mermaid
flowchart LR
    A["Interpolated Frames"] --> B["write_image()"]
    B --> C["Convert to uint8 range"]
    C --> D["Clip values to [0,255]"]
    D --> E["Round to nearest integer"]
    E --> F["Convert to uint8 type"]
    F --> G["Encode as PNG/JPEG"]
    G --> H["Write to disk"]
    
    A --> I["Optional Video Generation"]
    I --> J["mediapy.write_video()"]
    J --> K["Output MP4 file"]
```

Sources: [eval/util.py:44-60](), [eval/interpolator_cli.py:127-149](), [eval/interpolator_cli.py:176-177]()

The output process:
1. Converts normalized float32 images back to uint8 format
2. Writes individual frames as PNG images
3. Optionally generates a video at the specified frame rate

## High-resolution Image Processing

For high-resolution images, the system can use a patch-based approach to reduce memory requirements:

```mermaid
flowchart TD
    A["High-res Input Frames"] --> B["Split into Patches"]
    B --> C["Process Patches Individually"]
    C --> D["Interpolate Each Patch"]
    D --> E["Reconstruct Full Frame"]
    E --> F["High-res Output Frame"]
    
    subgraph "Block Configuration"
        G["block_height Parameter"]
        H["block_width Parameter"]
    end
    
    G --> B
    H --> B
```

Sources: [README.md:27-29](), [eval/interpolator_cli.py:107-116]()

The block-based processing works by:
1. Dividing input frames into a grid of patches (`block_height` × `block_width`)
2. Processing each patch independently
3. Reassembling the patches to form the complete output frame

This approach enables the system to handle images that would otherwise exceed GPU memory limitations.

## End-to-end Data Flow Example

Here's a complete example of how data flows through the system when using the `interpolator_cli.py` script:

```mermaid
flowchart TD
    A["Input Directories"] --> B["Process Each Directory"]
    B --> C["Load Input Frames"]
    C --> D["Interpolate Recursively"]
    D --> E["Write Output Frames"]
    E --> F["Generate Video (Optional)"]
    
    subgraph "Interpolation Process"
        G["Interpolator Setup"]
        H["Recursive Midpoint Generation"]
        I["Process Frame Pairs"]
    end
    
    D --> G
    G --> H
    H --> I
    
    subgraph "Input Format"
        J["PNG/JPEG Images"]
        K["Natural Sort Order"]
    end
    
    subgraph "Output Format"
        L["PNG Frames in 'interpolated_frames/' Directory"]
        M["MP4 Video as 'interpolated.mp4'"]
    end
    
    J --> C
    K --> C
    E --> L
    F --> M
```

Sources: [eval/interpolator_cli.py:152-177](), [eval/interpolator_cli.py:180-187]()

## Practical Data Flow Considerations

| Stage | Input | Output | Notes |
|-------|-------|--------|-------|
| Frame Loading | PNG/JPEG files | Float32 arrays in [0,1] range | Handles various image formats |
| Model Inference | Frame pairs (normalized) | Interpolated frame | Core neural network processing |
| Recursive Interpolation | Two frames | 2^r-1 intermediate frames | r = times_to_interpolate |
| High-res Processing | Large images | Patch-by-patch results | Controlled by block_height/width |
| Frame Output | Float32 arrays | PNG images | Denormalizes from [0,1] to [0,255] |
| Video Generation | Sequence of frames | MP4 video | Uses FFmpeg through mediapy |

Sources: [eval/util.py:29-41](), [eval/util.py:44-60](), [eval/util.py:94-123]()

## Integration with Command-line Interfaces

The data flow integrates with the command-line interfaces through these primary paths:

```mermaid
flowchart LR
    A["Command-line Arguments"] --> B["Input Pattern"]
    A --> C["Model Path"]
    A --> D["Times to Interpolate"]
    A --> E["Block Configuration"]
    
    B --> F["Directory Discovery"]
    F --> G["Frame Discovery"]
    
    C --> H["Interpolator Setup"]
    G --> I["Recursive Interpolation"]
    D --> I
    H --> I
    E --> H
    
    I --> J["Frame Output"]
    A --> K["Video Generation Flag"]
    K --> L["Optional MP4 Creation"]
    
    J --> M["interpolated_frames/"]
    L --> N["interpolated.mp4"]
```

Sources: [eval/interpolator_cli.py:85-121](), [eval/interpolator_cli.py:152-177](), [eval/interpolator_cli.py:180-187]()

The command-line interface controls the data flow through several key parameters:
- `--pattern`: Determines input directories to process
- `--model_path`: Specifies the FILM model to use
- `--times_to_interpolate`: Controls recursion depth and output frame count
- `--block_height` and `--block_width`: Control patch-based processing
- `--output_video`: Enables video generation

These parameters directly influence how data flows through the system, from input selection to processing configuration and output generation.

---

# Page: Command-line Interfaces

# Command-line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [eval/interpolator_cli.py](eval/interpolator_cli.py)
- [eval/interpolator_test.py](eval/interpolator_test.py)
- [predict.py](predict.py)

</details>



This document provides a comprehensive guide to the command-line interfaces available in the FILM (Frame Interpolation for Large Motion) system. These interfaces allow users to perform frame interpolation tasks through simple command-line calls. For information about the core interpolation engine implementation, see [Interpolation Engine](#4).

## Overview of CLI Tools

The FILM system provides several command-line interfaces for different interpolation tasks:

```mermaid
flowchart TB
    subgraph "Command-line Interfaces"
        A["eval.interpolator_test"] --> |"Single frame\ninterpolation"| D["Single output frame"]
        B["eval.interpolator_cli"] --> |"Multiple frame\ninterpolation"| E["Multiple output frames"]
        B --> |"Optional"| F["Output video"]
        C["predict.py (Cog)"] --> |"Web interface"| D
        C --> |"Web interface"| F
    end
    
    subgraph "Core Components"
        G["Interpolator Class"]
    end
    
    A --> G
    B --> G
    C --> G
```

Sources: [eval/interpolator_test.py:15-25](), [eval/interpolator_cli.py:15-57](), [predict.py:14-44]()

## Key Command-line Tools

The FILM system offers three primary interfaces for frame interpolation:

| Interface | Purpose | Primary Use Case |
|-----------|---------|------------------|
| `eval.interpolator_test` | Single frame interpolation | Generating one intermediate frame between two input frames |
| `eval.interpolator_cli` | Multiple frame interpolation | Processing multiple directories with frame pairs to generate sequences |
| `predict.py` (Cog interface) | Web-based interpolation | Online demos and web service deployment |

Sources: [eval/interpolator_test.py](), [eval/interpolator_cli.py](), [predict.py]()

## Single Frame Interpolation

The `eval.interpolator_test` script provides a simple interface for interpolating a single frame between two input images.

### Usage

```
python3 -m eval.interpolator_test \
  --frame1 <filepath of the first frame> \
  --frame2 <filepath of the second frame> \
  --model_path <filepath of the TF2 saved model> \
  [--output_frame <output filepath>] \
  [--align <alignment value>] \
  [--block_height <number of patches in height>] \
  [--block_width <number of patches in width>]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--frame1` | First input frame filepath | Required |
| `--frame2` | Second input frame filepath | Required |
| `--model_path` | Path to the TensorFlow saved model | Required |
| `--output_frame` | Output filepath for interpolated frame | `<directory of frame1>/output_frame.png` |
| `--align` | Padding to make input size divisible by this value | 64 |
| `--block_height` | Number of patches along height | 1 |
| `--block_width` | Number of patches along width | 1 |

### Process Flow

```mermaid
sequenceDiagram
    participant "User" as U
    participant "interpolator_test.py" as IT
    participant "Interpolator Class" as IC
    participant "TensorFlow Model" as TF
    participant "Filesystem" as FS
    
    U->>IT: "Run with frame1, frame2, model_path"
    IT->>IC: "Create interpolator instance"
    IC->>TF: "Load model from model_path"
    IT->>FS: "Read frame1"
    IT->>FS: "Read frame2"
    IT->>IC: "Call interpolate(frame1, frame2, t=0.5)"
    IC->>TF: "Forward pass through model"
    TF-->>IC: "Return interpolated frame"
    IC-->>IT: "Return interpolated frame"
    IT->>FS: "Write output_frame.png"
    IT-->>U: "Interpolation complete"
```

Sources: [eval/interpolator_test.py:73-99]()

## Multiple Frame Interpolation

The `eval.interpolator_cli` script provides an interface for batch processing of multiple directories containing frame pairs, with the ability to generate many intermediate frames and optionally create videos.

### Usage

```
python3 -m eval.interpolator_cli \
  --pattern "<root directory of eval>/*" \
  --model_path <filepath of the TF2 saved model> \
  [--times_to_interpolate <number of recursive interpolations>] \
  [--fps <frames per second for output video>] \
  [--align <alignment value>] \
  [--block_height <number of patches in height>] \
  [--block_width <number of patches in width>] \
  [--output_video]
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--pattern` | Glob pattern to locate directories with input frames | Required |
| `--model_path` | Path to the TensorFlow saved model | Required |
| `--times_to_interpolate` | Number of times to run recursive interpolation | 5 |
| `--fps` | Frames per second for output video | 30 |
| `--align` | Padding to make input size divisible by this value | 64 |
| `--block_height` | Number of patches along height | 1 |
| `--block_width` | Number of patches along width | 1 |
| `--output_video` | Whether to create a video from interpolated frames | False |

### Directory Structure

The CLI tool expects a specific directory structure and will produce output in a defined format:

**Input structure:**
```
<root directory>/01/frame1.png
                   frame2.png
<root directory>/02/frame1.png
                   frame2.png
...
```

**Output structure:**
```
<root directory>/01/interpolated_frames/frame_000.png
                                       frame_001.png
                                       ...
                   interpolated.mp4 (if --output_video is set)
<root directory>/02/interpolated_frames/frame_000.png
                                       frame_001.png
                                       ...
                   interpolated.mp4 (if --output_video is set)
...
```

### Process Flow

```mermaid
flowchart TD
    A["User Input\n--pattern, --model_path, etc."] --> B["interpolator_cli.py"]
    B --> C["Find directories matching pattern"]
    C --> D["Apache Beam Pipeline"]
    
    D --> |"For each directory"| E["ProcessDirectory"]
    
    subgraph "ProcessDirectory DoFn"
        E --> F["Create Interpolator instance"]
        F --> G["Find input frames"]
        G --> H["interpolate_recursively_from_files"]
        H --> I["Write output frames"]
        I --> J["Create video (optional)"]
    end
    
    H --> |"Uses"| K["Interpolator.interpolate"]
    
    K --> |"For each frame pair"| L["Generate intermediate frames"]
    
    J --> M["Output: interpolated.mp4"]
    I --> N["Output: frame_*.png files"]
```

Sources: [eval/interpolator_cli.py:152-178](), [eval/interpolator_cli.py:180-193]()

## Recursive Interpolation

Both command-line tools use recursive interpolation to generate multiple intermediate frames between two input frames. This is controlled by the `--times_to_interpolate` parameter.

```mermaid
flowchart TB
    A["Two input frames"] --> B["First interpolation: 1 new frame"]
    B --> C["Total: 3 frames"]
    C --> D["Second interpolation: 2 new frames"]
    D --> E["Total: 5 frames"]
    E --> F["Third interpolation: 4 new frames"]
    F --> G["Total: 9 frames"]
    
    subgraph "Explanation"
        H["For times_to_interpolate = N,\nfinal frame count = 2^N + 1"]
    end
```

The number of output frames is calculated as `2^times_to_interpolate + 1`. For example:
- `times_to_interpolate=1`: 3 frames (original 2 + 1 new)
- `times_to_interpolate=2`: 5 frames (original 2 + 3 new)
- `times_to_interpolate=5`: 33 frames (original 2 + 31 new)

Sources: [eval/interpolator_cli.py:94-98](), [README.md:123-125]()

## High-Resolution Processing

Both command-line interfaces support processing high-resolution images using a patch-based approach. This is controlled by the `--block_height` and `--block_width` parameters.

```mermaid
flowchart LR
    A["High-resolution Input Image"] --> B["Split into Patches"]
    B --> C["Process Each Patch"]
    C --> D["Merge Patches"]
    D --> E["Output High-resolution Image"]
    
    subgraph "Patch Configuration"
        F["block_height=2, block_width=2\nDivides image into 4 patches"]
        G["block_height=3, block_width=2\nDivides image into 6 patches"]
    end
```

When these parameters are set to values greater than 1, the input images are divided into smaller patches:
- Number of patches = `block_height` × `block_width`
- Patch height = Image height ÷ `block_height`
- Patch width = Image width ÷ `block_width`

Each patch is processed separately and then reassembled into the final output image. This allows processing images that would otherwise be too large for GPU memory.

Sources: [eval/interpolator_test.py:61-70](), [eval/interpolator_cli.py:107-116](), [README.md:27-28]()

## Web Interface with Cog

The FILM system includes a [Cog](https://github.com/replicate/cog) interface for web-based deployment in `predict.py`.

```mermaid
flowchart TD
    A["User"] --> |"Upload images\nand parameters"| B["Web Interface"]
    B --> |"API call"| C["predict.py Cog Predictor"]
    
    subgraph "Predictor Class"
        C --> D["Load model in setup()"]
        D --> E["predict() function"]
        E --> |"Single frame mode"| F["interpolate()"]
        E --> |"Multiple frame mode"| G["interpolate_recursively_from_files()"]
        F --> H["Return single PNG"]
        G --> I["Create video with mediapy"]
        I --> J["Return MP4 video"]
    end
    
    H --> K["Web display: Image"]
    J --> L["Web display: Video"]
```

The Cog interface provides the same functionality as the command-line tools but in a web-accessible format. It accepts:

- Two input frames (`frame1` and `frame2`)
- Number of times to interpolate (1-8)

And produces either:
- A single interpolated frame (when `times_to_interpolate=1`)
- A video of interpolated frames (when `times_to_interpolate>1`)

Sources: [predict.py:15-88](), [cog.yaml:1-23]()

## CLI Arguments Reference

Below is a comprehensive table of all command-line arguments available across the different interfaces:

| Argument | Tool | Description | Default |
|----------|------|-------------|---------|
| `--frame1` | interpolator_test | First input frame filepath | Required |
| `--frame2` | interpolator_test | Second input frame filepath | Required |
| `--output_frame` | interpolator_test | Output filepath for interpolated frame | Generated |
| `--pattern` | interpolator_cli | Glob pattern for directories with input frames | Required |
| `--model_path` | Both | Path to the TensorFlow saved model | Required |
| `--times_to_interpolate` | interpolator_cli | Number of recursive interpolations | 5 |
| `--fps` | interpolator_cli | Frames per second for output video | 30 |
| `--align` | Both | Padding alignment factor | 64 |
| `--block_height` | Both | Number of patches along height | 1 |
| `--block_width` | Both | Number of patches along width | 1 |
| `--output_video` | interpolator_cli | Whether to generate a video | False |

Sources: [eval/interpolator_test.py:39-70](), [eval/interpolator_cli.py:85-121]()

## Example Usage

### Single Frame Interpolation

```bash
python3 -m eval.interpolator_test \
  --frame1 photos/one.png \
  --frame2 photos/two.png \
  --model_path pretrained_models/film_net/Style/saved_model \
  --output_frame photos/output_middle.png
```

### Multiple Frame Interpolation with Video

```bash
python3 -m eval.interpolator_cli \
  --pattern "photos" \
  --model_path pretrained_models/film_net/Style/saved_model \
  --times_to_interpolate 6 \
  --output_video
```

### High-Resolution Image Processing

```bash
python3 -m eval.interpolator_test \
  --frame1 photos/highres_one.png \
  --frame2 photos/highres_two.png \
  --model_path pretrained_models/film_net/Style/saved_model \
  --block_height 2 \
  --block_width 2
```

Sources: [README.md:90-125]()

---

# Page: Single Frame Interpolation

# Single Frame Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator_test.py](eval/interpolator_test.py)

</details>



## Purpose

This document explains how to use the FILM system to interpolate a single frame between two input frames. Single frame interpolation generates one intermediate frame at time `t=0.5` (halfway) between two provided source frames. For generating multiple intermediate frames at various timestamps, see [Multiple Frame Interpolation](#3.2). For specialized handling of high-resolution images, see [High-resolution Processing](#3.3).

## Overview

Single frame interpolation is one of the core functionalities of the FILM system. It uses the neural network model to generate an intermediate frame that smoothly transitions between two input frames without requiring explicit optical flow calculation.

```mermaid
flowchart TD
    subgraph "Single Frame Interpolation System"
        A["Input Frame 1"] --> C["Interpolator Class"]
        B["Input Frame 2"] --> C
        C --> D["Inference Engine"]
        F["Time Value (t=0.5)"] --> C
        D --> E["Output Intermediate Frame"]
        
        subgraph "Model Components"
            D --> G["Feature Extraction"]
            G --> H["Frame Synthesis"]
        end
    end
```

Sources: [README.md:90-102](), [eval/interpolator_test.py:72-99]()

## Command-line Interface

The primary entry point for single frame interpolation is the `eval.interpolator_test` script, which enables users to generate an intermediate frame between two input frames.

### Basic Usage

```
python3 -m eval.interpolator_test \
   --frame1 <filepath of the first frame> \
   --frame2 <filepath of the second frame> \
   --model_path <pretrained_models>/film_net/Style/saved_model \
   --output_frame <output filepath for the interpolated frame>
```

If `--output_frame` is not provided, the result will be saved as `output_frame.png` in the same directory as the first input frame.

Sources: [README.md:90-102](), [eval/interpolator_test.py:14-25]()

## Process Flow

The following diagram illustrates the technical process flow of the single frame interpolation:

```mermaid
sequenceDiagram
    participant User
    participant Script as "interpolator_test.py"
    participant Interpolator as "Interpolator Class"
    participant Model as "FILM Neural Network"
    
    User->>Script: Run with frame1, frame2, model_path
    Script->>Interpolator: Create with model_path, align, block_shape
    Script->>Script: Read image1, image2
    Script->>Script: Create batch with images
    Script->>Script: Set time value (t=0.5)
    Script->>Interpolator: Call with image_batch_1, image_batch_2, batch_dt
    Interpolator->>Model: Forward pass
    Model-->>Interpolator: Return interpolated frame
    Interpolator-->>Script: Return result[0]
    Script->>User: Write output image
```

Sources: [eval/interpolator_test.py:72-99]()

## Parameters

The `interpolator_test.py` script accepts the following parameters:

| Parameter | Required | Default | Description |
|-----------|----------|---------|-------------|
| `--frame1` | Yes | None | The filepath of the first input frame |
| `--frame2` | Yes | None | The filepath of the second input frame |
| `--model_path` | Yes | None | The path to the TF2 saved model to use |
| `--output_frame` | No | None | Custom output filepath for the interpolated frame |
| `--align` | No | 64 | Padding value to ensure input size is divisible by this value |
| `--block_height` | No | 1 | Number of patches along height for high-resolution processing |
| `--block_width` | No | 1 | Number of patches along width for high-resolution processing |

Sources: [eval/interpolator_test.py:39-70]()

## Implementation Details

The core implementation of single frame interpolation follows these steps:

1. Create an `Interpolator` instance with the specified model path and parameters
2. Read the input frames and convert them to batched numpy arrays
3. Create a time value tensor set to 0.5 (mid-point)
4. Call the interpolator with the batched images and time value
5. Extract and save the resulting interpolated frame

```mermaid
flowchart LR
    A["read_image()"] --> B["expand_dims()"]
    C["read_image()"] --> D["expand_dims()"]
    B["image_batch_1"] --> E["interpolator()"]
    D["image_batch_2"] --> E
    F["batch_dt (t=0.5)"] --> E
    E --> G["mid_frame"]
    G --> H["write_image()"]
```

Sources: [eval/interpolator_test.py:72-99]()

## High-Resolution Images

For high-resolution images, the system supports patch-based processing by setting the `--block_height` and `--block_width` parameters to values greater than 1. This divides the input images into patches, processes each patch separately, and then reconstructs the final interpolated frame.

As noted in the change log from March 9, 2022, this functionality allows for handling images that would otherwise exceed memory constraints when processed as a whole.

For more details on high-resolution processing, see [High-resolution Processing](#3.3).

Sources: [README.md:26-29]()

## Example

To generate an intermediate photo from two input frames:

```bash
python3 -m eval.interpolator_test \
   --frame1 photos/one.png \
   --frame2 photos/two.png \
   --model_path <pretrained_models>/film_net/Style/saved_model \
   --output_frame photos/output_middle.png
```

This will produce the sub-frame at `t=0.5` and save it as 'photos/output_middle.png'.

Sources: [README.md:90-102]()

## Related Components

- For generating multiple intermediate frames with various time steps between the input frames, see [Multiple Frame Interpolation](#3.2)
- For handling high-resolution images through patch-based processing, see [High-resolution Processing](#3.3)
- For generating videos from interpolated frames, see [Video Generation](#3.4)
- For details on the core interpolation engine, see [Interpolator Class](#4.1)

---

# Page: Multiple Frame Interpolation

# Multiple Frame Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator_cli.py](eval/interpolator_cli.py)

</details>



## Purpose and Scope

This document describes how to use the FILM system to generate multiple interpolated frames between input image pairs. Unlike [Single Frame Interpolation](#3.1), which creates just one intermediate frame, multiple frame interpolation allows you to create arbitrary numbers of evenly spaced frames between input images, creating smooth slow-motion effects.

The multiple frame interpolation feature uses recursive midpoint interpolation to generate a sequence of intermediate frames. This document explains how to use this feature via command-line tools, configure its parameters, and understand the expected inputs and outputs.

Sources: [README.md:105-126]()

## How Multiple Frame Interpolation Works

Multiple frame interpolation in FILM uses a recursive approach to generate frames between input images. Instead of directly predicting multiple frames in one operation, the system recursively applies single-frame interpolation to create evenly spaced frames.

```mermaid
flowchart TD
    subgraph "Recursive Midpoint Interpolation"
        A["Input Frame 1"] --> C["Midpoint Frame\n(t=0.5)"]
        B["Input Frame 2"] --> C
        A --> D["Quarter Frame\n(t=0.25)"]
        C --> D
        C --> E["Three-Quarter Frame\n(t=0.75)"]
        B --> E
        
        A --> F["Eighth Frame\n(t=0.125)"]
        D --> F
        D --> G["Three-Eighth Frame\n(t=0.375)"]
        C --> G
        C --> H["Five-Eighth Frame\n(t=0.625)"]
        E --> H
        E --> I["Seven-Eighth Frame\n(t=0.875)"]
        B --> I
    end
```

The process works as follows:

1. First, the system generates a midpoint frame (t=0.5) between the input frames
2. Then it generates quarter frames (t=0.25 and t=0.75) between the inputs and the midpoint
3. This process continues recursively until the desired number of frames is reached
4. The number of output frames follows the formula: 2^(times_to_interpolate) + 1

For example, with `times_to_interpolate=3`, you get 2^3+1 = 9 total frames (including the 2 input frames).

Sources: [README.md:115-125](), [eval/interpolator_cli.py:173-174]()

## Input/Output Structure

The multiple frame interpolation tool processes directories of images according to a specific structure:

```mermaid
flowchart LR
    subgraph "Input Directory Structure"
        A["pattern/*.{png,jpg,jpeg}"] --> B["Directory 1"]
        A --> C["Directory 2"]
        A --> D["Directory N"]
        
        B --> B1["frame1.png"]
        B --> B2["frame2.png"]
        B --> B3["..."]
        
        C --> C1["frame1.png"]
        C --> C2["frame2.png"]
        C --> C3["..."]
    end
    
    subgraph "Output Directory Structure"
        B --> E["interpolated_frames/"]
        E --> E1["frame_000.png"]
        E --> E2["frame_001.png"]
        E --> E3["frame_002.png"]
        E --> E4["..."]
        
        B --> F["interpolated.mp4\n(optional)"]
    end
```

Important notes about the directory structure:
- Each input directory should contain at least two input frames
- If a directory contains more than two frames, each contiguous pair is processed
- Input frames must be named so they sort correctly with natural sorting (`natsort`)
- Outputs are stored in an `interpolated_frames` subdirectory
- Optional video output is stored as `interpolated.mp4` in each input directory

Sources: [eval/interpolator_cli.py:31-56](), [eval/interpolator_cli.py:165-177]()

## Using the Command-Line Interface

The multiple frame interpolation feature is implemented in the `interpolator_cli.py` script, which uses Apache Beam to process directories in parallel.

### Basic Usage

```
python3 -m eval.interpolator_cli \
  --pattern "photos" \
  --model_path <path_to_saved_model> \
  --times_to_interpolate 6 \
  --output_video
```

### Command-Line Arguments

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--pattern` | string | *required* | The glob pattern to identify directories with input frames |
| `--model_path` | string | *required* | Path to the TF2 saved model |
| `--times_to_interpolate` | integer | 5 | Number of times to run recursive interpolation |
| `--fps` | integer | 30 | Frames per second for output video |
| `--align` | integer | 64 | Padding to ensure input size is divisible by this value |
| `--block_height` | integer | 1 | Number of patches along height for high-resolution processing |
| `--block_width` | integer | 1 | Number of patches along width for high-resolution processing |
| `--output_video` | boolean | False | Whether to create a video from interpolated frames |

Sources: [eval/interpolator_cli.py:85-121](), [README.md:110-116]()

## Processing Pipeline

The multiple frame interpolation system uses Apache Beam to create a processing pipeline that handles each directory independently:

```mermaid
flowchart TD
    A["Create directory list\nfrom pattern glob"] --> B["ProcessDirectory DoFn"]
    
    subgraph "ProcessDirectory"
        C["Setup interpolator"] --> D["Load input frames"]
        D --> E["Sort frames with natsort"]
        E --> F["interpolate_recursively_from_files\n(Recursive interpolation)"]
        F --> G["Output frames to\ninterpolated_frames/"]
        G --> H["Generate video\n(if output_video=True)"]
    end
    
    B --> C
```

The `ProcessDirectory` DoFn in the Beam pipeline:
1. Sets up the interpolator with the specified model and parameters
2. Processes each directory by loading and sorting input frames
3. Applies recursive interpolation to generate in-between frames
4. Outputs the frames to the interpolated_frames subdirectory
5. Optionally generates a video file from the frames

Sources: [eval/interpolator_cli.py:152-177](), [eval/interpolator_cli.py:180-187]()

## High-Resolution Processing

For high-resolution images, FILM supports patch-based processing by dividing input images into blocks and processing each block separately. This feature was added in November 2022.

### How Block-Based Processing Works

```mermaid
flowchart LR
    subgraph "High-Resolution Processing"
        A["Input High-Res Image"] --> B["Divide into Patches\n(block_height × block_width)"]
        B --> C["Process Each Patch"]
        C --> D["Reconstruct Output Image"]
    end
```

To use the high-resolution processing feature:

```
python3 -m eval.interpolator_cli \
  --pattern "high_res_photos" \
  --model_path <path_to_saved_model> \
  --times_to_interpolate 4 \
  --block_height 4 \
  --block_width 4 \
  --output_video
```

In this example, each input image is divided into 16 patches (4×4) for processing. This allows the system to handle images that would otherwise be too large for GPU memory.

**Note**: For more details on high-resolution processing, see the [High-resolution Processing](#3.3) page.

Sources: [README.md:27-29](), [eval/interpolator_cli.py:107-116]()

## Video Generation

When the `--output_video` flag is set to `True`, the system will generate an MP4 video file from the interpolated frames:

```
python3 -m eval.interpolator_cli \
  --pattern "photos" \
  --model_path <path_to_saved_model> \
  --times_to_interpolate 6 \
  --fps 30 \
  --output_video
```

The video will be created using the `mediapy` library and saved as `interpolated.mp4` in each processed directory. The `--fps` parameter controls the playback speed of the output video.

**Note**: For more advanced video generation options, see the [Video Generation](#3.4) page.

Sources: [eval/interpolator_cli.py:117-121](), [eval/interpolator_cli.py:175-177]()

## Example Use Cases

1. **Creating Slow-Motion Videos**: Generate smooth slow-motion clips from limited input frames
2. **Time-lapse Smoothing**: Add intermediate frames to make time-lapse sequences appear smoother
3. **Animation In-betweening**: Create smooth transitions between key animation frames
4. **Video Frame Rate Conversion**: Convert low frame-rate videos to higher frame rates

Each of these use cases can benefit from different settings of the `--times_to_interpolate` parameter to achieve the desired level of slowdown or smoothness.

Sources: [README.md:12-13]()

---

# Page: High-resolution Processing

# High-resolution Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator.py](eval/interpolator.py)
- [eval/interpolator_cli.py](eval/interpolator_cli.py)

</details>



## Purpose and Scope

This document explains how to use the high-resolution processing feature of the FILM frame interpolation system. This feature enables processing of large-resolution images (4K, 8K, or larger) that would otherwise exceed GPU memory limitations by splitting input images into smaller patches. For standard-resolution frame interpolation, see [Single Frame Interpolation](#3.1) or [Multiple Frame Interpolation](#3.2).

Sources: [README.md:27-29]()

## How It Works

High-resolution processing divides large input frames into smaller, more manageable patches. Each patch is processed independently and then stitched back together to form the final interpolated frame.

```mermaid
flowchart TD
    subgraph "Standard Processing"
        A1["Input Frame 1"] --> B1["Neural Network"]
        A2["Input Frame 2"] --> B1
        B1 --> C1["Interpolated Frame"]
    end
    
    subgraph "Patch-based Processing"
        D1["Input Frame 1"] --> E1["Divide into Patches"]
        D2["Input Frame 2"] --> E2["Divide into Patches"]
        
        E1 --> F1["Patch 1,1"] & F2["Patch 1,2"] & F3["..."] & F4["Patch N,M"]
        E2 --> G1["Patch 1,1"] & G2["Patch 1,2"] & G3["..."] & G4["Patch N,M"]
        
        F1 & G1 --> H1["Neural Network"]
        H1 --> I1["Interpolated Patch 1,1"]
        
        F2 & G2 --> H2["Neural Network"]
        H2 --> I2["Interpolated Patch 1,2"]
        
        F3 & G3 --> H3["..."]
        H3 --> I3["..."]
        
        F4 & G4 --> H4["Neural Network"]
        H4 --> I4["Interpolated Patch N,M"]
        
        I1 & I2 & I3 & I4 --> J["Reconstruct from Patches"]
        J --> K["Interpolated Frame"]
    end
```

Sources: [eval/interpolator.py:66-99](), [eval/interpolator.py:102-126](), [eval/interpolator.py:178-209]()

### Technical Implementation

The high-resolution processing is implemented through several key components:

```mermaid
flowchart TD
    A["Interpolator.__call__(x0, x1, dt)"] --> B{"block_shape > 1?"}
    
    B -->|"Yes (Patch-based)"| C["image_to_patches()"]
    B -->|"No (Standard)"| D["interpolate() directly"]
    
    C --> E["Process each patch pair"]
    E --> F["patches_to_image()"]
    
    F --> G["Return interpolated image"]
    D --> G
```

1. **Image to Patches**: The `image_to_patches()` function divides an input image into a grid of non-overlapping patches
2. **Individual Processing**: Each patch pair is processed independently by the neural network
3. **Reconstruction**: The `patches_to_image()` function stitches the processed patches back together to create the final interpolated frame

Sources: [eval/interpolator.py:66-99](), [eval/interpolator.py:102-126](), [eval/interpolator.py:178-209]()

## Command Line Usage

High-resolution processing is controlled by two key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--block_height` | Number of patches along the height dimension | 1 (no patching) |
| `--block_width` | Number of patches along the width dimension | 1 (no patching) |

These parameters determine how many patches the input images will be divided into. For example, setting both to 2 will create a 2×2 grid (4 patches total).

Sources: [eval/interpolator_cli.py:107-116]()

### Multiple Frame Interpolation Example

```bash
python3 -m eval.interpolator_cli \
   --pattern "photos" \
   --model_path <pretrained_models>/film_net/Style/saved_model \
   --block_height 2 \
   --block_width 2 \
   --times_to_interpolate 6 \
   --output_video
```

This divides each frame into a 2×2 grid (4 patches total) and performs interpolation.

Sources: [eval/interpolator_cli.py:85-121](), [README.md:27-28]()

### Single Frame Interpolation Example

```bash
python3 -m eval.interpolator_test \
   --frame1 photos/one.png \
   --frame2 photos/two.png \
   --model_path <pretrained_models>/film_net/Style/saved_model \
   --block_height 4 \
   --block_width 4 \
   --output_frame photos/output_middle.png
```

This divides each frame into a 4×4 grid (16 patches total) and performs interpolation.

Sources: [README.md:29]()

## Under the Hood: Implementation Details

The high-resolution processing is implemented in the `Interpolator` class. When constructed with a non-default `block_shape`, the class uses the following process during the `__call__` method:

1. Check if patch-based processing is needed (`block_shape` values > 1)
2. If so:
   - Convert input frames to patches using `image_to_patches()`
   - Process each patch pair independently
   - Stitch results back together using `patches_to_image()`
3. If not, process the entire frame normally

### Key Functions

#### image_to_patches

```python
def image_to_patches(image: np.ndarray, block_shape: List[int]) -> np.ndarray:
  """Folds an image into patches and stacks along the batch dimension."""
  # ...implementation...
```

This function divides an image into non-overlapping patches using TensorFlow's `space_to_batch` operation. It ensures the input dimensions are evenly divisible by the block dimensions.

#### patches_to_image

```python
def patches_to_image(patches: np.ndarray, block_shape: List[int]) -> np.ndarray:
  """Unfolds patches (stacked along batch) into an image."""
  # ...implementation...
```

This function reconstructs an image from patches using TensorFlow's `batch_to_space` operation.

Sources: [eval/interpolator.py:66-99](), [eval/interpolator.py:102-126](), [eval/interpolator.py:178-209]()

## Best Practices and Recommendations

When using high-resolution processing:

1. **Even Division**: Make sure your input image dimensions are evenly divisible by `block_height` and `block_width`. The code will validate this with assertions.

2. **Choosing Block Size**:
   - **4K images**: Start with `block_height=2` and `block_width=2` (4 patches)
   - **8K images**: Start with `block_height=4` and `block_width=4` (16 patches)
   - Increase values if you encounter memory errors
   - Higher values mean more patches, which reduces memory usage but may increase processing time

3. **Memory vs. Quality Trade-off**:
   - Smaller patches require less memory
   - Very small patches might affect quality at boundaries in some cases
   - Use the minimum number of patches needed to fit in your GPU memory

## Limitations

- Processing time increases with the number of patches
- Input dimensions must be evenly divisible by the block dimensions
- Each patch is processed independently (no information sharing across patch boundaries)

Sources: [eval/interpolator.py:84-89]()

## See Also

- [Single Frame Interpolation](#3.1) - For basic frame interpolation
- [Multiple Frame Interpolation](#3.2) - For creating multiple in-between frames
- [Video Generation](#3.4) - For creating videos with interpolated frames

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)
- [eval/interpolator_cli.py](eval/interpolator_cli.py)
- [predict.py](predict.py)

</details>



This document explains how to use the FILM (Frame Interpolation for Large Motion) system to generate videos with interpolated frames. This page focuses specifically on creating videos from multiple interpolated frames as opposed to generating individual interpolated frames. For information about single frame interpolation, see [Single Frame Interpolation](#3.1), and for multiple frame interpolation without video output, see [Multiple Frame Interpolation](#3.2).

## Overview

The FILM system can create smooth slow-motion videos by recursively interpolating between input frames. This feature is primarily implemented through the `interpolator_cli.py` script, which processes directories of input frames, generates interpolated frames, and compiles them into videos using ffmpeg.

```mermaid
flowchart LR
    A["Input Frames"] --> B["interpolator_cli.py"]
    B --> C["Interpolated Frames"]
    C --> D["ffmpeg"]
    D --> E["Output Video"]
    
    subgraph "Internal Process"
        F["Frame Processing"]
        G["Recursive Midpoint Interpolation"]
        H["Frame Storage"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> C
```

Sources: [eval/interpolator_cli.py:15-63](), [README.md:102-126]()

## Command-Line Interface

The primary entry point for video generation is the `interpolator_cli.py` script, which provides a command-line interface for processing multiple input frames and generating a video.

### Basic Usage

```
python3 -m eval.interpolator_cli \
   --pattern "<directory_pattern>" \
   --model_path <path_to_saved_model> \
   --times_to_interpolate <interpolation_count> \
   --output_video
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--pattern` | Directory pattern containing input frames (glob syntax) | Required |
| `--model_path` | Path to the TF2 saved model | Required |
| `--times_to_interpolate` | Number of times to run recursive interpolation | 5 |
| `--fps` | Frames per second for output video | 30 |
| `--output_video` | Flag to enable video generation | False |
| `--block_height` | Number of patches along height for high-resolution processing | 1 |
| `--block_width` | Number of patches along width for high-resolution processing | 1 |

Sources: [eval/interpolator_cli.py:85-121]()

## Video Generation Process

The video generation process consists of several key steps:

```mermaid
flowchart TD
    A["Input Directory Pattern"] --> B["Find All Matching Directories"]
    B --> C["Process Each Directory"]
    C --> D["Load Input Frames"]
    D --> E["Interpolate Frames Recursively"]
    E --> F["Save Interpolated Frames"]
    F --> G["Generate Video (if enabled)"]
    
    subgraph "interpolate_recursively_from_files()"
        E1["Read Image Files"]
        E2["Apply Interpolator"]
        E3["Generate Frame Sequence"]
        E1 --> E2 --> E3
    end
    
    E --> E1
```

Sources: [eval/interpolator_cli.py:152-188]()

### Directory Structure

The system expects input frames in directories matching the specified pattern and generates output in a specific structure:

```
<input_directory>/
├── frame1.png
├── frame2.png
├── interpolated_frames/     # Generated folder
│   ├── frame_000.png
│   ├── frame_001.png
│   ├── frame_002.png
│   └── ...
└── interpolated.mp4         # Generated video file
```

Sources: [eval/interpolator_cli.py:31-56]()

### Frame Interpolation Logic

The system uses recursive midpoint interpolation to generate a sequence of frames between each pair of input frames. The number of output frames depends on the `times_to_interpolate` parameter:

- For a pair of frames, the total number of output frames will be `2^times_to_interpolate + 1`
- For example, with `times_to_interpolate=3`, you'll get 9 frames (including original frames)

```mermaid
flowchart LR
    A["Original Frame 1"] --> B["Level 1"]
    B --> C["Level 2"]
    C --> D["Level 3"]
    D --> E["Original Frame 2"]
    
    subgraph "times_to_interpolate=3"
        F["Frame 0"] --> G["Frame 1"] --> H["Frame 2"] --> I["Frame 3"] --> 
        J["Frame 4"] --> K["Frame 5"] --> L["Frame 6"] --> M["Frame 7"] --> N["Frame 8"]
    end
```

Sources: [eval/interpolator_cli.py:96-98](), [README.md:124-126]()

## Video Creation

The actual video creation is handled by the MediaPy library, which uses ffmpeg under the hood. The system locates the ffmpeg binary and configures MediaPy to use it.

### Video Creation Logic

```python
if _OUTPUT_VIDEO.value:
  media.write_video(f'{directory}/interpolated.mp4', frames, fps=_FPS.value)
  logging.info('Output video saved at %s/interpolated.mp4.', directory)
```

Sources: [eval/interpolator_cli.py:175-177]()

The key methods involved in video generation are:

1. `ProcessDirectory.setup()`: Initializes the interpolator and ffmpeg
2. `ProcessDirectory.process()`: Processes a directory, generates frames and creates the video
3. `_output_frames()`: Saves the interpolated frames as PNG files
4. `util.interpolate_recursively_from_files()`: Performs the recursive interpolation

Sources: [eval/interpolator_cli.py:127-178]()

## High-Resolution Video Processing

For high-resolution videos, the system provides a block-based processing approach that divides the input frames into patches, processes each patch separately, and then reconstructs the output.

```mermaid
flowchart TD
    A["High-Resolution Input"] --> B["Divide into Patches"]
    B --> C["Process Each Patch"]
    C --> D["Interpolate Patches"]
    D --> E["Reconstruct Full Frames"]
    E --> F["Generate Video"]
    
    subgraph "Block-based Processing"
        G["block_height x block_width Patches"]
    end
    
    B --> G --> C
```

The parameters controlling the block-based processing are:
- `--block_height`: Number of patches along the height dimension
- `--block_width`: Number of patches along the width dimension

Sources: [eval/interpolator_cli.py:107-116](), [README.md:27-29]()

## Practical Example

Here's a step-by-step example of using the system to generate a video:

1. Prepare a directory with at least two input frames named so that they sort correctly
2. Run the interpolator CLI with appropriate parameters
3. Check the output directory for the generated video and frames

```bash
python3 -m eval.interpolator_cli \
   --pattern "photos" \
   --model_path pretrained_models/film_net/Style/saved_model \
   --times_to_interpolate 6 \
   --output_video
```

This will:
1. Find all frames in the "photos" directory
2. Generate 2^6+1 = 65 frames for a two-frame input
3. Save all frames in "photos/interpolated_frames/"
4. Create a video at "photos/interpolated.mp4" at 30 FPS

Sources: [README.md:102-126](), [eval/interpolator_cli.py:58-63]()

## Web and API Interfaces

In addition to the command-line interface, the system provides alternative interfaces for video generation:

1. **Cog Predictor Interface**: Implemented in `predict.py` for web-based APIs
2. **Hugging Face Spaces**: Web demo integration with Gradio
3. **Replicate Web Demo**: Another web-based interface

```mermaid
flowchart LR
    A["User"] --> B["Command Line Interface"]
    A --> C["Web Interfaces"]
    
    C --> D["Hugging Face Spaces"]
    C --> E["Replicate Web Demo"]
    C --> F["Cog API"]
    
    F --> G["predict.py"]
    G --> H["Interpolator"]
    B --> H
    
    H --> I["Video Generation"]
```

Sources: [predict.py:1-88](), [README.md:15-24](), [cog.yaml:1-23]()

## Performance Considerations

When generating videos, especially with high-resolution inputs or large values of `times_to_interpolate`, consider the following:

1. **Memory Usage**: Each frame is loaded into memory, so processing many frames can consume significant RAM
2. **Processing Time**: High-resolution interpolation can be computationally expensive
3. **Storage Requirements**: The interpolated frames are saved as PNG files, which can consume significant disk space

For high-resolution videos (4K+), consider using the block-based approach with appropriate values for `block_height` and `block_width` to reduce memory usage.

Sources: [eval/interpolator_cli.py:107-116](), [README.md:27-29]()

---

# Page: Interpolation Engine

# Interpolation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/interpolator.py](eval/interpolator.py)
- [eval/util.py](eval/util.py)

</details>



The Interpolation Engine is the core component responsible for generating intermediate frames between existing input frames in the FILM (Frame Interpolation for Large Motion) system. This document details the implementation, architecture, and operational modes of the interpolation engine.

For information about using the command-line interfaces that utilize this engine, see [Command-line Interfaces](#3). For details on the specific interpolator class implementation, see [Interpolator Class](#4.1).

## Overview

The interpolation engine takes two input frames and generates one or more intermediate frames based on specified time steps. It provides mechanisms for handling various image sizes, including high-resolution images through patch-based processing, and offers multiple interpolation strategies for generating frames.

```mermaid
flowchart TD
    A["Input Frames"] --> B["Interpolation Engine"]
    B --> C["Interpolator Class"]
    B --> D["Recursive Interpolation"]
    B --> E["Patch-based Processing"]
    
    C --> F["TensorFlow Model"]
    C --> G["Image Alignment"]
    
    F --> H["Frame Synthesis"]
    
    D --> I["Single-step Mode"]
    D --> J["Multi-step Mode"]
    
    E --> K["Image to Patches"]
    E --> L["Patches to Image"]
    
    H --> M["Output Frames"]
    I --> M
    J --> M
    L --> M
```

Sources: [eval/interpolator.py:129-209](), [eval/util.py:62-153]()

## Core Components

### Interpolator Class

The `Interpolator` class is the primary interface for frame interpolation operations. It wraps a TensorFlow saved model and manages the interpolation process, including optional image alignment and patch-based processing for handling high-resolution images.

Key features:
- Loads a pre-trained model from a specified path
- Handles input image padding to ensure compatibility with model requirements
- Supports subdivision of large images into manageable patches
- Provides direct interpolation at specified time steps

```mermaid
classDiagram
    class Interpolator {
        +__init__(model_path, align, block_shape)
        +interpolate(x0, x1, dt)
        +__call__(x0, x1, dt)
        -_model
        -_align
        -_block_shape
    }
    
    Interpolator --> TensorFlowModel : uses
    Interpolator --> ImageProcessing : applies
    
    class TensorFlowModel {
        +__call__(inputs)
    }
    
    class ImageProcessing {
        +pad_to_align()
        +image_to_patches()
        +patches_to_image()
    }
```

Sources: [eval/interpolator.py:129-209]()

### Patch-based Processing

For high-resolution images that may exceed GPU memory constraints, the interpolation engine implements a patch-based approach. Images are divided into non-overlapping patches, processed independently, and then reassembled into the final output image.

```mermaid
flowchart LR
    A["High-res Image"] --> B["image_to_patches()"]
    B --> C["Patch 1"] & D["Patch 2"] & E["..."] & F["Patch N"]
    
    C & D & E & F --> G["Process Each Patch"]
    
    G --> H["Processed Patch 1"] & I["Processed Patch 2"] & J["..."] & K["Processed Patch N"]
    
    H & I & J & K --> L["patches_to_image()"]
    L --> M["Interpolated High-res Image"]
```

Sources: [eval/interpolator.py:66-126](), [eval/interpolator.py:192-209]()

### Recursive Interpolation

The recursive interpolation mechanism generates multiple frames between two input frames by recursively interpolating at midpoints. This approach is particularly useful when the model is specifically trained for midpoint prediction (t=0.5).

```mermaid
flowchart TD
    A["Frame1"] --> B["Midpoint Interpolation"]
    C["Frame2"] --> B
    
    B --> D["Mid Frame"]
    
    A --> E["Recursive Call"]
    D --> E
    
    D --> F["Recursive Call"]
    C --> F
    
    E --> G["Frames 1..Mid"]
    F --> H["Frames Mid..2"]
```

Sources: [eval/util.py:62-92]()

## Interpolation Workflows

### Single Frame Interpolation

The simplest workflow is direct interpolation between two frames at a specified time step. The engine processes the input frames through the TensorFlow model to generate a single intermediate frame.

```mermaid
sequenceDiagram
    participant Client
    participant Interpolator
    participant TFModel as "TensorFlow Model"
    
    Client->>Interpolator: interpolate(x0, x1, dt)
    
    alt Alignment Required
        Interpolator->>Interpolator: _pad_to_align(x0, x1)
    end
    
    Interpolator->>TFModel: __call__(inputs)
    TFModel-->>Interpolator: result
    
    alt Alignment Applied
        Interpolator->>Interpolator: crop_to_bounding_box()
    end
    
    Interpolator-->>Client: interpolated frame
```

Sources: [eval/interpolator.py:153-176]()

### Multiple Frame Interpolation

To generate multiple frames, the engine uses a recursive approach that repeatedly interpolates at midpoints. This allows for the creation of arbitrary numbers of intermediate frames.

```mermaid
flowchart TD
    A["Input Frames"] --> B["interpolate_recursively_from_files()"]
    A --> C["interpolate_recursively_from_memory()"]
    
    B --> D["_recursive_generator()"]
    C --> D
    
    D --> E["Recursive Midpoint Interpolation"]
    
    E --> F["Interpolated Frame 1"]
    E --> G["Interpolated Frame 2"]
    E --> H["..."]
    E --> I["Interpolated Frame N"]
```

Sources: [eval/util.py:94-153]()

### High-Resolution Processing

For high-resolution images, direct processing might exceed available GPU memory. The engine provides a patch-based approach that divides the input into smaller patches, processes each patch independently, and then reconstructs the final image.

```mermaid
sequenceDiagram
    participant Client
    participant Interpolator
    participant PatchProcessor
    
    Client->>Interpolator: __call__(x0, x1, dt)
    
    alt High-resolution (block_shape provided)
        Interpolator->>PatchProcessor: image_to_patches(x0, block_shape)
        Interpolator->>PatchProcessor: image_to_patches(x1, block_shape)
        
        loop For each patch pair
            Interpolator->>Interpolator: interpolate(patch0, patch1, dt)
        end
        
        Interpolator->>PatchProcessor: patches_to_image(output_patches, block_shape)
    else Standard resolution
        Interpolator->>Interpolator: interpolate(x0, x1, dt)
    end
    
    Interpolator-->>Client: interpolated frame
```

Sources: [eval/interpolator.py:177-209]()

## Technical Implementation

### Image Alignment

The interpolation engine can optionally align input images to ensure dimensions are compatible with model requirements. This is done by padding the images so their dimensions are divisible by a specified alignment factor.

```mermaid
flowchart LR
    A["Input Image"] --> B["_pad_to_align()"]
    B --> C["Padded Image"]
    B --> D["Crop Bounding Box"]
    
    C --> E["Model Processing"]
    E --> F["Output Image"]
    
    D --> G["crop_to_bounding_box()"]
    F --> G
    G --> H["Final Output"]
```

Sources: [eval/interpolator.py:30-63](), [eval/interpolator.py:166-175]()

### TensorFlow Model Integration

The interpolation engine wraps a TensorFlow saved model, providing a clean interface to the underlying neural network. The model expects inputs in a specific format and produces interpolated frames.

Input format to the TensorFlow model:
- `x0`: First image batch with shape (batch_size, height, width, channels)
- `x1`: Second image batch with shape (batch_size, height, width, channels)
- `time`: Sub-frame time in range [0,1] with shape (batch_size, 1)

```mermaid
flowchart TD
    A["Interpolator"] --> B["TensorFlow SavedModel"]
    
    C["x0: First Frame"] --> B
    D["x1: Second Frame"] --> B
    E["time: Interpolation Time"] --> B
    
    B --> F["Interpolated Frame"]
```

Sources: [eval/interpolator.py:135-151](), [eval/interpolator.py:170-172]()

### Memory Efficiency

The interpolation engine implements several strategies to manage memory usage:

1. **Patch-based processing**: Divides large images into smaller patches to prevent GPU memory overflow
2. **Streamed processing**: Yields frames one by one rather than loading all frames into memory
3. **On-demand loading**: Can load frames from files as needed rather than preloading

These strategies allow the system to handle large videos and high-resolution images efficiently.

Sources: [eval/interpolator.py:66-126](), [eval/util.py:94-153]()

## Utility Functions

Beyond the core `Interpolator` class, the engine includes several utility functions for managing the interpolation process:

| Function | Purpose |
|----------|---------|
| `_pad_to_align()` | Pads images to ensure dimensions are divisible by a specified factor |
| `image_to_patches()` | Splits an image into non-overlapping patches |
| `patches_to_image()` | Reconstructs an image from patches |
| `_recursive_generator()` | Implements recursive midpoint interpolation algorithm |
| `interpolate_recursively_from_files()` | Generates interpolated frames from image files |
| `interpolate_recursively_from_memory()` | Generates interpolated frames from in-memory images |
| `read_image()` | Reads an image file and converts to floating-point format |
| `write_image()` | Writes a floating-point image to a file |

Sources: [eval/interpolator.py:30-126](), [eval/util.py:29-153]()

## Integration with Other Components

The interpolation engine is a central component that integrates with other parts of the FILM system:

```mermaid
flowchart TD
    A["Command-Line Interfaces"] --> B["Interpolation Engine"]
    C["Model Training"] --> D["Pre-trained Models"]
    D --> B
    
    B --> E["Interpolator Class"]
    B --> F["Utility Functions"]
    
    E --> G["Single Frame API"]
    E --> H["Multiple Frame API"]
    E --> I["High-res Processing"]
    
    G --> J["Output Frames/Video"]
    H --> J
    I --> J
```

Sources: [eval/interpolator.py:129-209](), [eval/util.py:15-163]()

---

# Page: Interpolator Class

# Interpolator Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/interpolator.py](eval/interpolator.py)

</details>



## Purpose and Overview

The `Interpolator` class is a key component of the FILM frame interpolation system that serves as a wrapper for running TensorFlow 2 saved models to generate intermediate frames between two input frames. This class handles the core inference process, providing capabilities for both standard and high-resolution image interpolation through patch-based processing.

For information about recursive interpolation algorithms used to generate multiple frames, see [Recursive Interpolation](#4.2).

Sources: [eval/interpolator.py:129-133]()

## Class Architecture and Components

The `Interpolator` class provides a clean interface to the underlying neural network model while handling preprocessing steps like image alignment and patch-based processing for high-resolution images.

```mermaid
classDiagram
    class Interpolator {
        -_model: tf.SavedModel
        -_align: int
        -_block_shape: List[int]
        +__init__(model_path, align, block_shape)
        +interpolate(x0, x1, dt): np.ndarray
        +__call__(x0, x1, dt): np.ndarray
    }
    
    class HelperFunctions {
        +_pad_to_align(x, align)
        +image_to_patches(image, block_shape)
        +patches_to_image(patches, block_shape)
    }
    
    Interpolator --> HelperFunctions : uses
```

Sources: [eval/interpolator.py:129-150]()

## Initialization

The `Interpolator` class is initialized with the following parameters:

- `model_path`: Path to the TensorFlow saved model used for interpolation
- `align` (optional): If greater than 1, input images are padded so dimensions are divisible by this value
- `block_shape` (optional): Number of patches along height and width to subdivide input images for high-resolution processing

```python
interpolator = Interpolator(
    model_path='/path/to/saved_model',
    align=64,  # Optional
    block_shape=[2, 2]  # Optional, enables patch-based processing
)
```

Sources: [eval/interpolator.py:135-150]()

## Interpolation Process Flow

The interpolation process involves several steps, depending on whether patch-based processing is enabled:

```mermaid
flowchart TD
    A["Input Images (x0, x1) & Time (dt)"] --> B{"Is block_shape set?"}
    B -->|"No"| C["Direct Interpolation"]
    B -->|"Yes"| D["Split Images into Patches"]
    D --> E["Process Each Patch"]
    E --> F["Interpolate Each Patch Pair"]
    F --> G["Stitch Patches Together"]
    C --> H["Return Interpolated Frame"]
    G --> H
    
    subgraph "Standard Processing"
        C -->|"If align set"| C1["Pad Images"]
        C1 --> C2["Run Model Inference"]
        C2 --> C3["Crop Result if Needed"]
    end
```

Sources: [eval/interpolator.py:152-209]()

## Key Methods

### `interpolate(x0, x1, dt)`

This is the core method that performs the actual frame interpolation:

- `x0`: First image batch with shape `[batch_size, height, width, channels]`
- `x1`: Second image batch with shape `[batch_size, height, width, channels]`
- `dt`: Sub-frame time in range [0,1] with shape `[batch_size,]`

The method returns an interpolated frame with the same dimensions as the input frames.

Process steps:
1. Optionally pad images to align with model requirements
2. Prepare inputs for the model
3. Run inference
4. Crop result if padding was applied
5. Return the interpolated frame

Sources: [eval/interpolator.py:152-176]()

### `__call__(x0, x1, dt)`

This method allows the `Interpolator` instance to be called directly as a function. It has the same parameters as `interpolate()` but adds patch-based processing for high-resolution images when `block_shape` is specified:

1. If `block_shape` is set and has multiple patches:
   - Split input images into non-overlapping patches
   - Process each patch pair separately
   - Stitch patches back together
2. Otherwise, call `interpolate()` directly

Sources: [eval/interpolator.py:178-209]()

## Patch-Based Processing for High-Resolution Images

When processing high-resolution images, the `Interpolator` can break them down into smaller patches to avoid memory limitations.

```mermaid
flowchart LR
    A["High-Resolution Image"] --> B["image_to_patches()"]
    B --> C["Patches Array"]
    C --> D["Process Each Patch"]
    D --> E["Interpolated Patches"]
    E --> F["patches_to_image()"]
    F --> G["Full Interpolated Image"]
    
    subgraph "Process Per Patch"
        D1["Extract Patch Pair"] --> D2["Run interpolate()"]
        D2 --> D3["Store Result"]
    end
    
    D --- D1
    D3 --- E
```

The patch-based approach involves:
1. Dividing input images into a grid of non-overlapping patches using `image_to_patches()`
2. Processing each patch independently
3. Reassembling the patches into the final output image using `patches_to_image()`

This approach enables handling of images that would otherwise exceed GPU memory limitations.

Sources: [eval/interpolator.py:66-126](), [eval/interpolator.py:192-206]()

## Helper Functions

The `Interpolator` class relies on several helper functions:

### `_pad_to_align(x, align)`

Pads the input image batch so that width and height are divisible by the alignment value. Returns both the padded image and a bounding box for later cropping.

Sources: [eval/interpolator.py:30-63]()

### `image_to_patches(image, block_shape)`

Folds an image into non-overlapping patches and stacks them along the batch dimension:
- `image`: Input image of shape `[B, H, W, C]`
- `block_shape`: Number of patches along height and width
- Returns patches with shape `[num_blocks, patch_height, patch_width, C]`

Sources: [eval/interpolator.py:66-99]()

### `patches_to_image(patches, block_shape)`

Reverses the `image_to_patches` operation, reconstructing a full image from patches:
- `patches`: Input patches with shape `[num_patches, patch_H, patch_W, C]`
- `block_shape`: Number of patches along height and width
- Returns reconstructed image with shape `[B, H, W, C]`

Sources: [eval/interpolator.py:102-126]()

## Integration with the FILM System

The `Interpolator` class serves as the bridge between the neural network model and the different interfaces of the FILM system.

```mermaid
flowchart TD
    A["Command-Line Interfaces"] --> B["Interpolator Class"]
    B --> C["TensorFlow Saved Model"]
    C --> D["Neural Network"]
    
    subgraph "System Interfaces"
        E["interpolator_cli"]
        F["interpolator_test"]
        G["predict.py"]
    end
    
    E --> A
    F --> A
    G --> A
    
    subgraph "Processing Modes"
        H["Standard Mode"]
        I["Patch-Based Mode for High Resolution"]
    end
    
    B --> H
    B --> I
    
    subgraph "Interpolation Types"
        J["Single Frame"]
        K["Multiple Frames (via Recursive)"]
    end
    
    H --> J
    H --> K
    I --> J
    I --> K
```

Sources: [eval/interpolator.py:129-209]()

## Usage Examples

### Basic Usage

```python
# Load the interpolator with a saved model
interpolator = Interpolator(model_path='/path/to/saved_model')

# Prepare input frames (shape: [batch_size, height, width, channels])
frame1 = np.array(...)  # First frame, float32
frame2 = np.array(...)  # Second frame, float32

# Define time step (0.5 = halfway between frames)
dt = np.array([0.5])

# Generate interpolated frame
result = interpolator(frame1, frame2, dt)
```

### High-Resolution Image Processing

```python
# Load the interpolator with patch-based processing
interpolator = Interpolator(
    model_path='/path/to/saved_model',
    block_shape=[2, 2]  # Split into 2×2 grid (4 patches)
)

# Process high-resolution frames
result = interpolator(high_res_frame1, high_res_frame2, dt)
```

Sources: [eval/interpolator.py:15-24](), [eval/interpolator.py:178-209]()

## Technical Requirements and Constraints

- Input tensors must be `np.float32` datatype
- Images must have shape `[batch_size, height, width, channels]`
- Time values (dt) must be in range [0,1] with shape `[batch_size,]`
- When using `block_shape`, the image dimensions must be evenly divisible by the number of patches

Sources: [eval/interpolator.py:67-89](), [eval/interpolator.py:152-165]()

---

# Page: Recursive Interpolation

# Recursive Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/util.py](eval/util.py)

</details>



## Purpose and Scope

This document explains the recursive midpoint interpolation algorithm used in the FILM (Frame Interpolation for Large Motion) system to generate multiple intermediate frames between existing frames. Recursive interpolation is specifically designed for interpolators that are optimized to predict frames at the midpoint (t=0.5) between two input frames. Unlike direct interpolation at arbitrary time points (covered in [Interpolator Class](#4.1)), recursive interpolation leverages repeated midpoint predictions to generate any number of evenly-spaced intermediate frames.

Sources: [eval/util.py:62-92](), [eval/util.py:94-123](), [eval/util.py:125-153]()

## Conceptual Overview

Recursive interpolation uses a binary subdivision approach to generate intermediate frames. Instead of directly predicting frames at various time points between two input frames, it repeatedly:

1. Predicts the frame at the midpoint (t=0.5) between two frames
2. Recursively applies the same process between each original frame and the newly generated midpoint

This process can be visualized as a binary tree, where each level of recursion doubles the number of frames:

```mermaid
graph TD
    subgraph "Recursion Levels"
        R0["Level 0: 2 frames"]
        R1["Level 1: 3 frames"]
        R2["Level 2: 5 frames"]
        R3["Level 3: 9 frames"]
    end

    F0["Frame 0"] --- F1["Frame 1"]
    
    F0 --> |"Level 1"| F01["Frame 0.5"]
    F01 --> F1
    
    F0 --> |"Level 2"| F025["Frame 0.25"]
    F025 --> F01
    F01 --> |"Level 2"| F075["Frame 0.75"] 
    F075 --> F1
    
    R0 -.-> F0
    R0 -.-> F1
    R1 -.-> F01
    R2 -.-> F025
    R2 -.-> F075
```

Diagram: Recursive interpolation binary subdivision pattern

Sources: [eval/util.py:62-92]()

### Advantages of Recursive Interpolation

1. **Optimization for Midpoint Prediction**: The FILM model is specifically trained to predict frames at t=0.5. Recursive interpolation leverages this specialization.
2. **Quality Preservation**: By only using the midpoint predictions, it ensures the highest quality for all generated frames.
3. **Predictable Frame Generation**: Creates 2ⁿ-1 evenly spaced frames between each pair of original frames, where n is the number of recursions.

## Implementation Details

The recursive interpolation implementation consists of three key functions:

```mermaid
graph TD
    A["interpolate_recursively_from_files()"] --> |"calls"| C["_recursive_generator()"]
    B["interpolate_recursively_from_memory()"] --> |"calls"| C
    
    C --> |"recursive call"| C
    
    A --> |"Inputs"| D["List of image filenames"]
    B --> |"Inputs"| E["List of frames in memory"]
    
    C --> |"Uses"| F["Interpolator.call()"]
    
    subgraph "Core Recursive Logic"
        C
    end
    
    subgraph "Public API Functions"
        A
        B
    end
    
    subgraph "External Components"
        F
    end
```

Diagram: Recursive interpolation function relationships

Sources: [eval/util.py:62-153]()

### Core Implementation

The heart of the recursive interpolation system is the `_recursive_generator` function:

```mermaid
flowchart TD
    S["Start"] --> D{"num_recursions == 0?"}
    D -->|"Yes"| E["Yield frame1"]
    D -->|"No"| F["Compute midpoint frame"]
    F --> G["Recursively process (frame1, midframe)"]
    G --> H["Recursively process (midframe, frame2)"]
    
    subgraph "_recursive_generator"
        D
        E
        F
        G
        H
    end
```

Diagram: Recursive generator function flow

Sources: [eval/util.py:62-92]()

The implementation uses a generator pattern to yield frames as they are created, which allows for streamed processing and efficient memory usage even with long video sequences. The key functions are:

1. **_recursive_generator**: The core recursive function that implements the binary subdivision algorithm.
   - Base case: When recursion depth reaches 0, it simply yields the first frame.
   - Recursive case: Computes the midpoint frame, then recursively processes the left half and right half of the interval.

2. **interpolate_recursively_from_files**: Public API function that works with frame filenames, loading them as needed.
   - Loads frames from disk on-demand to minimize memory usage.
   - Suitable for processing long video sequences.

3. **interpolate_recursively_from_memory**: Functionally equivalent to the file-based version but works with frames already loaded in memory.
   - More efficient when frames are already in memory.
   - Useful for shorter sequences or when pre-processing frames.

Sources: [eval/util.py:62-153]()

### Algorithm Details

For a sequence of frames [F₀, F₁, ..., Fₙ], the recursive interpolation process:

1. For each consecutive pair of frames (Fᵢ, Fᵢ₊₁):
   - Generate intermediate frames through recursive midpoint interpolation
   - The number of intermediate frames is (2^times_to_interpolate - 1)

2. Progress bar tracking:
   - Tracks the total number of frames to be generated
   - Updates on each midpoint frame creation

The recursive algorithm ensures that all intermediate frames are generated in sequential order, allowing for streaming output even during the recursive process.

Sources: [eval/util.py:94-123]()

## Usage Examples

### Basic Usage Pattern

To use recursive interpolation with the FILM system, you would typically:

1. Create an interpolator instance
2. Provide a list of input frames
3. Specify the number of recursive interpolations
4. Process the generated frames

For file-based interpolation:

```python
# Create an interpolator instance
interpolator = create_interpolator(...)

# List of input frames
frame_files = ["frame_0.png", "frame_1.png", ...]

# Generate frames with 3 levels of recursion (creating 7 frames between each pair)
frames = interpolate_recursively_from_files(frame_files, 3, interpolator)

# Process the generated frames (e.g., save to disk)
for i, frame in enumerate(frames):
    write_image(f"output_{i:04d}.png", frame)
```

For memory-based interpolation:

```python
# Create an interpolator instance
interpolator = create_interpolator(...)

# List of input frames (already loaded)
frames = [read_image("frame_0.png"), read_image("frame_1.png"), ...]

# Generate frames with 2 levels of recursion (creating 3 frames between each pair)
interpolated_frames = interpolate_recursively_from_memory(frames, 2, interpolator)

# Process the generated frames
for i, frame in enumerate(interpolated_frames):
    # Process frame...
```

Sources: [eval/util.py:94-153]()

## Technical Considerations

### Frame Calculation

The total number of frames generated from n input frames with r recursions is:

| Input Frames | Recursion Level | Total Output Frames | New Frames Per Input Pair |
|--------------|-----------------|---------------------|---------------------------|
| n            | 0               | n                   | 0                         |
| n            | 1               | 2n-1                | 1                         |
| n            | 2               | 3n-2                | 3                         |
| n            | 3               | 5n-4                | 7                         |
| n            | r               | (2^r)n-(2^r-1)      | 2^r-1                     |

The calculation of total frames is performed in the code using the formula:
```
num_frames = (n - 1) * (2**(times_to_interpolate) - 1)
```

Where `n` is the number of input frames and `times_to_interpolate` is the recursion level.

Sources: [eval/util.py:116-117](), [eval/util.py:147-148]()

### Memory Considerations

The recursive interpolation implementation uses a generator pattern to yield frames as they are computed, which helps manage memory usage. However, there are important considerations:

1. **File-based vs. Memory-based**:
   - File-based interpolation (`interpolate_recursively_from_files`) loads frames from disk as needed, minimizing memory usage.
   - Memory-based interpolation (`interpolate_recursively_from_memory`) requires all input frames to be in memory but avoids repeated disk I/O.

2. **Recursion Depth**:
   - Each level of recursion temporarily keeps frames in memory during processing.
   - Deep recursion (high values of `times_to_interpolate`) may lead to higher memory usage during processing.

3. **Streaming Output**:
   - The generator pattern allows frames to be processed immediately after creation, enabling streaming pipelines.

Sources: [eval/util.py:94-153]()

### Relationship to Direct Interpolation

While recursive interpolation is optimized for quality when the model performs best at t=0.5, it has limitations:

1. **Fixed Frame Count**: Can only generate 2^r-1 frames between inputs (1, 3, 7, 15, etc.)
2. **Computational Efficiency**: For low frame counts, direct interpolation at specific time values may be more efficient.

For applications requiring arbitrary numbers of intermediate frames or non-uniform time spacing, direct interpolation (covered in [Interpolator Class](#4.1)) may be more appropriate.

Sources: [eval/util.py:62-153]()

## Technical Implementation Notes

### Interpolation Call Details

When generating a midpoint frame, the recursive generator:

1. Adds a batch dimension to the input frames
2. Calls the interpolator with a fixed time value of 0.5
3. Removes the batch dimension from the result

```python
time = np.full(shape=(1,), fill_value=0.5, dtype=np.float32)
mid_frame = interpolator(frame1[np.newaxis, ...], frame2[np.newaxis, ...], time)[0]
```

This ensures compatibility with the interpolator's expected input format while keeping the recursive generator's logic clean.

Sources: [eval/util.py:84-86]()

### Progress Tracking

Both the file-based and memory-based interfaces include a progress bar (using `tqdm`) to track frame generation progress:

1. The total number of frames to be generated is calculated before beginning the process.
2. The progress bar is updated each time a midpoint frame is computed.
3. This provides visual feedback during long interpolation tasks.

Sources: [eval/util.py:117-118](), [eval/util.py:148-149]()

---

# Page: Dataset Processing

# Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/create_vimeo90K_tfrecord.py](datasets/create_vimeo90K_tfrecord.py)
- [datasets/util.py](datasets/util.py)

</details>



## Purpose and Scope

This page describes the dataset processing pipelines used in the FILM (Frame Interpolation for Large Motion) system. The primary focus is on how raw video frame datasets are processed and converted into TFRecord files suitable for training and evaluating the frame interpolation models. For information about the supported datasets themselves, see [Supported Datasets](#5.1).

## Dataset Processing Overview

The FILM system requires datasets in a specific format for training and evaluation. Raw image triplets from video sequences need to be converted into TFRecord files containing serialized `tf.train.Example` protos. This conversion process involves reading image triplets, processing them if necessary (cropping, scaling), and serializing them into a standardized format.

```mermaid
flowchart TD
    A["Raw Dataset<br>(Image Triplets)"] --> B["Dataset Processing Scripts"]
    B --> C["TFRecord Files"]
    C --> D["Training Pipeline"]
    C --> E["Evaluation Pipeline"]
    
    subgraph "Processing Steps"
        F["Read Image Triplets"]
        G["Optional Image Processing<br>(Cropping, Scaling)"]
        H["Create tf.train.Example"]
        I["Serialize to TFRecord"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> I
    I --> C
```

**Diagram: Dataset Processing Pipeline**

Sources: [datasets/create_vimeo90K_tfrecord.py:15-86](), [datasets/util.py:15-16]()

## TFRecord Format

The FILM system uses TFRecord files that contain serialized `tf.train.Example` protos. Each example contains three frames (a triplet) with the middle frame being the target for interpolation. The feature map for each example has the following structure:

```mermaid
classDiagram
    class "tf.train.Example" {
        +feature_map
    }
    
    class "feature_map" {
        +frame_0/encoded: bytes
        +frame_0/format: string
        +frame_0/height: int64
        +frame_0/width: int64
        +frame_1/encoded: bytes
        +frame_1/format: string
        +frame_1/height: int64
        +frame_1/width: int64
        +frame_2/encoded: bytes
        +frame_2/format: string
        +frame_2/height: int64
        +frame_2/width: int64
        +path: string
    }
    
    "tf.train.Example" --> "feature_map"
```

**Diagram: TFRecord Feature Map Structure**

Sources: [datasets/create_vimeo90K_tfrecord.py:50-79](), [datasets/util.py:51-168]()

Each frame in the triplet is stored with the following features:
- `encoded`: The raw bytes of the image
- `format`: The image format (e.g., 'jpg', 'png')
- `height`: The height of the image in pixels
- `width`: The width of the image in pixels

Additionally, the `path` feature stores the directory path where the triplet was sourced from, which is useful for debugging.

## Implementation Components

### ExampleGenerator

The `ExampleGenerator` class is a Beam DoFn that processes image triplets and generates serialized `tf.train.Example` protos for each triplet.

```mermaid
classDiagram
    class "ExampleGenerator" {
        -images_map: Mapping[str, Any]
        -scale_factor: int
        -center_crop_factor: int
        +__init__(images_map, scale_factor, center_crop_factor)
        +process(triplet_dict): List[bytes]
    }
    
    class "generate_image_triplet_example()" {
        +triplet_dict: Mapping[str, str]
        +scale_factor: int
        +center_crop_factor: int
        +return: tf.train.Example
    }
    
    "ExampleGenerator" --> "generate_image_triplet_example()"
```

**Diagram: ExampleGenerator Class and Related Functions**

Sources: [datasets/util.py:171-204](), [datasets/util.py:51-168]()

### Image Processing

The dataset processing pipeline includes functions for optional image processing operations:

1. **Center Cropping**: Images can be center-cropped and downsized by a specified factor
2. **Downsampling**: Images can be downsampled by a specified scale factor

These operations help create variations of the dataset for different training or evaluation needs.

Sources: [datasets/util.py:33-48](), [datasets/util.py:110-146]()

## Creating TFRecord Files for Vimeo-90K

The FILM system includes a specific script for creating TFRecord files from the Vimeo-90K dataset, which is a common benchmark for frame interpolation.

### Vimeo-90K Dataset Structure

The Vimeo-90K dataset contains triplets of consecutive frames extracted from video clips. For frame interpolation, the dataset provides:
- 73,171 triplets of size 448x256 pixels
- Pre-split into train set (51,313 triplets) and test set (3,782 triplets)

The dataset is structured as follows:

```
raw_vimeo_dataset/
  sequences/
    00001/
      0389/
        im1.png
        im2.png
        im3.png
      ...
    00002/
    ...
  readme.txt
  tri_trainlist.txt
  tri_testlist.txt
```

Sources: [datasets/create_vimeo90K_tfrecord.py:15-46](), [datasets/create_vimeo90K_tfrecord.py:97-116]()

### Processing Pipeline for Vimeo-90K

The TFRecord generation process for Vimeo-90K involves:

1. Reading a list of triplet directories from a text file (`tri_trainlist.txt` or `tri_testlist.txt`)
2. Creating a dictionary mapping frame keys to file paths for each triplet
3. Using Apache Beam to process the triplets and generate TFRecord files

```mermaid
flowchart TD
    A["Read Triplet List<br>(tri_trainlist.txt or tri_testlist.txt)"] --> B["Create Triplet Dictionaries"]
    B --> C["Apache Beam Pipeline"]
    C --> D["ReadInputTripletDicts"]
    D --> E["GenerateSingleExample<br>(ExampleGenerator)"]
    E --> F["WriteToTFRecord"]
    F --> G["Output TFRecord Files"]
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
```

**Diagram: Vimeo-90K TFRecord Generation Pipeline**

Sources: [datasets/create_vimeo90K_tfrecord.py:140-164]()

### Command-Line Usage

To create TFRecord files from the Vimeo-90K dataset, the following command can be used:

```
python3 -m frame_interpolation.datasets.create_vimeo90K_tfrecord \
  --input_dir=<root folder of vimeo90K dataset> \
  --input_triplet_list_filepath=<filepath of tri_{test|train}list.txt> \
  --output_tfrecord_filepath=<output tfrecord filepath> \
  --num_shards=<number of shards>
```

Where:
- `input_dir`: Path to the root directory of the Vimeo-90K dataset
- `input_triplet_list_filepath`: Path to the text file listing the triplet directories
- `output_tfrecord_filepath`: Path where the output TFRecord file will be saved
- `num_shards`: Number of shards for the output TFRecord file (recommended: 3 for test set, 200 for train set)

Sources: [datasets/create_vimeo90K_tfrecord.py:81-85](), [datasets/create_vimeo90K_tfrecord.py:128-130]()

## Other Dataset Processing Functions

The utility module provides general functions for processing image triplets that can be used across different datasets:

- `generate_image_triplet_example`: Creates a `tf.train.Example` proto from an image triplet
- `_resample_image`: Resamples an image to a specified size

These functions handle various image processing tasks such as:
- Reading images from file paths
- Converting image formats
- Applying transformations (cropping, scaling)
- Creating and serializing TensorFlow examples

Sources: [datasets/util.py:15-168]()

---

# Page: Supported Datasets

# Supported Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasets/create_middlebury_tfrecord.py](datasets/create_middlebury_tfrecord.py)
- [datasets/create_ucf101_tfrecord.py](datasets/create_ucf101_tfrecord.py)
- [datasets/create_vimeo90K_tfrecord.py](datasets/create_vimeo90K_tfrecord.py)
- [datasets/create_xiph_tfrecord.py](datasets/create_xiph_tfrecord.py)

</details>



## Purpose and Overview

This page documents the datasets supported by the FILM (Frame Interpolation for Large Motion) system. These datasets are used for training the neural network models and evaluating their performance on frame interpolation tasks. The system uses standardized TFRecord files generated from these datasets for efficient data processing.

For information about how to process these datasets during training, see [Dataset Processing](#5).

## Dataset Summary

The FILM system supports four primary datasets for training and evaluation:

| Dataset | Type | Size | Resolution | Primary Use |
|---------|------|------|------------|-------------|
| Vimeo-90K | Frame triplets | 73,171 triplets (51,313 training, 3,782 testing) | 448×256 | Training & Evaluation |
| Middlebury-Other | Frame triplets | 12 triplets | Various | Evaluation |
| UCF101 | Frame triplets | 379 triplets | Various | Evaluation |
| Xiph | Video frames | 8 clips × 100 frames | 2K or 4K | Evaluation |

Sources: [README.md:127-136]()

## Common Dataset Structure

All datasets share a common structure when processed for use in the FILM system. Each sample consists of a triplet of frames where:
- `frame_0`: The first (starting) frame
- `frame_1`: The middle (golden) frame that the model aims to predict
- `frame_2`: The last (ending) frame

The system converts these triplets into TFRecord format with a consistent feature map:

```
feature_map {
    'frame_0/encoded': tf.io.FixedLenFeature((), tf.string, default_value=''),
    'frame_0/format': tf.io.FixedLenFeature((), tf.string, default_value='jpg'),
    'frame_0/height': tf.io.FixedLenFeature((), tf.int64, default_value=0),
    'frame_0/width': tf.io.FixedLenFeature((), tf.int64, default_value=0),
    'frame_1/encoded': tf.io.FixedLenFeature((), tf.string, default_value=''),
    'frame_1/format': tf.io.FixedLenFeature((), tf.string, default_value='jpg'),
    'frame_1/height': tf.io.FixedLenFeature((), tf.int64, default_value=0),
    'frame_1/width': tf.io.FixedLenFeature((), tf.int64, default_value=0),
    'frame_2/encoded': tf.io.FixedLenFeature((), tf.string, default_value=''),
    'frame_2/format': tf.io.FixedLenFeature((), tf.string, default_value='jpg'),
    'frame_2/height': tf.io.FixedLenFeature((), tf.int64, default_value=0),
    'frame_2/width': tf.io.FixedLenFeature((), tf.int64, default_value=0),
    'path': tf.io.FixedLenFeature((), tf.string, default_value=''),
}
```

Sources: [datasets/create_vimeo90K_tfrecord.py:50-79](), [datasets/create_middlebury_tfrecord.py:33-62](), [datasets/create_ucf101_tfrecord.py:24-53](), [datasets/create_xiph_tfrecord.py:31-60]()

### Dataset Processing Flow

```mermaid
flowchart LR
    A["Raw Dataset Files"] --> B["TFRecord Creation Scripts"]
    B --> C["TFRecord Files"]
    C --> D["Training Pipeline"]
    C --> E["Evaluation Pipeline"]
    
    subgraph "Dataset Creation Scripts"
        F["create_vimeo90K_tfrecord.py"]
        G["create_middlebury_tfrecord.py"]
        H["create_ucf101_tfrecord.py"]
        I["create_xiph_tfrecord.py"]
    end
    
    subgraph "TFRecord Structure"
        J["Frame Triplets"]
        K["Image Metadata"]
        L["Path Information"]
    end
    
    B --- F
    B --- G
    B --- H
    B --- I
    C --- J
    C --- K
    C --- L
```

Sources: [datasets/create_vimeo90K_tfrecord.py](), [datasets/create_middlebury_tfrecord.py](), [datasets/create_ucf101_tfrecord.py](), [datasets/create_xiph_tfrecord.py]()

## Vimeo-90K Dataset

Vimeo-90K is the primary dataset used for training the FILM system. It is a large-scale dataset built from 5,846 videos downloaded from vimeo.com.

### Dataset Characteristics
- 89,000 video clips cropped to a fixed spatial size of 448×256
- 73,171 frame triplets for interpolation tasks
- Pre-split into training (51,313 triplets) and testing (3,782 triplets) sets

### Directory Structure
```
vimeo_dataset/
└── sequences/
    ├── 00001/
    │   ├── 0389/
    │   │   ├── im1.png (frame_0)
    │   │   ├── im2.png (frame_1)
    │   │   └── im3.png (frame_2)
    │   └── ...
    ├── 00002/
    └── ...
```

### Download Links
- Test set: http://data.csail.mit.edu/tofu/testset/vimeo_interp_test.zip
- Complete set (train+test): http://data.csail.mit.edu/tofu/dataset/vimeo_triplet.zip

Sources: [datasets/create_vimeo90K_tfrecord.py:15-45](), [README.md:133]()

## Middlebury-Other Dataset

The Middlebury-Other dataset is used for evaluation of frame interpolation models. It contains a set of frame triplets with golden intermediate frames.

### Dataset Characteristics
- 12 frame triplets with ground truth middle frames
- Folder names: Beanbags, Dimetrodon, DogDance, Grove2, Grove3, Hydrangea, MiniCooper, RubberWhale, Urban2, Urban3, Venus, Walking

### Directory Structure
```
middlebury_other_dataset/
├── other-data/
│   ├── Beanbags/
│   │   ├── frame10.png (frame_0)
│   │   └── frame11.png (frame_2)
│   ├── Dimetrodon/
│   └── ...
└── other-gt-interp/
    ├── Beanbags/
    │   └── frame10i11.png (frame_1)
    ├── Dimetrodon/
    └── ...
```

### Download Link
- https://vision.middlebury.edu/flow/data

Sources: [datasets/create_middlebury_tfrecord.py:15-29](), [README.md:134]()

## UCF101 Dataset

The UCF101 dataset is another evaluation benchmark for frame interpolation.

### Dataset Characteristics
- Contains 379 frame triplets
- Each triplet has a ground truth intermediate frame
- Originally developed for the SuperSloMo project

### Directory Structure
```
UCF101_results/
└── ucf101_interp_ours/
    ├── 1/
    │   ├── frame_00.png (frame_0)
    │   ├── frame_01_gt.png (frame_1)
    │   └── frame_02.png (frame_2)
    ├── 2/
    └── ...
```

### Download Link
- https://people.cs.umass.edu/~hzjiang/projects/superslomo/UCF101_results.zip

Sources: [datasets/create_ucf101_tfrecord.py:15-22](), [README.md:135]()

## Xiph Dataset

The Xiph dataset is used for evaluating interpolation performance on high-resolution video content.

### Dataset Characteristics
- 8 high-quality 4K video clips selected for their significant motion content
- First 100 frames extracted from each clip
- Two variants:
  - Xiph-2K: Frames downsized from 4K to 2K
  - Xiph-4K: 2K center crop from the 4K frames
- Used for interpolating even frames from odd frames

### Dataset Creation Parameters
- `scale_factor`: Controls downsizing (default=2 for Xiph-2K)
- `center_crop_factor`: Controls center cropping (default=1 for Xiph-2K)

### Directory Structure
Frames are organized as a flat list of images in the input directory.

### Download Link
- https://media.xiph.org/video/derf/

Sources: [datasets/create_xiph_tfrecord.py:15-26](), [README.md:136]()

## TFRecord Creation Process

All datasets are converted to TFRecord format for efficient processing during training and evaluation. Each dataset has a dedicated script for this conversion.

### Dataset to TFRecord Conversion

```mermaid
flowchart TB
    A["Raw Dataset Files"] --> B["ExampleGenerator"]
    B --> C["TFRecord Files"]
    
    subgraph "Input Paths"
        D["Frame 0 Path"]
        E["Frame 1 Path"]
        F["Frame 2 Path"]
    end
    
    subgraph "Processing"
        G["Read Images"]
        H["Extract Metadata"]
        I["Create tf.train.Example"]
    end
    
    D --> G
    E --> G
    F --> G
    G --> H
    H --> I
    I --> B
    
    subgraph "Dataset-Specific Scripts"
        J["create_vimeo90K_tfrecord.py"]
        K["create_middlebury_tfrecord.py"]
        L["create_ucf101_tfrecord.py"]
        M["create_xiph_tfrecord.py"]
    end
    
    J --> |"Uses"| B
    K --> |"Uses"| B
    L --> |"Uses"| B
    M --> |"Uses"| B
```

Sources: [datasets/create_vimeo90K_tfrecord.py:143-164](), [datasets/create_middlebury_tfrecord.py:149-162](), [datasets/create_ucf101_tfrecord.py:123-135](), [datasets/create_xiph_tfrecord.py:130-143]()

### Example Usage Commands

#### Vimeo-90K
```
python3 -m datasets.create_vimeo90K_tfrecord \
  --input_dir=/path/to/raw_vimeo_dataset/sequences \
  --input_triplet_list_filepath=/path/to/raw_vimeo_dataset/tri_{test|train}list.txt \
  --output_tfrecord_filepath=/path/to/output/vimeo \
  --num_shards=200  # Use 3 for test set, 200 for train set
```

#### Middlebury-Other
```
python3 -m datasets.create_middlebury_tfrecord \
  --input_dir=/path/to/middlebury-other \
  --output_tfrecord_filepath=/path/to/output/middlebury \
  --num_shards=3
```

#### UCF101
```
python3 -m datasets.create_ucf101_tfrecord \
  --input_dir=/path/to/UCF101_results/ucf101_interp_ours \
  --output_tfrecord_filepath=/path/to/output/ucf101 \
  --num_shards=2
```

#### Xiph
```
python3 -m datasets.create_xiph_tfrecord \
  --input_dir=/path/to/xiph/clips \
  --scale_factor=2  # For Xiph-2K
  --center_crop_factor=1  # For Xiph-2K
  --output_tfrecord_filepath=/path/to/output/xiph \
  --num_shards=2
```

Sources: [datasets/create_vimeo90K_tfrecord.py:82-85](), [datasets/create_middlebury_tfrecord.py:65-67](), [datasets/create_ucf101_tfrecord.py:56-58](), [datasets/create_xiph_tfrecord.py:63-67]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive information about training the FILM (Frame Interpolation for Large Motion) neural network model from scratch. It covers the training pipeline, configuration options, required datasets, loss functions, and the process for exporting trained models.

For information about running inference with pre-trained models, see [Command-line Interfaces](#3). For dataset preparation, refer to [Dataset Processing](#5).

## Training Overview

The FILM model can be trained using the official training script with various configuration options. Training requires frame triplets organized in TFRecord format and can be run with different loss functions depending on the desired characteristics of the output model.

Sources: [README.md:162-195]()

## Training Pipeline

The training pipeline for the FILM model involves several components, from dataset preparation to model checkpointing and evaluation.

```mermaid
flowchart TD
    A["Raw Frame Triplets"] --> B["TFRecord Creation"]
    B --> C["TFRecord Files"]
    
    C --> D["Data Loader"]
    D --> E["Data Augmentation"]
    E --> F["Model Training Loop"]
    
    G["Model Configuration (Gin)"] --> F
    H["Loss Function"] --> F
    
    F --> I["Model Checkpoints"]
    F --> J["TensorBoard Metrics"]
    I --> K["SavedModel Export"]
    
    subgraph "Training Infrastructure"
        D
        E
        F
        J
    end
    
    subgraph "Configuration"
        G
        H
    end
    
    subgraph "Output Artifacts"
        I
        K
    end
```

Sources: [README.md:162-195]()

## Dataset Preparation

Before training, you need to prepare your datasets in TFRecord format. The repository provides scripts for converting common benchmark datasets to the required format.

### TFRecord Creation

The FILM model training requires frame triplets (three consecutive frames) stored in TFRecord format. The repository includes scripts for creating these records from various datasets:

```mermaid
flowchart LR
    A["Raw Dataset Images"] --> B["TFRecord Creation Scripts"]
    B --> C["TFRecord Files"]
    
    subgraph "Creation Scripts"
        D["create_vimeo90K_tfrecord"]
        E["create_middlebury_tfrecord"]
        F["create_ucf101_tfrecord"]
        G["create_xiph_tfrecord"]
    end
    
    B --- D
    B --- E
    B --- F
    B --- G
```

Example command to create a TFRecord from the Middlebury dataset:

```bash
python3 -m datasets.create_middlebury_tfrecord \
  --input_dir=<root folder of middlebury-other> \
  --output_tfrecord_filepath=<output tfrecord filepath> \
  --num_shards=3
```

Sources: [README.md:127-160]()

## Configuration Options

FILM training is configured using Gin configuration files. The repository provides three main configuration files based on different loss functions.

| Configuration File | Loss Function | Description |
|--------------------|--------------|-------------|
| film_net-L1.gin | L1 Loss | Simple pixel-wise L1 loss |
| film_net-VGG.gin | VGG Loss | Perceptual loss using VGG network features |
| film_net-Style.gin | Style Loss | Combined perceptual and style transfer losses |

Sources: [README.md:162-176]()

## Training Command

To start training a FILM model, use the following command:

```bash
python3 -m training.train \
   --gin_config training/config/<config filename>.gin \
   --base_folder <base folder for all training runs> \
   --label <descriptive label for the run>
```

By default, the training utilizes all available GPUs. To train on CPU or for debugging purposes, add the `--mode cpu` flag.

Sources: [README.md:177-184]()

## Training Output Structure

After training completes, the following folder structure is created:

```
<base_folder>/
├── <label>/
│   ├── config.gin
│   ├── eval/
│   ├── train/
│   ├── saved_model/
```

Where:
- `config.gin` is the saved configuration
- `eval/` contains evaluation metrics
- `train/` contains training checkpoints and logs
- `saved_model/` contains the exported TensorFlow SavedModel

Sources: [README.md:185-195]()

## Loss Functions

The FILM model can be trained with different loss functions, each providing different characteristics in the resulting model.

```mermaid
flowchart TD
    A["FILM Training"] --> B["Loss Functions"]
    
    B --> C["L1 Loss"]
    B --> D["VGG Loss"]
    B --> E["Style Loss"]
    
    C --> F["film_net-L1.gin"]
    D --> G["film_net-VGG.gin"]
    E --> H["film_net-Style.gin"]
    
    subgraph "Loss Characteristics"
        I["Pixel Accuracy"]
        J["Perceptual Quality"]
        K["Style Preservation"]
    end
    
    C --> I
    D --> J
    E --> K
    E --> J
```

### Loss Function Characteristics

| Loss Function | Strengths | Use Case |
|---------------|-----------|----------|
| L1 Loss | Better pixel-wise accuracy, lower perceptual quality | When absolute pixel accuracy is critical |
| VGG Loss | Better perceptual quality, may sacrifice some pixel accuracy | General purpose interpolation with good visual quality |
| Style Loss | Best perceptual quality, preserves style elements | High-quality visual results, especially for artistic content |

Sources: [README.md:162-176]()

## Building a SavedModel

Once training is complete, you can build a SavedModel for inference. A SavedModel is automatically created at the end of training, but you can also manually create one from checkpoints using:

```bash
python3 -m training.build_saved_model_cli \
   --base_folder <base folder of training sessions> \
   --label <the name of the run>
```

The SavedModel will be saved at `<base_folder>/<label>/saved_model`.

Sources: [README.md:197-210]()

## Training on Custom Datasets

To train on your own dataset:

1. Organize your data as frame triplets (3 consecutive frames)
2. Create a TFRecord conversion script similar to the existing ones
3. Convert your data to TFRecord format
4. Update the Gin configuration file to point to your TFRecord
5. Run the training command with your configuration

The frame triplets should be in the correct order and represent consecutive frames from a video sequence.

Sources: [README.md:127-160]()

## Advanced Configuration

The training script uses Gin configuration for detailed model settings. These configurations control model architecture, training hyperparameters, and data processing.

Key configuration parameters include:

- Learning rate and schedule
- Batch size
- Network architecture details
- Data augmentation options
- Loss function weights and parameters

To customize these settings, create a copy of one of the existing configuration files and modify the parameters as needed.

Sources: [README.md:162-176]()

## Hardware Requirements

Training the FILM model requires substantial computational resources:

- NVIDIA GPU with at least 16GB VRAM recommended
- CUDA 11.2.1 and cuDNN 8.1.0 
- At least 32GB system RAM

For faster training, multiple GPUs can be utilized as the training script automatically uses all available GPUs.

Sources: [README.md:40-50]()

## Training Progress Monitoring

During training, progress can be monitored using TensorBoard:

```bash
tensorboard --logdir=<base_folder>/<label>
```

This provides visualization of:
- Training and validation loss
- Image samples
- Model metrics
- Learning rate schedule

Sources: [README.md:185-195]()

## Evaluation During Training

The training script periodically evaluates the model on a validation set. These metrics are saved in the `eval/` directory and can be visualized in TensorBoard.

For full benchmark evaluation after training, see [Evaluation](#7).

Sources: [README.md:185-195](), [README.md:211-236]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/config/middlebury.gin](eval/config/middlebury.gin)
- [eval/config/ucf101.gin](eval/config/ucf101.gin)
- [eval/config/vimeo_90K.gin](eval/config/vimeo_90K.gin)

</details>



The Evaluation subsystem in the FILM (Frame Interpolation for Large Motion) framework provides tools and metrics to assess the performance of frame interpolation models on standard benchmark datasets. This document describes how to evaluate trained models, the metrics used, supported benchmark datasets, and the evaluation workflow.

For information about model training, see [Model Training](#6).

## Evaluation Metrics

FILM uses four standard image quality metrics to evaluate the performance of interpolated frames:

| Metric | Description |
|--------|-------------|
| L1 | Mean Absolute Error - measures absolute pixel-wise differences |
| L2 | Mean Squared Error - measures squared pixel-wise differences |
| SSIM | Structural Similarity Index - measures structural similarity between images |
| PSNR | Peak Signal-to-Noise Ratio - measures peak signal-to-noise ratio in decibels |

These metrics compare the generated intermediate frame with a ground truth frame, with higher SSIM and PSNR values indicating better quality interpolation.

Sources: [eval/config/middlebury.gin:17](), [eval/config/ucf101.gin:17](), [eval/config/vimeo_90K.gin:17]()

## Benchmark Datasets

FILM supports evaluation on several common benchmark datasets for frame interpolation:

| Dataset | Description | TFRecord Format |
|---------|-------------|-----------------|
| Vimeo-90K | Large dataset with 90,000 video clips | vimeo_interp_test.tfrecord@3 |
| Middlebury-Other | Widely used benchmark for optical flow | middlebury_other.tfrecord@3 |
| UCF101 | Action recognition dataset also used for frame interpolation | UCF101_interp_test.tfrecord@2 |
| Xiph | High-resolution (2K and 4K) dataset for testing | Configured in xiph_2K.gin and xiph_4K.gin |

Sources: [README.md:130-136](), [eval/config/middlebury.gin:18](), [eval/config/ucf101.gin:18](), [eval/config/vimeo_90K.gin:18]()

## Evaluation System Architecture

Diagram: Evaluation System Architecture

```mermaid
graph TD
    FILMModel["FILM Neural Network"] --> EvalSystem["Evaluation System"]
    BenchmarkData["Benchmark Datasets"] --> EvalSystem
    
    EvalSystem --> EvalCLI["eval.eval_cli"]
    
    subgraph "Metrics Calculation"
        L1["L1 Metric"]
        L2["L2 Metric"]
        SSIM["SSIM Metric"]
        PSNR["PSNR Metric"]
    end
    
    EvalCLI --> L1
    EvalCLI --> L2
    EvalCLI --> SSIM
    EvalCLI --> PSNR
    
    subgraph "Benchmark TFRecords"
        Vimeo["Vimeo-90K"]
        Middlebury["Middlebury-Other"]
        UCF101["UCF101"]
        Xiph["Xiph 2K/4K"]
    end
    
    BenchmarkData --> Vimeo
    BenchmarkData --> Middlebury
    BenchmarkData --> UCF101
    BenchmarkData --> Xiph
    
    L1 --> Results["Evaluation Results"]
    L2 --> Results
    SSIM --> Results
    PSNR --> Results
```

Sources: [README.md:214-236](), [eval/config/middlebury.gin](), [eval/config/ucf101.gin](), [eval/config/vimeo_90K.gin]()

## Evaluation Command-Line Interface

The main entry point for evaluation is the `eval.eval_cli` script, which takes a Gin configuration file specifying the evaluation dataset and the path to the model to be evaluated.

Basic usage:

```bash
python3 -m eval.eval_cli \
   --gin_config eval/config/<eval_dataset>.gin \
   --model_path <path_to_saved_model>
```

Where:
- `<eval_dataset>.gin` is one of the configuration files in `eval/config/` directory
- `<path_to_saved_model>` is the path to the SavedModel to evaluate

Sources: [README.md:228-236]()

## Configuration Files

Evaluation is configured using Gin configuration files located in the `eval/config/` directory:

| Configuration File | Dataset | Purpose |
|--------------------|---------|---------|
| middlebury.gin | Middlebury-Other | Evaluates on Middlebury benchmark |
| ucf101.gin | UCF101 | Evaluates on UCF101 benchmark |
| vimeo_90K.gin | Vimeo-90K | Evaluates on Vimeo-90K benchmark |
| xiph_2K.gin | Xiph 2K | Evaluates on 2K resolution Xiph benchmark |
| xiph_4K.gin | Xiph 4K | Evaluates on 4K resolution Xiph benchmark |

Each configuration file specifies:
- The experiment name (e.g., `experiment.name = 'middlebury'`)
- The maximum number of examples to evaluate (`evaluation.max_examples = -1` for all examples)
- The metrics to compute (`evaluation.metrics = ['l1', 'l2', 'ssim', 'psnr']`)
- The TFRecord file containing the evaluation data

Sources: [README.md:214-225](), [eval/config/middlebury.gin:15-18](), [eval/config/ucf101.gin:15-18](), [eval/config/vimeo_90K.gin:15-18]()

## Evaluation Data Flow

Diagram: Evaluation Data Flow

```mermaid
flowchart TD
    TFRecord["TFRecord Dataset"] --> FrameTriplet["Frame Triplet"]
    FrameTriplet --> Frame1["frame_1"]
    FrameTriplet --> GroundTruth["frame_2 (Ground Truth)"]
    FrameTriplet --> Frame3["frame_3"]
    
    Frame1 --> FILMModel["FILM Model"]
    Frame3 --> FILMModel
    FILMModel --> PredictedFrame["Predicted Intermediate Frame"]
    
    PredictedFrame --> MetricsCalculation["Metrics Calculation"]
    GroundTruth --> MetricsCalculation
    
    MetricsCalculation --> L1["L1 Score"]
    MetricsCalculation --> L2["L2 Score"]
    MetricsCalculation --> SSIM["SSIM Score"]
    MetricsCalculation --> PSNR["PSNR Score"]
    
    L1 --> AggregatedResults["Aggregated Results"]
    L2 --> AggregatedResults
    SSIM --> AggregatedResults
    PSNR --> AggregatedResults
```

Sources: [README.md:130-147](), [README.md:228-236]()

## Evaluation Workflow

Diagram: Complete Evaluation Process

```mermaid
sequenceDiagram
    participant User
    participant EvalCLI as "eval.eval_cli"
    participant GinConfig as "Gin Configuration"
    participant FILMModel as "FILM SavedModel"
    participant TFRecordDataset as "TFRecord Dataset"
    participant MetricsCalculator as "Metrics Calculator"
    
    User->>EvalCLI: Run with gin config & model path
    EvalCLI->>GinConfig: Load configuration
    GinConfig->>EvalCLI: Return dataset path & metrics
    EvalCLI->>FILMModel: Load pre-trained model
    EvalCLI->>TFRecordDataset: Load test examples
    
    loop For each test example
        EvalCLI->>TFRecordDataset: Get next example
        TFRecordDataset->>EvalCLI: Return frame triplet
        Note over EvalCLI: Extract frame_1, frame_2 (gt), frame_3
        EvalCLI->>FILMModel: Generate interpolated frame from frame_1 & frame_3
        FILMModel->>EvalCLI: Return predicted frame
        EvalCLI->>MetricsCalculator: Compare predicted frame with ground truth
        MetricsCalculator->>EvalCLI: Return L1, L2, SSIM, PSNR values
        EvalCLI->>EvalCLI: Accumulate metrics
    end
    
    EvalCLI->>User: Report average L1, L2, SSIM, PSNR across dataset
```

Sources: [README.md:228-236]()

## Running an Evaluation

To evaluate a model on a benchmark dataset, follow these steps:

1. Ensure you have the pre-trained model in SavedModel format
2. Choose the appropriate evaluation configuration file for your target benchmark
3. Run the evaluation command:

```bash
python3 -m eval.eval_cli \
   --gin_config eval/config/vimeo_90K.gin \
   --model_path <pretrained_models>/film_net/L1/saved_model
```

The script processes all examples in the dataset, computing the specified metrics for each example, and then outputs the average scores.

Sources: [README.md:228-236]()

## Creating Benchmark TFRecords

Before evaluation, benchmark datasets need to be converted to TFRecord format. The repository provides dedicated scripts to create TFRecords for each benchmark dataset:

```bash
python3 -m datasets.create_middlebury_tfrecord \
  --input_dir=<root folder of middlebury-other> \
  --output_tfrecord_filepath=<output tfrecord filepath> \
  --num_shards=3
```

Similar scripts exist for other datasets:
- `datasets.create_vimeo90K_tfrecord`
- `datasets.create_ucf101_tfrecord`
- `datasets.create_xiph_tfrecord`

Each TFRecord contains frame triplets (frame_1, frame_2, frame_3) where frame_2 is the ground truth intermediate frame.

Sources: [README.md:147-160]()

## Example Results

Below are sample evaluation results for FILM models on benchmark datasets:

| Model | Dataset | PSNR | SSIM |
|-------|---------|------|------|
| FILM-L1 | Vimeo-90K | 35.18 | 0.9779 |
| FILM-VGG | Vimeo-90K | 35.31 | 0.9785 |
| FILM-Style | Vimeo-90K | 34.98 | 0.9777 |

Note: Actual results may vary based on model training parameters and dataset preprocessing.

Sources: [README.md:234-236]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides information for developers who want to contribute to the FILM (Frame Interpolation for Large Motion) project. It covers development environment setup, codebase organization, contribution guidelines, and development workflows.

For information about using the FILM system, see [Overview](#1) and [Command-line Interfaces](#3). For details on how to train your own models, see [Model Training](#6).

## Development Environment Setup

To set up a development environment for working with the FILM codebase:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/google-research/frame-interpolation.git
   cd frame-interpolation
   ```

2. **Install Dependencies**:
   Follow the installation instructions in [Installation](#1.1) to set up the required dependencies.

3. **Set Up Your Environment**:
   It's recommended to use a virtual environment for development:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -e .  # Install in development mode
   ```

Sources: [CONTRIBUTING.md]()

## Codebase Organization

The FILM codebase is organized into several key modules and directories:

### Directory Structure

```mermaid
graph TD
    A["frame-interpolation"] --> B["frame_interpolation"]
    A --> C["eval"]
    A --> D["training"]
    A --> E["datasets"]
    
    B --> F["models.py"]
    B --> G["eval.py"]
    B --> H["train_utils.py"]
    B --> I["util.py"]
    
    C --> J["interpolator_test.py"]
    C --> K["interpolator_cli.py"]
    C --> L["eval_cli.py"]
    
    D --> M["train.py"]
    D --> N["build_saved_model_cli.py"]
    
    E --> O["create_vimeo90k_tfrecord.py"]
    E --> P["create_middlebury_tfrecord.py"]
    E --> Q["create_ucf101_tfrecord.py"]
    E --> R["create_xiph_tfrecord.py"]
```

The main directories and their purposes:

| Directory | Purpose |
|-----------|---------|
| `frame_interpolation/` | Core implementation of the FILM neural network model and utility functions |
| `eval/` | Command-line tools for running inference and evaluating model performance |
| `training/` | Scripts for training models and building saved model files |
| `datasets/` | Scripts for creating TFRecord files from various datasets |

Sources: Repository structure

## Contribution Process

### Contribution Workflow

The following diagram illustrates the typical workflow for contributing to the FILM project:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit Pull Request"]
    F --> G["Code Review"]
    G --> H["Address Feedback"]
    H --> I["Merge"]
```

### Steps to Contribute

1. **Fork and Clone the Repository**:
   Fork the project on GitHub and clone your fork locally.

2. **Create a Branch**:
   Create a new branch for your changes with a descriptive name.

3. **Make Changes**:
   Implement your changes, following the project's coding standards.

4. **Test Your Changes**:
   Run the tests to ensure your changes don't break existing functionality.

5. **Submit a Pull Request**:
   Push your changes to your fork and create a pull request to the main repository.

6. **Code Review**:
   All submissions, including those by project members, require review through GitHub pull requests.

7. **Address Feedback**:
   Make any necessary changes requested during the review process.

8. **Merge**:
   Once approved, your changes will be merged into the main codebase.

Sources: [CONTRIBUTING.md:19-24]()

## Legal Requirements

### Contributor License Agreement

Contributions to this project must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

To sign the CLA:
1. Visit https://cla.developers.google.com/
2. Sign the agreement using your GitHub account

You generally only need to submit a CLA once, so if you've already submitted one for another Google project, you probably don't need to do it again.

### License

The FILM project is licensed under the Apache License, Version 2.0. All contributions must be compatible with this license.

Sources: [CONTRIBUTING.md:6-17](), [LICENSE]()

## Development Activities

### Development to Code Mapping

This diagram maps common development activities to specific code files:

```mermaid
graph TD
    subgraph "Development Activities"
        A["Model Architecture Development"]
        B["CLI Development"]
        C["Dataset Processing"]
        D["Training Pipeline"]
        E["Evaluation"]
    end
    
    subgraph "Code Components"
        F["frame_interpolation/models.py"]
        G["frame_interpolation/eval.py"]
        H["frame_interpolation/train_utils.py"]
        I["eval/interpolator_cli.py"]
        J["eval/interpolator_test.py"]
        K["training/train.py"]
        L["datasets/*.py"]
        M["eval/eval_cli.py"]
    end
    
    A --> F
    B --> I
    B --> J
    C --> L
    D --> K
    D --> H
    E --> G
    E --> M
```

### Common Development Tasks

#### Adding or Modifying Model Features

1. Examine the existing model architecture in `frame_interpolation/models.py`
2. Make your changes to the model architecture or feature extraction pipeline
3. Update tests to verify your changes
4. Train and evaluate your modified model

#### Improving the Command-Line Interfaces

1. Study the existing CLI implementations in the `eval/` directory
2. Modify the relevant CLI file (e.g., `interpolator_cli.py`)
3. Add tests for the new functionality
4. Update documentation to reflect the changes

#### Adding Support for a New Dataset

1. Create a new script in the `datasets/` directory following the pattern of existing dataset scripts
2. Implement the necessary preprocessing and TFRecord creation logic
3. Test the dataset creation process
4. Update training code if necessary to support the new dataset format

Sources: Repository structure

## Testing

The FILM project uses TensorFlow's testing framework. Tests are essential for ensuring the stability and correctness of the codebase.

### Running Tests

To run tests for a specific module:

```bash
python -m frame_interpolation.models_test
```

### Writing Tests

When adding new functionality:

- Create test files named with the suffix `_test.py`
- Use TensorFlow's `tf.test.TestCase` as the base class
- Test both normal operation and edge cases
- Ensure tests are deterministic and don't depend on specific hardware

Sources: Repository structure

## Model Development Workflow

The following diagram illustrates the workflow for developing and improving the FILM model:

```mermaid
flowchart TD
    A["Modify Model Architecture"] --> B["Update Tests"]
    B --> C["Run Local Tests"]
    C --> D["Small-scale Training"]
    D --> E["Evaluate Performance"]
    E --> F["Fine-tune Parameters"]
    F --> G["Full-scale Training"]
    G --> H["Comprehensive Evaluation"]
    H --> I["Create Saved Model"]
    I --> J["Submit PR"]
    
    C -- "Tests Fail" --> A
    E -- "Performance Issues" --> A
```

This diagram shows the iterative process of developing, testing, and refining changes to the FILM model architecture or training process.

Sources: Repository structure

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). Contributors are expected to adhere to these guidelines when participating in the project.

Sources: [CONTRIBUTING.md:26-29]()

## Development Best Practices

### Code Style

- Follow the Google Python Style Guide
- Use meaningful variable and function names
- Add comments for complex algorithms or non-obvious code
- Keep functions focused on a single responsibility

### Documentation

- Document all public functions, classes, and methods
- Update relevant documentation when making changes to functionality
- Add diagrams or visual aids when explaining complex systems

### Version Control

- Make atomic commits (one logical change per commit)
- Write clear commit messages that explain the change
- Reference issue numbers in commit messages when applicable

Sources: General best practices for open-source development