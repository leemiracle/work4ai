# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.gitignore](.gitignore)
- [Dockerfile.cpu](Dockerfile.cpu)
- [Dockerfile.gpu](Dockerfile.gpu)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [config/.keep](config/.keep)
- [faceswap.py](faceswap.py)
- [lib/utils.py](lib/utils.py)
- [scripts/convert.py](scripts/convert.py)
- [scripts/extract.py](scripts/extract.py)
- [scripts/fsmedia.py](scripts/fsmedia.py)
- [setup.py](setup.py)
- [tools.py](tools.py)

</details>



This document provides an introduction to the FaceSwap repository, explaining its purpose, architecture, and core components. FaceSwap is an open-source tool that utilizes deep learning to recognize and swap faces in pictures and videos.

## Purpose and Main Components

FaceSwap provides a complete pipeline for face swapping, organized around three main processes:

1. **Extract**: Detects faces in source media, aligns them, and saves them as individual images
2. **Train**: Uses the extracted faces to train a model that can transform faces from one identity to another
3. **Convert**: Applies the trained model to swap faces in target media

The system features a modular plugin architecture that allows users to choose different implementations for face detection, alignment, masking, and model architectures. FaceSwap supports multiple backends (CPU, NVIDIA/CUDA, DirectML, ROCm, Apple Silicon) and provides both command-line and graphical user interfaces.

