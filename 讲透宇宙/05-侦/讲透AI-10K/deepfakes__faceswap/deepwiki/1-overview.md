<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 1 Overview · fetched 2026-11-19 -->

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

