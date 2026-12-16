<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 3 Core Workflows · fetched 2026-11-19 -->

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