### High-Level System Architecture

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        GUI["Graphical User Interface"]
    end
    
    subgraph "Core Process Flow"
        EXTRACT["Extract Process"]
        TRAIN["Train Process"]
        CONVERT["Convert Process"]
    end
    
    subgraph "Plugin System"
        EXTRACT_PLUGINS["Extraction Plugins
        (Detector, Aligner, Masker)"]
        MODEL_PLUGINS["Model Plugins
        (Architecture Implementations)"]
        TRAINER_PLUGINS["Trainer Plugins"]
        CONVERT_PLUGINS["Convert Plugins
        (Color, Mask, Writer)"]
    end
    
    subgraph "Data Storage"
        ALIGNMENTS["Alignments (.fsa files)"]
        FACES["Extracted Faces"]
        MODELS["Trained Models"]
    end
    
    CLI --> EXTRACT
    CLI --> TRAIN
    CLI --> CONVERT
    GUI --> EXTRACT
    GUI --> TRAIN
    GUI --> CONVERT
    
    EXTRACT --> EXTRACT_PLUGINS
    EXTRACT --> ALIGNMENTS
    EXTRACT --> FACES
    
    TRAIN --> TRAINER_PLUGINS
    TRAIN --> MODEL_PLUGINS
    TRAIN --> FACES
    TRAIN --> MODELS
    
    CONVERT --> CONVERT_PLUGINS
    CONVERT --> ALIGNMENTS
    CONVERT --> MODELS
```

Sources: [faceswap.py:34-54](), [README.md:84-102]()

## Extract-Train-Convert Pipeline

The face swapping process follows a sequential three-stage pipeline:

### Extract Pipeline

The extraction process ([scripts/extract.py]()) is responsible for:
1. Detecting faces in source media (images or videos)
2. Aligning faces to a standard position
3. Creating masks for the detected faces
4. Saving faces as individual images
5. Storing metadata in an alignments file (.fsa)

This process uses plugins for face detection (e.g., MTCNN, S3FD), alignment (e.g., FAN), and masking (e.g., Components, Extended).

### Training Pipeline

The training process takes the extracted faces and trains a neural network model to transform faces from one identity to another. The model learns to encode facial features, transform them, and decode them back into realistic faces.

### Convert Pipeline

The conversion process ([scripts/convert.py]()) applies the trained model to swap faces in target media:
1. Locates faces in source media using the alignments file
2. Transforms these faces using the trained model
3. Blends the transformed faces back into the original frames
4. Writes the result to the output destination

### Extract-Train-Convert Data Flow

```mermaid
flowchart LR
    subgraph "Media Input"
        Video["Video Files"]
        Images["Image Files"]
    end
    
    subgraph "Extract"
        Detector["Face Detector
        (MTCNN, S3FD, CV2-DNN)"]
        Aligner["Face Aligner
        (FAN, CV2-DNN)"]
        Masker["Face Masker
        (Components, Extended)"]
    end
    
    subgraph "Train"
        ModelLoader["Model Loader"]
        TrainerLoader["Trainer Loader"]
        ModelBase["Model Architecture
        (Original, DFL-SAE, Phaze-A)"]
        TrainerBase["Training Process"]
        Loss["Loss Functions"]
    end
    
    subgraph "Convert"
        Predictor["Face Predictor"]
        Converter["Face Converter"]
        Writer["Output Writer
        (FFMPEG, OpenCV, Pillow)"]
    end
    
    Video --> Detector
    Images --> Detector
    Detector --> Aligner
    Aligner --> Masker
    
    Masker --> |"Alignments File (.fsa)"| AlignmentData["Alignment Data"]
    Masker --> |"Extracted Faces"| ExtractedFaces["Face Images"]
    
    ExtractedFaces --> ModelLoader
    ModelLoader --> TrainerLoader
    TrainerLoader --> TrainerBase
    TrainerBase --> |"Uses"| ModelBase
    ModelBase --> |"Configures"| Loss
    TrainerBase --> |"Saves"| TrainedModel["Trained Model"]
    
    Video --> |"Original Media"| Converter
    Images --> |"Original Media"| Converter
    AlignmentData --> Predictor
    TrainedModel --> Predictor
    Predictor --> Converter
    Converter --> Writer
    Writer --> Output["Output Media"]
```

Sources: [scripts/extract.py:30-60](), [scripts/convert.py:65-100](), [USAGE.md:36-57]()

## Plugin System

FaceSwap uses a plugin system to provide modularity and extensibility. Each stage of the pipeline can use different implementations of key components, selected by the user.

### Plugin Categories

- **Extraction Plugins**:
  - Detector: Algorithms for detecting faces (MTCNN, S3FD, CV2-DNN)
  - Aligner: Methods for alignment of detected faces (FAN, CV2-DNN)
  - Masker: Approaches for creating face masks (Components, Extended)

- **Training Plugins**:
  - Model Architectures: Neural network designs (Original, DFL-SAE, Phaze-A)
  - Trainer: Different training strategies and configurations

- **Convert Plugins**:
  - Color Adjustment: Matching colors between faces
  - Mask Refinement: Improving face blending
  - Writer: Output formats and methods (FFMPEG, OpenCV, Pillow)

### Plugin System Architecture

```mermaid
classDiagram
    class PluginLoader {
        +get_detector(plugin_name)
        +get_aligner(plugin_name)
        +get_masker(plugin_name)
        +get_model(plugin_name)
        +get_converter(plugin_name)
    }
    
    class Extractor {
        +_base_class
        +process()
        +init_model()
        +predict()
        +process_output()
    }
    
    class DetectorBase {
        +_to_detected_face()
        +_rotate_batch()
    }
    
    class AlignerBase {
        +get_pts_from_predict()
    }
    
    class MaskerBase {
        +build_mask()
    }
    
    class ModelBase {
        +build_model()
        +config
        +io
        +iterations
    }
    
    class TrainerBase {
        +train_one_step()
        +clear_tensorboard()
        +_samples
        +_timelapse
    }
    
    class State {
        +save()
        +iterations
        +lowest_avg_loss
    }
    
    class IO {
        +load()
        +save()
        +snapshot()
    }
    
    PluginLoader --> DetectorBase : loads
    PluginLoader --> AlignerBase : loads
    PluginLoader --> MaskerBase : loads
    PluginLoader --> ModelBase : loads
    
    Extractor <|-- DetectorBase : inherits
    Extractor <|-- AlignerBase : inherits
    Extractor <|-- MaskerBase : inherits
    
    ModelBase *-- State : contains
    ModelBase *-- IO : contains
    TrainerBase --> ModelBase : uses
```

Sources: [scripts/extract.py:61-120](), [scripts/convert.py:283-360]()

## Configuration and Setup System

FaceSwap supports multiple backends for running deep learning operations, allowing it to work on different hardware configurations.

### Backend Configuration

The system detects and configures the appropriate backend during setup:

```mermaid
flowchart TD
    Setup["setup.py"] --> BackendDetect{"Detect Backend"}
    BackendDetect --> Nvidia["NVIDIA/CUDA"]
    BackendDetect --> DirectML["DirectML (AMD/Intel on Windows)"]
    BackendDetect --> ROCm["AMD ROCm (Linux)"]
    BackendDetect --> AppleSilicon["Apple Silicon (M-series)"]
    BackendDetect --> CPU["CPU-only"]
    
    Nvidia --> ReqNvidia["requirements_nvidia.txt"]
    DirectML --> ReqDirectML["requirements_directml.txt"]
    ROCm --> ReqROCm["requirements_rocm.txt"]
    AppleSilicon --> ReqApple["requirements_apple_silicon.txt"]
    CPU --> ReqCPU["requirements_cpu.txt"]
    
    ReqBase["_requirements_base.txt"] --> ReqNvidia
    ReqBase --> ReqDirectML
    ReqBase --> ReqROCm
    ReqBase --> ReqApple
    ReqBase --> ReqCPU
    
    Setup --> EnvSetup["Environment Setup"]
    EnvSetup --> InstallDeps["Install Dependencies"]
    
    Setup --> ConfigFile[".faceswap config file"]
```

The backend configuration is stored in a `.faceswap` config file and can be determined in three ways:
1. From the `FACESWAP_BACKEND` environment variable
2. From the `.faceswap` configuration file
3. Via user input during first-time setup

Sources: [setup.py:66-144](), [lib/utils.py:35-123]()

## Core Components

### Alignments

The `Alignments` class ([scripts/fsmedia.py:59-163]()) handles storage and retrieval of face alignment data, including:
- Face locations in source media
- Facial landmarks
- Masking information
- Transformation metadata

Alignments are stored in `.fsa` files and are used by both extract and convert processes.

### Images Handling

The `Images` class ([scripts/fsmedia.py:166-346]()) manages the loading of images and video frames:
- Detects if input is video or image folder
- Loads frames from videos or individual images
- Provides consistent interface for both input types

### Convert Process Classes

The convert process comprises several key classes:
- `Convert`: Main class orchestrating the conversion process ([scripts/convert.py:65-267]())
- `DiskIO`: Handles loading/saving images and videos ([scripts/convert.py:283-722]())
- `Predict`: Applies the model to transform faces ([scripts/convert.py:725-942]())

### Extract Process Classes

The extract process includes:
- `Extract`: Main class managing the extraction workflow ([scripts/extract.py:30-180]())
- `Filter`: Handles face identity filtering when enabled ([scripts/extract.py:182-480]())
- `PipelineLoader`: Manages the loading of images into the extraction pipeline ([scripts/extract.py:483-614]())

## User Interfaces

FaceSwap provides two interfaces for user interaction:

1. **Command Line Interface (CLI)**:
   - Entry point through `faceswap.py`
   - Subcommands for extract, train, and convert operations
   - Flexible options for all operations

2. **Graphical User Interface (GUI)**:
   - Launched with `python faceswap.py gui`
   - Visual tools and previews
   - Same functionality as CLI with more user-friendly interface

CLI Examples:
```bash
# Extract faces from images
python faceswap.py extract -i /path/to/input -o /path/to/output

# Train a model
python faceswap.py train -A /path/to/face/A -B /path/to/face/B -m /path/to/model

# Convert faces in images
python faceswap.py convert -i /path/to/input -o /path/to/output -m /path/to/model
```

Sources: [faceswap.py:34-54](), [USAGE.md:49-57]()

## Summary

FaceSwap provides a comprehensive pipeline for face swapping in images and videos through its three main processes: extract, train, and convert. The modular plugin architecture allows users to customize their workflow by selecting different implementations for detection, alignment, masking, and model architectures.

The system supports various hardware configurations through its backend system, and offers both command-line and graphical interfaces to accommodate different user preferences. Advanced features such as post-processing options and support for different model architectures make FaceSwap a powerful and flexible tool for face swapping.

Sources: [README.md:27-183](), [USAGE.md:24-35]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.install/linux/faceswap_setup_x64.sh](.install/linux/faceswap_setup_x64.sh)
- [.install/macos/app.zip](.install/macos/app.zip)
- [.install/macos/faceswap_setup_macos.sh](.install/macos/faceswap_setup_macos.sh)
- [.install/windows/install.nsi](.install/windows/install.nsi)
- [Dockerfile.cpu](Dockerfile.cpu)
- [Dockerfile.gpu](Dockerfile.gpu)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [config/.keep](config/.keep)
- [docs/full/lib/gpu_stats.rst](docs/full/lib/gpu_stats.rst)
- [docs/full/tests/tools.alignments.rst](docs/full/tests/tools.alignments.rst)
- [docs/sphinx_requirements.txt](docs/sphinx_requirements.txt)
- [lib/align/updater.py](lib/align/updater.py)
- [lib/gpu_stats/rocm.py](lib/gpu_stats/rocm.py)
- [lib/training/preview_cv.py](lib/training/preview_cv.py)
- [requirements/_requirements_base.txt](requirements/_requirements_base.txt)
- [requirements/requirements_apple_silicon.txt](requirements/requirements_apple_silicon.txt)
- [requirements/requirements_cpu.txt](requirements/requirements_cpu.txt)
- [requirements/requirements_directml.txt](requirements/requirements_directml.txt)
- [requirements/requirements_nvidia.txt](requirements/requirements_nvidia.txt)
- [requirements/requirements_rocm.txt](requirements/requirements_rocm.txt)
- [setup.py](setup.py)

</details>



This document covers the installation process and initial setup for Faceswap across different operating systems, hardware configurations, and backend options. It provides instructions for various installation methods and helps you choose the appropriate configuration for your system.

For information about running Faceswap after installation, see [Core Workflows](#3).

## System Requirements

Faceswap is a computationally intensive application that uses deep learning to perform face swapping. The requirements vary based on your intended use.

### Hardware Requirements

```mermaid
graph TD
    subgraph "Hardware Requirements"
        CPU["CPU"]
        GPU["GPU"]
        RAM["RAM (8GB+ recommended)"]
    end
    
    subgraph "GPU Options"
        NVIDIA["NVIDIA GPU"]
        AMD["AMD GPU"]
        APPLE["Apple Silicon"]
    end
    
    GPU --- NVIDIA
    GPU --- AMD
    GPU --- APPLE
    
    NVIDIA --> CUDA["CUDA Compute Capability 3.5+<br>(GTX 7xx+ series)"]
    AMD --> AMDWindows["Windows: DirectX 12"]
    AMD --> AMDLinux["Linux: ROCm"]
    APPLE --> M["M-series chips (M1/M2/M3)"]
```

- **CPU**: Any modern multicore CPU will work, but training will be very slow without a GPU
- **GPU**: One of the following options:
  - **NVIDIA GPU**: Cards with CUDA Compute Capability 3.5 or higher (GTX 7xx series or newer)
  - **AMD GPU**: 
    - Windows: DirectX 12 compatible cards
    - Linux: ROCm compatible cards
  - **Apple Silicon**: M-series chips (M1, M2, M3)
- **RAM**: Minimum 8GB, 16GB+ recommended for larger models or higher resolution

### Operating System Requirements

- **Windows 10/11**: Full support for NVIDIA and AMD GPUs
- **Linux**: Ubuntu/Debian or CentOS based distributions, supporting NVIDIA and AMD GPUs
- **macOS**: 
  - Apple Silicon Macs: Native GPU acceleration
  - Intel-based Macs: Limited support

Sources: [INSTALL.md:47-81](). [README.md:78-83]()

## Installation Methods

Faceswap offers multiple installation methods to accommodate different user needs and technical expertise.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        direction TB
        A["Choose Installation Method"]
        A --> B["Automated Installer"]
        A --> C["Manual Installation"]
        A --> D["Docker Installation"]
        
        B --> B1["Windows Installer<br>.exe file"]
        B --> B2["Linux Installer<br>.sh script"]
        B --> B3["macOS Installer<br>.sh script"]
        
        C --> C1["Prerequisites:<br>- Python 3.10<br>- Conda<br>- Git"]
        C1 --> C2["Clone Repository"]
        C2 --> C3["Run setup.py"]
        
        D --> D1["CPU Docker"]
        D --> D2["NVIDIA Docker"]
    end
```

### Automated Installers

The easiest way to install Faceswap is by using the automated installers provided for each platform.

1. **Download the installer** from the [official releases page](https://github.com/deepfakes/faceswap/releases)
2. **Run the installer** for your platform:
   - **Windows**: Execute the `.exe` file
   - **Linux**: Run the `.sh` script
   - **macOS**: Run the `.sh` script

The installer will handle all dependencies, create a conda environment, and set up Faceswap with your chosen GPU backend.

Sources: [INSTALL.md:86-91](). [.install/windows/install.nsi:1-468](). [.install/linux/faceswap_setup_x64.sh:1-454](). [.install/macos/faceswap_setup_macos.sh:1-458]()

### Manual Installation

If you prefer more control or encounter issues with the automated installer, you can manually install Faceswap.

#### Prerequisites

- **Python 3.10** (64-bit)
- **Anaconda/Miniconda** (recommended for environment management)
- **Git** (for downloading the source code)

#### Installation Steps

1. **Clone the repository**:
   ```bash
   git clone --depth 1 https://github.com/deepfakes/faceswap.git
   cd faceswap
   ```

2. **Create and activate a conda environment**:
   ```bash
   conda create -n faceswap python=3.10
   conda activate faceswap
   ```

3. **Run the setup script**:
   ```bash
   python setup.py
   ```
   
   The setup script will:
   - Detect your system configuration
   - Ask which backend to install for (NVIDIA, AMD/DirectML, ROCm, Apple Silicon, or CPU)
   - Install the appropriate dependencies

Sources: [INSTALL.md:94-146](). [setup.py:79-295](). [setup.py:296-614]()

### Docker Installation

Faceswap provides Docker configurations for both CPU and NVIDIA GPU setups.

#### CPU Docker

```bash
# Build the Docker image
docker build -t faceswap-cpu https://raw.githubusercontent.com/deepfakes/faceswap/master/Dockerfile.cpu

# Run the container
docker run --rm -it faceswap-cpu
```

#### NVIDIA Docker

```bash
# Install Nvidia Container Toolkit
# See: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html

# Build the Docker image
docker build -t faceswap-gpu https://raw.githubusercontent.com/deepfakes/faceswap/master/Dockerfile.gpu

# Run the container
docker run --runtime=nvidia --rm -it faceswap-gpu
```

Sources: [INSTALL.md:260-337](). [Dockerfile.cpu:1-19](). [Dockerfile.gpu:1-18]()

## Backend Configuration

Faceswap supports multiple backends to accommodate different hardware configurations. The setup script will detect your hardware and recommend an appropriate backend, but you can also choose manually.

```mermaid
flowchart TD
    subgraph "Backend Configuration"
        direction TB
        START["Select Backend"]
        
        START --> NVIDIA["NVIDIA (CUDA/cuDNN)"]
        START --> AMD["AMD GPU"]
        START --> APPLE["Apple Silicon"]
        START --> CPU["CPU-only"]
        
        NVIDIA --> CUDACUDNN["Requirements:<br>- CUDA 11.2<br>- cuDNN 8.1<br>- nvidia-ml-py<br>- tensorflow 2.10"]
        
        AMD --> AMDD["DirectML (Windows)"]
        AMD --> AMDR["ROCm (Linux)"]
        
        AMDD --> DMLREQ["Requirements:<br>- DirectX 12<br>- tensorflow-cpu<br>- tensorflow-directml-plugin"]
        
        AMDR --> ROCMREQ["Requirements:<br>- ROCm 5.2-5.4<br>- tensorflow-rocm"]
        
        APPLE --> APPLEREQ["Requirements:<br>- macOS 12.0+<br>- tensorflow-macos<br>- tensorflow-metal"]
        
        CPU --> CPUREQ["Requirements:<br>- tensorflow-cpu"]
    end
```

### NVIDIA GPU Backend

The NVIDIA backend uses CUDA and cuDNN to accelerate Faceswap on NVIDIA GPUs.

- **Requirements**:
  - CUDA 11.2
  - cuDNN 8.1
  - Tensorflow 2.10

During installation, the setup script will:
1. Check for existing CUDA/cuDNN installations
2. Verify compatibility with Tensorflow
3. Install the appropriate Tensorflow version for your CUDA setup

Sources: [setup.py:460-533](). [requirements/requirements_nvidia.txt:1-6]()

### AMD GPU Backend

AMD GPUs can be used through two different backends:

#### DirectML (Windows)

- **Requirements**:
  - Windows 10 or later
  - DirectX 12 compatible AMD GPU
  - tensorflow-directml-plugin

#### ROCm (Linux)

- **Requirements**:
  - Linux (Ubuntu or similar)
  - ROCm compatible AMD GPU
  - ROCm version 5.2-5.4
  - tensorflow-rocm

Sources: [setup.py:560-568](). [requirements/requirements_directml.txt:1-5](). [requirements/requirements_rocm.txt:1-3](). [lib/gpu_stats/rocm.py:1-161]()

### Apple Silicon Backend

For Macs with M-series chips (M1, M2, M3):

- **Requirements**:
  - macOS 12.0+
  - XQuartz (for GUI)
  - tensorflow-macos
  - tensorflow-metal

Sources: [INSTALL.md:166-214](). [requirements/requirements_apple_silicon.txt:1-8]()

### CPU-only Backend

For systems without compatible GPUs or for testing purposes:

- **Requirements**:
  - tensorflow-cpu

Note that training on CPU will be significantly slower than using a GPU.

Sources: [requirements/requirements_cpu.txt:1-3]()

## Environment Variables and Configuration Files

Faceswap uses several configuration mechanisms to manage its settings:

1. **Environment Variables**:
   - For Linux systems using NVIDIA GPUs with CUDA, the script sets `LD_LIBRARY_PATH` to ensure the correct CUDA libraries are found

2. **Configuration Files**:
   - `.faceswap` file in the config directory stores the backend configuration

Sources: [setup.py:232-293]()

## Post-Installation

### Creating Desktop Shortcuts

The installation scripts can create desktop shortcuts for easy access to Faceswap:

- **Windows**: Creates a `.bat` file on the desktop
- **Linux**: Creates a `.desktop` file
- **macOS**: Creates an application launcher

### Updating Faceswap

To update Faceswap to the latest version:

1. **Using the GUI**:
   - Go to Help → Check for Updates
   - If updates are available, go to Help → Update Faceswap
   - Restart Faceswap to complete the update

2. **Using the command line**:
   - Activate your conda environment
   - Navigate to the Faceswap directory
   - Run `git pull --all`
   - Update dependencies with `python update_deps.py`

Sources: [INSTALL.md:147-165]()

## Troubleshooting Common Issues

### CUDA/cuDNN Issues

If you encounter CUDA or cuDNN errors with NVIDIA GPUs:

1. Verify your CUDA and cuDNN versions are compatible with Tensorflow 2.10
2. Check that your GPU has CUDA Compute Capability 3.5 or higher
3. Ensure your graphics drivers are up to date

### Environment Setup Issues

If you encounter environment setup problems:

1. Make sure you're using Python 3.10 (64-bit)
2. Verify that Conda is properly installed and the environment is activated
3. Try removing the environment and recreating it: `conda env remove -n faceswap`

### Backend Selection Issues

If the wrong backend is selected or you want to change backends:

1. Edit the `.faceswap` configuration file in the config directory
2. Or reinstall with the setup script and select a different backend

Sources: [.github/ISSUE_TEMPLATE.md:1-25]()

## Installing Required Packages

Faceswap uses several key packages across all backends:

| Package | Purpose | Version |
|---------|---------|---------|
| numpy | Numerical computations | >=1.26.0,<2.0.0 |
| opencv-python | Image processing | >=4.9.0.0 |
| tensorflow | Deep learning | >=2.10.0,<2.11.0 |
| pillow | Image manipulation | >=9.4.0,<10.0.0 |
| scikit-learn | Machine learning utilities | >=1.3.0 |
| tqdm | Progress bars | >=4.65 |
| matplotlib | Plotting | >=3.8.0 |
| imageio-ffmpeg | Video processing | >=0.4.9 |

Backend-specific packages are installed based on your selection during setup.

Sources: [requirements/_requirements_base.txt:1-14](). [docs/sphinx_requirements.txt:1-22]()

## Conclusion

This document covered the installation and setup process for Faceswap across different operating systems and hardware configurations. For information on how to use Faceswap after installation, see the [Core Workflows](#3) guide which covers the extract, train, and convert processes.

If you encounter any issues not covered in this guide, please refer to the [Faceswap Forum](https://faceswap.dev/forum) or the [Discord server](https://discord.gg/FC54sYg) for additional help and support.

---

# Page: Core Workflows

# Core Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [faceswap.py](faceswap.py)
- [lib/utils.py](lib/utils.py)
- [scripts/convert.py](scripts/convert.py)
- [scripts/extract.py](scripts/extract.py)
- [scripts/fsmedia.py](scripts/fsmedia.py)
- [tools.py](tools.py)

</details>



## Purpose and Scope

This document provides an overview of the three main processes in Faceswap: Extract, Train, and Convert. These processes form the core workflow pipeline for face swapping. This page explains how each process works and how they connect together, providing the foundation for understanding the Faceswap system. For more detailed information about each specific process, see [Extract Pipeline](#3.1), [Training Pipeline](#3.2), and [Convert Pipeline](#3.3).

## Overview of Core Workflows

Faceswap operates through three sequential processes that form a complete pipeline:

```mermaid
flowchart LR
    subgraph "Extract"
        SourceMedia["Source Media\n(Images/Video)"] --> ExtractProcess["Extract Process"]
        ExtractProcess --> ExtractedFaces["Extracted Faces"]
        ExtractProcess --> Alignments[".fsa Alignments File"]
    end

    subgraph "Train"
        ExtractedFaces --> TrainProcess["Train Process"]
        TrainProcess --> TrainedModel["Trained Model"]
    end

    subgraph "Convert"
        TargetMedia["Target Media\n(Images/Video)"] --> ConvertProcess["Convert Process"]
        Alignments --> ConvertProcess
        TrainedModel --> ConvertProcess
        ConvertProcess --> Output["Output Media\n(Swapped Faces)"]
    end
```

Sources: [faceswap.py:34-54](), [scripts/extract.py:30-182](), [scripts/convert.py:65-182]()

The three processes are:

1. **Extract**: Detects faces in source media (images or video), aligns them using facial landmarks, and extracts them as image files along with alignment data.

2. **Train**: Takes the extracted faces and trains a deep learning model to transform faces from one identity to another.

3. **Convert**: Uses the trained model to swap faces in target media (images or video) and produces the final output with swapped faces.

## Command Line Interface

The three workflows are implemented as commands in Faceswap's command-line interface:

```bash
# Extract faces from source media
python faceswap.py extract -i <input_dir> -o <output_dir> [options]

# Train a model on extracted faces
python faceswap.py train -A <faceA_dir> -B <faceB_dir> -m <model_dir> [options]

# Convert faces in target media
python faceswap.py convert -i <input_dir> -o <output_dir> -m <model_dir> [options]
```

Sources: [faceswap.py:34-54]()

## Extract Process

The Extract process identifies faces in source media, aligns them to a standardized position, and saves them as individual image files.

```mermaid
flowchart TD
    Input["Input Media\n(Images/Video)"] --> ImagesLoader["ImagesLoader\nLoad source media"]
    ImagesLoader --> Extractor["Extractor Pipeline"]
    
    subgraph "Extractor Pipeline"
        Detector["Detector Plugin\n(MTCNN, S3FD, CV2-DNN)"]
        Aligner["Aligner Plugin\n(FAN, CV2-DNN)"]
        Masker["Masker Plugin\n(Components, Extended)"]
        
        Detector --> Aligner
        Aligner --> Masker
    end
    
    Extractor --> PostProcess["PostProcess\nOptional transformations"]
    PostProcess --> |"Extracted Faces"| ImageSaver["ImagesSaver\nSave face images"]
    PostProcess --> |"Face Data"| Alignments["Alignments\nSave .fsa file"]
```

Sources: [scripts/extract.py:30-182](), [scripts/extract.py:619-717](), [scripts/fsmedia.py:59-163]()

### Key Components:

1. **ImagesLoader**: Loads images from a directory or frames from a video file
   - Handles both image sequences and video files
   - Provides metadata about input source

2. **Extractor Pipeline**: Chain of plugins for face processing
   - **Detector**: Locates faces in images (MTCNN, S3FD, CV2-DNN, etc.)
   - **Aligner**: Identifies facial landmarks and standardizes face position
   - **Masker**: Generates masks for faces (Components, Extended)

3. **Alignments**: Stores metadata about detected faces
   - Saves face locations, landmarks, and masks to an .fsa file
   - Used later in the Convert process

4. **Output**:
   - Individual face images in the output directory
   - Alignments file with metadata

Sources: [scripts/extract.py:30-48](), [scripts/extract.py:181-244](), [scripts/fsmedia.py:59-120]()

## Train Process

The Train process uses extracted faces to create a model that can transform faces between identities.

```mermaid
flowchart TD
    FacesA["Face Set A\nFolder"] --> DataLoader["Data Loader"]
    FacesB["Face Set B\nFolder"] --> DataLoader
    
    DataLoader --> ModelLoader["Model Loader"]
    ModelConfig["Model Configuration"] --> ModelLoader
    
    ModelLoader --> Model["Model Architecture\n(Original, DFL-SAE, Phaze-A)"]
    Model --> Trainer["Trainer"]
    
    Trainer --> |"Training Loop"| BatchProcess["Process Batches"]
    BatchProcess --> |"Forward"| ForwardPass["Forward Pass"]
    ForwardPass --> LossCalculation["Loss Calculation"]
    LossCalculation --> |"Backward"| BackwardPass["Backward Pass"]
    BackwardPass --> UpdateWeights["Update Weights"]
    UpdateWeights --> BatchProcess
    
    Trainer --> |"Periodic"| SaveModel["Save Model Checkpoint"]
    Trainer --> |"Periodic"| GeneratePreview["Generate Preview"]
```

### Key Components:

1. **Data Loader**: Loads and preprocesses extracted face images
   - Applies augmentation (random flips, color adjustments)
   - Batches images for training

2. **Model**: Neural network architecture for face transformation
   - Multiple architectures available (Original, DFL-SAE, Phaze-A)
   - Encoder-decoder structure with shared and identity-specific components

3. **Trainer**: Manages the training process
   - Implements training loop with forward/backward passes
   - Calculates loss and updates model weights
   - Saves model checkpoints and generates previews

4. **Output**:
   - Trained model files
   - Preview images showing current swap quality

## Convert Process

The Convert process applies the trained model to swap faces in target media.

```mermaid
flowchart TD
    InputDir["Input Media\n(Images/Video)"] --> ImagesLoader["ImagesLoader\nLoad input media"]
    Model["Trained Model"] --> Predict["Predict\nLoad model"]
    AlignmentsFile["Alignments File"] --> DiskIO["DiskIO\nLoad alignments"]
    
    ImagesLoader --> DiskIO
    DiskIO --> |"ConvertItem"| Predict
    
    Predict --> |"Swapped Faces"| Converter["Converter\nPost-processing"]
    
    subgraph "Converter Pipeline"
        ColorAdjustment["Color Adjustment"]
        Mask["Mask Application"]
        Scaling["Scaling/Blending"]
        
        ColorAdjustment --> Mask
        Mask --> Scaling
    end
    
    Converter --> DiskIO
    DiskIO --> |"Save Output"| OutputDir["Output Media"]
```

Sources: [scripts/convert.py:65-182](), [scripts/convert.py:283-722](), [scripts/convert.py:725-907]()

### Key Components:

1. **DiskIO**: Handles reading input and writing output
   - Loads frames from video or images
   - Obtains detected faces from alignments file
   - Saves converted output

2. **Predict**: Uses the trained model to generate swapped faces
   - Loads the trained model
   - Processes detected faces through the model
   - Returns swapped face images

3. **Converter**: Applies post-processing to swapped faces
   - Color correction to match original image
   - Mask application for seamless blending
   - Face scaling and positioning

4. **Output**:
   - Media (video or images) with swapped faces

Sources: [scripts/convert.py:283-323](), [scripts/convert.py:725-797]()

## Data Flow Between Processes

The three core processes are designed to work sequentially but can be run independently with existing data:

```mermaid
flowchart LR
    subgraph "Data Exchange Between Processes"
        Extract --> |"Extracted Face Images"| Train
        Extract --> |"Alignments File (.fsa)"| Convert
        Train --> |"Trained Model"| Convert
    end
```

### Key Data Exchanges:

1. **Extract → Train**:
   - Extracted face images serve as training data
   - Faces must be organized in separate A/B folders

2. **Extract → Convert**:
   - Alignments file (.fsa) provides face location data
   - Enables accurate placement of swapped faces

3. **Train → Convert**:
   - Trained model provides the face transformation capability
   - Model contains learned mappings between face identities

This modular design offers flexibility:
- Extract once, train multiple models with different architectures
- Use one set of extracted faces with multiple target videos
- Experiment with different conversion settings without retraining

Sources: [scripts/extract.py:30-48](), [scripts/convert.py:65-107]()

## Implementation Architecture

The implementation of each core workflow follows a similar pattern:

```mermaid
classDiagram
    class CoreProcess {
        +__init__(arguments)
        +process()
    }
    
    class PipelineProcessor {
        +launch()
        +join()
    }
    
    class Queue {
        +put(item)
        +get()
    }
    
    class Plugin {
        +process(item)
    }
    
    CoreProcess --> PipelineProcessor: uses
    PipelineProcessor --> Queue: reads/writes
    PipelineProcessor --> Plugin: loads
    Plugin --> Queue: processes items from
```

### Common Implementation Features:

1. **Command Line Arguments**: Each process accepts specific arguments via argparse
   - Input/output directories
   - Plugin selections
   - Process-specific options

2. **Plugin System**: Modular components loaded dynamically
   - Consistent interfaces for each plugin type
   - Allows customization without changing core code

3. **Queue-based Pipeline**: Multi-threaded processing pipeline
   - Items flow through queue system
   - Enables parallel processing where appropriate

4. **I/O Handling**: Specialized classes for input/output operations
   - Media loading (images/video)
   - Data serialization/deserialization
   - Result saving

Sources: [scripts/extract.py:30-48](), [scripts/extract.py:619-717](), [scripts/convert.py:65-107](), [scripts/convert.py:283-323](), [scripts/convert.py:725-797]()

## Command Line Examples

Here are examples of using each core workflow:

**Extract:**
```bash
python faceswap.py extract -i "/path/to/video.mp4" -o "/path/to/faces" -D s3fd -A fan
```

**Train:**
```bash
python faceswap.py train -A "/path/to/faces/personA" -B "/path/to/faces/personB" -m "/path/to/model" -t original
```

**Convert:**
```bash
python faceswap.py convert -i "/path/to/video.mp4" -o "/path/to/output" -m "/path/to/model" -c avg-color
```

Sources: [faceswap.py:34-54]()

## Summary

The three core workflows in Faceswap—Extract, Train, and Convert—form a complete pipeline for face swapping:

1. **Extract** identifies and extracts faces from source media
2. **Train** learns to transform between face identities
3. **Convert** applies the learned transformation to new media

Each process is modular and customizable through command-line options and plugins, allowing for flexibility in how face swapping is performed. The workflows can be run sequentially to complete the entire face-swapping pipeline or individually as needed.

Sources: [scripts/extract.py:30-48](), [scripts/convert.py:65-107](), [faceswap.py:34-54]()

---

# Page: Extract Pipeline

# Extract Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/lib/align.rst](docs/full/lib/align.rst)
- [lib/align/__init__.py](lib/align/__init__.py)
- [lib/align/aligned_face.py](lib/align/aligned_face.py)
- [lib/align/aligned_mask.py](lib/align/aligned_mask.py)
- [lib/align/alignments.py](lib/align/alignments.py)
- [lib/align/detected_face.py](lib/align/detected_face.py)
- [lib/align/thumbnails.py](lib/align/thumbnails.py)
- [lib/utils.py](lib/utils.py)
- [plugins/extract/_base.py](plugins/extract/_base.py)
- [plugins/extract/align/cv2_dnn.py](plugins/extract/align/cv2_dnn.py)
- [plugins/extract/align/fan.py](plugins/extract/align/fan.py)
- [plugins/extract/detect/_base.py](plugins/extract/detect/_base.py)
- [plugins/extract/detect/cv2_dnn.py](plugins/extract/detect/cv2_dnn.py)
- [plugins/extract/detect/mtcnn.py](plugins/extract/detect/mtcnn.py)
- [plugins/extract/detect/s3fd.py](plugins/extract/detect/s3fd.py)
- [plugins/extract/mask/_base.py](plugins/extract/mask/_base.py)
- [plugins/extract/pipeline.py](plugins/extract/pipeline.py)
- [scripts/convert.py](scripts/convert.py)
- [scripts/extract.py](scripts/extract.py)
- [scripts/fsmedia.py](scripts/fsmedia.py)
- [tools/manual/frameviewer/editor/__init__.py](tools/manual/frameviewer/editor/__init__.py)

</details>



The Extract Pipeline is the first phase in the Faceswap workflow, responsible for detecting faces in source media (images or videos), aligning these faces, and generating masks. This process creates the facial data necessary for the training and conversion phases. For information about the Training Pipeline, see [Training Pipeline](#3.2), and for the Convert Pipeline, see [Convert Pipeline](#3.3).

## Overview

The Extract Pipeline processes input media files (images or videos) to detect faces, align them properly, and generate masks. The output consists of extracted face images and an alignments file (.fsa) that contains metadata about the detected faces. The pipeline is designed to be modular with interchangeable plugins for detection, alignment, and masking.

```mermaid
flowchart TB
    subgraph "Extract Pipeline"
        direction LR
        Input["Input Media<br>(Images/Videos)"] --> Detector["Face Detector"]
        Detector --> Aligner["Face Aligner"]
        Aligner --> Masker["Face Masker"]
        Masker --> Output["Output"]
    end
    
    Output --> Faces["Extracted Faces"]
    Output --> AlignmentsFile["Alignments File (.fsa)"]
```

Sources: [scripts/extract.py:30-180](scripts/extract.py), [plugins/extract/pipeline.py:39-146](plugins/extract/pipeline.py)

## Architecture

The Extract Pipeline uses a plugin architecture that allows for different implementations of detectors, aligners, and maskers. The entire process is managed by the `Extract` class and the `Extractor` pipeline.

```mermaid
classDiagram
    class Extract {
        +process()
    }
    
    class Extractor {
        +detected_faces()
        +input_queue
        +passes
        +final_pass
        +launch()
    }
    
    class Detector {
        +predict()
        +process_input()
        +process_output()
    }
    
    class Aligner {
        +predict()
        +process_input()
        +process_output()
    }
    
    class Masker {
        +predict()
        +process_input()
        +process_output()
    }
    
    class DetectedFace {
        +left
        +right
        +top
        +bottom
        +landmarks_xy
        +mask
    }
    
    class Alignments {
        +data
        +save()
    }
    
    Extract --> Extractor: creates
    Extractor --> Detector: uses
    Extractor --> Aligner: uses
    Extractor --> Masker: uses
    Detector --> DetectedFace: creates
    DetectedFace --> Alignments: stored in
```

Sources: [scripts/extract.py:30-180](scripts/extract.py), [plugins/extract/pipeline.py:39-146](plugins/extract/pipeline.py), [lib/align/detected_face.py:28-112](lib/align/detected_face.py), [lib/align/alignments.py:86-143](lib/align/alignments.py)

## Extraction Process Flow

The extraction process flows through several steps, with data passing through a queue-based pipeline.

```mermaid
flowchart TD
    Start[Input Media] --> PipelineLoader["PipelineLoader"]
    PipelineLoader --> InputQueue["Extraction Pipeline Input Queue"]
    
    subgraph "Detection Phase"
        InputQueue --> Detector["Detector Plugin<br>(MTCNN, S3FD, CV2-DNN)"]
        Detector --> DetectionOut["Detection Output Queue"]
    end
    
    subgraph "Alignment Phase"
        DetectionOut --> Aligner["Aligner Plugin<br>(FAN, CV2-DNN)"]
        Aligner --> AlignmentOut["Alignment Output Queue"]
    end
    
    subgraph "Masking Phase"
        AlignmentOut --> Masker["Masker Plugin<br>(Components, Extended)"]
        Masker --> MaskingOut["Masking Output Queue"]
    end
    
    MaskingOut --> ExtractMedia["ExtractMedia Objects"]
    ExtractMedia --> SaveFaces["Save Faces to Disk"]
    ExtractMedia --> SaveAlignments["Save Alignments File (.fsa)"]
    
    SaveFaces --> FaceImages["Extracted Face Images"]
    SaveAlignments --> AlignmentsFile["Alignments File"]
```

Sources: [scripts/extract.py:619-716](scripts/extract.py), [plugins/extract/pipeline.py:266-302](plugins/extract/pipeline.py)

## Components

### 1. Extract Class

The `Extract` class is the main entry point for the extraction process. It initializes the necessary components and manages the overall extraction workflow.

```python
class Extract():
    """ The Faceswap Face Extraction Process. """
    def __init__(self, arguments):
        # Initialize extractor, set paths, validate inputs
        
    def process(self):
        # Process the extraction
```

Sources: [scripts/extract.py:30-180](scripts/extract.py)

### 2. Extractor Pipeline

The `Extractor` class in the `pipeline` module manages the flow of data through the extraction plugins. It handles the initialization and execution of the detector, aligner, and masker plugins.

```python
class Extractor():
    """ Creates a detector/aligner/masker pipeline """
    def __init__(self, detector, aligner, masker, **kwargs):
        # Initialize pipeline components
        
    def detected_faces(self):
        # Generator that yields detection results
```

Sources: [plugins/extract/pipeline.py:46-107](plugins/extract/pipeline.py)

### 3. PipelineLoader

The `PipelineLoader` handles loading images from disk or frames from video and feeding them into the extraction pipeline.

```python
class PipelineLoader():
    """ Handles loading and reloading images into the extraction pipeline. """
    def __init__(self, path, extractor, aligned_filenames=None):
        # Initialize loader
        
    def load(self):
        # Load images into the pipeline
```

Sources: [scripts/extract.py:483-617](scripts/extract.py)

### 4. _Extract

The `_Extract` class performs the actual extraction process, calling the appropriate plugins and saving the results.

```python
class _Extract():
    """ The Actual extraction process. """
    def __init__(self, extractor, arguments):
        # Initialize extraction process
        
    def process(self):
        # Run the extraction
```

Sources: [scripts/extract.py:619-716](scripts/extract.py)

## Plugin System

The Extract Pipeline uses a plugin system for face detection, alignment, and masking. Each plugin type inherits from a base class that defines the interface.

### Detector Plugins

Detector plugins are responsible for identifying faces in an image. They output bounding boxes for detected faces.

| Detector | Description | 
|----------|-------------|
| MTCNN | Multi-task Cascaded Convolutional Networks detector |
| S3FD | Single Shot Scale-invariant Face Detector |
| CV2-DNN | OpenCV Deep Neural Network face detector |

Sources: [plugins/extract/detect/_base.py:75-345](plugins/extract/detect/_base.py), [plugins/extract/detect/mtcnn.py:22-64](plugins/extract/detect/mtcnn.py), [plugins/extract/detect/s3fd.py:30-68](plugins/extract/detect/s3fd.py), [plugins/extract/detect/cv2_dnn.py:13-56](plugins/extract/detect/cv2_dnn.py)

### Aligner Plugins

Aligner plugins locate facial landmarks on detected faces. These landmarks are used for aligning the face.

| Aligner | Description |
|---------|-------------|
| FAN | Face Alignment Network |
| CV2-DNN | OpenCV Deep Neural Network facial landmark detector |

Sources: [plugins/extract/align/fan.py:22-111](plugins/extract/align/fan.py), [plugins/extract/align/cv2_dnn.py:41-112](plugins/extract/align/cv2_dnn.py)

### Masker Plugins

Masker plugins generate masks for the detected faces, which are used during the conversion process.

| Masker | Description |
|--------|-------------|
| Components | Mask based on facial components |
| Extended | Extended face mask |

Sources: [plugins/extract/mask/_base.py:56-143](plugins/extract/mask/_base.py)

## Data Structures

### DetectedFace

The `DetectedFace` class represents a face detected in an image. It stores information about the face's location, landmarks, and masks.

```python
class DetectedFace():
    """ Detected face and landmark information """
    def __init__(self, image=None, left=None, width=None, top=None, height=None, 
                 landmarks_xy=None, mask=None):
        # Initialize detected face
```

Key properties:
- `left`, `top`, `width`, `height`: Bounding box coordinates
- `landmarks_xy`: 68-point facial landmarks
- `mask`: Dictionary of masks for the face

Sources: [lib/align/detected_face.py:28-112](lib/align/detected_face.py)

### Alignments

The `Alignments` class handles the storage and retrieval of alignment data in the .fsa file format.

```python
class Alignments():
    """ The alignments file is a custom serialized .fsa file """
    def __init__(self, folder, filename="alignments"):
        # Initialize alignments
```

Key methods:
- `save()`: Save alignments to disk
- `data`: Dictionary containing all alignment information

Sources: [lib/align/alignments.py:86-143](lib/align/alignments.py)

### AlignedFace

The `AlignedFace` class represents an aligned face, with methods for transforming and manipulating the face image.

```python
class AlignedFace():
    """ Class to align a face. """
    def __init__(self, landmarks, image=None, centering="face", 
                 size=64, coverage_ratio=1.0, dtype=None, 
                 is_aligned=False, is_legacy=False):
        # Initialize aligned face
```

Sources: [lib/align/aligned_face.py:241-313](lib/align/aligned_face.py)

## Extract Media and Queue Management

The `ExtractMedia` class encapsulates the media being processed, including the original image, detected faces, and file information.

The pipeline uses a queue system to manage the flow of data between different plugins:

```mermaid
flowchart LR
    subgraph "Queue System"
        direction TB
        InputQueue["Input Queue"] --> DetectorProcess["Detector Process"]
        DetectorProcess --> AlignerQueue["Aligner Queue"]
        AlignerQueue --> AlignerProcess["Aligner Process"]
        AlignerProcess --> MaskerQueue["Masker Queue"]
        MaskerQueue --> MaskerProcess["Masker Process"]
        MaskerProcess --> OutputQueue["Output Queue"]
    end
    
    InputMedia["Input Media"] --> InputQueue
    OutputQueue --> Results["Extraction Results"]
```

Sources: [plugins/extract/pipeline.py:146-193](plugins/extract/pipeline.py), [scripts/extract.py:248-302](scripts/extract.py)

## Extract Process Execution

The full extraction process follows these steps:

1. Initialize the `Extract` class with command line arguments
2. Set up the plugin chain (detector, aligner, masker)
3. Load media files (images or video frames)
4. Process media through the plugin chain:
   - Detect faces
   - Align faces
   - Generate masks
5. Save extracted faces to disk
6. Save alignments data to an .fsa file

```mermaid
sequenceDiagram
    participant User
    participant Extract
    participant Extractor
    participant PipelineLoader
    participant Detector
    participant Aligner
    participant Masker
    participant Alignments

    User->>Extract: Run extract.py
    Extract->>Extractor: Initialize
    Extract->>PipelineLoader: Load media
    
    loop For each input image/frame
        PipelineLoader->>Extractor: Feed image
        Extractor->>Detector: Detect faces
        Detector->>Extractor: Return detected faces
        
        Extractor->>Aligner: Align faces
        Aligner->>Extractor: Return aligned faces
        
        Extractor->>Masker: Generate masks
        Masker->>Extractor: Return faces with masks
        
        Extractor->>Extract: Return ExtractMedia
        Extract->>Alignments: Add face data
    end
    
    Extract->>Alignments: Save alignments file
    Extract->>User: Complete extraction
```

Sources: [scripts/extract.py:619-716](scripts/extract.py), [plugins/extract/pipeline.py:266-302](plugins/extract/pipeline.py)

## Serialization and Storage

Extracted faces and alignment data are serialized and stored in specific formats:

1. **Extracted Faces**: Saved as image files (typically PNG)
2. **Alignments File**: Saved as a serialized .fsa file containing:
   - Bounding box coordinates
   - Facial landmarks
   - Mask data
   - Additional metadata

The alignments file is crucial for later stages of the Faceswap workflow, as it contains all the information needed to identify and manipulate the detected faces during the training and conversion phases.

Sources: [lib/align/alignments.py:226-229](lib/align/alignments.py), [scripts/extract.py:716-722](scripts/extract.py)

## Command Line Usage

The Extract Pipeline is typically invoked from the command line with various options to control its behavior:

```
python faceswap.py extract -i <input-dir> -o <output-dir> [options]
```

Key options:
- `-i, --input-dir`: Input directory of images or video
- `-o, --output-dir`: Output directory for extracted faces
- `-D, --detector`: Detector to use (mtcnn, s3fd, cv2-dnn)
- `-A, --aligner`: Aligner to use (fan, cv2-dnn)
- `-M, --masker`: Masker to use (components, extended)
- `-nm, --normalization`: Normalize the images (none, clahe, hist, mean)
- `-rf, --re-feed`: Number of times to re-feed the detected face into the aligner
- `-min, --min-size`: Minimum size of face to extract

Sources: [scripts/extract.py:30-64](scripts/extract.py)

## Integration with Training and Conversion

The Extract Pipeline is the first step in the Faceswap workflow, preparing the data needed for subsequent steps:

1. **Extract**: Detect faces and generate alignment data
2. **Train**: Use extracted faces to train a model
3. **Convert**: Apply the trained model to swap faces

The alignments file (.fsa) created during extraction is used in the conversion phase to correctly place the swapped faces back into the original frames.

Sources: [scripts/extract.py:30-38](scripts/extract.py), [scripts/convert.py:65-105](scripts/convert.py)

## Performance Considerations

The Extract Pipeline can be resource-intensive, particularly when processing videos or large sets of images. Key performance factors include:

1. **Plugin Selection**: Different detector, aligner, and masker plugins have different performance characteristics
2. **Batch Size**: Controls how many images are processed at once
3. **GPU Usage**: Most neural network-based plugins benefit from GPU acceleration
4. **Multiprocessing**: The pipeline can use multiple processes to improve performance

The pipeline includes options to balance speed and accuracy based on available system resources.

Sources: [plugins/extract/pipeline.py:126-146](plugins/extract/pipeline.py), [scripts/extract.py:77-127](scripts/extract.py)

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/launcher.py](lib/cli/launcher.py)
- [lib/image.py](lib/image.py)
- [lib/model/nn_blocks.py](lib/model/nn_blocks.py)
- [lib/multithreading.py](lib/multithreading.py)
- [plugins/train/_config.py](plugins/train/_config.py)
- [plugins/train/model/_base/io.py](plugins/train/model/_base/io.py)
- [plugins/train/model/_base/model.py](plugins/train/model/_base/model.py)
- [plugins/train/model/_base/settings.py](plugins/train/model/_base/settings.py)
- [plugins/train/model/dfaker.py](plugins/train/model/dfaker.py)
- [plugins/train/model/dfl_h128.py](plugins/train/model/dfl_h128.py)
- [plugins/train/model/dfl_sae.py](plugins/train/model/dfl_sae.py)
- [plugins/train/model/dlight.py](plugins/train/model/dlight.py)
- [plugins/train/model/iae.py](plugins/train/model/iae.py)
- [plugins/train/model/lightweight.py](plugins/train/model/lightweight.py)
- [plugins/train/model/original.py](plugins/train/model/original.py)
- [plugins/train/model/phaze_a.py](plugins/train/model/phaze_a.py)
- [plugins/train/model/phaze_a_defaults.py](plugins/train/model/phaze_a_defaults.py)
- [plugins/train/model/realface.py](plugins/train/model/realface.py)
- [plugins/train/model/unbalanced.py](plugins/train/model/unbalanced.py)
- [plugins/train/model/villain.py](plugins/train/model/villain.py)
- [plugins/train/trainer/_base.py](plugins/train/trainer/_base.py)
- [scripts/train.py](scripts/train.py)

</details>



## Purpose and Scope

This document describes the training pipeline of Faceswap, which orchestrates the entire training process from loading images to building models and executing the training loop. It covers how the training script initializes the various components, how training data flows through the system, and how models are built, trained, and saved.

For information about extracting faces before training, see [Extract Pipeline](#3.1). If you're looking for details on using trained models to swap faces, see [Convert Pipeline](#3.3).

## Pipeline Overview

The training pipeline is responsible for loading images, creating or loading models, executing the training loop, and periodically saving the model state. It also handles the generation of preview images to visualize the current state of the model and provides monitoring and feedback mechanisms.

```mermaid
flowchart TD
    CLI["CLI/GUI Interface"] --> TrainScript
    TrainScript["Train Script\n(scripts/train.py)"] --> LoadImages["Load Training Images"]
    LoadImages --> ModelInit["Initialize Model\n(ModelBase plugin)"]
    ModelInit --> TrainerInit["Initialize Trainer\n(TrainerBase)"]
    TrainerInit --> TrainingLoop["Training Loop"]
    
    TrainingLoop --> |"Every Iteration"| TrainStep["Train One Step"]
    TrainStep --> BatchData["Get Batch\n(Feeder)"]
    BatchData --> ModelTrain["Train Model Batch"]
    ModelTrain --> StoreLoss["Process Loss"]
    StoreLoss --> LogTensorboard["Log to Tensorboard"]
    
    TrainingLoop --> |"Save Interval"| SaveModel["Save Model"]
    TrainingLoop --> |"On Request"| GeneratePreview["Generate Preview"]
    
    subgraph "User Interaction"
    KeyboardInput["Keyboard Input"] --> |"S: Save\nENTER: Stop"| TrainingLoop
    GeneratePreview --> PreviewWindow["Preview Window"]
    end
```

Sources: [scripts/train.py:191-205](), [plugins/train/trainer/_base.py:206-267]()

## Initialization Process

When the training script is executed, it performs the following initialization steps:

1. Validates and loads input images from both source folders (A and B)
2. Sets up optional timelapse generation if requested
3. Initializes the preview interface for displaying training progress
4. Starts training in a background thread for UI responsiveness
5. Monitors training for keyboard inputs and errors

```mermaid
sequenceDiagram
    participant User
    participant Scripts as "scripts/train.py"
    participant Model as "Model Plugin"
    participant Trainer as "TrainerBase"
    participant Config as "Configuration"
    
    User->>Scripts: Launch with arguments
    Scripts->>Scripts: Validate input images
    Scripts->>Scripts: Set up preview/timelapse
    Scripts->>Scripts: Start monitoring thread
    Scripts->>Model: Load/create model
    Model->>Config: Load configuration
    Model->>Model: Build or load neural network
    Scripts->>Trainer: Initialize trainer
    Trainer->>Trainer: Set up feeder
    Trainer->>Trainer: Set up TensorBoard
    Trainer->>Trainer: Initialize preview/samples
    Scripts->>Scripts: Start training loop
```

Sources: [scripts/train.py:191-248](), [plugins/train/model/_base/model.py:67-110](), [plugins/train/trainer/_base.py:75-110]()

## Model Loading and Building

The model is the core component of the training pipeline. It can either be loaded from disk if continuing training or built from scratch if starting a new model.

### Model Loading Process

```mermaid
flowchart TD
    TrainScript["Train Script"] --> CheckModel{"Model\nExists?"}
    
    CheckModel -->|"Yes"| LoadModel["Load Model\n(IO.load)"]
    CheckModel -->|"No"| BuildModel["Build New Model"]
    
    LoadModel --> UpdateDropouts["Update Dropout Rates\n(if needed)"]
    BuildModel --> BuildArchitecture["Create Architecture\n(model.build_model)"]
    
    UpdateDropouts --> CompileModel["Compile Model\n(set loss functions)"]
    BuildArchitecture --> CompileModel
    
    CompileModel --> SetupOptimizer["Setup Optimizer"]
```

Sources: [plugins/train/model/_base/model.py:175-193](), [plugins/train/model/_base/io.py:127-146](), [plugins/train/model/_base/settings.py:295-360]()

### Model Architecture

Models in Faceswap follow a plugin architecture with a common base class `ModelBase`. Each model plugin (such as Phaze-A, DFL-SAE, etc.) implements its own architecture while adhering to the interface defined by `ModelBase`.

```mermaid
classDiagram
    class ModelBase {
        +input_shape
        +config
        +io
        +state
        +build()
        +build_model()
        +compile_model()
        +add_history()
    }
    
    class Model {
        +build_model()
        +encoder()
        +decoder()
    }
    
    ModelBase <|-- PhazeA
    ModelBase <|-- DFLSAE
    ModelBase <|-- Original
    ModelBase <|-- DLight
    ModelBase <|-- IAE
    
    class IO {
        +load()
        +save()
        +snapshot()
        +model_exists
    }
    
    class State {
        +iterations
        +loss_names
        +add_session_batchsize()
        +increment_iterations()
    }
    
    ModelBase *-- IO
    ModelBase *-- State
```

Sources: [plugins/train/model/_base/model.py:39-110](), [plugins/train/model/phaze_a.py:150-200](), [plugins/train/model/dfl_sae.py:22-37]()

## Training Loop

The training loop is the heart of the pipeline. It iteratively processes batches of images and updates the model weights to improve the face swapping results.

### Training Loop Process

```mermaid
flowchart TD
    InitLoop["Initialize Training Loop"] --> CheckIteration{"Check\nIteration"}
    
    CheckIteration -->|"Continue"| GetBatch["Get Batch from Feeder"]
    CheckIteration -->|"Complete"| ExitTraining["Exit Training"]
    
    GetBatch --> TrainBatch["Train Model on Batch"]
    TrainBatch --> ProcessLoss["Process & Display Loss"]
    ProcessLoss --> LogTensorboard["Log to TensorBoard"]
    
    LogTensorboard --> CheckSaveInterval{"Save\nInterval?"}
    CheckSaveInterval -->|"Yes"| SaveModel["Save Model"]
    CheckSaveInterval -->|"No"| CheckPreview
    SaveModel --> CheckPreview
    
    CheckPreview{"Update\nPreview?"}
    CheckPreview -->|"Yes"| GeneratePreview["Generate Preview"]
    CheckPreview -->|"No"| NextIteration
    GeneratePreview --> NextIteration
    
    NextIteration["Next Iteration"] --> CheckIteration
```

Sources: [scripts/train.py:311-368](), [plugins/train/trainer/_base.py:206-267]()

## Trainer Components

The `TrainerBase` class handles the actual training operations, including:

1. Managing the training data through the `Feeder`
2. Executing the training steps on the model
3. Processing and reporting loss values
4. Generating preview images
5. Logging to TensorBoard

### TrainerBase Architecture

```mermaid
classDiagram
    class TrainerBase {
        -model
        -feeder
        -tensorboard
        -samples
        -timelapse
        +train_one_step()
        +toggle_mask()
        +clear_tensorboard()
        -_log_tensorboard()
        -_collate_and_store_loss()
        -_print_loss()
        -_update_viewers()
    }
    
    class Feeder {
        +get_batch()
        +generate_preview()
        +set_timelapse_feed()
    }
    
    class _Samples {
        +images
        +toggle_mask_display()
        +show_sample()
    }
    
    class _Timelapse {
        +output_timelapse()
    }
    
    TrainerBase *-- Feeder
    TrainerBase *-- _Samples
    TrainerBase *-- _Timelapse
```

Sources: [plugins/train/trainer/_base.py:55-110](), [plugins/train/trainer/_base.py:387-463](), [plugins/train/trainer/_base.py:790-881]()

### Training Step Process

Each training step involves the following operations:

1. Get a batch of images from the Feeder
2. Train the model on the batch
3. Log the loss values to TensorBoard
4. Process and display the loss values
5. Update preview images if needed
6. Save the model if it's a save iteration

```mermaid
sequenceDiagram
    participant Train as "scripts/train.py"
    participant Trainer as "TrainerBase"
    participant Model as "Model"
    participant Feeder as "Feeder"
    participant Samples as "_Samples"
    
    Train->>Trainer: train_one_step()
    Trainer->>Trainer: increment_iterations()
    
    Trainer->>Feeder: get_batch()
    Feeder-->>Trainer: model_inputs, model_targets
    
    Trainer->>Model: train_on_batch(inputs, targets)
    Model-->>Trainer: loss values
    
    Trainer->>Trainer: _log_tensorboard(loss)
    Trainer->>Trainer: _collate_and_store_loss(loss)
    Trainer->>Trainer: _print_loss(loss)
    
    alt Save Iteration or User Requested
        Trainer->>Model: io.save(is_exit=False)
    end
    
    alt Update Preview
        Trainer->>Feeder: generate_preview()
        Feeder-->>Trainer: preview images
        Trainer->>Samples: images = preview_images
        Trainer->>Samples: show_sample()
        Samples-->>Trainer: compiled preview
        Trainer->>Train: update viewer with preview
    end
    
    alt Generate Timelapse
        Trainer->>Trainer: _timelapse.output_timelapse()
    end
```

Sources: [plugins/train/trainer/_base.py:206-267](), [plugins/train/trainer/_base.py:294-374]()

## Model Configuration

All models use a configuration system that defines various parameters for the training process. The configuration includes:

1. Model-specific parameters (architectures, layer dimensions, etc.)
2. Loss function settings
3. Optimizer settings (learning rate, epsilon, etc.)
4. General settings (batch size, mixed precision, etc.)

### Configuration System

```mermaid
flowchart TD
    Config["Config Class\n(plugins/train/_config.py)"] --> GlobalConfig["Global Config\n- input_size\n- optimizer\n- learning_rate\n- dropout rates"]
    Config --> LossConfig["Loss Config\n- loss functions\n- loss weights\n- mask options"]
    Config --> ModelConfig["Model-Specific Config\n- architecture\n- layers\n- features"]
    
    GlobalConfig --> TrainerBase["TrainerBase"]
    LossConfig --> ModelBase["ModelBase"]
    ModelConfig --> ModelPlugin["Model Plugin\n(e.g. Phaze-A, DFL-SAE)"]
    
    TrainerBase --> |"Uses"| ModelBase
    ModelBase <-- |"Implemented by"| ModelPlugin
```

Sources: [plugins/train/_config.py:102-157](), [plugins/train/_config.py:408-435](), [plugins/train/model/phaze_a_defaults.py:60-162]()

## Loss Calculation and Optimization

An essential part of the training pipeline is how loss is calculated and used to update the model weights.

### Loss Processing Flow

```mermaid
flowchart TD
    TrainStep["Train Step"] --> ModelTrain["Model Train on Batch"]
    ModelTrain --> |"Raw Loss"| LogTensorboard["Log to TensorBoard"]
    
    LogTensorboard --> SplitLoss["Split Loss by Side (A/B)"]
    SplitLoss --> CheckNaN{"Check for NaN\n(if enabled)"}
    
    CheckNaN --> |"NaN detected"| ErrorOut["Raise Error"]
    CheckNaN --> |"No NaN"| CombineLoss["Combine Loss by Side"]
    
    CombineLoss --> AddHistory["Add to History"]
    AddHistory --> PrintLoss["Print Loss to Console"]
```

Sources: [plugins/train/trainer/_base.py:294-348](), [plugins/train/_config.py:408-495]()

## Preview Generation

The training pipeline includes functionality to generate preview images that show the current state of the model. This helps users visualize the progress of the training.

### Preview Generation Process

```mermaid
flowchart TD
    TrainStep["Train Step"] --> CheckPreview{"Update\nPreview?"}
    
    CheckPreview -->|"Yes"| GeneratePreview["Generate Preview Images"]
    GeneratePreview --> GetSamples["Get Sample Images from Feeder"]
    GetSamples --> RunPrediction["Run Model Prediction"]
    
    RunPrediction --> ProcessImages["Process Images\n(add mask if enabled)"]
    ProcessImages --> CompilePreview["Compile Preview Layout"]
    CompilePreview --> DisplayPreview["Display in Preview Window"]
    
    CheckPreview -->|"No"| NextIteration["Continue Training"]
```

Sources: [plugins/train/trainer/_base.py:433-454](), [plugins/train/trainer/_base.py:529-542]()

## Model Saving and Backup

The training pipeline periodically saves the model state and can create backups to prevent data loss.

```mermaid
flowchart TD
    TrainLoop["Training Loop"] --> CheckSave{"Save\nInterval?"}
    
    CheckSave -->|"Yes"| SaveModel["Save Model"]
    CheckSave -->|"No"| ContinueTraining["Continue Training"]
    
    SaveModel --> SaveWeights["Save Model Weights"]
    SaveWeights --> SaveState["Save Model State\n(iterations, loss history)"]
    
    SaveState --> SaveOptimizer{"Save\nOptimizer?"}
    SaveOptimizer -->|"Yes"| SaveOptState["Save Optimizer State"]
    SaveOptimizer -->|"No"| CreateBackup["Create Backup (if enabled)"]
    SaveOptState --> CreateBackup
    
    CreateBackup --> ContinueTraining
```

Sources: [plugins/train/model/_base/io.py:177-256](), [plugins/train/model/_base/io.py:332-420]()

## User Interaction

The training pipeline provides several ways for users to interact with the training process:

1. Keyboard inputs to save or stop training
2. Preview window to visualize current results
3. TensorBoard integration for detailed metrics
4. Console output showing loss values

```mermaid
flowchart TD
    User["User"] --> |"Keyboard Input"| KeyCommands["Key Commands:\n- S: Save Now\n- ENTER: Save and Quit\n- M: Toggle Mask\n- R: Refresh Preview"]
    
    KeyCommands --> TrainingLoop["Training Loop"]
    
    TrainingLoop --> |"Loss Output"| Console["Console Output"]
    TrainingLoop --> |"Preview Images"| PreviewWindow["Preview Window"]
    TrainingLoop --> |"Detailed Metrics"| TensorBoard["TensorBoard Logs"]
    
    Console --> User
    PreviewWindow --> User
    TensorBoard --> User
```

Sources: [scripts/train.py:384-407](), [scripts/train.py:433-475]()

## Conclusion

The Faceswap training pipeline is a complex system that orchestrates the training of deep learning models for face swapping. It handles the loading of training data, the construction and management of neural network models, the execution of the training loop, and the visualization of results. The pipeline is designed to be flexible, allowing for different model architectures and training configurations while providing a consistent interface for users.

The modular design enables developers to create new model plugins without having to reimplement the entire training process, making it easier to experiment with different approaches to face swapping.

---

# Page: Convert Pipeline

# Convert Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/plugins/convert.rst](docs/full/plugins/convert.rst)
- [lib/convert.py](lib/convert.py)
- [lib/utils.py](lib/utils.py)
- [plugins/convert/mask/mask_blend.py](plugins/convert/mask/mask_blend.py)
- [plugins/convert/writer/_base.py](plugins/convert/writer/_base.py)
- [plugins/convert/writer/ffmpeg.py](plugins/convert/writer/ffmpeg.py)
- [plugins/convert/writer/gif.py](plugins/convert/writer/gif.py)
- [plugins/convert/writer/opencv.py](plugins/convert/writer/opencv.py)
- [plugins/convert/writer/patch.py](plugins/convert/writer/patch.py)
- [plugins/convert/writer/pillow.py](plugins/convert/writer/pillow.py)
- [scripts/convert.py](scripts/convert.py)
- [scripts/extract.py](scripts/extract.py)
- [scripts/fsmedia.py](scripts/fsmedia.py)

</details>



## Overview
The Convert Pipeline is the final stage in the Faceswap process where a trained model is applied to swap faces in source media. This pipeline handles loading input media (images or video), passing face data to the trained model, applying necessary post-processing to blend the swapped faces naturally, and finally generating output media.

For information about the previous stages in the workflow, see [Extract Pipeline](#3.1) and [Training Pipeline](#3.2).

## Architecture
The Convert Pipeline consists of several specialized components that work together to transform input media into the final face-swapped output:

```mermaid
graph TD
    subgraph "Core Components"
        Convert["Convert<br>Main Orchestrator"]
        DiskIO["DiskIO<br>Media I/O Handler"]
        Predict["Predict<br>Model Inference"]
        Converter["Converter<br>Face Processing"]
    end
    
    subgraph "Input/Output"
        Input["Input Media"]
        Alignments["Alignments File"]
        Output["Output Media"]
    end
    
    subgraph "Plugins"
        MaskPlugins["Mask Plugins"]
        WriterPlugins["Writer Plugins"]
    end
    
    Input --> DiskIO
    Alignments --> DiskIO
    DiskIO --> Convert
    Convert --> Predict
    Predict --> Converter
    Converter --> MaskPlugins
    Converter --> WriterPlugins
    WriterPlugins --> Output
    
    subgraph "Writer Options"
        WriterPlugins --> FFMPEG["FFMPEG Writer"]
        WriterPlugins --> Pillow["Pillow Writer"]
        WriterPlugins --> OpenCV["OpenCV Writer"]
        WriterPlugins --> GIF["GIF Writer"]
        WriterPlugins --> Patch["Patch Writer"]
    end
    
    subgraph "Mask Options"
        MaskPlugins --> MaskBlend["Mask Blend"]
    end
```

Sources: [scripts/convert.py](), [lib/convert.py](), [plugins/convert/writer/_base.py](), [plugins/convert/mask/mask_blend.py]()

## Data Flow
The Convert Pipeline processes media through a series of steps, with data flowing between specialized components:

```mermaid
sequenceDiagram
    participant Input as Input Media
    participant Convert as Convert
    participant DiskIO as DiskIO
    participant Predict as Predict
    participant Model as Trained Model
    participant Converter as Converter
    participant Writer as Writer Plugin
    
    Convert->>DiskIO: Initialize
    Convert->>Predict: Initialize
    Convert->>Converter: Initialize
    
    loop For each frame
        Input->>DiskIO: Load frame
        DiskIO->>DiskIO: Get detected faces
        DiskIO->>Convert: Pass frame with faces
        Convert->>Predict: Feed to predictor
        Predict->>Model: Run prediction
        Model->>Predict: Return swapped faces
        Predict->>Convert: Return with swapped faces
        Convert->>Converter: Send for processing
        Converter->>Converter: Apply adjustments
        Converter->>Converter: Apply mask blending
        Converter->>Converter: Patch faces to frame
        Converter->>Writer: Write converted frame
        Writer->>Output: Save output
    end
```

Sources: [scripts/convert.py:64-134](), [scripts/convert.py:248-266]()

## Key Components

### Convert Class
The `Convert` class serves as the main entry point and orchestrator for the conversion process. It initializes all necessary components, sets up communication queues, validates configuration options, and manages the overall conversion workflow.

Key functions:
- `__init__`: Sets up components, queues, and configurations
- `_validate`: Checks for valid configuration options
- `process`: Main entry point that initiates conversion

Sources: [scripts/convert.py:65-266]()

### DiskIO Class
The `DiskIO` class handles all input/output operations, including loading source frames and writing the final output. It supports both image and video inputs, and can work with different output formats.

Key features:
- Handles frame loading from images or video
- Processes frame ranges for selective conversion
- Retrieves face data from alignments files
- Supports on-the-fly face detection if needed
- Manages output via the selected writer plugin

Sources: [scripts/convert.py:283-722]()

### Predict Class
The `Predict` class handles the interaction with the trained model. It loads the model, preprocesses faces for inference, and manages the prediction process.

Key responsibilities:
- Loading the trained model from disk
- Preparing aligned faces for model input
- Running the prediction to generate swapped faces
- Handling batching for efficient processing

Sources: [scripts/convert.py:725-906]()

### Converter Class
The `Converter` class performs the actual face swapping operations and post-processing. It applies various adjustments to ensure the swapped faces blend naturally with the original frames.

Key operations:
- Pre-warp adjustments (color correction, sharpening)
- Mask blending for natural transitions
- Post-warp adjustments
- Composition of swapped faces onto original frames

Sources: [lib/convert.py:50-540]()

## ConvertItem Data Structure
The Convert Pipeline uses a specialized data structure to track the state of each frame as it progresses through the pipeline:

```python
@dataclass
class ConvertItem:
    inbound: ExtractMedia
    feed_faces: list[AlignedFace] = field(default_factory=list)
    reference_faces: list[AlignedFace] = field(default_factory=list)
    swapped_faces: np.ndarray = np.array([])
```

This structure holds:
- The input frame and detected faces (`inbound`)
- Faces prepared for model input (`feed_faces`)
- Reference faces for alignment (`reference_faces`)
- The output of the model prediction (`swapped_faces`)

Sources: [scripts/convert.py:41-62]()

## Plugins System

### Writer Plugins
Writer plugins handle saving the converted output in various formats. All writer plugins inherit from the base `Output` class and implement format-specific writing operations.

Available writer plugins:
- **FFMPEG Writer**: Outputs video using FFmpeg
- **GIF Writer**: Creates animated GIFs
- **OpenCV Writer**: Writes images using OpenCV
- **Patch Writer**: Extracts just the swapped face patches
- **Pillow Writer**: Writes images using the Pillow library

Sources: [plugins/convert/writer/_base.py](), [plugins/convert/writer/ffmpeg.py](), [plugins/convert/writer/gif.py](), [plugins/convert/writer/opencv.py](), [plugins/convert/writer/patch.py](), [plugins/convert/writer/pillow.py]()

### Mask Blending
The mask blending system determines how swapped faces are blended with the original faces. The main implementation is in the `Mask` class, which supports various masking options:

- **None**: No masking, entire face replacement
- **Predicted**: Uses a mask predicted by the model
- **Components**: Uses a mask based on facial components
- **Extended**: Uses an extended face mask

Sources: [plugins/convert/mask/mask_blend.py]()

## Configurable Options
The Convert Pipeline supports numerous configuration options:

| Option Category | Description | Examples |
| --- | --- | --- |
| **Input/Output** | Specifies source and destination | Input directory, output directory, reference video |
| **Model** | Defines the model used for conversion | Model directory, coverage ratio, centering |
| **Masking** | Controls face blending | Mask type, erosion, blur |
| **Processing** | Controls conversion process | Color adjustment, face scaling, sharpening |
| **Writer** | Output format options | Format selection, quality settings, compression |

Sources: [scripts/convert.py:83-105]()

## Error Handling
The Convert Pipeline includes robust error handling to manage issues that may arise during conversion:

- Validation of configuration options before starting
- Detection of incompatible mask selections
- Error handling for processing failures
- Memory management to prevent out-of-memory errors

Sources: [scripts/convert.py:148-199](), [scripts/convert.py:202-266]()

## On-The-Fly Face Detection
If an alignments file is not available, the Convert Pipeline can perform "on-the-fly" face detection, though this approach is not recommended for optimal results:

```python
def _load_extractor(self) -> Extractor | None:
    """ Load the CV2-DNN Face Extractor Chain.
    For On-The-Fly conversion we use a CPU based extractor to avoid stacking the GPU.
    Results are poor.
    """
```

Sources: [scripts/convert.py:445-482]()

## Performance Considerations
The Convert Pipeline uses several techniques to optimize performance:

- Multi-threading for parallel processing of frames
- Batching of faces for efficient model inference
- Pre-encoding of images in worker threads
- Optional frame skipping for faster processing

Sources: [scripts/convert.py:106-114](), [scripts/convert.py:217-230](), [scripts/convert.py:684-722]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/plugins/convert.rst](docs/full/plugins/convert.rst)
- [lib/align/aligned_face.py](lib/align/aligned_face.py)
- [plugins/convert/writer/_base.py](plugins/convert/writer/_base.py)
- [plugins/convert/writer/ffmpeg.py](plugins/convert/writer/ffmpeg.py)
- [plugins/convert/writer/gif.py](plugins/convert/writer/gif.py)
- [plugins/convert/writer/opencv.py](plugins/convert/writer/opencv.py)
- [plugins/convert/writer/patch.py](plugins/convert/writer/patch.py)
- [plugins/convert/writer/pillow.py](plugins/convert/writer/pillow.py)
- [plugins/extract/_base.py](plugins/extract/_base.py)
- [plugins/extract/align/cv2_dnn.py](plugins/extract/align/cv2_dnn.py)
- [plugins/extract/align/fan.py](plugins/extract/align/fan.py)
- [plugins/extract/detect/_base.py](plugins/extract/detect/_base.py)
- [plugins/extract/detect/cv2_dnn.py](plugins/extract/detect/cv2_dnn.py)
- [plugins/extract/detect/mtcnn.py](plugins/extract/detect/mtcnn.py)
- [plugins/extract/detect/s3fd.py](plugins/extract/detect/s3fd.py)
- [plugins/extract/mask/_base.py](plugins/extract/mask/_base.py)
- [plugins/extract/pipeline.py](plugins/extract/pipeline.py)
- [plugins/train/_config.py](plugins/train/_config.py)
- [plugins/train/model/_base/io.py](plugins/train/model/_base/io.py)
- [plugins/train/model/_base/model.py](plugins/train/model/_base/model.py)
- [plugins/train/model/_base/settings.py](plugins/train/model/_base/settings.py)

</details>



The Plugin System is the core architectural pattern that makes Faceswap extensible and modular. It provides a framework for integrating various components like face detection, alignment, masking, training models, and conversion output methods without changing the core application code. This page documents the design and functionality of this system. For information on specific plugins or how to train models, see other wiki pages in sections [3](#3) or [9](#9).

## Overview

Faceswap's plugin system separates the face swapping process into distinct stages, each handled by specialized plugins:

1. **Detection** - Finding faces in source images
2. **Alignment** - Extracting facial landmarks
3. **Masking** - Creating masks for face areas
4. **Model** - Defining neural network architectures for training
5. **Writer** - Outputting converted results in various formats

Each plugin type follows a base class interface that enforces consistency while allowing for different implementation strategies.

```mermaid
graph TD
    subgraph "Plugin System Architecture"
        PluginLoader["PluginLoader"]
        PluginLoader -->|loads| Detector["Detector Plugins"]
        PluginLoader -->|loads| Aligner["Aligner Plugins"]
        PluginLoader -->|loads| Masker["Masker Plugins"]
        PluginLoader -->|loads| Model["Model Plugins"]
        PluginLoader -->|loads| Writer["Writer Plugins"]
        
        Detector -->|implementations| D1["MTCNN"]
        Detector -->|implementations| D2["S3FD"]
        Detector -->|implementations| D3["CV2-DNN"]
        
        Aligner -->|implementations| A1["FAN"]
        Aligner -->|implementations| A2["CV2-DNN"]
        
        Masker -->|implementations| M1["Components"]
        Masker -->|implementations| M2["Extended"]
        Masker -->|implementations| M3["VGG-Clear"]
        
        Model -->|implementations| MO1["Original"]
        Model -->|implementations| MO2["DFL-SAE"]
        
        Writer -->|implementations| W1["FFMPEG"]
        Writer -->|implementations| W2["OpenCV"]
        Writer -->|implementations| W3["Pillow"]
    end
```

Sources: [plugins/plugin_loader.py](), [plugins/extract/pipeline.py:22-37](), [plugins/extract/_base.py:102-120]()

## Plugin Loader

The `PluginLoader` is the central component responsible for dynamically discovering and loading available plugins within the application.

```mermaid
classDiagram
    class PluginLoader {
        +get_detector(plugin_name)
        +get_aligner(plugin_name)
        +get_masker(plugin_name)
        +get_model(plugin_name)
        +get_available_extractors()
        +get_available_models()
    }
```

The PluginLoader allows:
- **Dynamic discovery** of plugins in the appropriate directories
- **Lazy loading** of plugins only when required
- **Plugin validation** against their base class interfaces
- **Access to available plugins** for the GUI and CLI systems

Sources: [plugins/plugin_loader.py](), [plugins/train/_config.py:9-10]()

## Base Plugin Classes

Each plugin type has a base class that defines the interface and common functionality that plugins must implement. These base classes provide a consistent structure while allowing for specialized implementations.

### Extractor Base Class

The `Extractor` class is the parent for detector, aligner, and masker plugins used in the extraction process:

```mermaid
classDiagram
    class Extractor {
        +name: str
        +input_size: int
        +color_format: str
        +vram: int
        +batchsize: int
        +init_model()
        +process_input()
        +predict()
        +process_output()
        +get_batch()
        +finalize()
    }
    
    Extractor <|-- Detector
    Extractor <|-- Aligner
    Extractor <|-- Masker
    
    class Detector {
        +detect_faces()
        +_to_detected_face()
        +_rotate_batch()
    }
    
    class Aligner {
        +align_faces()
        +get_pts_from_predict()
    }
    
    class Masker {
        +create_mask()
        +build_mask()
    }
```

Extractors handle:
- **Model initialization** for their specific tasks
- **Batch processing** of input data
- **Prediction** using their underlying models
- **Output formatting** for the next stage in the pipeline

Sources: [plugins/extract/_base.py:102-224](), [plugins/extract/detect/_base.py:75-129](), [plugins/extract/align/_base.py](), [plugins/extract/mask/_base.py:56-88]()

### Model Base Class

The `ModelBase` class provides the foundation for model plugins used in training:

```mermaid
classDiagram
    class ModelBase {
        +input_shape: tuple
        +trainer: str
        +color_order: str
        +config: dict
        +model: Keras.Model
        +build()
        +build_model()
        +_compile_model()
        +add_history()
    }
    
    class Loss {
        +names: list
        +functions: dict
        +configure()
    }
    
    class Optimizer {
        +optimizer: Keras.Optimizer
    }
    
    class IO {
        +model_exists: bool
        +load()
        +save()
        +history: list
    }
    
    ModelBase *-- Loss
    ModelBase *-- Optimizer
    ModelBase *-- IO
    ModelBase *-- State
    
    class State {
        +iterations: int
        +save()
        +save_metadata()
    }
```

The ModelBase class provides:
- **Model lifecycle management** (building, compiling, saving)
- **Loss function configuration**
- **Optimizer setup**
- **Training state tracking**
- **Configuration management**

Sources: [plugins/train/model/_base/model.py:39-135](), [plugins/train/model/_base/io.py:58-110](), [plugins/train/model/_base/settings.py:62-152]()

### Writer Base Class

The `Output` class is the base for writer plugins used in conversion:

```mermaid
classDiagram
    class Output {
        +config: dict
        +output_folder: str
        +write()
        +output_filename()
        +cache_frame()
        +pre_encode()
    }
    
    Output <|-- FFMPEG
    Output <|-- OpenCV
    Output <|-- Pillow
    Output <|-- GIF
    Output <|-- Patch
```

Writer plugins handle:
- **Output format configuration**
- **Frame caching** to ensure correct order
- **Image conversion and encoding**
- **Output path management**

Sources: [plugins/convert/writer/_base.py:35-155](), [plugins/convert/writer/ffmpeg.py:20-54](), [plugins/convert/writer/opencv.py:11-21]()

## Extract Pipeline

The Extract Pipeline orchestrates the execution of detector, aligner, and masker plugins, managing data flow between them.

```mermaid
graph TD
    subgraph "Extract Pipeline Architecture"
        Input["Input Media"] --> Pipeline["Extractor Pipeline"]
        
        Pipeline -->|Phase 1| Detector["Detector Plugin"]
        Detector -->|Detected Faces| AlignQueue["Alignment Queue"]
        
        AlignQueue --> Aligner["Aligner Plugin"]
        Aligner -->|Landmarks| MaskQueue["Mask Queue"]
        
        MaskQueue --> Masker["Masker Plugin"]
        Masker -->|Masks| Output["Extraction Output"]
        
        VRAM["VRAM Calculator"] --> Parallel["Parallelization Decision"]
        Parallel -->|Determines phases| Pipeline
        
        QueueManager["Queue Manager"] -->|Creates| AlignQueue
        QueueManager -->|Creates| MaskQueue
    end
```

The pipeline provides:
- **Resource management** - Calculating available VRAM and optimizing plugin execution
- **Multi-processing** - Running plugins in parallel when resources allow
- **Queue management** - Facilitating data transfer between plugins
- **Phase management** - Breaking the extraction process into optimized phases

Sources: [plugins/extract/pipeline.py:46-303](), [plugins/extract/pipeline.py:384-646]()

## Plugin Flow

The typical execution flow for plugins illustrates the standardized pattern:

```mermaid
sequenceDiagram
    participant Queue as Input Queue
    participant Plugin as Plugin Instance
    participant NextQueue as Output Queue
    
    Queue->>Plugin: get_batch()
    
    Plugin->>Plugin: process_input(batch)
    Note right of Plugin: Prepares data for model
    
    Plugin->>Plugin: predict(batch.feed)
    Note right of Plugin: Runs model inference
    
    Plugin->>Plugin: process_output(batch)
    Note right of Plugin: Post-processes results
    
    Plugin->>Plugin: finalize(batch)
    Note right of Plugin: Creates output objects
    
    Plugin->>NextQueue: yield output items
```

This standardized flow allows for:
- **Pipeline integration** - Plugins fit seamlessly into the extraction pipeline
- **Batch processing** - Efficient handling of multiple inputs
- **Multithreaded execution** - Each step can run in its own thread
- **GPU utilization** - Prediction can be isolated to maximize GPU usage

Sources: [plugins/extract/_base.py:224-255](), [plugins/extract/_base.py:462-567]()

## Plugin Configuration

Plugins load configuration from the application's configuration system, allowing user customization:

```mermaid
graph TD
    ConfigFile["extract.ini/train.ini/convert.ini"] --> Config["FaceswapConfig"]
    
    Config --> PluginConfig["Plugin-specific Config"]
    PluginConfig --> Plugin["Plugin Instance"]
    
    Config --> GlobalConfig["Global Settings"]
    GlobalConfig --> Plugin
```

Configuration includes:
- **Global settings** that apply to all plugins of a type
- **Plugin-specific settings** for individual implementations
- **Default values** that can be overridden
- **Validation** to ensure settings are within allowed ranges

Sources: [plugins/train/_config.py:102-149](), [plugins/extract/_base.py:34-51](), [plugins/convert/writer/_base.py:16-32]()

## Plugin Implementation Pattern

Creating a new plugin follows a consistent pattern:

1. **Inherit from the appropriate base class**
2. **Implement required methods**:
   - `init_model()` - Initialize the underlying model
   - `process_input()` - Prepare data for the model
   - `predict()` - Run the model on the prepared data
   - `process_output()` - Format the model output
3. **Set required attributes**:
   - `name` - The plugin name
   - `input_size` - The input dimensions for the model
   - `color_format` - Color channel ordering (RGB/BGR)
   - `vram` - Estimated VRAM usage

This consistent structure makes it straightforward to add new implementations for any plugin type.

## Data Flow Between Plugins

The data flow between plugins in the extraction pipeline shows how standardized data objects move through the system:

```mermaid
graph TD
    subgraph "Data Flow"
        Input["ExtractMedia"] --> Detector["Detector"]
        Detector -->|"DetectorBatch<br>(detected_faces)"| Aligner["Aligner"]
        Aligner -->|"AlignerBatch<br>(landmarks)"| Masker["Masker"]
        Masker -->|"MaskerBatch<br>(mask)"| Output["ExtractMedia<br>(with all data)"]
    end
```

Standardized data containers:
- **ExtractMedia** - Primary container for frame data and detected faces
- **ExtractorBatch** - Base batch class for all extractor plugins
- **DetectorBatch/AlignerBatch/MaskerBatch** - Specialized batch classes for each plugin type

Sources: [plugins/extract/_base.py:57-99](), [plugins/extract/detect/_base.py:42-64](), [plugins/extract/mask/_base.py:40-54]()

## Adding New Plugins

Developers can extend Faceswap by creating new plugins:

1. **Create a new Python file** in the appropriate plugin directory:
   - `plugins/extract/detect/` for detectors
   - `plugins/extract/align/` for aligners
   - `plugins/extract/mask/` for maskers
   - `plugins/train/model/` for models
   - `plugins/convert/writer/` for writers

2. **Implement the required class** inheriting from the base class

3. **Override required methods and attributes**

The plugin will be automatically discovered by the PluginLoader and made available within the application.

## Summary

The Plugin System is a foundational component of Faceswap's architecture, providing:

- **Modularity** - Components can be swapped without changing core code
- **Extensibility** - New implementations can be added easily
- **Standardization** - Consistent interfaces create predictable behavior
- **Resource optimization** - Intelligent management of computational resources
- **Configuration** - User-customizable settings for each component

This architecture enables Faceswap to evolve with new techniques while maintaining backward compatibility and a consistent user experience.

Sources: [plugins/plugin_loader.py](), [plugins/extract/pipeline.py](), [plugins/extract/_base.py](), [plugins/train/model/_base/model.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cli/args.py](lib/cli/args.py)
- [lib/utils.py](lib/utils.py)
- [locales/es/LC_MESSAGES/lib.cli.args.mo](locales/es/LC_MESSAGES/lib.cli.args.mo)
- [locales/es/LC_MESSAGES/lib.cli.args.po](locales/es/LC_MESSAGES/lib.cli.args.po)
- [locales/kr/LC_MESSAGES/lib.cli.args.mo](locales/kr/LC_MESSAGES/lib.cli.args.mo)
- [locales/kr/LC_MESSAGES/lib.cli.args.po](locales/kr/LC_MESSAGES/lib.cli.args.po)
- [locales/lib.cli.args.pot](locales/lib.cli.args.pot)
- [locales/ru/LC_MESSAGES/lib.cli.args.mo](locales/ru/LC_MESSAGES/lib.cli.args.mo)
- [locales/ru/LC_MESSAGES/lib.cli.args.po](locales/ru/LC_MESSAGES/lib.cli.args.po)
- [scripts/convert.py](scripts/convert.py)
- [scripts/extract.py](scripts/extract.py)
- [scripts/fsmedia.py](scripts/fsmedia.py)

</details>



This wiki page documents the command line interface (CLI) for Faceswap, which allows users to run the core operations (extract, train, convert) and various utilities via terminal commands. For information about the graphical user interface, see [Graphical User Interface](#6).

## Overview

The command line interface provides a structured way to access all Faceswap functionality through terminal commands. It handles argument parsing, validation, and script execution across all Faceswap operations.

```mermaid
flowchart TD
    User["User"] -->|"faceswap.py [command] [options]"| CLI["Command Line Interface"]
    CLI --> Extract["Extract Process"]
    CLI --> Train["Train Process"]
    CLI --> Convert["Convert Process"]
    CLI --> Tools["Utility Tools"]
    
    Extract --> Plugins["Plugin System"]
    Train --> Plugins
    Convert --> Plugins
    
    subgraph "Command Processing"
        ArgParser["Argument Parser"] --> Validation["Argument Validation"]
        Validation --> ScriptExecution["Script Execution"]
    end
    
    CLI --> ArgParser
```

Sources: [lib/cli/args.py:86-127](), [scripts/convert.py:65-266](), [scripts/extract.py:30-180]()

## CLI Architecture

The CLI system is built using Python's `argparse` library with custom extensions for better help formatting, validation, and execution.

```mermaid
classDiagram
    class FullHelpArgumentParser {
        +error(message)
    }
    
    class SmartFormatter {
        +_split_lines(text, width)
    }
    
    class FaceSwapArgs {
        +global_arguments
        +argument_list
        +optional_arguments
        +get_info()
        +get_argument_list()
        +get_optional_arguments()
        +_get_global_arguments()
    }
    
    class ScriptExecutor {
        +execute_script(arguments)
    }
    
    FullHelpArgumentParser <|-- argparse.ArgumentParser
    SmartFormatter <|-- argparse.HelpFormatter
    FaceSwapArgs --> FullHelpArgumentParser
    FaceSwapArgs --> SmartFormatter
    FaceSwapArgs --> ScriptExecutor
```

Sources: [lib/cli/args.py:26-31](), [lib/cli/args.py:33-84](), [lib/cli/args.py:87-294]()

### Key Components

1. **FullHelpArgumentParser** - Extends `argparse.ArgumentParser` to display full help text when errors occur
2. **SmartFormatter** - Extends `argparse.HelpFormatter` to allow custom formatting in help text
3. **FaceSwapArgs** - Base class for defining command line arguments for all Faceswap commands
4. **ScriptExecutor** - Executes the appropriate script based on the given command

## Command Structure

All Faceswap commands follow this general structure:

```
python faceswap.py [command] [options]
```

Where `[command]` is one of:
- `extract` - Extract faces from images/videos
- `train` - Train a model on extracted faces
- `convert` - Apply the trained model to swap faces
- Various utility commands (e.g., `effmpeg`, `sort`, etc.)

## Global Arguments

These arguments are available for all Faceswap commands:

| Argument | Description |
|----------|-------------|
| `-h, --help` | Show help message and exit |
| `-X, --exclude-gpus` | Exclude specific GPUs from use |
| `-C, --configfile` | Override saved config with custom config file |
| `-L, --loglevel` | Set log level (INFO, VERBOSE, DEBUG, TRACE) |
| `-F, --logfile` | Path to store log file |

Sources: [lib/cli/args.py:170-237]()

## Command Execution Flow

When you run a Faceswap command, this is what happens behind the scenes:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "faceswap.py"
    participant Parser as "FullHelpArgumentParser"
    participant FaceSwapArgs
    participant ScriptExecutor
    participant Script as "Command Script (extract.py, etc.)"
    
    User->>CLI: "python faceswap.py [command] [options]"
    CLI->>Parser: Parse command and options
    Parser->>FaceSwapArgs: Create command-specific parser
    FaceSwapArgs->>Parser: Add arguments to parser
    Parser->>FaceSwapArgs: Parse and validate arguments
    FaceSwapArgs->>ScriptExecutor: Execute script with arguments
    ScriptExecutor->>Script: Initialize script with arguments
    Script->>User: Execute operation and return results
```

Sources: [lib/cli/args.py:106-121]()

## Main Commands

### Extract Command

The extract command detects faces in images or videos, aligns them, and saves them for training.

#### Key Options

| Option | Description |
|--------|-------------|
| `-i, --input-dir` | Input directory of images or video |
| `-o, --output-dir` | Output directory for extracted faces |
| `-D, --detector` | Detector to use (opencv, mtcnn, s3fd, etc.) |
| `-A, --aligner` | Aligner to use (fan, cv2-dnn) |
| `-nm, --normalization` | Normalize images (None, clahe, hist, mean) |
| `-r, --rotate-images` | Rotate images to find more faces |
| `-min, --min-size` | Minimum size of face to extract |
| `-sk, --skip-existing` | Skip frames already extracted |
| `-sf, --skip-faces` | Skip frames where no faces were detected |

Example:
```bash
python faceswap.py extract -i /path/to/input -o /path/to/faces -D s3fd -A fan
```

Sources: [scripts/extract.py:30-62](), [scripts/extract.py:135-179]()

### Train Command

The train command trains a model on extracted faces.

#### Key Options

| Option | Description |
|--------|-------------|
| `-A, --input-A` | Input directory for face set A |
| `-B, --input-B` | Input directory for face set B |
| `-m, --model-dir` | Directory to save model |
| `-t, --trainer` | Trainer to use (original, dfaker, etc.) |
| `-bs, --batch-size` | Batch size for training |
| `-it, --iterations` | Training iterations |
| `-s, --save-interval` | Save interval for model snapshots |
| `-ss, --snapshot` | Snapshot interval for sample creation |

Example:
```bash
python faceswap.py train -A /path/to/faces/a -B /path/to/faces/b -m /path/to/model -t original -bs 16
```

### Convert Command

The convert command applies the trained model to swap faces in images or videos.

#### Key Options

| Option | Description |
|--------|-------------|
| `-i, --input-dir` | Input directory of images or video |
| `-o, --output-dir` | Output directory for converted images/video |
| `-m, --model-dir` | Directory containing the trained model |
| `-a, --alignments` | Path to alignments file |
| `-w, --writer` | Writer plugin to use (opencv, ffmpeg, etc.) |
| `-c, --color-adjustment` | Color adjustment method |
| `-M, --mask-type` | Masker to use (none, extended, etc.) |
| `-ref, --reference-video` | Reference video for frame rate/resolution |

Example:
```bash
python faceswap.py convert -i /path/to/input -o /path/to/output -m /path/to/model
```

Sources: [scripts/convert.py:65-107](), [scripts/convert.py:148-199]()

## Argument Processing

```mermaid
flowchart TD
    Start["User enters command"] --> ParseCmd["Parse command"]
    ParseCmd --> GetArgs["Get command-specific arguments"]
    GetArgs --> AddGlobal["Add global arguments"]
    AddGlobal --> Parse["Parse all arguments"]
    Parse --> ValidateArgs["Validate arguments"]
    ValidateArgs --> Execute["Execute script with arguments"]
    
    subgraph "FaceSwapArgs class"
        GetArgs
        AddGlobal
        ValidateArgs
    end
```

Sources: [lib/cli/args.py:268-276](), [lib/cli/args.py:277-293]()

## Internationalization

The CLI supports multiple languages through the `gettext` translation system. The following languages are supported:

- English (default)
- Spanish
- Russian
- Korean

```mermaid
flowchart LR
    CLI["CLI Text"] --> Gettext["gettext"]
    Gettext --> Locale["Locale Detection"]
    Locale --> Translations["Translation Files (.po/.mo)"]
    Translations --> User["Localized Output"]
```

Sources: [lib/cli/args.py:21-23](), [locales/ru/LC_MESSAGES/lib.cli.args.po](), [locales/es/LC_MESSAGES/lib.cli.args.po](), [locales/kr/LC_MESSAGES/lib.cli.args.po]()

## Configuration System

The CLI can load configuration from files instead of requiring all options to be specified on the command line.

```mermaid
flowchart TD
    Command["Command Line Options"] --> |Override| ConfigFile["Configuration File"]
    ConfigFile --> |Load| Plugin["Plugin Configuration"]
    Plugin --> Execute["Execute Command"]
```

Sources: [lib/cli/args.py:196-202]()

## Backend Selection

Faceswap supports multiple backends (CPU, NVIDIA, DirectML, ROCm, Apple Silicon), and the CLI handles selecting and configuring the appropriate backend.

```mermaid
flowchart TD
    CLI["CLI Arguments"] --> BackendCheck{"Backend Check"}
    BackendCheck --> |"-X, --exclude-gpus"| GPUSelection["GPU Selection"]
    GPUSelection --> |Selected Backend| CommandExecution["Command Execution"]
    BackendCheck --> |No GPU Options| DefaultBackend["Default Backend from .faceswap"]
    DefaultBackend --> CommandExecution
```

Sources: [lib/utils.py:34-122](), [lib/cli/args.py:181-194](), [lib/cli/args.py:277-293]()

## Common Issues and Tips

1. **Missing arguments**: Make sure to include all required positional arguments for the command.

2. **Path issues**: Use absolute paths or properly escape relative paths when specifying directories.

3. **GPU issues**: If you encounter GPU-related errors, use `-X` to exclude problematic GPUs.

4. **Log levels**: 
   - `INFO`: Default level, shows general progress information
   - `VERBOSE`: More detailed information
   - `DEBUG`: Developer-level information for troubleshooting
   - `TRACE`: Extremely detailed logging (creates very large log files)

5. **Getting help**: Use `-h` or `--help` with any command to see detailed help information:
   ```bash
   python faceswap.py extract -h
   ```

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/lib/git.rst](docs/full/lib/git.rst)
- [lib/git.py](lib/git.py)
- [lib/gui/.cache/themes/default.json](lib/gui/.cache/themes/default.json)
- [lib/gui/analysis/event_reader.py](lib/gui/analysis/event_reader.py)
- [lib/gui/analysis/stats.py](lib/gui/analysis/stats.py)
- [lib/gui/command.py](lib/gui/command.py)
- [lib/gui/control_helper.py](lib/gui/control_helper.py)
- [lib/gui/custom_widgets.py](lib/gui/custom_widgets.py)
- [lib/gui/display.py](lib/gui/display.py)
- [lib/gui/display_analysis.py](lib/gui/display_analysis.py)
- [lib/gui/display_command.py](lib/gui/display_command.py)
- [lib/gui/display_graph.py](lib/gui/display_graph.py)
- [lib/gui/display_page.py](lib/gui/display_page.py)
- [lib/gui/menu.py](lib/gui/menu.py)
- [lib/gui/options.py](lib/gui/options.py)
- [lib/gui/popup_configure.py](lib/gui/popup_configure.py)
- [lib/gui/popup_session.py](lib/gui/popup_session.py)
- [lib/gui/project.py](lib/gui/project.py)
- [lib/gui/theme.py](lib/gui/theme.py)
- [lib/gui/wrapper.py](lib/gui/wrapper.py)
- [lib/keypress.py](lib/keypress.py)
- [lib/logger.py](lib/logger.py)
- [lib/serializer.py](lib/serializer.py)
- [lib/sysinfo.py](lib/sysinfo.py)
- [scripts/gui.py](scripts/gui.py)

</details>



The Faceswap GUI provides a user-friendly interface for interacting with the Faceswap application. It wraps the command-line functionality of Faceswap in an intuitive interface that allows users to configure, execute, and monitor the three main processes of Faceswap: Extract, Train, and Convert. This page describes the architecture and components of the GUI, how they interact, and how the GUI manages process execution.

For information about CLI commands, see [Command Line Interface](#5).

## GUI Architecture Overview

The Faceswap GUI is built using Tkinter, Python's standard GUI toolkit. It follows a layout pattern with several key areas:

```mermaid
graph TB
    subgraph "Main Window Structure"
        Root["FaceswapGui (Root Window)"]
        MenuBar["MainMenuBar"]
        TaskBar["TaskBar (Top Bar)"]
        MainContainer["Main Container (PanedWindow)"]
        StatusBar["StatusBar (Bottom Bar)"]
        
        Root --> MenuBar
        Root --> TaskBar
        Root --> MainContainer
        Root --> StatusBar
        
        MainContainer --> TopContainer["Top Container (PanedWindow)"]
        MainContainer --> BottomContainer["Bottom Container (Frame)"]
        
        TopContainer --> CommandNotebook["Command Notebook (Left Panel)"]
        TopContainer --> DisplayNotebook["Display Notebook (Right Panel)"]
        
        BottomContainer --> ConsoleOut["Console Output"]
    end
```

Sources:
- [scripts/gui.py:52-74]()
- [scripts/gui.py:78-98]()

### Key Components

The GUI consists of several key components that work together:

1. **Main Window (FaceswapGui)**: The root Tkinter window that contains all other elements.
2. **Menu Bar**: Provides access to file operations, settings, and help.
3. **Task Bar**: Quick access to common tasks.
4. **Command Notebook**: Left panel that contains tabs for different Faceswap commands (Extract, Train, Convert, Tools).
5. **Display Notebook**: Right panel that shows outputs, previews, and analysis.
6. **Console Output**: Bottom panel that displays command output.
7. **Status Bar**: Shows current status and progress information.

## Command Notebook

The Command Notebook is the primary interface for configuring and executing Faceswap operations. It's implemented as a ttk.Notebook with tabs for the main Faceswap commands.

```mermaid
graph TD
    subgraph "Command Notebook Structure"
        CommandNotebook["CommandNotebook"]
        CommandNotebook --> ExtractTab["Extract Tab"]
        CommandNotebook --> TrainTab["Train Tab"]
        CommandNotebook --> ConvertTab["Convert Tab"]
        CommandNotebook --> ToolsNotebook["Tools Notebook Tab"]
        
        ToolsNotebook --> EffmpegTab["Effmpeg Tool"]
        ToolsNotebook --> AlignTab["Align Tool"]
        ToolsNotebook --> PreviewTab["Preview Tool"]
        ToolsNotebook --> OtherTools["...Other Tools"]
        
        subgraph "Tab Structure"
            CommandTab["CommandTab"]
            CommandTab --> ControlPanel["ControlPanel (Options)"]
            CommandTab --> Separator["Separator"]
            CommandTab --> ActionFrame["ActionFrame (Buttons)"]
            
            ActionFrame --> GenerateBtn["Generate Button"]
            ActionFrame --> ExecuteBtn["Execute Button"]
        end
    end
```

Sources:
- [lib/gui/command.py:21-68]()
- [lib/gui/command.py:106-112]()
- [lib/gui/command.py:114-151]()
- [lib/gui/command.py:153-200]()

### Control Panels

Each command tab contains a control panel that displays the configuration options for that command. These options are generated from the command-line arguments defined in the CLI modules.

The ControlPanel is a flexible widget that can display various types of options:
- Text entries
- Checkboxes
- Comboboxes
- Radio buttons
- Sliders
- File/directory browsers

```mermaid
graph TD
    subgraph "Control Panel Hierarchy"
        ControlPanel["ControlPanel"]
        ControlPanel --> GroupFrames["Group Frames"]
        GroupFrames --> SubgroupFrames["Subgroup Frames"]
        SubgroupFrames --> Controls["Controls (Entry, Checkbox, etc.)"]
        
        ControlPanel --> InfoHeader["Information Header"]
        ControlPanel --> AutoFillContainer["AutoFillContainer (Column Management)"]
    end
```

Sources:
- [lib/gui/control_helper.py:98-152]()
- [lib/gui/control_helper.py:356-497]()
- [lib/gui/control_helper.py:585-747]()

### Action Frame

Each command tab has an Action Frame that contains buttons to:
1. **Generate**: Output the command-line equivalent to the console
2. **Execute**: Run the configured command

When a command is running, the Execute button changes to a Stop button, allowing users to terminate the process.

Sources:
- [lib/gui/command.py:153-200]()

## Display Notebook

The Display Notebook shows outputs, previews, and analysis. It always contains the Analysis tab and dynamically adds other tabs based on the currently running process.

```mermaid
graph TD
    subgraph "Display Notebook Structure"
        DisplayNotebook["DisplayNotebook"]
        DisplayNotebook --> AnalysisTab["Analysis Tab (Always Present)"]
        DisplayNotebook --> PreviewExtractTab["Preview Extract Tab (When Extracting)"]
        DisplayNotebook --> PreviewTrainTab["Preview Train Tab (When Training)"]
        DisplayNotebook --> GraphDisplayTab["Graph Display Tab (When Training)"]
        
        subgraph "Tab Inheritance"
            DisplayPage["DisplayPage (Base Class)"]
            DisplayPage --> DisplayOptionalPage["DisplayOptionalPage"]
            DisplayOptionalPage --> PreviewExtract["PreviewExtract"]
            DisplayOptionalPage --> PreviewTrain["PreviewTrain"]
            DisplayOptionalPage --> GraphDisplay["GraphDisplay"]
        end
    end
```

Sources:
- [lib/gui/display.py:26-60]()
- [lib/gui/display_page.py:19-63]()
- [lib/gui/display_page.py:66-137]()
- [lib/gui/display_command.py:29-81]()
- [lib/gui/display_command.py:83-164]()
- [lib/gui/display_command.py:166-430]()

### Analysis Tab

The Analysis tab provides statistics and analysis for training sessions. It displays information about:
- Session duration
- Iteration counts
- Training rates
- Loss values

Users can view details for all training sessions and analyze model performance.

```mermaid
graph TD
    subgraph "Analysis Tab Structure"
        Analysis["Analysis Tab"]
        Analysis --> SessionStats["Session Statistics"]
        Analysis --> Options["Options (Load/Save/Clear)"]
        
        SessionStats --> TreeView["Tree View of Sessions"]
        TreeView --> SessionPopup["Session Graph Popup"]
    end
```

Sources:
- [lib/gui/display_analysis.py:26-272]()
- [lib/gui/display_analysis.py:369-512]()
- [lib/gui/popup_session.py:71-321]()

### Preview Tabs

#### Extract/Convert Preview
Shows thumbnails of extracted faces or converted images, updating as the process runs.

#### Training Preview
Displays training preview images showing the model's current output, including optional mask overlay.

Sources:
- [lib/gui/display_command.py:29-81]()
- [lib/gui/display_command.py:83-164]()

### Graph Display

Shows real-time graphs of training loss values, with options to:
- Display raw or smoothed data
- Adjust the display iterations
- Set smoothing amount

Sources:
- [lib/gui/display_command.py:166-430]()
- [lib/gui/display_graph.py:32-119]()

## Process Execution

The GUI uses a wrapper system to execute Faceswap commands as separate processes and capture their output.

```mermaid
graph TB
    subgraph "Process Execution Flow"
        ActionButton["Action Button Click"]
        ActionButton --> TkVar["action_command Trace"]
        TkVar --> ProcessWrapper["ProcessWrapper._action_command()"]
        ProcessWrapper --> BuildArgs["Build Command Arguments"]
        BuildArgs --> FaceswapControl["FaceswapControl.execute_script()"]
        FaceswapControl --> Subprocess["Start Subprocess (Popen)"]
        Subprocess --> StdoutThread["Read Stdout Thread"]
        Subprocess --> StderrThread["Read Stderr Thread"]
        
        StdoutThread --> CaptureOutput["Capture & Format Output"]
        StderrThread --> CaptureOutput
        
        CaptureOutput --> UpdateConsole["Update Console"]
        CaptureOutput --> UpdateStatus["Update Status Bar"]
        CaptureOutput --> TriggerCallbacks["Trigger Callbacks (Preview, Graph)"]
    end
```

Sources:
- [lib/gui/wrapper.py:26-217]()
- [lib/gui/wrapper.py:219-399]()
- [lib/gui/command.py:71-105]()

### ProcessWrapper

The ProcessWrapper class is responsible for:
1. Building command-line arguments for Faceswap scripts
2. Launching the process as a subprocess
3. Updating the GUI based on process output
4. Terminating processes when requested

It creates and manages the FaceswapControl object that directly handles process communication.

Sources:
- [lib/gui/wrapper.py:26-217]()

### FaceswapControl

FaceswapControl handles:
1. Process execution through subprocess.Popen
2. Reading from stdout and stderr in separate threads
3. Capturing and parsing output (loss values, TQDM progress, FFmpeg output)
4. Updating the status bar and GUI elements
5. Terminating processes gracefully or forcefully

Sources:
- [lib/gui/wrapper.py:219-699]()

### Output Capture and Display

Process output is captured from stdout and stderr and:
1. Displayed in the console output area
2. Used to update progress bars
3. Used to update analysis data and graphs
4. Used to trigger preview image updates

Regular expressions are used to parse specific output formats like:
- Loss values during training
- TQDM progress bars
- FFmpeg encoding information

Sources:
- [lib/gui/wrapper.py:296-317]()
- [lib/gui/wrapper.py:424-562]()

## Configuration System

The GUI has a comprehensive configuration system for managing settings, projects, and tasks.

```mermaid
graph TD
    subgraph "Configuration System"
        UserConfig["User Configuration (.faceswap)"]
        ProjectConfig["Project Files (.fsw)"]
        TaskConfig["Task Files (.fst)"]
        
        SettingsDialog["Settings Dialog"]
        SettingsDialog --> UserConfig
        
        ProjectMenu["Project Menu"]
        ProjectMenu --> ProjectConfig
        
        TaskMenu["Task Menu"]
        TaskMenu --> TaskConfig
        
        UserConfig --> GUIBehavior["GUI Behavior"]
        ProjectConfig --> CommandState["Command State (All Tabs)"]
        TaskConfig --> SingleCommand["Single Command State"]
    end
```

Sources:
- [lib/gui/popup_configure.py:32-559]()
- [lib/gui/project.py:14-527]()

### Settings Dialog

The GUI has a settings dialog that allows users to configure global settings, accessed from the "Settings" menu. Settings categories include:
- GUI behavior and appearance
- Default values for commands
- Plugin-specific configurations

Settings are stored in a `.faceswap` configuration file.

Sources:
- [lib/gui/popup_configure.py:110-248]()
- [lib/gui/popup_configure.py:387-559]()
- [lib/gui/menu.py:61-83]()

### Project and Task Management

Projects and tasks can be saved and loaded:
- **Projects** (.fsw files): Save the state of all commands
- **Tasks** (.fst files): Save the state of a single command

This allows users to save their configurations for later use or sharing.

Sources:
- [lib/gui/project.py:14-527]()
- [lib/gui/menu.py:86-152]()

## Menu System

The GUI provides a comprehensive menu system with three main menus:

```mermaid
graph LR
    subgraph "Main Menu Structure"
        MainMenuBar["MainMenuBar"]
        MainMenuBar --> FileMenu["File Menu"]
        MainMenuBar --> SettingsMenu["Settings Menu"]
        MainMenuBar --> HelpMenu["Help Menu"]
        
        FileMenu --> NewProject["New Project"]
        FileMenu --> OpenProject["Open Project"]
        FileMenu --> SaveProject["Save Project"]
        FileMenu --> OpenTask["Open Task"]
        FileMenu --> RecentFiles["Recent Files"]
        
        SettingsMenu --> Configure["Configure Settings"]
        
        HelpMenu --> UpdateCheck["Check for Updates"]
        HelpMenu --> Resources["Resources"]
        HelpMenu --> SystemInfo["System Information"]
    end
```

Sources:
- [lib/gui/menu.py:38-58]()
- [lib/gui/menu.py:86-224]()
- [lib/gui/menu.py:227-423]()

### File Menu

The File menu provides options for:
- Managing projects (New, Open, Save)
- Managing tasks (Open, Save)
- Accessing recently opened files
- Exiting the application

Sources:
- [lib/gui/menu.py:86-224]()

### Settings Menu

The Settings menu provides access to the configuration dialog.

Sources:
- [lib/gui/menu.py:61-83]()

### Help Menu

The Help menu offers:
- Check for updates
- Branch switching
- Access to resources (website, forum, etc.)
- System information display

Sources:
- [lib/gui/menu.py:227-423]()

## GUI Components and Widgets

The GUI uses a mix of standard Tkinter widgets and custom widgets designed specifically for Faceswap.

### Custom Widgets

```mermaid
graph TD
    subgraph "Custom Widgets"
        CustomWidgets["Custom Widgets"]
        
        CustomWidgets --> Tooltip["Tooltip"]
        CustomWidgets --> ContextMenu["ContextMenu"]
        CustomWidgets --> ToggledFrame["ToggledFrame"]
        CustomWidgets --> MultiOption["MultiOption"]
        CustomWidgets --> ConsoleOut["ConsoleOut"]
        CustomWidgets --> StatusBar["StatusBar"]
        
        ToggledFrame --> CollapsiblePanel["Collapsible Panel Widget"]
        MultiOption --> CheckButtonGroup["Multi-selection Checkbox Group"]
    end
```

Sources:
- [lib/gui/custom_widgets.py:19-73]()
- [lib/gui/custom_widgets.py:75-109]()
- [lib/gui/custom_widgets.py:112-251]()
- [lib/gui/custom_widgets.py:254-447]()
- [lib/gui/custom_widgets.py:1077-1219]()

### Control Helpers

The control_helper module provides several classes for building and managing GUI controls:

- **ControlPanelOption**: Defines a control panel option with its data type, default value, etc.
- **ControlPanel**: A container for control panel options with automatic layout
- **AutoFillContainer**: Manages dynamic column layout for control panels

Sources:
- [lib/gui/control_helper.py:99-354]()
- [lib/gui/control_helper.py:356-584]()
- [lib/gui/control_helper.py:585-832]()

## Event Handling and Data Flow

The GUI uses Tkinter's event system and variable tracing to handle user interactions and update the interface. Key flows include:

```mermaid
flowchart TD
    subgraph "GUI Event Flow"
        UserInput["User Input (Button Click, Option Change)"]
        UserInput --> TkVars["TkVars (tk.BooleanVar, tk.StringVar, etc.)"]
        TkVars --> VarTraces["Variable Traces (Callbacks)"]
        VarTraces --> UIUpdate["UI Updates"]
        VarTraces --> CommandExecution["Command Execution"]
        
        ProcessOutput["Process Output"]
        ProcessOutput --> OutputParsing["Output Parsing (RegEx)"]
        OutputParsing --> ConsoleUpdate["Console Update"]
        OutputParsing --> ProgressUpdate["Progress/Status Update"]
        OutputParsing --> PreviewUpdate["Preview Update"]
        OutputParsing --> GraphUpdate["Graph Update"]
    end
```

Sources:
- [lib/gui/wrapper.py:47-73]()
- [lib/gui/display_command.py:93-96]()
- [lib/gui/display_command.py:110-129]()
- [lib/gui/display_command.py:226-271]()

### Variable Tracing

The GUI makes extensive use of Tkinter's variable tracing mechanism to trigger actions when variables change:
- `action_command` for executing commands
- `generate_command` for generating command lines
- `refresh_graph` for updating graphs
- `running_task` for updating UI state when a task starts or stops

Sources:
- [lib/gui/wrapper.py:47-62]()
- [lib/gui/command.py:54-65]()

### Long-Running Tasks

GUI operations that might take significant time are executed in separate threads using the `LongRunningTask` class to prevent the UI from freezing.

Sources:
- [lib/gui/display_analysis.py:184-206]()
- [lib/gui/wrapper.py:563-579]()

## Integration with Core Faceswap Components

The GUI integrates with the core Faceswap components (extract, train, convert) by:
1. Building command-line arguments for each process
2. Executing the appropriate script as a subprocess
3. Capturing and parsing the output
4. Updating the UI with relevant information

```mermaid
flowchart TD
    subgraph "GUI to Core Integration"
        GUI["GUI Interface"]
        GUI --> CommandArgs["Command Arguments Builder"]
        CommandArgs --> ScriptExecution["Script Execution"]
        ScriptExecution --> CoreModules["Core Modules (extract.py, train.py, convert.py)"]
        CoreModules --> Output["Command Output"]
        Output --> OutputParser["Output Parser"]
        OutputParser --> UIUpdates["UI Updates"]
        
        UIUpdates --> Console["Console Output"]
        UIUpdates --> StatusBar["Status Bar"]
        UIUpdates --> Previews["Preview Images"]
        UIUpdates --> Graphs["Training Graphs"]
        UIUpdates --> Analysis["Analysis Data"]
    end
```

Sources:
- [lib/gui/wrapper.py:128-177]()
- [lib/gui/wrapper.py:249-278]()
- [lib/gui/wrapper.py:349-378]()
- [lib/gui/analysis/event_reader.py:40-579]()

## Logging and Error Handling

The GUI includes comprehensive logging and error handling mechanisms:

1. All GUI components use Python's logging system for detailed logs
2. Errors are displayed in the console output
3. Critical errors show popup message boxes
4. The GUI can generate crash reports with system information

Sources:
- [lib/logger.py:29-70]()
- [lib/logger.py:127-259]()
- [lib/sysinfo.py:20-147]()

## Conclusion

The Faceswap GUI provides a comprehensive interface for the Faceswap application, making it accessible to users who prefer a graphical interface over command-line operations. Its modular design allows for flexibility and extensibility, while maintaining a consistent user experience across different Faceswap operations.

The GUI effectively bridges the gap between the user and the underlying Faceswap functionality, providing intuitive controls for configuration, real-time feedback during processing, and detailed analysis of results.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/es/LC_MESSAGES/tools.mask.cli.mo](locales/es/LC_MESSAGES/tools.mask.cli.mo)
- [locales/es/LC_MESSAGES/tools.mask.cli.po](locales/es/LC_MESSAGES/tools.mask.cli.po)
- [locales/kr/LC_MESSAGES/tools.mask.cli.mo](locales/kr/LC_MESSAGES/tools.mask.cli.mo)
- [locales/kr/LC_MESSAGES/tools.mask.cli.po](locales/kr/LC_MESSAGES/tools.mask.cli.po)
- [locales/ru/LC_MESSAGES/tools.mask.cli.mo](locales/ru/LC_MESSAGES/tools.mask.cli.mo)
- [locales/ru/LC_MESSAGES/tools.mask.cli.po](locales/ru/LC_MESSAGES/tools.mask.cli.po)
- [locales/tools.mask.cli.pot](locales/tools.mask.cli.pot)
- [tools/alignments/alignments.py](tools/alignments/alignments.py)
- [tools/alignments/jobs.py](tools/alignments/jobs.py)
- [tools/alignments/jobs_faces.py](tools/alignments/jobs_faces.py)
- [tools/alignments/jobs_frames.py](tools/alignments/jobs_frames.py)
- [tools/alignments/media.py](tools/alignments/media.py)
- [tools/manual/detected_faces.py](tools/manual/detected_faces.py)
- [tools/manual/faceviewer/frame.py](tools/manual/faceviewer/frame.py)
- [tools/manual/faceviewer/viewport.py](tools/manual/faceviewer/viewport.py)
- [tools/manual/frameviewer/control.py](tools/manual/frameviewer/control.py)
- [tools/manual/manual.py](tools/manual/manual.py)
- [tools/mask/cli.py](tools/mask/cli.py)
- [tools/mask/mask.py](tools/mask/mask.py)
- [tools/mask/mask_generate.py](tools/mask/mask_generate.py)
- [tools/mask/mask_import.py](tools/mask/mask_import.py)
- [tools/mask/mask_output.py](tools/mask/mask_output.py)
- [tools/model/model.py](tools/model/model.py)
- [tools/preview/preview.py](tools/preview/preview.py)
- [tools/sort/sort_methods.py](tools/sort/sort_methods.py)
- [tools/sort/sort_methods_aligned.py](tools/sort/sort_methods_aligned.py)

</details>



This page documents the various utility tools included in the Faceswap project. These tools extend the core functionality and help with specific tasks like mask generation, alignment editing, and previewing face swaps before conversion. For information about the main Extract-Train-Convert pipeline, see [Core Workflows](#3).

## Overview of Tools

Faceswap includes several specialized utility tools accessible through the command line interface with `python faceswap.py <tool_name>`:

```mermaid
graph TD
    subgraph "Main Tools"
        MaskTool["Mask Tool\nGenerate/manipulate masks"]
        ManualTool["Manual Tool\nEdit alignments visually"]
        AlignmentsTool["Alignments Tool\nManipulate alignments files"]
        PreviewTool["Preview Tool\nPreview face swaps"]
        SortTool["Sort Tool\nSort extracted faces"]
    end
    
    subgraph "Core Components"
        Extract["Extract Process"]
        Train["Train Process"]
        Convert["Convert Process"]
        Alignments["Alignments File"]
        ExtractedFaces["Extracted Faces"]
        Model["Trained Model"]
    end
    
    Extract -->|"Generates"| Alignments
    Extract -->|"Generates"| ExtractedFaces
    Train -->|"Uses"| ExtractedFaces
    Train -->|"Produces"| Model
    Convert -->|"Uses"| Model
    Convert -->|"Uses"| Alignments
    
    MaskTool -->|"Updates"| Alignments
    ManualTool -->|"Updates"| Alignments
    AlignmentsTool -->|"Manipulates"| Alignments
    AlignmentsTool -->|"Can extract"| ExtractedFaces
    PreviewTool -->|"Uses"| Model
    PreviewTool -->|"Uses"| Alignments
    SortTool -->|"Organizes"| ExtractedFaces
```

Sources:
- [tools/mask/mask.py]()
- [tools/manual/manual.py]()
- [tools/alignments/alignments.py]()
- [tools/preview/preview.py]()
- [tools/sort/sort_methods.py]()

## Mask Tool

The Mask Tool allows you to generate, import, export, or preview masks for existing alignments. Masks define the areas of the face that should be swapped during conversion.

### Processing Modes

| Mode | Description |
|------|-------------|
| all | Update the mask for all faces in the alignments file |
| missing | Create masks only where they don't already exist |
| output | Export mask previews for review/editing without updating alignments |
| import | Import externally edited masks into the alignments file |

### Tool Structure and Workflow

```mermaid
graph TD
    subgraph "Mask Tool Components"
        MaskMain["Mask\nMain entry point"]
        MaskProcess["_Mask\nMain processor"]
        MaskGen["MaskGenerator\nGenerate masks"]
        MaskImport["Import\nImport external masks"]
        MaskOutput["Output\nOutput mask previews"]
        Loader["Loader\nLoad frames/faces"]
    end
    
    subgraph "External Components"
        Alignments["Alignments File"]
        MaskPlugin["Mask Plugin\n(bisenet-fp, components, etc.)"]
        InputSource["Input Source\n(frames or faces)"]
        OutputFolder["Output Folder\n(for previews)"]
    end
    
    CLI["Command Line Arguments"] --> MaskMain
    MaskMain --> MaskProcess
    
    InputSource --> Loader
    Loader --> MaskProcess
    
    MaskProcess --> MaskGen
    MaskProcess --> MaskImport
    MaskProcess --> MaskOutput
    
    MaskGen --> MaskPlugin
    MaskPlugin --> MaskGen
    
    MaskGen -->|"Update"| Alignments
    MaskImport -->|"Update"| Alignments
    MaskOutput -->|"Read"| Alignments
    
    MaskOutput -->|"Save to"| OutputFolder
```

Sources:
- [tools/mask/mask.py]()
- [tools/mask/mask_generate.py]()
- [tools/mask/mask_import.py]()
- [tools/mask/mask_output.py]()

### Supported Mask Types

- **bisenet-fp**: Neural network-based mask with refined control over masked areas
- **components**: Creates mask based on landmark positions using a convex hull
- **extended**: Similar to components but extends mask onto the forehead
- **vgg-clear**: Smart segmentation for frontal faces clear of obstructions
- **vgg-obstructed**: Smart segmentation trained to handle facial obstructions
- **unet-dfl**: Community-trained mask for frontal face segmentation
- **custom**: Simple mask for manual editing (fills area with 1s or 0s)

### Basic Usage

```bash
# Generate masks for all faces in alignments
python faceswap.py mask -i /path/to/frames -a /path/to/alignments.fsa -p all -M extended

# Output mask previews without updating alignments
python faceswap.py mask -i /path/to/frames -a /path/to/alignments.fsa -p output -o /path/to/output

# Import custom masks
python faceswap.py mask -i /path/to/frames -a /path/to/alignments.fsa -p import -m /path/to/masks -M custom
```

Sources:
- [tools/mask/cli.py]()
- [tools/mask/mask.py:25-136]()

## Manual Tool

The Manual Tool provides a graphical interface for visually editing alignments. It's useful for correcting misaligned faces, adjusting landmarks, or adding/removing faces.

### Tool Structure

```mermaid
graph TD
    subgraph "Manual Tool Structure"
        Manual["Manual\nMain GUI entry point"]
        DetectedFaces["DetectedFaces\nManage face data"]
        Aligner["Aligner\nExtraction pipeline"]
        FramesLoader["FrameLoader\nLoad images"]
    end
    
    subgraph "Interface Components"
        DisplayFrame["DisplayFrame\nFrame viewer"]
        FacesFrame["FacesFrame\nFaces viewer"]
        Navigation["Navigation\nFrame controls"]
        Viewport["Viewport\nFace display"]
        Editor["Editors\nAlignment tools"]
    end
    
    Manual --> DetectedFaces
    Manual --> Aligner
    Manual --> FramesLoader
    Manual --> DisplayFrame
    Manual --> FacesFrame
    
    DisplayFrame --> Navigation
    DisplayFrame --> Editor
    FacesFrame --> Viewport
    
    DetectedFaces <--> Alignments["Alignments File"]
    FramesLoader <--> InputSource["Input Frames/Video"]
    
    Editor -->|"Modify"| DetectedFaces
    Navigation -->|"Navigate"| FramesLoader
```

Sources:
- [tools/manual/manual.py:52-116]()
- [tools/manual/detected_faces.py:31-194]()
- [tools/manual/faceviewer/frame.py:35-145]()
- [tools/manual/frameviewer/control.py]()

### Interface Layout

The interface is divided into two main sections:
1. **Frame Viewer (top)**: Displays the current frame with detected faces outlined
2. **Face Viewer (bottom)**: Displays the extracted faces for the current frame

### Key Features

- **Face Manipulation**: Move, rotate, resize face boxes
- **Landmark Editing**: Adjust individual landmarks for better alignment
- **Navigation**: Browse through frames with filtering options
- **Mask Visualization**: View and toggle mask overlays
- **Extraction**: Extract faces with current alignments

### Navigation and Shortcuts

| Key | Function |
|-----|----------|
| Z/X | Previous/next frame |
| Space | Play/pause video |
| Home/End | Go to first/last frame |
| F | Cycle through filter modes |
| F1-F5 | Select editing tool (View, Box, Move, Landmarks, Mask) |
| Delete | Remove selected face |
| Ctrl+S | Save alignments |

Sources:
- [tools/manual/manual.py:230-283]()
- [tools/manual/faceviewer/viewport.py]()

## Alignments Tool

The Alignments Tool is a command-line utility for manipulating alignments files, offering various "jobs" to process alignments data.

### Tool Structure

```mermaid
graph TD
    subgraph "Alignments Tool Structure"
        AlignmentsCLI["Alignments\nCommand dispatcher"]
        AlignmentsWork["_Alignments\nJob processor"]
        AlignmentData["AlignmentData\nAlignments handler"]
    end
    
    subgraph "Jobs"
        Check["Check\nVerification jobs"]
        Extract["Extract\nFace extraction"]
        Export["Export\nExport alignments"]
        Sort["Sort\nSort faces"]
        Spatial["Spatial\nApply filtering"]
        FromFaces["FromFaces\nCreate alignments"]
        RemoveFaces["RemoveFaces\nRemove faces"]
        Draw["Draw\nAnnotate frames"]
    end
    
    subgraph "Media Handlers"
        Faces["Faces\nFace file handler"]
        Frames["Frames\nFrame file handler"]
    end
    
    CLI["Command Line Arguments"] --> AlignmentsCLI
    AlignmentsCLI --> AlignmentsWork
    AlignmentsWork --> AlignmentData
    
    AlignmentsWork --> Check
    AlignmentsWork --> Extract
    AlignmentsWork --> Export
    AlignmentsWork --> Sort
    AlignmentsWork --> Spatial
    AlignmentsWork --> FromFaces
    AlignmentsWork --> RemoveFaces
    AlignmentsWork --> Draw
    
    Check --> AlignmentData
    Export --> AlignmentData
    Sort --> AlignmentData
    Spatial --> AlignmentData
    
    FromFaces --> Faces
    RemoveFaces --> Faces
    Extract --> Frames
    Draw --> Frames
```

Sources:
- [tools/alignments/alignments.py:21-269]()
- [tools/alignments/jobs.py]()
- [tools/alignments/jobs_faces.py]()
- [tools/alignments/jobs_frames.py]()
- [tools/alignments/media.py]()

### Available Jobs

| Job | Description |
|-----|-------------|
| check | Perform integrity checks on alignments |
| extract | Extract faces using alignments data |
| export | Export alignments to JSON format |
| from-faces | Create alignments from extracted faces |
| remove-faces | Remove specific faces from alignments |
| sort | Sort face indices by position |
| spatial | Apply spatial-temporal filtering to landmarks |
| draw | Draw alignment annotations on frames |

### Check Options

The `check` job can perform various verification tasks:

| Check | Description |
|-------|-------------|
| no-faces | Find frames with no faces |
| multi-faces | Find frames with multiple faces |
| missing-alignments | Find frames missing from alignments |
| missing-frames | Find alignments missing corresponding frames |

### Basic Usage

```bash
# Check for frames with no faces
python faceswap.py alignments -j check -o console -fr /path/to/frames -a /path/to/alignments.fsa --job-no-faces

# Extract faces using alignments
python faceswap.py alignments -j extract -fr /path/to/frames -a /path/to/alignments.fsa -fc /path/to/output

# Create alignments from faces
python faceswap.py alignments -j from-faces -fc /path/to/faces
```

Sources:
- [tools/alignments/alignments.py:242-306]()
- [tools/alignments/jobs.py:32-141]()

## Preview Tool

The Preview Tool provides a GUI for previewing face swaps and adjusting conversion settings before performing a full conversion.

### Tool Structure

```mermaid
graph TD
    subgraph "Preview Tool Components"
        Preview["Preview\nMain GUI window"]
        Dispatcher["Dispatcher\nEvent handler"]
        Samples["Samples\nSample manager"]
        Patch["Patch\nPatch processor"]
        ConfigTools["ConfigTools\nConfiguration manager"]
    end
    
    subgraph "GUI Elements"
        ImagesCanvas["ImagesCanvas\nPreview display"]
        FacesDisplay["FacesDisplay\nFace storage"]
        OptionsBook["OptionsBook\nSettings panels"]
        ActionFrame["ActionFrame\nAction controls"]
    end
    
    subgraph "Processing Components"
        Predict["Predict\nModel predictor"]
        Converter["Converter\nFace converter"]
    end
    
    Preview --> Dispatcher
    Preview --> Samples
    Preview --> Patch
    Preview --> ConfigTools
    Preview --> ImagesCanvas
    Preview --> OptionsBook
    Preview --> ActionFrame
    
    ImagesCanvas --> FacesDisplay
    
    Samples --> Predict
    Predict --> Samples
    Patch --> Converter
    Converter --> Patch
    
    Dispatcher -->|"Trigger events"| Patch
    ConfigTools -->|"Update settings"| Converter
    OptionsBook -->|"Update"| ConfigTools
```

Sources:
- [tools/preview/preview.py:44-169]()
- [tools/preview/preview.py:172-254]()
- [tools/preview/preview.py:256-338]()
- [tools/preview/preview.py:466-526]()

### Key Features

- Loads sample frames from input and displays face swaps
- Real-time updating as settings are changed
- Supports all conversion settings (mask, color, scaling, etc.)
- Saves configuration for use in the full Convert process

### Workflow

1. The tool randomly selects sample frames from the input
2. Samples are processed through the model to generate swapped faces
3. The swapped faces are displayed with current conversion settings applied
4. Users adjust settings and see real-time updates
5. When satisfied, settings can be saved to `config/convert.ini`

### Configuration Categories

| Category | Settings |
|----------|----------|
| Mask | Mask type, blur amount, threshold |
| Color Adjustment | Histogram match, blend method, blend amount |
| Scaling | Face scale, output size |
| Face Processing | Centering, interpolation method, sharpening |

Sources:
- [tools/preview/preview.py:106-152]()
- [tools/preview/preview.py:466-550]()

## Sort Tool

The Sort Tool organizes extracted faces based on various criteria, helping identify outliers or group similar faces together.

### Sorting Methods

| Method | Description |
|--------|-------------|
| blur | Sort by blur amount (least to most blurry) |
| distance | Sort by distance from center of alignment |
| face | Sort by face similarity using VGG Face |
| face-yaw | Sort by face rotation (left to right profile) |
| face-pitch | Sort by face tilt (up to down) |
| hist | Sort by color histogram similarity |
| size | Sort by face size |

### Basic Workflow

1. Loads extracted faces from the specified folder
2. Calculates the sorting metric for each face
3. Organizes faces based on the chosen sorting method
4. Outputs faces in sorted order or sorts in place

Sources:
- [tools/sort/sort_methods.py]()
- [tools/sort/sort_methods_aligned.py]()

## Summary

The Tools and Utilities in Faceswap extend the core functionality with specialized tools that help streamline the face swapping process:

- **Mask Tool**: Generate and manage masks for alignments
- **Manual Tool**: Visually edit alignments with precision
- **Alignments Tool**: Perform various operations on alignments files
- **Preview Tool**: Preview and fine-tune conversion settings
- **Sort Tool**: Organize extracted faces by various criteria

These tools can be accessed through the main Faceswap command-line interface and provide powerful capabilities for improving your face swapping results.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/full/lib/gpu_stats.rst](docs/full/lib/gpu_stats.rst)
- [docs/full/tests/tools.alignments.rst](docs/full/tests/tools.alignments.rst)
- [docs/sphinx_requirements.txt](docs/sphinx_requirements.txt)
- [lib/config.py](lib/config.py)
- [lib/gpu_stats/rocm.py](lib/gpu_stats/rocm.py)
- [lib/training/preview_cv.py](lib/training/preview_cv.py)
- [locales/plugins.extract._config.pot](locales/plugins.extract._config.pot)
- [plugins/convert/_config.py](plugins/convert/_config.py)
- [plugins/convert/color/_base.py](plugins/convert/color/_base.py)
- [plugins/convert/scaling/_base.py](plugins/convert/scaling/_base.py)
- [plugins/extract/_config.py](plugins/extract/_config.py)
- [plugins/train/trainer/original_defaults.py](plugins/train/trainer/original_defaults.py)
- [requirements/_requirements_base.txt](requirements/_requirements_base.txt)
- [requirements/requirements_apple_silicon.txt](requirements/requirements_apple_silicon.txt)
- [requirements/requirements_cpu.txt](requirements/requirements_cpu.txt)
- [requirements/requirements_directml.txt](requirements/requirements_directml.txt)
- [requirements/requirements_nvidia.txt](requirements/requirements_nvidia.txt)
- [requirements/requirements_rocm.txt](requirements/requirements_rocm.txt)

</details>



This document details the configuration system used throughout Faceswap. The configuration system provides a flexible, extensible mechanism for defining, storing, validating, and retrieving configuration options for all components of the application. The system manages both global settings and plugin-specific configuration through a unified interface.

For information about specific configuration options available in various tools, see [Command Line Interface](#5) and [Graphical User Interface](#6).

## Overview

The Faceswap configuration system is built around the `FaceswapConfig` class, which serves as a base class that handles:

- Loading and saving configuration files in INI format
- Type conversion and validation of configuration values
- Providing default values for configuration options
- Adding new configuration options as the system evolves
- Organizing configuration options into logical sections
- Presenting configuration options in the GUI with appropriate controls

## Configuration System Architecture

The configuration system is composed of several key components that work together to manage application settings:

```mermaid
classDiagram
    class FaceswapConfig {
        -configfile: str
        -config: ConfigParser
        -defaults: OrderedDict
        -section: str
        +set_defaults()
        +get(section, option)
        +add_section(title, info)
        +add_item(section, title, ...)
        +config_dict: dict
        -_handle_config()
        -_load_config()
        -_validate_config()
        -_save_config()
    }
    
    class ConfigSection {
        +helptext: str
        +items: OrderedDict
    }
    
    class ConfigItem {
        +default: Any
        +helptext: str
        +datatype: type
        +rounding: int
        +min_max: tuple
        +choices: list[str]
        +gui_radio: bool
        +fixed: bool
        +group: str
    }
    
    class ExtractConfig {
        +set_defaults()
        +set_globals()
    }
    
    class ConvertConfig {
        +set_defaults()
    }
    
    class PluginDefault {
        +_HELPTEXT: str
        +_DEFAULTS: dict
    }
    
    FaceswapConfig *-- ConfigSection : "contains"
    ConfigSection *-- ConfigItem : "contains"
    FaceswapConfig <|-- ExtractConfig : "inherits"
    FaceswapConfig <|-- ConvertConfig : "inherits"
    FaceswapConfig ..> PluginDefault : "imports"
```

Sources: [lib/config.py:79-634](), [plugins/extract/_config.py:17-141](), [plugins/convert/_config.py:12-18]()

## Configuration Files

Configuration files are stored in INI format, with each file corresponding to a major component of the system. The files are typically located in the `config` directory of the Faceswap installation.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        Extract["extract.ini"]
        Convert["convert.ini"]
        Train["train.ini"]
        Model["model.ini"]
    end
    
    subgraph "Configuration Classes"
        ExtractConf["ExtractConfig"]
        ConvertConf["ConvertConfig"]
        TrainConf["TrainConfig"]
        ModelConf["ModelConfig"]
    end
    
    Extract <--> ExtractConf
    Convert <--> ConvertConf
    Train <--> TrainConf
    Model <--> ModelConf
    
    subgraph "Plugins"
        ExtractPlugins["Extract Plugins"]
        ConvertPlugins["Convert Plugins"]
        TrainPlugins["Train Plugins"]
        ModelPlugins["Model Plugins"]
    end
    
    ExtractConf --> ExtractPlugins
    ConvertConf --> ConvertPlugins
    TrainConf --> TrainPlugins
    ModelConf --> ModelPlugins
```

Sources: [lib/config.py:265-290](), [lib/config.py:527-532](), [lib/config.py:620-633]()

### Configuration File Structure

A configuration file is structured in sections, with each section containing related configuration options. Comments provide helpful information about each option, including description, possible values, and defaults.

Example section from a configuration file:

```ini
# GLOBAL OPTIONS THAT APPLY TO ALL EXTRACTION PLUGINS
[global]
    # Enable the Tensorflow GPU `allow_growth` configuration option. This option prevents Tensorflow
    # from allocating all of the GPU VRAM at launch but can lead to higher VRAM fragmentation and
    # slower performance. Should only be enabled if you are having problems running extraction.
    #
    # Choose from: True, False
    # [Default: False]
    allow_growth = False
    
    # Filters out faces below this size. This is a multiplier of the minimum dimension of the frame
    # (i.e. 1280x720 = 720). If the original face extract box is smaller than the minimum dimension
    # times this multiplier, it is considered a false positive and discarded. Faces which are found
    # to be unusually smaller than the frame tend to be misaligned images, except in extreme
    # long-shots. These can be usually be safely discarded.
    #
    # Select a decimal number between 0.0 and 1.0
    # [Default: 0.07]
    aligner_min_scale = 0.07
```

Sources: [lib/config.py:489-520](), [lib/config.py:420-430](), [plugins/extract/_config.py:33-49]()

## Core Classes

### FaceswapConfig

The `FaceswapConfig` class is the foundation of the configuration system. It provides methods for defining, loading, validating, and accessing configuration options.

```python
class FaceswapConfig():
    def __init__(self, section, configfile=None):
        # Initialize configuration
        
    def set_defaults(self):
        # Define default configuration (implemented by subclasses)
        
    def add_section(self, title, info):
        # Add a new configuration section
        
    def add_item(self, section, title, datatype=str, default=None, info=None, ...):
        # Add a new configuration item
        
    def get(self, section, option):
        # Get a configuration value with the correct data type
        
    def save_config(self):
        # Save the configuration to file
```

Key methods:

- **set_defaults()**: Abstract method that must be implemented by subclasses to define default configuration options
- **add_section()**: Adds a section to the configuration with a title and help text
- **add_item()**: Adds a configuration item with metadata such as data type, default value, and help text
- **get()**: Retrieves a configuration value with the correct data type
- **save_config()**: Saves the current configuration to the file

Sources: [lib/config.py:79-634]()

### ConfigItem and ConfigSection

These dataclasses store metadata about configuration items and sections:

- **ConfigItem**: Stores information about a configuration option, including default value, data type, help text, and GUI-related metadata
- **ConfigSection**: Groups related configuration items and provides section-level help text

Sources: [lib/config.py:30-76]()

## Configuration Loading and Validation Process

The configuration system follows a specific process for loading and validating configuration:

```mermaid
sequenceDiagram
    participant App as Application
    participant Config as FaceswapConfig
    participant File as Config File
    
    App->>Config: Initialize(section)
    Config->>Config: _get_config_file()
    Config->>Config: set_defaults()
    
    alt Plugin configuration
        Config->>Config: _defaults_from_plugin()
    end
    
    Config->>Config: _handle_config()
    
    alt Config file doesn't exist
        Config->>Config: _create_default()
        Config->>File: Write default config
    end
    
    Config->>File: Read config file
    File->>Config: Config data
    
    Config->>Config: _validate_config()
    
    alt Config needs updating
        Config->>Config: _add_new_config_items()
        Config->>File: Save updated config
    end
    
    Config->>Config: _check_config_choices()
    
    App->>Config: get(section, option)
    Config->>App: Return typed value
```

Sources: [lib/config.py:620-633](), [lib/config.py:406-417](), [lib/config.py:522-532](), [lib/config.py:202-235]()

## Plugin Configuration System

The configuration system supports plugin-specific configuration through a standardized mechanism:

```mermaid
flowchart TD
    A["FaceswapConfig._defaults_from_plugin()"] --> B["Scan plugin directory"]
    B --> C{"Find *_defaults.py files"}
    C -->|Yes| D["Import module"]
    D --> E["Extract _HELPTEXT and _DEFAULTS"]
    E --> F["Add section and items to config"]
    C -->|No| G["Skip directory"]
```

Plugins define their configuration using a standardized format:

```python
# In a plugin's original_defaults.py file
_HELPTEXT = "Original Trainer Options. WARNING: The defaults for augmentation will be fine for 99.9% of use cases."

_DEFAULTS = dict(
    preview_images=dict(
        default=14,
        info="Number of sample faces to display for each side in the preview when training.",
        datatype=int,
        rounding=2,
        min_max=(2, 16),
        group="evaluation"
    ),
    mask_opacity=dict(
        default=30,
        info="The opacity of the mask overlay in the training preview.",
        datatype=int,
        rounding=2,
        min_max=(0, 100),
        group="evaluation"
    ),
    # ...more options...
)
```

Sources: [lib/config.py:139-183](), [plugins/train/trainer/original_defaults.py:44-140]()

## Configuration Data Types and Validation

The configuration system supports several data types with validation:

| Data Type | Description | Validation Features |
|-----------|-------------|---------------------|
| `bool` | Boolean values (True/False) | Automatic conversion from string |
| `int` | Integer values | Min/max range, step size for GUI |
| `float` | Floating-point values | Min/max range, decimal precision for GUI |
| `str` | String values | Fixed choices option for drop-downs |
| `list` | List of values | Space or comma-separated in config file |

Each data type includes specific validation logic in the `get()` method:

```python
def get(self, section, option):
    datatype = self.defaults[section].items[option].datatype
    
    if datatype == bool:
        retval = self.config.getboolean(section, option)
    elif datatype == int:
        retval = self.config.getint(section, option)
    elif datatype == float:
        retval = self.config.getfloat(section, option)
    elif datatype == list:
        retval = self._parse_list(section, option)
    else:
        retval = self.config.get(section, option)
        
    if isinstance(retval, str) and retval.lower() == "none":
        retval = None
    return retval
```

Sources: [lib/config.py:202-235](), [lib/config.py:237-263](), [lib/config.py:534-596]()

## Working with Configurations in Code

To use the configuration system in code:

### Accessing Configuration

```python
# Get extract configuration
from plugins.extract._config import Config
config = Config(None)  # None means all sections

# Access all options as a dictionary
options = config.config_dict

# Get a specific option
value = config.get("global", "allow_growth")
```

### Creating Custom Configuration

```python
from lib.config import FaceswapConfig

class MyPluginConfig(FaceswapConfig):
    def set_defaults(self):
        # Define a new section
        self.add_section("my_plugin", "My plugin options")
        
        # Add configuration items
        self.add_item(
            section="my_plugin",
            title="option_name",
            datatype=bool,
            default=True,
            info="Description of my option"
        )
```

Sources: [plugins/extract/_config.py:17-141](), [plugins/convert/_config.py:12-18](), [plugins/convert/color/_base.py:26-36](), [plugins/convert/scaling/_base.py:26-38]()

## Backend-Specific Configuration

Faceswap supports various backends (NVIDIA/CUDA, DirectML, ROCm, Apple Silicon, CPU) with backend-specific requirements:

```mermaid
flowchart TD
    Setup["setup.py"] --> DetectBackend["Detect Backend"]
    
    DetectBackend --> NVIDIA["NVIDIA/CUDA"]
    DetectBackend --> DirectML["DirectML"]
    DetectBackend --> ROCm["AMD ROCm"]
    DetectBackend --> AppleSilicon["Apple Silicon"]
    DetectBackend --> CPU["CPU-only"]
    
    NVIDIA --> ReqNvidia["requirements_nvidia.txt"]
    DirectML --> ReqDirectML["requirements_directml.txt"]
    ROCm --> ReqROCm["requirements_rocm.txt"]
    AppleSilicon --> ReqApple["requirements_apple_silicon.txt"]
    CPU --> ReqCPU["requirements_cpu.txt"]
    
    BaseReq["_requirements_base.txt"] --> ReqNvidia
    BaseReq --> ReqDirectML
    BaseReq --> ReqROCm
    BaseReq --> ReqApple
    BaseReq --> ReqCPU
```

Sources: [requirements/_requirements_base.txt:1-14](), [requirements/requirements_nvidia.txt:1-6](), [requirements/requirements_directml.txt:1-5](), [requirements/requirements_rocm.txt:1-3](), [requirements/requirements_apple_silicon.txt:1-8](), [requirements/requirements_cpu.txt:1-3]()

## Localization Support

The configuration system provides localization support for configuration options and help text:

```python
# LOCALES
_LANG = gettext.translation("plugins.extract._config", localedir="locales", fallback=True)
_ = _LANG.gettext

# Using localization in configuration
self.add_section(section, _("Options that apply to all extraction plugins"))
```

Sources: [plugins/extract/_config.py:10-12](), [plugins/extract/_config.py:32](), [locales/plugins.extract._config.pot:1-118]()

## Conclusion

The Faceswap configuration system provides a robust and flexible framework for managing application and plugin settings. By centralizing configuration management, it ensures consistency across the application, simplifies validation, and makes it easy to extend the system with new configuration options as needed.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/model/nn_blocks.py](lib/model/nn_blocks.py)
- [plugins/train/_config.py](plugins/train/_config.py)
- [plugins/train/model/_base/io.py](plugins/train/model/_base/io.py)
- [plugins/train/model/_base/model.py](plugins/train/model/_base/model.py)
- [plugins/train/model/_base/settings.py](plugins/train/model/_base/settings.py)
- [plugins/train/model/dfaker.py](plugins/train/model/dfaker.py)
- [plugins/train/model/dfl_h128.py](plugins/train/model/dfl_h128.py)
- [plugins/train/model/dfl_sae.py](plugins/train/model/dfl_sae.py)
- [plugins/train/model/dlight.py](plugins/train/model/dlight.py)
- [plugins/train/model/iae.py](plugins/train/model/iae.py)
- [plugins/train/model/lightweight.py](plugins/train/model/lightweight.py)
- [plugins/train/model/original.py](plugins/train/model/original.py)
- [plugins/train/model/realface.py](plugins/train/model/realface.py)
- [plugins/train/model/unbalanced.py](plugins/train/model/unbalanced.py)
- [plugins/train/model/villain.py](plugins/train/model/villain.py)

</details>



This document covers advanced aspects of Faceswap's deep learning components, model customization options, and training optimization strategies. It's intended for users who want to go beyond the basic usage and understand or modify the underlying neural network architecture and training process.

For information on core workflows like extraction, training, and conversion, see [Core Workflows](#3). For configuration system details, see [Configuration System](#8).

## Table of Contents
- [Loss Functions and Optimization](#loss-functions-and-optimization)
- [Neural Network Building Blocks](#neural-network-building-blocks)
- [Model Customization](#model-customization)
- [Advanced Training Techniques](#advanced-training-techniques)
- [Model State Management](#model-state-management)
- [Troubleshooting](#troubleshooting)

## Loss Functions and Optimization

Loss functions are central to deep learning as they define how well a model is performing. Faceswap provides an extensive selection of loss functions with the ability to combine multiple functions for better results.

### Understanding Loss Functions

Faceswap supports many loss functions, each with different characteristics:

| Loss Function | Description | Best Used For |
|---------------|-------------|--------------|
| MAE | Mean Absolute Error - Guides pixels toward median values | General purpose, robust to outliers |
| MSE | Mean Squared Error - Guides pixels toward average values | General purpose, penalizes larger errors more |
| SSIM | Structural Similarity - Focuses on texture, luminance, contrast | Preserving structural details |
| MS-SSIM | Multi-Scale SSIM - Analyzes across multiple scales | Better structural detail preservation |
| GMSD | Gradient Magnitude Similarity Deviation | Matching global standard deviation of pixel differences |
| LogCosh | Log of hyperbolic cosine - Combines MSE and MAE properties | Stable training with outlier protection |
| L_inf_norm | Focuses on reducing largest individual pixel errors | Fixing most noticeable imperfections |
| LPIPS | Learned Perceptual Image Patch Similarity | Perceptual quality (requires more VRAM) |
| FFL | Focal Frequency Loss | Analyzes frequency spectrum rather than pixels |
| FLIP | Perceptual loss from Nvidia | Complementary loss function |

### Combining Loss Functions

Faceswap allows combining up to four loss functions with adjustable weights. This is particularly powerful for addressing different aspects of image quality:

```mermaid
flowchart LR
    subgraph "Loss Functions"
        LossPrimary["Primary Loss Function\n(e.g., SSIM)"]
        LossSecondary["Secondary Loss\n(e.g., MSE)"]
        LossTertiary["Tertiary Loss\n(optional)"]
        LossQuaternary["Quaternary Loss\n(optional)"]
    end
    
    subgraph "Weighting"
        LossPrimary --> Weight1["Weight: 100%"]
        LossSecondary --> Weight2["Weight: 0-400%"]
        LossTertiary --> Weight3["Weight: 0-400%"]
        LossQuaternary --> Weight4["Weight: 0-400%"]
    end
    
    subgraph "Combined Loss"
        Weight1 --> TotalLoss[["Total Loss\nScore"]]
        Weight2 --> TotalLoss
        Weight3 --> TotalLoss
        Weight4 --> TotalLoss
    end
```

Common combinations include:
- SSIM (primary) + MSE (secondary at 100%) - Structure plus pixel accuracy
- MS-SSIM (primary) + L1 (MAE, secondary at 25-50%) - Multi-scale structure with regularization
- Any primary + LPIPS variants (secondary at 10-25%) - Adding perceptual quality

### Penalized Mask Loss

For face-focused training, penalized mask loss allows applying different importance weights to different facial regions:

```mermaid
flowchart TD
    InputImage["Input Image"]
    
    subgraph "Mask Channels"
        FaceMask["Face Mask"]
        EyesMask["Eyes Mask"]
        MouthMask["Mouth Mask"]
    end
    
    subgraph "Loss Multipliers"
        BaseLoss["Base Loss (1x)"]
        EyeMultiplier["Eye Multiplier\n(1-40x)"]
        MouthMultiplier["Mouth Multiplier\n(1-40x)"]
    end
    
    InputImage --> FaceMask
    InputImage --> EyesMask
    InputImage --> MouthMask
    
    FaceMask --> BaseLoss
    EyesMask --> EyeMultiplier
    MouthMask --> MouthMultiplier
    
    BaseLoss --> TotalLoss["Combined\nPenalized Loss"]
    EyeMultiplier --> TotalLoss
    MouthMultiplier --> TotalLoss
```

To use this feature:
1. Enable "Penalized Mask Loss" in training options
2. Adjust the eye and mouth multipliers (higher values = more focus on those areas)
3. Ensure a mask type is selected

Sources: [plugins/train/_config.py:400-581](), [plugins/train/model/_base/settings.py:62-277]()

## Neural Network Building Blocks

Faceswap uses a modular approach to neural networks, with reusable building blocks that serve as the foundation for all model architectures.

### Core Building Blocks

```mermaid
classDiagram
    class Conv2DBlock {
        +filters: int
        +kernel_size: int/tuple
        +strides: int/tuple
        +padding: str
        +normalization: str/None
        +activation: str/None
        +__call__(inputs)
    }
    
    class UpscaleBlock {
        +filters: int
        +kernel_size: int/tuple
        +padding: str
        +scale_factor: int
        +normalization: str/None
        +activation: str/None
        +__call__(inputs)
    }
    
    class ResidualBlock {
        +filters: int
        +kernel_size: int
        +use_bias: bool
        +__call__(inputs)
    }
    
    class Upscale2xBlock {
        +filters: int
        +kernel_size: int/tuple
        +padding: str
        +activation: str/None
        +interpolation: str
        +sr_ratio: float
        +fast: bool
        +__call__(inputs)
    }
    
    UpscaleBlock --|> Conv2DBlock: Uses
    Upscale2xBlock --|> UpscaleBlock: Uses
    Upscale2xBlock --|> Conv2D: Uses
    ResidualBlock --|> Conv2DBlock: Uses
```

#### Convolution Blocks

- **Conv2DBlock**: Standard convolution with optional normalization and activation
- **Conv2DOutput**: Final convolution layer that produces model output, with explicit dtype control for mixed precision
- **SeparableConv2DBlock**: Depthwise separable convolution for more efficient processing

#### Upscaling Blocks

- **UpscaleBlock**: Basic sub-pixel convolution upscaling (PixelShuffler)
- **Upscale2xBlock**: Hybrid upscaling combining bilinear and convolution operations
- **UpscaleResizeImagesBlock**: Upscaling using Keras Backend resizing functions
- **UpscaleDNYBlock**: Disney-inspired upscaling method

#### Other Blocks

- **ResidualBlock**: Skip connection block that helps with gradient flow in deep networks

### Initialization Methods

Faceswap offers specialized weight initialization techniques:

1. **ICNR (Initialization to Convolution NN Resize)**: Reduces checkerboard artifacts in upscaling operations
2. **Convolution Aware Initialization**: Adapts initialization based on the convolution structure, helping with training stability

### Example Flow Through Blocks

```mermaid
flowchart TD
    Input["Input\n(HxWx3)"] --> Conv1["Conv2DBlock\n128 filters"]
    Conv1 --> Conv2["Conv2DBlock\n256 filters"]
    Conv2 --> Conv3["Conv2DBlock\n512 filters"]
    Conv3 --> Flat["Flatten"]
    Flat --> Dense1["Dense\n(encoder_dim)"]
    Dense1 --> Dense2["Dense\n(4x4x1024)"]
    Dense2 --> Reshape["Reshape\n(4,4,1024)"]
    Reshape --> Upscale1["UpscaleBlock\n512 filters"]
    Upscale1 --> Upscale2["UpscaleBlock\n256 filters"]
    Upscale2 --> Upscale3["UpscaleBlock\n128 filters"]
    Upscale3 --> Upscale4["UpscaleBlock\n64 filters"]
    Upscale4 --> Output["Conv2DOutput\n(HxWx3)"]
```

Sources: [lib/model/nn_blocks.py:25-667]()

## Model Customization

Faceswap's modular architecture makes it possible to create custom models or modify existing ones.

### Model Structure

All models in Faceswap follow an encoder-decoder architecture with a shared encoder:

```mermaid
flowchart TD
    subgraph "Inputs"
        InputA["Input A\n(Source Face)"]
        InputB["Input B\n(Destination Face)"]
    end
    
    subgraph "Encoder (Shared Weights)"
        Encoder["Encoder Network"]
    end
    
    subgraph "Decoders (Separate Weights)"
        DecoderA["Decoder A"]
        DecoderB["Decoder B"]
    end
    
    subgraph "Outputs"
        OutputA["Output A\n(Reconstructed Source)"]
        OutputB["Output B\n(Swapped Face)"]
    end
    
    InputA --> Encoder
    InputB --> Encoder
    
    Encoder --> |"Encoded A"| DecoderA
    Encoder --> |"Encoded B"| DecoderB
    
    DecoderA --> OutputA
    DecoderB --> OutputB
```

### Available Model Architectures

Faceswap includes several model architectures with different characteristics:

| Model | Description | Memory Usage | Quality | Training Speed |
|-------|-------------|--------------|---------|----------------|
| Original | Basic architecture, good starting point | Low | Moderate | Fast |
| IAE | Improved autoencoder with intermediate layers | Medium | Good | Medium |
| DFL-SAE | DeepFaceLab SAE, supports LIAE and DF modes | Medium-High | Very Good | Medium |
| DFL-H128 | Higher resolution variant of DFL model | Medium-High | Very Good | Medium |
| Realface | Advanced model with multiple residual blocks | High | Excellent | Slow |
| DFaker | Model focused on detail, with extensive residual networks | Medium-High | Good | Medium |
| Lightweight | Minimal model for low VRAM GPUs | Very Low | Basic | Very Fast |
| Unbalanced | Asymmetric model with stronger B side | Medium | Good | Medium |
| DLight | Lightweight variant of DFaker | Low-Medium | Good | Medium-Fast |
| Villain | Model with extensive residual chains | High | Very Good | Slow |

### Creating Custom Models

To create a custom model:

1. Inherit from `ModelBase` class
2. Set `input_shape` in `__init__`
3. Implement `build_model()`, `encoder()`, and `decoder()`
4. Use neural network blocks from `lib.model.nn_blocks`

Essential implementation requirements:

```python
def build_model(self, inputs):
    """Build the model accepting inputs and returning outputs"""
    encoder = self.encoder()
    encoder_a = encoder(inputs[0])
    encoder_b = encoder(inputs[1])
    outputs = [self.decoder_a()(encoder_a), self.decoder_b()(encoder_b)]
    return KModel(inputs, outputs, name=self.model_name)
```

Sources: [plugins/train/model/_base/model.py:39-411](), [plugins/train/model/original.py:1-160](), [plugins/train/model/realface.py:1-193](), [plugins/train/model/dfl_sae.py:1-164]()

## Advanced Training Techniques

### Learning Rate Optimization

Finding the optimal learning rate is critical for efficient training:

```mermaid
flowchart LR
    subgraph "Learning Rate Finder"
        Start["Start with Small LR"] --> Increase["Gradually Increase LR"]
        Increase --> Monitor["Monitor Loss"]
        Monitor --> Identify["Identify Optimal Point\n(Steepest Descent)"]
    end
    
    subgraph "Finder Modes"
        Set["Set: Use optimal LR"]
        GraphSet["Graph and Set: Show graph\nand use optimal LR"]
        GraphExit["Graph and Exit: Show graph\nthen exit"]
    end
    
    Identify --> Set
    Identify --> GraphSet
    Identify --> GraphExit
```

Faceswap's learning rate finder runs for a specified number of iterations (default 1000) to discover the optimal learning rate automatically. This can be further fine-tuned with the "strength" parameter (default, aggressive, extreme).

### Mixed Precision Training

For NVIDIA GPUs with compute capability 7.0 or higher (RTX series and newer):

```mermaid
flowchart TD
    EnableMP["Enable Mixed Precision"] --> FP16Ops["Operations Run in FP16\n(Half Precision)"]
    FP16Ops --> ReducedMemory["Reduced Memory Usage"]
    FP16Ops --> FasterComputation["Faster Computation"]
    FP16Ops --> LossScaling["Loss Scaling to\nPrevent Underflow"]
    
    subgraph "Compatible Layer Types"
        MPLayers["Mixed Precision Compatible Layers"]
    end
    
    subgraph "FP32 Only Layers"
        FP32Layers["Layers That Must\nStay in FP32"]
    end
    
    EnableMP --> MPLayers
    EnableMP --> FP32Layers
```

Mixed precision dramatically reduces VRAM requirements and training time on compatible hardware. The model automatically detects which layers can safely use FP16 and which must remain in FP32 for numerical stability.

### AutoClipping

Gradient explosion is a common issue in deep learning. Faceswap's AutoClip feature dynamically adjusts gradient clipping thresholds based on observed gradients:

```mermaid
flowchart LR
    Gradients["Calculate Gradients"] --> Analyze["Analyze Gradient\nDistribution"]
    Analyze --> ClipThreshold["Determine Dynamic\nClipping Threshold"]
    ClipThreshold --> ApplyClip["Apply Clipping\nto Outliers"]
    ApplyClip --> UpdateParams["Update Model\nParameters"]
```

AutoClip can significantly improve training stability by preventing gradient explosions that lead to NaN values.

### Multi-GPU Training

For systems with multiple GPUs, Faceswap offers distribution strategies:

1. **Mirrored Strategy**: Synchronous training across all GPUs with gradient aggregation
2. **Central Storage Strategy**: Parameters on one device, computation distributed

### Optimizer Selection

Faceswap provides several optimizers, each with different characteristics:

| Optimizer | Description | Best For |
|-----------|-------------|----------|
| Adam | Adaptive Moment Estimation | General purpose, good default |
| Nadam | Adam with Nesterov Momentum | Faster convergence in some cases |
| AdaBelief | Adapting stepsizes by belief in observed gradients | Faster convergence, better generalization |
| RMSprop | Root Mean Square Propagation | Alternative with different momentum characteristics |

Sources: [plugins/train/_config.py:276-323](), [plugins/train/model/_base/settings.py:280-340](), [plugins/train/_config.py:190-275]()

## Model State Management

Faceswap implements a sophisticated model state management system that handles saving, loading, and backup of models.

### State Management Flow

```mermaid
flowchart TD
    Train["Train Model"] --> SaveInterval["Reach Save\nInterval"]
    SaveInterval --> CalcAvgLoss["Calculate Average\nLoss Since Last Save"]
    
    CalcAvgLoss --> CheckLowest{"Is Loss Lower\nThan Previous Best?"}
    CheckLowest -->|"Yes"| Backup["Backup Previous\nModel"]
    CheckLowest -->|"No"| SkipBackup["Skip Backup"]
    
    Backup --> SaveModel["Save Current Model"]
    SkipBackup --> SaveModel
    
    SaveModel --> SaveOptimizerQ{"Save Optimizer\nState?"}
    SaveOptimizerQ -->|"Always"| SaveOptAlways["Include Optimizer\nState"]
    SaveOptimizerQ -->|"Exit"| CheckExit{"Is Training\nEnding?"}
    SaveOptimizerQ -->|"Never"| NoOptimizer["Skip Optimizer State"]
    
    CheckExit -->|"Yes"| SaveOptExit["Include Optimizer\nState"]
    CheckExit -->|"No"| NoOptimizer
    
    SaveOptAlways --> Continue["Continue Training"]
    SaveOptExit --> End["End Training"]
    NoOptimizer --> Continue
```

### Backup System

The backup system protects against model corruption by:

1. Only backing up when a lower overall loss is achieved
2. Maintaining a time-stamped history of model versions
3. Supporting snapshot creation at key points in training

### Save Options

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| Save Interval | How often to save (iterations) | Regular checkpoints | Storage space usage |
| Save Optimizer | When to save optimizer state | Training continuity | 3x larger files, slower saves |
| Snapshot | Complete backup of model | Recoverable milestone | Storage space usage |

Sources: [plugins/train/model/_base/io.py:58-282](), [plugins/train/model/_base/model.py:428-634]()

## Troubleshooting

### Handling NaN Values

NaN (Not a Number) values during training indicate a model collapse, usually from gradient explosion. Faceswap provides several protective measures:

1. **NaN Protection**: Automatically stops training if NaN is detected
2. **AutoClip**: Prevents gradient explosions
3. **Epsilon Setting**: Adjust the epsilon exponent (typically -7, or -16 for AdaBelief) to avoid division by zero

### Memory Optimization

For limited VRAM scenarios:

1. **Allow Growth**: Enable to let TensorFlow allocate memory as needed
2. **Mixed Precision**: Use for ~40% memory reduction on compatible GPUs
3. **Select a Lighter Model**: Lightweight, DLight, or Original models use less VRAM
4. **Reduce Batch Size**: Start with smaller batches (8-16) and gradually increase if possible
5. **Reduce Input/Output Resolution**: Lower dimensions require less memory

### Common Issues and Solutions

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| OOM Errors | Too large batch size, model too complex | Reduce batch size, use Mixed Precision, simpler model |
| NaN Loss | Learning rate too high, gradient explosion | Enable AutoClip, lower learning rate, increase epsilon |
| Poor Quality | Insufficient training, wrong loss function | Train longer, try different loss combinations |
| Slow Training | CPU bottleneck, inefficient model | Check I/O systems, select faster model, optimize settings |
| Model Artifacts | Checkerboard patterns, color shifts | Enable ICNR initialization, use appropriate loss functions |

Sources: [plugins/train/_config.py:175-347](), [plugins/train/model/_base/settings.py:343-573]()

This comprehensive guide covers the most advanced aspects of Faceswap's model architecture, training process, and optimization techniques. By understanding these components, you can achieve better results and customize the system to meet your specific needs.