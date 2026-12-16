<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/pix2struct · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pix2struct/preprocessing/convert_refexp.py](pix2struct/preprocessing/convert_refexp.py)
- [setup.py](setup.py)

</details>



Pix2Struct is a framework for screenshot parsing and visual language understanding, implementing an encoder-decoder architecture that converts images to structured text outputs. This document provides a high-level introduction to the system, its architecture, and its capabilities.

For detailed installation instructions, please see the [Installation](#1.1) page.

## Purpose and Scope

Pix2Struct enables the training and use of models that can "understand" visual elements within screenshots and images, converting them into structured text. The framework supports various visual language understanding tasks, including:

- Screenshot captioning
- Chart question answering
- UI element referencing and description
- Document visual question answering
- Diagram question answering

The system provides end-to-end capabilities from data preprocessing, model training, evaluation, to inference on new images.

Sources: [README.md:1-9]()

## High-Level Architecture

### System Architecture Overview

```mermaid
graph TD
    DataPrep["Data Preprocessing"] --> Training
    Config["Configuration System"] --> Training
    Config --> Inference
    Training --> Models["Trained Models"]
    Models --> Inference
    Metrics["Evaluation Metrics"] --> Training
    
    subgraph "Core Systems"
        Training["Training Pipeline"]
        Inference["Inference System"]
    end
    
    subgraph "User Interfaces"
        CLI["Command-line Interface"]
        WebDemo["Web Demo"]
    end
    
    Inference --> CLI
    Inference --> WebDemo

    class DataPrep,Config,Training,Inference emphasis
```

Pix2Struct follows a standard machine learning workflow with distinct components:

1. **Data Preprocessing**: Converts various datasets into a standardized format
2. **Configuration System**: Uses Gin to flexibly configure models and training
3. **Training Pipeline**: Built on T5X library for efficient model training
4. **Inference System**: Provides mechanisms to use trained models on new data
5. **User Interfaces**: Both command-line and web-based interfaces for inference

Sources: [README.md:11-38](), [README.md:298-303]()

## Data Processing System

```mermaid
graph LR
    RawData["Raw Datasets"] --> Converters
    
    subgraph "Converters"
        TextCaps["convert_textcaps.py"]
        ChartQA["convert_chartqa.py"]
        DocVQA["convert_docvqa.py"]
        RefExp["convert_refexp.py"]
        WidgetCap["convert_widget_captioning.py"]
        AI2D["convert_ai2d.py"]
        OCRVQA["convert_ocrvqa.py"]
        Screen2Words["convert_screen2words.py"]
    end
    
    Converters --> TFRecord["TFRecord Files"]
    
    subgraph "Utils"
        PrepUtils["preprocessing_utils.py"]
    end
    
    PrepUtils --> Converters
    TFRecord --> SeqIO["SeqIO Tasks"]
    Tasks["tasks.py"] --> SeqIO
    
    class PrepUtils,TFRecord,Tasks emphasis
```

The data preprocessing system transforms raw datasets into a standardized TFRecord format suitable for model training:

1. **Dataset Converters**: Task-specific converters process different types of datasets
2. **Preprocessing Utilities**: Shared functions for image manipulation and features creation
3. **TFRecord Generation**: Standardized format used by the training pipeline
4. **Task Definition**: Tasks defined in `tasks.py` specify how data should be processed

For more details on the data processing pipeline, see the [Data Processing Pipeline](#3) page.

Sources: [README.md:39-55](), [pix2struct/preprocessing/convert_refexp.py:14-120]()

## Core Model Architecture

```mermaid
graph TD
    Input["Image Input"] --> ImageEncoder
    Text["Optional Text Input"] --> ImageEncoder
    
    subgraph "ImageToTextModel"
        ImageEncoder["Image Encoder"] --> LatentRep["Latent Representation"]
        LatentRep --> TextDecoder["Text Decoder"]
    end
    
    TextDecoder --> Output["Text Output"]
    
    subgraph "Configuration"
        GinConfig["Gin Configuration"]
        ModelConfig["models/pix2struct.gin"]
        SizeConfig["sizes/*.gin"]
    end
    
    GinConfig --> ModelConfig
    GinConfig --> SizeConfig
    ModelConfig --> ImageToTextModel
    SizeConfig --> ImageToTextModel
    
    class ImageToTextModel,LatentRep emphasis
```

The core of Pix2Struct is an encoder-decoder model that processes images (and optional text) to generate structured text output:

1. **Image Encoder**: Processes the input image (with optional text rendered on it)
2. **Latent Representation**: The encoded image in a format suitable for text generation
3. **Text Decoder**: Generates structured text output based on the latent representation

The model is available in different sizes (Base and Large) with different parameter counts and capacities.

For a detailed explanation of the model architecture, see the [Model Architecture](#2) page.

Sources: [README.md:5-6]()

## Inference System

```mermaid
graph TD
    Checkpoint["Model Checkpoint"] --> InferenceUtils["inference_utils.py"]
    InferenceUtils -- "get_inference_fns" --> InferenceFns["Inference Functions"]
    
    subgraph "User Interfaces"
        WebDemo["demo.py"]
        CLI["example_inference.py"]
    end
    
    InferenceFns --> WebDemo
    InferenceFns --> CLI
    
    Image["Input Image"] --> DemoUtils["demo_utils.py"]
    Question["Optional Question"] --> DemoUtils
    DemoUtils --> WebDemo
    DemoUtils --> CLI
    
    WebDemo --> Prediction["Model Prediction"]
    CLI --> Prediction
    
    class InferenceUtils,InferenceFns,WebDemo,CLI emphasis
```

Pix2Struct provides multiple ways to interact with trained models:

1. **Command-line Interface**: A simple script for single-image inference
2. **Web Demo**: A browser-based interface for uploading images and getting predictions
3. **Inference Functions**: Programmatic access to model functionality

See the [Inference System](#5) page for more details on using the inference capabilities.

Sources: [README.md:388-439]()

## Configuration System

```mermaid
graph TD
    subgraph "Gin Configuration"
        Models["models/*.gin"]
        Sizes["sizes/*.gin"]
        Runs["runs/*.gin"]
        Init["init/*.gin"]
        Optimizers["optimizers/*.gin"]
        Schedules["schedules/*.gin"]
    end
    
    Models --> ModelArchitecture["Model Architecture"]
    Sizes --> ModelParameters["Model Parameters"]
    Runs --> RunConfigurations["Training/Inference Config"]
    Init --> Initialization["Weight Initialization"]
    Optimizers --> OptConfig["Optimizer Configuration"]
    Schedules --> LRSchedules["Learning Rate Schedules"]
    
    ModelArchitecture --> Training
    ModelParameters --> Training
    RunConfigurations --> Training
    Initialization --> Training
    OptConfig --> Training
    LRSchedules --> Training
    
    RunConfigurations --> Inference["Inference"]
    ModelArchitecture --> Inference
    ModelParameters --> Inference
    
    class Models,Sizes,Runs emphasis
```

Pix2Struct uses Gin configuration to manage model parameters and run settings:

- **Model Definitions**: Core architecture configuration in `models/*.gin`
- **Size Variants**: Different model sizes defined in `sizes/*.gin`
- **Run Configurations**: Settings for training, evaluation, and inference in `runs/*.gin`
- **Initialization**: Checkpoint loading settings in `init/*.gin`
- **Optimizers & Schedules**: Training optimization configuration

This modular configuration system allows for flexible experimentation without code changes.

For more details on the configuration system, see the [Configuration System](#8) page.

Sources: [README.md:330-345]()

## Supported Tasks and Datasets

Pix2Struct supports a variety of visual language understanding tasks, each with associated datasets and preprocessing pipelines:

| Task | Dataset | Description |
|------|---------|-------------|
| Image Captioning | TextCaps | Generating captions for images that contain text |
| Chart QA | ChartQA | Answering questions about charts and graphs |
| Document QA | DocVQA | Question answering on document images |
| Widget Captioning | Widget-Caption | Describing UI elements in app screenshots |
| Screen Description | Screen2Words | Generating summaries of mobile app screens |
| UI Element Reference | RefExp | Identifying UI elements based on descriptions |
| Diagram QA | AI2D | Answering questions about diagrams |
| OCR-based QA | OCR-VQA | Question answering about text in images |
| Infographic QA | InfographicVQA | Understanding and answering questions about infographics |

For each task, Pix2Struct provides specialized preprocessing scripts and trained model checkpoints.

Sources: [README.md:57-296](), [README.md:366-382]()

## Key Workflows

### Data Preprocessing Workflow

1. Download the raw dataset for the specific task
2. Run the appropriate converter script (e.g., `convert_textcaps.py`)
3. The converter transforms the data into standardized TFRecord format
4. The processed data is stored in GCS and referenced by the task system

### Training Workflow

1. Configure the model using Gin configuration files
2. Specify the task, model size, optimizer, learning rate schedule, and initialization
3. Run the training loop using T5X's training infrastructure
4. Evaluate the model during training on the validation set

### Inference Workflow

1. Load a trained model checkpoint
2. Provide an input image (and optional text prompt)
3. The model generates a structured text output
4. This output can be post-processed for the specific task

For detailed instructions on training and evaluation, see the [Training and Evaluation](#6) page.

Sources: [README.md:298-364]()

## Available Model Checkpoints

Pix2Struct provides pretrained checkpoints for Base and Large models, as well as finetuned models for various tasks:

| Task | Base Model | Large Model |
|------|------------|-------------|
| TextCaps | `gs://pix2struct-data/textcaps_base/checkpoint_280400` | `gs://pix2struct-data/textcaps_large/checkpoint_180600` |
| ChartQA | `gs://pix2struct-data/chartqa_base/checkpoint_287600` | `gs://pix2struct-data/charqa_large/checkpoint_182600` |
| DocVQA | `gs://pix2struct-data/docvqa_base/checkpoint_284400` | `gs://pix2struct-data/docvqa_large/checkpoint_184000` |
| And more... | | |

These checkpoints can be used directly for inference or as starting points for further finetuning.

Sources: [README.md:366-386]()

## Next Steps

- For installation instructions, see the [Installation](#1.1) page
- To understand the model architecture in depth, see the [Model Architecture](#2) page
- For details on data processing, see the [Data Processing Pipeline](#3) page
- To learn about the task system, see the [Task System](#4) page
- For inference capabilities, see the [Inference System](#5) page

Sources: [README.md:11-26]()

---

